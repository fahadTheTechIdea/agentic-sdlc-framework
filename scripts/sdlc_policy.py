"""Offline request routing and policy checks. Never execute project content."""
import ast
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
import re
import os

from code_map import python_symbols
from wizard_core import redirected

RULES = (
    "verify actual environment", "separate environment rules and reuse resources",
    "class and function map", "SOLID", "replaceable components", "shared Domain Logic Data",
    "localization", "exceptions and operational services", "bounded log and audit retention",
    "minimal real tests", "impact-based checks", "fix root cause without fallbacks",
    "local testing and GitHub permissions", "online research for new features",
    "plan first and maintain one master tracker",
    "review specification and design against plan and map before code",
)
SOURCE = {'.py', '.cs', '.fs', '.js', '.ts', '.tsx', '.jsx', '.vue', '.go', '.java', '.kt',
          '.swift', '.gd', '.cpp', '.h', '.rs', '.rb', '.php', '.dart', '.razor', '.cshtml',
          '.css', '.html', '.xaml', '.sh', '.ps1', '.csproj', '.sql', '.resx',
          '.c', '.cc', '.cxx', '.hpp', '.m', '.mm', '.kts', '.scala', '.lua', '.vb', '.vbproj',
          '.fsproj', '.mjs', '.cjs', '.mts', '.cts', '.svelte', '.scss', '.bash', '.psm1',
          '.ex', '.exs', '.r', '.zig', '.uproject', '.tscn', '.tres', '.gdshader', '.gdshaderinc', '.gdextension'}
SKIP = {'.git', '.sdlc', '.agentic-framework', '.venv', 'venv', 'node_modules', 'bin', 'obj',
        'dist', 'build', '.next', '.nuxt', '.angular', 'coverage', 'vendor', '.vs', '.godot', '__pycache__', '.claude', '.codex', '.agents', '.idea'}
SIGNALS = {
    'identity': r'beep[. _-]?identity|login|log[ -]?out|sign[ -]?(in|up|out)|identityserver|oauth|oidc|registration|password|mfa|تسجيل الدخول',
    'security': r'security|authoriz|permission|authenticat|session|tenant|asp\.?net|\.csproj|حماية',
    'publishing': r'publish|submission|app store|play store|google play|release readiness|متجر',
    'localization': r'locale|translat|locali[sz]|language|\.resx|ترجم',
    'operations': r'audit|notification|logging|retention|exception',
    'architecture': r'domain|architecture|database|migration|refactor|shared contract|schema',
    'game': r'\bgames?\b|\.uproject|\bunity\b|لعبة',
    'godot': r'\b(?:godot(?:4)?|gdscript|gdextension|animationtree|packedscene)\b|\bexport_presets\.cfg\b|\.(?:gd|tscn|tres|gdshader|gdshaderinc|gdextension)\b|غودوت|جودوت',
}


def source_path(path):
    path = Path(path)
    return path.suffix.lower() in SOURCE or path.name.lower() in ('project.godot', 'export_presets.cfg')


def godot_project(root):
    project = root / 'project.godot'
    return not redirected(project) and project.is_file()


def specialist_skills(areas):
    return [skill for area, skill in (('godot', 'sdlc-godot'), ('identity', 'sdlc-beep-identity'))
            if area in areas]


def signals(text):
    return {key for key, pattern in SIGNALS.items() if re.search(pattern, text, re.I)}


