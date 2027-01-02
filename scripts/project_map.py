"""Synchronize a project's class and function inventory without loading project code."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from code_map import python_symbols
from wizard_core import atomic_write, digest, require, safe_destination

PARSERS = TOOLS / 'parsers'
SCRIPTS = {'.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx', '.mts', '.cts'}
SUPPORTED = SCRIPTS | {'.py', '.cs'}
HEADER = '# Class and function map\n\n<!-- sdlc:project-map-v1 -->'
ROW = re.compile(r'^- \x60(.+):(\d+)\x60 \| (\w+) \| \x60([^\x60]+)\x60 \| (.+)$')


def invoke(args, folder, payload=''):
    """Run only installed tooling in an isolated working directory, without project startup flags."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(
        ('NODE_', 'DOTNET_', 'CORECLR_', 'COR_', 'MSBUILD'))}
    env.update(DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_NOLOGO='1',
               DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE='1', DOTNET_GENERATE_ASPNET_CERTIFICATE='false')
    result = subprocess.run(args, cwd=folder, env=env, input=payload, encoding='utf-8',
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=8)
    if result.returncode:
        raise ValueError('Parser failed. Check source syntax and installed runtime for ' + Path(args[0]).stem)
    return result.stdout


def executable(name):
    for folder in os.get_exec_path():
        if Path(folder).is_absolute():
            program = Path(folder) / (name + '.exe' if os.name == 'nt' else name)
            if program.is_file() and os.access(program, os.X_OK):
                return str(program)
    raise ValueError('Mapping needs installed ' + name + ' on PATH')


def csharp(files):
    """Compile only the installed scanner against the SDK's own Roslyn assemblies."""
    dotnet = executable('dotnet')
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        sdks = re.findall(r'^(\d+)\.(\d+)\.(\d+) \[(.+)\]\s*$', invoke([dotnet, '--list-sdks'], folder), re.M)
        choices = [(tuple(map(int, s[:3])), Path(s[3]) / '.'.join(s[:3])) for s in sdks if int(s[0]) >= 8]
        require(choices, 'C# mapping requires a stable .NET SDK 8 or later')
        version, sdk = max(choices)
        compiler = sdk / 'Roslyn/bincore'
        runtimes = sdk.parent.parent / 'shared/Microsoft.NETCore.App'
        available = [(tuple(map(int, p.name.split('.'))), p) for p in runtimes.iterdir()
                     if re.fullmatch(str(version[0]) + r'\.\d+\.\d+', p.name)]
        require(available, 'Missing .NET SDK runtime')
        runtime = max(available)[1]
        refs = [p for p in runtime.glob('System.*.dll') if not p.name.endswith('.Native.dll')]
        for name in ('Microsoft.CodeAnalysis.dll', 'Microsoft.CodeAnalysis.CSharp.dll'):
            refs.append(Path(shutil.copyfile(compiler / name, folder / name)))
        args = [dotnet, str(compiler / 'csc.dll'), '-noconfig', '-nostdlib', '-nologo',
                '-out:Map.dll', '-target:exe', str(PARSERS / 'CSharpMap.cs')]
        (folder / 'references.rsp').write_text('\n'.join('-r:"' + str(p) + '"' for p in refs), encoding='utf-8-sig')
        invoke(args + ['@references.rsp'], folder)
        return json.loads(invoke([dotnet, 'exec', '--runtimeconfig', str(compiler / 'csc.runtimeconfig.json'),
                                  str(folder / 'Map.dll')], folder, json.dumps(files)))


