# Claude Code adapter

Use the [full installation](../../docs/ADOPTION.md#full-installation-on-windows-linux-and-macos)
for automatic startup, all 11 skills, 16 shared rules and five
[local hooks](../../docs/ENFORCEMENT.md). Restart after installation and review
the commands in `/hooks`. Describe the task in ordinary language, even
"fix this". The explicit shortcut `/sdlc-orch` is optional. Check the loaded
instructions and skills in a new session outside the framework repository.

For a project pin use `--adapter claude` with the adoption script and
integrate existing `CLAUDE.md` instructions. Project skills under
`.claude/skills/` follow the pinned procedures. The pin and the standalone
skill do not install user hooks. The full installer manages those separately.
Keep the project's authorized Git workflow and the host's trust settings.

For detailed setup see `docs/ADOPTION.md`. Official sources and review date
are in `docs/RESEARCH_SOURCES.md`.

With a personal installation, the same entry works in new/existing application
folders without a project copy. Explicit local pins take precedence. For guided
choices follow [project setup](../../docs/PROJECT_SETUP.md); technology/source
checks and store-readiness records use the shared canonical procedures.

For an independent multi-lane review, use `/sdlc-orch review`. Optional subagent
templates are in `adapters/claude/review-cycle/`; they are not installed. Copy the
ones you want into `.claude/agents/` after reading them and see
[the review cycle guide](../../docs/REVIEW_CYCLE.md) for tool and permission notes.

For persisted interactive setup, ask `/sdlc-orch` to start the project wizard.
Use [the runtime guide](../../docs/WIZARD.md) and the selected framework root's
`scripts/project_wizard.py`; the same state works in Codex. No new skill required.