def route(prompt, context=(), previous=None):
    """Return skill IDs and checks, never text from the project or prompt."""
    text = ' '.join(prompt.lower().split())
    no_writes = bool(re.search(
        r"\b(?:read[ -]only|no (?:file )?(?:edits|writes|changes)|(?:do not|don['’]?t|never) (?:edit|write|modify|change) (?:any |the )?(?:files|anything|code)|without (?:making changes|editing files))\b", text))
    continuing = bool(re.match(r'^(?:please )?(?:continue|resume|keep going|go on|تابع|كمل)\b', text))
    if no_writes or re.search(r'\b(plan only|design only|(?:do not|don.t|dont) (?:implement|edit|modify files|change (?:files|code|anything))|no edits|no changes|without (?:making changes|editing files))\b|خطة فقط', text):
        intent = 'plan'
    elif continuing and previous and previous.get('intent') in ('plan', 'review') and not re.search(
            r'\b(?:implement|build|edit|apply|start coding)\b', text):
        intent = previous['intent']
        no_writes = previous.get('no_writes') is True
    elif re.match(r'^(?:please )?(?:plan|design|(?:create|write|make) (?:a |the )?(?:plan|roadmap))\b', text) and not re.search(
            r'\b(?:and|then) (?:implement|build|fix|code|update)\b', text):
        intent = 'plan'
    elif re.match(r'^(please )?(review|inspect|audit|explain|why|assess|diagnose|راجع|اشرح)\b', text) and not re.search(
            r'\b(?:and|then) (?:fix|implement|update|build|repair)\b', text):
        intent = 'review'
    elif re.search(r'\b(fix|bug|broken|crash|debug|regression|failing|fails|error|repair)\b|doesn.t work|أصلح|اصلح|خطأ', text):
        intent = 'fix'
    elif re.search(r'\b(plan|specification|roadmap|design)\b|خطط|خطة', text) and not re.search(r'\b(implement|build|code|update|modify|change|refactor|improve|add|extend)\b', text):
        intent = 'plan'
    elif re.search(r'\b(create|build|start|scaffold|new)\b.*\b(app|application|project|game|website|service|library|api)\b|أنشئ|انشئ', text):
        intent = 'create'
    elif re.search(r'\b(implement|change|improve|update|modify|add|extend|refactor|feature|optimize|make|upgrade)\b|أضف|عدل|حدّث', text):
        intent = 'feature'
    elif continuing:
        intent = 'resume'
    else:
        intent = 'inspect'
    new_behavior = bool(re.search(
        r'\b(?:add|introduce|enable|support|implement|integrate|build|create|extend|new features?|new capability|allow users to|let users|users can|users should|introducing|adding)\b|أضف|اضف|ميزة جديدة|دعم جديد', text))
    if intent == 'fix':
        new_behavior = bool(re.search(
            r'\b(?:add|introduce|enable|integrate|extend|new features?|new capability|and (?:build|implement|create|support))\b|أضف|اضف|ميزة جديدة', text))
    addition = new_behavior or bool(re.search(r'\b(?:i want|we need|features?)\b', text))
    if addition and intent == 'inspect':
        intent = 'feature'
    research = intent in ('create', 'feature') or (intent in ('plan', 'fix') and addition)
    if intent == 'fix':
        research = new_behavior
    if intent == 'plan' and not re.search(r'\b(?:fix|repair|bug|refactor|migration)\b', text):
        research = True
    if not addition and re.search(r'\b(?:refactor|rename|format|cleanup|clean up|typo|readme|documentation|dependencies)\b', text):
        research = False
    if previous and continuing:
        research = research or previous.get('research') is True
    design_review = intent == 'create' or (intent in ('feature', 'fix', 'plan') and new_behavior)
    if intent == 'feature' and not re.search(r'\b(?:update|modify|change|improve|refactor|optimize|upgrade|existing)\b', text):
        design_review = True
    if previous and continuing:
        design_review |= previous.get('design_review') is True
    research = research or design_review
    detected = signals(text)
    # A new project may have a plan but no files yet. Retain recognized
    # topics for direct references to that work, never tool permissions.
    if (previous and 'godot' in previous.get('areas', ()) and
            re.fullmatch(r'(?:please )?(?:continue and )?(?:fix|implement|build|update|review|repair|debug) '
                         r'(?:this|it|that|the plan)[.!?]*|(?:أصلح|اصلح|نفذ) هذا[.!?]*', text)):
        detected.update(set(previous['areas']) & SIGNALS.keys())
    if previous and continuing and intent in ('resume', 'plan', 'review'):
        detected.update(previous['areas'])
    if intent == 'resume' or (intent == 'fix' and re.fullmatch(
            r'(?:please )?(?:fix|repair|debug|أصلح|اصلح)(?: (?:this|it|that|هذا|the bug|this bug))?[.!?]*', text)):
        detected.update(set(context) & SIGNALS.keys())
    detected.update(set(context) & {'game', 'godot', 'security'})
    major = bool(re.search(r'\b(major (update|change|upgrade|release|migration)|breaking change|cross-system migration|full rewrite)\b', text))
    if re.search(r"\b(?:no|not|never|without|isn['’]?t) (?:a |any )?(?:major|breaking|full rewrite|cross-system)", text):
        major = False
    skills = ['sdlc-orch', 'sdlc-orchestrator']
    if research or intent in ('create', 'feature', 'plan'):
        skills += ['sdlc-specification', 'sdlc-architecture', 'sdlc-planning']
    elif intent == 'fix' or 'architecture' in detected:
        skills += ['sdlc-architecture']
    if intent == 'resume':
        skills += ['sdlc-handoff']
        if previous:
            skills += previous['skills']
    written_plan = intent in ('plan', 'create', 'feature') or research or major
    if intent == 'fix':
        written_plan |= bool(re.search(
            r'\b(?:multi[ -]?step|multiple steps|several steps|in stages|across|then|update|modify|change|feature update|and (?:fix|repair|migrate|refactor))\b|عدة خطوات', text))
        skills.append('sdlc-planning')
    if previous and continuing:
        written_plan |= previous.get('written_plan') is True
    skills.extend(specialist_skills(detected))
    if intent in ('fix', 'feature', 'create'):
        skills.append('sdlc-implementation')
    skills.append('sdlc-verification')
    if major or intent in ('create', 'review') or 'identity' in detected or ('security' in signals(text) and intent in ('fix', 'feature')):
        skills.append('sdlc-review-cycle')
    skills.append('sdlc-handoff')
    return dict(intent=intent, no_writes=no_writes, design_review=design_review, research=research, written_plan=written_plan, skills=list(dict.fromkeys(skills)), areas=sorted(detected),
                scope='major' if major else 'focused', rules=list(RULES))