def javascript(files):
    """Parse JS and TS in one batch using the bundled Babel distribution."""
    parser = PARSERS / 'vendor/babel-parser.cjs'
    require(hashlib.sha256(parser.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == '4fad5d076afb8c346159a06bb942d6e14c6167d590082b7c3bdebd4c108af201',
            'Bundled parser integrity mismatch')
    with tempfile.TemporaryDirectory() as folder:
        return json.loads(invoke([executable('node'), str(PARSERS / 'script_map.cjs')], folder, json.dumps(files)))


class InvalidSources(ValueError):
    """Only parser-confirmed syntax errors qualify for a targeted repair."""


def declarations(files):
    """Group sources by compiler and report one entry per declaration."""
    groups = defaultdict(dict)
    result = {}
    for name, source in files.items():
        suffix = Path(name).suffix.lower()
        if suffix == '.py':
            try:
                result[name] = list(python_symbols(source))
            except SyntaxError:
                result[name] = None
        else:
            groups[csharp if suffix == '.cs' else javascript][name] = source
    for parser, batch in groups.items():
        found = parser(batch)
        require(found.keys() == batch.keys(), 'Incomplete parser output')
        result.update(found)
    invalid = [name for name, rows in result.items() if rows is None]
    if invalid:
        raise InvalidSources(*invalid)
    return result


def description(kind, symbol):
    """Create an identifier-based label for the agent to refine against actual behavior."""
    base = re.sub(r'\([^()]*\)', '', symbol).split('.')[-1].split('<')[0]
    words = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', ' ', base.replace('_', ' ')).strip()
    if not words:
        return f'Anonymous {kind}.'
    if kind == 'constructor':
        return 'Initialize ' + words + '.'
    if kind in ('function', 'method'):
        return words[:1].upper() + words[1:] + '.'
    return f'Define the {words} {kind}.'


def row_key(rows):
    return hashlib.sha256(json.dumps([r[:3] for r in rows], ensure_ascii=True).encode()).hexdigest()


def saved_sections(body):
    """Read generated sections and keep human descriptions outside the structural checksum."""
    saved = {}
    if not body.strip():
        return saved
    require(body.startswith(HEADER + '\n'), 'Existing custom map requires project review')
    for part in body[len(HEADER):].strip().split('\n\n'):
        if not part:
            continue
        lines = part.splitlines()
        require(len(lines) >= 2 and lines[0].startswith('## '), 'Invalid map section')
        name = lines[0][3:]
        stamp = re.fullmatch(r'<!-- ([0-9a-f]{64}) ([0-9a-f]{64}) -->', lines[1])
        require(stamp and name not in saved, 'Duplicate or invalid map section')
        entries = []
        for line in lines[2:]:
            match = ROW.fullmatch(line)
            require(match and match[1] == name, 'Unrecognized map content. Preserve and review manually')
            require(match[5].strip().lower() not in {'', 'todo', 'tbd', '...'}, 'Missing map description')
            entries.append((int(match[2]), match[3], match[4], match[5]))
        saved[name] = (stamp[1] if row_key(entries) == stamp[2] else None, entries)
    return saved


def render(root, files, saved, verify):
    """Batch only changed inputs, retaining descriptions on unchanged qualified declarations."""
    stamps, pending, sections = {}, {}, {}
    names = sorted(name for name in files if Path(name).suffix.lower() in SUPPORTED)
    total = 0
    for name in names:
        require(not re.search(r'[\r\n|\x60]', name), 'Unsafe path for Markdown mapping')
        path = safe_destination(root / name)
        require(path.is_relative_to(root) and path.stat().st_size <= 4_194_304, 'Source outside map limits')
        data = path.read_bytes()
        total += len(data)
        require(total <= 64 * 1024**2, 'Map input exceeds 64 MiB')
        stamps[name] = hashlib.sha256(data).hexdigest()
        if not verify and name in saved and saved[name][0] == stamps[name]:
            sections[name] = saved[name][1]
        else:
            pending[name] = data.decode('utf-8-sig')
    by_digest = defaultdict(list)
    for former, (stamp, entries) in saved.items():
        if former not in stamps:
            by_digest[stamp].append(entries)
    for name, rows in declarations(pending).items():
        old = defaultdict(list)
        prior = saved.get(name, (None, []))[1]
        if name not in saved and len(by_digest[stamps[name]]) == 1:
            prior = by_digest[stamps[name]][0]
        for _, kind, symbol, note in prior:
            old[kind, symbol].append(note)
        entries = sections[name] = []
        for line, kind, symbol in rows:
            symbol = ' '.join(symbol.split()).replace('|', '&#124;').replace('\x60', '&#96;')
            notes = old[kind, symbol]
            note = notes.pop(0) if notes else description(kind, symbol)
            entries.append((line, kind, symbol, note))
    result = [HEADER]
    for name in names:
        rows = sections[name]
        result += ['', '## ' + name, f'<!-- {stamps[name]} {row_key(rows)} -->']
        for line, kind, symbol, note in rows:
            result.append(f'- \x60{name}:{line}\x60 | {kind} | \x60{symbol}\x60 | {note}')
    return '\n'.join(result) + '\n'


def map_destination(root, inventory, baseline=None):
    """Use current tracker links and discovered files to resolve one authoritative map."""
    from sdlc_policy import tracker_rows, tracker_links, linked_document
    require(not inventory['partial'], 'Incomplete inventory. Map left unchanged')
    found = {root / name for name in inventory.get('maps', [])}
    previous = set((baseline or {}).get('row_keys', []))
    recent, existing, planned = set(), set(), set()
    unresolved = False
    for tracker, key, row in tracker_rows(root, inventory.get('trackers', [])):
        for label, link in tracker_links(row):
            if label != 'map checked':
                continue
            path = linked_document(root, tracker, link, pending_map=True)
            if baseline is not None and key not in previous:
                require(path is not None, 'Correct the current tracker map link')
                recent.add(path)
            if path is None:
                unresolved = True
            else:
                (existing if path.is_file() else planned).add(path)
    candidates = found | existing | recent
    if not candidates:
        candidates = planned
    require(candidates or not unresolved, 'Resolve the existing tracker map path before creating a map')
    require(len(candidates) <= 1, 'Multiple map locations. Reconcile the tracker and project map')
    target = next(iter(candidates), root / 'docs/CODE_MAP.md')
    return safe_destination(target)


def synchronize(root, inventory, target=None, verify=False):
    """Use the project's map and never replace foreign formats or incomplete inventories."""
    require(not inventory['partial'], 'Incomplete inventory. Map left unchanged')
    candidates = inventory.get('maps', [])
    require(len(candidates) <= 1, 'Multiple maps. Identify the authoritative project map')
    if target is None:
        target = map_destination(root, inventory)
    target = safe_destination(target)
    require(target.is_relative_to(root) and '..' not in target.parts and target.suffix.lower() == '.md',
            'Map must be a Markdown file inside the project')
    if candidates:
        require(target == root / candidates[0], 'Tracker and discovered map disagree')
    require(not target.exists() or target.stat().st_size <= 4194304, 'Map exceeds 4 MiB')
    expected = digest(target) if target.exists() else None
    body = target.read_text(encoding='utf-8-sig') if expected else ''
    saved = saved_sections(body)
    rendered = render(root, inventory['files'], saved, verify)
    for name, stamp in inventory['files'].items():
        if Path(name).suffix.lower() in SUPPORTED:
            stat = safe_destination(root / name).stat()
            require([stat.st_mtime_ns, stat.st_size] == stamp, 'Source changed during mapping')
    require(len(rendered.encode('utf-8')) <= 4194304, 'Map exceeds 4 MiB')
    if rendered != body:
        require(not verify, 'Project map missing or stale')
        atomic_write(target, rendered.encode('utf-8'), expected)
    return target


def main():
    from sdlc_policy import snapshot
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        print(synchronize(root, snapshot(root), verify=args.check))
        return 0
    except InvalidSources as exc:
        print('Mapping incomplete. Correct syntax in', ', '.join(exc.args), file=sys.stderr)
        raise SystemExit(1) from exc
    except (OSError, ValueError, SyntaxError, RecursionError, subprocess.SubprocessError) as exc:
        print('Mapping incomplete:', str(exc) if type(exc) is ValueError else type(exc).__name__, file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == '__main__':
    raise SystemExit(main())
