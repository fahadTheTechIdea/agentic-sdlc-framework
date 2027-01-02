"""Copy and maintain the independent sdlc-orch file for one or both hosts."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path, PureWindowsPath
import re
import tempfile
import sys
import unicodedata

HOSTS = {"codex": ".codex", "claude": ".claude"}


def digest(body):
    return sha256(body).hexdigest()


def preference(home):
    override = os.environ.get("SDLC_INSTRUCTIONS_FILE")
    path = Path(override) if override else home / ".sdlc/INSTRUCTIONS.md"
    if not path.is_absolute() or (override and path == Path(path.anchor)):
        raise ValueError("SDLC_INSTRUCTIONS_FILE must be absolute")
    return path


def standalone(root):
    file = root / "skills/sdlc-orch/SKILL.md"
    if file.is_symlink() or not file.resolve().is_relative_to(root):
        raise ValueError("Unsafe standalone source")
    body = file.read_bytes()
    text = body.decode("utf-8").replace("\r\n", "\n")
    version = re.search(r"^Standalone edition ([0-9a-z.-]+)\. ", text, re.M)
    if (not text.startswith("---\nname: sdlc-orch\ndescription: ")
            or not version or "/SKILL.md" in text):
        raise ValueError("Expected standalone sdlc-orch instructions")
    return body, version[1]


def safe(home, path):
    for parent in (path, *path.parents):
        if parent == home:
            break
        if parent.is_symlink() or not parent.resolve().is_relative_to(home):
            raise ValueError(f"Unsafe path: {parent}")


def replace(path, body):
    if body is None:
        path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(body)
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def read(path):
    return path.read_bytes() if path.exists() else None


def comparison_path(path):
    """Unify extended drive and UNC aliases for comparison only, preserving native I/O paths."""
    if not isinstance(path, PureWindowsPath) or not path.is_absolute():
        return path
    drive = path.drive
    if not drive.startswith('\\\\?\\'):
        return path
    if re.fullmatch('[a-zA-Z]:', drive[4:]):
        return PureWindowsPath(str(path)[4:])
    if drive[4:8].upper() == 'UNC\\' and len(drive[8:].split('\\')) == 2:
        return PureWindowsPath('\\\\' + str(path)[8:])
    return path


def profile_key(base):
    """Compare resolved host roots without changing the paths used for writes."""
    path = str(comparison_path(base.resolve()))
    if sys.platform == "darwin":
        return unicodedata.normalize("NFC", path.casefold())
    return os.path.normcase(path)


def register(root, home, write=False, hosts=("codex", "claude"), action="install", *, locations=None):
    root, home = root.resolve(), home.resolve()
    changes = {}
    pending = []
    destinations = set()
    if action == "install":
        body, version = standalone(root)
    for host in hosts:
        base = home / HOSTS[host]
        if locations and host in locations:
            base = Path(locations[host])
            if not base.is_absolute() or not base.resolve().is_relative_to(home):
                raise ValueError(f"Custom {host} directory must be an absolute path under your home directory")
        path = base / "skills/sdlc-orch/SKILL.md"
        key = profile_key(base)
        if key in destinations:
            raise ValueError("Codex and Claude require separate skill directories")
        destinations.add(key)
        if host == "codex" and action == "install":
            legacy = home / ".agents/skills/sdlc-orch"
            if legacy.exists() or legacy.is_symlink():
                raise FileExistsError(f"Earlier or custom skill preserved: {legacy}. "
                                      "Review it before registering a second copy. "
                                      "For rc.1 use its own uninstaller first.")
        receipt = home / ".sdlc" / f"orch-{host}.json"
        for file in (path, receipt):
            safe(home, file)
        old, saved = read(path), read(receipt)
        record = json.loads(saved) if saved is not None else {}
        current = record.get("current")
        if current:
            if old is None or digest(old) != current["sha256"]:
                raise ValueError(f"Managed skill changed or missing: {path}")
        elif path.parent.exists() or saved is not None:
            raise FileExistsError(f"Existing skill or receipt preserved: {path.parent}")
        if action == "doctor":
            if not current:
                raise ValueError(f"{host} not installed")
            if current.get("format") != "standalone":
                raise ValueError(f"{host} still uses a legacy pointer. Run install to upgrade.")
            print(host, current["version"], "standalone entry verified", path)
            continue
        if action == "uninstall":
            if not current:
                continue
            new, updated = None, None
        else:
            if action == "rollback":
                item = record.get("previous")
                if not item:
                    raise ValueError(f"No earlier {host} registration")
                new = item["body"].encode("utf-8")
                if digest(new) != item["sha256"]:
                    raise ValueError("Saved rollback content has changed")
            else:
                item = dict(format="standalone", version=version, sha256=digest(body),
                            body=body.decode("utf-8"))
                new = body
                if current == item:
                    continue
            previous = current if current and current.get("format") == "standalone" else None
            updated = json.dumps(dict(current=item, previous=previous), indent=2).encode()
        changes[path] = (old, new)
        changes[receipt] = (saved, updated)
        pending.append(path)
    if write:
        applied = []
        try:
            for file, (old, new) in changes.items():
                safe(home, file)
                if read(file) != old:
                    raise ValueError(f"Concurrent edit: {file}")
                if old is None:
                    file.parent.mkdir(parents=True, exist_ok=True)
                    with file.open("xb") as stream:
                        applied.append(file)
                        stream.write(new)
                else:
                    replace(file, new)
                    applied.append(file)
        except BaseException:
            for file in reversed(applied):
                replace(file, changes[file][0])
            raise
        finally:
            for path in pending:
                if path in applied and path.parent.is_dir() and not any(path.parent.iterdir()):
                    path.parent.rmdir()
    return pending


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="install",
                        choices=("install", "doctor", "rollback", "uninstall"))
    parser.add_argument("--host", choices=(*HOSTS, "both"), default="both")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    home = Path.home()
    try:
        if args.action == "doctor":
            path = preference(home)
            print("Personal settings:", "available" if path.is_file() else "absent")
        hosts = HOSTS if args.host == "both" else [args.host]
        variables = {"codex": "CODEX_HOME", "claude": "CLAUDE_CONFIG_DIR"}
        locations = {host: os.environ[key] for host, key in variables.items() if os.environ.get(key)}
        paths = register(Path(__file__).resolve().parents[1], home, args.write, hosts, args.action,
                         locations=locations)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    for path in paths:
        print("Applied" if args.write else "Preview", args.action, path)
    if not paths:
        print("No changes required.")


if __name__ == "__main__":
    main()
