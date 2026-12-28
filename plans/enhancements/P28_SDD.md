# Design for the pre-implementation review

[Requirements](P28_SPECIFICATION.md) · [Plan](P28_DESIGN_REVIEW.md) ·
[Map](../../docs/CODE_MAP.md)

## Design and verification

| Requirement | Plan task | Existing symbols and changes | Local check |
| --- | --- | --- | --- |
| R1 | 2 | Extend sdlc_policy.route and guard history, process and instructions with design_review. | Exercise project, feature, mixed and resumed prompts. |
| R2 | 1, 3 | Reuse SPECIFICATION and SDD templates and the master tracker row. Keep proposed symbols outside the live map. | Review both skill paths and trace each requirement. |
| R3 | 2, 3 | Extend planning_check with one review validator using linked_document. Both process and evaluate already call planning_check. | Deny incomplete, aliased and stale inputs, allow corrected work. |
| R4 | 3, 4 | Keep existing plan-only, permissions and review-cycle boundaries. | Regression tests, local installed route preview and inventory checks. |

Keep validation in the standard-library policy layer. Inspect only bounded
local Markdown. Store the route flag without persisting document bodies.
No new persistence, identity, UI or remote services. Missing evidence returns
an actionable denial. Correct the documents, then retry. File times can
identify a later plan or specification edit, but do not certify semantic
agreement. A map evolves as implementation proceeds, so recheck affected
entries manually rather than invalidating review on every new symbol.

## Plan and map review

Self-review 2026-12-28. All four requirements have tasks and checks above.
The map and actual calls confirm a shared guard implementation. A proposed
second hook would duplicate both edit and completion checks. Extend the
existing checks instead. No unresolved design conflicts. Human approval
and live host acceptance are outside this review.

Decision: ready
