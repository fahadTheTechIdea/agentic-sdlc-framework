# Blender asset checks

Use only the rows that change a decision. Put evidence in the project's existing tracker or asset record. Keep the original .blend, imported scene and derived files distinct. A review may end with findings and no writes.

| Work | Inspect before editing | Acceptance check |
| --- | --- | --- |
| Prop or weapon | Gameplay size, grip or hinge, attachment transform, reference views | Equip or rotate at the actual pivot. Compare silhouette, collision, dimensions and orientation after reimport. |
| Modular environment | Grid unit, footprint, tile boundaries, material reuse and pivot | Snap two pieces, rotate a corner and test a doorway at player scale. Check light leaks, seams, collision and LOD transitions. |
| Geometry Nodes | Shared node group users, exposed socket names and units, seeds, instance transforms | Vary a seed and dimensions on two instances. Check reproducibility and isolation. Realize instances only on an export branch if required by the importer. Compare material slots and mesh cost. |
| UVs and PBR | Seams, intended overlaps, lightmaps, texel density, tangent space, image paths and colorspace | Inspect bakes with representative lights and mip levels. Check cage misses, normal seams and packed channel wiring. Confirm the receiver supports each material extension. |
| Character | Bind pose, deform hierarchy, controls, skinning limits, face shapes, joint axes | Pose shoulders, hands, knees and face at extremes. Check twist, clipping, sliding, shape keys and exported bone names. |
| Animation | Named actions, slots, frame ranges, sample rate, constraints and loop intent | Compare exported clip list, duration, start and end contacts. Check the in-place or root-motion convention. Verify movement runs once. |
| Physics and effects | Static or dynamic body, collision layer, convex hull requirements, simulation cache ownership | Use simple bodies where possible. Check blockers, penetration and trigger bounds. For cloth or rigid simulations decide what runs in the engine and what is baked. Verify the receiver can play the chosen representation. |
| Sprite sheets | Orthographic view, camera, pixel scale, alpha, frame origin and directions | Compare first and last frame, anchoring, atlas padding, frame order, timing, transparent edges and readability at target resolution. |
| Performance | Expected simultaneous instances, screen size, device tier and frame budget | Record triangles, exported vertices after UV and normal splits, surfaces, texture memory, bones and timings. Compare with the baseline under equivalent conditions. Estimate and measured values belong in separate fields. |

## Blender to Godot handoff

Confirm which side can change. For Blender-only work, use the Godot scene as a reference and leave its settings untouched. For a joint handoff, record the source revision, export preset, destination path and consuming scene. Reuse the existing export path. Compare a neutral pose and one motion extreme before and after the second import. If a checkpoint fails, identify the first differing stage before changing the next one.

- **Godot 4.7.** Prefer an explicit GLB when other workstations should not need Blender. Direct .blend import invokes Blender. Preserve .import settings, keep gameplay scripts and overrides in the owning scene, and verify a second import. For enabled [name suffixes](https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html), distinguish a separate convex collision helper such as Door-convcolonly from a visible mesh. Match clip names to AnimationTree state bindings. See [supported formats](https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html).
- **Materials.** Compare the same UV seam and a lit surface in Blender and Godot. Check texture channels, color space, normal direction and material overrides before changing geometry. Check [glTF materials](https://docs.blender.org/manual/en/5.2/addons/scene_gltf2.html) and [bake settings](https://docs.blender.org/manual/en/latest/render/cycles/baking.html) where applicable. Use the project's local validator when available. Format validity alone cannot establish runtime appearance.

For a texture mismatch, compare the Blender material input, exported image channels and Godot texture import settings. Check a known color patch, alpha edge or lit normal detail at the same scale. Correct the first mismatch and recheck shared consumers before rebaking.

For portable projects, resolve Blender `//` links against the owning saved .blend file, including linked libraries. Check missing files after moving the project root. Keep native absolute paths local to the workstation. Never copy Blender path prefixes into glTF URIs. Follow the portable path examples in the shared model map.

Distinguish the editable .blend file from its Godot .blend.import settings. Preserve the import settings on a source move and verify that the model map points to the new paths. Keep importer edits on the Godot side of the handoff. For a renamed export, record the old and new paths together so the receiver can reconcile existing import settings without duplicating the model.

For a split glTF export, include referenced buffers and image files in the handoff. Check shared dependencies against every consuming model. If a texture also has Godot import settings, record the affected materials and consumers before a move. Recheck both the exported image binding and the Godot import after the change. Check that each external URI ends in a filename. Use literal forward slashes between folders and escape spaces within names. Correct ambiguous paths in the export and inspect the regenerated manifest. Match every directory and filename exactly, including case and Unicode spelling. Resolve conflicts in the source asset links and re-export. Never duplicate a texture under another spelling to satisfy a broken link. After changing the export preset or destination, re-read the manifest and reconcile new and retired dependencies before handoff. Verify their paths and revisions from the destination workspace. Record changes in the same model entry and repeat affected import checks even when the top-level file is unchanged.

### Shape keys and blend shapes

Keep the same model ID through the handoff. Record the source object's shape key, exported morph target, imported blend shape and animation track together. Compare the neutral shape and one named expression at the same weight and pose. Check that modifying one instance leaves the other unchanged. After reimport, check track bindings and the previous accepted expression before signing off.

## Tracing an import defect

1. Reproduce with a named pose, action, frame, view and source revision. Record the intended pivot, handedness, scale, skeleton path, clip range and motion owner where applicable. Keep the test pose separate from the bind pose.
2. Compare the editable source, an independent import of the exported file and the receiving scene. Find the first point where the result diverges. If the source is wrong, repair the rig or geometry. If only the exchange file differs, inspect the exporter selection, bake, transforms and clip settings. If only the game differs, inspect import settings, binding paths and runtime ownership.
3. Change one owner at a time. Avoid compensating scale, duplicate root movement or a renamed copy of a missing clip. Repeat the failed view and a previously good one. Record source and target evidence in the same [round record](ROUND_RECORD.md). If only reviewing, keep the record inline and leave all files unchanged.

## Example acceptance record

Example only. Replace all assumptions with project evidence.

- Asset and owner — modular door, shared environment kit. Leave the source collection editable.
- Contract — hinge at left edge, project grid width, closed and open poses, one convex moving collider, localized interaction text in the engine.
- Handoff — record source revision, exporter and importer versions, destination asset ID, dependencies and license. Preserve the owning scene's interaction signal.
- Evidence — record baseline and output counts, hinge test, collider clearance and repeated import result. Mark each check passed, failed or unverified with its reason. Record actual device timings separately.
- Recovery — preserve the previous approved artifact until the replacement passes. Diagnose the failed export or binding at its source.
