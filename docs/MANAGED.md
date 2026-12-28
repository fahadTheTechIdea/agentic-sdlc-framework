# Machine-wide Codex hooks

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

From a normal user shell with a reviewed 1.6.0 release, run one command.

Windows PowerShell requires all-users Python 3.11+ under Program Files first
on PATH or selected using the SDLC_MACHINE_PYTHON environment variable.
Keep the previous user Python first on PATH when migrating existing
user hooks and select a separate protected interpreter for the machine.
Approve the UAC request.

    ./install.ps1 -Managed -Archive ./agentic-sdlc-1.6.0.zip

Linux and macOS require sudo and administrator-owned Python 3.11+.

    sh install.sh --managed --archive ./agentic-sdlc-1.6.0.tar.gz

The machine interpreter defaults to /usr/bin/python3. To use the official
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
After committing, the installer queries the local Codex CLI hook inventory
under the installing user. It checks exact commands, enabled state and
managed trust for each event. This requires a Codex CLI supporting hooks/list.
If the check fails the installer returns an error and leaves the verified
machine policy in place. Run the verify command below after fixing the CLI
or checking organizational restrictions. Restart Codex to load changes. Check /hooks for disabled events or policy
restrictions. Registration checks cannot prove a running client loaded them.

Only the installing profile is migrated. Other accounts with earlier user
hooks should rerun the ordinary installer to remove duplicates. It detects
an existing machine release and leaves its version unchanged. Edited guard
commands require manual reconciliation. If elevation or policy validation
fails, the user installer restores previous settings.

## Maintenance

From the reviewed release directory use the machine interpreter.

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
The installer refuses to activate or delete a release with unexpected files,
linked content or a changed digest. Inspect the reported release and restore
its reviewed contents before retrying. A stale .agentic-sdlc.lock
after abrupt interruption requires administrator inspection before removal.
