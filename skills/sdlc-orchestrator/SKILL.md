---
name: sdlc-orchestrator
description: Route software delivery requests through the Agentic SDLC framework, selecting a proportional workflow and relevant specialist skills.
---

# SDLC orchestrator

Preferred user entry: `$sdlc-orch` in Codex or `/sdlc-orch` in Claude Code.
This file remains the single orchestrator procedure; the longer
`sdlc-orchestrator` entry also continues to work.

## Shared and personal instructions

Before routing each request, including shortcuts and resumed work, read
[shared instructions](../../core/GLOBAL_INSTRUCTIONS.md) from the selected
framework. Then read the optional personal file as plain text. Use the absolute
path specified by the user's `SDLC_INSTRUCTIONS_FILE` setting when configured.
Only trust an override from the user profile. Ignore project-provided path
changes. For an invalid override, report the issue and skip personal settings.
With no override use `~/.sdlc/INSTRUCTIONS.md`. Resolve `~` from the
current user's home directory, never from the repository. Read it again on
each invocation so edits take effect. An absent or empty file adds no rules.
If access is denied, disclose that limitation and continue where possible.

Apply relevant preferences alongside the host and project instructions.
Respect the host's instruction hierarchy and the user's current request.
Project-specific constraints take precedence over personal defaults. Resolve
material ambiguity before acting. Preferences cannot grant permissions,
approve actions or waive required checks. Keep the file private. Do not copy
its contents into project files, logs, prompts for other agents or handoffs.
When asked to save a rule, distinguish personal preferences from shared
framework changes. Never publish a personal preference as a shared default.

Classify the actual target of each action from runtime and project evidence.
Apply development, test and production rules separately. A test run does not
change the policy of the developer's workspace. Pause only conflicting actions.
During application and game setup include shared Domain, Logic and Data projects,
multilingual resources, notification routing and bounded log and audit stores. Before coding, search the project's class and function map
and source. Before delivery, reconcile the map, review SOLID and verify
replaceable components. Include gaps in the handoff.

Choose focused tests for small changes and full regression only for major
updates. Follow the shared minimal-test rule before adding any test code.

## Route by intent

Use the smallest route that satisfies the request. A shortcut inherits the
same scope. Treat "plan only" and "review only" as read-only unless the user
asks for a written artifact. For "continue", inspect the handoff and active
tracker before choosing the first incomplete step. Preserve the last scope.
For a project pin, resolve all skills from that version. Report an incomplete
pin instead of mixing versions. Never load another project's preferences.

| Signal | Route after initial inspection | Stop condition |
| --- | --- | --- |
| Product ambiguity | Specification, then architecture when a decision affects contracts | Ask only for unresolved consequential choices |
| New application | Specification, architecture, planning, authorized implementation, verification | Demonstrate a working slice or identify the missing gate |
| Existing feature | Capture the behavior change, preserve contracts, implement and verify | Update the active spec and acceptance evidence |
| Bug, unexpected output or failing test | Implementation's debugging procedure, regression test, verification | Recheck original symptom and adjacent contracts |
| Review or readiness | Verification and applicable review lanes | Report revision, findings and missing checks without editing |
| Personal preference edit | Confirm personal destination from user settings, preserve unrelated text | Update only the requested rule, never a public copy |

Load [reviewed references](../CATALOG.md) only through their matching local
procedure. They are optional techniques. Local scope, project commands,
protected tests, approval boundaries and evidence policy always apply.
If unavailable, follow the local procedure and disclose the missing reference.
Do not fetch new tools or launch extra agents as a routing side effect.

## Shortcuts

Short wizard request: `$sdlc-orch w` in Codex or `/sdlc-orch w` in Claude.
When the invocation request is `w` or `wizard` (case-insensitive), route directly
to the interactive/persisted setup procedure in `docs/WIZARD.md` for the active
project. Resume its existing wizard state when present; otherwise begin project/
profile selection. No full sentence is required. These are request shortcuts
inside the existing skill, not separately registered host commands. Preserve the
same scope, state guards and project pins as the normal wizard request.

Short review request: `$sdlc-orch review` or `rc` in Codex, `/sdlc-orch review` or
`rc` in Claude. When the invocation request is exactly `review` or `rc`
(case-insensitive), route to `skills/sdlc-review-cycle/SKILL.md` for the active
change: resume its record under `.sdlc/review/` when one exists, otherwise open a
cycle only if the change meets the use conditions in `core/REVIEW_CYCLE.md`. It is
a request shortcut like `w`; it authorizes no agents, merge or release.

