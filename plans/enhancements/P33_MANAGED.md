# P33 — Managed Codex installation

## Research and scope

Reviewed 2026-12-28. [Codex hook discovery and trust](https://learn.chatgpt.com/docs/hooks)
defines system hooks on Windows, macOS and Linux as policy-managed. Duplicate
definitions at multiple scopes can run twice. [Claude Code settings](https://code.claude.com/docs/en/settings)
have a separate managed-settings hierarchy. Retain standard Claude user settings.
Use explicit administrator deployment for Codex and keep user data local to
the account running Codex. Do not edit trust records or override host controls.

## Ordered tasks

1. Document requirements and review the design against actual installers,
   guard entry, merge logic and inventory. Identify shared helpers.
2. Implement the machine policy lifecycle with protected runtime, versioned
   files, guarded configuration merge, verification, rollback and removal.
3. Integrate the optional managed path into the existing installation commands.
   Remove only matching per-user hooks and preserve standard installation.
4. Verify OS path selection, five events, permissions, repeat installs,
   upgrade, conflict and failure handling, rollback, removal and Claude
   separation in isolated roots. Validate the distributable kit locally.
   No system changes, live assistant sessions, push or hosted tests.
5. Review P33 against R2–R4. Reject unlisted or redirected release content,
   validate before publishing, clean up failed staging and allow removal or
   replacement when a historical interpreter is gone. Require an available
   runtime for activation and rollback. Exercise the cases in disposable
   profiles and verify both archive formats.
