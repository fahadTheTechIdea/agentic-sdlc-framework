---
name: sdlc-blender
description: Plan, create, optimize, export and review Blender game assets, including reference images, 3D mockups, pose snapshots, iterative refinement, .blend files, bpy, rigs, baking and sprites.
---

# Blender for games

On every visual task, including “fix this”, inspect the scene and evaluate all
12 rows of the [graphics technique guide](../../docs/GRAPHICS_TECHNIQUES.md).
Automatically apply each relevant supported effect during authorized creation
or repair without waiting for the user to mention it. Reuse existing settings,
verify the result and cost, and preserve explicit limits across host changes.
Recheck all twelve for scene edits even when priority hints are empty. Plans and reviews
do not authorize asset edits.
Use the authoring and export checks for this tool. Verify capability before proposing an effect.

When Godot is reference-only, use existing handoff evidence and leave import settings and scenes unchanged. During inspection-only requests, report findings inline and leave the model map and round records untouched.

For model work, consult the [shared model map](../../templates/MODEL_MAP.md) before creating or changing assets. Reuse the project catalog or initialize `docs/MODEL_MAP.md` from existing assets on the first authorized change. Reconcile affected models, exports and consumers before handoff. Report gaps without writing during read-only work.

For asset creation, reference matching, rig or texture changes and visual corrections, automatically follow [visual refinement](VISUAL_REFINEMENT.md). Keep a [round record](ROUND_RECORD.md) for each pass. Capture fixed views and test poses when authorized, inspect the images, fix the cause and repeat until the agreed checks pass or the stopping criteria apply. Treat an image as evidence only after inspecting it.

Apply all 16 [shared rules](../../core/GLOBAL_INSTRUCTIONS.md) automatically. Use the [asset checklist](ASSET_CHECKS.md) for the relevant work. Use project instructions and the existing plan, map and tracker. Preserve read-only scope. Check the owner, target and source rights first. Installation and routing require no Blender executable, remote service, plugin or art download.

1. Establish the contract. Identify the editable source and current version, affected scene and consumers, target engine/importer, units and axes, pivot, scale, camera distance, instance count, material/shader limits, collision and animation ownership. Check device budgets and identify unknowns. Record who owns changes to the shared skeleton and collection. For a new capability research comparable workflows, write the plan and review specification and SDD against the map before implementation.

2. Preserve editable originals. Inspect collections, linked data, library overrides, modifiers, external images, actions, shape keys, import settings and existing builders. Search the class and function map for bpy helpers and engine adapters. Reuse shared source assets. Keep derived outputs separate. Never run embedded or downloaded scripts on trust. Do not enable auto-execution to work around a defect. Use a permitted working copy for destructive baking and export. Fix the responsible source or importer and report errors without substitute assets or silent retries. Do not overwrite the source or make a duplicate game project.

## Choose the asset workflow

3. Select only relevant tasks. Keep gameplay rules in Domain and Logic. Resolve stable asset identifiers through Data or the existing content adapter. Keep localized text in engine resources. For markings baked into images, provide locale-specific variants and test legibility. Record source attribution and redistribution rights.

4. Static props and modular environments. Block out at gameplay scale. Agree on footprint, snap grid, pivot, sockets and orientation. Test a corner, two neighboring modules and a rotated instance. Check gaps, face orientation, shading, seams and collision. Reuse linked geometry and trim sheets where appropriate. Compare silhouette at the target distance before reducing detail. Use simplified colliders and stable LOD pivots. Validate changing detail on the receiving device.

5. Materials and bakes. Verify UV coverage, texel density, intended overlaps, padding under mipmaps and a separate lightmap channel when required. Inspect cage penetration, projection errors and seams. Preserve tangent basis and triangulation between bake and export. Treat color and data maps separately. For glTF confirm roughness in green and metallic in blue. Verify occlusion wiring separately when sharing red. Bake procedural inputs the importer cannot reproduce. Compare normal direction and alpha under representative lighting.

6. Characters and clips. Establish the shared rest pose, deform bones, bone IDs, root, sockets and scale before binding. Check unweighted vertices, normalized weights, target influence limits and extreme poses. Keep control rigs editable. Bake constrained motion into the export rig where required. Specify action slots, clips, frame rate, loop endpoints and root-motion policy. Check contact, sliding, transitions and morph targets after import. For Godot coordinate clip names with AnimationTree and give movement one owner.

7. 2D sprites from 3D. Lock camera, light, projection, pixel scale and foot anchor across frames and directions. Export consistent cell sizes, frame order, durations, transparency, padding and pivots. Verify loop and alignment on an engine sprite. Use the existing atlas convention.
## Automate and deliver

8. Automation. Reuse the project builder and installed Blender API version. Scope writes to owned collections and outputs. Avoid dependence on active selection. Restore temporary scene state and propagate failures through bounded Log, Audit and localized Notification. Run a focused repeat export when authorized and compare semantic results for duplicate objects, drift and missing inputs. Do not install Blender or start an MCP bridge for a review.

9. Delivery. Follow the destination contract. For a handoff that includes Godot work apply the [Godot skill](../sdlc-godot/SKILL.md) too. Prefer explicit GLB for portable interchange. Direct .blend import invokes Blender. Preserve importer settings and engine-owned overrides across reimport. For Blender-only work, stop at the agreed source or export. Record any pending Godot checks separately. Never silently switch formats on failure.

10. Verify in layers. Record baseline and final triangles, split vertices, surfaces, texture memory, bones and clips where relevant. Compare measured data against the project's budget. Check exported dependencies and format validity, then independently reimport, inspect in the destination scene and repeat reimport to check overrides. Distinguish structural checks, visible results and device performance. Use focused local tests. Report skipped checks with reasons. No GitHub operation, publishing or Actions without specific permission.