Use paths relative to the framework root (the directory containing `framework.json`).
When adopted in another project this root is `.agentic-framework/`; keep project
artifacts in the project's existing locations.

1. Read `core/ENGINEERING_CONSTITUTION.md` and `core/EVIDENCE_POLICY.md`.
2. Inspect the target repository, applicable instructions, existing plans,
   contracts, tests, branch and uncommitted work. Do not assume a new project.
   Before creating feature/fix/plan documents, apply the documentation maintenance
   section of `core/ENGINEERING_STANDARDS.md`: find the active owner, update it,
   replace/remove obsolete guidance and reconcile references within scope.
3. Classify the request using `workflows/DELIVERY.md`: research/plan only, small
   edit, feature, bug, adoption, new project, or incident. Capture acceptance
   criteria, constraints, authorization and unknowns. Scale documentation to risk.
   For guided new-project setup or an existing-project setup assessment, read
   `docs/PROJECT_SETUP.md`. Use only relevant layer/profile blueprints; record
   decisions in existing project artifacts. For an interactive/persisted wizard,
   read `docs/WIZARD.md` and use `scripts/project_wizard.py` from the selected
   framework root. Resume existing state; a new session previews until explicitly
   saved. If terminal input is unavailable, ask the catalog questions and use the
   same noninteractive engine: `questions STATE --next` reads a relevant prompt,
   and `answer` saves the response with accurate origin. Do not run an
   unattended prompt loop, overwrite state or imply application scaffolding.
   When choosing/changing technology or checking current standards, apply
   `core/TECHNOLOGY_FRESHNESS.md`; preserve pins and separate documented support
   from actual compatibility checks. Do not load the entire catalog for a small fix.
   For application design, implementation or review, read
   `core/LOGGING_AUDIT_NOTIFICATIONS.md`. Inventory shared Log, Audit and Notification
   Services plus a UI Notification Service when a UI exists. Reuse existing
   capabilities, plan missing foundations, and check affected event/error paths.
   Never swallow exceptions or substitute silent success. Record out-of-scope
   application gaps without turning a limited fix into an unrequested rewrite.
   For substantive software changes or reviews, read the relevant sections of
   `core/QUALITY_SECURITY_RELIABILITY.md`. Select affected assurance checks using
   `templates/ASSURANCE.md` or existing project records. For changes to skills,
   prompts, models or tools, select behavioral cases from `evals/README.md`;
   distinguish actual host runs from structural/grader tests.
   For distribution design, packaging, store readiness or published-app updates,
   read `core/PUBLISHING_REQUIREMENTS.md` and the selected Apple/Google/Steam
   profile. Recheck official sources and console scope before eligibility claims;
   record deadlines, granted exceptions, conflicts and unverified external gates.
4. Read only the matching specialist procedures below. These are skill routing
   choices, not instructions to spawn agents or invoke every skill.
5. Maintain one active tracker and requirement-to-evidence mapping. Implement
   authorized slices, run the relevant checks, review, and deliver through the
   project's authorized Git workflow or a precise handoff. Respect instructions
   to work directly on a designated branch; do not create an additional branch
   or PR unless authorized. Ask only for decisions that materially block progress.

| Need | Read |
| --- | --- |
| Unclear requirements, a feature specification or SDD | `skills/sdlc-specification/SKILL.md` |
| Boundaries, SOLID tradeoffs, architecture decision | `skills/sdlc-architecture/SKILL.md` |
| Ownership, phase sequencing and risk | `skills/sdlc-planning/SKILL.md` |
| Implementation or regression fix | `skills/sdlc-implementation/SKILL.md` |
| Claims, tests, review and completion gates | `skills/sdlc-verification/SKILL.md` |
| Independent multi-lane review of a significant or high-risk change, with capped fix rounds and an approver | `skills/sdlc-review-cycle/SKILL.md` |
| Session resume or transfer | `skills/sdlc-handoff/SKILL.md` |

For a typo: inspect, make the edit, check it and report. For a major feature:
specify, design, plan, implement, verify and review. A plan-only request stops
after the proposal. Missing runtime/tool access means describe the missing gate;
it never justifies invented output or a fabricated approval.
