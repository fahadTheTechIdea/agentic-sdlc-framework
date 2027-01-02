# Adopt the framework in another project

The framework source is on `master`; the baseline branch has already been merged.
Choose either a user registration or a pinned project snapshot. Only the
user installer writes to host skill folders in your home directory.

## Full installation on Windows, Linux and macOS

[Windows managed setup](MANAGED.md) provisions its own Python. Standard setup needs Python 3.11+ and installs [local hooks](ENFORCEMENT.md) for each selected host. Review the commands and trust settings after upgrades.

Use the [one-command installation](../README.md#one-command-installation-from-github)
to install every skill for Codex and Claude Code. Use your normal account.
Rerun the same command on each PC to upgrade. Keep the installed framework
under `~/.sdlc/framework/`. A project pin takes precedence over that copy.
Skill wrappers store a relative release path such as `framework/<release-id>`.
Resolve it from the installation directory (`~/.sdlc` by default), even when
the hosts use custom configuration directories. Inside that release, resolve
skills, scripts and templates from the directory containing `framework.json`.
Run the installer on each PC and after moving a profile. Skill references
resolve under the profile's .sdlc directory. Hooks need absolute launch paths
because the host runs them from arbitrary projects. Setup rebuilds those paths
from the selected installation and local Python when all five copied hooks
match one generated command per host. Review incomplete or edited sets before
retrying. Install machine policy separately on each PC.
Personal instructions are never included in the download.

For a single host, save the linked installer and run
`./install.ps1 -Target codex` in PowerShell or
`sh install.sh --target codex` on Linux or macOS. Substitute `claude` as needed.
The Unix installer accepts `--archive path/to/framework.tar.gz` for an offline
GitHub source archive with one enclosing directory. Windows takes
`-Archive path/to/framework.zip`. The Unix installer records managed files
under `~/.sdlc/managed/`. Resolve any reported modified or unmanaged entries
before retrying. Keep your full installation separate from the optional
standalone registration below.

## User installation

Use Python 3.11+ from the extracted candidate directory. The user installer
registers the orchestrator only. It never installs either host. Choose one
host with `--host codex` or `--host claude` or omit it for both.

```text
python scripts/install_orch.py install --host codex
python scripts/install_orch.py install --host codex --write
python scripts/install_orch.py doctor --host codex
python scripts/install_orch.py rollback --host codex
python scripts/install_orch.py uninstall --host codex
```

The one-file distribution also works by manual copy as described in the
[quick start](../README.md#start-here). For managed installation, all changes
require `--write`. Rerun install to update from a new standalone source.
The entry has no runtime dependency on that source. Receipts under `~/.sdlc/`
store the installed version, content hash and prior standalone copy for
rollback. A legacy pointer has no independent content to restore. Modified
entries are preserved. Removal leaves personal settings alone. A successful
doctor check verifies the local file. Check discovery separately.

On each PC set the user environment variable `SDLC_INSTRUCTIONS_FILE` to
the absolute path of your own synced Markdown file. Use the same underlying
file on both PCs. Without an override, use `~/.sdlc/INSTRUCTIONS.md`.
The installer never reads or uploads its contents. Standalone defaults live in the distributed file. The full kit also has
[project policy](../core/GLOBAL_INSTRUCTIONS.md). Test with a harmless
heading preference and verify a second profile sees no private preferences.

### Check Codex discovery and upgrade from rc.1

Run `python scripts/check_codex.py` from the extracted candidate with Codex
CLI on PATH. It creates a temporary profile and two projects, queries the
CLI's skill inventory, then checks removal. It starts no model turns. This
tests discovery only. It cannot confirm which instructions a model follows.

Standalone registrations use `~/.codex/skills` and `~/.claude/skills`.
Set `CODEX_HOME` and `CLAUDE_CONFIG_DIR` to separate absolute directories
under your home directory to override them. Keep the same settings during
updates, diagnostics and removal. Single-host commands ignore the other
host's settings. The full installer also checks for conflicting profile roots
before publishing a release. On macOS use distinct names even on case-sensitive
volumes. Paths differing only in case or Unicode normalization on macOS are
treated as conflicts. Project registrations still use `.agents/skills` for Codex
and `.claude/skills` for Claude.
If rc.1 was installed, run `python scripts/install_orch.py uninstall --host codex`
from **rc.1**, review the preview, and repeat it with `--write` before installing
rc.2. Leave any unrelated or modified legacy skills alone.

## Get the framework source once

Use the extracted candidate folder as your framework source. Keep it
separate from the target application. The public Git branch can differ from
this package. For reproducibility, record the candidate version and archive
checksum before adopting it.

## Select the application and host

For a new application, create its folder first; the installer requires an existing
directory and does not scaffold application code or initialize Git. For an
existing application, use its repository root and inspect its instructions,
working tree and active plans before integration. Keep the framework source
folder and application folder separate.

Run from the selected framework directory containing `framework.json`. These examples use a sibling directory
named `MyApp`. Adjust the relative path to your application.

```text
python scripts/adopt.py "../MyApp" --adapter codex
python scripts/adopt.py "../MyApp" --adapter codex --write
```

Use `--adapter both` for one snapshot shared between Codex and Claude Code.
Choose this on the first install. A second installation over an existing pin
is refused. Single-host options include `--adapter claude` and `--adapter generic`. The first
command previews the exact file list; only `--write` writes. The installer
copies the release inventory under `.agentic-framework/`, adds selected host skill
wrappers, and creates `AGENTS.md` or `CLAUDE.md` only when missing. If the project
already has that instruction file, it is preserved and an integration snippet
is written inside `.agentic-framework/INTEGRATE.md`. Merge that snippet manually
into the existing instructions and inspect directory overrides. The snapshot
includes only release files and the generated integration guide. Local host
settings and unlisted files stay in the source installation. Resolve the pin
from the project root even when working in a nested directory. The installer
never overwrites a file, never creates a Git repository, and refuses an existing
framework installation or colliding skill path. Review before committing.

## Start the application session

Open a fresh Codex or Claude Code session in the application folder. Confirm
which project instructions were loaded and that `sdlc-orch` is available.
Use `$sdlc-orch` in Codex or `/sdlc-orch` in Claude Code, followed
by the outcome you want. You do not need to call every specialist skill. For
new applications, describe users, outcomes, technology and constraints. For
existing applications, name the feature/fix and ask the orchestrator to extend
the current code and plans. Add "plan only" when implementation is not wanted.

The installer has been tested for file behavior; live host discovery and behavior
remain separate checks. If the skill is missing, verify the selected host's
wrapper directory, existing instruction integration and relevant host settings.
For another task in the same project, use the installed snapshot and current
tracker/handoff. Reinstallation is unnecessary.

For guided new/existing project setup use [the conversation guide](PROJECT_SETUP.md).
Only invoke `sdlc-orch`; it selects the relevant layers and specialist procedures.
Capture stack/standard evidence with [technology review](../templates/TECHNOLOGY_REVIEW.md)
and store-bound gates with [publishing readiness](../templates/PUBLISHING_READINESS.md).
New snapshots also include [the terminal wizard](WIZARD.md), its catalog and tests.
Existing pinned snapshots are not silently upgraded; compare the new runtime and
instructions through the project's reviewed update process.

Commit and publish the reviewed adoption using the application's own authorized
Git workflow. The framework repository's master-only maintenance rule is not
automatically imposed on adopted applications.

## A second host and framework updates

For a second host, use the manual integration approach: create routing wrappers
following `scripts/sync_adapters.py`, with paths prefixed by `.agentic-framework/`,
and merge the snippet into the host instruction file. Do not rerun the installer
over an existing installation. Updates are deliberate reviewed diffs against a
new pinned version; no silent remote updates are implemented in v1.2.

When adding the second host manually, preserve the installed snapshot. Add only
that host's wrappers using the same canonical skill metadata and paths prefixed
by `.agentic-framework/`; integrate the existing snippet into its root instruction
file. Refuse colliding files instead of overwriting them, and confirm discovery
in the second host. The initial installer does not automate this second-host step.

Map your current plans, architecture records, ownership and verification to the
templates. Keep equivalent existing artifacts. Start with one runnable slice,
record evidence, and inspect loaded instructions/skill discovery in a fresh
host session. For generic chats use
`adapters/generic/SESSION_BOOTSTRAP.md`; there is no automatic skill discovery.

## Undo an adoption

To undo adoption, inspect the installation file list and remove only the added
files and any snippet you manually merged. Preserve subsequent project changes.
The installer is not transactional across disk failures; if interrupted, inspect
partial files before retrying. Preflight detects normal collisions before writes.
