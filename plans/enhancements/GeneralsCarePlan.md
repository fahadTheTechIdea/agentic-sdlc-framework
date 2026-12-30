# Generals Care plan

1. Trace the published 2.15 behavior and inspect the two local Steam installations without executing game or patcher code.
2. Implement a standalone Windows settings editor with diagnostics, explicit preview, backup and restore. Keep game files and security settings untouched.
3. Test on temporary files and inspect both live configurations read-only. Check the GUI without saving. Document evidence and remaining limits.

Research on 2026-12-30 included [GenPatcher](https://legi.cc/genpatcher/) for broad repair coverage and [GenTool](https://gentool.net/) for in-game enhancements. Avoid both downloaded fixes and loading extra code into the game. Use [Windows replacement guidance](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew) to consider failure modes. Keep a separate original before replacing a file in its own directory.


4. Register the three linked documents in the framework resource list and include the standalone directory in the repository symbol inventory. Check the framework map and rerun focused tests.

## Zero Hour edition

1. Add a dedicated launcher under GeneralsCare/ZeroHour using the existing editor service. Inspect the registered install, settings and optional local wrappers.
2. Preview desktop or lower resolution, repair a missing or invalid resolution in existing settings and offer lighter graphics. Confirm writes and allow verified restore or archive.
3. Test malformed settings, undo, archive, and UI preview with temporary writes only. Maintain the shared symbol map.

On 2026-12-30 compare [GenPatcher](https://legi.cc/genpatcher/) and [GenTool](https://www.gentool.net/). Keep repairs offline and delegate game content integrity to [Steam](https://help.steampowered.com/en/faqs/view/0C48-FCBD-DA71-93EB/).
