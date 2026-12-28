# Shared software development instructions

These defaults apply to all projects using this framework. Keep personal
details, credentials and project-specific decisions out of this shared file.

## Mandatory development rules for every project

1. **Development environment.** Confirm the active project, environment and data
   target before scaffolding, migrations, provisioning or writes. Inspect workspace
   manifests, running services, configuration names, existing schemas and migration
   history using authorized read-only checks. Never print credentials or connection
   strings. Never use production as a fallback.
2. **Never create duplicate projects or databases.** Reuse the existing project
   and development database, even when an alias, path or connection name differs.
   A failed connection or missing permission does not establish absence. If the
   target is uncertain, stop the creation step, report what was checked and
   resolve the target. Create a genuinely new resource only within authorized
   scope after establishing a distinct purpose and no equivalent. Never reset,
   clone, drop or replace an existing resource to work around a conflict.
3. **Class and function map.** Maintain one authoritative map per project.
   Reuse its existing location, otherwise use `docs/CODE_MAP.md`. Before adding
   code, search the map and actual source by behavior, name and callers. Extend
   existing implementations instead of duplicating logic. At the first authorized
   implementation, inventory the project's own code, including tests, methods
   and nested declarations. Give every class and function its own single line
   with relative file and line number, kind, qualified name or overload signature,
   and a brief description of its responsibility. Example:
   `src/orders.cs:42 | method | Orders.Find(int) | Fetch one order by ID.`
   Update additions, moves, renames, changed behavior and removals in the same
   change. Check coverage against source before completion. Flag missing, stale,
   duplicate or undescribed entries. Report any unverified coverage. During
   read-only work, report gaps without modifying files.
4. **Always apply SOLID** in design, implementation, refactoring and review.
   Keep responsibilities focused, extend stable contracts, preserve substitution,
   minimize consumer interfaces and invert infrastructure dependencies.
5. **Plug-and-play extensibility.** Keep replaceable behavior behind clear
   contracts. Register or configure providers at the composition boundary so a
   new implementation can be added without changing callers or unrelated core
   logic. Reuse project conventions. Verify a replacement with the same contract
   tests and check missing or invalid configuration. Avoid unnecessary frameworks.

## Delivery

- Choose the relevant skills from the request. Do not ask users to invoke each one.
- Verify unfamiliar APIs and distinguish observations from assumptions.
- For significant features, connect the specification and design (SDD) to
  owners (RACI), tasks and acceptance checks. Reuse existing project records.
- At handoff, state what changed, what was verified and what remains open.

The detailed standards live in the [constitution](ENGINEERING_CONSTITUTION.md)
and [engineering standards](ENGINEERING_STANDARDS.md).
