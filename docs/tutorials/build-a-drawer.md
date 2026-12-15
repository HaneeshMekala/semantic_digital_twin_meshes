# Tutorial: build the drawers of the workbench (#171)

You will write one function, `build_drawers()`, in
`objects/articulated/tables-desks/171-workbench_drawers_cupboard/build_171_workbench_drawers_cupboard.py`.
Everything else (worktop, frame, cabinet, cupboard door, export, URDF, renders) already works.
Run the script now and you get a bench with two empty drawer openings; your drawers fill them.

## 0. How every object in this repo is built

An object is a set of **links** (rigid parts) connected by **joints** (how a part moves).

| Idea | In the script | Example |
| --- | --- | --- |
| Link: a rigid part | `Link(part, boxes, joint, frames)` | the door, one drawer |
| Box: one solid piece of a link | `Box(centre, size, material)` | the drawer bottom |
| Joint: how the link moves against the body | `Joint(type, origin, axis, lower, upper, inspect)` | drawer slides toward the front |
| Frame: a point where a robot acts | `Frame(name, xyz, purpose)` | the drawer handle (`grasp`) |

From these, the script makes everything else: one mesh per link (GLB), a URDF with one collision box per
`Box`, the masses, the Blender animation and the renders. That is why you only describe the drawer.

The rules for all of this are in `objects/articulated/PROMPT.md`, section 4. For a drawer:

- joint type `prismatic` (slides), axis `(0, -1, 0)` (toward the front, which is −Y)
- limits `0` to `0.75 × inner depth`, inspection position `0.6 × inner depth`
- frames: one `grasp` on the handle (X along the grip) and one `container_volume` in the middle of the box

## 1. Read the numbers you have

At the top of the script, part 1, these are already computed. Print them to see the values:

```bash
cd objects/articulated/tables-desks/171-workbench_drawers_cupboard
python -c "import build_171_workbench_drawers_cupboard as b; print(b.DRAWER_SLOTS, b.FRONT_W, b.CAB_CX, b.CAB_Y0, b.INNER_X1 - b.INNER_X0, b.INNER_Y1 - b.INNER_Y0)"
```

| Name | Meaning |
| --- | --- |
| `DRAWER_SLOTS` | `[(z_bottom, z_top), ...]`, the height range of each drawer **front**, top drawer first. 100 mm each, from the reference. |
| `FRONT_W`, `FRONT_T` | front width (644 mm) and thickness (20 mm), same as the door |
| `CAB_CX`, `CAB_Y0` | centre of the cabinet in X, front face of the cabinet in Y |
| `INNER_X0..INNER_X1`, `INNER_Y0..INNER_Y1` | the empty space inside the cabinet (647 × 598 mm) |
| `SHEET` | 1.5 mm sheet steel |

## 2. Choose the drawer's own frame (the most important step)

Each link has its own coordinate frame; its origin is the **joint origin**. Pick it so the drawer's
numbers stay simple. The door uses its hinge. For a drawer, a good choice is the
**bottom-centre of the front face of the drawer front**:

```
joint origin = (CAB_CX, CAB_Y0 - FRONT_T, z_bottom)      # in the body frame
```

Then, in the drawer's own frame: X runs across the drawer (centre 0), Y = 0 is the front surface and
Y grows toward the back, Z = 0 is the bottom edge of the front. Look at `build_cupboard()`: the door
does exactly this with its hinge.

## 3. Draw the drawer as boxes

Sketch it on paper first, seen from the side and from the front. Fill in the `???`:

| Box | centre (x, y, z) | size (x, y, z) |
| --- | --- | --- |
| front | `(0, FRONT_T/2, front_h/2)` | `(FRONT_W, FRONT_T, front_h)` |
| bottom | `(0, ???, ???)` | `(box_w, box_d, SHEET)` |
| left and right sides | `(±???, ???, ???)` | `(SHEET, box_d, box_h)` |
| back | `(0, ???, ???)` | `(box_w - 2*SHEET, SHEET, box_h)` |
| handle bar + 2 stand-offs | copy the door's handle, but lying along X | |

Choose and write down why:

- `box_w`: the inside width minus about 12.5 mm on each side for the runners.
- `box_d`: shorter than the 598 mm inside depth, so it closes fully (for example 550 mm).
- `box_h`: lower than the 100 mm front, so it does not hit the drawer above (for example 80 mm).
- The box starts behind the front: its Y range is `FRONT_T` to `FRONT_T + box_d`.

