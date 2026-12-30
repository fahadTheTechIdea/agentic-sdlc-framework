# Generals Care design

Python 3.12 on Windows. A Tk window calls a byte-oriented settings transformer and a local file service. Query the Windows Documents known folder and 32-bit EA install keys. Accept OneDrive cloud placeholders while rejecting symlinks and junctions. Keep one pending undo per game, using an exclusive backup with original and result hashes. Stage in a temporary subfolder and recheck before replace. Errors remain visible. No logs. Use gettext for interface text.

## Zero Hour edition

The dedicated Python entry point loads the adjacent parent service under isolated Python. Normalize only missing or invalid resolution entries before calling edit. Reuse locate, read, backup, name_for and commit. Archive with a non-overwriting Windows rename. Keep interface messages translatable and no persistent logs.

## Plan and map review

1. Evidence limits the analysis to reported behavior. No sample execution.
2. The map and source show no game integration. The launcher and tests are the only new callers. Cloud reparse attributes on both live paths rule out blanket rejection. Refuse concurrent edits detected before replacement. Close games and wait for sync because there is no cross-process lock.
3. Verify byte preservation, ambiguous input, undo conflicts, backup integrity, UI and read-only detection. Never exercise saves against live games.

4. Reviewed the revised plan and specification against code_map.inventory, check_map, validate_framework, the Tk callbacks and CareTests. The inventory currently skips the standalone folder. Extend its scan list using the existing parser, preserve other entries and include nested functions. The manifest needs the linked Markdown documents only. Check exact symbol coverage and verify focused test discovery.

5. Rechecked the updated plan and specification against care.edit, commit, the original Start.cmd and CareTests. Existing edit rejects malformed values, so the new caller handles only an explicitly requested repair and checks for duplicates before delegation. Undo uses raw saved bytes. Test temporary restoration, archive collisions, read-only GUI and previous behavior. No change to base game or framework inventory required.

Decision: ready
