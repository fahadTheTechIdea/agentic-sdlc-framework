# Skill catalog

The [standalone orchestrator](sdlc-orch/SKILL.md) contains its own procedures.
The remaining entries and references are optional full-kit resources.

## Reviewed upstream techniques

The following extracts from [Superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills)
are bundled under its [MIT license](references/superpowers/LICENSE). The
[source record](references/superpowers/source.json) pins paths, inclusive line
ranges and normalized content hashes. No upstream executable or plugin is
installed. Use the local procedures if an extract is unavailable.

| Local owner | Reference | Use | Exclude |
| --- | --- | --- | --- |
| Implementation | [Debugging](references/superpowers/systematic-debugging.md) | Unexpected behavior | Routine feature planning |
| Implementation | [TDD](references/superpowers/test-driven-development.md) | Testable behavior changes | Cosmetic edits, protected fixture changes |
| Verification | [Claim checks](references/superpowers/verification-before-completion.md) | Completion claims | Invented evidence or implicit approvals |

## Host entries

- [sdlc-blender](sdlc-blender/SKILL.md) covers reference modeling, pose snapshots, iterative visual review, optimization and engine delivery.

- [sdlc-godot](sdlc-godot/SKILL.md) covers Godot 4.7 games, event-driven gameplay, collision signals, apps, reusable scenes, Resources, animation and multilingual UI.

- [sdlc-beep-identity](sdlc-beep-identity/SKILL.md) covers Beep IdentityServer registration, sign-in, sign-out and deletion by platform.

Canonical skills live here; host wrappers are generated. Start with the
orchestrator, then read specialist procedures only when relevant.

Use **sdlc-orch** as the preferred entry name in both hosts. Its procedures are inline.
The longer name remains available for full-kit compatibility.

- [sdlc-orch](sdlc-orch/SKILL.md): Self-contained software delivery workflow.
- [sdlc-orchestrator](sdlc-orchestrator/SKILL.md): Route software delivery requests through the Agentic SDLC framework, selecting a proportional workflow and relevant specialist skills.
- [sdlc-specification](sdlc-specification/SKILL.md): Create measurable software specifications and Software Design Descriptions for features or new projects with material design scope.
- [sdlc-architecture](sdlc-architecture/SKILL.md): Assess software boundaries and SOLID tradeoffs, and record consequential architecture choices in ADRs.
- [sdlc-planning](sdlc-planning/SKILL.md): Build phased software delivery plans, RACI ownership and traceability for multi-step implementation work.
- [sdlc-implementation](sdlc-implementation/SKILL.md): Implement authorized software changes in coherent slices, preserving active contracts and adding relevant regression checks.
- [sdlc-verification](sdlc-verification/SKILL.md): Verify software acceptance criteria and evidence, review changes, and report scoped completion with remaining gates.
- [sdlc-review-cycle](sdlc-review-cycle/SKILL.md): Run a bounded multi-lane review cycle with parallel reviewers, capped builder fix rounds, an approver and a recorded human decision.
- [sdlc-handoff](sdlc-handoff/SKILL.md): Prepare or consume an evidence-backed software delivery handoff when resuming work or moving between assistant sessions.
