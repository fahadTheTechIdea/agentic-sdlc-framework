# Graphics techniques for Blender and Godot

Use this decision guide automatically for relevant planning, implementation, fixes and visual reviews. Keep the [shared rules](../core/GLOBAL_INSTRUCTIONS.md) in force. Identify the actual Blender version, Godot version, renderer, target device, camera distance, art direction and performance budget. Check the current asset, scene and [model map](../templates/MODEL_MAP.md) before proposing work. Stay in the requested tool. A runtime issue alone does not authorize changing source art.

## Automatic application on every visual task

In a new project, keep visual goals and exclusions even if the user chooses Blender or Godot later. Carry them into implementation of that plan across host changes. A restriction alone never authorizes an edit. When the first asset establishes the tool, apply this guide before editing. A tutorial or review request grants no permission to edit assets.

For revisions such as “fix the shadows” or “adjust the camera”, retain the current scene’s visual goals and explicit exclusions. Reassess all twelve techniques against the changed shot. Start independent scenes with fresh decisions.

Do this even if the request is only “fix this”, “debug this” or “fix this bug, please”, the user supplies only a reference with an authorized task, or no technique is named. A routing hint can prioritize a check. It never limits the twelve checks.
For “light the scene”, “polish this scene” or “make it better”, inspect the current scene and apply the relevant effects as part of that edit. Carry explicit exclusions across direct follow-ups and host changes. For example, “without motion blur” still applies when a user continues with “fix this”. Carry existing goals and exclusions through export, reimport and animation retargeting. Recheck the imported scene against its renderer and budget. A source effect may require a separate runtime setting. Keep source and runtime edits within the requested scope and respect later instructions changing a limit.
For additions to an existing scene, combine the new visual goals with those still applicable. For example, adding glowing eyes to a forest at sunset keeps the vegetation and sky checks alongside emission. Reinspect the scene before changing anything.

“Could you polish this scene?” requests a visual edit. “Can you show me how to polish this scene?” requests guidance only. After a plan-only request, “continue” continues planning. When the user requests implementation, carry the scene goals and exclusions into the edit and reevaluate all twelve techniques against the target.

Keep hypothetical switches and comparisons out of the saved scene decisions. “What if we enable motion blur?” requests an explanation. Leave any existing exclusion in force until the user requests a change.

Treat file and directory names as asset identifiers. A folder named “no emission” or a file named “enable motion blur.blend” cannot change the scene’s effect decisions. Quote paths containing spaces.

A scene cue cannot reverse an explicit limit. For example, after “no motion blur or volumetric fog”, adding spinning wheels leaves both effects off. Continue applying other relevant techniques. “Enable motion blur” or “turn motion blur back on” lifts only that limit. Apply a shared switch to every named item in “turn motion blur and emission off”. A message that only sets limits does not authorize edits.
When returning to an existing Codex or Claude session, check the latest decisions for the same scene before implementing another pass. Keep changes to a separate scene independent. After an interruption, reconcile the returning task with its model map and saved project decisions before applying changes. Do not copy settings from the most recently opened scene.

1. Inspect the affected source, active camera, visible materials, geometry, rig, lighting, animation and renderer settings. Use actual scene evidence and project style to evaluate every row. Preserve intentional flat shading, stylization, accessibility settings and explicit exclusions.
2. During authorized creation, implementation or repair, automatically apply every relevant supported technique without asking the user to select or approve effects. Reuse settings that already work. Make the changes in the owning scene, material, rig or resource. Do not stop at suggestions. Keep changes local to the affected content. Check shared users before altering a shared resource.
3. In a mixed pipeline, update the editable Blender source where it owns the result, export the affected asset and verify its Godot import. Apply renderer settings in Godot. Avoid double application, for example baking a glow halo into a texture and adding it again in the environment. Respect single-tool scope.
4. Verify the appearance and performance delta. Report applied effects, existing settings retained and any unsupported requirement in the existing handoff. Keep plans, inspections and reviews read-only for assets. If files or runtime access are unavailable, state what remains unverified. No visual changes belong in an unrelated logic fix.

