# P35 · Godot games and applications

Research reviewed 2026-12-28. Scope is the framework and local installers. Keep the host's engine pin and project structure. No new game, runtime dependency or deployment.

1. Compare the [4.7 release](https://godotengine.org/releases/4.7/) and [migration notes](https://docs.godotengine.org/en/4.7/tutorials/migrating/upgrading_to_godot_4.7.html) with existing wizard decisions. Use 4.7 as a baseline and explicitly check .NET compatibility.
2. Package a single Godot procedure. The official [2D platformer](https://github.com/godotengine/godot-demo-projects/blob/master/2d/platformer/player/player.gd) selects clips. The [3D platformer](https://github.com/godotengine/godot-demo-projects/blob/master/3d/platformer/player/player.gd) updates several blend parameters. Adopt the simplest controller matching the transitions and isolate state per instance.
3. Cover tools and applications. Compare [Pixelorama](https://github.com/Orama-Interactive/Pixelorama/blob/master/project.godot) and the [translation demo](https://github.com/godotengine/godot-demo-projects/tree/master/gui/translation). Adopt catalog registration, layout testing and localized assets. Pixelorama's inspected master targets 4.8, so use it only for workflow comparison. Use versioned docs for API decisions. Do not vendor demo code or assets.
4. Reuse the host-neutral router, guard, manifest and adapter generator. Verify prompt, existing project, first edit, unrelated engine, read-only, resume, both host profiles and local packages. Accept when the right procedure appears automatically and all 16 rules remain active. Validate the skill set with framework checks.

5. Regression pass. Reuse the shared guard and source classification for configuration edits, shader includes, startup and short follow-ups. Validate the 16-rule context on both hosts, including scope restrictions and mixed specialist routes. Keep validation at the framework level.
6. Document activation, upgrades, examples and mapping coverage in the README. Verify the 1.7.0 manifest and both adapters locally before the authorized push to master. Keep GitHub Actions manual.

7. Apply event-driven gameplay in both language profiles and host prompts. Reuse the Godot skill, planning questions and guard. Audit old polling on changes and verify the package, short fixes, first edits and review scope locally.

8. Refine physics ownership and one-shot C# waits. Check the shared prompts and installed skill locally. Review signal lifetimes and force integration against the versioned engine manual.

9. Repair missed C# and GDScript API prompts, follow-up polling repairs and Blender shape-key handoffs. Reuse the existing signal table, asset topic inference and scoped router. Check both hosts, negative examples, read-only requests and packaging locally.

10. Reconcile Godot script and shader UID sidecars with planning and verification. Keep model importer settings separate from source models, backup filenames and tool-named folders. Check both host edit formats and local archives. [Godot UID guidance](https://godotengine.org/article/uid-changes-coming-to-godot-4-4/) explains why a script or shader must retain its UID file during moves.

## Gameplay research reviewed 2026-12-29

Godot's [2D dodge game](https://docs.godotengine.org/en/4.7/getting_started/first_2d_game/03.coding_the_player.html) handles hits through an Area2D signal. Its [3D platform game](https://docs.godotengine.org/en/4.7/getting_started/first_3d_game/06.jump_and_squash.html) uses collision details from motion to distinguish a stomp. A trigger needs entry and exit, while a stomp needs the direction of contact. Prefer these existing mechanisms over interval scans. [Input examples](https://docs.godotengine.org/en/4.7/tutorials/inputs/input_examples.html) distinguish a press from continuous input. Keep fixed-step movement and use [timers](https://docs.godotengine.org/en/4.7/classes/class_timer.html) only for actual time rules.