## 4. Add the joint and the frames

```python
inner_depth = box_d - SHEET
Joint("prismatic", <joint origin from step 2>, (0, -1, 0), 0.0, 0.75 * inner_depth, 0.6 * inner_depth)
```

Frames: `Frame(f"{part}_grip", <handle centre>, "grasp")` (the handle already lies along X, so no
rotation) and `Frame(f"{part}_volume", <middle of the box>, "container_volume")`.

## 5. Loop over both slots

```python
for i, (z0, z1) in enumerate(DRAWER_SLOTS):
    part = f"drawer_{i + 1}"          # names must be unique: drawer_1, drawer_2
    ...
    drawers.append(Link(part, boxes, joint, frames))
```

## 6. Build and check

```bash
source .venv/bin/activate          # from the repo root
cd objects/articulated/tables-desks/171-workbench_drawers_cupboard
python build_171_workbench_drawers_cupboard.py --no-render   # fast: no renders
```

The last lines must read `4 links, 3 moving joints, 9 interaction frames` and list both drawer joints
with `0..0.4114 inspect 0.3291` (if you used a 550 mm box). Then look at it:

1. `blender model.blend`, Material Preview (press **Z**).
2. Drag the timeline to frame **60**: both drawers and the door must be open; frame 1 closed.
3. Closed, the drawers must not stick through the back or the top of the cabinet, and the two
   fronts must leave a 3 mm gap. Check with the **Measure** tool.
4. When it looks right, run it once more **without** `--no-render` and open `renders/open.webp`.

Common mistakes: drawer appears inside the worktop → you used body coordinates in the boxes
instead of the drawer's own frame; drawer moves backwards → axis `(0, 1, 0)` instead of `(0, -1, 0)`;
only one drawer → both used the same `part` name.

## 7. Hand over for review

Commit on your branch and tell Claude "review the drawers". The review checks the rules in
PROMPT.md section 8, then adds the README, NOTICE and catalogue entry (the next lesson).

<details>
<summary>Answer: one working <code>build_drawers()</code> (try it yourself first)</summary>

```python
def build_drawers():
    drawers = []
    side_clear = 0.0125                                  # runner space each side
    box_w = INNER_X1 - INNER_X0 - 2 * side_clear         # 0.622
    box_d = 0.550                                        # drawer box depth
    box_h = 0.080                                        # side height, below the 100 mm front
    for i, (z0, z1) in enumerate(DRAWER_SLOTS):
        front_h = z1 - z0
        part = f"drawer_{i + 1}"
        boxes = [Box((0, FRONT_T / 2, front_h / 2), (FRONT_W, FRONT_T, front_h), "steel")]
        y0 = FRONT_T                                     # the box starts behind the front
        bz = 0.010                                       # box bottom 10 mm above the front's edge
        boxes.append(Box((0, y0 + box_d / 2, bz + SHEET / 2), (box_w, box_d, SHEET), "steel"))
        for sx in (-1, 1):
            boxes.append(Box((sx * (box_w / 2 - SHEET / 2), y0 + box_d / 2, bz + box_h / 2),
                             (SHEET, box_d, box_h), "steel"))
        boxes.append(Box((0, y0 + box_d - SHEET / 2, bz + box_h / 2),
                         (box_w - 2 * SHEET, SHEET, box_h), "steel"))
        handle_len, handle_z = 0.200, front_h / 2
        boxes.append(Box((0, -0.0215, handle_z), (handle_len, 0.012, 0.012), "accent"))
        for dx in (-handle_len / 2 + 0.006, handle_len / 2 - 0.006):
            boxes.append(Box((dx, -0.0085, handle_z), (0.012, 0.017, 0.012), "accent"))
        inner_depth = box_d - SHEET
        drawers.append(Link(
            part, boxes,
            Joint("prismatic", (CAB_CX, CAB_Y0 - FRONT_T, z0), (0, -1, 0),
                  0.0, round(0.75 * inner_depth, 4), round(0.6 * inner_depth, 4)),
            [Frame(f"{part}_grip", (0, -0.0215, handle_z), "grasp"),
             Frame(f"{part}_volume", (0, y0 + box_d / 2, bz + box_h / 2), "container_volume")],
        ))
    return drawers
```

</details>
