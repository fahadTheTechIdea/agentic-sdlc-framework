---
name: sdlc-planning
description: Build phased software delivery plans, RACI ownership and traceability for multi-step implementation work.
---

# Plan delivery and ownership

For new projects and capabilities finish the plan before rule 16 documentation and review. Preserve plan-only scope.

Use rule 14 before planning any new capability. Record the research date, direct sources, product comparisons and design tradeoffs in the existing plan. See [shared rules](../../core/GLOBAL_INSTRUCTIONS.md).

Apply the [mandatory development rules](../../core/GLOBAL_INSTRUCTIONS.md) to the active project even when invoked directly.

For each significant acceptance criterion, assign a stable requirement ID,
task owner, affected contract and verification method. Check for requirements
without tests and tasks without requirements before implementation. Keep
unverified outcomes pending and link the actual results at handoff.

Follow rule 15 for every change. Maintain one master tracker. Before code,
link the active plan for new projects, feature additions and updates, and
multi-step repairs. Check the map and source and record reuse decisions.
For a one-step repair record the task and check in the tracker. For plans use
`templates/PHASE_PLAN.md` and `templates/RACI.md`. Sequence small reversible
tasks with explicit dependencies, acceptance criteria, checks and recovery.
Each RACI decision/deliverable has exactly one accountable named human/role
and at least one responsible executor. Identify which approvals are actually
required and which authorization already exists.

Apply documentation maintenance in `core/ENGINEERING_STANDARDS.md`. Reuse the
existing feature or phase document. Include deleting obsolete documents and guidelines and
repairing references in the same plan. Keep unresolved tasks when consolidating;
create a plan only where one is required and no existing plan owns the work.

Record risk and open decisions. Keep implementation, local validation,
independent review, CI and release status separate. Do not mark documentation
as implementation progress. Use `templates/RACI.json` if machine validation
is useful; explain any roles combined by one person and any self-review.

For application work, include the service coverage matrix and failure-path checks
from `core/LOGGING_AUDIT_NOTIFICATIONS.md`. Put missing Log, Audit and Notification
foundations, plus UI Notification Service for UI applications, in the first
appropriate runnable slice. Existing-project tasks extend the active services
within authorized scope and track wider gaps explicitly.

For selected store distribution, apply `core/PUBLISHING_REQUIREMENTS.md` and
`templates/PUBLISHING_READINESS.md`. Include applicable test-track duration,
account/signing, review, source-conflict and release-timing gates with real owners.
Finish independent work when accounts/hardware are deferred; do not imply a store
approval or public release from local implementation progress.
