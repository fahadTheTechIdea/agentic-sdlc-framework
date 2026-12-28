# Agentic SDLC Framework

Use **Codex** or **Claude Code** to plan, build, test and review apps and games.
One command installs **9 skills and 13 development rules** for both assistants on this PC.

## One-command installation from GitHub

Run **one** command in your terminal. No repository clone, administrator access
or separate skill downloads are required. The commands run the installer from
`master` under your user account.

**Windows · PowerShell**

```powershell
irm https://raw.githubusercontent.com/fahadTheTechIdea/agentic-sdlc-framework/master/install.ps1 | iex
```

**Linux or macOS · Terminal**

```sh
curl -fsSL https://raw.githubusercontent.com/fahadTheTechIdea/agentic-sdlc-framework/master/install.sh | sh
```

[Inspect the PowerShell installer](install.ps1) · [Inspect the shell installer](install.sh)

## Start here

1. Restart Codex or Claude Code. Install the assistant separately if needed.
2. Open **your project folder**. For a new project, open an empty folder.
3. Paste one of the examples below into **the assistant chat**.

**Codex**

```text
$sdlc-orch Inspect this folder. Summarize what exists and suggest the next step. Do not change files.
```

**Claude Code**

```text
/sdlc-orch Inspect this folder. Summarize what exists and suggest the next step. Do not change files.
```

For a guided start, enter **`$sdlc-orch w`** in Codex or **`/sdlc-orch w`**
in Claude Code. The wizard asks about your project, platforms and design choices.

[Everyday examples](#everyday-examples) · [Development rules](#rules-for-every-project) ·
[Personal settings](#personal-instructions-across-pcs) · [Updates and troubleshooting](#updates-and-troubleshooting) ·
[Other installation options](#other-installation-options)

## Everyday examples

Use the entry point for your assistant, followed by your request. You can switch
between planning, implementation and review in the same project.

| Task | Codex | Claude Code |
| --- | --- | --- |
| Start the [project wizard](docs/WIZARD.md) | `$sdlc-orch w` | `/sdlc-orch w` |
| Plan a feature | `$sdlc-orch Plan only. Add offline search.` | `/sdlc-orch Plan only. Add offline search.` |
| Fix a bug | `$sdlc-orch Fix duplicate saves on double-click.` | `/sdlc-orch Fix duplicate saves on double-click.` |
| Start a [review cycle](docs/REVIEW_CYCLE.md) | `$sdlc-orch review` | `/sdlc-orch review` |
| Resume work | `$sdlc-orch Read the tracker and resume the next task.` | `/sdlc-orch Read the tracker and resume the next task.` |

### Build a new app

```text
$sdlc-orch Build an inventory app for web and mobile in English and Arabic.
Share the Domain, Logic and Data projects. Plan the work, then implement
adding and listing products. Verify those functions locally.
```

### Fix an existing game

```text
/sdlc-orch Loading a saved game resets the player's language.
Trace the cause in the existing save and settings code. Fix it, run
the affected local tests and tell me what you verified.
```

Use either example with the other assistant by changing the first character
between `$` and `/`. Add **plan only** to request a proposal before edits.
For longer tasks, keep decisions, verification results and next steps in the
project's tracker and [handoff](templates/HANDOFF.md).

## Rules for every project

The full installer includes these [13 shared rules](core/GLOBAL_INSTRUCTIONS.md).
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
| 12 | Fix the root cause | Correct the defect at its source. Never use a fallback to hide it. Verify the original failure case. |
| 13 | Keep tests local | Run tests locally only. Each GitHub operation requires an explicit request. GitHub Actions require separate permission. |

## Personal instructions across PCs

Both assistants read the same optional file when you invoke the framework.

| Platform | Personal file |
| --- | --- |
| Windows | `%USERPROFILE%\.sdlc\INSTRUCTIONS.md` |
| Linux and macOS | `~/.sdlc/INSTRUCTIONS.md` |

Create the file if needed, add one preference per line and invoke the skill again.
For example, you can write “Show test results before the list of changed files.”
Keep credentials out of this file.

**On another PC**, run the installation command for that system. The 13 shared
rules come with the framework. To reuse your private preferences too, store
the file in a folder you sync and set the user environment variable
`SDLC_INSTRUCTIONS_FILE` on each PC to the file's absolute local path.
Restart the assistant after changing the variable. The installer does not sync
personal files. Project constraints take precedence over personal defaults.

## Updates and troubleshooting

**Update both assistants** by rerunning the [installation command](#one-command-installation-from-github)
on each PC, then restarting the assistant. The framework lives under
`~/.sdlc/framework/`. You can use it across projects without reinstalling.

| What you see | What to check |
| --- | --- |
| The assistant cannot find the skill | Start a fresh session under the account that ran the installer. Check for `skills/sdlc-orch/SKILL.md` under `~/.codex/` or `~/.claude/`. Codex may use a custom `CODEX_HOME`. |
| The installer reports an edited or unmanaged skill | Preserve your edits and compare the reported file with the managed version before retrying. See the [adoption guide](docs/ADOPTION.md). |
| One project still uses older rules | Look for a pinned `.agentic-framework/` in that project. It takes precedence and needs a separate, reviewed update. |
| The shell installer cannot find a tool | Linux and macOS need a shell, curl, tar, common Unix utilities and either sha256sum or shasum. |
| A Python tool will not start | Use Python 3.11 or later for the saved wizard, review records and local framework tools. Chat instructions work without Python. |

## Other installation options

Choose one installation method for each assistant. The one-command installation
above includes the full framework. These alternatives cover narrower needs.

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
| Understand the nine skills and how tasks move between them | [Skill catalog](skills/CATALOG.md) · [Orchestrator](skills/sdlc-orchestrator/SKILL.md) · [Delivery workflow](workflows/DELIVERY.md) |
| Choose platforms, languages and architecture | [Guided setup](docs/PROJECT_SETUP.md) · [Wizard and 19 profiles](docs/WIZARD.md) · [Mobile](plans/enhancements/wizard/MOBILE.md) · [Games](plans/enhancements/wizard/GAMES.md) |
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
