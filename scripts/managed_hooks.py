"""Deploy, inspect or remove the machine-wide Codex workflow."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from configure_hooks import command, EVENTS
from wizard_core import read_json, redirected, require


def policy_path(platform, common=None):
    if platform == 'win32':
        return common / 'OpenAI' / 'Codex'
    require(platform in ('linux', 'darwin'), 'Unsupported managed platform')
    return Path('/private/etc/codex' if platform == 'darwin' else '/etc/codex')


def system_directory():
    common = None
    if os.name == 'nt':
        buf = ctypes.create_unicode_buffer(260)
        require(ctypes.windll.shell32.SHGetFolderPathW(None, 35, None, 0, buf) == 0,
                'Cannot locate ProgramData')
        common = Path(buf.value)
    return policy_path(sys.platform, common)


def unix_runtime(path):
    require(os.name == 'posix' and path.is_absolute(), 'Expected absolute Unix runtime')
    resolved = path.resolve(strict=True)
    require(resolved.is_file() and os.access(resolved, os.X_OK), 'Machine Python is not executable')
    for item in (*resolved.parents, resolved):
        info = item.stat()
        require(info.st_uid == 0 and not info.st_mode & 0o022, f'Unsafe interpreter path: {item}')
    return resolved


def protect(directory, runtime):
    """Check the administrative boundary before writing any machine files."""
    require(sys.version_info >= (3, 11), 'Python 3.11+ required')
    if os.name == 'nt':
        require(ctypes.windll.shell32.IsUserAnAdmin(), 'Administrator authorization required')
        check = r"""
