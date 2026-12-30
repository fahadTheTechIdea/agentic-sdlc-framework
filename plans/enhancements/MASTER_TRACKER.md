# Framework v1.2 — master tracker

Specification: [v1.2 scope](specs/V1_2.md).
Authorization: the baseline PR is merged. The owner explicitly requires master-only
maintenance and authorized updating the README and related documents directly on master.
Policy acceptance and release remain repository-owner decisions.

| Phase | Task | Status | Design/evidence |
| --- | --- | --- | --- |
| P1 | Inventory repository and recover available conversation context | Complete | [Assessment](../../docs/BASELINE_ASSESSMENT.md) |
| P1 | Constitution, evidence, SOLID, workflows and artifact templates | Implemented, review pending | [P1 design](P1_BASELINE_DESIGN.md) |
| P1 | Orchestrator, specialist skills and Codex/Claude wrappers | Locally verified; live acceptance pending | [P1 design](P1_BASELINE_DESIGN.md) |
| P2 | Validation, safe adoption and failure-oriented tests | Locally verified; live acceptance pending | [P2 design](P2_VALIDATION_DESIGN.md) |
| P2 | Windows/Linux CI workflow | Both hosted jobs passed for implementation revision 131c41e | [Hosted CI evidence](../../evidence/v1.2/HOSTED_CI.md) |
| P3 | Local checks and self-review | Passed: 32 tests, structure, wrapper parity and CLI adoption; self-review only | [Evidence](../../evidence/v1.2/VERIFICATION.md) |
| P3 | Branch/PR delivery | PR merged into master on 2026-10-19 at the owner's explicit request | [PR #1](https://github.com/fahadTheTechIdea/agentic-sdlc-framework/pull/1) |
| P4 | Master-only instructions and new/existing project usage guides | Updated; 32 local tests, structure, wrapper and skill checks passed | [P4 documentation plan and results](P4_MASTER_USAGE.md) |
| P5 | Logging, audit, exception and notification engineering practices | Framework rules implemented; 32 local tests passed; host installation state tracked per machine | [P5 plan and results](P5_OPERATIONAL_SERVICES.md) |
| P6 | Shared sdlc-orch entry name for Codex and Claude | Implemented; 32 local tests and eight entry/skill validations passed | [P6 alias update](P6_SHORT_ENTRY.md) |
| P7 | Nine researched assurance recommendations, skill routing and behavioral evaluation tooling | Implemented; 47 local tests and eight canonical skill checks passed; live model cases remain not run | [P7 plan and results](P7_ASSURANCE.md) |
| P8 | Layered project wizard with technology-specific decision trees | Layer designs maintained; initial terminal runtime and 19 decision profiles delivered in P12; broader inventory/deeper branches remain incomplete | [P8 layer design](P8_LAYERED_WIZARD.md), [P12 runtime](P12_WIZARD_RUNTIME.md) |
| P9 | Game-domain layers and engine-specific trees | Design prepared: G01-G09 and five engine/language blueprints including separate Godot C#/GDScript; engine/runtime acceptance not run | [P9 game design](P9_GAME_DEVELOPMENT.md) |
| P10 | Current Apple/Google/Steam publishing requirements and GDScript routing | Implemented; structure/parity, 47 existing tests and eight skill checks passed; official profiles dated 2026-10-19; app/account/store acceptance not run | [P10 publishing update](P10_PUBLISHING.md) |
| P11 | Guided setup, per-layer technology freshness and remaining publishing integration | Procedures/templates integrated; structure/parity, 47 regression tests and eight canonical skill validations passed; live task/runtime acceptance not run | [P11 integration](P11_INTEGRATION.md) |
| P12 | Interactive terminal wizard, catalog, persistence and dependency review | Implemented; 67 local tests, structure/parity and eight skill validations passed; actual Windows terminal start/resume verified with a synthetic fixture; 19 initial decision profiles | [P12 runtime](P12_WIZARD_RUNTIME.md) |
| P12 | Short wizard entry for both hosts | Added `sdlc-orch w` (`wizard` also accepted) as request routing in the same skill; no separate command or runtime change; author self-review, live shortcut behavior not evaluated | Canonical orchestrator and wizard guide; required checks recorded in local delivery report |
| P13 | Review cycle: parallel reviewer lanes, wait-for-all gate, capped builder rounds, approver, recorded human decision; Claude/Codex agent templates | Implemented, uncommitted; validator, wrapper parity, 58 review-cycle and 32 framework tests passed; ten gate mutations caught; wizard/eval suites not run; live host review not run; self-review only | [P13 plan and results](P13_REVIEW_CYCLE.md) |
| P35 | Godot 4.7 games and apps | Reused route, snapshot and process for both hosts. Passed 26 guard tests, the Godot wizard check, Windows install and upgrade, and skill validation. Includes all 16 rules, short follow-ups, cross-host handoff and configuration gates. README updated for 1.7.0 installation, activation and usage. Framework scope only. [Map checked](../../docs/CODE_MAP.md) | [Plan](P35_GODOT.md) [Spec](P35_SPEC.md) [Design reviewed](P35_DESIGN.md) |
| P34 | Windows managed installation repair and shell retry parity | Shared profile validation rejects unexpected entries, hard links, equal-size edits and incomplete archives. Reuse checks run before profile writes. Verified isolated guard startup for both hosts and rejection of disabled, missing or duplicate Claude hooks. Windows commands use system PowerShell by absolute path. Shell recovery verified under Git Bash for interrupted installs, second-host failure, and retry. Native Unix checks remain pending. Verified Windows profile locking, rollback on second-host failure, recovery of empty skill directories, and successful retry with Windows PowerShell 5.1 and PowerShell 7. Follow-up corrected TrustedInstaller handling and checked runtime tampering and Claude profile refresh. See .sdlc/review/P34-followup. Local 1.6.1. Verified the runtime package digest against Python.org, private x64 runtime, inherited Windows access, application interpreter rejection, migration and tamper detection in disposable folders. Native elevation and other platforms remain untested. [Map checked](../../docs/CODE_MAP.md) for stage, protect, merge and command. | [Plan](P34_WINDOWS.md) [Spec](P34_WINDOWS.md#specification) [Design reviewed](P34_WINDOWS.md#design) |
| P33 | 1.6.0 managed Codex hooks | README includes separate managed one-liners for Windows, Linux and macOS. R2–R4 follow-up. Six local managed tests cover file integrity, interpreter recovery, rollback, policy preservation and migration. Self-review recorded under .sdlc/review/P33. Native machine trust pending Windows, Linux and macOS checks. [Map checked](../../docs/CODE_MAP.md) against configure_hooks, guard, wizard_core and installation scripts. | [Plan](P33_MANAGED.md) [Spec](P33_SPECIFICATION.md) [Design reviewed](P33_SDD.md) |
| P32 | 1.5.1 documentation and distribution | Updated installation, usage, mapping, review and troubleshooting guidance. Staged archive, README links, adapter sync and 444 map entries verified locally. Focused tests passed 14 with 3 platform or permission skips. Workflow remains manual-only. | [README](../../README.md) |
| P31 | 1.5.1 map reliability | Self-reviewed. 9 map and 21 guard tests passed locally. Framework validation, adapter sync and 444 entries verified. Live sessions and native Unix pending. [Map checked](../../docs/CODE_MAP.md) against parser, synchronization and policy callers. Reuse existing engine. | [Plan](P30_MAPPING.md) |
| P30 | 1.5.0 automatic maps | Implemented. Local suite 175 passed and 7 skipped. Packaged Codex and Claude commands created and refreshed mixed-language maps in disposable Windows profiles. Native Unix and live host acceptance pending. [Map checked](../../docs/CODE_MAP.md) against code_map, policy, guard and wizard_core. | [Plan](P30_MAPPING.md) [Spec](P30_SPECIFICATION.md) [Design reviewed](P30_SDD.md) |
| P29 | 1.4.5 integration audit | Self-reviewed routing, permissions and evidence. [Map checked](../../docs/CODE_MAP.md) against callers. Local suite 170 passed, 7 skipped. ASP.NET offline checks passed. Live hosts and native Unix pending. | [Plan](P29_INTEGRATION_AUDIT.md) |
| P28 | 1.4.4 design review | Implemented and self-reviewed. 17 local guard tests, standalone verification, adapters and 408 map entries passed. Live host acceptance pending. [Map checked](../../docs/CODE_MAP.md) against policy and guard callers. Extend existing planning check. | [Plan](P28_DESIGN_REVIEW.md) [Spec](P28_SPECIFICATION.md) [Design reviewed](P28_SDD.md) |
| P27 | 1.4.3 planning and reuse | Implemented. Local verification passed for 16 guard tests, one standalone test, both adapters and 406 mapped symbols. Live host acceptance pending. [Map checked](../../docs/CODE_MAP.md) against routing and verification source. Extend existing policy, guard and templates. | [Plan](P27_PLANNING.md) |
| P26 | 1.4.2 feature research | Rule 14 covers online guidance, product comparison, citations, privacy and evidence gaps for both assistants. | [Research checks](../../docs/ENFORCEMENT.md) |
| P25 | 1.4.1 consistency fixes | Preserve plan and review scope, isolate test failures, compare exact Python symbols, separate remote operations and retain the latest host assessment. Local regression and installation checks only. Live host acceptance remains pending. | [Guard behavior](../../docs/ENFORCEMENT.md) |
| P24 | 1.4.0 automatic enforcement | Five host events, skill routing, bounded project memory, 13-rule review, supported source and tool checks, and completion feedback. Real host trust and semantic review remain separate. | [Local checks](../../docs/ENFORCEMENT.md) |
| P23 | Automatic design workflow and registration in 1.3.0-rc.8 | Full installers route ordinary project plans, builds, features and fixes through framework design and specialist skills. All wizard profiles collect identity decisions. Provider and host behavior require separate evidence. | [Automatic instructions](../../core/AUTO_START.md) and [registration](../../docs/BEEP_REGISTRATION.md) |
| P22 | Beep IdentityServer and store profiles in 1.3.0-rc.7 | SDK guidance pinned to e81b8886. Apple and Google requirements checked 2026-12-28 UTC. Live provider, device and store acceptance remain open. | [Identity](../../docs/BEEP_IDENTITY.md) and [release policy](../../core/PUBLISHING_REQUIREMENTS.md) |
| P21 | ASP.NET security in 1.3.0-rc.6 | Six assistant routes, 20th wizard profile, local planner and evidence checks, .NET 10 Domain, Logic, Data and ASP.NET Core kit. Local build and authorization/data checks passed. Host identity, actual sinks and application controls require integration evidence. | [Guide and controls](../../docs/ASPNET_SECURITY.md) |
| P20 | README rewrite | Lead with installation and first use for both assistants. Check relative links, anchors and command text locally. No remote installation or live assistant run. | [README](../../README.md) |
| P19 | Local tests and explicit GitHub permission | Supersedes P17 CI selection. Only manually requested structural checks remain in the local workflow. Remote settings unchanged. | [Rules](../../core/GLOBAL_INSTRUCTIONS.md) |
| P18 | Root cause fixes | Reject fallback code. Verify the original failure on the real path and report unresolved errors. | [Rules](../../core/GLOBAL_INSTRUCTIONS.md) |
| P17 | Minimal tests and focused verification | Call real Domain or target functions with required inputs and assertions only. Select affected checks for small changes. CI relies on an explicit major update designation for full runs. | [Testing rules](../../core/GLOBAL_INSTRUCTIONS.md) and [CI](../../.github/workflows/validate.yml) |
| P16 | Environment-aware agent policy and shared app/game defaults | Distinguish development, test and live actions. Extend all 19 wizard profiles with architecture, language and bounded operational service decisions. Runtime verification remains application-specific. | [Rules](../../core/GLOBAL_INSTRUCTIONS.md) and [wizard](../../docs/WIZARD.md) |
| P15 | Mandatory development rules | Environment wording superseded by P16. Enforce one-line class and function inventories, SOLID and replaceable components through all skill paths. The framework map covers 319 declarations. Automatic inventory checks here cover Python and the named functions in both installers. Application-specific coverage and actual resource identity require project evidence. | [Rules](../../core/GLOBAL_INSTRUCTIONS.md) and [map](../../docs/CODE_MAP.md) |
| P14 | Published framework comparison, portable preferences and skill evaluation | Full installation from GitHub on Windows, Linux and macOS. Added Unix installer and three-OS CI. Local Windows tests and Git Bash installation passed. [First three-platform run](https://github.com/fahadTheTechIdea/agentic-sdlc-framework/actions/runs/52210305859) passed installer tests on all three and surfaced macOS wizard path handling. Normalize only standard macOS temporary-root aliases and retain nested link rejection. Multi-PC sync and host behavior remain separate checks. | [Research and delivery plan](P14_GITHUB_SKILLS_RESEARCH.md) |
| Acceptance | Personal Codex and Claude skill discovery | Inventory verified for the owner's local installation on 2026-10-19; refresh checked per revision | Per-machine installation receipt/report; not a claim about all hosts |
| Maintenance | Documentation replacement/removal rule (2026-10-21) | Added to existing constitution/standards, delivery skills and templates; replace/remove is the default, no archive copies or extra fix plans; 67 tests, structure/link, adapter and eight skill checks passed; author wording review only | [Canonical rule](../../core/ENGINEERING_STANDARDS.md#documentation-maintenance-replace-or-remove); live model cleanup scenarios not run |
| Acceptance | Actual Codex and Claude task behavior | Not run | Needs recorded live scenario runs, separate from host inventories |
| Acceptance | Real application pilot and independent review | Not run | Owner selects pilot/reviewer |
| Acceptance | License copyright, policy acceptance, release/tag | Pending owner decisions | Existing license preserved |

Status records describe the stage reached; implementation is distinct from
local verification, hosted CI, human acceptance and release.

| Task | Reuse and evidence | State |
| --- | --- | --- |
| Generals Care | [Map checked](../../docs/CODE_MAP.md) and [standalone symbols](#standalone-generals-care) reviewed. No game editor or callers. Reuse Windows APIs and Python standard library. [Plan](MASTER_TRACKER.md#generals-care-plan) [Spec](MASTER_TRACKER.md#generals-care-scope) [Design reviewed](MASTER_TRACKER.md#generals-care-design) | Three tests passed. Hidden Tk previews and temporary round trips passed for both Steam configurations. Self-review only. Live writes and gameplay untested. |

## Generals Care plan

1. Trace the published 2.15 behavior and inspect the two local Steam installations without executing game or patcher code.
2. Implement a standalone Windows settings editor with diagnostics, explicit preview, backup and restore. Keep game files and security settings untouched.
3. Test on temporary files and inspect both live configurations read-only. Check the GUI without saving. Document evidence and remaining limits.

Research on 2026-12-30 included [GenPatcher](https://legi.cc/genpatcher/) for broad repair coverage and [GenTool](https://gentool.net/) for in-game enhancements. Avoid both downloaded fixes and loading extra code into the game. Use [Windows replacement guidance](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew) to consider failure modes. Keep a separate original before replacing a file in its own directory.

## Generals Care scope

For each installed Steam game, report file presence and current display settings. Offer current desktop size or explicit lower sizes and an optional lighter graphics profile. Preview exact edits and ask before saving. Preserve unrelated bytes including network settings. Undo only if the saved result still matches. Refuse ambiguous keys, missing files and redirected file links. Do not fetch content, elevate, start games or modify installed files, registry or protection. Users close games before saving.

## Generals Care design

Python 3.12 on Windows. A Tk window calls a byte-oriented settings transformer and a local file service. Query the Windows Documents known folder and 32-bit EA install keys. Accept OneDrive cloud placeholders while rejecting symlinks and junctions. Keep one pending undo per game, using an exclusive backup with original and result hashes. Stage in a temporary subfolder and recheck before replace. Errors remain visible. No logs. Use gettext for interface text.

## Plan and map review

1. Evidence limits the analysis to reported behavior. No sample execution.
2. The map and source show no game integration. The launcher and tests are the only new callers. Cloud reparse attributes on both live paths rule out blanket rejection. Refuse concurrent edits detected before replacement. Close games and wait for sync because there is no cross-process lock.
3. Verify byte preservation, ambiguous input, undo conflicts, backup integrity, UI and read-only detection. Never exercise saves against live games.

Decision: ready

## Standalone Generals Care

The standalone Windows tool sits outside the framework runtime.

| Symbol | Location | Behavior |
| --- | --- | --- |
| `locate` | `GeneralsCare/care.py:17` | Resolve Windows Documents and verify both game files via the EA install key. |
| `read` | `GeneralsCare/care.py:35` | Reject redirects, hard links and oversized or binary settings. |
| `edit` | `GeneralsCare/care.py:47` | Preview requested value spans while preserving unrelated bytes. |
| `backup` | `GeneralsCare/care.py:68` | Identify a single pending backup or report conflicts. |
| `name_for` | `GeneralsCare/care.py:75` | Bind the backup filename to both versions of the settings. |
| `commit` | `GeneralsCare/care.py:79` | Verify snapshots before replacing or restoring settings. |
| `window` | `GeneralsCare/care.py:104` | Build labels and choices, refresh and reset previews, and confirm writes. |
| `CareTests` | `GeneralsCare/test_care.py:7` | Check round trips, stale and altered files, and invalid keys on temporary inputs. |