def landmarks(files):
    """Summarize architectural and operational filename signals without retaining file contents."""
    terms = ('domain', 'logic', 'data', 'service', 'audit', 'notification', 'localiz', 'resource',
             'identity', 'test', 'migration', 'controller', 'engine')
    return [term for term in terms if any(term in name.lower() for name in files)]


def tracker_rows(root, trackers):
    """Yield tracker row fingerprints and transient Markdown without persisting text."""
    for name in trackers:
        path = root / name
        if not path.is_file() or path.stat().st_size > 2_097_152 or redirected(path):
            continue
        for row in path.read_text(encoding='utf-8-sig').splitlines():
            if '[map checked](' in row.lower():
                yield path, hashlib.sha256(row.strip().encode()).hexdigest(), row


def linked_document(root, tracker, link, pending_map=False):
    """Resolve a nonempty local Markdown document inside the active project."""
    if not link or Path(link).anchor or ':' in link or '\x00' in link:
        return None
    path = Path(os.path.abspath(tracker.parent / link))
    if (not path.is_relative_to(root) or path == tracker or path.suffix.lower() != '.md'
            or any(redirected(parent) for parent in (path, *path.parents) if parent.is_relative_to(root))):
        return None
    if (pending_map and path.name.lower() == 'code_map.md' and not path.exists()
            and not set(path.relative_to(root).parts) & SKIP):
        return path
    if path.is_file() and 0 < path.stat().st_size <= 4_194_304 and path.read_bytes().strip():
        return path
    return None


def reviewed_design(root, tracker, links, mapping, plan):
    """Check structural review evidence only. Semantic agreement needs agent review."""
    spec = linked_document(root, tracker, links.get('spec'))
    design = linked_document(root, tracker, links.get('design reviewed'))
    if not spec or not design:
        return False
    documents = (mapping, plan, spec, design, tracker)
    if len({(p.stat().st_dev, p.stat().st_ino) for p in documents}) != len(documents):
        return False
    if design.stat().st_mtime_ns < max(spec.stat().st_mtime_ns, plan.stat().st_mtime_ns):
        return False
    text = design.read_text(encoding='utf-8-sig')
    parts = re.split(r'^## Plan and map review[ \t]*$', text, flags=re.M)
    if len(parts) != 2 or not parts[0].strip() or not spec.read_text(encoding='utf-8-sig').strip():
        return False
    section = parts[1].split('\n## ', 1)[0].strip().splitlines()
    return (len(section) >= 2 and section[-1].strip() == 'Decision: ready'
            and not any(line.strip().startswith('Decision:') for line in section[:-1]))


