# Machine-wide Codex hooks

## Profile and runtime paths

Both host configurations support spaces, Unicode and straight apostrophes
in installation paths. Keep paths absolute. The installer quotes individual
arguments for the host shell and verifies existing hook commands before
replacing them. On Windows avoid shell expansion characters such as dollar
signs, percent signs, backticks and exclamation marks, and avoid typographic
quotation marks. The installer rejects these paths before writing hooks.

Use managed mode only when authorized to deploy reviewed software for every
Codex account on the computer. Review the installer and archive before
approving elevation. The helper runs with administrative privileges.
It checks the archive against its pre-elevation digest before importing
the extracted implementation. This detects changes during authorization.
Independently verify the source and publisher before installation.
[Codex system hooks](https://developers.openai.com/codex/hooks/) are trusted
by policy. No user trust records are written. Existing host restrictions
still apply. Claude Code keeps its own user settings.

## Install or upgrade

From a normal user shell with a reviewed 1.8.0 release, run one command.

Windows managed setup includes a versioned, private copy of
[CPython 3.14.8](https://www.python.org/downloads/release/python-3148/).
It selects the native x64, ARM64 or x86 embeddable ZIP. The installer
checks the pinned SHA-256 before use and again after elevation. It installs
the runtime under Program Files, without changing PATH or other apps.
Windows ignores SDLC_MACHINE_PYTHON in managed mode. Both Codex and
Claude hooks use this interpreter. Approve the Windows administrator prompt.

For an offline x64 installation, save the official runtime ZIP next to
the framework archive and the matching installer. Use the arm64 or win32
ZIP on those architectures.

    ./install.ps1 -Managed -Archive ./agentic-sdlc-1.8.0.zip -RuntimeArchive ./python-3.14.8-embed-amd64.zip

Rerun managed setup to migrate from 1.6.0. It replaces recognized hook
commands without running the previous interpreter. A new release inherits
the protected parent folder's access rules directly. A failed read check
must be investigated before relying on enforcement. Rollback to a previous
Windows application interpreter is refused. The runtime is shared with
Claude and remains installed after Codex policy removal.

Linux and macOS require sudo and administrator-owned Python 3.11+.

    sh install.sh --managed --archive ./agentic-sdlc-1.8.0.tar.gz

On Unix the machine interpreter defaults to /usr/bin/python3. Both hosts use that interpreter in managed mode. To use the official
macOS framework build, prefix the command with
`SDLC_MACHINE_PYTHON=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3`
using the installed version. User-writable runtimes are unsuitable.
Omit the archive option to download the current published branch.
Use the Codex target to omit Claude. Custom profile roots cannot deploy policy.

## Scope and checks

The protected release and hooks.json live under %ProgramData%\OpenAI\Codex
on Windows and /etc/codex on Linux and macOS (/private/etc/codex on macOS).
The installer reads back the policy and verifies all five commands and the
release digest. SessionStart, UserPromptSubmit, PreToolUse, PostToolUse and
Stop run as the Codex user. Logs and guard state stay in that account.
After committing, the installer runs the shared SessionStart command once
per selected host in an empty temporary directory as the installing user.
It checks the framework files and returned rule context. For Claude it also
checks all five saved entries and rejects disabled user hooks. This does
not launch Claude or confirm that organization policy permits those hooks.

The installer then queries the local Codex CLI hook inventory
under the installing user. It checks exact commands, enabled state and
managed trust for each event. This requires a Codex CLI supporting hooks/list.
If the check fails the installer returns an error and leaves the verified
machine policy in place. Run the verify command below after fixing the CLI
or checking organizational restrictions. Restart Codex to load changes. Check /hooks for disabled events or policy
restrictions. Registration checks cannot prove a running client loaded them.

Only the installing profile is migrated. Other accounts with earlier user
hooks should rerun the ordinary installer to remove duplicates. It detects
an existing machine release and leaves its version unchanged. On Windows,
ordinary profile refreshes keep Claude hooks on the verified private runtime.
The standard installer itself still requires Python on PATH.

The protected receipt records a digest of the private Windows runtime tree.
The installer checks the spelling of each release file and parent directory
against the manifest before copying files and before testing host startup.
Use the same capitalization on Windows, Linux and macOS. If a name differs,
restore the exact release contents before retrying.

Status, verification and rollback check for changed, missing or added files.
If a check fails, inspect the runtime before proceeding. Removal still works
when the original runtime is missing, using a trusted administrator interpreter.
Edited guard commands require manual reconciliation.

### Retrying an interrupted installation

Both installers serialize changes to the same profile with `~/.sdlc/.install-lock`.
If setup reports a lock, check for a running installation before investigating
a stale lock. When a profile write or elevation fails, setup restores the
previous files in reverse order and removes new, empty skill folders. If
another program changed a file in the meantime, setup preserves the edit
and reports the affected path. Review any incomplete rollback before retrying.
Empty skill folders left by older failed installs are reusable when there is
no matching receipt. Custom content is preserved.

On Linux and macOS, an incomplete rollback leaves the original files under
the reported private staging directory in `.sdlc`. Compare them with the
current settings before retrying. These backups may contain personal
configuration. Keep them private and remove them after resolving the conflict.

## Maintenance

From the reviewed release directory use the machine interpreter. On x64
Windows replace `python` in the examples below with
`& "$env:ProgramFiles\AgenticSDLC-Python-3.14.8-amd64\python.exe"`.
Use the installed architecture suffix on other machines.

    python -I -S -B scripts/managed_hooks.py status
    python -I -S -B scripts/managed_hooks.py verify

Use python3 on Unix. For rollback to the preceding machine release or
removal of all five managed registrations, run one of the following in
administrator PowerShell or prefix with sudo and use python3 on Unix.

    python -I -S -B scripts/managed_hooks.py rollback
    python -I -S -B scripts/managed_hooks.py remove

These operations preserve other system commands and user settings.
After removal, rerun standard installation for per-user Codex hooks.
If an older Python was removed, use a supported machine Python to upgrade
or remove the managed installation. Rollback requires the previous interpreter.
On reinstall, both setup scripts compare the existing user framework directory
with the extracted archive before changing either host's settings. Extra files,
including generated Python caches, can block reuse. Keep local work outside
the versioned framework directory. If setup reports a conflict, review and
move your additions out of that directory before retrying the same archive.

The installer refuses to activate or delete a release with unexpected files,
linked content or a changed digest. Inspect the reported release and restore
its reviewed contents before retrying. A stale .agentic-sdlc.lock
after abrupt interruption requires administrator inspection before removal.
