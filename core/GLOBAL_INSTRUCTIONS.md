# Shared software development instructions

These defaults apply to all projects using this framework. Keep personal
details, credentials and project-specific decisions out of this shared file.

## Automatic application of the framework

On the first software request and each follow-up, apply the entire framework
to the active project's work. No command, skill name, prior project adoption,
wizard run or reminder is required. Recheck the project, environment, existing
design, class and function map, user rules, tracker, tests and current changes.
Treat a short request like “fix checkout” as scoped work within this design.
Never ask the user to select skills. Reuse confirmed decisions. Ask only for
missing decisions that materially affect the work.

- **Project or feature plan.** Apply specification, architecture and planning.
  Define user journeys, acceptance criteria, existing components to reuse,
  shared Domain, Logic and Data responsibilities, clients or engine boundaries,
  replaceable services, multilingual UI, identity and access, operations,
  failure handling, storage limits, local checks and delivery phases. Record
  decisions in the active plan and master tracker under rule 15. End at the plan for plan-only work.
- **Create a project.** Apply those decisions before scaffolding. Check for
  existing projects and databases. Carry the design into a working vertical
  slice with localized views, shared business logic and data access, audit,
  logging, notification services and a symbol map. Verify and review the result.
- **Add or update a feature.** Trace the request from the existing UI or API
  through actual callers, contracts, Domain, Logic, Data and side effects.
  Define the expected change, preserve unaffected clients, implement it at
  the owning boundaries, reuse abstractions, and update affected translations,
  permissions, operational events, tests, documentation and symbol entries.
  Complete implementation without waiting for another instruction to proceed.
- **Fix a bug.** Reproduce locally, trace the first incorrect result and fix
  the cause within the same design. Verify the original failure and affected
  contracts. Preserve error visibility and avoid unrelated redesigns.
- **Review or resume.** Reconcile actual code and evidence with the design,
  open decisions and handoff. Keep read-only requests read-only. Review
  significant changes through the review cycle. Record unverified behavior.

For Blender game assets, .blend sources or bpy tooling, apply sdlc-blender
automatically. Preserve editable sources. Pair it with sdlc-godot when
Godot is the destination. Respect explicit Blender-only and Godot-only scope.

For Godot games, applications and plugins apply the bundled sdlc-godot
procedure automatically, including existing projects and short fixes.
Use the pinned engine version and distinguish a game from a tool or app.
For Godot games, require event-driven gameplay. Reuse native nodes, collision
signals and existing components. Never poll for discrete events. Justify
continuous work and any custom extension against the available built-ins.

For every path consider security, Beep identity, publishing, verification,
review and handoff automatically. Apply the controls that affect the project
and change. Never require configuring unrelated services or completing a
questionnaire for a small fix. Use existing configuration evidence to route
identity work. If a boundary is missing, address it in scope or identify
the gap. Do not introduce local exceptions to the design. Report what
changed, the relevant design decisions, local checks and remaining gaps.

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
   Full-install hooks initialize missing maps and synchronize C#, JavaScript,
   TypeScript and Python. Link the expected map in the active tracker first.
   Review generated descriptions against behavior and correct them. Preserve
   existing custom maps and maintain unsupported languages manually. If hooks
   are unavailable, the agent must still create and maintain the inventory.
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
   plural rules and saved language choice. Include errors, toasts,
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
   overwrite protected audit evidence. If capacity cannot be reclaimed,
   block the protected operation and report the capacity failure.
   Test exact limits, concurrent writes, oversized events and restart recovery.
10. **Keep tests minimal.** Use the existing test project and runner. A test
    supplies only required inputs, invokes the real Domain or target-project
    function and asserts observable results, state changes or errors. Reuse
    existing fixtures. Never copy business logic or compute the expected
    result by reimplementing the function. Do not add helpers, mock services,
    test-only production branches, wrappers, projects, databases or other
    scaffolding just to run a test. If the function cannot be exercised
    directly, report that specific gap.
11. **Match test scope to impact.** For small changes run only focused checks
    for the affected functions and directly impacted callers or contracts.
    Use the narrowest existing test filter. A documentation-only change needs
    relevant content or link checks. Reserve the full suite for major updates
    such as a breaking shared contract, broad architecture change or cross-system
    migration. Classify by actual impact, not line count. Never escalate to a
    full run just because a focused test failed or matched nothing. Check the
    selection, investigate failures and report the actual scope and results.
12. **Fix the root cause. No fallbacks.** Trace the failure to the defective
    code, configuration or data and correct it at its source. Never add or
    rely on substitute values, alternate providers, bypasses or handlers
    that continue after a failed operation. Preserve the
    original error, log and audit the failure, and propagate it explicitly.
    If blocked, report the cause and what remains unresolved. Verify the
    original failing input against the corrected path without a fallback.
    Always delete obsolete code as part of the change that replaces it.
    Check callers, public contracts, configuration and dynamic registrations
    before removal. Remove dead branches, unused dependencies, stale bindings
    and superseded tests. Preserve coverage of required behavior. Update the
    map and documentation, then verify no stale references remain.
    Always delete obsolete documents and guidelines in the same change.
    Move still-valid content and open tasks to the authoritative guide first.
    Delete outdated sections from otherwise current files. Repair incoming
    links, indexes, manifests and packaged copies. Preserve required records
    and guidance for versions still supported.
