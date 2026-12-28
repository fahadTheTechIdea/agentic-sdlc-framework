"""Commit or reverse the shell installer's staged profile writes under its lock."""
from argparse import ArgumentParser
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from managed_hooks import publish
from wizard_core import atomic_write, require, safe_destination


def profile_changes(work, host, base):
    old = work / 'old' / host
    done = work / 'done' / host
    settings = 'hooks.json' if host == 'codex' else 'settings.json'
    yield base / settings, old / 'config', work / (host + '-hooks'), done / 'config'
    guide = work / (host + '-guide')
    if guide.exists():
        name = guide.read_text().strip()
        allowed = ('AGENTS.md', 'AGENTS.override.md') if host == 'codex' else ('CLAUDE.md',)
        require(name in allowed, 'Unexpected instruction path')
        yield base / name, old / 'guide', work / (host + '-content'), done / 'guide'
    for staged in sorted((work / 'new').iterdir()):
        name = staged.name
        require(re.fullmatch('sdlc-[a-z0-9-]+', name), 'Unexpected skill path')
        yield base / 'skills' / name / 'SKILL.md', old / name, staged, done / name
        receipt = work.parent / 'managed' / host / name
        yield receipt, old / ('receipt-' + name), staged, done / ('receipt-' + name)


def write_profile_file(path, backup, staged, marker):
    path = safe_destination(path)
    before = backup.read_bytes() if backup.exists() else None
    after = staged.read_bytes()
    if before is None:
        if path.name == 'SKILL.md':
            if path.parent.exists():
                require(not any(path.parent.iterdir()), f'Existing skill preserved: {path.parent}')
            else:
                path.parent.mkdir(parents=True)
                marker.with_suffix('.directory').touch(exist_ok=False)
        atomic_write(path, after)
    else:
        require(path.is_file(), f'Missing profile file: {path}')
        publish(path, before, after)
    try:
        marker.touch(exist_ok=False)
    except OSError:
        publish(path, after, before)
        raise


def rollback_profile(changes):
    errors = []
    for path, backup, staged, marker in reversed(changes):
        try:
            if marker.exists():
                before = backup.read_bytes() if backup.exists() else None
                publish(safe_destination(path), staged.read_bytes(), before)
                marker.unlink()
            created = marker.with_suffix('.directory')
            if created.exists():
                folder = safe_destination(path.parent)
                if folder.is_dir() and not any(folder.iterdir()):
                    folder.rmdir()
                created.unlink()
        except (OSError, ValueError) as exc:
            errors.append(f'{path}: {exc}')
    require(not errors, 'Rollback incomplete. ' + ' | '.join(errors))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['commit', 'rollback'])
    parser.add_argument('work', type=Path)
    parser.add_argument('target', choices=['both', 'codex', 'claude'])
    parser.add_argument('codex', type=Path)
    parser.add_argument('claude', type=Path)
    args = parser.parse_args()
    try:
        work = safe_destination(args.work)
        changes = []
        for host in ('codex', 'claude'):
            if args.target in ('both', host):
                changes.extend(profile_changes(work, host, getattr(args, host)))
        if args.action == 'rollback':
            rollback_profile(changes)
        else:
            for change in changes:
                write_profile_file(*change)
    except (OSError, ValueError) as exc:
        print(f'Profile {args.action} failed. {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
