# Agentic SDLC Framework

**1.8.0** · **Codex and Claude Code** · Windows, Linux and macOS

Install once per computer. Open a project and say **“Fix this”** or **“Add
CSV export.”** The assistant uses the project context to select from
[12 skills](skills/CATALOG.md), follows [16 shared rules](#rules-for-every-project)
and keeps the plan, code map and local checks together. You can use the same
workflow for apps, websites, APIs, libraries and games.

**New in 1.8.0** — [Blender game assets](#blender-game-assets) now work
alongside [Godot 4.7 games and apps](#godot-47-games-and-apps) in both hosts.

## One-command installation from GitHub

Run one command from your normal user account to install all 12 skills
and 16 shared rules for **Codex and Claude Code**. Install the assistants
separately. Choose [managed installation](#managed-installation-for-automatic-codex-trust)
if you administer the computer, or [standard installation](#standard-installation-for-one-user)
for a single account.

### Managed installation for automatic Codex trust

Approve the administrator prompt once per installation. The installer
registers all five Codex hooks for everyone on the computer and checks
that Codex reports each one as enabled and managed. Claude Code keeps
its per-user settings. Other accounts need their own skill installation.

You need the Codex CLI on PATH with support for `hooks/list`. Linux and
macOS also require a protected standalone Python 3.11+ interpreter.
Review the [Windows installer](install.ps1) or [Unix installer](install.sh)
before running it. These commands download the current `master` branch.

**Windows · PowerShell**

Managed setup downloads a private CPython 3.14.8 runtime from Python.org
and verifies its SHA-256 before installation. Both assistants use that copy.
No existing Python installation or third-party app is needed. The installer
leaves PATH and other applications unchanged.

```powershell
& ([scriptblock]::Create((Invoke-RestMethod -ErrorAction Stop https://raw.githubusercontent.com/fahadTheTechIdea/agentic-sdlc-framework/master/install.ps1))) -Managed
```

**Linux · Terminal**

Use an administrator-owned `/usr/bin/python3` and an account with sudo access.

```sh
curl -fsSL https://raw.githubusercontent.com/fahadTheTechIdea/agentic-sdlc-framework/master/install.sh | sh -s -- --managed
```

**macOS · Terminal**

Use the system-wide Python.org installer and an account with sudo access.
The command selects the protected Python framework's current version.

```sh
curl -fsSL https://raw.githubusercontent.com/fahadTheTechIdea/agentic-sdlc-framework/master/install.sh | SDLC_MACHINE_PYTHON=/Library/Frameworks/Python.framework/Versions/Current/bin/python3 sh -s -- --managed
```

Managed setup tests guard startup for each selected host and checks Claude's
five saved hook entries when installing both. It does not open Claude.
Restart Codex after installation. Look for **“Codex reports five enabled,
policy-trusted framework hooks.”** If verification fails, check `/hooks`
and the [managed guide](docs/MANAGED.md) for diagnostics, migration,
rollback and removal. The 1.6.1 repair was tested with disposable Windows profiles.
End-to-end elevated verification is still pending.

### Standard installation for one user

Use Python 3.11+ on PATH as `python` on Windows or `python3` on Unix.
This mode keeps existing machine hooks in place. On a computer without
managed hooks, review and trust the five user commands in Codex.

**Windows · PowerShell**

```powershell
irm https://raw.githubusercontent.com/fahadTheTechIdea/agentic-sdlc-framework/master/install.ps1 | iex
```

**Linux or macOS · Terminal**

```sh
curl -fsSL https://raw.githubusercontent.com/fahadTheTechIdea/agentic-sdlc-framework/master/install.sh | sh
```

Linux and macOS also need curl, tar and either sha256sum or shasum.
For offline use or a single assistant, see [installation options](#other-installation-options).

## Start here

1. Restart the assistant and open a fresh session. Check `/hooks` and review
   the five commands. Managed Codex hooks use machine policy. Only user
   hooks require individual trust.
2. Open your project's **root folder**. For a new application use an empty
   folder. For an existing project use its existing folder and resources.
3. Try **“Review this project in read-only mode. Tell me which rules, plan,
   tracker and class map apply. Do not edit files.”** Check that the assistant
   finds your project instructions and reports missing records.
4. Ask for the actual change. No skill prefix or wizard setup is required.
   For a vague request, select the failing code or provide the error if the
   assistant cannot identify the problem from the current context.

[Examples](#everyday-examples) · [Automatic maps](#automatic-class-and-function-maps) ·
[Godot](#godot-47-games-and-apps) ·
[Identity](#beep-identityserver) · [Security](#aspnet-core-security) ·
[Personal settings](#personal-instructions-across-pcs) · [Updates](#updates-and-troubleshooting)

## Everyday examples

| Ask either assistant | What to expect |
| --- | --- |
| “Plan only. Design a booking app for web and mobile in English and Arabic.” | Research comparable products and shared application layers, then stop at the plan. |
| “Build the booking app from the plan.” | Prepare the specification and design, check them against the plan and map, then implement a working slice. |
| “Add appointment cancellation and notify the customer.” | Compare current practices, trace callers and permissions, reuse shared services and verify the new flow locally. |
| “Update the existing export to include the invoice date.” | Revise the plan, check affected contracts and reuse the existing export implementation. |
| “Fix this.” | Trace the cause using the current error, code, callers and changes. Run focused regression checks. |
| “The game resets my language when I load a save. Fix it.” | Check the save and localization paths, preserve shared engine behavior and verify the original failure. |
| “Continue.” | Reconcile the tracker and previous scope. A plan-only request stays plan-only. Remote permissions do not carry over. |

### What happens before code changes

1. **Research new behavior.** Search current guidance and compare two
   similar products when available. Record dated sources, tradeoffs and
   decisions. Keep private data out of queries. If browsing is blocked,
   report the gap and defer dependent work unless offline work was requested.
2. **Plan and track.** Reuse one master tracker. Write or update a
   [plan](templates/PHASE_PLAN.md) for every new project, feature addition,
   feature revision and multi-step repair. A one-step repair still needs a
   tracker entry, map review and verification.
3. **Document and review new capabilities.** After planning, write or update
   the [specification](templates/SPECIFICATION.md) and [software design
   description](templates/SDD.md). Match requirements to plan tasks, mapped
   code, proposed additions and acceptance checks. Resolve blockers before
   coding. Self-review cannot grant human approval.
4. **Implement and verify.** Reuse the owning layers, update the map, run
   local checks and record results and remaining gaps in the tracker.
   Use the [handoff](templates/HANDOFF.md) for work that spans sessions.

The assistant maintains these records. Existing project locations come first.
The defaults are `plans/enhancements/MASTER_TRACKER.md`,
`plans/enhancements/<topic>.md` and `docs/CODE_MAP.md`.
See [the tracker and review examples](docs/ENFORCEMENT.md#planning-before-code)
for the exact links the hooks check.

## Automatic class and function maps

The full framework creates a missing map during authorized implementation
and updates generated maps after recognized edits. At completion it rechecks
detected changes, including shell edits. It does not run a background watcher.

| Project source | Local runtime used for mapping |
| --- | --- |
| C# and .NET `.cs` files | Stable .NET SDK 8+ with Roslyn |
| JavaScript, JSX, TypeScript and TSX | Node.js 18+ with the bundled Babel parser |
| Python | The framework's Python 3.11+ runtime |

Only the runtimes for languages in your project are needed. Each declaration
has a file, line, kind, qualified name and short description. The assistant
checks the map and real callers before adding code, then reviews generated
descriptions against actual behavior.

The framework honors nested tracker-linked maps and
flags competing locations and placeholder descriptions. If a parser finds
invalid syntax, the assistant can correct the affected files while unrelated
edits remain blocked. The last valid map stays intact until a successful scan.

Custom map formats and other languages require agent maintenance. The map
cannot establish that two implementations behave identically. See
[coverage, limits and verification](docs/PROJECT_MAPS.md).

## Optional shortcuts

| Workflow | Codex | Claude Code |
| --- | --- | --- |
| Start the [project wizard](docs/WIZARD.md) with 17 profiles | `$sdlc-orch w` | `/sdlc-orch w` |
| Review the current change | `$sdlc-orch review` | `/sdlc-orch review` |
| Resume the next unfinished task | `$sdlc-orch continue` | `/sdlc-orch continue` |
| Review a Blender rig | `$sdlc-blender Review this rig` | `/sdlc-blender Review this rig` |
| Review a Godot scene | `$sdlc-godot Review this scene` | `/sdlc-godot Review this scene` |

The wizard records decisions across sessions. The [review cycle](docs/REVIEW_CYCLE.md)
separates findings, corrective work and approval for significant changes.

## Beep IdentityServer

For projects using Beep, the [registration wizard](docs/BEEP_REGISTRATION.md)
maps client IDs, callbacks, logout URLs, scopes and credential references
between IdentityServer and each application. It supports server websites,
browser clients, native apps, APIs and service clients. Public clients must
not contain client secrets. Keep confidential credentials in the server's
secret store. The wizard produces configuration guidance and leaves live
registration to an authorized administrator.

| Codex | Claude Code |
| --- | --- |
| `$sdlc-beep-identity Review login and registration in this website.` | `/sdlc-beep-identity Review login and registration in this website.` |
| `$sdlc-orch beep identity Implement MAUI logout and report incomplete revocation.` | `/sdlc-orch beep identity Implement MAUI logout and report incomplete revocation.` |

See [web, MAUI, desktop and API examples](docs/BEEP_IDENTITY.md). Before
submission, review [Apple](docs/publishing/APPLE_APP_STORE.md) and
[Google Play](docs/publishing/GOOGLE_PLAY.md) requirements for account
creation, deletion, reviewer access and the planned submission date.

## Store submission readiness

Ask **“Review this app for Apple App Store and Google Play submission.”**
The assistant checks the planned release against current official requirements,
including account deletion, reviewer access, privacy disclosures, target SDKs
and build evidence. Track unresolved items in the [publishing checklist](templates/PUBLISHING_READINESS.md).
A readiness review does not submit or publish an app.

## ASP.NET Core security

Open your ASP.NET project and enter one of these requests in chat.

| Task | Codex | Claude Code |
| --- | --- | --- |
| Inventory and guided setup | `$sdlc-orch security` | `/sdlc-orch security` |
| Plan controls | `$sdlc-orch security plan` | `/sdlc-orch security plan` |
| Implement scoped changes | `$sdlc-orch security implement` | `/sdlc-orch security implement` |
| Review existing code | `$sdlc-orch security review` | `/sdlc-orch security review` |
| Verify locally | `$sdlc-orch security verify` | `/sdlc-orch security verify` |
| Summarize evidence | `$sdlc-orch security report` | `/sdlc-orch security report` |

The full kit includes a local planner and optional .NET 10 libraries for
resource authorization, API and form controls, protected data, auditing and
notifications. The installer leaves application code and databases untouched.
See [setup, examples and limits](docs/ASPNET_SECURITY.md).

## Blender game assets

Both hosts automatically use the [12 graphics techniques](docs/GRAPHICS_TECHNIQUES.md)
for Blender and Godot visual work. Ask “Create a forest at sunset” or
“Fix the feet sliding.” Even for “fix this”, the agent inspects the scene
and automatically applies the relevant supported techniques within the task.
You never need to name effects. Reviews and plans leave assets unchanged. No extra skill
installation is needed.

The [Blender skill](skills/sdlc-blender/SKILL.md) comes with the framework.
Mention Blender in a new project or open an existing project with .blend
sources. No separate skill, Blender installation or bridge is needed for
framework routing. Editing an actual model requires appropriate authoring tools.

| Try this request | What the assistant checks |
| --- | --- |
| Plan a modular dungeon kit in Blender | Reusable pieces, snap grid, pivots, collision, material sharing and target budgets. |
| Fix the walk cycle in hero.blend for Godot | Weights, root motion, exported actions, foot contacts and AnimationTree bindings. |
| Optimize these Blender props for mobile | Silhouette, material surfaces, texture cost and detail at gameplay distance. |
| Make a sprite sheet from this Blender animation | Frame timing, transparent padding, directions and a consistent foot anchor. |

### Modeling from references and refining poses

Try **“Use these character sheets and pose photos to build a 3D character
for Godot. Compare the walk and crouch poses after each correction.”**

The [visual refinement procedure](skills/sdlc-blender/VISUAL_REFINEMENT.md)
guides the agent through camera alignment, modeling, rigging and texturing.
With authorized local tools it captures fixed views, compares each candidate
with the references and the last accepted revision, and retests earlier fixes.
Blender and Godot share a [project model map](templates/MODEL_MAP.md).
On the first authorized model task, the agent inventories existing assets in
`docs/MODEL_MAP.md` or reuses your catalog. Ask “Where is the guard model used?”
or “Update its rig and check every scene that uses it.” One ID connects the
editable model, exports, scenes and pose reviews. Agents record gaps when
they cannot inspect an asset.

The [round record](skills/sdlc-blender/ROUND_RECORD.md) tracks defects,
snapshots and decisions. The agent stops on acceptance, missing evidence,
the agreed limit or two stalled correction attempts. The hooks select the
procedure. They never start Blender or upload reference images.

The [asset checklist](skills/sdlc-blender/ASSET_CHECKS.md) covers Blender to Godot delivery.
Use “Blender only” for source work or “Godot only” for import and scene changes. Keep editable sources separate from generated
exports. Direct .blend import in Godot calls Blender. Explicit GLB export
allows other team members to import the result without installing Blender.

## Godot 4.7 games and apps

The [sdlc-godot skill](skills/sdlc-godot/SKILL.md) is included in the
[one-command installation](#one-command-installation-from-github) for Codex
and Claude Code. To upgrade, rerun your installation command and start a
fresh session. Projects pinned to an older framework keep their pinned version
until you update it. No separate Godot plugin or skill download is required.

**Games use [event-driven gameplay](skills/sdlc-godot/SKILL.md#event-driven-gameplay).**
For example, a damage zone tracks actors with Area2D or Area3D entry and exit
signals. A timer schedules actual damage ticks. It never scans for actors.
The agent checks existing Godot components before adding code, removes
superseded polling and verifies that fast crossings and repeated contacts
produce the intended events. Movement and forces run in the physics step. Impulses apply once.
For one C# event, use a self-removing handler or await ToSignal.

**Existing project** — Open the folder containing `project.godot` and describe
the problem. Even **“Fix this”** selects Godot guidance. The first edit to a
scene (`.tscn`), Resource (`.tres`) or GDScript file (`.gd`) can also activate it.

**New project** — Mention Godot in your first request. For example, ask
**“Plan a Godot 4.7 drawing app with English and Arabic menus.”** When you
say **“Implement it”**, the assistant retains the Godot context even before
project files exist. The skill respects your engine version and supports
both GDScript and C#.

| Ask the assistant | Expected workflow |
| --- | --- |
| Plan a Godot 4.7 platformer for desktop and Android | Review shared components, Resource ownership, input, renderer and target checks before code. |
| Fix two enemies sharing health | Trace the shared Resource and separate immutable definitions from each actor's runtime state. |
| Add movement blending | Choose direct clips or an AnimationTree, then check per-actor parameters, transitions and physics ownership. |
| Add Arabic to my Godot drawing app | Review catalogs, plural forms, RTL, focus and live locale switching without losing edits. |
| Add keyboard shortcuts to my editor | Reuse the same commands for menus and shortcuts. Check focus, undo and document isolation. |

All [16 shared rules](#rules-for-every-project) remain active. The assistant
checks the existing map before adding components, reuses Domain, Logic and
Data, and applies the same planning and local testing rules to scenes,
shaders, `project.godot` and `export_presets.cfg`. A login change also
selects [Beep IdentityServer](#beep-identityserver). The assistant maintains
GDScript entries manually in the [class and function map](docs/PROJECT_MAPS.md).
The automatic mapper covers C#.

## Rules for every project

The full installer includes these [16 shared rules](core/GLOBAL_INSTRUCTIONS.md).
They guide the assistant when it uses the framework. They do not change account
permissions or enforce repository settings.

| # | Rule | What the assistant should do |
| --- | --- | --- |
| 1 | Identify the environment | Check the actual target of each operation, including connected services and databases. |
| 2 | Separate environments | Apply the rules for development, testing or production. Reuse the correct projects and databases without duplicating them. |
| 3 | Map the code | Keep one line per class and function with its location and a short description. Check the map before adding code. |
| 4 | Apply SOLID | Keep responsibilities clear and preserve contracts when changing implementations. |
| 5 | Design for extension | Make components replaceable so new capabilities can plug into existing interfaces. |
| 6 | Share the core | Reuse Domain, Logic and Data projects across web, mobile and desktop clients. Share engine capabilities across games. |
| 7 | Support multiple languages | Build localization into apps and games from the first feature, including errors and notifications. |
| 8 | Handle failures explicitly | Preserve exception causes. Use shared logging, audit and notification services with configured toast, email and file channels. |
| 9 | Limit logs and audits | Enforce size and retention limits for both stores. Recycle eligible records and protect required evidence. |
| 10 | Keep tests minimal | Supply inputs, call the real Domain or target function and assert the result. Reuse fixtures and avoid extra test code. |
| 11 | Match tests to impact | Run focused tests for small changes. Reserve the full suite for major updates. |
| 12 | Fix the root cause | Correct the defect at its source. Never use a fallback to hide it. Check callers and contracts. Delete obsolete code, documents and guidelines. Repair references. Verify the original failure case. |
| 13 | Keep tests local | Run tests locally only. Each GitHub operation requires an explicit request. GitHub Actions require separate permission. |
| 14 | Research new features online | Before planning or building, check current guidance, compare similar products and cite sources for the design decision. |
| 15 | Plan and track before coding | Always update one master tracker and check the map and source. Link a written plan for every new project, feature addition or update, and multi-step repair. |
| 16 | Review development documents | After planning a new project or capability, complete the specification and SDD, reconcile both against the plan and map, and resolve conflicts before coding. |

## Personal instructions across PCs

Both assistants read the same optional file on each software request.

| Platform | Personal file |
| --- | --- |
| Windows | `%USERPROFILE%\.sdlc\INSTRUCTIONS.md` |
| Linux and macOS | `~/.sdlc/INSTRUCTIONS.md` |

Create the file if needed, add one preference per line and make your next request.
For example, you can write “Show test results before the list of changed files.”
Keep credentials out of this file.

**On another PC**, run the installation command for that system. The 16 shared
rules come with the framework. To reuse your private preferences too, store
the file in a folder you sync and set the user environment variable
`SDLC_INSTRUCTIONS_FILE` on each PC to the file's absolute local path.
Restart the assistant after changing the variable. The installer does not sync
personal files. Project constraints take precedence over personal defaults.

## Updates and troubleshooting

The five hooks run at session start, prompt submission, before and after
tool use, and at completion. They supply context, check recognized operations
and report gaps. Inspect [local reports](docs/ENFORCEMENT.md#reviewing-the-evidence)
when a check is unclear. A hook cannot prove every design rule was followed.

The full installer adds one marked section to Codex's active AGENTS.md
(or nonempty AGENTS.override.md) and Claude Code's CLAUDE.md under their
configuration directories. It preserves existing UTF-8 text. To disable
automatic routing remove only the section between the agentic-sdlc markers.
A full reinstall adds it again. See [hook setup and removal](docs/ENFORCEMENT.md) for the separate runtime checks. The single-file option requires manual
invocation unless your host already routes software requests to it.

**Update both assistants** by rerunning the same [installation command](#one-command-installation-from-github)
on each PC, then restarting the assistant. Use managed mode to update
machine hooks. The per-user framework lives under
`~/.sdlc/framework/`. Skill references are relative to the installation
directory. Run setup on each PC to generate local hook commands. You can then
use the same installation across projects.

| What you see | What to check |
| --- | --- |
| The assistant cannot find the skill | Start a fresh session under the account that ran the installer. Check for `skills/sdlc-orch/SKILL.md` under `~/.codex/` or `~/.claude/`. Check `CODEX_HOME` for Codex and `CLAUDE_CONFIG_DIR` for Claude. Use separate absolute paths. On Windows include the drive and root separator or a full UNC share. |
| The installer reports an edited or unmanaged skill | Preserve your edits and compare the reported file with the managed version before retrying. See the [adoption guide](docs/ADOPTION.md). |
| The skills load but checks do not run | Restart, inspect `/hooks` and review the installed command paths after an upgrade. Check workspace trust and host policies. |
| Mapping is blocked | Check the relevant runtime on the assistant’s PATH, syntax errors and tracker links. Preserve custom maps. See [map diagnostics](docs/PROJECT_MAPS.md). |
| One project still uses older rules | Look for a pinned `.agentic-framework/` in that project. It takes precedence and needs a separate, reviewed update. |
| The shell installer cannot find a tool | Linux and macOS need a shell, curl, tar, common Unix utilities and either sha256sum or shasum. |
| A Python tool will not start | Use Python 3.11 or later for the saved wizard, review records and local framework tools. Chat instructions work without Python. |

## Other installation options

Choose one installation method for each assistant. The one-command installation
above includes the full framework. These alternatives cover narrower needs.

### Install offline

Save the matching framework archive and installer together. Use an archive
with one enclosing directory and run the appropriate command in that folder.
Replace the example filename with your archive's name.

```powershell
./install.ps1 -Archive ./agentic-sdlc-1.8.0.zip
```

```sh
sh install.sh --archive ./agentic-sdlc-1.8.0.tar.gz
```

### Install for one assistant

Save the installer for your platform. Run `./install.ps1 -Target codex` in
PowerShell or `sh install.sh --target codex` in a Unix shell. Replace `codex`
with `claude` for Claude Code. See [offline installation](docs/ADOPTION.md#full-installation-on-windows-linux-and-macos)
for local archives.

### Use just the standalone skill

Copy [SKILL.md](skills/sdlc-orch/SKILL.md) to the appropriate path below.
This single file includes the shared rules and chat procedures. The separate
specialist skills, templates and Python tools belong to the full installation.

| Scope | Codex | Claude Code |
| --- | --- | --- |
| User | `~/.codex/skills/sdlc-orch/SKILL.md` | `~/.claude/skills/sdlc-orch/SKILL.md` |
| Project | `.agents/skills/sdlc-orch/SKILL.md` | `.claude/skills/sdlc-orch/SKILL.md` |

Restart the assistant and follow [Start here](#start-here).
For managed standalone installs, updates and removal, see the
[user installation guide](docs/ADOPTION.md#user-installation).

### Pin a version inside a project

Use a project snapshot when a team needs the same framework revision.
From the framework source folder, replace the path below with an existing
application folder. Preview the changes first. Run the second command only
after reviewing the proposed files.

```sh
python scripts/adopt.py "path/to/MyApp" --adapter both
python scripts/adopt.py "path/to/MyApp" --adapter both --write
```

The installer adds `.agentic-framework/` and project skill files. It preserves
existing `AGENTS.md` and `CLAUDE.md`. Follow `.agentic-framework/INTEGRATE.md`
to incorporate the instructions into those files. Open a fresh session in
the application folder. See [project adoption](docs/ADOPTION.md) for details.

## Guides and reference

| Goal | Resources |
| --- | --- |
| Understand the twelve skills and how tasks move between them | [Skill catalog](skills/CATALOG.md) · [Orchestrator](skills/sdlc-orchestrator/SKILL.md) · [Delivery workflow](workflows/DELIVERY.md) |
| Choose platforms, languages and architecture | [Guided setup](docs/PROJECT_SETUP.md) · [Wizard and 17 profiles](docs/WIZARD.md) · [Mobile](plans/enhancements/wizard/MOBILE.md) · [Games](plans/enhancements/wizard/GAMES.md) |
| Check design and implementation choices | [Engineering standards](core/ENGINEERING_STANDARDS.md) · [Technology checks](core/TECHNOLOGY_FRESHNESS.md) · [Code map](docs/CODE_MAP.md) |
| Design logging, audit and notifications | [Operational requirements](core/LOGGING_AUDIT_NOTIFICATIONS.md) · [Service template](templates/OPERATIONAL_SERVICES.md) |
| Review a change and record evidence | [Review cycle](docs/REVIEW_CYCLE.md) · [Evidence policy](core/EVIDENCE_POLICY.md) · [Templates](templates/README.md) |
| Assess quality, security and reliability | [Assurance standard](core/QUALITY_SECURITY_RELIABILITY.md) · [Assurance matrix](templates/ASSURANCE.md) · [Evaluation guide](evals/README.md) |
| Prepare a store submission | [Publishing checklist](templates/PUBLISHING_READINESS.md) · [Apple App Store](docs/publishing/APPLE_APP_STORE.md) · [Google Play](docs/publishing/GOOGLE_PLAY.md) · [Steam](docs/publishing/STEAM.md) |
| Use another assistant | [Session guide](adapters/generic/SESSION_BOOTSTRAP.md) |

Review recommendations do not authorize a merge or release. Recheck store
requirements against current official guidance before submitting an app.

## For contributors

From the framework source folder, run these local checks with Python 3.11+
and its standard library.

```sh
python scripts/validate_framework.py
python scripts/sync_adapters.py --check
```

For a small change, run only the relevant checks. For example, to check
the wizard's language and storage rules, run this focused test locally.

```sh
python -m unittest discover -s tests -p test_wizard.py -k multilingual_and_storage_limits -v
```

Reserve `python -m unittest discover -s tests -v` for major updates.
The manual GitHub workflow checks structure and adapter consistency only.
It requires explicit permission. Local checks cannot establish how a live
assistant will respond.

[Engineering constitution](core/ENGINEERING_CONSTITUTION.md) ·
[Validation guide](docs/VALIDATION.md) ·
[Project tracker](plans/enhancements/MASTER_TRACKER.md) ·
[MIT license](LICENSE.txt)