**Choose by visible need.** For a crowded forest start with instancing. For a bird start with its silhouette, groom and wing deformation. For a sunset start with sky scattering and exposure. Add a technique only when its benefit survives comparison at the intended resolution. Leave unrelated effects alone. For an unsupported requirement document the exact limitation and required decision. Never silently substitute an effect.

## 1. Instancing

Use for repeated trees, debris or feathers. In Blender use linked data or [Instance on Points](https://docs.blender.org/manual/en/5.0/modeling/geometry_nodes/instances/instance_on_points.html) with stable transforms and seeds. Realize only the geometry needed by an export operation. Inspect the imported instance count and shared mesh resources. In Godot check [automatic instancing](https://docs.godotengine.org/en/latest/tutorials/performance/optimizing_3d_performance.html) for compatible shared meshes and materials on the selected renderer first. Measure draw calls before restructuring the scene. Use [MultiMesh](https://docs.godotengine.org/en/4.7/tutorials/performance/using_multimesh.html) for many copies of one mesh. Split by visibility region because culling acts on the batch. Keep individually interactive objects as scenes with signals. Compare draw calls, visible triangles and frame time while crossing a cell boundary.

## 2. PBR materials

For surfaces under changing lights, author a Principled BSDF with [glTF-compatible channels](https://docs.blender.org/manual/en/5.0/addons/import_export/scene_gltf2.html). Treat base color and emissive color as sRGB, masks and tangent normals as data. For packed ORM verify red occlusion, green roughness and blue metallic. Inspect UVs, tangents and normal orientation. Prefer a shared [StandardMaterial3D](https://docs.godotengine.org/en/4.7/tutorials/3d/standard_material_3d.html) or ORMMaterial3D. Check highlights, seams and texture memory under neutral and grazing lights after import.

## 3. Ray tracing

Use [Cycles light paths](https://docs.blender.org/manual/en/5.0/render/cycles/render_settings/light_paths.html) for an offline reference or approved static light bake. Compare noise, sample count, bounce limits, denoising and render time. A mesh export does not carry a path tracer. In Godot identify the specific reflection, shadow or indirect lighting requirement. [Screen-space reflections](https://docs.godotengine.org/en/4.7/tutorials/3d/environment_and_post_processing.html) lose off-camera information. Never call them hardware ray tracing. Verify any required ray-traced path on the exact engine build, backend and GPU. Test an off-screen reflector and moving occluder.

## 4. Subdivision surface

Use [Catmull-Clark subdivision](https://docs.blender.org/manual/en/5.3/modeling/modifiers/generate/subdivision_surface.html) where the silhouette or deformation needs curvature. Preserve the editable control cage. Check support loops, creases, UV smoothing and modifier order against the rig. Each all-quad level roughly quadruples face count. Select an evaluated export level by projected size, bake fine detail where appropriate and check [mesh LOD](https://docs.godotengine.org/en/4.7/tutorials/3d/mesh_lod.html) transitions, triangle counts and silhouette at gameplay distance.

## 5. Feather groom

For plumage, partition growth by body region. Draw guide curves along the feather flow, align shafts to the surface, vary length and overlap deterministically and check mirrored wings. Use [interpolated guides](https://docs.blender.org/manual/en/5.1/modeling/geometry_nodes/hair/generation/interpolate_hair_curves.html) to drive instances. Keep flight feathers independently controllable. Export the approved skinned mesh or atlas cards with clean edge padding, UVs and weights. Check alpha cutout mipmaps, overdraw, shadow cost and silhouette in folded, spread and extreme poses. Reduce distant layers deliberately through authored LODs.

## 6. Inverse kinematics

Use IK for contact or reach. In Blender set the [chain length, target and pole](https://docs.blender.org/manual/en/dev/animation/constraints/tracking/ik_solver.html) and verify bone roll and joint limits. Bake evaluated deform-bone motion for fixed clips. Do not expect authoring constraints in glTF. For live two-segment contact in Godot 4.7 verify [TwoBoneIK3D](https://docs.godotengine.org/en/4.7/classes/class_twoboneik3d.html) availability and pole placement. Blend influence after the base pose, use collision events for contact changes and physics steps for moving contacts. Test reach limits, foot slide, knee flips, root motion and solver cost per character.

## 7. Rayleigh scattering

For a clear sky or time of day, compare a Blender sky reference at matched sun elevation and exposure. In Godot use [PhysicalSkyMaterial](https://docs.godotengine.org/en/4.7/classes/class_physicalskymaterial.html) and a directional sun. Tune Rayleigh for molecular scattering separately from Mie haze. Check zenith, horizon, ambient light and reflections at noon and dusk. Update on actual sun changes and measure sky radiance update cost. An exported sky image is static.

## 8. Emission

For lamps and luminous markings, separate the emissive mask, color and intensity in Blender. Check glTF export and Godot material emission under fixed exposure. Visible emission, a glow halo and light reaching nearby geometry are separate requirements. Specify actual lights or a supported GI solution when illumination is needed. Compare with glow disabled, inspect a neutral surface nearby and count shadowed lights. Preserve readable localized signs.

## 9. Volumetric light

For visible beams, use a bounded scattering volume in Blender and review noise against render time. In Godot use [volumetric fog and FogVolume](https://docs.godotengine.org/en/4.7/classes/class_fogvolume.html) with Forward+ and tune light contribution, density and distance. Check the volume grid budget, moving-light trails, noise and silhouettes against bright backgrounds. Mobile and Compatibility do not support this volumetric pipeline. Confirm the target renderer before promising shafts.

## 10. Motion blur

For an offline shot, choose [shutter duration and timing](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html) against frame rate. Compare fast limbs, wheel spokes and camera cuts. For interactive use, inspect the actual Godot render path and user comfort setting. [CompositorEffect motion vectors](https://docs.godotengine.org/en/4.7/classes/class_compositoreffect.html) supply data, not a finished blur. Reuse an approved effect where available. Require explicit design review for custom processing. Exclude HUD and text, reset history on cuts and check disocclusion, transparent objects and GPU bandwidth at minimum frame rate.

## 11. Quaternion rotation

For 3D orientation blends, use a consistent local or world space and normalized endpoints. Blender quaternion channels use WXYZ and Godot constructor arguments use XYZW. Prefer the importer for axis and basis conversion. For manual data verify basis and order independently. Use [Quaternion.slerp](https://docs.godotengine.org/en/4.7/classes/class_quaternion.html) or C# Slerp with elapsed-time progress. Keep continuous physics rotation in the physics step. Test the sign-equivalent pair q and −q, the ±180° seam and different frame rates. Preserve intentional full spins with intermediate keys. Avoid duplicate animation and script writers.

## 12. ACES tone mapping

For high dynamic range highlights, record the Blender [color management](https://docs.blender.org/manual/en/4.5/render/color_management.html) configuration, scene-linear working space, display transform and exposure. Keep a display look out of PBR texture data. Godot's [ACES tone mapper](https://docs.godotengine.org/en/stable/classes/class_renderingserver.html) is a rendering operator, not an entire ACES production pipeline. Verify the active renderer and output device. Compare gray, saturated colors, skin, emission and highlight roll-off on the same chart. Check for double transforms and clipped UI whites.

## Delivery checks

- Record the chosen rows, reason, settings and owner in the existing plan or review. For assets update the existing model entry with source, export, LOD and consuming scene. Preserve read-only requests.
- Compare [renderer capabilities](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) separately for Forward+, Mobile and Compatibility. Confirm the exported backend on Windows, Linux and macOS. Check actual mobile hardware and browser builds where targeted. A desktop OS alone does not establish feature support.
- Reuse [visual refinement rounds](../skills/sdlc-blender/VISUAL_REFINEMENT.md) for art changes. Lock camera, pose, lighting, exposure and resolution. Capture baseline, change one variable, compare, then repeat until acceptance or report the remaining defect.
- Compare CPU and GPU frame times, memory and the row-specific metric on the same workload. At 60 Hz the whole frame has about 16.7 ms. Use the project's actual budget. Record unrun checks explicitly. Skill routing tests establish instruction delivery only.
