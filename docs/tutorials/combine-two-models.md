# Tutorial: combine two models — #189 Hand Pallet Truck, Loaded

Goal: one new object, #189, that is the existing **#144 Hand Pallet Truck** carrying one
**#163 Palletised Carton Load**. You write the build script; Claude reviews it.

We model nothing new. Both models already exist; we **compose** them, in two places:

| Output | How it is made |
| --- | --- |
| `model.urdf` | #144's URDF + #163's body link, joined by one **fixed joint** to the forks |
| `model.blend`, renders | #144's `.blend` + #163's GLB, **parented** to the forks object |

In #188 the loads were only decoration in the render. Here the load is a real link in the URDF,
so a robot or simulator sees the truck *and* its load, and the load lifts with the forks.

---

## Step 0. The idea: attach to the moving link

A fixed joint glues a child link to a parent link. The choice of parent decides what the child follows:

- parent = `body` → the load stays put when the forks lift. **Wrong.**
- parent = `forks` → the load rides the fork joint up 0.11 m in the inspection pose. **Right.**

Same in Blender: parent the imported load to the `forks` object, not the body.

## Step 1. Read the two models (already measured for you)

From `144-hand_pallet_truck/model.urdf` and its `.blend`:

| Fact | Value |
| --- | --- |
| Fork joint | `hand_pallet_truck_forks_joint`, prismatic +Z, 0..0.115, origin 0 0 0 |
| Fork top, lowered | `fork_surface` frame at (0, 0.155, 0.085) in the forks link |
| Forks run along | Y: from −0.515 (heel) to 0.716 (tips), 540 mm wide |
| Visual mesh rotation | `rpy="0 0 0"` (its GLBs are stored Z-up) |

From `163-palletised_carton_load/model.urdf`:

| Fact | Value |
| --- | --- |
| Origin | floor level, centre of the footprint |
| Footprint | 0.8 (X) × 1.2 (Y), 1.043 high, 121 kg |
| Fork opening under the top deck | 100 mm high (Euro pallet, see #186) |
| Visual mesh rotation | `rpy="1.5707963 0 0"` (its GLB is stored Y-up) |

**Pitfall:** the two models store their GLBs differently. Keep each link's own `<visual><origin rpy>`
exactly as it is in its source URDF. Do not "fix" one to match the other.

## Step 2. Work out where the load sits (the one number that matters)

Write the load's origin in the **forks link frame**: `LOAD_XYZ = (x, y, z)`.

- **x = 0**: centred on the truck.
- **y = 0.155**: centred on `fork_surface`. Check: the pallet runs from 0.155 − 0.6 = −0.445 to 0.755.
  The fork tips (0.716) stop 39 mm short of the far edge, and the heel (−0.515) stays 70 mm behind it. Both good.
- **z**: the forks lift the pallet by its **top deck**, whose underside is 100 mm above the pallet's origin.
  Lowered forks are at 85 mm, so they sit 15 mm *below* the deck: the pallet still stands on the floor.
  - `z = 0.085 − 0.100 = −0.015` would be "fork touching deck", but at rest it sinks the pallet 15 mm into the floor.
  - **Use `z = 0`**: at rest the pallet stands exactly on the floor. The only error is that it starts rising
    15 mm early; at the inspection pose it is lifted 0.11 m. Write that simplification in the README.

No rotation is needed: #163's 800 mm side already faces −Y, so the forks enter the 800 mm side
along the 1200 mm length, which is how a pallet truck enters a Euro pallet.

## Step 3. The folder and names

```
scripts/build_hand_pallet_truck_loaded.py                  the build script
objects/articulated/material-handling/189-hand_pallet_truck_loaded/   what it writes
```

The script lives in `scripts/`, like every build script in the repo, and `HERE` points at the
object folder it writes into.

PROMPT.md wants every name to start with the new slug `hand_pallet_truck_loaded`:

- #144 names: replace `hand_pallet_truck_` with `hand_pallet_truck_loaded_`
  (`..._forks`, `..._forks_joint`, `..._handle_grip` …).
- #163 names: replace `palletised_carton_load_` with `hand_pallet_truck_loaded_load_`
  (`..._load_body`, `..._load_load_top_surface` …). The prefix `load_` keeps them apart from the truck's `body`.
- GLB files get the same new names, and every mesh path must point inside the new folder.

## Step 4. The script skeleton (fill in the TODOs)

```python
"""Build #189 Hand Pallet Truck, Loaded: #144 carrying one #163, headless.

Run from the repository root:  python scripts/build_hand_pallet_truck_loaded.py
"""
import re
import shutil
import sys
from pathlib import Path

import bpy

HERE = (Path(__file__).resolve().parent.parent / "objects" / "articulated" / "material-handling"
        / "189-hand_pallet_truck_loaded")    # the object folder this script writes into
TRUCK = HERE.parent / "144-hand_pallet_truck"
LOAD = HERE.parent / "163-palletised_carton_load"
SLUG = "hand_pallet_truck_loaded"
TRUCK_OLD, LOAD_OLD = "hand_pallet_truck_", "palletised_carton_load_"
LOAD_NEW = f"{SLUG}_load_"

LOAD_XYZ = (0.0, 0.155, 0.0)       # Step 2: load origin in the forks link frame


def copy_assets():
    """Copy every GLB of both models into ./assets under its new name."""
    (HERE / "assets").mkdir(exist_ok=True)
    # TODO: for each glb in TRUCK / "assets": copy to assets/<name with TRUCK_OLD -> f"{SLUG}_">
    # TODO: the same for LOAD / "assets" with LOAD_OLD -> LOAD_NEW
    #       (hint: shutil.copy(src, HERE / "assets" / src.name.replace(old, new)))


def write_urdf():
    truck = (TRUCK / "model.urdf").read_text()
    load = (LOAD / "model.urdf").read_text()
    # Rename. Careful with the order: replace the robot name too.
    truck = truck.replace(TRUCK_OLD, f"{SLUG}_").replace('robot name="hand_pallet_truck"', f'robot name="{SLUG}"')
    load = load.replace(LOAD_OLD, LOAD_NEW)
    # Take everything between <robot ...> and </robot> from the load: its links and frame joints.
    load_inner = re.search(r"<robot[^>]*>(.*)</robot>", load, re.S).group(1)
    # TODO: write the fixed joint that glues the load to the FORKS link:
    #   name   f"{SLUG}_load_joint"
    #   parent f"{SLUG}_forks"      child f"{LOAD_NEW}body"
    #   origin xyz = LOAD_XYZ, rpy = "0 0 0"
    attach = ""
    # TODO: insert load_inner + attach just before "</robot>" of the truck text
    (HERE / "model.urdf").write_text(truck)


def build_blend():
    bpy.ops.wm.open_mainfile(filepath=str(TRUCK / "model.blend"))   # keeps camera, lights, animation
    for o in bpy.data.objects:                                       # rename to the new slug
        if o.name.startswith(TRUCK_OLD):
            o.name = f"{SLUG}_" + o.name[len(TRUCK_OLD):]
    forks = bpy.data.objects[f"{SLUG}_forks"]

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(LOAD / "assets" / "palletised_carton_load_body.glb"))
    imported = [o for o in bpy.data.objects if o not in before]
    anchor = bpy.data.objects.new(f"{LOAD_NEW}body", None)            # the load link, as an empty
    bpy.context.scene.collection.objects.link(anchor)
    for o in imported:
        if o.parent is None:
            o.parent = anchor
    # TODO: parent the anchor to the forks and put it at LOAD_XYZ (2 lines)
    # TODO: render rest (frame 1) and open (frame 60) to renders/*.webp with the scene camera
    #       (scene.frame_set, scene.render.filepath, bpy.ops.render.render(write_still=True));
    #       skip it when "--no-render" in sys.argv
    bpy.context.scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "model.blend"), compress=True)


if __name__ == "__main__":
    copy_assets()
    write_urdf()
    build_blend()
```

Why we parent to the **forks object**: it carries the fork joint's keyframes (0 at frame 1, 0.11 at
frame 60), so the load inherits the lift without any new animation.