def planning_check(root, baseline, current, required, design_review=False, repair_target=None):
    """Require new evidence for this work turn without executing project content."""
    for tracker, key, row in tracker_rows(root, current.get('trackers', [])):
        if key in baseline.get('row_keys', []):
            continue
        links = dict(re.findall(r'\[(map checked|plan|spec|design reviewed)\]\(([^)]+)\)', row, re.I))
        links = {label.lower(): path.strip('<>') for label, path in links.items()}
        mapping = linked_document(root, tracker, links.get('map checked'))
        if not mapping and repair_target and not design_review:
            proposed = linked_document(root, tracker, links.get('map checked'), pending_map=True)
            if proposed == repair_target:
                mapping = proposed
        if not mapping:
            continue
        plan = linked_document(root, tracker, links.get('plan'))
        if plan and plan != mapping:
            if design_review and not reviewed_design(root, tracker, links, mapping, plan):
                continue
            return mapping, None
        if not required and not design_review and re.search(r'\bsingle-step\b', row, re.I):
            return mapping, None
    issue = 'Update the master tracker row with [Map checked](path) and [Plan](path) before coding.'
    if design_review:
        issue += (' After planning, link distinct [Spec](path) and [Design reviewed](path) documents. '
                  'Resolve conflicts and finish the SDD Plan and map review section with Decision: ready. '
                  'Re-review after plan or specification changes.')
    elif not required:
        issue += ' For a one-step repair write single-step instead of the plan link.'
    return None, issue


def snapshot(root):
    """Bounded local metadata inventory. Keep only relative source names and stamps."""
    files, areas, markers = {}, set(), set()
    if root == Path.home() or root == root.parent:
        return dict(files={}, areas=[], markers=[], partial=True)
    # A large import or asset folder can exhaust the bounded walk first.
    if godot_project(root):
        areas.add('godot')
    trackers, maps = [], []
    for name in ('plans/enhancements/MASTER_TRACKER.md', 'MASTER_TRACKER.md', 'docs/MASTER_TRACKER.md'):
        candidate = root / name
        if not any(redirected(p) for p in (candidate, *candidate.parents) if p.is_relative_to(root)) and candidate.is_file():
            trackers.append(name)
    stack = [root]
    count = 0
    while stack:
        parent = stack.pop()
        with os.scandir(parent) as entries:
            for entry in entries:
                count += 1
                if count > 6000:
                    return dict(files=files, areas=sorted(areas), markers=sorted(markers), partial=True,
                                trackers=trackers, row_keys=[key for _, key, _ in tracker_rows(root, trackers)])
                path = Path(entry.path)
                if entry.name in SKIP or redirected(path):
                    continue
                if entry.is_dir(follow_symlinks=False):
                    stack.append(path)
                    continue
                if not entry.is_file(follow_symlinks=False):
                    continue
                if entry.name.lower() == 'code_map.md':
                    maps.append(path.relative_to(root).as_posix())
                if len(trackers) < 16 and path.suffix.lower() == '.md':
                    name = path.relative_to(root).as_posix()
                    recognized = 'tracker' in path.stem.lower() or path.stem.lower() in ('tasks', 'backlog', 'roadmap')
                    if not recognized:
                        with path.open('rb') as document:
                            recognized = document.read(64).removeprefix(b'\xef\xbb\xbf').startswith(b'<!-- sdlc:master -->')
                    if recognized and name not in trackers:
                        trackers.append(name)
                if entry.name.lower() in ('master_tracker.md', 'handoff.md', 'code_map.md',
                                          'agents.md', 'claude.md', 'project.godot', 'package.json'):
                    markers.add(entry.name.lower())
                if source_path(path):
                    areas.update(signals(entry.name))
                    stat = entry.stat(follow_symlinks=False)
                    files[path.relative_to(root).as_posix()] = [stat.st_mtime_ns, stat.st_size]
    return dict(files=files, areas=sorted(areas), markers=sorted(markers), partial=False,
                maps=maps, trackers=trackers, row_keys=[key for _, key, _ in tracker_rows(root, trackers)])


def requested_operations(text):
    '''Classify explicit requests separately. Never grant permissions from a file or tool result.'''
    text = text.lower().strip()
    if re.search(r"\b(?:no|not|never|don['’]?t|avoid|without)\s+(?:\w+\s+){0,2}(?:push|github|remote|actions|workflow|run)", text):
        if re.fullmatch(r'(?:ok |please )?push [^.\n;]+ without (?:running )?(?:any )?github actions[.!]?', text):
            return ['push']
        return []
    prefix = r'^(?:ok[ ,]+)?(?:please )?'
    if re.match(prefix + r'(?:git )?push\b', text) and re.search(
            r'\bgit push\b|\b(?:github|origin|branch|commits?|repo|repository|master|main|changes|updates?|this|it)\b', text) and not re.search(
            r'\bpush (?:back|(?:this |the )?button|notifications?|alerts?|messages?)\b', text):
        return ['push']
    if re.match(prefix + r'(?:run|trigger|dispatch|rerun) (?:the )?(?:github actions?|github workflow)\b', text):
        return ['actions']
    if re.match(prefix + r'(?:read|check|inspect|search|fetch|clone)\b.*(?:github|remote repo\b)', text):
        return ['read']
    if re.match(prefix + r'(?:create|update|merge|open)\b.*github (?:issue|pull request|pr)\b', text):
        return ['remote']
    return []


