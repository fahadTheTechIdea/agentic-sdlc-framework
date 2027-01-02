---
name: sdlc-godot
description: Plan, build, fix and review Godot 4 games and applications in GDScript or C#, including event-driven gameplay, collision signals, components, scenes, Resources, AnimationTree, multilingual UI and exports.
---

# Godot games and applications

On every visual task, including “fix this”, inspect the scene and evaluate all
12 rows of the [graphics technique guide](../../docs/GRAPHICS_TECHNIQUES.md).
Automatically apply each relevant supported effect during authorized creation
or repair without waiting for the user to mention it. Reuse existing settings,
verify the result and cost, and preserve explicit limits across host changes.
Recheck all twelve for scene edits even when priority hints are empty. Plans and reviews
do not authorize asset edits.
Use the runtime and import checks for this tool. Verify capability before proposing an effect.

For model work, consult the [shared model map](../../templates/MODEL_MAP.md) before creating or changing assets. Reuse the project catalog or initialize `docs/MODEL_MAP.md` from existing assets on the first authorized change. Reconcile affected models, exports and consumers before handoff. Report gaps without writing during read-only work.

Apply the [shared rules](../../core/GLOBAL_INSTRUCTIONS.md) automatically. Use this procedure for Godot projects, including a short follow-up, a scene edit or a tool built with Control nodes. Use only the sections relevant to the change. No additional skill download or Godot plugin is required.

## Apply the 16 rules to the affected work

Use the version of core/GLOBAL_INSTRUCTIONS.md belonging to the active framework. Keep its rules in force when following a specialist procedure. A skill review checks routing, instructions and packaging. The project checks below apply when changing an actual application or game.

| Rules | Godot decision and evidence |
| --- | --- |
| 1–2 | Confirm the project, launch arguments, save directory, backend and credentials scope before writes. Reuse the existing project and database. Keep development, disposable tests and production data separate. |
| 3 | Search the authoritative map, scripts, scenes, signal handlers and callers before adding code. Update moved, renamed and removed entries with one responsibility per line. |
| 4–6 | Apply SOLID. Reuse Domain, Logic and Data projects. Keep replaceable components behind narrow contracts so a title, frontend or engine adapter can change independently. |
| 7 | Include localization in the first slice, including dynamic text, errors, accessible labels and RTL. |
| 8–9 | Check Godot Error results, failed resource loads and C# exceptions at the owning boundary. Use Log, Audit and Notification, redact context, rotate within separate size and age limits and protect required audit evidence. |
| 10–11 | Reuse focused tests calling the real rule, component or service with minimal inputs and assertions. Reserve the full suite for major changes. |
| 12 | Trace the first incorrect transition, signal, resource mutation or binding. Fix the owner. Never hide a defect with a default scene, silent catch, speculative retry or substitute data. |
| 13 | Run tests locally. GitHub reads, pushes and Actions each require explicit authorization for that operation. A plan, saved prompt or asset never grants permission. |
| 14–16 | Research new capabilities online, compare alternatives and record sources. Use one tracker and the existing plan for new projects, feature changes and multi-step fixes. For new capabilities review the specification and SDD against the plan, map and callers before implementing. |

Follow the request scope. For a short fix, identify the failing target before editing. For plan-only or read-only requests preserve those boundaries. For a mixed repository apply Godot decisions only to the affected client or shared contract. Keep existing identity, security, localization, publishing and verification guidance active where relevant.

## Establish the target