## Step 5. Build and check

```bash
source .venv/bin/activate
python scripts/build_hand_pallet_truck_loaded.py --no-render
python -c "import yourdfpy; u = yourdfpy.URDF.load('model.urdf'); print(len(u.link_map), 'links,', len(u.actuated_joints), 'moving joints')"
```

Expect **17 links and 7 moving joints**: #144's 12 links and 7 joints, plus #163's 5 links
(load body + 4 frames). The fixed joint adds a link, not a moving joint.

Then in Blender (`blender model.blend`): scrub to frame 60 and check that the load rises with the forks
and that the fork tips do not poke out of the far side of the pallet.

Common mistakes:

| You see | Cause |
| --- | --- |
| Load stays on the floor at frame 60 | parented to the body instead of the forks |
| Load lies on its side in a URDF viewer | changed #163's visual `rpy` |
| Load hovers 1 m up or sits at the handle | `LOAD_XYZ` in the wrong frame, or forgot y = 0.155 |
| `yourdfpy` error "link not found" | parent/child names not renamed the same way as the links |
| Mesh not found | GLB copied under the old name |
| Top of the load cut off in the render | #144's camera framed a shorter object: move it back (e.g. `cam.location *= 1.25`) |

## Step 6. Hand over

Commit the folder and tell Claude "review the loaded truck". Claude then checks it against
PROMPT.md section 8 and writes README, NOTICE and the catalogue entry. Facts for those:

- It is a **variant of #144**, not a duplicate: same mechanisms, but the width grows from 0.54 to 0.8 m (+48 %, over the 15 % rule).
- Size about 0.80 × 1.42 × 1.23 m, 7 moving joints, frames: 4 from #144 + 4 from #163.
- Mass grows by the load's 121 kg; the README should say the forks' joint effort is not a load rating.
- #163's pallet collision is one solid box, so the forks are inside it. Simulators skip collisions between
  links joined by a joint, so this works, but say it in the README.
