# Automatic workflow in 1.7.0

Open the project in a fresh session and describe the task. For example,
"fix this" starts diagnosis. The assistant should inspect the selection,
observed error, callers, project changes and tracker. If the target remains
ambiguous, it should ask for the symptom. The hook cannot see editor selections
or infer a missing bug report by itself.

## Godot detection

The shared guard selects [sdlc-godot](../skills/sdlc-godot/SKILL.md)
from Godot prompts, project.godot, scene and resource filenames, GDScript,
shader and extension files. A first edit can also activate the skill.
Startup recognizes a root project.godot. A direct follow-up such as
“implement it” can retain the engine from the preceding project task before
files exist. No tool authorization carries over. Changes to project.godot,
export_presets.cfg and shader includes follow the same planning and
verification checks as scripts and scenes.
A project marker identifies the engine. Confirm whether the affected
surface belongs to a game, app, plugin or shared module. Check GDScript
symbols manually and verify visuals separately from local hook checks.

## Activation

Windows managed setup provisions private CPython for both hosts. Standard setup needs Python 3.11+ on PATH.
[Managed installation](MANAGED.md) registers Codex hooks at system scope.
The standard installer writes the existing startup instructions and adds five command hooks to
Codex hooks.json or Claude Code settings.json under the selected host's
configuration directory. It preserves other JSON settings and unrelated
hook groups. Invalid JSON and modified managed entries stop installation.
Back up custom settings before upgrading. Do not edit a managed command.

