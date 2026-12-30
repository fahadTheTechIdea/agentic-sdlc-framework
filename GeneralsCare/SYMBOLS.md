# GeneralsCare symbols (repository-relative paths)

## GeneralsCare/ZeroHour

- `GeneralsCare/ZeroHour/zero_hour.py:14` | function | `prepare` | Validate Zero Hour settings and preview selected repairs.
- `GeneralsCare/ZeroHour/zero_hour.py:45` | function | `archive` | Verify both versions and rename the backup without overwriting an archive.
- `GeneralsCare/ZeroHour/zero_hour.py:56` | function | `build` | Assemble the dedicated Zero Hour window.
- `GeneralsCare/ZeroHour/zero_hour.py:63` | function | `build.line` | Place a wrapped label in a grid row.
- `GeneralsCare/ZeroHour/zero_hour.py:95` | function | `build.refresh` | Scan installed files and compute save or restore previews.
- `GeneralsCare/ZeroHour/zero_hour.py:133` | function | `build.reset` | Reset display selections before scanning.
- `GeneralsCare/ZeroHour/zero_hour.py:138` | function | `build.confirm` | Confirm and execute save, undo or archive.
- `GeneralsCare/ZeroHour/test_zero_hour.py:7` | class | `ZeroHourTests` | Exercise resolution repairs and backup handling.
- `GeneralsCare/ZeroHour/test_zero_hour.py:8` | method | `ZeroHourTests.test_repair_and_undo` | Restore original missing or invalid resolution bytes.
- `GeneralsCare/ZeroHour/test_zero_hour.py:20` | method | `ZeroHourTests.test_unsafe_inputs` | Reject unfamiliar or ambiguous input.
- `GeneralsCare/ZeroHour/test_zero_hour.py:26` | method | `ZeroHourTests.test_archive` | Verify retained bytes and reject stale or conflicting archives.

## GeneralsCare/care.py

- `GeneralsCare/care.py:17` | function | `locate` | Locate Documents and check installed game files using the EA registry key.
- `GeneralsCare/care.py:35` | function | `read` | Reject redirected, hard-linked, oversized or empty files and null bytes.
- `GeneralsCare/care.py:47` | function | `edit` | Preview replacements of individual display and graphics values.
- `GeneralsCare/care.py:68` | function | `backup` | Find the sole backup or reject multiple candidates.
- `GeneralsCare/care.py:75` | function | `name_for` | Bind the backup name to original and edited content hashes.
- `GeneralsCare/care.py:79` | function | `commit` | Verify staged settings and backup before replacing or restoring the original.
- `GeneralsCare/care.py:104` | function | `window` | Build the game selector and settings preview.
- `GeneralsCare/care.py:109` | function | `window.label` | Add wrapped text to the window.
- `GeneralsCare/care.py:115` | function | `window.choice` | Create a read-only selector with its first option selected.
- `GeneralsCare/care.py:136` | function | `window.refresh` | Recompute preview and enable only valid save or undo actions.
- `GeneralsCare/care.py:159` | function | `window.reset` | Clear selections before refreshing game settings.
- `GeneralsCare/care.py:164` | function | `window.confirm` | Request confirmation and report write results.

## GeneralsCare/test_care.py

- `GeneralsCare/test_care.py:7` | class | `CareTests` | Exercise settings edits and file safety in isolation.
- `GeneralsCare/test_care.py:8` | method | `CareTests.test_roundtrip` | Verify edited bytes, backup and complete restoration.
- `GeneralsCare/test_care.py:22` | method | `CareTests.test_conflicts` | Reject stale input and altered backups.
- `GeneralsCare/test_care.py:40` | method | `CareTests.test_bad_keys` | Reject missing, invalid and duplicate resolutions.

## GeneralsCare/ZeroHour/Windows/Checks.cs

- `GeneralsCare/ZeroHour/Windows/Checks.cs:1` | class | `Checks` | Exercise the published Windows application without opening a game.
- `GeneralsCare/ZeroHour/Windows/Checks.cs:3` | method | `Checks.Run` | Test temporary settings, maps, shortcuts, profiles and a hidden WinForms window.

## GeneralsCare/ZeroHour/Windows/Desk.cs

- `GeneralsCare/ZeroHour/Windows/Desk.cs:5` | class | `Launch` | Prepare Steam launch modes and shortcuts.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:7` | method | `Launch.Arguments` | Compose fixed arguments for the selected game and session.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:10` | method | `Launch.Shortcut` | Write a new local shortcut without replacing an existing one.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:40` | class | `Desk` | Provide the five-page settings and diagnostics interface.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:61` | method | `Desk.TextAt` | Place a labeled text area.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:69` | method | `Desk.ActionAt` | Wire a styled action to the shared error boundary.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:82` | method | `Desk.Guard` | Present action errors without retrying a write.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:88` | method | `Desk.Ask` | Request confirmation with No selected by default.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:91` | method | `Desk.Pick` | Bind a fixed choice list to change previews.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:100` | method | `Desk.Toggle` | Bind an optional setting or launch switch.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:107` | method | `Desk.Page` | Create a content page and its navigation button.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:120` | method | `Desk.SelectPage` | Show a page and refresh status when required.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:132` | method | `Desk.Desk` | Construct the game selector, pages and initial scan.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:228` | method | `Desk.CheckProfiles` | Exercise startup and quick-launch profiles without launching Steam.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:244` | method | `Desk.SwitchGame` | Change install, data paths and application ID together.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:255` | method | `Desk.Visit` | Open a confirmed provider page in the default browser.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:261` | method | `Desk.SteamHelp` | Explain file verification and open the Steam library on request.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:267` | method | `Desk.Profile` | Stage display, input, graphics and launch choices.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:295` | method | `Desk.Open` | Validate and open a local directory.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:302` | method | `Desk.Scan` | Refresh version, install checks and available network adapters.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:319` | method | `Desk.Preview` | Compute pending settings changes or verify the undo state.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:363` | method | `Desk.ResetChoices` | Clear staged settings before a fresh scan.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:371` | method | `Desk.Save` | Confirm and commit settings after checking current display modes.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:380` | method | `Desk.Finish` | Restore original settings or archive a verified backup.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:388` | method | `Desk.Args` | Build the current Steam command arguments.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:389` | method | `Desk.ShowArgs` | Show the selected switches and disable irrelevant window controls.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:396` | method | `Desk.Play` | Launch via Steam or create a per-user shortcut after confirmation.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:411` | method | `Desk.RepairAA` | Confirm an isolated anti-aliasing change with a recoverable backup.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:423` | method | `Desk.FileRepairs` | List absent, active and disabled local overrides for the selected game.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:442` | method | `Desk.ChangeFile` | Confirm a local rename and refresh findings.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:451` | method | `Desk.InstallPack` | Load the selected published pack and report newly installed folders.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:468` | method | `Desk.Import` | Choose and confirm a single local map.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:477` | class | `Program` | Dispatch Windows startup or the executable checks.
- `GeneralsCare/ZeroHour/Windows/Desk.cs:480` | method | `Program.Main` | Initialize WinForms and return an exit code for self-tests.

