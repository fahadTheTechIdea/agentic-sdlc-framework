---
name: sdlc-specification
description: Create measurable software specifications and Software Design Descriptions for features or new projects with material design scope.
---

# Specify outcomes and design

After planning, write or update the specification for every new project and capability. Apply rule 16 and trace requirements to the SDD, plan, map and checks.

Apply rule 14 before specifying new behavior. Link verified guidance and comparable workflows to acceptance criteria. See [shared rules](../../core/GLOBAL_INSTRUCTIONS.md).

Apply the [mandatory development rules](../../core/GLOBAL_INSTRUCTIONS.md) to the active project even when invoked directly.

Inspect the existing product, contracts and plans before proposing requirements.
Use `templates/SPECIFICATION.md` for intent and acceptance criteria, with stable
requirement IDs. Separate observed requirements, assumptions and recommendations.
Ask for unresolved consequential product choices; infer reversible details within
the authorized scope. Do not claim that a proposed requirement was approved.

For an existing feature, record the current behavior, proposed difference,
preserved behavior and acceptance examples side by side. Reconcile the active
specification after delivery. For a new product, agree on domain terms and the
first user journey. Obtain consequential decisions after inspecting existing
answers. Keep open questions visible in the plan.

For material design scope, fill `templates/SDD.md` with actual boundaries, data,
contracts, failure modes, security, migration, operations and verification links.
Use `core/ENGINEERING_STANDARDS.md` for SDD terminology. Reuse an equivalent
existing document instead of creating a parallel specification system.

Apply documentation maintenance in `core/ENGINEERING_STANDARDS.md`: update the
authoritative feature specification/design, preserve valid requirements and
delete obsolete documents and guidelines with repaired links. Label proposals so
they do not masquerade as the current implemented feature.

For layered setup use `docs/PROJECT_SETUP.md` and only selected profile/layer
blueprints. Record decision origin, uncertainty and dependencies in the existing
specification/SDD. Apply `core/TECHNOLOGY_FRESHNESS.md` to version-sensitive claims;
inventory entries are not verified support and observed pins are not upgrade consent.

Include the mandatory application foundations in
`core/LOGGING_AUDIT_NOTIFICATIONS.md`: shared Log, Audit and Notification Services,
and a UI Notification Service if a UI exists. Capture measurable event coverage,
exception/failure behavior and notification delivery outcomes. Reuse existing
contracts and `templates/OPERATIONAL_SERVICES.md`; distinguish implemented scope
from broader legacy gaps and headless UI non-applicability.

For affected security/reliability behavior, use `core/QUALITY_SECURITY_RELIABILITY.md`
to specify measurable allowed/denied operations, invalid configuration behavior,
timeouts/cancellation/duplicate requests, recovery objectives and runtime health.
Capture applicable gates in `templates/ASSURANCE.md` or existing acceptance records;
do not impose all checks on unrelated small work.

For store-bound deliverables, apply `core/PUBLISHING_REQUIREMENTS.md`: capture
actual store/target/form factor, account scope and intended release date. Separate
current SDK/target/content/privacy obligations, announced deadlines and unresolved
policy/console gates. Do not present dated profiles as guaranteed-current support.
