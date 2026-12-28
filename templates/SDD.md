# Software Design Description: <title>

Status: proposed | accepted | superseded
Specification: <path>; owner: <person/role>; version/date: <value>

## Context, scope and quality attributes
<System context, constraints, measurable availability/performance/accessibility needs.>

## Existing implementation and reuse
<Map each operation to its effective environment and applicable policy. Record reuse checks,
the authoritative class/function map, existing contracts and extension points.
Describe how to register a replacement without changing consumers.>

<Existing documentation owner and affected sections. Update this design in place
for changes within its scope; replace/remove obsolete duplicate guidance, preserve
unique valid decisions and repair references under the engineering standards.>

## Architecture and boundaries
<Components, responsibilities, dependency direction, deployment and diagrams if useful.>

## Shared projects, clients and languages

<Identify Domain types, Logic use cases and ports, Data adapters and the
composition root. Show how clients reuse a library or versioned API and how
games reuse engine modules without sharing title-specific state. Document
locales, missing translation errors, translation keys, formatting, fonts and direction handling.>

## Data and contracts
<API schemas, persistence, units, time zones, authorization, compatibility and ownership.>

## Behavior and failure modes
<Key sequences, validation, errors, cancellation, retries, idempotency, concurrency,
transaction boundaries and explicit empty/unauthorized behavior.>

## Security, privacy and dependencies
<Trust boundaries, threats, mitigations, secrets, retention, package provenance/licenses.>

## Migration, operation and recovery
<Rollout, observability, backups, rollback or compensation and recovery validation.>

## Log, audit, exception and notification services
<Complete or link OPERATIONAL_SERVICES.md: actual shared Log/Audit/Notification
contracts and implementations; UI Notification Service when a UI exists; event
coverage and trustworthy outcomes; exception ownership and preserved causes;
durable storage/transaction guarantees; channel routing, redaction, failure and
retry policy; UI user/tenant/session isolation. Reuse existing services and
document any legacy gaps or headless UI N/A reason.>

## Quality, security and reliability assurance
<Complete or link ASSURANCE.md for applicable boundaries: authorization and tenant
isolation, configuration validation/secrets, retry/idempotency/cancellation,
restoration/migration evidence, runtime health/objectives, verified dependencies,
test integrity and required CI/acceptance gates. For changed agent behavior include
selected evaluation scenarios and host-enforced tool scopes. Record N/A reasons.>

## Technology and standards evidence

For technology/standard choices, link [technology review](TECHNOLOGY_REVIEW.md) or
existing equivalent. Record actual pins, selected combinations, official source
dates, documented support, executed checks, unknowns and affected dependencies.

## Publishing and distribution constraints

<For selected stores, link PUBLISHING_READINESS.md or existing equivalent: actual
distribution scope, refreshed official policy/effective dates, SDK/native-library
compatibility, privacy/content obligations and external account/review gates.>

## Alternatives and decisions
<ADR links, SOLID tradeoffs, assumptions, costs and unresolved consequential choices.>

## Traceability and validation
| Requirement | Plan task and design decision | Mapped symbols and callers or justified additions | Acceptance check and status |
| --- | --- | --- | --- |
| REQ-001 | <task and decision> | <symbol, caller and reuse decision> | <check and result> |

## Plan and map review

<Reviewer, role, date, plan and map paths, actual callers inspected, duplicate
or missing responsibilities, corrections, remaining blockers. Distinguish
self-review from independent review. After resolution replace the final line
with Decision: ready and refresh the tracker links.>

Decision: blocked
