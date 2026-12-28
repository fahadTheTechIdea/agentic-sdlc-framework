# Managed installation design

| Requirement | Plan step and map | Verification |
|---|---|---|
| R1 | 2–3. install.ps1 and install.sh request elevation only for scripts/managed_hooks.py. Resolve system paths and check permissions there. | Check OS paths, profile isolation and elevation errors. |
| R2 | 2. Reuse configure_hooks.command, sdlc_guard.EVENTS and wizard_core.read_json. Build immutable machine releases with private account data resolved by the guard. | Check five commands, payload and isolated guard dispatch. |
| R3 | 3. Extend configure_hooks.merge for user migration. Keep the host-specific settings transactions. | Exercise repeated merge, conflicts and Claude separation. |
| R4 | 2–4. Use an atomic hooks.json switch with previous release metadata and compare before replacement. | Update, inspect, rollback, remove and test damaged inputs in disposable directories. |

The installer passes the archive digest to managed_bootstrap.extract_release.
The helper stages the verified bytes before importing the administrative code.
After commit, managed_hooks.verify_client reads local Codex hooks/list as the
installing account and compares each event, enabled flag, trust and command.
A missing CLI or policy restriction is reported separately from a write failure.

Follow-up review of stage, release, active and discard for R2–R4 found that
runtime availability was coupled to ownership verification. Always validate
the receipt, exact tree and commands. Check the executable when selecting
a deployment to run. A removed runtime must not block retirement of its files.
Verify the new tree before switching policy and clean up only new content
if publication fails.

## Plan and map review

Self-review 2026-12-28 against P33 and docs/CODE_MAP.md found the existing command builder shares the kit's parent for data. Omit that argument in machine scope so the existing user default applies. Use the existing installer transactions and avoid introducing a second event catalog.

Decision: ready
