# P34 Windows managed runtime and permission repair

## Plan and evidence

1. Reproduce the private staging ACL, inspect P33 stage, publish, protect, command and install.ps1 against docs/CODE_MAP.md. Preserve the existing five events and 10 skills.
2. Use a unique sibling directory under the protected parent. Validate inherited read and execute access and reject ordinary write grants. Verify the installed guard from the invoking account.
3. Provision a dedicated versioned Windows CPython from an official embeddable distribution. Verify pinned bytes at both privilege levels. Keep one elevation and use the same runtime for both hosts, including migration. Preserve standard installation.
4. Exercise staging, damaged inputs, real commands, repeat installation and migration in disposable locations. No changes to machine policy, hosted tests or GitHub operations.

## Research

[Python directory creation](https://docs.python.org/3/library/os.html#os.mkdir) documents private Windows permissions for mode 0700. [CPython embedding](https://docs.python.org/3/using/windows.html#the-embeddable-package) isolates Python from installed software. [Microsoft deployment guidance](https://learn.microsoft.com/en-us/dotnet/core/deploying/) distinguishes self-contained and shared runtimes. Use a private runtime with an explicit version and update path. Keep its license files.

The [Python 3.14.8 release files](https://www.python.org/downloads/release/python-3148/)
provide the official x64, x86 and ARM64 ZIP digests. Compare the bundled
checklist with the published digests on each runtime upgrade. Managed Unix
installs use the same standalone administrator-owned interpreter for both
hosts and reject symlinks resolving inside an application.

## Specification

R1. A fresh machine release must be readable by ordinary users and writable only by administrators and SYSTEM. Reject a broken installation before declaring success.
R2. Windows managed setup and both installed hook sets must work without Python on PATH or an application interpreter. Offline setup must accept a verified runtime archive.
R3. Existing settings, non-framework hooks, managed upgrades and rollback protection must survive migration. Reject tampered inputs and unexpected links.
R4. Limit changes to the framework and validate locally without changing the active installation.

## Design

R1 maps to step 2, managed_hooks.stage and protect. Use direct sibling creation and atomic rename. Verify Windows ACLs with a real local directory test.
R2 maps to step 3, install.ps1, a runtime package helper and configure_hooks.command. Verify SHA-256 before extraction, recheck after elevation, validate the installed runtime tree before reuse and keep the framework archive check. Exercise the private interpreter under isolated mode.
R3 maps to steps 2–4, configure_hooks.merge and managed_hooks.deploy. Reconstruct old commands without executing them. Preserve unrelated entries. Exercise repeat setup, conflict handling and removal.
R4 maps to step 4, disposable test profiles, framework validator, adapter and symbol inventory checks.

An explicit profile root selects isolated scope even if it is also the process
home. In this scope, machine policy and assistant environment overrides must
not affect the fixture. Only a normal installation can request elevation.

## Follow-up review of R1 through R4

1. Align Assert-SdlcRuntimeAccess with protect for the exact Windows servicing
   identity. Test inherited permissions on actual system paths read-only and
   verify rejection of a user-owned directory.
2. Bind the private runtime file list and hashes to the protected release
   receipt. Recheck on status, verification, repeat setup and rollback. Keep
   temporary bootstrap files outside that tree. Allow removal after runtime loss.
3. Keep the verified machine interpreter for Claude during an ordinary profile
   refresh. Preserve explicit profile isolation. Check the actual command paths,
   corruption handling, updates and both hosts in disposable profiles.

## Interrupted install and retry checks

1. Reproduce late Windows failure with a conflicting second host. Check
   Add-SdlcWrite, Assert-SdlcDirectory, the pending file loop and the real
   installer tests against the map.
2. Serialize profile changes, publish complete files atomically and undo
   only the writes still owned by this run. On failure remove newly created
   empty skill folders. Keep other files and pre-existing directories.
3. Accept empty unclaimed skill folders left by older interrupted attempts.
   Reject modified skills and unrecognized contents. Test retry, conflicts,
   concurrent installs and preservation of existing user settings.
4. Check the managed lifecycle and packaged profile setup locally. No live
   installation, system changes or remote operations.

## Shell installer parity review

1. Check the shell installer and profile recovery against the code map,
   wizard_core.atomic_write, safe_destination, digest and the Windows retry tests.
2. Preserve the existing staged inputs and profile lock. Publish files with the
   shared atomic writer and track skill and receipt writes separately.
   Restore only unchanged installer output on error. Keep the pre-install
   copies for inspection when a conflicting edit prevents a full rollback.
3. Allow an unclaimed empty folder on retry. Reject custom contents and links.
   Verify rollback, repeated installation and both hosts in disposable roots.
   Keep native platform results separate from Git Bash checks.

## Follow-up on activation

1. Reuse command construction, merge and verify_client to validate saved settings and reject conflicting guard registrations.
2. Run SessionStart in an empty temporary directory with the selected interpreter for each managed target. Check routing output and required files.
3. Exercise missing, disabled and duplicate registrations and verify local packaging.

## Follow-up on profile reuse

1. Reuse the managed tree checks and release_files for both installation entry points.
2. Before profile writes, reject incomplete archives and unexpected, linked or changed files in a reused framework directory. Preserve conflicts for inspection.
3. Test refusal, unchanged settings and retry in a disposable profile. Recheck managed release integrity.

## Plan and map review

Self-review of P33, installer transaction and existing command builder found the temporary parent controls the release ACL. Reuse the policy lifecycle and separate the staging interpreter from the final command path. Keep the managed runtime outside the replaceable release tree.

Decision: ready
