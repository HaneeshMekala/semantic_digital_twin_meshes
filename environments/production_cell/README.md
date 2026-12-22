# Production Cell

A small storage-and-work cell: a pallet rack against the back wall, a workbench against the right wall,
and a loaded hand pallet truck in the aisle in front of the rack. The front is open, like a stage.

Original concept model. Principal author and design direction: Haneesh Mekala.

| Rest | Open |
| --- | --- |
| <img src="renders/rest.webp" width="360"> | <img src="renders/open.webp" width="360"> |

## One room, two scenes

| File | Contents |
| --- | --- |
| `environment.urdf` | room (floor + back, left and right walls) with the fixed furniture: #188 rack, #187 workbench |
| `hand_pallet_truck_loaded.urdf` | #189, a movable object spawned by the scenes |
| `palletised_carton_load.urdf` | #163, spawned nine times on the rack's pallet positions in the open scene |
| `scene_rest.json` + `trajectory_rest.json` | every joint at 0, rack empty, truck forks lowered |
| `scene_open.json` + `trajectory_open.json` | every joint at its inspection value, rack full |
| `model.blend` | the assembled room; timeline: frame 1 rest, 60 open, 120 rest |

A URDF cannot hold a pose, so the two environments share all geometry. They differ only in the
starting joint values (each `trajectory_*.json`, first frame) and in the spawned objects.
Give every spawned object its own URDF parser prefix; the scenes list one per object.

| Joint | Rest | Open |
| --- | --- | --- |
| `workbench_drawers_cupboard_drawer_1_joint`, `_drawer_2_joint` | 0 | 0.2991 |
| `workbench_drawers_cupboard_door_joint` | 0 | 1.40 |
| `hand_pallet_truck_loaded_forks_joint` | 0 | 0.11 |
| `hand_pallet_truck_loaded_drawbar_joint` | 0 | 1.0 |
| `hand_pallet_truck_loaded_release_lever_joint` | 0 | 0.45 |
| four wheel and roller joints (continuous) | 0 | 0 |

## Layout

Coordinates are metres, Z up, open front toward negative Y. Origin at floor level, centre of the room.

| Item | Value |
| --- | --- |
| Room, inside | 6.0 x 5.0 m, walls 4.5 m high, 200 mm thick |
| Rack #188 | centre (-1.4, 1.85), back 100 mm from the back wall |
| Workbench #187 | centre (2.525, 0.9), turned -90° so its back is against the right wall |
| Pallet truck #189 | at (-1.4, 0.245), forks toward rack position 1b, pallet 300 mm short of the rack |
| Aisle in front of the rack | 3.80 m; must be at least 2.2 m (see below) |
| Floor markings | rack front line and workbench working zone, 50 mm wide |

Why these numbers:

- **Aisle.** Published hand pallet truck datasheets give a working aisle width (Ast) of
  1.73–2.17 m for an 800 x 1200 mm pallet carried lengthways. The build script asserts at least
  2.2 m in front of the rack; this room gives 3.80 m, room to turn the truck and park it.
- **Wall height.** The top rack load stands on the 3.1 m beam and is 1.04 m tall, so the walls
  (4.5 m) clear it by 0.36 m.
- **Room size** is our choice: the rack (2.85 m) and the workbench zone side by side, with
  the aisle above. It is a cell, not a whole hall; the reference guide still asks for a real hall size.

## Rebuild

`build_production_cell.py` reads the three objects from `objects/articulated/` (their URDFs,
GLBs and `.blend` files) and writes every file here. Rebuild an object first, then this script.

The URDFs supply geometry, articulation and frames. They do not model the floor's load rating,
lighting, doors, fire escape routes, the rack's floor anchors or any traffic rules.
