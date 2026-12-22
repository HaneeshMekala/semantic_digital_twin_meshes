"""Build the production cell environment: a room with #188, #187 and #189, headless.

Run from this folder, with the project environment active (see scripts/setup_env.sh):
    python build_production_cell.py            (add --no-render to skip the renders)

One room, two scenes:
  environment.urdf     the room + fixed furniture: #188 pallet rack, #187 workbench
  hand_pallet_truck_loaded.urdf, palletised_carton_load.urdf
                       movable objects, spawned by the scenes (as in aicor_medical_lab)
  scene_rest.json      every joint at 0, empty rack, truck forks lowered
  scene_open.json      every joint at its inspection value, nine #163 loads in the rack
  model.blend          the assembled room; timeline 1 rest / 60 open / 120 rest
  renders/rest.webp, renders/open.webp

The objects are not copied by hand: their URDFs, GLBs and .blend files are read from
objects/articulated/, so rebuilding them and then this script keeps everything in step.

Frame: metres, Z up, open front toward -Y. Origin at floor level, centre of the room.
"""
import json
import math
import re
import shutil
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
OBJ = HERE.parents[1] / "objects" / "articulated"
SLUG = "production_cell"

RACK = OBJ / "storage-shelving" / "188-pallet_rack_bay_three_levels"
BENCH = OBJ / "tables-desks" / "187-workbench_drawers_cupboard"
TRUCK = OBJ / "material-handling" / "189-hand_pallet_truck_loaded"
LOAD = OBJ / "material-handling" / "163-palletised_carton_load"

# =========================================================================================
# 1. Room and layout (metres)
# Aisle: published working-aisle widths (Ast) of hand pallet trucks for an 800 x 1200 pallet
# carried lengthways are 1.73-2.17 m (see NOTICE.md); the aisle in front of the rack must be
# at least AISLE_MIN = 2.2 m. Everything else is our choice and stated in the README.
# =========================================================================================
ROOM_W, ROOM_D = 6.0, 5.0            # inner floor, X x Y
WALL_H, WALL_T = 4.5, 0.2            # clears the top rack load (3.1 m beam + 1.04 m load = 4.14 m)
WALL_GAP = 0.10                      # furniture to wall
AISLE_MIN = 2.2

RACK_W, RACK_D = 2.85, 1.10
BENCH_W, BENCH_D = 1.50, 0.75

# Placements: (x, y, yaw) in the room frame. Yaw is about +Z.
RACK_POSE = (-ROOM_W / 2 + WALL_GAP + RACK_W / 2 + 0.075, ROOM_D / 2 - WALL_GAP - RACK_D / 2, 0.0)
# Workbench with its back to the right wall: yaw -90 deg turns its back (+Y) to +X.
BENCH_POSE = (ROOM_W / 2 - WALL_GAP - BENCH_D / 2, 0.90, -math.pi / 2)
RACK_FRONT_Y = RACK_POSE[1] - RACK_D / 2
# Truck in the aisle, forks (+Y) towards rack position 1b, pallet 0.3 m short of the rack.
TRUCK_POSE = (RACK_POSE[0], RACK_FRONT_Y - 0.30 - 0.755, 0.0)
assert RACK_FRONT_Y - (-ROOM_D / 2) >= AISLE_MIN

# Inspection values, as in each object's README (signed as stored in its URDF).
OPEN = {
    "workbench_drawers_cupboard_drawer_1_joint": 0.2991,
    "workbench_drawers_cupboard_drawer_2_joint": 0.2991,
    "workbench_drawers_cupboard_door_joint": 1.40,
    "hand_pallet_truck_loaded_forks_joint": 0.11,
    "hand_pallet_truck_loaded_drawbar_joint": 1.0,
    "hand_pallet_truck_loaded_release_lever_joint": 0.45,
    "hand_pallet_truck_loaded_left_steer_wheel_joint": 0.0,
    "hand_pallet_truck_loaded_right_steer_wheel_joint": 0.0,
    "hand_pallet_truck_loaded_left_load_roller_joint": 0.0,
    "hand_pallet_truck_loaded_right_load_roller_joint": 0.0,
}
BENCH_JOINTS = [j for j in OPEN if j.startswith("workbench")]

PALETTE = {
    "concrete": ((0.16, 0.16, 0.155, 1.0), 0.85),
    "wall": ((0.40, 0.40, 0.39, 1.0), 0.90),
    "accent": ((0.302, 0.086, 0.043, 1.0), 0.42),   # floor markings, collection accent
}


