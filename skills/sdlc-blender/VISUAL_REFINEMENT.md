# From mockup to reviewed game asset

Use this procedure automatically for reference modeling, character creation, visual matching, pose tests and subsequent corrections. Enter at the relevant stage for an existing asset. For a review, inspect supplied or existing evidence only. For a plan, describe the proposed views and checks. Keep source files, captures and feedback local unless sharing is explicitly authorized.

## 1. Reference to model

- Inventory supplied mockups, drawings, screenshots, concept sheets, scans and pose snapshots. For screenshots separate the subject from overlays, camera effects and perspective distortion. Match the reference camera before adjusting proportions. Record each source, usage rights, crop, orientation, scale cues, subject, costume, pose, expression and view. Separate references for shape, surface, pose and style. Label hidden or guessed details. Never describe an inferred back view as observed.
- Split a turnaround into distinct views without stretching. Pick a primary view for each feature. Compare common landmarks across front, profile, back and top. Align floor, centerline and a known length. If views disagree, record the contradiction and resolve only the disputed decision before fitting it. Hold a genuinely different view aside for validation when available.
- In Blender use a separate, non-rendering reference collection. Use image empties in aligned orthographic views for dimensioned drawings. Lock display transforms after alignment. For a perspective photo, match horizon, focal length or field of view, camera distance, framing and pose from several distributed landmarks. A shorter projected limb may reflect foreshortening. Check alignment before changing geometry.
- For a pose photo identify pelvis, shoulders, head direction, elbows, knees, hand grips and planted feet. Mark occluded landmarks unknown. Capture the reference pose separately from the neutral bind pose. Work from the declared scale or record relative dimensions. Avoid inventing physical dimensions from one photo.

## 2. Modeling and sculpting

1. Start from the existing editable source or approved base. Block out the major masses at game scale. For characters establish cranium, rib cage, pelvis and limb lengths. For hard surfaces establish axes, footprint, cutouts and moving parts. Keep symmetry editable until asymmetric features are intentional.
2. Compare a flat silhouette in each aligned view before adding detail. Adjust the largest proportional mismatch first. Inspect the three-quarter view and negative spaces around limbs or handles. Preserve the same world scale and camera.
3. Sculpt secondary planes, landmarks and folds. Check eyelids, jaw, mouth corners and profile with a neutral expression. Distinguish expression and gaze from facial structure. Preserve recognizable shapes at gameplay distance.
4. Retopologize the runtime mesh with edge flow around joints and facial openings. Check shading, normals, duplicate geometry, clipping and the target budget. Test a provisional shoulder, elbow or knee bend before final UVs. Preserve sculpt detail in the bake source. Record topology changes that invalidate weights, morphs or bakes.

## 3. Rigging and posing

Reuse the target skeleton and sockets. Place joint centers against neutral landmarks in more than one view. Set bone roll, joint limits and bending planes. Separate animator controls from deformation bones. Use IK for pinned hands or feet and FK for arcs where appropriate. Check switching and pole placement for jumps and flips.

Bind, normalize weights and inspect influences against the target importer. Test one joint at a time, then combined motion. Fix joint pivot and topology before painting around a structural fault. Use corrective shapes only for remaining deformation needs. Keep bind pose, action, frame and rendered snapshot distinct.

Recreate supplied poses on the rig. Save named pose assets or keyed test frames in the project's existing convention. Match torso and pelvis first, then contacts, limb silhouettes, hands and expression. Verify side depth and balance. Check extreme bends, twist, volume loss, cloth penetration and contact drift. For mobile characters test the actual reduced skeleton too.

## 4. Materials and texturing

Create a material breakdown by region. Mark seams, unwrap with consistent density, inspect a checker pattern and leave mip-safe padding. Bake the approved sculpt to the runtime mesh using the target tangent basis. Inspect projection misses, seams and inverted channels. Compare unlit base color with the palette before adjusting roughness, metalness, normals and emission. Keep lighting separate from painted detail. Check under neutral lighting and one representative game light. Recheck the affected bakes after geometry or UV changes.

## 5. Repeatable snapshots

