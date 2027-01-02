# Project model map

Use one reference for all models in this project. Reuse the existing catalog if it serves this purpose. Otherwise create `docs/MODEL_MAP.md` on the first authorized model task. Keep the installed template unchanged. During read-only work, report missing entries without writing files.

## Coverage

- Project and asset roots — <project-relative locations, including shared libraries>
- Last inventory — <revision, date, inspected roots and exclusions>
- Gaps — <unavailable library, uninspected binary, unresolved consumer or none>

Inventory existing models before adding one. Check source libraries, exports, Godot scenes, mesh resources, procedural generators and runtime loaders. Include models used only in Blender or only in Godot. Exclude import caches, backups and generated previews. Record uninspected containers as gaps until their individual models are identified. Never infer complete coverage from filenames alone.

## Portable paths

Record exact spelling and the root for each path. For example, if project.godot is at the repository root and hero.blend and hero.gltf are both in models/, the same image has these references.

| Context | Path |
| --- | --- |
| Repository inventory | `models/textures/skin 1.png` |
| Blender relative to the saved blend file | `//textures/skin 1.png` |
| glTF URI relative to the manifest | `textures/skin%201.png` |
| Godot resource relative to project.godot | `res://models/textures/skin 1.png` |

Use forward slashes in shared paths. Keep drive letters, network shares, home directories and machine-specific mount points out of the map. For external libraries record a logical root and the relative location. Check exact case, Unicode spelling and Windows-compatible components before transfer. Test the destination checkout and export paths for length limits on each target.

## Model index

Keep one short row per independently reusable model. Use a stable project ID and link the ID to its details below. Search IDs, names, aliases, source objects, variants and intended uses before creating a model. Reuse matching entries.

| Model ID | Name and purpose | Editable source or generator | Export or Godot resource | Consumers | State |
| --- | --- | --- | --- | --- | --- |
| [<id>](#model-id) | <name and one-line description> | <path and object, collection or generator> | <path or direct import> | <scene or library uses> | <draft, in review, accepted or blocked> |

## Model ID

Repeat this section per model using its actual ID as the heading. Replace placeholders and omit inapplicable fields. Give separate reusable objects in one file distinct IDs. Keep instances, LODs and exports under the same ID. Link a separately maintained variant to its parent.

- Identity and ownership — <aliases, parent ID, owner, provenance, license and reference images>
- Blender — <source revision, collection or object, linked dependencies and catalog>
- Geometry — <units, axes, pivot, bounds, LODs, collision and budgets>
- Appearance — <UVs, material slots, texture source paths, channel roles, import settings and shared material IDs>
- Motion — <rig, rest pose, sockets, actions, clips, root-motion owner and shape key → morph target → blend shape bindings>
- Delivery — <export paths, external buffers and images, preset, source revision and Godot .import settings>
- Godot — <resource path, observed UID, consuming scenes, node paths, loader keys and overrides>
- Review — <accepted revision, candidate, pose snapshots, round records, verification and open defects>

## Maintenance

Update affected rows and details in the same change as creation, revision, export, reimport, rename, move or removal. Keep the ID through path changes. A Blender catalog UUID identifies a group. A Godot UID identifies a resource. Neither replaces the project model ID.

For a usage question, keep the lookup read-only. If several models match a name, list their IDs and source paths before choosing one. Resolve the ID and aliases, check scene references, inherited instances and runtime loading keys, and report the verified paths inline. Distinguish an uninspected consumer from a confirmed unused model. During a rename or move, search old and new paths and verify dependent scenes and loading keys before clearing stale references.

Check unique IDs, matching index links, exact path spelling across source, export and import, source-to-export revisions and all known consumers. Mark stale exports and pending verification explicitly. Preserve the last accepted revision until its replacement passes review. Remove obsolete rows and sections after checking references. Flag dangling uses for repair. Link the map from the existing master tracker and link review evidence by model ID.
