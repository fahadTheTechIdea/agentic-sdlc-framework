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


def command(host, kit, runtime=None):
    """Build a command using only installed absolute paths, independent of project files."""
    paths = [Path(runtime or sys.executable), kit / 'scripts/sdlc_guard.py', kit.parent.parent / 'guard-v1']
    require(all(p.is_absolute() for p in paths), 'Absolute paths required')
    args = [paths[0].as_posix(), '-I', '-S', '-B', paths[1].as_posix(), '--host', host, '--data', paths[2].as_posix()]
    if runtime:
        args = args[:-2]  # Resolve guard data under the invoking account.
    if os.name != 'nt':
        return shlex.join(args)
    require(not any(re.search(r"""["'$\x60%!\r\n]""", arg) for arg in args), 'Unsupported Windows hook path')
    shell = 'powershell.exe'
    if runtime:
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        require(0 < ctypes.windll.kernel32.GetSystemDirectoryW(buf, 260) < 260, 'Missing system directory')
        shell = (Path(buf.value) / 'WindowsPowerShell/v1.0/powershell.exe').as_posix()
        require(re.fullmatch(r'[A-Za-z]:/[\w./-]+', shell), 'Unsupported system path')
    return shell + ' -NoProfile -NonInteractive -Command "& ' + ' '.join(
        "'" + arg + "'" for arg in args) + '"'


def merge(config, host, kit, managed=False):
    """Preserve unrelated settings and replace only our unmodified command groups."""
    require(isinstance(config, dict), 'Invalid host settings')
    hooks = config.setdefault('hooks', {})
    require(isinstance(hooks, dict), 'Invalid hook settings')
    current = command(host, kit)
    for event in EVENTS:
        groups = hooks.setdefault(event, [])
        require(isinstance(groups, list), 'Expected hook groups')
        kept = []
        for group in groups:
            require(isinstance(group, dict) and isinstance(group.get('hooks'), list), 'Malformed hook group')
            handlers = group['hooks']
            matches = [h for h in handlers if '/scripts/sdlc_guard.py' in h.get('command', '')]
            if not matches:
                kept.append(group)
                continue
            require(len(handlers) == 1 and set(group) == {'hooks'}, 'Preserve modified guard group')
            entry = matches[0]
            prior = entry['command']
            match = re.search(r'/framework/([A-Fa-f0-9]{16})/scripts/sdlc_guard.py', prior)
            require(match and command(host, kit.parent / match[1]) == prior and
                    entry == {'type': 'command', 'command': prior, 'timeout': 15},
                    'Preserve modified guard command')
        hooks[event] = kept
        if not (managed and host == 'codex'):
            hooks[event] += [{'hooks': [{'type': 'command', 'command': current, 'timeout': 15}]}]
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('host', choices=['codex', 'claude'])
    parser.add_argument('kit', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--scope', choices=['auto', 'managed', 'user'], default='user')
    args = parser.parse_args()
    try:
        require(sys.version_info >= (3, 11), 'Python 3.11 or newer required')
        config = read_json(args.source) if args.source.exists() else {}
        managed = args.scope == 'managed'
        if args.host == 'codex' and args.scope == 'auto':
            from managed_hooks import system_directory, active
            managed = bool(active(system_directory()))
            if managed:
                print('Existing machine hooks retained. Use managed mode to update them.')
        result = merge(config, args.host, args.kit, managed)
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
