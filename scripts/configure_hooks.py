"""Merge framework hooks into a staged copy. Installers commit or roll back the result."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shlex
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdlc_guard import EVENTS
from wizard_core import read_json, require


def system_shell():
    import ctypes
    buf = ctypes.create_unicode_buffer(260)
    require(0 < ctypes.windll.kernel32.GetSystemDirectoryW(buf, 260) < 260, 'Missing system directory')
    shell = (Path(buf.value) / 'WindowsPowerShell/v1.0/powershell.exe').as_posix()
    require(re.fullmatch(r'[A-Za-z]:/[\w./-]+', shell), 'Unsupported system path')
    return shell


def guard_command(value):
    return '/scripts/sdlc_guard.py' in value.replace('\\', '/').casefold()


def hook_argument(value, windows):
    """Serialize one literal argument for the host shell without evaluating it."""
    if not windows:
        return shlex.quote(value)
    require(not re.search(r"""["$\x60%!\r\n\u2018-\u201f]""", value), 'Unsupported Windows hook path')
    return "'" + value.replace("'", "''") + "'"


def render_command(host, kit, interpreter, shell, *, machine=False):
    """Render a launcher using the supplied platform paths without accessing them."""
    paths = [interpreter, kit / 'scripts/sdlc_guard.py', kit.parent.parent / 'guard-v1']
    require(all(p.is_absolute() and '..' not in p.parts for p in paths), 'Absolute paths required')
    args = [paths[0].as_posix(), '-I', '-S', '-B', paths[1].as_posix(), '--host', host]
    if not machine:
        args.extend(['--data', paths[2].as_posix()])
    arguments = ' '.join(hook_argument(arg, bool(shell)) for arg in args)
    if not shell:
        return arguments
    return shell + ' -NoProfile -NonInteractive -Command "& ' + arguments + '"'


def command(host, kit, runtime=None, *, user_runtime=None):
    """Build a command using only this installation's absolute paths."""
    return render_command(host, kit, Path(runtime or user_runtime or sys.executable),
                          system_shell() if os.name == 'nt' else None, machine=runtime is not None)


def prior_user_kit(host, prior):
    """Identify a generated user command by exact reconstruction, never by execution."""
    error = 'Preserve modified guard command'
    launcher = re.match(r'((?:[A-Za-z]:/[\w./-]+/(?:System32|SysWOW64)/WindowsPowerShell/v1\.0/)?powershell\.exe) '
                        r'-NoProfile -NonInteractive -Command "& ', prior, re.I)
    if launcher:
        shell = launcher[1]
        tokens = [value.replace("''", "'") for value in re.findall(r"'((?:[^']|'')*)'", prior[launcher.end():])]
        native = PureWindowsPath
    else:
        shell = None
        tokens = shlex.split(prior)
        native = PurePosixPath
    require(len(tokens) == 9, error)
    interpreter, script = native(tokens[0]), native(tokens[4])
    require(interpreter == Path(sys.executable) or
            re.fullmatch(r'python(?:3(?:\.\d+)?t?)?(?:\.exe)?', interpreter.name, re.I), error)
    kit = script.parent.parent
    require(kit.parent.name == 'framework' and re.fullmatch('[a-fA-F0-9]{16}', kit.name), error)
    require(render_command(host, kit, interpreter, shell) == prior, error)
    return kit


def merge(config, host, kit, managed=False, user_runtime=None):
    """Preserve unrelated settings and replace only our unmodified command groups."""
    require(isinstance(config, dict), 'Invalid host settings')
    hooks = config.get('hooks', {})
    require(isinstance(hooks, dict), 'Invalid hook settings')
    hooks = hooks.copy()
    previous = []
    moved = False
    for event, groups in hooks.items():
        if event not in EVENTS:
            require(not any(guard_command(h.get('command', '')) for group in groups for h in group['hooks']),
                    'Unexpected framework hook event')
    current = command(host, kit, user_runtime=user_runtime)
    for event in EVENTS:
        groups = hooks.setdefault(event, [])
        require(isinstance(groups, list), 'Expected hook groups')
        kept = []
        for group in groups:
            require(isinstance(group, dict) and isinstance(group.get('hooks'), list), 'Malformed hook group')
            handlers = group['hooks']
            matches = [h for h in handlers if guard_command(h.get('command', ''))]
            if not matches:
                kept.append(group)
                continue
            require(len(handlers) == 1 and set(group) == {'hooks'}, 'Preserve modified guard group')
            entry = matches[0]
            prior = entry['command']
            require(entry == {'type': 'command', 'command': prior, 'timeout': 15},
                    'Preserve modified guard command')
            origin = prior_user_kit(host, prior)
            if origin.parent != kit.parent:
                require(origin.parent.parent.name == '.sdlc' and kit.parent.parent.name == '.sdlc',
                        'Preserve modified guard command')
                moved = True
            previous.append((event, prior))
        hooks[event] = kept
        if not (managed and host == 'codex'):
            hooks[event] += [{'hooks': [{'type': 'command', 'command': current, 'timeout': 15}]}]
    require(len({value for _, value in previous}) <= 1, 'Preserve mixed guard commands')
    if moved:
        require(len(previous) == len(EVENTS) and {event for event, _ in previous} == set(EVENTS),
                'Preserve incomplete relocated hooks')
    config['hooks'] = hooks
    return config


def refresh(config, host, kit, directory):
    from managed_hooks import active, release
    if host == 'claude' and not (directory / 'agentic-sdlc').is_dir():
        return merge(config, host, kit)
    key = active(directory)
    runtime = None
    if key and host == 'claude':
        receipt, _ = release(directory, key)
        if receipt.get('runtime_digest'):
            runtime = Path(receipt['runtime'])
    if key and host == 'codex':
        print('Existing machine hooks retained. Use managed mode to update them.')
    return merge(config, host, kit, bool(key), runtime)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', choices=['codex', 'claude'])
    parser.add_argument('kit', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--scope', choices=['auto', 'managed', 'user'], default='user')
    parser.add_argument('--user-runtime', type=Path)
    args = parser.parse_args()
    try:
        require(sys.version_info >= (3, 11), 'Python 3.11 or newer required')
        config = read_json(args.source) if args.source.exists() else {}
        if args.scope == 'auto' and (args.host == 'codex' or os.name == 'nt'):
            from managed_hooks import system_directory
            result = refresh(config, args.host, args.kit, system_directory())
        else:
            result = merge(config, args.host, args.kit, args.scope == 'managed', args.user_runtime)
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(result, stream, indent=2, allow_nan=False)
            stream.write('\n')
        return 0
    except (OSError, TypeError, AttributeError, ValueError) as exc:
        print('Cannot merge hook settings. Original preserved. Check JSON and managed entries. '
              + type(exc).__name__, file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == '__main__':
    raise SystemExit(main())
