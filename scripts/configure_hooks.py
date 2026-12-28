"""Merge framework hooks into a staged copy. Installers commit or roll back the result."""
import argparse
import json
import os
from pathlib import Path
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


def command(host, kit, runtime=None, *, user_runtime=None):
    """Build a command using only installed absolute paths, independent of project files."""
    paths = [Path(runtime or user_runtime or sys.executable), kit / 'scripts/sdlc_guard.py', kit.parent.parent / 'guard-v1']
    require(all(p.is_absolute() for p in paths), 'Absolute paths required')
    args = [paths[0].as_posix(), '-I', '-S', '-B', paths[1].as_posix(), '--host', host, '--data', paths[2].as_posix()]
    if runtime:
        args = args[:-2]  # Resolve guard data under the invoking account.
    if os.name != 'nt':
        return shlex.join(args)
    require(not any(re.search(r"""["'$\x60%!\r\n]""", arg) for arg in args), 'Unsupported Windows hook path')
    shell = system_shell()
    return shell + ' -NoProfile -NonInteractive -Command "& ' + ' '.join(
        "'" + arg + "'" for arg in args) + '"'


def merge(config, host, kit, managed=False, user_runtime=None):
    """Preserve unrelated settings and replace only our unmodified command groups."""
    require(isinstance(config, dict), 'Invalid host settings')
    hooks = config.setdefault('hooks', {})
    require(isinstance(hooks, dict), 'Invalid hook settings')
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
            match = re.search(r'/framework/([A-Fa-f0-9]{16})/scripts/sdlc_guard.py', prior)
            # Accept only a complete previous user command, never execute it.
            previous = None
            if os.name == 'nt':
                executable = re.search(r"& '([^']+/python\.exe)' '-I' '-S' '-B'", prior, re.I)
                if executable:
                    previous = Path(executable[1])
            elif managed:
                tokens = shlex.split(prior)
                if tokens and re.fullmatch(r'python3?(?:\.\d+)?', Path(tokens[0]).name):
                    previous = Path(tokens[0])
            if os.name == 'nt' and prior.startswith('powershell.exe '):
                # Normalize only the exact legacy launcher for migration.
                prior = system_shell() + prior[len('powershell.exe'):]
            require(match and command(host, kit.parent / match[1], user_runtime=previous) == prior and
                    entry == {'type': 'command', 'command': entry['command'], 'timeout': 15},
                    'Preserve modified guard command')
        hooks[event] = kept
        if not (managed and host == 'codex'):
            hooks[event] += [{'hooks': [{'type': 'command', 'command': current, 'timeout': 15}]}]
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
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
