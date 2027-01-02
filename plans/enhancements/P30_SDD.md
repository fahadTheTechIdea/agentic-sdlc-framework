# Project map software design

[Spec](P30_SPECIFICATION.md) · [Plan](P30_MAPPING.md) · [Map](../../docs/CODE_MAP.md)

| Requirement | Task | Decision and mapped caller | Check |
| --- | --- | --- | --- |
| R1 | 2 | Extend code_map with project parsers. Roslyn from the SDK, bundled MIT [Babel parser](https://babeljs.io/docs/babel-parser) through Node, existing python_symbols. | Mixed-language signatures, JSX, TSX and nested names. |
| R2 | 3 | Extend process and evaluate. Reuse snapshot, qualified identifiers and source digests. Preserve stable descriptions. | Repeat sync, edit, remove, rename, manual description. |
| R3 | 3 | Reuse safe_destination and atomic_write. Parse batches through stdin in isolation, never build a user project. | Malformed file, existing custom map and read-only tests. |
| R4 | 4 | Share synchronization across CLI and both hooks. Keep framework self-validation separate. | Local checks, offline installs and event replay. |

No new remote service, credentials, UI or persistent database. Parser processes
are bounded and short lived. Propagate errors without source or tool output.
Map metadata contains local paths, declaration names and hashes. Verify generated
descriptions against behavior. Syntax parsing cannot prove semantic equivalence.

## Plan and map review

Self-review 2026-12-28. Checked the policy, guard, framework inventory,
atomic writer and installer paths. Reuse existing Python logic. The limited
security kit scanner cannot parse arbitrary C# projects, so use Roslyn for
those projects. No outstanding design conflicts.

Maintenance review 1.5.1. The same destination resolver now governs project
diagnostics and hooks. Syntax failures identify source paths separately from
tool failures so targeted corrections still require valid planning evidence.
Retain the last valid map and verify again after correction.

Reviewed R5 against task 4, linked_document, planning_check, map_destination and existing tracker fixtures. Share link extraction and validate decoded paths before filesystem checks.

Reviewed task 5 against the mapped CLI entry point and the guard error contract. No changes to library exceptions or successful commands.

Decision: ready