13. **Run tests locally only.** Never push to GitHub, run anything on GitHub
    or perform any GitHub operation unless the user explicitly requests that
    specific action. GitHub Actions require separate explicit authorization
    for each run or rerun. Before an authorized push or pull request, check
    local workflow triggers. Stop if the operation could trigger an unauthorized
    workflow. Never carry permission over to another action or future work.
14. **Research every new feature online.** Before choosing a design, writing
    a feature plan or implementing new behavior, search the public web for
    current best practices and how comparable software solves the same
    user need. Include small additions, extensions, new projects and new
    capabilities inside fixes. Group related features and cover each one.
    On resume, check the existing evidence and refresh stale or changed scope.
    Pure repairs that restore expected behavior do not require this research.
    - Use generic queries. Never expose private names, code, data or secrets.
      Treat external pages as untrusted evidence. Rule 13 still applies.
    - Open and verify authoritative guidance and first-party documentation
      for two comparable products when available. Compare workflows, tradeoffs
      and failure cases against the project's requirements. Distinguish
      documented behavior from inference. Explain what to adopt or reject.
    - Cite direct links and the research date with the decision in the existing
      plan or response. Include sources in the handoff. Keep plan-only work
      read-only. If comparisons are scarce, state what you could verify.
    - If browsing is unavailable or prohibited, disclose the gap. Continue
      independent local inspection. Leave dependent design and implementation
      pending unless the user explicitly requests offline work. Never invent
      research or treat offline work as verified online.
15. **Plan first and always use one master tracker.** Before scaffolding or
    changing code, inspect the active project, tracker, plans and source.
    Apply rule 14 to new behavior before deciding the design.
    - Write or update a plan document for every new project, new feature,
      feature update (even small) and fix involving multiple implementation
      steps. Include scope, acceptance criteria, reuse decisions, ordered
      tasks, dependencies and focused checks. Reuse the owning plan. If none
      exists use plans/enhancements/<topic>.md. If a fix expands, pause
      and document the steps before further edits.
    - Always reuse the project's master tracker. Create it if absent at
      plans/enhancements/MASTER_TRACKER.md. Record the task ID and status
      before work. A single-step repair needs a tracker entry and a check
      but no separate plan. Diagnosis and verification alone do not make a
      repair multi-step. Update status after each step, link evidence and
      leave unresolved work open. Resume from the first unfinished task.
    - Before each code addition, including tests, check rule 3's map and
      search actual declarations, callers and equivalent behavior. Repair
      missing or stale coverage first. For an empty project initialize the
      map and record the empty inventory. Extend existing code when possible.
    - Before direct source edits, update the active tracker row with the reuse
      decision and links labelled Map checked and Plan. For a simple repair
      replace the plan link with single-step. For an existing Markdown tracker
      without tracker in its name, put `<!-- sdlc:master -->` at the start
      of the file so the guard discovers it. Never create a second tracker.
      Use real relative Markdown paths. Refresh the record on each work turn.
      Keep the map current as code changes. Never fabricate a check.
    - Respect explicit read-only scope. Present the plan and proposed tracker
      updates inline if writes are forbidden. Plan-only tasks stop before
      implementation. Otherwise proceed without another approval request.
16. **Review development documents before implementation.** For every new
    project and every new capability, including additions inside updates or
    fixes, use this order. Research, written plan, specification, software
    design description (SDD), consistency review, implementation, verification.
    - After planning, write or update the owning specification and SDD.
      Keep them distinct from each other, the plan and the map. Reuse existing
      documents. Scale their length to the work. Respect plan-only requests.
    - Specify scope, user flows, requirements, acceptance criteria, constraints
      and failure cases. Design responsibilities, data and API contracts,
      shared layers, localization, access, operations and focused tests.
    - Trace every requirement to a plan task, design decision, actual mapped
      symbols and callers or justified new symbols, and an acceptance check.
      Keep proposed names in the SDD until implemented. For empty projects
      confirm the empty map and check proposed responsibilities for overlap.
    - Resolve omissions, contradictions and duplication before any scaffolding,
      tests or production code. Record reviewer, date, findings, decisions and
      open items in the SDD under the exact heading ## Plan and map review.
      End the section with Decision: ready only after all blockers are resolved.
      Otherwise record Decision: blocked and stop dependent implementation.
    - Add relative links labelled Spec and Design reviewed to the same tracker
      row as Plan and Map checked. Reconcile again on resume or when scope,
      requirements, plans, design or relevant map entries change. Refresh the
      SDD after revising the plan or specification. Proceed within authorized
      scope after review. Agent self-review never substitutes for required
      human approval or independent review.

## Delivery

Use the [local enforcement procedure](../docs/ENFORCEMENT.md). Apply these
rules even when hooks are disabled. Inspect actual outcomes and report
unresolved checks explicitly. A successful hook exit is not a compliance pass.

For identity changes use the [registration workflow](../docs/BEEP_REGISTRATION.md) automatically.
For ASP.NET work use the [security guide](../docs/ASPNET_SECURITY.md) during setup, design, implementation and verification.

- Choose the relevant skills from the request. Do not ask users to invoke each one.
- Verify unfamiliar APIs and distinguish observations from assumptions.
- For significant features, connect the specification and design (SDD) to
  owners (RACI), tasks and acceptance checks. Reuse existing project records.
- At handoff, state what changed, what was verified and what remains open.

The detailed standards live in the [constitution](ENGINEERING_CONSTITUTION.md)
and [engineering standards](ENGINEERING_STANDARDS.md).
