# Project map requirements

R1. Discover supported files recursively, including project tests. Parse C#
types, constructors, overloads, methods and local functions, JavaScript and
TypeScript named declarations, methods and assigned functions, and Python
classes, functions and methods. Use one line per declaration.
R2. Initialize a missing map before an authorized implementation edit.
Refresh after changes and at completion. Detect stale, renamed and deleted
entries. Keep curated descriptions where identity is stable.
R3. Refuse ambiguous destinations, redirects, corrupt inputs and incomplete
inventory. Do not run application code, fetch packages at run time, overwrite
custom layouts or modify a project in read-only scope.
R4. Provide local sync and check commands. Keep both hosts on one path.
Surface limitations and leave unverified coverage open.
R5. Map discovery and planning must interpret portable Markdown paths identically. Decode once, preserve project boundaries and never create a second encoded directory.
