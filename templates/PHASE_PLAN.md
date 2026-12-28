# Phase <stable ID>: <title>

## Problem and acceptance criteria
<Specification IDs, observed problem, goals and non-goals.>

## Master tracker and reuse

<Active tracker row, class and function map, source and callers inspected,
existing symbols to extend, and reason for any new code.>

## Before implementation

<For new projects or capabilities link the specification and SDD after planning.
Review both against these tasks and the map. Resolve conflicts before coding.>

## Design and files
<SDD/ADR links; actual paths, boundaries/contracts and intended changes.>

<Affected documentation: existing authoritative paths to update; obsolete paths
to replace/remove and their replacements; unique content/tasks to preserve and
incoming links/indexes to repair. Reuse this plan for later fixes to its feature.>

## Tasks and execution order
| ID | Task | Owner | Dependencies | Check | Status/evidence |
| --- | --- | --- | --- | --- | --- |
| P1.A.1 | <atomic slice> | <role> | <IDs/none> | <check> | planned |

## Error handling, compatibility and recovery
<Failure behavior, existing users/data, rollback or compensation.>
<Log/Audit/Notification service reuse or missing foundations; UI Notification
Service if applicable; exception ownership, event coverage, audit consistency
and channel outage checks from OPERATIONAL_SERVICES.md.>

## Risks and decisions
<Known risks, open decisions, accountable owner and required authorization.>

## Verification and delivery
<Focused checks, required regression gate, review, smoke checks, evidence and gaps.>

<For version-sensitive work, link TECHNOLOGY_REVIEW.md or existing records and
sequence affected compatibility checks. For selected stores, link
PUBLISHING_READINESS.md: policy refresh, actual artifact, signing, account/testing,
review and release gates with owners; preserve source conflicts and unknowns.
Complete independent local work when external gates are deferred.>
