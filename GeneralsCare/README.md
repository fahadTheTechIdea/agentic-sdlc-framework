# Generals Care

Double-click Start.cmd on this PC. It uses the existing per-user Python 3.12 installation. Close both games and allow OneDrive to finish syncing. Choose the game. The first numeric option is the Windows primary display size. A space separates width and height. Leave the graphics checkbox clear to change resolution alone. High resolutions can make the interface small and some modes may not work in the game.

Review the exact changes, click Save changes and confirm. To reverse a change, reopen the editor and select the same game, then choose Undo. One backup is kept beside Options.ini and may contain network addresses from that file. Keep it private. No telemetry or download code is included.

If the game changes settings afterwards, automatic restore stops to avoid overwriting newer settings. Compare Options.ini with Options.ini.care-*.bak in the displayed folder. To keep your changes and allow another edit, move that backup into a separate private folder. If a save fails, check both files before retrying. Avoid editing during sync or gameplay.

## What this covers

The [publisher](https://legi.cc/genpatcher/) describes broad fixes including registry changes and additional downloads. The [2.15 ZIP sandbox summary](https://tools.malwaretips.com/file-scan/b31086ff48aa141ac571ef552e3ec1b80a0f211e56cd25c4606f1008d31a989e) reports temporary extraction, hidden PowerShell, an OS query and hook objects. Those observations do not establish intent or describe every path. No binary was decompiled.

This independent editor checks for Generals.exe and Game.dat and edits existing Options.ini files only. Presence checks cannot establish integrity. Use Steam's file verification for missing game files. The editor does not install patches, modify registry entries, change antivirus settings, repair networking or launch games.

Run local tests from this directory with `python -B -S -m unittest test_care -v`.