def tool_policy(tool, command, scope):
    """Recognize common direct tool calls. Never grant permission on the host's behalf."""
    name = tool.lower()
    shell = name in {'bash', 'powershell', 'shell', 'exec_command', 'shell_command', 'terminal'}
    cmd = command.lower() if shell else ''
    if re.search(r'[;&|\n]', cmd) and re.search(r'\bgh(?:\.exe)?\s+|github(?:usercontent)?\.com|\bgit(?:\.exe)?\b[^;&|\n]*\b(?:push|fetch|pull|clone|ls-remote)\b', cmd):
        return 'compound'
    if ('github' in name or re.search(r'\bgh(?:\.exe)?\b|github\.com', cmd)) and re.search(
            r'(?:workflow|actions/|rerun|gh(?:\.exe)? run)', name + ' ' + cmd):
        return 'actions'
    if re.search(r'\bgit(?:\.exe)?\b[^;&|\n]*\bpush\b', cmd) or ('github' in name and 'push' in name):
        return 'push'
    if 'github' in name or re.search(r'\bgh(?:\.exe)?\s+|github\.com|githubusercontent\.com|\bgit(?:\.exe)?\b[^;&|\n]*\b(push|fetch|pull|clone|ls-remote)\b', cmd):
        if re.search(r'\bgit(?:\.exe)?\s+(?:fetch|clone|ls-remote)\b|\bgh\s+(?:search|(?:repo|pr|issue) (?:view|list))\b', cmd) or (
            'github' in name and re.search(r'_(?:fetch|get|search|list)(?:_|$)', name)
        ):
            return 'read'
        return 'remote'
    if scope != 'major':
        for part in re.split(r'[;&|\n]', cmd):
            line = part.strip()
            if re.fullmatch(r'python(?:3(?:\.\d+)?)? -m unittest(?: discover)?(?: (?:-[vqfb]+|-s \S+|-t \S+))*', line):
                return 'full'
            if re.fullmatch(r'(?:(?:python3? -m )?pytest|npm (?:run )?test|go test \./\.\.\.|cargo test)(?: (?:-\S+|\.|tests?/?))*', line):
                return 'full'
            if re.match(r'dotnet test\b', line) and not re.search(r'(?:--filter|--project|--test-case-filter)(?:=|\s+)\S+|\.\w+proj\b', line):
                return 'full'
    if re.search(r'\b(?:drop\s+database|create\s+database|dotnet\s+new|createdb)\b', cmd):
        return 'resource'
    return None


def push_risk(root, command):
    """Only treat an identifiable project with manual-only local workflows as clear."""
    if re.search(r'(?:^|\s)(?:-C|--git-dir|--work-tree)(?:\s|=)|[;&|\n]', command):
        return True
    while not (root / '.git').exists():
        if root == root.parent:
            return True
        root = root.parent
    folder = root / '.github/workflows'
    if redirected(folder.parent) or redirected(folder):
        return True
    if not folder.exists():
        return False
    for path in folder.iterdir():
        if path.suffix.lower() not in ('.yaml', '.yml'):
            continue
        if redirected(path) or not path.is_file() or path.stat().st_size > 262144:
            return True
        lines = [row.rstrip() for row in path.read_text(encoding='utf-8-sig').splitlines()
                 if row.strip() and not row.lstrip().startswith('#')]
        headers = [i for i, row in enumerate(lines) if re.match(r"""^['"]?on['"]?\s*:""", row)]
        if len(headers) != 1:
            return True
        i = headers[0]
        if lines[i] in ('on: workflow_dispatch', 'on: [workflow_dispatch]'):
            continue
        if lines[i] != 'on:' or i + 1 >= len(lines) or not re.fullmatch(r' +workflow_dispatch:', lines[i + 1]):
            return True
        indent = len(lines[i + 1]) - len(lines[i + 1].lstrip())
        for row in lines[i + 2:]:
            if not row.startswith(' '):
                break
            if len(row) - len(row.lstrip()) <= indent:
                return True
    return False


