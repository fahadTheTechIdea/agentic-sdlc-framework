---
name: sdlc-verification
description: Verify software acceptance criteria and evidence, review changes, and report scoped completion with remaining gates.
---

# Verify and review

For new projects and capabilities verify rule 16 evidence, identify plan or map drift and report unresolved differences.

For each new capability verify rule 14 evidence, including current guidance, comparable products, direct links and the resulting decision. Report missing evidence. See [shared rules](../../core/GLOBAL_INSTRUCTIONS.md).

Check the [project map](../../docs/PROJECT_MAPS.md) against source. Verify
new and removed symbols, overloads, moves and the descriptions of changed behavior.

Check rule 15 against the actual changes. Verify the linked plan, map coverage, reuse decisions and master tracker status with local evidence.

Apply the [mandatory development rules](../../core/GLOBAL_INSTRUCTIONS.md) to the active project even when invoked directly.
For ASP.NET work apply the [security guide](../../docs/ASPNET_SECURITY.md) to the affected boundaries.

Select the narrowest relevant checks by impact. Only major updates warrant
the full suite. Check that new tests call the actual implementation with
minimal inputs and assertions, without extra test infrastructure. A test
filter matching no cases is an unverified check. Reject fallback fixes. Check that superseded code and obsolete registrations are gone, references resolve and required behavior remains covered.
Verify the original failing case succeeds on the intended code path and
that unresolved failures stay observable.

Read `core/EVIDENCE_POLICY.md`. Map each criterion to source changes and checks
using `templates/VERIFICATION.md`. Run checks on the actual changed revision;
record exact commands, environment, exit codes and sanitized output locators.
Use `templates/EVIDENCE.json` for machine-checkable records when appropriate.

Before reporting results, use the [claim checklist](../references/superpowers/verification-before-completion.md).
Match every material claim to the affected revision and actual check.
Review the diff for unnecessary generalization, confirm the original user
journey and look for adjacent regressions. A previously failing suite needs
a before/after comparison. Separate failures, skips and checks never run.

Review failure paths, existing contract reuse, SOLID tradeoffs and risks relevant
to the change. Label self-review. Run independent review when project governance
requires it and the environment supports it; never imply another reviewer ran.

For a significant or high-risk change that needs independent multi-lane review,
use `skills/sdlc-review-cycle/SKILL.md`. Its recorded verdicts are review evidence;
they do not replace the acceptance checks above or imply delivery approval.

Do not infer CI, browser, provider or production behavior from local tests.
An unavailable mandatory gate prevents a full completion claim. Report verified
scope, failures, skipped checks and the next action to close any remaining gate.
Framework structure can be checked with `scripts/validate_framework.py`; this
does not replace the target application's own checks.

Verify documentation maintenance under `core/ENGINEERING_STANDARDS.md`: inspect
the affected old/new document set, delete obsolete documents and guidelines, check incoming
links and match current claims to implementation. Report changed/removed paths and
remaining conflicts in existing verification records. Structural link checks alone
do not prove that contradictory or stale Markdown has been eliminated.

For application changes, verify `core/LOGGING_AUDIT_NOTIFICATIONS.md` using
`templates/OPERATIONAL_SERVICES.md`: actual Log/Audit/Notification implementations,
UI Notification Service when applicable, covered boundaries, preserved exception
causes, no silent failure/success substitution, correct audit outcomes, redaction,
channel outage/retry behavior and UI user/tenant isolation. Review catch/except and
async paths; source scanning alone is not runtime evidence. Record wider legacy
gaps and untested provider/UI behavior explicitly.

Apply `core/QUALITY_SECURITY_RELIABILITY.md` using `templates/ASSURANCE.md` or
existing project verification. Check test integrity, real acceptance boundaries,
denied access/isolation, invalid config, duplicate/retried/cancelled operations,
restore/migration evidence, runtime signals and dependency findings as relevant.
Record N/A reasons and unavailable gates. For changed skills/prompts/tools/models,
use `evals/README.md`: inspect actual outcomes and transcripts, and keep grader
tooling tests separate from live agent results. Never weaken tests to claim success.

For store readiness, use `core/PUBLISHING_REQUIREMENTS.md` and
`templates/PUBLISHING_READINESS.md`: reopen current official sources/console scope,
capture effective/deadline dates, verify the actual artifact and preserve conflicting
source or exception evidence. Separate local/artifact checks, account/testing,
submitted, approved and released states. Missing external gates stay not_run;
structural checks and old policy snapshots cannot certify store eligibility.