$ErrorActionPreference = 'Stop'
$owners = 'S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464'
foreach ($path in ($env:SDLC_PATHS | ConvertFrom-Json)) {
    if (!(Test-Path -LiteralPath $path)) {
        $secure = New-Object System.Security.AccessControl.DirectorySecurity
        $secure.SetSecurityDescriptorSddlForm('O:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;0x1200a9;;;BU)')
        [void][IO.Directory]::CreateDirectory($path, $secure)
    }
    if ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Linked $path" }
    $acl = Get-Acl -LiteralPath $path
    if ($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -notin $owners) { throw "Unsafe owner $path" }
    foreach ($rule in $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])) {
        if ($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Value -notin $owners -and
            $rule.IdentityReference.Value -ne 'S-1-3-0' -and ([int]$rule.FileSystemRights -band 0x500d0156)) {
            throw "Unsafe write permissions $path"
        }
    }
}
"""
        paths = [*reversed(runtime.parents), runtime, directory.parent, directory]
        paths = [str(p) for p in paths if p.parent != p]
        for p in (directory / 'hooks.json', directory / 'agentic-sdlc'):
            if p.exists() or redirected(p):
                paths.append(str(p))
        shell = Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
        subprocess.run([str(shell), '-NoProfile', '-NonInteractive', '-Command', check],
                       env=dict(os.environ, SDLC_PATHS=json.dumps(paths)), check=True)
    else:
        require(os.geteuid() == 0, 'Run the machine operation as administrator')
        os.umask(0o022)
        unix_runtime(runtime)
        for path in [*reversed(directory.parents), directory,
                     directory / 'hooks.json', directory / 'agentic-sdlc']:
            require(not redirected(path), f'Linked path refused: {path}')
            if path == directory:
                path.mkdir(exist_ok=True)
            if path.exists():
                info = path.stat()
                require(info.st_uid == 0 and not info.st_mode & 0o022, f'Unsafe permissions: {path}')


def release_files(source):
    manifest = read_json(source / 'framework.json')
    files = {'framework.json', 'VERSION', *manifest['required_files']}
    files.update('skills/' + name + '/SKILL.md' for name in manifest['skills'])
    require({'scripts/sdlc_guard.py', 'scripts/sdlc_policy.py', 'scripts/wizard_core.py',
             'scripts/project_map.py', 'core/GLOBAL_INSTRUCTIONS.md', 'skills/CATALOG.md'} <= files
            and manifest['skills'] and manifest['version'] == (source / 'VERSION').read_text().strip(),
            'Incomplete machine payload')
    require(all(isinstance(name, str) and not Path(name).anchor and '..' not in Path(name).parts
                and ':' not in name and '\\' not in name and name != 'receipt.json' for name in files),
            'Invalid release file list')
    return sorted(files)


def payload(source):
    result = {}
    for name in release_files(source):
        path = source / name
        require(path.resolve().is_relative_to(source.resolve()) and not redirected(path)
                and path.is_file() and path.relative_to(source).as_posix() == name
                and '..' not in path.parts and ':' not in name, 'Invalid release path')
        result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()


def verify_tree(kit):
    # Check every directory before descending, including Windows junctions.
    for name in ('VERSION', 'framework.json', 'receipt.json'):
        path = kit / name
        require(not redirected(path) and path.is_file() and path.stat().st_nlink == 1,
                'Invalid managed release metadata')
    expected = set(release_files(kit)) | {'receipt.json'}
    directories = {parent.as_posix() for name in expected for parent in Path(name).parents}
    pending = [kit]
    while pending:
        for item in pending.pop().iterdir():
            name = item.relative_to(kit).as_posix()
            require(not redirected(item), 'Linked release entry')
            if item.is_dir():
                require(name in directories, 'Unexpected release entry')
                pending.append(item)
            else:
                require(name in expected and item.is_file() and item.stat().st_nlink == 1,
                        'Unexpected release entry')
                expected.remove(name)
    require(not expected, 'Missing release entry')


def release(directory, key, *, runnable=True):
    require(re.fullmatch('[a-f0-9]{64}', key), 'Invalid release identifier')
    kit = directory / 'agentic-sdlc' / key
    require(not redirected(kit) and not redirected(kit / 'receipt.json'), 'Linked release')
    verify_tree(kit)
    receipt = read_json(kit / 'receipt.json')
    require(hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest() == key
            and payload(kit) == receipt['digest'], 'Managed release changed')
    runtime = Path(receipt['runtime'])
    require(runtime.is_absolute() and (not runnable or runtime.is_file()), 'Missing managed interpreter')
    entry = {'type': 'command', 'command': command('codex', kit, runtime), 'timeout': 15}
    return receipt, {'hooks': [entry]}


def active(directory, *, runnable=True):
    path = directory / 'hooks.json'
    require(not any(redirected(p) for p in (directory, path, directory / 'agentic-sdlc')), 'Linked policy')
    if not path.exists():
        return None
    config = read_json(path)
    hooks = config.get('hooks', {})
    require(isinstance(hooks, dict), 'Invalid policy')
    found = []
    for event, groups in hooks.items():
        for group in groups:
            for handler in group['hooks']:
                value = handler.get('command', '').replace('\\', '/')
                marker = (directory / 'agentic-sdlc').as_posix() + '/'
                if '/scripts/sdlc_guard.py' in value or marker in value:
                    match = re.search(re.escape(marker) + '([a-f0-9]{64})/', value)
                    require(match, 'Conflict with existing system guard')
                    found.append((event, match[1], group))
    if not found:
        return None
    key = found[0][1]
    _, expected = release(directory, key, runnable=runnable)
    require(len(found) == len(EVENTS) and {e for e, _, _ in found} == set(EVENTS)
            and all(k == key and g == expected for _, k, g in found), 'Modified or incomplete managed hooks')
    return key


def stage(directory, source, runtime, prior, old, original):
    require(runtime and runtime.is_absolute() and runtime.is_file(), 'Missing managed interpreter')
    receipt = dict(runtime=str(runtime), digest=payload(source), previous=prior, original=original)
    if prior:
        if (old['runtime'], old['digest']) == (str(runtime), receipt['digest']):
            return prior
    key = hashlib.sha256(json.dumps(receipt, sort_keys=True).encode()).hexdigest()
    base = directory / 'agentic-sdlc'
    kit = base / key
    command('codex', kit, runtime)
    base.mkdir(exist_ok=True)
    if not kit.exists():
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            dest = Path(tmp) / key
            for name in release_files(source):
                file = dest / name
                file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / name, file)
            (dest / 'receipt.json').write_text(json.dumps(receipt), encoding='utf8')
            verify_tree(dest)
            require(payload(dest) == receipt['digest'], 'Release changed during copy')
            dest.rename(kit)
    return key


def publish(path, before, after):
    require(not redirected(path), 'Linked configuration')
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        stream.write(after or b'')
    try:
        if os.name != 'nt':
            temp.chmod(stat.S_IMODE(path.stat().st_mode) if before is not None else 0o644)
        require((path.read_bytes() if path.exists() else None) == before, 'Concurrent policy edit')
        if after is None:
            path.unlink()
        elif os.name == 'nt' and before is not None:
            require(ctypes.windll.kernel32.ReplaceFileW(str(path), str(temp), None, 0, None, None),
                    'Could not preserve policy ACL')
        else:
            temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def discard(directory, key):
    # Only delete verified, manifest-owned files. Leave any unrelated files alone.
    release(directory, key, runnable=False)
    kit = directory / 'agentic-sdlc' / key
    names = release_files(kit) + ['receipt.json']
    for name in names:
        (kit / name).unlink()
    for path in sorted(kit.rglob('*'), reverse=True):
        if path.is_dir() and not redirected(path) and not any(path.iterdir()):
            path.rmdir()
    for path in (kit, kit.parent):
        if not any(path.iterdir()):
            path.rmdir()


def deploy(directory, action, source=ROOT, runtime=None):
    path = directory / 'hooks.json'
    with (directory / '.agentic-sdlc.lock').open('x') as lock:
        try:
            before = path.read_bytes() if path.exists() else None
            prior = active(directory, runnable=False)
            config = read_json(path) if before is not None else {}
            original = dict(file=before is not None, hooks='hooks' in config,
                            events=sorted(set(EVENTS).intersection(config.get('hooks', {}))))
            receipt = None
            hooks = config.setdefault('hooks', {})
            if prior:
                receipt, old = release(directory, prior, runnable=False)
                original = receipt.get('original', dict(file=False, hooks=False, events=[]))
                for event in EVENTS:
                    hooks[event].remove(old)
            if action == 'install':
                key = stage(directory, source, runtime, prior, receipt, original)
            elif action == 'rollback':
                require(prior and receipt['previous'], 'No previous release')
                key = receipt['previous']
            else:
                require(action == 'remove' and prior, 'No active installation')
                key = None
            obsolete = []
            if action in ('rollback', 'remove'):
                cursor = prior
                while cursor and cursor != key:
                    obsolete.append(cursor)
                    cursor = release(directory, cursor, runnable=False)[0]['previous']
            if key == prior:
                return key
            if key:
                _, group = release(directory, key)
                for event in EVENTS:
                    hooks.setdefault(event, []).append(group)
            else:
                for event in EVENTS:
                    if not hooks[event] and event not in original['events']:
                        del hooks[event]
                if not hooks and not original['hooks']:
                    del config['hooks']
            after = (json.dumps(config, indent=2) + '\n').encode() if config or original['file'] else None
            try:
                publish(path, before, after)
                try:
                    require(active(directory) == key, 'Policy verification failed')
                except Exception:
                    publish(path, after, before)
                    raise
            except Exception:
                # Never retire a release that another policy edit may reference.
                if action == 'install' and (path.read_bytes() if path.exists() else None) == before:
                    discard(directory, key)
                raise
            for item in obsolete:
                discard(directory, item)
            return key
        finally:
            lock.close()
            Path(lock.name).unlink()


def client_hooks():
    # A local inventory request, no session, model turn or project commands.
    cli = shutil.which('codex')
    require(cli, 'Codex CLI unavailable. Check /hooks after restarting Codex.')
    with tempfile.TemporaryDirectory() as cwd, subprocess.Popen(
            [cli, 'app-server', '--stdio'], cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, encoding='utf8') as process:
        timer = threading.Timer(15, process.kill)
        timer.start()
        try:
            for method, params in [('initialize', {'clientInfo': {'name': 'sdlc', 'version': '1'}}),
                                   ('initialized', {}), ('hooks/list', {'cwds': [cwd]})]:
                request = dict(method=method, params=params)
                if method != 'initialized':
                    request['id'] = method
                process.stdin.write(json.dumps(request) + '\n')
                process.stdin.flush()
                if method == 'initialized':
                    continue
                for line in process.stdout:
                    reply = json.loads(line)
                    if reply.get('id') == method:
                        require('result' in reply, 'Codex inventory request failed')
                        break
                else:
                    raise ValueError('Codex inventory timed out or closed')
            data = reply['result']['data'][0]
            require(not data.get('errors'), 'Codex reported hook configuration errors')
            return [h for h in data['hooks'] if 'sdlc_guard.py' in (h.get('command') or '')]
        finally:
            process.stdin.close()
            process.wait()
            timer.cancel()


def verify_client(directory):
    key = active(directory)
    require(key, 'No active machine installation')
    expected = release(directory, key)[1]['hooks'][0]['command']
    hooks = client_hooks()
    require(len(hooks) == len(EVENTS)
            and {h['eventName'] for h in hooks} == {e[0].lower() + e[1:] for e in EVENTS}
            and all(h['enabled'] and h['isManaged'] and h['trustStatus'] == 'managed'
                    and h['command'] == expected for h in hooks),
            'Codex did not report exactly five active managed framework hooks. Check /hooks.')
    print('Codex reports five enabled, policy-trusted framework hooks.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['runtime', 'verify', 'status', 'install', 'rollback', 'remove'])
    parser.add_argument('--python', type=Path)
    args = parser.parse_args()
    if args.action == 'runtime':
        require(args.python, 'Specify the proposed machine runtime')
        print(unix_runtime(args.python))
        return
    directory = system_directory()
    if args.action == 'verify':
        verify_client(directory)
        return
    if args.action == 'status':
        key = active(directory)
        require(key, 'No active machine policy')
    else:
        runtime = Path(sys.executable).resolve()
        protect(directory, runtime)
        if args.action == 'rollback':
            current = active(directory, runnable=False)
            require(current, 'No active deployment')
            old = release(directory, current, runnable=False)[0]['previous']
            require(old, 'No previous release')
            protect(directory, Path(release(directory, old)[0]['runtime']))
        key = deploy(directory, args.action, runtime=runtime)
    print(f'Verified {len(EVENTS) if key else 0} framework hooks in {directory / "hooks.json"}')


if __name__ == '__main__':
    main()