1. Locate the owning project.godot, startup scene, autoloads, input actions, layers, translations and export presets. In a monorepo follow the target's callers. Identify game, app, editor plugin or shared package. Record actual engine patch, language, renderer, plugin versions and platforms. Inspect the .csproj and Godot.NET.Sdk for C#. Avoid opening a project in an unrequested newer editor.
2. For new capabilities research current guidance and comparable software. Use the existing tracker, plan, specification and SDD. Review against the map before implementation. Record which scene owns each dependency, data lifetime, signals, locale changes, save compatibility, target budgets and focused tests. Plan-only work ends before edits. For a fix reproduce the original behavior and trace the first wrong value or lifecycle event.
3. Search the class/function map and actual scenes, inherited scenes, scripts, groups, signal connections and resources before adding a component. Map every GDScript class, inner class, function and method manually with source line and one-line responsibility where automatic mapping lacks coverage. Check C# partial classes and overloads with the framework mapper. Exclude generated .godot content.
4. Use the [4.7 release](https://godotengine.org/releases/4.7/) as the reference for new decisions. Respect existing pins. On migration inspect the [4.6 to 4.7 changes](https://docs.godotengine.org/en/4.7/tutorials/migrating/upgrading_to_godot_4.7.html). For example, recompile .NET callers of Animation.length after its precision change. Review named blend points when editing BlendSpace1D or BlendSpace2D. Avoid unrelated asset reimports.

## Compose scenes and shared logic

| Responsibility | Implementation decision | Focused check |
| --- | --- | --- |
| Domain | Put invariants, item IDs, document operations and save schema in portable types. Keep node paths, rendering and locale out of decisions. | Exercise the real rule with boundary values. |
| Logic | Reuse the shared engine or application services for commands, validation, simulation and undo. Give each state transition one owner. | Execute the same operation from two input paths and expect one result. |
| Data | Use adapters for catalogs, saves, settings and remote services. Separate immutable definitions from session state. | Load two instances, mutate one and compare both. |
| Scene | Let the scene root assemble typed children and inject dependencies. Components own a single behavior. Presenters consume results. | Instantiate the scene in isolation, exit, re-enter and verify one subscription. |

- Prefer a reusable PackedScene for an independently instantiated subtree. Use a typed Node for lifecycle or tree access, RefCounted or a plain C# class for logic without a tree, and a Resource for editor-authored data. Keep scripts, scenes and related assets together by feature. Share the common engine across titles. Keep content, tuning and save namespaces specific to each title.
- Use typed exported references or scene-unique names within the owner. Inject cross-scene services explicitly. Call methods for requests and emit typed signals for facts. Connect once, disconnect long-lived publishers on exit, cancel pending work when its owner goes away and validate references after await. Children enter after parents and become ready before parents. Supply setup needed by child readiness before adding the subtree. Keep autoloads limited to genuine cross-scene lifetimes.
- Use typed GDScript or partial C# Godot classes following the project's convention. Expose editable values with @export or [Export]. Use [GlobalClass] when a C# type needs editor registration. For language boundaries use Godot-supported Variant values, named signals and explicit serialization. Keep C# business types internal to .NET where possible.

See [scene ownership](https://docs.godotengine.org/en/4.7/tutorials/best_practices/scene_organization.html) and [feature folders](https://docs.godotengine.org/en/4.7/tutorials/best_practices/project_organization.html).

## Blender handoff

For inspection-only work, report findings inline without writing scenes, import settings, model maps or review records. For Godot-only work, inspect the imported scene and settings within Godot. Treat a referenced .blend file as read-only. If reimport would invoke Blender outside the requested scope, inspect the existing import and report the pending step. Report any required source correction separately. When Blender source work is in scope, also apply [sdlc-blender](../sdlc-blender/SKILL.md).
Compare the exported rig, clip names, units, pivots and collision with their
Godot consumers. Keep scene overrides separate from regenerated content.
Use explicit GLB for portable handoff or preserve an established direct
.blend workflow on machines equipped with Blender.

For [imported textures](https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/importing_images.html), check the source and its adjacent .import settings together. Identify whether the consumer needs UI pixels, color, normal data, packed channels or HDR. Inspect compression, mipmaps, alpha and channel handling for that use. Reimport and check the actual material or Control at its target scale. Before changing a shared preset, identify other consumers. For an image referenced by a glTF model, review both the model binding and the texture import settings even when only the .import file changed. Include any UI that reuses the texture. Restore missing sources or remove obsolete references after confirming ownership. Keep generated caches untouched.

Build `res://` paths from the folder containing project.godot, even in a nested checkout. Use forward slashes and exact filename spelling. Keep native drive, UNC and Unix paths outside packaged resources. Verify imports after moving the checkout and check exported builds for missing resources. Follow the portable path examples in the shared model map.

For each model .import file, remove only the final .import suffix when checking the source path. Match directory and filename spelling exactly. If the source moved, confirm its identity in the model map before moving settings or retiring obsolete files. Verify affected scenes after reimport.

For split glTF assets, verify each external buffer and image from the destination project. If a dependency only resolves after stripping a trailing slash or decoding a separator, flag the export for repair before reimport. Compare each path segment with the exported filename and Godot import path, including case and Unicode spelling. After a rename, reimport and check affected material bindings and scene references. Recheck affected scenes after a shared texture changes even if the mesh file is unchanged. Keep missing dependency checks open until the receiving project resolves the files and the affected import has been verified.

Preserve existing [script and shader UID files](https://godotengine.org/article/uid-changes-coming-to-godot-4-4/) when moving or renaming sources outside the editor. Move each sidecar with its owner, such as actor.gd and actor.gd.uid. Check C# and shader sidecars when present. Never reuse an existing UID for a distinct copy. Check dependent scenes and resources for missing or duplicate references before handoff.

Treat a model's .import file as Godot importer configuration. Keep it paired with the source during a move. Compare settings before and after reimport and verify scene overrides. Never edit generated .godot caches to repair an import.

For a facial or other morph regression, check the imported mesh, blend shape names, animation track paths and instance weights against the model map. Compare neutral and active states after reimport. For a joint handoff use the [shape key checks](../sdlc-blender/ASSET_CHECKS.md#shape-keys-and-blend-shapes).

For a cross-tool import regression, follow the [source-to-engine comparison](../sdlc-blender/ASSET_CHECKS.md#tracing-an-import-defect).
Use matching poses, units and camera framing. Check the imported animation
library and track paths before changing AnimationTree transitions. If the clip
plays correctly on its own, inspect state transitions, blend parameters, bone
filters and root-motion consumption. Verify the same behavior after reimport
and with a second instance. Preserve the source asset when the defect is in
the consuming scene. For a review, inspect available evidence without writes.

## Resources and persistence

Treat a loaded .tres definition as shared by default. Store base stats, clip references, effects or tool presets there. Keep cooldown, health, selection and undo history per actor or document. For mutable scene-owned resources set resource_local_to_scene before PackedScene instantiation or explicitly construct an independent instance. Check nested arrays, dictionaries and referenced subresources for sharing. Test two instances after editing a nested value. Emit changed for meaningful custom Resource changes when observers depend on it.

Use res:// for packaged content and user:// for writable data. Validate type, size, ID and schema version of external input. Never load an untrusted executable resource as a save. Write a temporary file, check errors and validate it before committing the replacement. Keep the last valid document intact on failure. Report migration errors without silently resetting progress or preferences. Bound saves, caches, log and audit retention. Use the existing Log, Audit and Notification services for failures and meaningful actions, with redacted context, correlation and localized notices. Keep per-frame diagnostics out of persistent logs.

See [Resources](https://docs.godotengine.org/en/4.7/tutorials/scripting/resources.html) and [duplication semantics](https://docs.godotengine.org/en/4.7/classes/class_resource.html).

## Event-driven gameplay

Apply this rule to plans, new mechanics, fixes and reviews. Before adding code, identify the existing Godot node, signal, action, resource or service that owns the behavior. Inspect inherited scenes and editor connections as well as scripts. Reuse the engine mechanism and the project's existing components. Do not build a second collision system, input dispatcher, scheduler, event bus or animation clock for behavior Godot already supplies. Document the concrete gap and smallest extension if a built-in cannot meet a requirement.

For each mechanic, record the event source → receiver → Logic command → resulting fact → affected views in the existing plan or tracker. Name the connection lifetime and any work that must run continuously. Keep Godot types in the scene adapter. Logic validates commands and owns state. Emit typed facts only after a real transition. Initialize late subscribers from current state once, then react to changes.

| Need | Native mechanism and ownership |
| --- | --- |
| Pickup, door, checkpoint, vision or damage zone | Use [Area2D](https://docs.godotengine.org/en/4.7/classes/class_area2d.html) or [Area3D](https://docs.godotengine.org/en/4.7/classes/class_area3d.html). Choose body_entered/body_exited for physics bodies and area_entered/area_exited for other areas. Use shape signals only for per-shape semantics. |
| Character impacts, landing or stomping | Use the result of the existing physics movement. After move_and_slide(), inspect relevant slide contacts and normals. Turn floor-state changes into one landing or departure event. Do not add a second movement call or a timer to detect contact. |
| Rigid-body contacts | For [RigidBody2D](https://docs.godotengine.org/en/4.7/classes/class_rigidbody2d.html) and [RigidBody3D](https://docs.godotengine.org/en/4.7/classes/class_rigidbody3d.html), enable contact_monitor and budget max_contacts_reported for expected simultaneous contacts when contact signals are needed. |
| Jump, interact, pause or UI action | Use InputMap and an unconsumed input event for a press. Filter key repeats. Use Control signals for UI. Queue physics commands for the next physics step and consume once. |
| Health, inventory, score, objective or AI target | Signal a committed change to interested listeners. Bind the HUD once. Maintain nearby candidates on sensor enter/exit and removal. Evaluate on the relevant change. Use a native ray or shape query when a decision actually needs visibility or geometry. |
| Delay, cooldown, spawn cadence or damage over time | Use [Timer.timeout](https://docs.godotengine.org/en/4.7/classes/class_timer.html) or a scene-tree timer for an actual deadline. Define pause, time scale and cancellation. Use a stoppable Timer for cancellable work. |
| Clip completion or motion | Use an appropriate completion signal for a finishing clip. Handle loops and interruptions explicitly. Drive continuous blend parameters from the movement owner. |

**Reject event polling.** Never use a repeating one-second timer, a per-frame overlap list, a scene-wide group scan or a wait loop to discover a discrete event. A short crossing can occur between samples. Keep continuous movement, held direction, physics integration and rendering on the appropriate engine callback. Explain why each remaining tick is necessary. Disable idle work. Do not convert engine physics into a chain of timers.

**Example — damage zone.** Enter adds an eligible actor once. Apply immediate damage only if the design calls for it. A timed tick applies damage to tracked occupants while they remain inside. Use individual deadlines if each actor needs a full interval from entry. Exit or despawn removes the actor. Stop an empty zone's timer. A pickup instead claims itself once before notifying listeners and defers unsafe collision changes. Never award twice from two shapes or two callbacks in the same step.

**Wire a signal.** Trace the emitter, receiving instance and existing editor or code binding before connecting anything. Reuse the current handler if it owns the event. Verify one invocation per intended transition after a scene reload.

**Diagnose missing or duplicate events.** Check enabled shapes, the detector's mask against the target's layer, monitoring on the detector and monitorable on a target area. Check spawn order and physics synchronization before reading initial overlaps. Fix wiring instead of adding a periodic scan. Defer unsafe changes such as disabling a shape inside a physics callback. Connect once in the editor or code. Pair subscriptions with the lifetime that owns them. In GDScript use a named callable such as body_entered.connect(_on_body_entered). In C# pair BodyEntered += OnBodyEntered with BodyEntered -= OnBodyEntered for repeatable lifetimes. Retain delegates for captured lambdas and explicitly detach custom C# events. Reset subscriptions and transient state when pooling or re-entering.

**Review existing code.** Trace _process, _physics_process, _Process, _PhysicsProcess, timeout handlers, waits and overlap queries in the affected path. Replace discrete-event scans and delete their obsolete timers, callbacks, scene connections and guidance. Keep genuine continuous work. Check the map and references after removal. Report the selected built-ins, remaining ticks and local evidence.

**Focused acceptance.** Exercise quick entry and exit between old scan intervals, sustained overlap, re-entry, two actors, multiple shapes, excluded layers, despawn inside, pause/resume and scene reload where relevant. Verify exactly one intended transition per actor, no stale callback, no idle scan and no effect after disposal. Compare different render rates for movement changes. Use real affected components and state what remains unverified.

Sources include [signals](https://docs.godotengine.org/en/4.7/getting_started/step_by_step/signals.html), [C# connection lifetimes](https://docs.godotengine.org/en/4.7/tutorials/scripting/c_sharp/c_sharp_signals.html), [input events and continuous input](https://docs.godotengine.org/en/4.7/tutorials/inputs/input_examples.html), [2D hit detection](https://docs.godotengine.org/en/4.7/getting_started/first_2d_game/03.coding_the_player.html) and [3D motion contacts](https://docs.godotengine.org/en/4.7/getting_started/first_3d_game/06.jump_and_squash.html).

### Physics ownership and one-shot signals

- Run character movement in `_PhysicsProcess` or `_physics_process`. Queue movement commands from signals, input and asynchronous continuations. Consume each once in the physics step. Give one component ownership of movement.
- Apply sustained rigid-body forces each physics step while active. For persistent constant forces, set them once and clear them when done. Apply an impulse once per impact without multiplying by delta. Use `_IntegrateForces` or `_integrate_forces` for direct physics-state changes. See [2D](https://docs.godotengine.org/en/4.7/classes/class_rigidbody2d.html) and [3D](https://docs.godotengine.org/en/4.7/classes/class_rigidbody3d.html) force integration.
- In C#, use a named event handler for a filtered or cancellable wait. A plain `+=` subscription repeats. Detach with `-=` before processing the first qualifying event and on cancellation or teardown. Retain the same delegate for removal.
- For one guaranteed emission, use `await ToSignal` with the emitter's signal constant. Arm the wait before an action that can emit immediately. Keep one wait per operation and check owner lifetime and operation identity after resuming. Never start waits every frame or repeatedly await physics frames to check a flag.

For example, inside an existing async Task method, wait for the next entry when any body qualifies and the area will outlive the wait.

```csharp
await ToSignal(zone, Area3D.SignalName.BodyEntered);
```

The GDScript equivalent is `await zone.body_entered`. For recurring events use a lifetime-bound connection. Test a second emission, cancellation before emission, re-entry and an impact at different render rates. Verify one impulse per accepted impact.

## Games and animation

- Map devices to actions in InputMap. Let menus consume input before gameplay. Use _unhandled_input for discrete gameplay actions and gate held input when a modal owns focus. Integrate character movement in _physics_process. Pass velocity in units per second to CharacterBody.move_and_slide(). Apply delta once to acceleration. Keep presentation in the appropriate render or physics callback. Set pause behavior explicitly for gameplay, HUD and menus.
- Choose AnimationPlayer for direct clips and AnimationTree for coordinated blends, layers or transitions. Supply clips through the linked AnimationPlayer, enable the tree and control playback through the tree while it owns the pose. Use one animation presenter per actor. Do not mutate shared AnimationNode definitions for per-actor settings.
- For a state-machine root, author Start → Grounded, Grounded ↔ Airborne and explicit interruption edges. For a Grounded BlendSpace1D with points Idle at 0 and Run at 1, feed normalized horizontal speed. Use actual graph parameter names. For example, in the existing presenter bind playback once, request travel on a state change and update speed each physics tick. Assume an active tree, a started machine, nonnegative speed and a validated positive maximum speed.

```gdscript
# Bind once after the scene is ready.
var playback := tree.get("parameters/playback") as AnimationNodeStateMachinePlayback

# Inside the presenter's state-change handler.
if grounded != was_grounded:
    playback.travel(&"Grounded" if grounded else &"Airborne")

# Inside the presenter's physics update.
tree.set("parameters/Grounded/blend_position", clampf(speed / max_speed, 0.0, 1.0))
```

- Cache playback when binding the graph. Request travel on a logical state change and check transition paths, start timing and interruption priority. Use BlendSpace2D for directional samples, filters for independent body layers and OneShot for transient actions. Set consistent initial track values and inspect RESET. If root motion drives travel, consume its delta once through the collision controller. Avoid moving the same actor again from input. Gameplay authority stays with Logic.
- Verify idle → move → stop, jump/land, interrupted actions, pause/resume, scene reload and two actors with different blends. Compare the [2D clip example](https://github.com/godotengine/godot-demo-projects/blob/master/2d/platformer/player/player.gd), [3D blend example](https://github.com/godotengine/godot-demo-projects/blob/master/3d/platformer/player/player.gd) and [4.7 AnimationTree guide](https://docs.godotengine.org/en/4.7/tutorials/animation/animation_tree.html).

## Applications and accessible UI

For editors, dashboards and utilities start with a Control root, responsive Containers, a shared Theme and small reusable panels. Keep document, selection and dirty state in a session model. Route menu, shortcut and toolbar actions through the same command. Use UndoRedo where reversible operations matter. Test opening a second document, undo/redo isolation, unsaved close, failed save and recovery. Skip unrelated player, physics and animation requirements.

Set focus order, initial focus and restoration after dialogs. Cover keyboard, gamepad, touch, text entry, screen scaling, safe areas, visible focus, accessible labels, reduced motion and non-color cues where applicable. Keep slow work off the UI path. Marshal scene-tree changes to the main thread and discard stale results for closed views. For editor plugins pair registration with cleanup and keep editor state separate from exported runtime state.

See [Containers](https://docs.godotengine.org/en/4.7/tutorials/ui/gui_containers.html), [input propagation](https://docs.godotengine.org/en/4.7/tutorials/inputs/inputevent.html) and [Pixelorama's application configuration](https://github.com/Orama-Interactive/Pixelorama/blob/master/project.godot) for comparison across versions.

## Multilingual by default

1. Register translation catalogs in Project Settings → Localization. Use stable keys for UI, errors, accessibility, dialogue, subtitles, tutorials and HUD. Use context for ambiguous terms. Prefer gettext PO for plural forms and context. Review CSV imports and avoid translating user content or save identifiers.
2. Use Control auto-translation for static keys and tr()/tr_n() or Tr()/TrN() for generated text. Translate whole phrases with named placeholders where practical. Format numbers and dates for the locale. Validate placeholder parity and plural forms for each supported language.
3. Persist the selected locale in user settings. Apply it through TranslationServer.set_locale() or TranslationServer.SetLocale(). Refresh generated labels on translation change, including already open dialogs and cached HUD text. Guard callbacks that run before node readiness. Preserve unsaved state and input focus.
4. Test a live language switch and restart. Exercise English and Arabic or the product's confirmed locales plus RTL and expanded text. Verify glyph coverage, shaping, mixed-direction numbers, mirrored navigation, wrapping, punctuation, subtitles and remapped imagery. Flag missing translations explicitly. Check exports include fonts and catalogs.

For example, define both message IDs in a PO catalog and let the selected locale choose the plural form. Keep the integer available until after translation. In the existing refresh handler use:

```gdscript
var message := tr_n("HUD_COIN_ONE", "HUD_COIN_MANY", count)
coin_label.text = message.format({"count": count})
```

For C# the equivalent in the existing Control is:

```csharp
var message = TrN("HUD_COIN_ONE", "HUD_COIN_MANY", count);
coinLabel.Text = message.Replace("{count}", count.ToString(displayCulture));
```

Bind displayCulture to the selected locale. Verify the catalog renders the number exactly once where needed, including Arabic zero, dual and plural forms. For the GDScript example apply the project's number formatter when localized digits or separators are required.

See the [internationalization guide](https://docs.godotengine.org/en/4.7/tutorials/i18n/internationalizing_games.html) and [translation demo](https://github.com/godotengine/godot-demo-projects/tree/master/gui/translation).

## Verification and delivery

- Confirm target renderer and export templates on the actual hardware. Compare Forward+, Mobile and Compatibility against required effects, frame time, memory, startup and battery budgets. Profile before optimizing. Match .NET editor and export tooling. [Godot 4.7 Web export](https://docs.godotengine.org/en/4.7/tutorials/export/exporting_for_web.html) excludes C# projects. Surface this conflict during planning and obtain a target or language decision before changing stack.
- For online play define authoritative state, input validation, reconnect and save conflict ownership. For login apply the existing Beep guidance for the actual client. Keep secrets off distributed clients. For mobile releases also apply the framework's store guidance.
- Use focused local tests of the existing project. Check the actual engine with `godot --version` using its installed executable name. A trusted project's `godot --headless --path <project> --import` can update import caches and run project tooling. Use only in an authorized development workspace. Build the existing .NET solution when applicable. Run the project's real focused scene or logic tests. Import and launch alone do not prove tests passed.
- Record engine version, renderer, target, input, locale, changed scenes and resources, map coverage, commands, observed results and untested devices. Inspect visual blends, layout and input on a real display. Keep export, signing, submission and GitHub actions under their own authorization.
