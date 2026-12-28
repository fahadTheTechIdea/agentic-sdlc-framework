# Verification: <scope>

Revision: <full SHA>; working tree/patch digest: <value>; environment: <value>
Date/time with zone: <ISO timestamp>; reviewer: <name/role>; review type: <self/independent>

| Requirement | Implementation | Check/command | Exit/status | Output evidence | Limitations |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | <path> | <exact command/scenario> | <actual value/not run> | <locator> | <scope/gaps> |

## Test scope

<Small or major, affected functions and direct consumers, selected tests and
matched count. Justify a full run by major impact. Check that tests use the
real target without duplicate logic or extra test infrastructure.>

## Regression evidence for behavior changes

| Requirement / task | Symptom and predicted cause | Before check and expected failure | Same check after change | Adjacent contracts |
| --- | --- | --- | --- | --- |
| <IDs> | <observation and hypothesis> | <command and observed result or missing gate> | <result and locator> | <preservation evidence> |

## Development rules

- Which target did each action affect? Record the policy evidence without secrets.
- Show local work avoids test resets and production approvals. Confirm tests
  touch only isolated fixtures and a live endpoint mismatch blocks live writes.
- Verify shared logic across clients or games, including a replacement adapter.
- Check two languages, missing translation errors, plural forms, layout and translated failures.
- Exercise independent log and audit quotas, rotation, holds and channel outages.
- Which code was reused? Link the map and the symbol coverage check.
- Which SOLID decisions and provider substitution tests protect the contract?
- Record skipped checks, reasons and unresolved risks.

## Review findings and disposition
<Actionable defects, severity, resolution or accepted risk and decision owner.>

## Operational service checks for application changes
<Link the completed OPERATIONAL_SERVICES.md matrix or equivalent. Verify shared
Log/Audit/Notification implementations and UI Notification Service if applicable;
no swallowed exceptions or false success; correlated/preserved causes and audit
outcomes; redaction, delivery failures/retries and UI isolation. Record actual
evidence and every unverified provider/coverage gate; headless UI needs an N/A reason.>

## Quality, security and reliability checks
<Link the completed ASSURANCE.md matrix or existing equivalent. Record required
gate commands/baselines, test modifications and reasons, applicable authorization,
config, retry/cancellation, restore, health and dependency checks. For agent behavior
record actual case runs separately from grader tests. Mark N/A and not_run honestly.>

## Technology and standards checks

For changed technology/standard claims, link [technology review](TECHNOLOGY_REVIEW.md)
or equivalent and distinguish inspected-source evidence from executed compatibility.

## Publishing readiness checks

<For selected stores, link PUBLISHING_READINESS.md or equivalent. Record live
official policy checks, effective dates/conflicts/exceptions, actual artifact
verification and separate account/testing/review/public-release evidence.>

## Completion assessment

Documentation reconciliation: <updated/replaced/removed paths, current authority,
incoming-link checks, obsolete-instruction review and any unresolved conflict.
Preserve required historical evidence; do not report semantic consistency from
link checks alone. Apply the existing engineering standards; no new fix document.>

<Met criteria, failed/missing gates, local/CI/runtime distinction, next action.>