def test_status(command, result):
    """Recognize completed local runner results only. Unclear results remain unverified."""
    if not re.match(r'^\s*(?:python(?:3(?:\.\d+)?)? -m (?:pytest|unittest)|pytest|dotnet test|npm (?:run )?test|go test|cargo test)\b', command, re.I):
        return None
    if re.search(r'[;&|\n]|\$\(|\x60', command):
        return 'unknown'
    output = result if isinstance(result, str) else ''
    code = None
    if isinstance(result, dict):
        code = result.get('exit_code', result.get('exitCode'))
        output = '\n'.join(str(result.get(k, '')) for k in ('stdout', 'stderr', 'output'))
        if result.get('interrupted') or result.get('is_error'):
            return 'failed'
    if code is not None and (type(code) is not int or code != 0):
        return 'failed'
    if re.search(r'(?:exit code|exit_code)[: ]+[1-9]|\b(?:failed|errors?):\s*[1-9]|[1-9]\d* (?:failed|errors?)\b|^FAIL\b', output, re.I | re.M):
        return 'failed'
    if re.search(r'\b(?:FAIL|ERROR|FAILED|FAILURES|ERRORS)\b|[1-9]\d* failed\b|Failed:\s*[1-9]|^not ok\b', output, re.M):
        return 'failed'
    if re.search(r'Ran 0 tests|no tests (?:ran|found|to run)|no test files|collected 0 items', output, re.I):
        return 'unknown'
    counts = re.search(r'Ran (\d+) tests?[\s\S]*OK \(skipped=(\d+)\)', output)
    if counts and counts[1] == counts[2]:
        return 'unknown'
    if re.search(r'\bRan [1-9]\d* tests?\b[\s\S]*\bOK\b|[1-9]\d* passed\b|Passed:\s*[1-9]\d*|Tests:\s+[1-9]\d* passed|^ok\s+\S+', output, re.M):
        return 'observed'
    return 'unknown'


def source_checks(root, changed, mapping=None):
    """Validate changed Python declarations and identify silent handlers for review."""
    issues = set()
    if mapping is None:
        mapping = root / 'docs/CODE_MAP.md'
    if any(redirected(p) for p in (mapping, mapping.parent)):
        return ['linked symbol map requires review']
    body = ''
    if mapping.is_file() and mapping.stat().st_size <= 4_194_304:
        body = mapping.read_text(encoding='utf-8-sig')
    if any(name.lower().endswith('.py') for name in changed) and not body:
        issues.add('verify the project symbol map location and coverage')
    entries = defaultdict(Counter)
    for row in body.splitlines():
        fields = row.removeprefix('- ').split('|', 3)
        if len(fields) != 4:
            continue
        location, kind, symbol, description = (field.strip(' \x60') for field in fields)
        file, _, line = location.rpartition(':')
        if line.isdecimal():
            entries[file][line, kind, symbol, bool(description)] += 1
    for name in changed:
        path = root / name
        if path.suffix.lower() != '.py':
            issues.add('review non-Python map and error handling with project tools')
            continue
        if not path.is_file():
            if name in entries:
                issues.add('removed Python file still in map')
            continue
        if path.stat().st_size > 1_048_576 or not path.resolve().is_relative_to(root):
            issues.add('large or redirected source requires review')
            continue
        try:
            code = path.read_text(encoding='utf-8-sig')
            tree = ast.parse(code)
        except (SyntaxError, UnicodeError):
            issues.add('Python syntax or encoding failure')
            continue
        if any(isinstance(n, ast.ExceptHandler) and any(
                isinstance(s, ast.Return) and isinstance(s.value, ast.Constant) for s in n.body)
                for n in ast.walk(tree)):
            issues.add('review constant return from an exception handler')
        if any(isinstance(n, ast.ExceptHandler) and all(isinstance(s, ast.Pass) for s in n.body)
               for n in ast.walk(tree)):
            issues.add('silent Python exception handler')
        expected = Counter((str(line), kind, symbol, True) for line, kind, symbol in python_symbols(code))
        if entries[name] != expected:
            issues.add('missing, stale or duplicate Python map entries')
    return sorted(issues)