def room_boxes():
    """(centre, size, material) in the room frame. Floor top at z = 0; walls outside the floor."""
    hw, hd = ROOM_W / 2, ROOM_D / 2
    b = [((0, 0, -0.05), (ROOM_W + 2 * WALL_T, ROOM_D, 0.10), "concrete"),
         ((0, hd + WALL_T / 2, WALL_H / 2), (ROOM_W + 2 * WALL_T, WALL_T, WALL_H), "wall"),
         ((-hw - WALL_T / 2, 0, WALL_H / 2), (WALL_T, ROOM_D, WALL_H), "wall"),
         ((hw + WALL_T / 2, 0, WALL_H / 2), (WALL_T, ROOM_D, WALL_H), "wall")]
    # Floor markings, 50 mm wide: the rack's front line and the workbench's working zone edge.
    b.append(((RACK_POSE[0], RACK_FRONT_Y - 0.10, 0.001), (RACK_W + 0.2, 0.05, 0.002), "accent"))
    bench_front_x = BENCH_POSE[0] - BENCH_D / 2
    b.append(((bench_front_x - 1.0, BENCH_POSE[1], 0.001), (0.05, BENCH_W + 0.4, 0.002), "accent"))
    return b


# =========================================================================================
# 2. URDFs and assets
# =========================================================================================
def f3(v):
    return " ".join(f"{round(x, 6) + 0.0:g}" for x in v)


def inner(urdf_path):
    text = urdf_path.read_text(encoding="utf-8")
    return re.search(r"<robot[^>]*>(.*)</robot>", text, re.S).group(1).strip("\n")


def copy_assets():
    (HERE / "assets").mkdir(exist_ok=True)
    for folder in (RACK, BENCH, TRUCK, LOAD):
        for glb in folder.glob("assets/*.glb"):
            shutil.copy(glb, HERE / "assets" / glb.name)
    shutil.copy(TRUCK / "model.urdf", HERE / "hand_pallet_truck_loaded.urdf")
    shutil.copy(LOAD / "model.urdf", HERE / "palletised_carton_load.urdf")


def mount(child, pose):
    x, y, yaw = pose
    return (f'  <joint name="{child}_mount" type="fixed">\n'
            f'    <parent link="{SLUG}_root"/><child link="{child}"/>\n'
            f'    <origin xyz="{f3((x, y, 0))}" rpy="0 0 {round(yaw, 7):g}"/>\n  </joint>')


def write_environment_urdf():
    room = [f'  <link name="{SLUG}_root"/>', f'  <link name="{SLUG}_room">',
            f'    <visual><origin xyz="0 0 0" rpy="1.5707963 0 0"/>'
            f'<geometry><mesh filename="assets/{SLUG}_room.glb"/></geometry></visual>']
    for c, s, _m in room_boxes()[:4]:                       # markings have no collision
        room.append(f'    <collision><origin xyz="{f3(c)}" rpy="0 0 0"/>'
                    f'<geometry><box size="{f3(s)}"/></geometry></collision>')
    room += ["  </link>", mount(f"{SLUG}_room", (0, 0, 0))]
    out = ['<?xml version="1.0"?>', f'<robot name="{SLUG}">', *room,
           "  <!-- #188 Pallet Rack Bay, Three Levels -->", inner(RACK / "model.urdf"),
           mount("pallet_rack_bay_three_levels_body", RACK_POSE),
           "  <!-- #187 Workbench with Drawers and Cupboard -->", inner(BENCH / "model.urdf"),
           mount("workbench_drawers_cupboard_body", BENCH_POSE), "</robot>"]
    (HERE / "environment.urdf").write_text("\n".join(out) + "\n", encoding="utf-8")


def rack_positions():
    """World poses of the rack's nine pallet-position frames, read from its URDF."""
    text = (RACK / "model.urdf").read_text(encoding="utf-8")
    found = re.findall(r'<child link="(pallet_rack_bay_three_levels_pallet_position_\w+)"/>'
                       r'<origin xyz="([^"]+)"', text)
    x0, y0, _ = RACK_POSE
    return [(name.rsplit("_", 1)[1], [x0 + float(a), y0 + float(b), float(c)])
            for name, xyz in found for a, b, c in [xyz.split()]]


def write_scenes():
    truck = {"id": "pallet_truck", "key": "hand_pallet_truck_loaded",
             "urdf": "hand_pallet_truck_loaded.urdf", "prefix": "pallet_truck_",
             "spawn": [TRUCK_POSE[0], TRUCK_POSE[1], 0, 0, 0, 0, 1]}
    loads = [{"id": f"rack_load_{pos}", "key": "palletised_carton_load",
              "urdf": "palletised_carton_load.urdf", "prefix": f"rack_load_{pos}_",
              "spawn": [round(v, 6) for v in xyz] + [0, 0, 0, 1]} for pos, xyz in rack_positions()]
    for state in ("rest", "open"):
        objects = [truck] + (loads if state == "open" else [])
        joints = {j: (v if state == "open" else 0.0) for j, v in OPEN.items()}
        trajectory = {"framesPerSecond": 1, "frames": [joints],
                      "objects": [{o["id"]: o["spawn"] for o in objects}]}
        (HERE / f"trajectory_{state}.json").write_text(json.dumps(trajectory, indent=2) + "\n")
        scene = {
            "name": f"{SLUG}_{state}",
            "environmentName": "Production Cell",
            "task": "Pallet storage and workbench · " + ("all parts open, rack loaded" if state == "open"
                                                        else "all parts at rest, rack empty"),
            "framesPerSecond": 1,
            "trajectory": f"trajectory_{state}.json",
            "camera": {"position": [1.2, -9.2, 6.8], "target": [0.3, 0.6, 1.2]},
            "models": [{"name": SLUG, "urdf": "environment.urdf", "prefix": "", "robot": False,
                        "movableJoints": BENCH_JOINTS, "preserveMaterials": True}],
            "objects": objects,
            "layout": {
                "room_inner_m": [ROOM_W, ROOM_D, WALL_H],
                "aisle_in_front_of_rack_m": round(RACK_FRONT_Y + ROOM_D / 2, 3),
                "placements": {"pallet_rack_bay_three_levels": list(RACK_POSE),
                               "workbench_drawers_cupboard": [BENCH_POSE[0], BENCH_POSE[1], round(BENCH_POSE[2], 7)],
                               "pallet_truck": list(TRUCK_POSE)},
            },
        }
        (HERE / f"scene_{state}.json").write_text(json.dumps(scene, indent=2) + "\n")


