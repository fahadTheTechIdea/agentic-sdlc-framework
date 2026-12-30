"""Check the framework's one-line symbol map against first-party source."""
import ast
from collections import Counter
from pathlib import Path
import re


def python_symbols(source):
    def walk(node, scope="", parent=None):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                name = scope + child.name
                kind = "class" if isinstance(child, ast.ClassDef) else (
                    "method" if isinstance(parent, ast.ClassDef) else "function")
                yield child.lineno, kind, name
                yield from walk(child, name + ".", child)
            else:
                yield from walk(child, scope, parent)
    yield from walk(ast.parse(source))


def shell_symbols(source):
    # The two framework installers use these named function conventions.
    for line, text in enumerate(source.splitlines(), 1):
        match = re.match(r"^\s*(?:function\s+([\w-]+)|([\w-]+)\s*\(\)\s*\{)", text)
        if match:
            yield line, "function", match[1] or match[2]


def security_symbols(source):
    """Index this kit's single-level C# declarations, including contract methods."""
    owner = None
    for line, text in enumerate(source.splitlines(), 1):
        declaration = re.match(r"^public (?:static |sealed )?(class|record|interface|enum) (\w+)", text)
        if declaration:
            owner = declaration[2]
            yield line, declaration[1], owner
        elif owner:
            method = re.match(r"^    (?:(?:public|private|internal|static|async) )*[\w<>]+ (\w+)(?:<[^>]+>)?\(", text)
            if method and not text.lstrip().startswith(("return ", "throw ")):
                yield line, "method", owner + "." + method[1]


SCANNERS = {".py": python_symbols, ".ps1": shell_symbols, ".cjs": shell_symbols, ".sh": shell_symbols, ".cs": security_symbols}


def inventory(root):
    for folder in (root, root / "scripts", root / "tests", root / "security", root / "GeneralsCare"):
        paths = folder.iterdir() if folder == root else folder.rglob("*")
        for path in sorted(paths):
            if {"bin", "obj", "vendor"} & set(path.relative_to(root).parts):
                continue
            scan = SCANNERS.get(path.suffix)
            if scan and path.is_file() and not path.is_symlink():
                relative = path.relative_to(root).as_posix()
                for line, kind, name in scan(path.read_text(encoding="utf-8-sig")):
                    yield f"{relative}:{line}", kind, name


def check_map(root):
    expected = Counter(inventory(root))
    actual = Counter()
    errors = []
    rows = (root / "docs/CODE_MAP.md").read_text(encoding="utf-8").splitlines()
    app_map = root / "GeneralsCare/SYMBOLS.md"
    if app_map.is_file() and not app_map.is_symlink():
        rows.extend(app_map.read_text(encoding="utf-8").splitlines())
    for index, row in enumerate(rows, 1):
        if not row or row.startswith("#"):
            continue
        match = re.fullmatch(r"- \x60([^|]+:\d+)\x60 \| (class|method|function|record|interface|enum) \| \x60([^|]+)\x60 \| (.+)", row)
        if not match or not match[4].strip() or match[4].strip().lower() in {"todo", "tbd", "..."}:
            errors.append(f"CODE_MAP.md:{index}: malformed row or missing description")
            continue
        actual[match.groups()[:3]] += 1
    for key in expected - actual:
        errors.append(f"Missing map entry: {key}")
    for key in actual - expected:
        errors.append(f"Stale or duplicate map entry: {key}")
    return errors


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    problems = check_map(project)
    for problem in problems:
        print(problem)
    if not problems:
        print(f"Verified {len(list(inventory(project)))} class and function entries.")
    raise SystemExit(bool(problems))
