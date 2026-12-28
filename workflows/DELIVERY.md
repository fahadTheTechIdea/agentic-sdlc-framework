# Delivery workflows

## Plan and track first

Apply [rule 15](../core/GLOBAL_INSTRUCTIONS.md) across these routes. Always
use one master tracker. Check the map and source before adding code. Write
or update the linked plan before new projects, feature changes and multi-step
fixes. For a one-step fix record the approach and verification in the tracker.

## Select the smallest sufficient workflow

| Request | Required approach | Artifacts when justified |
| --- | --- | --- |
| Small reversible edit | Inspect → track and check map → edit → focused check → report | Existing task or PR note |
| Feature or significant refactor | Discover → plan → specify → design → review plan and map → implement slices → verify → review | Specification, SDD, tracker, verification |
| Bug | Reproduce → identify cause → smallest fix → regression check → review | Bug evidence; ADR only for a design decision |
| New project | Clarify outcomes → inventory constraints → plan → specification and SDD → review plan and map → first runnable slice → gates | Specification, SDD, RACI, plan, decisions |
| Existing project adoption | Inventory → map existing conventions → fill gaps → pilot one slice | Adoption mapping; preserve existing artifacts |
| Research or plan only | Inspect sources → alternatives → recommendation | Evidence-backed proposal; no implementation |
| Incident or risky migration | Establish impact → authorized containment → recovery/rollback → verify | Incident log, recovery evidence, accountable owner |
| Store-readiness or published-app update | Select actual store/target/account scope → refresh official requirements → verify artifact and external gates → deliver within authorization | Publishing-readiness matrix and scoped evidence |
| Significant or high-risk change needing independent review | Specify → build → review lanes in parallel on one revision → capped fix rounds → approver → accountable human for escalations → deliver within authorization | Review-cycle record under `.sdlc/review/` |

## Worked routes

- Existing retry defect. Trace a duplicate submission to its responsible
  boundary. Reproduce one request twice with a stable key. Assert one durable
  outcome, the intended audit trail, safe feedback and a distinct outcome for
  another key. Recheck the original request after fixing the cause.
- New inventory application. Define who can record a stock change and what
  insufficient stock means before choosing storage. Map the first acceptance
  example to an SDD boundary, a RACI owner and tests for authorized, denied
  and conflicting writes. A planning request ends with those decisions.
- Minor wording change. Inspect the intended text, edit within scope, check
  rendered or generated output where applicable and report the result.

## Phase gates

1. **Discover:** read applicable instructions, current state, source, tests and
   active trackers. Record proven facts separately from assumptions.
   Search for existing affected feature/fix documentation before creating files;
   apply documentation maintenance in `core/ENGINEERING_STANDARDS.md`.
   For guided setup use `docs/PROJECT_SETUP.md` and selected layer/profile
   blueprints. Reuse known answers; distinguish observations from recommendations.
2. **Specify:** problem, non-goals, requirement IDs, measurable criteria, constraints
   and owner. Resolve only decisions that block safe progress.
3. **Design:** boundaries, contracts, dependencies, failure modes, data/security
   considerations and alternatives. Use SDD and ADR proportional to impact.
   For stack/standard decisions apply `core/TECHNOLOGY_FRESHNESS.md`; preserve pins,
   inspect official lifecycle/compatibility sources and record affected layer checks.
   For applications, apply `core/LOGGING_AUDIT_NOTIFICATIONS.md` and complete the
   shared-service/event coverage matrix: Log, Audit, Notification and UI Notification
   Service when a UI exists. Reuse current implementations and track missing foundations.
   For store-bound delivery apply `core/PUBLISHING_REQUIREMENTS.md`; current SDK,
   target, privacy/content, account and distribution constraints inform design.
4. **Plan:** atomic tasks, ownership, dependencies, checks, recovery and scope.
   RACI assigns exactly one accountable role for each decision/deliverable.
   Record user authorization already present; do not invent a new approval gate.
   Select applicable assurance rules from `core/QUALITY_SECURITY_RELIABILITY.md`;
   map them to existing CI/acceptance commands and `templates/ASSURANCE.md` or
   existing records. For changed agent behavior select cases from `evals/README.md`.
5. **Implement:** one coherent slice at a time; reuse active code and contracts.
   Verify each slice. Keep trackers and decisions consistent with actual changes.
   Update the current documents in place and replace/remove obsolete guidance;
   preserve unique valid content and repair references in the same change.
6. **Verify/review:** use only focused checks for small changes. Run the
   full suite only for major updates. Check failure paths, SOLID tradeoffs, security and operational risks.
   Verify exception reporting, truthful audit outcomes, channel failure handling,
   redaction and UI notification isolation against the operational service matrix.
   Record self-review versus independent review accurately. When risk or governance
   calls for independent review of a significant change, run the bounded cycle in
   `core/REVIEW_CYCLE.md`; its gate result is review evidence, not delivery approval.
   Review affected documentation for contradictory current claims, stale links and
   obsolete instructions. Report its disposition in the existing verification
   record; do not create a replacement fix note while leaving old guidance active.
   Preserve test integrity and review test/lockfile changes. Verify applicable
   authorization/isolation, invalid configuration, timeout/cancellation/replay,
   restoration/migration, runtime health and dependency checks. Distinguish
   live agent scenarios from synthetic grader tests and record missing gates.
   For selected stores, recheck official sources/console scope and complete
   `templates/PUBLISHING_READINESS.md` or existing records. Keep artifact checks,
   real testing/review/account/timing gates and released status distinct.
7. **Deliver:** publish reviewable commits to the owner's designated branch, or
   use a branch/PR when that is the authorized project workflow. The framework
   source repository `fahadTheTechIdea/agentic-sdlc-framework` uses master directly
   unless its owner explicitly requests otherwise.
   Include outcomes, evidence and gaps. Release/deployment is a separate authorized
   action. Preserve a useful handoff for unfinished work.

## Working limits

Load the constitution and evidence policy once, then read only relevant skill
references. Set an effort/tool budget appropriate to the request. If repeated
attempts produce no new evidence, diagnose the cause and change approach;
escalate only when a user decision or external change is necessary. Record the
last useful result and next action rather than looping or declaring success.
Do not run parallel writers on shared files without explicit coordination.
