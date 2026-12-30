# Generals Care plan

1. Trace the published 2.15 behavior and inspect the two local Steam installations without executing game or patcher code.
2. Implement a standalone Windows settings editor with diagnostics, explicit preview, backup and restore. Keep game files and security settings untouched.
3. Test on temporary files and inspect both live configurations read-only. Check the GUI without saving. Document evidence and remaining limits.

Research on 2026-12-30 included [GenPatcher](https://legi.cc/genpatcher/) for broad repair coverage and [GenTool](https://gentool.net/) for in-game enhancements. Avoid both downloaded fixes and loading extra code into the game. Use [Windows replacement guidance](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew) to consider failure modes. Keep a separate original before replacing a file in its own directory.


4. Register the three linked documents in the framework resource list and include the standalone directory in the repository symbol inventory. Check the framework map and rerun focused tests.
