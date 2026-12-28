# P29 — Integration audit and corrections

This maintenance pass verifies the existing 16 rules and 10 skills across
Codex and Claude. It adds no new application feature. Reuse the
[P28 design](P28_SDD.md), [requirements](P28_SPECIFICATION.md), existing
policy, lifecycle handlers, validator, host installers and local tests.

## Acceptance and order

1. Check rule numbering, automatic entry, catalog and adapter coverage.
   Match the shared and standalone rules and the skills that actually route.
2. Correct intent, continuation, specialist and planning checks. Missing
   turn state must not permit recognized direct source edits. Preserve
   explicit read-only scope. Keep remote permissions specific to each turn.
3. Reconcile per-command test freshness, report open review items honestly
   and protect local-only operation. Check each host with representative
   tasks and all 16 report entries. Reuse mapped functions and fixtures.
4. Run the complete offline suite, validate adapters and the symbol map,
   verify packaged installs and all configured events. Record evidence in
   the master tracker. Do not start assistant sessions or use remote systems.

## Review scope

Self-review lanes cover architecture and routing, permissions and privacy,
and evidence and packaging. Only the owner can grant human approval.
Local checks cannot prove live model decisions or other operating systems.
