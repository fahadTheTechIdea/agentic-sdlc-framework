"""Validate framework structure and optional evidence/RACI records without dependencies."""
import argparse
import ast
import hashlib
from datetime import datetime
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from sync_adapters import metadata, sync
from agent_eval import load_cases
from code_map import check_map
from review_cycle import starter_files
from wizard_core import inside_file, load_catalog
from managed_hooks import release_files


def required_string(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected a nonempty string")


def load_json(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def validate_evidence(path, version):
    data = load_json(path)
    if data.get("framework_version") != version:
        raise ValueError("evidence framework_version mismatch")
    checks = data.get("checks")
    if not isinstance(checks, list) or not checks:
        raise ValueError("evidence checks must be a nonempty array")
    seen = set()
    for check in checks:
        if not isinstance(check, dict):
            raise ValueError("check must be an object")
        required_string(check.get("id"), "check id")
        if check["id"] in seen:
            raise ValueError("duplicate check id")
        seen.add(check["id"])
        required_string(check.get("claim"), "claim")
        limits = check.get("limitations")
        if not isinstance(limits, list) or any(not isinstance(x, str) or not x.strip() for x in limits):
            raise ValueError("limitations must be an array of nonempty strings")
        status = check.get("status")
        if status not in ("verified", "failed", "not_run"):
            raise ValueError("invalid evidence status")
        if status == "not_run":
            if not limits or check.get("exit_code") is not None:
                raise ValueError("not_run needs limitations and no exit code")
            continue
        if not isinstance(check.get("revision"), str) or not re.fullmatch(r"[0-9a-f]{40}", check["revision"]):
            raise ValueError("executed check needs a full revision SHA")
        for field in ("timestamp", "environment", "scope", "command"):
            required_string(check.get(field), field)
        stamp = datetime.fromisoformat(check["timestamp"].replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("timestamp needs a time zone")
        code = check.get("exit_code")
        if type(code) is not int or (status == "verified") != (code == 0):
            raise ValueError("evidence status and exit code disagree")
        inside_file(path.parent, check.get("output"))
    return data


def validate_raci(path):
    data = load_json(path)
    roles = data.get("roles")
    if not isinstance(roles, dict) or not roles:
        raise ValueError("roles must be a nonempty object")
    for role_id, role in roles.items():
        required_string(role_id, "role id")
        if not isinstance(role, dict) or role.get("kind") not in ("human", "role", "agent"):
            raise ValueError("invalid role kind")
        required_string(role.get("name"), "role name")
    rows = data.get("assignments")
    if not isinstance(rows, list) or not rows:
        raise ValueError("assignments must be a nonempty array")
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("assignment must be an object")
        required_string(row.get("id"), "assignment id")
        required_string(row.get("deliverable"), "deliverable")
        if row["id"] in seen:
            raise ValueError("duplicate assignment id")
        seen.add(row["id"])
        for kind in ("R", "A", "C", "I"):
            values = row.get(kind)
            if not isinstance(values, list) or any(not isinstance(x, str) or x not in roles for x in values):
                raise ValueError(f"{kind}: unregistered role or invalid array")
            if len(values) != len(set(values)):
                raise ValueError(f"{kind}: duplicate role")
        if not row["R"] or len(row["A"]) != 1:
            raise ValueError("each assignment needs responsible executors and exactly one accountable role")
        if roles[row["A"][0]]["kind"] == "agent":
            raise ValueError("an agent cannot be the accountable decision owner")


def validate_links(root, path, installed=None):
    errors = []
    body = path.read_text(encoding="utf-8")
    document = path.relative_to(root).as_posix()
    if installed is not None and document in installed:
        # Command examples can be fenced or inline. Only inspect the script operand.
        command = (r'(?i)\b(?:python(?:3(?:\.\d+)?)?|py)(?:\.exe)?(?:[ \t]+-[\w.]+)*[ \t]+'
                   r'''(?:"([^"\n]+\.py)"|'([^'\n]+\.py)'|([^\s\x60"']+\.py)\b)''')
        for match in re.finditer(command, body):
            script = next(value for value in match.groups() if value)
            if not re.search(r'(?:^|[\\/])scripts[\\/]', script, re.I):
                continue
            relative = re.sub(r'^(?:KIT|\.agentic-framework)/', '', script)
            if not relative.startswith('scripts/') or relative not in installed:
                errors.append(f'{document}: invalid installed script reference {script}')
    # Ignore fenced examples before extracting document and instruction references.
    body = re.sub(r"(?ms)^```[^\n]*\n.*?^```[^\n]*$", "", body)
    body = re.sub(r"(?ms)^ {0,3}~~~[^\n]*\n.*?^ {0,3}~~~[^\n]*$", "", body)
    if installed is not None and document in installed:
        locations = r'(?:core|templates|scripts|skills|workflows|wizard|security|docs)'
        for reference in re.findall(r'\x60([^\x60\n]+)\x60', body):
            if re.fullmatch(r'(?:~|%USERPROFILE%)[\\/](?:\.sdlc(?:[\\/](?:INSTRUCTIONS\.md|\.install-lock|'
                            r'(?:framework|managed)[\\/]?)?)?|\.(?:codex|claude)/(?:skills(?:/sdlc-orch/SKILL\.md)?)?)',
                            reference):
                continue  # Host discovery, personal instructions and installer state.
            if document == 'README.md' and reference == '/usr/bin/python3':
                continue  # System interpreter, outside the framework inventory.
            if document == 'docs/BEEP_IDENTITY.md' and re.fullmatch(
                    r'/account/(?:login|register|logout|backchannel-logout)(?:\?\S+)?', reference):
                continue  # Application HTTP routes.
            if ((document.startswith('skills/sdlc-blender/') or document == 'templates/MODEL_MAP.md')
                    and reference.startswith('//') and not re.search(
                        rf'/{locations}/', reference, re.I)):
                continue  # Blender resolves // relative to the owning .blend file.
            if re.match(r'^(?:[A-Z]:[\\/]|file:|[/\\]{2}[^/\\]|/[^/]+/|~[\\/]|(?:\$\{?(?:HOME|USERPROFILE)\}?|%USERPROFILE%)[\\/])', reference, re.I):
                errors.append(f'{document}: machine-specific reference {reference}')
                continue
            if not re.fullmatch(rf'{locations}[\\/][^<>]+\.\w+', reference, re.I):
                continue
            if reference in ('docs/MODEL_MAP.md', 'docs/CODE_MAP.md'):
                continue  # These maps belong to the active application.
            if reference not in installed:
                errors.append(f'{document}: missing installed resource {reference}')
    body = re.sub(r"`+[^`\n]*`+", "", body)
    # Single-line destinations, including a balanced parenthesis pair in filenames.
    destination = r"(<[^>\n]+>|(?:[^\s()<>]|\([^\s()]*\))+)"
    title = r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*"""
    inline = r"\[[^\]\n]*\]\([ \t]*" + destination + title + r"\)"
    definition = r"^ {0,3}\[[^\]\n]+\]:[ \t]*" + destination + title + r"$"
    for match in re.finditer(inline + "|" + definition, body, re.M):
        link = (match[1] or match[2]).strip("<>")
        try:
            parsed = urlsplit(link)
            if (parsed.scheme in ('http', 'https') and parsed.netloc) or parsed.scheme == 'mailto':
                continue
            if link.startswith('#'):
                continue
            if (parsed.scheme or parsed.netloc or not parsed.path or link.startswith(('/', '~'))
                    or re.search(r'%(?![a-fA-F0-9]{2})|%2[fF]|%5[cC]', parsed.path)):
                raise ValueError('expected a relative framework reference')
            decoded = unquote(parsed.path, errors='strict')
            if decoded.startswith(('/', '~')) or '\\' in decoded or ':' in decoded:
                raise ValueError('expected a relative framework reference')
            folder = path.parent.relative_to(root).as_posix()
            resource = inside_file(root, f"{folder}/{decoded}", document_link=True)
            relative = resource.relative_to(root.resolve()).as_posix()
            if installed is not None and document in installed and relative not in installed:
                errors.append(f'{document}: missing installed resource {relative}')
        except (ValueError, OSError) as exc:
            errors.append(f"{path.relative_to(root)}: broken or escaping link {link}: {exc}")
    return errors


def validate(root):
    errors = []
    try:
        manifest = load_json(root / "framework.json")
        version = (root / "VERSION").read_text(encoding="utf-8").strip()
        if manifest.get("version") != version or not re.fullmatch(r"\d+\.\d+\.\d+", version):
            raise ValueError("VERSION and manifest must agree on a semantic version")
        files = manifest.get("required_files")
        skills = manifest.get("skills")
        if not isinstance(files, list) or not files or any(not isinstance(x, str) for x in files):
            raise ValueError("required_files must be a nonempty string array")
        if not isinstance(skills, list) or not skills or any(not isinstance(x, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", x) for x in skills):
            raise ValueError("skills must be a nonempty valid-name array")
        if len(set(files)) != len(files) or len(set(skills)) != len(skills):
            raise ValueError("duplicate manifest entries")
        installed = set(release_files(root))
        for relative in files:
            try:
                if not inside_file(root, relative).read_bytes().strip():
                    errors.append(f"empty required file: {relative}")
            except (OSError, ValueError) as exc:
                errors.append(str(exc))
        registered = {f"skills/{name}/SKILL.md" for name in skills}
        actual = {p.relative_to(root).as_posix() for p in (root / "skills").glob("*/SKILL.md")}
        if registered != actual:
            errors.append("canonical skill inventory differs from manifest")
        for name in skills:
            if metadata(inside_file(root, f"skills/{name}/SKILL.md"))[0] != name:
                errors.append(f"skill name mismatch: {name}")
        folder = "skills/references/superpowers/"
        lock = load_json(inside_file(root, folder + "source.json"))
        sources = {f[len(folder):] for f in files if f.startswith(folder)} - {"source.json"}
        if (set(lock["files"]) != sources or not re.fullmatch("[0-9a-f]{40}", lock["commit"])
                or lock["license"] != "MIT" or lock["repository"] != "https://github.com/obra/superpowers"):
            errors.append("Invalid upstream inventory")
        for name, entry in lock["files"].items():
            content = inside_file(root, folder + name).read_text(encoding="utf-8")
            if hashlib.sha256(content.encode()).hexdigest() != entry["sha256"]:
                errors.append(f"Upstream reference drift: {name}")
        errors.extend(sync(root, check=True))
        errors.extend(check_map(root))
        rules = (root / "core/GLOBAL_INSTRUCTIONS.md").read_text(encoding="utf-8")
        section = rules.partition("## Mandatory development rules")[2].partition("## Delivery")[0].strip()
        standalone = (root / "skills/sdlc-orch/SKILL.md").read_text(encoding="utf-8")
        if not section or section not in standalone:
            errors.append("Mandatory development rules differ in standalone skill")
        numbers = re.findall(r"^(\d+)\. \*\*", section, re.M)
        expected = [str(i) for i in range(1, 17)]
        readme = inside_file(root, "README.md").read_text(encoding="utf-8")
        table = readme.partition("## Rules for every project")[2].split("\n## ", 1)[0]
        if numbers != expected or re.findall(r"^\| (\d+) \|", table, re.M) != expected:
            errors.append("Shared instructions and README must list rules 1 through 16 in order")
        policy = ast.parse(inside_file(root, "scripts/sdlc_policy.py").read_text(encoding="utf-8"))
        labels = [ast.literal_eval(node.value) for node in policy.body if isinstance(node, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == "RULES" for t in node.targets)]
        if len(labels) != 1 or len(labels[0]) != len(expected) or len(set(labels[0])) != len(expected):
            errors.append("Guard must expose one distinct report entry per rule")
        catalog = inside_file(root, "skills/CATALOG.md").read_text(encoding="utf-8")
        for name in skills:
            if catalog.count(f"[{name}]({name}/SKILL.md)") != 1:
                errors.append(f"Missing or duplicate catalog skill: {name}")
        for path in root.rglob("*.md"):
            if ".git" not in path.relative_to(root).parts:
                errors.extend(validate_links(root, path, installed))
        validate_evidence(root / "templates/EVIDENCE.json", version)
        validate_raci(root / "templates/RACI.json")
        load_cases(root / "evals/cases.json")
        load_catalog(root / "wizard/catalog.json")
        starter_files(root)
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as exc:
        errors.append(str(exc))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    for option in ("--evidence", "--raci"):
        parser.add_argument(option, type=Path, help="File relative to --root or an absolute project record")
    args = parser.parse_args()
    root = args.root.resolve()
    errors = validate(root)
    for kind, path in (("evidence", args.evidence), ("raci", args.raci)):
        if path is not None:
            try:
                record = path.resolve() if path.is_absolute() else inside_file(root, path.as_posix())
                if kind == "evidence":
                    validate_evidence(record, (root / "VERSION").read_text().strip())
                else:
                    validate_raci(record)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                errors.append(f"{kind}: {exc}")
    for error in errors:
        print(f"ERROR: {error}")
    if not errors:
        print("Framework structure, templates and adapters validated.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
