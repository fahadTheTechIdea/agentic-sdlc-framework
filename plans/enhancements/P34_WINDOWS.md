# P34 Windows managed runtime and permission repair

## Plan and evidence

1. Reproduce the private staging ACL, inspect P33 stage, publish, protect, command and install.ps1 against docs/CODE_MAP.md. Preserve the five events and all manifest skills.
2. Use a unique sibling directory under the protected parent. Validate inherited read and execute access and reject ordinary write grants. Verify the installed guard from the invoking account.
3. Provision a dedicated versioned Windows CPython from an official embeddable distribution. Verify pinned bytes at both privilege levels. Keep one elevation and use the same runtime for both hosts, including migration. Preserve standard installation.
4. Exercise staging, damaged inputs, real commands, repeat installation and migration in disposable locations. No changes to machine policy, hosted tests or GitHub operations.

5. Repair apostrophes in profile, interpreter and policy paths. Verify both hosts, reinstallation, migration, command integrity, and local packages with spaces and Unicode.

6. Correct Git Bash argument conversion for native Python, including profile changes, rollback and saved skill locations. Keep Linux and macOS paths native.

7. Test selected custom profile roots for both installers, including isolated profiles, unsafe paths, host-specific selection and repeated standalone installation.

8. Reject colliding host directories before release publication or writes to host settings. Test both installers and standalone registration with equivalent and distinct paths.

9. Remove workstation paths from host skill references, release receipts and agent context. Test both hosts in separate profiles, move a copy, validate the selected release and check packaged references.

10. Repair reinstallation after a profile move. Verify all five generated commands for the previous root, rebind them using the current installation and interpreter, and preserve modified or unrelated settings. Test Windows, Linux and macOS path forms locally.

11. Preflight all release paths for both hosts, including profile archive extras. Reproduce ambiguous names, reject them before copying and verify standard and managed installs locally.

12. Check documented Python commands from a separate project. Keep review records and inputs in the project and verify script references against the release.

13. Reproduce local settings copied by project adoption. Use the release inventory for both adapters and test adoption from a moved snapshot containing machine-specific files.

14. Reproduce rooted and ambiguous fixture paths, share release filename checks with evaluation setup and verify rejection before writes. Test from an unrelated directory.

15. Check installed resource and document references component by component. Reproduce invalid links masked by normalization, preserve valid sibling links and test from a relocated release.

16. Reproduce case-only release drift on Windows. Verify exact on-disk spelling in managed release hashing, staging and startup for both hosts before launching hooks.

## Research

