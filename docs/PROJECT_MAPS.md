# Automatic project maps

Every full installation since 1.5.0 includes the same map engine for Codex
and Claude Code. No per-project registration, extra skill, npm install or
parser download is needed. Restart the assistant and review its hooks after
an upgrade. Project pins and the standalone Markdown skill alone do not
install executable hooks.

## What happens on an implementation request

1. The agent checks the active project, existing tracker, class map and
   actual source for reusable work. It writes the tracker in the project
   before code. The tracker can link the default docs/CODE_MAP.md before
   that file exists. The full hooks initialize it when the tracker is
   edited or before a recognized direct source edit. Do not prefill a
   missing file with a hand-written map.
2. The engine scans first-party files recursively, including tests, in the
   working directory. It reads source as data without executing a project,
   importing its modules or restoring packages. It records relative paths,
   line numbers, kinds, qualified names and one-line descriptions.
3. Direct edits trigger synchronization. Stop reconciles detected changes,
   including shell writes. This is a hook workflow, not a file watcher.
   No synchronization occurs during read-only reviews or plan-only work.
4. File hashes avoid reparsing unchanged sections. A changed symbol list
   invalidates the section. Stable names retain edited descriptions in the
   same file. An unchanged file moved to a new path retains them when its
   prior digest is unique. Renames and changed signatures need review.
   Replace identifier-derived labels with concise behavioral descriptions.
   The agent still searches equivalent code and callers before additions.
   The engine does not decide semantic equivalence.

## Supported source

| Priority | Runtime on the assistant's PATH | Coverage |
| --- | --- | --- |
| C# for .NET | Stable .NET SDK 8 or newer with its matching runtime | Roslyn parses .cs types, records, interfaces, nested types, delegates, constructors, operators, methods, overloads and local functions. |
| JavaScript | Node.js 18 or newer | JS, JSX, MJS and CJS functions, classes, methods and assigned functions. |
| TypeScript | Node.js 18 or newer | TS, TSX, MTS and CTS plus interfaces, type aliases, enums and method signatures. |
| Python | Framework Python 3.11 or newer | AST classes, methods, nested functions and async definitions. |

Each parser is used only for relevant files. C# uses the compiler shipped
with the SDK to compile the bundled scanner in a disposable folder. JavaScript
and TypeScript use the bundled [Babel parser](https://babeljs.io/docs/babel-parser)
7.28.5 under its [MIT license](../scripts/parsers/vendor/BABEL-LICENSE.txt).
The parser source is from the npm distribution, checked against its SHA-512
integrity at packaging and a normalized SHA-256 before use.

These are syntax inventories. C# uses the installed compiler's preview grammar
and default preprocessor symbols. Inactive branches, generated members,
reflection and dynamic runtime definitions are outside coverage. VB, F#,
Razor markup and other languages need separate manual review. Use UTF-8.
Generated dependencies and linked directories are excluded from discovery.
Limits are 6,000 inventory entries, 4 MiB per supported source or map and
64 MiB total supported input. A partial inventory, missing runtime, parser
failure or write conflict must be reported. Review the last valid map
before any repair and synchronize again after correcting the cause.
When a parser identifies syntax errors, the hook permits a direct correction
only in those files, subject to the current tracker and required plan and
design checks. For a first scan without a map, record the intended map path
in the tracker and inspect the actual source. The last valid map stays intact.
The guard requests correction at completion until the scan succeeds.
A missing runtime, invalid tracker or failed parser process is a separate
issue and does not grant permission to bypass checks.

## Existing projects

Keep one authoritative map. A unique existing CODE_MAP.md is discovered.
Hooks and diagnostics honor a tracker link to a nested CODE_MAP.md. Resolve
missing custom files and contradictory locations before creating a new map.
A blank description or a TODO, TBD or ellipsis placeholder requires correction.
Hand-maintained formats and custom tracker-linked locations stay under
agent maintenance. Multiple maps or conflicting links require reconciliation.
Keep the generated header, hashes and row format intact. Edit descriptions
only. Do not use this engine to replace the framework repository's own
curated [code map](CODE_MAP.md), which has a separate validator.

For diagnostics only, replace KIT with the installed framework path and
PROJECT with the project directory. The first command checks without writing.
The second synchronizes a generated map. Normal use requires neither command.

```sh
python -I -S -B "KIT/scripts/project_map.py" "PROJECT" --check
python -I -S -B "KIT/scripts/project_map.py" "PROJECT"
```
