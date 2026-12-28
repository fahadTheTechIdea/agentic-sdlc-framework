# P35 · Godot games and applications

Research reviewed 2026-12-28. Scope is the framework and local installers. Keep the host's engine pin and project structure. No new game, runtime dependency or deployment.

1. Compare the [4.7 release](https://godotengine.org/releases/4.7/) and [migration notes](https://docs.godotengine.org/en/4.7/tutorials/migrating/upgrading_to_godot_4.7.html) with existing wizard decisions. Use 4.7 as a baseline and explicitly check .NET compatibility.
2. Package a single Godot procedure. The official [2D platformer](https://github.com/godotengine/godot-demo-projects/blob/master/2d/platformer/player/player.gd) selects clips. The [3D platformer](https://github.com/godotengine/godot-demo-projects/blob/master/3d/platformer/player/player.gd) updates several blend parameters. Adopt the simplest controller matching the transitions and isolate state per instance.
3. Cover tools and applications. Compare [Pixelorama](https://github.com/Orama-Interactive/Pixelorama/blob/master/project.godot) and the [translation demo](https://github.com/godotengine/godot-demo-projects/tree/master/gui/translation). Adopt catalog registration, layout testing and localized assets. Pixelorama's inspected master targets 4.8, so use it only for workflow comparison. Use versioned docs for API decisions. Do not vendor demo code or assets.
4. Reuse the host-neutral router, guard, manifest and adapter generator. Verify prompt, existing project, first edit, unrelated engine, read-only, resume, both host profiles and local packages. Accept when the right procedure appears automatically and all 16 rules remain active. Validate the skill set with framework checks.

5. Regression pass. Reuse the shared guard and source classification for configuration edits, shader includes, startup and short follow-ups. Validate the 16-rule context on both hosts, including scope restrictions and mixed specialist routes. Keep validation at the framework level.
6. Document activation, upgrades, examples and mapping coverage in the README. Verify the 1.7.0 manifest and both adapters locally before the authorized push to master. Keep GitHub Actions manual.