[Python directory creation](https://docs.python.org/3/library/os.html#os.mkdir) documents private Windows permissions for mode 0700. [CPython embedding](https://docs.python.org/3/using/windows.html#the-embeddable-package) isolates Python from installed software. [Microsoft deployment guidance](https://learn.microsoft.com/en-us/dotnet/core/deploying/) distinguishes self-contained and shared runtimes. Use a private runtime with an explicit version and update path. Keep its license files.

The [Python 3.14.8 release files](https://www.python.org/downloads/release/python-3148/)
provide the official x64, x86 and ARM64 ZIP digests. Compare the bundled
checklist with the published digests on each runtime upgrade. Managed Unix
installs use the same standalone administrator-owned interpreter for both
hosts and reject symlinks resolving inside an application.

## Specification

R10. Both hosts must recognize intact user hook sets moved between profile roots. Never execute saved commands or reuse old executable locations for the new configuration. Reject mixed or edited sets before changes.

R9. Use framework-relative paths after resolving the project pin or the release under the installation base. Keep absolute launcher paths confined to local execution and policy configuration.

R8. When installing both hosts, equivalent profile roots must produce a clear conflict and leave host files and the installed release untouched. Retain independent single-host behavior.

R7. Resolve only selected host overrides. Require absolute custom roots before writes and keep standalone registrations inside the personal profile. Respect explicit isolated roots.

R5. Keep path components literal through platform-specific command quoting and upgrades. Do not execute settings to discover old runtimes.

R1. A fresh machine release must be readable by ordinary users and writable only by administrators and SYSTEM. Reject a broken installation before declaring success.
R2. Windows managed setup and both installed hook sets must work without Python on PATH or an application interpreter. Offline setup must accept a verified runtime archive.
R3. Existing settings, non-framework hooks, managed upgrades and rollback protection must survive migration. Reject tampered inputs and unexpected links.
R4. Limit changes to the framework and validate locally without changing the active installation.

R11. Require portable installation-relative release names, unique file and directory spelling and a reserved machine receipt path.

R12. Both hosts must run the review tool from the active project using the selected release. Document commands that accept spaces and reject machine-specific or missing script references.

R13. Project pins must contain the release inventory plus generated integration instructions. Keep local settings and unlisted files at the source. Resolve framework references from the selected pin.

R14. Installed evaluation cases use portable fixture-relative names under the selected workspace. Neither adapter may rely on the host OS to identify foreign roots or name collisions.

R15. Validate every named directory before processing parent links. Reject empty components, file-as-directory paths, foreign roots and redirected traversal. Only document links may navigate within the framework root.

R16. Metadata and payload names must match the release inventory on every filesystem. Reject missing, redirected and incorrectly cased components before use.

## Design

For R5, escape PowerShell literals and recover only a quoted runtime candidate before exact command reconstruction. Use shell quoting on Unix. Match the serialized policy prefix and verify every complete command.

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

For task 6, compute native paths at the shell boundary and preserve POSIX paths for shell filesystem checks. Reuse profile_update for both commit and rollback.

For R7, validate Windows profile and host roots before installation and check selected POSIX directories before staging. Pass standalone locations per call so later operations cannot inherit mutated defaults.

For R8, share normalized destination comparison with standalone registration. Pass selected roots through the existing check-profile stage, before release publication. Resolve aliases for comparison only.

For R9, store the archive-derived release path relative to the profile installation base. Route hook instructions through the existing host entry. Check the reconstructed launcher and relative context without printing the machine path.

Reviewed R16 against task 16 and mapped release_files, payload, stage, verify_start, inside_file and the disposable archive fixture. Reuse checked reads across both hosts and retain the existing digest format.

Reviewed R15 against task 15 and mapped inside_file, portable_asset_path and validate_links. Share the existing portable name checks with wizard, evidence and resource readers. Preserve exact spelling and valid document traversal.

Reviewed R14 against task 14 and mapped relative_path, load_cases, prepare, validate_release_paths and portable_asset_path. Share component checks while keeping the machine receipt reserved only for installations.

Reviewed R13 against task 13 and mapped plan, install, release_files, inside_file, redirected and wrappers. Replace recursive enumeration with exact checked reads. Keep existing project instructions and shared host routing.

Reviewed R12 against task 12, validate_links and the existing CLI flow test. Resolve KIT from the selected framework. Validate script names before removing fenced examples, without running documentation during validation.

Reviewed R11 against task 11 and the mapped release_files, check_profile, validate, asset_path_key and portable_asset_path. Use one shared check before opening manifest entries. Compare each path component without rewriting names.

For R10, preserve the hook CLI failure status and sanitized diagnostic with explicit exception chaining. Verify malformed settings for both hosts before handoff.

For R10, share the command serializer with a strict parser for prior user commands. Compare their complete rendering without opening old locations. Keep release and data paths relative to one profile installation. Preserve machine policy validation.

## Plan and map review

Self-review of P33, installer transaction and existing command builder found the temporary parent controls the release ACL. Reuse the policy lifecycle and separate the staging interpreter from the final command path. Keep the managed runtime outside the replaceable release tree.

Reviewed task 5 against R5, command, merge, active, verify_start and the existing host installation fixtures. Keep the managed trust boundary unchanged.

Reviewed task 6 against R5, profile_update, cleanup and the wrapper generation loop. Retain the PowerShell-only Windows managed entry point.

Reviewed R7 against task 7, register, main, host_path and existing installer callers. Preserve explicit profile isolation and existing default locations.

Reviewed R8 against task 8, register, check_profile, both installers and the mapped profile fixtures. Preserve all redirect checks and existing single-host behavior.

Reviewed R9 against task 9, instructions, verify_start, PowerShell and shell wrapper generation and host installation tests. Preserve existing receipt hashes and pin priority.

Reviewed R10 against task 10 and the mapped command, merge, refresh, managed startup and full installer tests. Keep managed machine registrations separate from user hooks.

Decision: ready
