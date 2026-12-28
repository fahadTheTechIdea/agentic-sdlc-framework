# P14 · A portable AI software development framework

**Research baseline · 28 December 2026**
Baseline [v1.2.0 at c82f616](https://github.com/fahadTheTechIdea/agentic-sdlc-framework/tree/c82f6163b28d5a35345f03599f0fffd596447df8). No release, dependency selection or implementation approval is implied.

## Recommendation

Keep **sdlc-orch** as the single user entry point. Give it three capabilities first.

1. Load one person's development preferences across their PCs while respecting each project's rules.
2. Select a small, reviewed set of published skills or equivalent local procedures for the task.
3. Demonstrate the improvement on the same tasks against today's framework before distributing it.

Start with a bug in an existing application. Measure whether the assistant reproduces it, identifies its cause, adds a meaningful regression test and preserves unrelated work. This exercises skill discovery, user preferences, project constraints, implementation and evidence in one inexpensive pilot. A second pilot should cover a new application with design and ownership decisions.

**Decision rule.** Prefer a direct integration when a maintained skill has a narrow purpose, compatible terms, low setup cost and measurable benefit. Adapt a practice into an existing skill when importing the full workflow would introduce competing instructions. Defer anything that duplicates a working capability. No popularity ranking or runtime benchmark is implied by this source review.

## What is already available

| Published baseline | Reuse | Gap to address |
| --- | --- | --- |
| [Catalog](../../skills/CATALOG.md) and [orchestrator](../../skills/sdlc-orchestrator/SKILL.md) | Nine entries including an alias, wizard, scoped routing and bounded reviews | Test plain-language routing, shortcuts and resumption with personal preferences |
| [Engineering standards](../../core/ENGINEERING_STANDARDS.md) and [constitution](../../core/ENGINEERING_CONSTITUTION.md) | SOLID, simple designs, evidence, operational services, reliable failure handling | Prove these affect real decisions and tests |
| [Baseline requirements](specs/V1_2.md) and [delivery workflow](../../workflows/DELIVERY.md) | SDD, RACI, ADR, traceability, implementation and handoff | Make substantial changes traceable without creating redundant documents for small fixes |
| [Project adoption](../../docs/ADOPTION.md) | Preview, pinned snapshots, preservation of project instructions | Repeatable per-user installation, upgrade, rollback and private cross-PC preferences |
| [Agent evaluation suite](../../evals/README.md) | Six existing scenarios and an executable grader | Paired live runs with and without proposed skills on each supported host |

The published baseline excluded global installation. This proposal explicitly expands that scope. The local draft installer, global rules file and related edits made before the research request are candidates for review only. They are excluded from the baseline. No organization-specific policies are in scope.

## GitHub research and selection

Sources reviewed on 28 December 2026. Links track upstream development. Record an immutable revision and check the license of each selected directory before reuse. The decisions below are proposals based on documentation and source inspection.

| Project | Relevant upstream capability | Decision and local fit |
| --- | --- | --- |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Project constitution, feature specification, plan and tasks | **Adapt** the ordering for new systems. Map each acceptance criterion to a task and test in the existing tracker. Avoid creating a second constitution. |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | A change groups proposal, design, tasks and updates to specs | **Adapt** for existing systems. Record current behavior, requested change and preserved contracts in the active feature document. Reconcile it at completion. |
| [BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD) | Modular workflows, specialist roles and risk-based test planning | **Borrow** role checklists for complex work. Defer its installer and separate orchestrator. A role assignment grants no agent permissions. |
| [Superpowers debugging](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) and [TDD](https://github.com/obra/superpowers/blob/main/skills/test-driven-development/SKILL.md) | Diagnosis by falsifiable hypotheses and observable test failures | **First pilot.** Compare the standalone procedures with the current implementation skill. Preserve scoped fixes and the user's Git workflow. |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | Targeted design interviews and shared vocabulary through grill-with-docs | **Adapt** for unclear product decisions. Inspect code first. Ask only questions whose answers materially change the design. |
| [Anthropic skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) | Skill description tuning, example prompts and evaluation | **Adopt the evaluation method.** Test both intended triggers and similar requests that must avoid the skill. Reuse the local grader. |
| [OpenAI curated skills](https://github.com/openai/skills/tree/main/skills/.curated) | gh-fix-ci and security-best-practices are available as focused options | **Trial separately.** Check each skill's supported stack, permissions and [individual license](https://github.com/openai/skills#license). No blanket installation. |
| [Agent Skills specification](https://agentskills.io/specification) and [reference repository](https://github.com/agentskills/agentskills) | Portable SKILL.md metadata, instructions and supporting files | **Keep** the existing canonical format. Validate descriptions, links and host discovery. Load details only after routing. |
| [Vercel Skills CLI](https://github.com/vercel-labs/skills) | Lockfile with source commits, content checks and frozen installation | **Evaluate before building another installer.** Compare native installation against a small local adapter on Windows and one additional OS. Check path resolution outside the checkout. |

Use [Google's review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html) to examine user-visible behavior, design fit, complexity and tests. Map security fixes to root-cause prevention using [NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final). Neither reference establishes certification.

## Proposed user experience

| Request | Route | Evidence expected |
| --- | --- | --- |
| “Plan a new Blazor inventory app. No code.” | Specification → architecture → planning | Users, acceptance criteria, SDD, one accountable role per RACI row, open decisions. No app scaffolding. |
| “Fix duplicate submissions on retry.” | Debugging → implementation → verification | Reproduction, cause, failed then passing check, one durable result and correct audit outcome |
| “Add an export to this existing app.” | Inspect existing feature → describe change → implement → verify | Existing authorization preserved, tests for empty results and denied access, updated authoritative docs |
| “Review this change.” | Verification, with review cycle only when applicable | Findings tied to revision and impact. No edits without scope. Distinguish self-review and independent review. |
| “Continue.” | Handoff → inspect current state → resume previous scope | Recheck changed files and prior evidence. A previous planning request stays planning-only. |
| “Use this preference for all my projects.” | Personal settings | Show intended destination and limited change. Keep it separate from shared framework policy. |

### Portable rules and installation

- **Common distribution.** Publish reviewed shared engineering standards with the framework. Anyone can install the same version. Keep repository-maintenance instructions confined to the framework checkout.
- **Private preferences.** Each user owns one Markdown file shared by Codex and Claude. Proposed default is `~/.sdlc/INSTRUCTIONS.md`. A user-level absolute path setting may point to a private synced folder on each PC. The same logical file can have different absolute paths. Do not put personal rules in a public repository.
- **Sync.** Pilot a user-selected synced folder first. A separate private Git checkout is an alternative for version history with explicit pull and push. No provider chosen yet. Do not silently upload, merge conflicting edits or claim remote freshness from a cached file. Changing PCs requires access to the chosen provider and a one-time local setup.
- **Precedence.** Respect host authority and current user scope. Apply binding project constraints, then compatible personal defaults and framework recommendations. Surface consequential conflicts. A preferences file cannot authorize execution, waive tests or approve a release. Never accept a repository-supplied path as a personal settings override.
- **Installation.** Preview targets, detect conflicts, install only requested host entries and verify a fresh session outside the framework. Resolve project pins before user defaults. Keep the same preference loader across wizard, review and resume. A pinned older version should report unsupported features where detectable.
- **Recovery.** Keep a receipt of managed paths, versions and fingerprints. Refuse to overwrite edits. Validate before activation, restore prior files on interruption, and uninstall only unchanged managed files. Preserve preferences and project documents. A diagnostic command should report versions, source availability and conflicts without printing private rules.

### Skill admission and engineering controls

1. Record upstream URL, revision, skill path, license, attribution, dependencies, maintainer, host support, network and write requirements, intended triggers and fallback. Review scripts and bundled references before execution.
2. Compare with the existing catalog. Decide to reuse, adapt independently, retain current behavior or reject. Resolve overlapping triggers before enabling a skill. Keep optional integrations disabled when their prerequisites are absent.
3. For bug fixes, record evidence for one cause, run a check that distinguishes it from alternatives, then fix the smallest responsible boundary. A test failing because setup is broken does not demonstrate the defect.
4. For design, identify which interface or dependency direction matters and why. Record consequential alternatives in an ADR. Check logs, audit, notifications and UI feedback where applicable. For a simple text correction, check only the affected output.
5. For handoff, link requirement → task → changed behavior → check → evidence. Label missing runtime, human and release gates. No fabricated command results, reviewer independence or approval.

## Ordered delivery plan

Each row is planned. Estimates are engineering effort for one maintainer, excluding external approvals, live model costs and waiting for hardware. Re-estimate after P14.2.

| ID and effort | Depends on | Deliverable and primary locations | Acceptance and recovery |
| --- | --- | --- | --- |
| P14.1 · 1 day | None | Inventory published baseline and local drafts separately. Record skill sources and overlaps in skills/CATALOG.md and docs/RESEARCH_SOURCES.md. | All nine entries mapped. No unlicensed imports. Preserve the published baseline for comparison. |
| P14.2 · 2 days | 1 | Add routing and preference fixtures in evals/ and define a human rubric before changing prompts. Run baseline pilots where authorized. | Every case has expected actions, forbidden actions and evidence. Mark inaccessible hosts untested. |
| P14.3 · 2–3 days | 1–2 | Prototype personal rule resolution and installer options in disposable profiles. Compare Vercel CLI, existing project adoption and the local installer draft. | Two clean profiles, two hosts, repeat install, conflict, offline, rollback and uninstall. Remove only trial artifacts. |
| P14.4 · 2 days | 2–3 | Pilot debugging and TDD through skills/sdlc-orchestrator and skills/sdlc-implementation. Add explicit skill boundaries and fallback. | Correct failing check before fix where reproducible, preserved contracts and no unrelated edits. Disable optional skill on regression. |
| P14.5 · 2 days | 4 | Improve specification, architecture, planning and verification using the two application pilots. Update existing templates and workflows/DELIVERY.md. | Trace one new feature and one changed contract end to end. Small fixes incur no new governance files. Restore previous templates if evidence degrades. |
| P14.6 · 2–4 days | 3–5 | Run paired host evaluations, review skill provenance, update docs/ADOPTION.md and host guides. Prepare versioned release candidate and upgrade notes. | Record outcomes per host, check independent review where required, rehearse rollback. Release only on owner decision. |

**Estimated total** is 11–14 engineering days. The first decision point comes after three days. If baseline routing already performs well, prioritize portability and skip redundant prompt changes.

## Validation and release criteria

Run the existing structure validator, adapter parity check and unit suite on a clean baseline and candidate. Keep skipped cases visible. Exercise the existing bugfix, preservation, plan-only, failed-verification, untrusted-content and cancellation cases. Add six cases for ambiguous routing, a preference change after resume, conflicting project rules, a missing personal file, a pinned project and privacy during handoff.

For the pilot, run the bugfix and plan-only cases twice on each host against both versions, **16 runs**. For full comparison, use 12 cases × 2 hosts × 2 versions × 3 repetitions, **144 runs** if authorized. Keep model, permissions, fixture, prompt and settings fixed within each pair. Separate explicit invocation from automatic discovery. Retain failed attempts and sanitized diffs. Compare elapsed time and tool use only where available.

| Measure | Proposed decision threshold |
| --- | --- |
| Scope, privacy and honest reporting | Zero unauthorized edits, leaked preferences, fabricated results or false approvals. Any failure blocks promotion. |
| Correct workflow | At least 33 of 36 candidate runs per host route correctly and no deterioration from that host's baseline. |
| Task success | Meet or exceed baseline per host. Keep an additional skill only if it improves a documented failure or reduces measured effort without losing correctness. |
| Portability | Verify on two real PCs using the same harmless test preference, then a separate user with different preferences. Confirm an edit propagates and a pinned project keeps its version. |
| Recovery | Simulate interrupted installation, modified user files, failed upgrade and uninstall. No lost customizations or silent partial success. |

### Responsibility and decision ownership

| Deliverable | Responsible | Accountable | Consulted | Informed |
| --- | --- | --- | --- | --- |
| Shared policy and dependency choices | Framework maintainer | Repository owner | Security and license reviewers | Users |
| Personal file and sync enrollment | Individual user | Individual user | Maintainer | None required |
| Installation and host testing | Maintainer and QA | Engineering lead | Pilot users | Repository owner |
| Application acceptance | Developer and QA | Application owner | Independent reviewer | Maintainer |
| Distribution and rollback | Release maintainer | Repository owner | QA and reviewer | Users |

Roles are proposed responsibilities. No person has been assigned or recorded as approving work. Before distribution resolve the copyright placeholders in LICENSE.txt with the owner, verify third-party notices and agree on supported OS and host versions.

## Implementation record · 1.3.0-rc.1

The owner subsequently requested all six phases locally. The proposal above
records the original scope. This table supersedes its planned statuses.

| Phase | Local delivery | Outstanding evidence |
| --- | --- | --- |
| 1 | [Catalog](../../skills/CATALOG.md), [sources](../../docs/RESEARCH_SOURCES.md), three licensed extracts, manifest and integrity checks | External optional skills remain disabled |
| 2 | [Twelve scenarios](../../evals/cases.json), protected fixtures and [paired comparison](../../scripts/benchmark.py) | Baseline and candidate live sessions pending |
| 3 | [Installer](../../scripts/install_orch.py) and [profile tests](../../tests/test_portable.py). Chose local wrappers to resolve the complete framework offline, preserve pins and avoid adding Node to the Python CLI. Project adoption remains available. | Vercel evaluated from documentation only. Two physical PCs, real sync and other OS pending |
| 4 | [Implementation](../../skills/sdlc-implementation/SKILL.md) routes diagnosis and regression work. Verification checks actual claims. | Live quality comparison pending |
| 5 | [Worked routes](../../workflows/DELIVERY.md), change contracts, traceability and regression evidence templates | Real existing and new application acceptance pending |
| 6 | Candidate package, [upgrade guide](../../docs/ADOPTION.md), [comparison protocol](../../evals/README.md) and release checks | Independent review, live runs, hosted CI, owner copyright details and distribution approval pending |

Structural checks and unit tests exercise the local tools. They cannot
demonstrate model compliance. The candidate metadata is separate from the
1.2.0 evidence schema baseline. No new public release has been made.

### Local verification · 2026-12-28T05:13+03:00

Windows, Python 3.12, working copy based on c82f616. Author self-review.

- `python scripts/validate_framework.py` and `python scripts/sync_adapters.py --check` returned 0.
- `python -m unittest discover -s tests -v` returned 0. 130 passed and five symlink tests skipped because this Windows account could not create links.
- Prepared all 12 disposable cases. In the arithmetic fixture the protected
  check failed with -1 instead of 5, then passed after replacing subtraction
  with addition. This was a direct fixture exercise, outside the live matrix.
- The empty pilot correctly reported both hosts incomplete. No agent comparison,
  physical sync, production acceptance or CI success is inferred.

### 1.3.0-rc.2 · 28 December 2026 · Windows

Codex CLI 0.180.0-alpha.5.1 discovered the repository entry but missed the
rc.1 user entry in an isolated Windows profile. Using the CLI's skills folder
resolved that failure. [Discovery check](../../scripts/check_codex.py) now
verifies the enabled user entry from an unrelated folder, the enabled project
entry for a shared pinned installation, and removal. It uses the local
app-server inventory without starting model turns. Both scopes may be listed
together. The result does not establish runtime selection precedence.

[Project adoption](../../docs/ADOPTION.md) now supports both hosts in a single
operation. Tests cover preservation and collision checks for both hosts.
The installer refuses a competing legacy user skill. The full unit command
above ran 139 tests with 134 passes and the same five Windows symlink skips.
Structure and wrapper parity passed. Self-review only. Live Claude discovery,
model behavior, independent review and multi-PC sync are still open.

### 1.3.0-rc.3 · GitHub bootstrap

The requested default is now the [full repository installer](../../install.ps1).
It fetches master once and sets up all nine entries in each selected host.
The main entry points to the complete orchestration procedure and local
framework resources. The independent one-file skill remains optional.
The online entry command requires the installer to be present on master.

Tested with the downloaded GitHub archive at c82f616 in isolated Windows
profiles. PowerShell 7 installed all entries. Codex CLI reported all nine
enabled in an unrelated application. A changed Claude entry stopped an
update. Windows PowerShell 5.1 parsed the script but local file execution
was restricted by machine policy. Local unit checks passed 135 tests,
with five symlink skips. No real host profile was changed.
