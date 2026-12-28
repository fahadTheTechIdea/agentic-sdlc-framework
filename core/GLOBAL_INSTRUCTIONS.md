# Shared software development instructions

These defaults apply to all projects using this framework. Keep personal
details, credentials and project-specific decisions out of this shared file.

## Mandatory development rules for every project

1. **Select rules per action and target.** Identify the effective environment
   from the project's actual configuration precedence, launch profile, process
   settings, deployment context and destination of the operation. Check only
   relevant evidence, without revealing secrets. A branch, folder name, build
   mode or previous session alone cannot establish the target. Recheck when
   switching commands, services, profiles or data stores.
2. **Keep environment policies separate.** Apply common engineering rules and
   only the target's environment-specific policy. Never overlay test or
   production policy on development.
   - Development: work in the developer's existing setup. Allow local debugging,
     ordinary edits, builds and focused checks. Do not require release sign-off,
     production infrastructure or test fixtures, database resets or teardown.
   - Test/CI: isolate fixtures and side effects. Restrict seeding, resets and
     cleanup to verified disposable resources owned by that run. Running tests
     from a development workspace does not turn the workspace into a test target.
   - Production: apply the project's live change controls, explicit authorization,
     rollback and audit requirements only to live actions. Never use development
     overrides or test data there. Honor separate staging policies when present.
   - Mixed or unclear: classify each resource separately. A development process
     pointing at a live database does not authorize a live write. Resolve
     conflicts before the affected action. Continue unrelated safe local work.
   - Reuse projects and databases within their intended environment. Do not
     create redundant copies or share a development database with test cleanup.
     A purpose-built isolated test resource is distinct from a duplicate.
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
6. **Shared Domain, Logic and Data projects.** Build each application or game
   around reusable projects or equivalent packages. Domain owns types and
   invariants. Logic owns use cases and ports. Data implements storage and
   integration adapters. Web, mobile and desktop clients consume the same
   logic and contracts directly or through a versioned API. Keep UI and
   persistence details out of Domain and Logic. Share engine capabilities
   across games and isolate each title's content, rules, configuration and saves.
7. **Multilingual from the first slice.** Support multiple languages by default
   in every app and game. Use resource keys and locale-aware formatting,
   plural rules, fallback and saved language choice. Include errors, toasts,
   email templates, menus, game dialogue, subtitles and HUD. Verify at least
   two languages, missing keys, text expansion and right-to-left layouts where
   applicable. Keep stored identifiers, wire values and event codes invariant.
8. **Never swallow exceptions.** At the owning boundary, preserve the cause,
   log diagnostic context and audit the actual outcome with the same correlation
   ID. Return an explicit failure, propagate or report recovery. Capture normal
   actions, denials and cancellations too. Route safe summaries through a shared
   Notification Service with UI toast, email and file adapters. Apply recipient,
   language, environment and severity rules. Never expose raw exceptions or
   secrets in notifications. Prevent recursive reporting failures.
9. **Bound both Log and Audit stores.** Configure separate positive size and
   retention limits for each environment. Reserve space before writes, rotate
   and recycle eligible records without exceeding either budget. Count active
   files, rotated segments and pending buffers. Alert before exhaustion. Never
   overwrite protected audit evidence. If capacity cannot be reclaimed, use
   a bounded, authorized durable destination or block the protected operation.
   Test exact limits, concurrent writes, oversized events and restart recovery.

## Delivery

- Choose the relevant skills from the request. Do not ask users to invoke each one.
- Verify unfamiliar APIs and distinguish observations from assumptions.
- For significant features, connect the specification and design (SDD) to
  owners (RACI), tasks and acceptance checks. Reuse existing project records.
- At handoff, state what changed, what was verified and what remains open.

The detailed standards live in the [constitution](ENGINEERING_CONSTITUTION.md)
and [engineering standards](ENGINEERING_STANDARDS.md).
