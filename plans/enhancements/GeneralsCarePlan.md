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

## Windows executable

1. Compare 2.15 with the Python tool and map safe coverage. Build a Windows x64 WinForms single file with the installed .NET 11 desktop runtime.
2. Port the settings and backup contracts. Add missing-file setup, graphics and LAN controls, executable-free map import, diagnostics, Steam launch options and per-user shortcuts. Require review for writes.
3. Publish and smoke test the actual executable and forms. Use disposable files for changes. Keep live settings intact and document omissions.

Research 2026-12-30 used [GenPatcher](https://legi.cc/genpatcher/) for repair categories, [GenTool](https://www.gentool.net/) for runtime enhancements, [Microsoft](https://learn.microsoft.com/en-us/dotnet/core/deploying/single-file/) for deployment and [C&C Labs](https://www.cnclabs.com/generals/zerohour/command-line-arguments.aspx) for launch switches. Favor local reversible repairs over automatic system changes.

4. Expose patches and enhancements on the opening page. Inspect patch evidence, offer Steam verification guidance, startup, display, controls and launch presets, and label external add-ons. Verify the opening page.

5. Address both DirectX startup errors by comparing each game with EnumDisplaySettingsW. Stage only supported modes. Test both selections and retain separate backups. Only apply live changes with permission.

6. Keep resolution optional. Separate one-session windowed diagnostic launch from persistent settings. Add researched runtime and multiplayer guidance, including service retirement. Exercise unrelated edits with unsupported current modes.

7. Reproduce the Steam initialization exception, run an x86 D3D8 device check, test reversible graphics and startup repairs without automatic resolution changes, and verify startup against crash logs. Add real GenTool map downloads with data-only installation, collision checks and temporary round trips. Research on 2026-12-30 compared [GenTool downloads](https://www.gentool.net/download/) and [C&C Labs](https://www.cnclabs.com/maps/generals/zerohour-maps.aspx?page=4&players=2). Prefer bounded verified packs over arbitrary links.

8. Match the GenPatcher file actions to observed Steam roots. Quarantine exact local overrides with reversible renames, never Windows files. Distinguish BrowserEngine.dll from a DirectX override.