When the project authorizes asset editing and capture, use its existing local Blender tools or a reviewed project script. Scope operations to the intended asset. Save and restore the artist's active camera, frame, pose, visibility, lighting, render settings and output path, including on failure. Never run scripts embedded in a reference file. Never install a bridge automatically.

Create a capture set before correction. Choose only views that test the brief.

| Subject | Required evidence when applicable |
| --- | --- |
| Shape | Front, side, back, three-quarter and gameplay camera. Add top or bottom for relevant features. Use silhouette and neutral clay. |
| Anatomy | Neutral or bind pose, matched reference pose, close-ups of face, hands, feet and stressed joints. Add wireframe for topology questions. |
| Motion | Named action and explicit frame numbers for contact, passing, stride extremes, crouch, jump, landing or grip. Inspect adjacent frames at loops and contacts. |
| Surface | Unlit base color, shaded material and relevant maps. Include a detail crop at a fixed scale. |
| Delivery | Equivalent views of the exported asset after fresh import and the destination's gameplay view. |

Lock the camera transform, lens or orthographic scale, crop, resolution, pixel aspect, lighting, exposure, view transform and background per view. Record the pose/action, frame, object transform, visible collection, pass and tool version. Keep the subject scale fixed across rounds. For procedural variations store the seed. Make a new baseline for intentionally changed conditions.

For each named pose or action frame, evaluate the scene, set the named camera and pass, capture, then verify the output is fresh, readable and contains the intended subject. Store lossless stills under the existing review directory, for example `round-02/walk-contact/front/clay.png`. Retain originals and make a labeled contact sheet in stable order. For a moving shot compare matched frames as well as the playback. If image capture or inspection is unavailable, report the missing evidence and keep visual acceptance pending. A successful command alone is insufficient.

## 6. Iterative refinement

Use the [round record](ROUND_RECORD.md) in the existing asset review area. Link it from the current master tracker row. Keep the accepted baseline intact and retain the source revision corresponding to each image.

1. Inspect the reference, last accepted version and current candidate side by side. Use aligned overlays for contour and landmark drift. For corresponding masks, silhouette overlap is intersection area divided by union area. An empty union is invalid. For landmark error, divide pixel distance by the same recorded nonzero reference length. Use reviewed masks and matching coordinates. Do not threshold a photograph into a silhouette without checking it.
2. Reject invalid comparisons if references, cameras, crops, poses or passes differ unexpectedly. Keep shape, pose, surface and performance findings separate. A better front silhouette cannot excuse a broken side profile or an unusable rig.
3. Record a stable defect ID, affected views, severity, likely cause, correction and acceptance test. Prioritize wrong scale or camera, then major forms, deformation or contacts, surfaces and polish. Isolate one cause per pass. For example, when a bent elbow collapses, compare the neutral mesh, bone center and bend weights before altering the forearm silhouette.
4. Correct that cause in the working revision. Recapture the failed views and previously accepted views affected by the change. Compare them with both the original reference and previous accepted round. Log any regression. Never move the camera to conceal an error.
5. Accept a candidate only when it improves the intended issue and preserves required constraints. Otherwise retain the last accepted revision and diagnose the failure. Continue automatically while evidence improves and the authorized scope allows it. Follow any agreed round limit. If two successive corrective attempts show no measurable or visible progress, pause that defect, report the blocker and specify what evidence or decision could resolve it.
6. Stop when all applicable acceptance criteria pass or record outstanding defects, missing evidence, conflicting references or a reached limit. Only a human can grant requested artistic sign-off. Preserve decisions across sessions without carrying permissions forward.

## 7. Game delivery

For a request to show existing poses, use the saved views linked from the model map and report missing views without modifying assets. For authorized delivery, run the [asset checks](ASSET_CHECKS.md) for the actual target. Inspect a fresh import of the exported file. Confirm dimensions, axes, sockets, skinning, animation names, root motion, material bindings, collision and LODs. Compare representative poses after reimport. For Godot reconcile AnimationTree parameters and scene overrides with the imported clip names. Record which checks were measured, visually inspected or left unresolved. Keep localized labels in the game. Deliver the editable source, authorized outputs and review record together.