- In [Codex](https://developers.openai.com/codex/hooks/), inspect /hooks and
  trust only reviewed commands. Check again when command paths change.
- In [Claude Code](https://code.claude.com/docs/en/hooks), inspect /hooks
  and confirm hook execution is enabled in the current session. Managed
  restrictions and workspace trust can prevent execution.
- Restart after installation. A project pin governs project instructions.
  The running checks use only the installed guard code. Never execute
  a hook from an untrusted project pin. The standalone skill supplies
  instructions only. Full installation is required for the guard.
- To remove guard execution, remove only the five groups whose command
  points at the installed scripts/sdlc_guard.py from each host's JSON.
  Preserve other settings. Remove the automatic instruction section
  separately if desired. A full reinstall registers both again.

## What runs

| Event | Behavior |
| --- | --- |
| SessionStart | Restores the framework route and prior project skill hints, including when a host emits a new start after compaction. No permission carries into a new prompt. |
| UserPromptSubmit | Selects intent and skills, summarizes all 16 rules and records a bounded source metadata baseline. Checks ordinary requests without a skill prefix. |
| PreToolUse | Checks recognizable direct GitHub tools and commands, test scope and source-edit restrictions. Adds guidance for provisioning, environment, map and design. Refines specialist selection based on the file being edited. |
| PostToolUse | Records observed local test results and invalidates them after edits. It never executes recorded commands or retains their output. |
| Stop | Compares source metadata, checks supported symbol entries and error handlers, and requests one correction for open findings. Further stops report incomplete work without forcing a loop. |

If current turn state is missing, recognized direct edits and provisioning
are denied until a fresh prompt establishes scope. Explicit read-only work
also excludes Markdown writes. Plan-only work can produce requested Markdown
artifacts. A recognized scaffolding command requires the planning check.
When an edited path identifies a specialist, the current session refreshes
its project hints for subsequent sessions. Each remote permission, including
a read, applies to one matching operation and expires after an hour at most.

The engine routes planning through specification, architecture and planning.
Creation and feature changes include implementation and verification.
Fixes include diagnosis, architecture checks, implementation and local
regression checks. A review or plan remains read-only within its scope.
Identity, ASP.NET security, game design, localization, publishing, operational
services and significant-change review are selected by evidence. Reconcile
these hints with the real task before editing. A topic match is not evidence
that the application requires a specific provider.

## Automatic project mapping

The full installation includes [project mapping](PROJECT_MAPS.md) for C#,
JavaScript, TypeScript and Python. The same hooks run on both assistants.
Keep custom maps intact. Generated descriptions require behavioral review.

## Planning before code

Rule 15 applies to both assistants. Inspect existing records first. Use one
master tracker and the project's own class and function map. For a new
project create plans/enhancements/MASTER_TRACKER.md, docs/CODE_MAP.md and
a scoped plan before scaffolding. Consult the [plan template](../templates/PHASE_PLAN.md).
Refresh the active row before code in each work turn. For example, from
plans/enhancements/MASTER_TRACKER.md the following are valid Markdown rows.

```md
| F8 | In progress, extend ExportService | [Map checked](../../docs/CODE_MAP.md) | [Plan](export.md) |
| B9 | In progress, reuse DateParser | [Map checked](../../docs/CODE_MAP.md) | single-step |
```

Direct source edit hooks check for a new or changed row with local nonempty
Markdown targets. Save the records before sending a code patch. A single-step
entry applies only to simple repairs. If diagnosis reveals multiple changes,
replace it with a plan link before proceeding. Recheck the map and source on
each addition. Record completed steps and checks in the same tracker.

The guard scans up to 16 Markdown files with tracker in the name or named
tasks, backlog or roadmap, within the inventory limit. For other names,
the assistant adds the marker `<!-- sdlc:master -->` at the very start
of the existing tracker. Discovery reads up to 64 bytes from other Markdown
files for this marker. The cache stores hashes of matching rows.
Tracker size is limited to 2 MiB and linked documents to 4 MiB. Use UTF-8.
Stop checks for missing records on detected source changes, including shell
edits. It cannot prove the agent read the map, that the plan fits the change
or that a shell edit followed the intended order. Review those manually.

## Development documents and review

After planning a new project or capability, complete the specification and
software design description (SDD). Use the same tracker row for all four links.
For example, revise the F8 row above before adding a new export capability.

```md
| F8 | Extend ExportService | [Map checked](../../docs/CODE_MAP.md) | [Plan](export.md) [Spec](export-spec.md) [Design reviewed](export-sdd.md) |
```

Follow [rule 16](../core/GLOBAL_INSTRUCTIONS.md). Use the final section in
the [SDD template](../templates/SDD.md) to document the review. The guard
requires distinct files, review text and a final Decision: ready line. It
checks that the SDD is at least as recent as the plan and specification.
Re-review relevant map changes manually as the symbol inventory evolves.
These checks cannot establish agreement, authorship or human approval.
Plain feature revisions and repairs without new capabilities retain rule 15.
A plan-only request stops before this stage.

## Online feature research

Rule 14 applies whenever the work adds behavior. Inspect local context first.
Search for current authoritative guidance and compare two relevant products
where possible. Include dated direct links, tradeoffs and a recommendation
in the plan or response. Keep search terms generic. GitHub still requires
specific authorization. Only the assistant uses web tools. Hook scripts
never transmit prompts, source files or project metadata.

The route marks likely new behavior with research=true and remembers it on
continuation. Recheck intent against the actual change, particularly for
ambiguous fixes and maintenance. If Stop receives a final message without a
direct link, it requests evidence once. Missing host output requires manual
review. Links alone cannot prove a search occurred or validate a comparison.
If offline, disclose the gap and follow the shared rule before proceeding.

## Reviewing the evidence

Run these commands from the project directory, replacing KIT with the
installed framework folder and codex with claude for Claude Code.

```sh
python -I -S -B KIT/scripts/sdlc_guard.py --host codex --inspect "fix this"
python -I -S -B KIT/scripts/sdlc_guard.py --host codex --report
```

Inspect previews routing with shared project hints. Live turns prefer session
history. Continuing a plan or review keeps its read-only scope. A new session
clears pending remote permissions. Submit remote operations separately.
Report reads the last completed assessment for that host and working directory,
even during the next prompt. Reports from before 1.4.1 require a fresh Stop event.
The guard keeps hashes for up to 64 distinct test commands per turn.
Each observed command has its own source metadata stamp. If sources change,
rerun the affected checks. Any older stamp keeps the assessment open. Rerun the
same focused command after correcting a failure. An unrelated pass cannot clear
it. Unknown results and evidence beyond the limit require review.
Rule entries distinguish observed test status, stale checks, blocked
operations, open findings, structural checks and remaining manual review.
Neither a populated report nor successful routing establishes design compliance. Python map
rows must match the exact relative path, line, kind and qualified symbol and
include a description. Generated maps cover all four supported languages. Review error handling separately. Exit 1 means outstanding findings.
Exit 2 indicates an unavailable report or a guard error. Exit 0 indicates
no machine finding, never proof that every design rule passed.

1. Recheck environment, actual data destinations, duplicate resources and
   the project map against local evidence before edits.
2. Review SOLID, replaceable services, Domain/Logic/Data separation,
   localization, safe failure handling, notifications and retention against
   affected code. Use the project's own validators for non-Python symbols.
3. Verify the cause and the smallest meaningful local test. Compare the
   original failure, final code and observed outcomes. Record failed,
   skipped or unavailable checks even if an unrelated test later passes.
4. At handoff report the concrete design impact, checks actually run and
   unresolved items. Never claim complete compliance from these heuristics.
   Reporting a blocker is preferable to a fabricated success.

Current checks recognize selected shell and edit tools, common test summary
formats, generated project maps and suspect Python exception handlers.
Unsupported languages, alternate maps, interrupted processes,
compound commands and custom runners require review. Source metadata uses
size and modification time, not a content proof. Shell matching is not a
security boundary. Permissions remain with the host and current user.
Explicit requests are classified conservatively. A denied operation should
be reported and clarified, never disguised or retried through another tool.
A push request never authorizes an Actions run. Direct pushes require a
recognizable local project with no workflows or simple manual-only triggers.
Complex YAML, alternative destinations and external repository automation
need separate review. The hook cannot verify server-side configuration.

## Project memory and limits

The local cache under ~/.sdlc/guard-v1 separates projects by working directory
and turns by host session. It retains relative source paths, size and time,
skill and topic identifiers, project landmarks, status and current-turn
operation categories. It does not save raw prompts, command lines, test output,
file contents or chat transcripts. It does not read credential stores.
Keep the cache private. It prunes older records on prompts after 30 days or
when the inventory exceeds 32 MiB. Inventory stops at 6,000 entries and skips
linked files, common generated folders, filesystem roots and the home root.
Missing coverage stays open. Project plans and handoffs remain authoritative.
