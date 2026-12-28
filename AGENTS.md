# Repository instructions

Read `core/ENGINEERING_CONSTITUTION.md` and `core/EVIDENCE_POLICY.md` before
substantive work. Use `skills/sdlc-orch/SKILL.md` to select the workflow
and only the specialist skills needed for the request. Paths in these
instructions are relative to the repository root.

This repository maintains the framework itself. Preserve established contracts,
license text, user changes, and history. The owner requires work directly on
`master` only. Check the current branch and working tree before edits; use
local commits on `master`. Run tests locally only. Never push or perform any
GitHub operation without an explicit user request for that specific action.
GitHub Actions require separate explicit authorization. Check local triggers
before any authorized push or pull request and stop if it could start an
unauthorized workflow. Do not create another branch or PR unless
the owner explicitly requests one. Never force-push or rewrite shared history.
Releases and deployment still require the appropriate authorization.
Keep canonical rules in `core/` and skills in `skills/`. Adapter skill files are
generated routing wrappers; regenerate with `python scripts/sync_adapters.py`.

Run `python scripts/validate_framework.py` and
`python scripts/sync_adapters.py --check` for framework changes.
Fix the root cause. Never add or use fallback code to work around defects.
For small changes select only directly affected tests by name or module.
Run `python -m unittest discover -s tests -v` only for major updates.
New tests contain only required inputs, real target calls and assertions.
Reuse existing fixtures and do not create extra test scaffolding. Update
`plans/enhancements/MASTER_TRACKER.md` with evidence and limitations.
Do not claim live Codex/Claude compatibility from static checks.
