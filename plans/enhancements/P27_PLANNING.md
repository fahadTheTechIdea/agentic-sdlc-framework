# P27 — Plan before implementation

## Outcome and research

Every new project, feature, feature revision and multi-step repair needs a written
plan before code. Keep a single master tracker even for a one-step repair.
Check the class and function map against actual source before adding code.

Reviewed 2026-12-28. [Claude Code](https://code.claude.com/docs/en/common-workflows)
supports exploration and planning before edits. [Azure Boards](https://learn.microsoft.com/en-us/azure/devops/boards/get-started/plan-track-work)
connects work items to child tasks and status. Combine these practices in local
Markdown so planning survives assistant changes without hosted tracking or a
second approval for already-authorized work.

## Ordered tasks and acceptance

1. Align shared and standalone instructions, skills and delivery templates.
   Reuse the active plan and tracker, preserve read-only scope.
2. Extend existing route, snapshot, process and evaluate functions. Check
   current tracker evidence, map and required plan before direct code edits.
   Recheck at completion for shell edits. Preserve prior scope on resume.
3. Exercise both host contracts, missing/stale records, simple and multi-step
   fixes and feature work. Validate adapters and symbol inventory locally.
4. Package and verify local installation. Record outcomes and remaining limits
   in the master tracker. Reuse the prior offline package if rollback is needed.
