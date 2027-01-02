# Phase 2: executable validation and adoption — design

## Problem and goals
Instructions without checks can drift. Implement REQ-005 and REQ-006 with
standard-library Python tools and failure-oriented tests.

## API surface and files
- `scripts/validate_framework.py [--root PATH] [--evidence FILE] [--raci FILE]`:
  nonzero on structural/contract errors; never executes supplied evidence commands.
- `scripts/sync_adapters.py [--check]`: deterministic wrappers; check mode is read-only.
- `scripts/adopt.py TARGET --adapter codex|claude|generic [--write]`:
  preview by default; preflight all destinations and preserve existing instructions.
- `tests/`: temporary-repository tests for invalid artifacts, path boundaries,
  drift and installer collision behavior.
- `.github/workflows/validate.yml`: Windows/Linux validation and regression gates.

## Errors, compatibility and recovery
Readable diagnostics and nonzero exits for invalid input. Refuse path escape,
symlink destinations and overwrite collisions. No third-party dependencies or
shell command execution from records. Python 3.11+. Installation is preflighted
but is not a filesystem transaction; interrupted writes require inspection.

## Risks and checks
Shape validation cannot authenticate evidence or assess design quality. Document
supported Markdown link syntax and JSON contracts, and test meaningful failures.
Run full tooling regression and a disposable adoption smoke check. CI and live
host evidence must remain distinct from local test results.

## Execution order
1. Implement deterministic wrapper generation.
2. Implement structural/evidence/RACI validation.
3. Implement preview-first adoption with conflict checks.
4. Add negative tests and Windows/Linux CI; record scoped results.

## Portable installation references

1. Reproduce local drive, network, file URI and case mismatches that passed link validation on Windows.
2. Reuse inside_file for catalog blueprints, manifest entries and local Markdown. Require exact spelling across platforms and check decoded relative paths before filesystem access. Preserve nested relative links, fragments and web references.
3. Validate the complete framework and both host adapters after relocation. Verify invalid references with focused local tests.

Reviewed against the mapped validate_links, inside_file, load_catalog, adoption callers and test fixtures. Local resources belong inside the chosen installation. Keep evidence paths relative to their own record. No remote checks.

## Managed release reference review

1. Compare the managed file set with relative document links, canonical skill instructions and the code map. Reproduce missing references without using the checkout as a search path.
2. Include missing resources and linked evidence. Sanitize historical workstation locations, record the edits and preserve outcomes, timestamps and source fingerprints.
3. Reuse validate_links and inside_file to check destinations against the managed manifest. Test missing resources, code spans and relocated managed and project installations locally.

Reviewed the plan against release_files, validate_links, validate, inside_file, the code map and both host package tests. Distinguish project outputs from framework resources. Keep launch commands local.

## Validation from outside the installation

1. Reproduce optional template resolution from an unrelated working directory and check titled Markdown links and reference definitions.
2. Resolve relative evidence and RACI inputs under the selected installation root. Preserve explicitly supplied absolute project records. Check titled links and single-line reference definitions using the existing path rules.
3. Test with conflicting caller files, explicit project records, relocated archives and both host adapters.

Reviewed against validate_links, main, inside_file, validate_evidence, validate_raci and the mapped CLI and adoption tests. Application inputs and evidence outputs retain their documented project and record bases.

## Inline installation references

1. Reproduce missed machine paths and missing inline resources outside the core instructions.
2. Apply the existing inventory check to all shipped Markdown. Distinguish framework references from application routes, Blender assets and documented system binaries.
3. Test portable and invalid references across both adapters, relocated installations and project pins.

Reviewed validate_links, release_files and FrameworkTests.test_installed_resource_references against the map. Keep document links relative to the document and framework resources relative to the installation root.
