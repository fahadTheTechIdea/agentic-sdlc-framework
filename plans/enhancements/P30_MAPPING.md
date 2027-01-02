# P30 — Automatic project symbol maps

## Plan and acceptance
2026-12-28. [Microsoft Roslyn](https://learn.microsoft.com/en-us/dotnet/csharp/roslyn-sdk/work-with-syntax)
supports static syntax analysis. [VS Code](https://code.visualstudio.com/docs/editor/editingevolved)
uses file and workspace symbol navigation. [Rider](https://www.jetbrains.com/help/rider/File_Structure_Window.html)
groups members under types. Use scoped names and exact locations with durable
one-line descriptions, without requiring an editor service.

1. Specify behavior and review the design against the current map.
2. Implement C# first, followed by JS, TS and Python. Exercise actual parsers.
3. Share project discovery, change detection and atomic writes across hosts.
4. Verify creation, updates, removals, retained descriptions, parser errors
   and read-only behavior locally. Verify archives and installed commands.

## Maintenance pass 1.5.1

1. Reuse the collector, atomic writer and hook checks. Resolve current and
   custom map paths consistently without creating duplicates or writing outside
   the project. Protect nested project folders, manual maps and incomplete scans.
2. Distinguish invalid syntax from failed tools. Permit only targeted correction
   of reported sources with a fresh tracker and the required plan. Keep the
   previous map untouched until a successful scan. Stop must flag failing scans.
3. Verify malformed input, map ownership, descriptions, portable packaging,
   local upgrades and both host event paths. Record results and limits in the
   master tracker. No remote operations.
4. Repair shared tracker links across all skills. Verify encoded Unicode, spaces, parentheses, fragments, traversal rejection and reuse of existing maps on both hosts.
5. Verify both project-map CLI error paths. Keep stderr diagnostics and exit status 1 while chaining the originating failure.