# =========================================================================================
# 3. Blender: room mesh, the three objects' own .blend files, renders
# =========================================================================================
def material(name):
    mat = bpy.data.materials.get(f"room_{name}") or bpy.data.materials.new(f"room_{name}")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value, bsdf.inputs["Roughness"].default_value = PALETTE[name]
    return mat


def build_room():
    root = bpy.data.objects.new(f"{SLUG}_room", None)
    bpy.context.scene.collection.objects.link(root)
    meshes = []
    for mat_name in PALETTE:
        pieces = []
        for c, s, m in room_boxes():
            if m != mat_name:
                continue
            bpy.ops.mesh.primitive_cube_add(size=1, location=c)
            o = bpy.context.active_object
            o.scale = s
            bpy.ops.object.transform_apply(location=True, scale=True)
            pieces.append(o)
        bpy.ops.object.select_all(action="DESELECT")
        for o in pieces:
            o.select_set(True)
        bpy.context.view_layer.objects.active = pieces[0]
        if len(pieces) > 1:
            bpy.ops.object.join()
        joined = bpy.context.active_object
        joined.name = f"{SLUG}_room_{mat_name}"
        joined.data.materials.append(material(mat_name))
        joined.parent = root
        meshes.append(joined)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(HERE / "assets" / f"{SLUG}_room.glb"), export_format="GLB",
                              use_selection=True, export_yup=True, export_apply=True,
                              export_animations=False)


SKIP = {"CAMERA", "LIGHT"}


def place_blend(path, name, pose):
    """Append every object of an object's model.blend and put its roots on a placement empty."""
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = list(src.objects)
    holder = bpy.data.objects.new(f"place_{name}", None)
    holder.location = (pose[0], pose[1], 0)
    holder.rotation_euler = (0, 0, pose[2])
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.objects.link(holder)
    for o in dst.objects:
        if o is None:
            continue
        if o.type in SKIP or o.name.startswith("shadow_catcher"):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        coll.objects.link(o)
    for o in coll.objects:
        if o is not holder and o.parent is None:
            o.parent = holder


def render():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 96
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1200, 960
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 90
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.8, 0.79, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    scene.world = world
    lights = []
    for loc, energy, size, rot in (((0, 0, WALL_H - 0.1), 700, 5.0, (0, 0, 0)),
                                   ((-2.0, -7.5, 6.5), 1400, 8.0, (math.radians(50), 0, math.radians(-15)))):
        bpy.ops.object.light_add(type="AREA", location=loc)
        light = bpy.context.active_object
        light.data.energy, light.data.size = energy, size
        light.rotation_euler = rot
        lights.append(light)
    bpy.ops.object.camera_add(location=(1.2, -9.2, 6.8))
    cam = bpy.context.active_object
    cam.data.lens = 30
    target = bpy.data.objects.new("CameraTarget", None)
    target.location = (0.3, 0.6, 1.2)
    scene.collection.objects.link(target)
    cam.constraints.new("TRACK_TO").target = target
    scene.camera = cam
    (HERE / "renders").mkdir(exist_ok=True)
    for still, frame in (("rest", 1), ("open", 60)):
        scene.frame_set(frame)
        scene.render.filepath = str(HERE / "renders" / f"{still}.webp")
        bpy.ops.render.render(write_still=True)
    for o in lights + [cam, target]:
        bpy.data.objects.remove(o, do_unlink=True)


def build_blend():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 120
    build_room()
    place_blend(RACK / "model.blend", "188_pallet_rack", RACK_POSE)       # loads appear at frame 60
    place_blend(BENCH / "model.blend", "187_workbench", BENCH_POSE)
    place_blend(TRUCK / "model.blend", "189_pallet_truck", TRUCK_POSE)
    if "--no-render" not in sys.argv:
        render()
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "model.blend"), compress=True)


if __name__ == "__main__":
    copy_assets()
    write_environment_urdf()
    write_scenes()
    build_blend()
    print(f"built {SLUG}: room {ROOM_W} x {ROOM_D} x {WALL_H} m, aisle "
          f"{RACK_FRONT_Y + ROOM_D / 2:.2f} m, {len(rack_positions())} rack positions")