## GeneralsCare/ZeroHour/Windows/Packs.cs

- `GeneralsCare/ZeroHour/Windows/Packs.cs:5` | class | `Packs` | Manage four reviewed GenTool map archives.
- `GeneralsCare/ZeroHour/Windows/Packs.cs:14` | method | `Packs.Filename` | Resolve an archive name using the fixed catalog.
- `GeneralsCare/ZeroHour/Windows/Packs.cs:30` | method | `Packs.Install` | Verify archive digest, constrain data files and publish new map folders only.

## GeneralsCare/ZeroHour/Windows/Probe/GraphicsProbe.cs

- `GeneralsCare/ZeroHour/Windows/Probe/GraphicsProbe.cs:5` | class | `GraphicsProbe` | Check 32-bit Direct3D 8 device support in an isolated process.
- `GeneralsCare/ZeroHour/Windows/Probe/GraphicsProbe.cs:15` | method | `GraphicsProbe.Main` | Test windowed sample support and create hardware devices for supported sample types.

## GeneralsCare/ZeroHour/Windows/Services.cs

- `GeneralsCare/ZeroHour/Windows/Services.cs:9` | class | `Settings` | Handle byte-preserving game settings edits.
- `GeneralsCare/ZeroHour/Windows/Services.cs:11` | method | `Settings.Transform` | Update only selected keys and reject ambiguous input.
- `GeneralsCare/ZeroHour/Windows/Services.cs:39` | method | `Settings.ValueOf` | Read a single setting for the preview.
- `GeneralsCare/ZeroHour/Windows/Services.cs:45` | method | `Settings.Defaults` | Create minimal initial options with a chosen resolution.
- `GeneralsCare/ZeroHour/Windows/Services.cs:49` | class | `Storage` | Manage local settings, snapshots and map storage.
- `GeneralsCare/ZeroHour/Windows/Services.cs:56` | method | `Storage.Hash` | Bind settings content to backup names using SHA-256.
- `GeneralsCare/ZeroHour/Windows/Services.cs:58` | method | `Storage.Check` | Reject network and redirected paths.
- `GeneralsCare/ZeroHour/Windows/Services.cs:66` | method | `Storage.Read` | Read a bounded file after checking the Windows link count.
- `GeneralsCare/ZeroHour/Windows/Services.cs:83` | method | `Storage.Name` | Derive a backup name from original and replacement settings.
- `GeneralsCare/ZeroHour/Windows/Services.cs:86` | method | `Storage.WriteNew` | Create an exclusive file and flush its contents.
- `GeneralsCare/ZeroHour/Windows/Services.cs:94` | method | `Storage.Save` | Check for stale data and stage a reversible replacement.
- `GeneralsCare/ZeroHour/Windows/Services.cs:131` | method | `Storage.Finish` | Verify backup and current hashes before restoration or archival.
- `GeneralsCare/ZeroHour/Windows/Services.cs:145` | method | `Storage.RepairAA` | Archive a verified pending backup and save only the AntiAliasing change.
- `GeneralsCare/ZeroHour/Windows/Services.cs:160` | method | `Storage.ImportMap` | Check a map header and stage a new directory without replacing maps.
- `GeneralsCare/ZeroHour/Windows/Services.cs:195` | class | `Machine` | Inspect Windows, local adapters, supported display modes and Steam installations.
- `GeneralsCare/ZeroHour/Windows/Services.cs:198` | method | `Machine.DataFor` | Resolve redirected Documents for each game.
- `GeneralsCare/ZeroHour/Windows/Services.cs:201` | method | `Machine.Install` | Read the registered installation or standard Steam library path.
- `GeneralsCare/ZeroHour/Windows/Services.cs:211` | method | `Machine.Patch` | Compare registry version and patch archives to target indicators.
- `GeneralsCare/ZeroHour/Windows/Services.cs:240` | method | `Machine.Closed` | Block writes while game processes are active.
- `GeneralsCare/ZeroHour/Windows/Services.cs:255` | method | `Machine.Isolate` | Rename or restore one allowlisted game-local compatibility file without overwriting.
- `GeneralsCare/ZeroHour/Windows/Services.cs:266` | method | `Machine.Report` | Report game files, local overrides and runtime indicators.
