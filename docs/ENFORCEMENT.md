# Automatic workflow in 1.8.0

Open the project in a fresh session and describe the task. For example,
"fix this" starts diagnosis. The assistant should inspect the selection,
observed error, callers, project changes and tracker. If the target remains
ambiguous, it should ask for the symptom. The hook cannot see editor selections
or infer a missing bug report by itself.

## Model lookup and maintenance

A named MODEL_MAP.md selects the [shared reference](../templates/MODEL_MAP.md).
Select Blender or Godot from actual project and task evidence. Answer usage
lookups from the map and verify live consumers without editing. If the map
is absent, report the gap. On an authorized model rename or move, reconcile
the same ID, its links and its consumers. A map-only refresh is maintenance.
Keep the class and function map separate.

The bounded project inventory tracks paths, modification times and sizes
for .blend, .glb, .gltf and .fbx files, their Godot .import settings and
.scn scenes. Changes after a local check invalidate that evidence. Generated
.godot caches and .blend1 backups stay outside the inventory.

The guard pairs supported Godot [image imports](https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/import_process.html)
with their source images, such as face.png.import and face.png. Changes to
either invalidate earlier evidence. An orphaned sidecar requires review.
When a glTF model references that same image, a change to the image or its
.import settings requires both model and texture review. The guard checks
associations at the start and end of the turn to cover moves and removals.
A standalone UI texture requires only texture review. An image without a
sidecar or model reference remains outside this check.
The guard checks metadata. Inspect appearance and channel mapping separately.

Across Windows, macOS and Linux the guard checks scanned model paths,
import source names and decoded split dependencies for Windows device
names, forbidden characters and trailing dots or spaces. Case and Unicode
collision checks include standalone models. These warnings preserve local
tracking. Check path length and destination filesystem behavior separately.

During model review the guard flags .blend, .glb, .gltf and .fbx import
settings without an exact source path in the scan. Confirm coverage before
concluding a file was deleted. A model without a sidecar is allowed.

For split glTF exports the guard reads local .gltf JSON up to 2 MiB per
manifest and 8 MiB per scan. It matches relative buffer and image references
against scanned .bin, .png, .jpg, .jpeg, .webp, .ktx2 and .avif files. The guard
tracks their size and modification time without reading image or buffer data.
Directory endings, repeated or encoded separators and encoded navigation
segments leave the affected URI unresolved. Valid sibling references remain
tracked, including ordinary relative paths and escaped spaces.
Only exact path matches resolve dependencies. The guard uses case folding and
Unicode NFC normalization to detect spelling conflicts and track changes to
matching variants. It never substitutes a variant for a missing file.
Before direct edits it checks the current manifest, including references to
files that have yet to be created. Files tracked at the start of the turn
remain covered when a reference is removed, including case and Unicode
variants. Absolute edit paths can use the reported workspace or its resolved
root. Extended Windows drive and UNC prefixes share the same project history
and edit checks as their ordinary equivalents. Native paths are compared by component before converting project-relative
names to forward slashes. This does not follow links inside the asset tree. A partial scan retains discovered
matches and reports incomplete coverage. Code-map synchronization does not
clear unresolved asset warnings. The guard skips embedded data and never
fetches URLs. Check missing, unsupported,
linked, oversized or out-of-project dependencies manually. The same applies
to external dependencies of binary formats and edits preserving size and
timestamp. Inspect the model map, export and consuming scenes before claiming
visual correctness.

## Blender detection

Use Blender guidance for reference modeling from drawings, screenshots,
mockups and aligned views. In an asset workflow, “unwrap the mesh” and
“animate the rig” request implementation. “Review the model and rig” keeps
the review scope. UI mockups alone do not establish a modeling task.

The guard uses the request, .blend paths and project metadata to select
[sdlc-blender](../skills/sdlc-blender/SKILL.md). It does not execute Blender,
read mesh data or assume a generic GLB or FBX came from Blender. Check the
owning asset in mixed projects. Godot and Blender can both be selected.
“Godot only” and “Blender only” narrow skill selection across follow-ups.
“Only inspect the Godot scene” forbids edits, including model-map writes.
“Fix the Godot scene, only use Blender as a reference” keeps the repair
active and tells the agent to leave Blender files and settings unchanged.
A reference filename alone does not restore an excluded skill. For example,
after “Godot only”, “fix the import of hero.blend” stays in Godot even before
project files exist. “Show the poses” keeps the active specialist and blocks
edits. An isolated GLB usage lookup uses the map without assuming its author. These choices
guide the agent and do not provide filesystem isolation. Explicit no-edits
scope carries through pose comparisons and repeated review rounds.
Related rigging and texturing requests retain the receiving engine across
hosts. A repeat pass after a plan or read-only review keeps that scope.
Explicitly naming a different tool or engine limits inherited suggestions.
When both tools are named, check the handoff between them.

## Godot detection

The shared guard selects [sdlc-godot](../skills/sdlc-godot/SKILL.md)
from Godot prompts, project.godot, scene and resource filenames, GDScript,
shader and extension files. The guard also tracks existing .gd.uid, .cs.uid,
.gdshader.uid and .gdshaderinc.uid files. Recheck the matching source and
dependent scenes after a change. A model.import sidecar belongs to Godot.
A Blender folder alone does not establish authorship of an interchange file.
Blender Python and Godot C# script paths retain their tool guidance.
Native API names such as _PhysicsProcess,
RigidBody3D and await ToSignal also select Godot. In a Godot task,
“replace polling with signals” selects repair guidance. A request for
review only keeps its scope. A first edit can also activate the skill.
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

Use project-local links relative to the tracker with forward slashes. For
example, `[Map checked](../Game%20Art/CODE_MAP.md)` points into Game Art.
Encode literal # and % as %23 and %25. The guard decodes once, ignores
fragments and accepts relative Windows separators in existing links.
Use angle brackets around destinations with spaces or nested parentheses.
Drive letters, network roots and paths outside the project are rejected.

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
python -I -S -B "KIT/scripts/sdlc_guard.py" --host codex --inspect "fix this"
python -I -S -B "KIT/scripts/sdlc_guard.py" --host codex --report
```

Inspect previews routing with shared project hints. Live turns prefer session
history. At startup and on each prompt, a returning session refreshes only
the effect priorities and exclusions for its matching visual task. A separate
scene gets its own local identifier. The project cache retains decisions for
up to 16 recent visual tasks, including the active one, for up to 30 days.
After expiry or eviction, consult the scene and its project handoff again. Continuing a plan or review keeps its read-only scope. A new session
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
