# Generals Care design

Python 3.12 on Windows. A Tk window calls a byte-oriented settings transformer and a local file service. Query the Windows Documents known folder and 32-bit EA install keys. Accept OneDrive cloud placeholders while rejecting symlinks and junctions. Keep one pending undo per game, using an exclusive backup with original and result hashes. Stage in a temporary subfolder and recheck before replace. Errors remain visible. No logs. Use gettext for interface text.

## Zero Hour edition

The dedicated Python entry point loads the adjacent parent service under isolated Python. Normalize only missing or invalid resolution entries before calling edit. Reuse locate, read, backup, name_for and commit. Archive with a non-overwriting Windows rename. Keep interface messages translatable and no persistent logs.

## Windows executable

Use .NET 11 WinForms with local SDK packs, one Windows x64 app host and no external dependencies. Separate a byte-preserving settings transform, verified file operations, installation diagnostics and UI. Resolve Documents via Windows. Preserve OneDrive cloud files, reject name redirects. Keep the SHA-256 backup protocol shared with care.py. Confirm each change and block saves while the game is active. Write shortcuts only at new user paths with fixed Steam arguments. Import only a local map into a new folder. Keep local UI resources together, avoid logs and telemetry. No executable or registry patching.

## Plan and map review

1. Evidence limits the analysis to reported behavior. No sample execution.
2. The map and source show no game integration. The launcher and tests are the only new callers. Cloud reparse attributes on both live paths rule out blanket rejection. Refuse concurrent edits detected before replacement. Close games and wait for sync because there is no cross-process lock.
3. Verify byte preservation, ambiguous input, undo conflicts, backup integrity, UI and read-only detection. Never exercise saves against live games.

4. Reviewed the revised plan and specification against code_map.inventory, check_map, validate_framework, the Tk callbacks and CareTests. The inventory currently skips the standalone folder. Extend its scan list using the existing parser, preserve other entries and include nested functions. The manifest needs the linked Markdown documents only. Check exact symbol coverage and verify focused test discovery.

5. Rechecked the updated plan and specification against care.edit, commit, the original Start.cmd and CareTests. Existing edit rejects malformed values, so the new caller handles only an explicitly requested repair and checks for duplicates before delegation. Undo uses raw saved bytes. Test temporary restoration, archive collisions, read-only GUI and previous behavior. No change to base game or framework inventory required.

6. Reviewed Windows tasks against care.edit/commit, zero_hour.prepare/archive and their tests. There is no reusable Windows UI. Port the formats and behavior instead of launching Python. The original launcher stays available. Existing map inventory covers GeneralsCare. Verify the published app and temporary round trips, rejection paths and UI startup. System-level changes and online services stay outside the repair boundary.
7. Rechecked the opening page against the revised plan, specification, Desk.SelectPage, Preview, Settings.Transform, Machine.Install and the executable tests. Use a fixed list of profiles and links. Inspect only registry metadata and patch filenames. Confirm external navigation. Keep the required official Steam verification distinct from local presence indicators.
8. The Python fixed list and first WinForms list offered unsupported modes. Review against both installed Options.ini files and Windows enumerated modes confirmed the mismatch. Use one selected game throughout Desk, Machine and Launch, including each Steam ID and backup. Test against both source cases and reject a display change between preview and save.
9. Reviewed call chain from Profile through Preview and Save. Validate display modes only for a requested display edit. Keep invalid or duplicate syntax handling in Settings.Transform. Test independent options on both actual saved sizes in memory. Launch switches go through Launch.Arguments. No settings write for a launch profile.
10. Reviewed latest normal Steam and windowed launch logs, startup exception, backup lock and existing import caller. Desk.Profile cannot apply a second fix while Storage.Backup exists. Reuse Storage checks and file names, guard stale backups, test x86 Direct3D initialization independently and use verified archive entries instead of direct ZIP extraction. Keep game startup tests separate from disposable data checks.
11. Compared the published fix list and complete local DLL inventory. Exact paths only, closed-game guard, no registry writes, no overwrites and no elevated helper. Preserve a pending backup by verified archival before a second AA edit. Check all four real packs on isolated data and review file isolation both ways.
Decision: ready
