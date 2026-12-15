---
name: build-reference-model
description: Turn a real-world reference (IKEA link, PDF datasheet, a row of mesh-reference-sources.xlsx, or a plain spec) into a new articulated object in semantic_digital_twin_meshes, checked and left for review.
---

# Build a model from a reference

Use this skill when Yaharu gives a source for a new object for the
`HaneeshMekala/semantic_digital_twin_meshes` repo: an IKEA or other product link, a PDF
datasheet, a row (or object name) from `/mnt/project-files/references/mesh-reference-sources.xlsx`,
or a plain written spec. The result is one new object folder under `objects/articulated/`,
registered in the collection and passing every check, **left uncommitted for Yaharu to review**.

Yaharu wants to learn the process. At each step, say in one or two plain sentences what you are
doing and why (for example why a joint is prismatic, why collision is boxes). Keep it short.

## 0. Rules and repo state (do this first)

1. Read `objects/articulated/PROMPT.md`. It is the rulebook: joints table (section 4), interaction
   frames table, geometry/collision/mass rules, README and NOTICE shape (section 5), originality
   rules (section 7) and the done checklist (section 8). Follow it, with the repo overrides below.
2. **Repo overrides of PROMPT.md** (the repo, not an artifact page, is the collection):
   - No artifact page, no zip upload. Register the object in `objects/articulated/collection.json`
     and the category README instead; `scripts/build_site.py` builds the public catalogue
     (https://sunava.github.io/semantic_digital_twin_meshes/ upstream) from that JSON.
   - README has no `<OWNER>`/`<AUTHOR>` line (match #170/#171). NOTICE licence line stays
     "to be confirmed by the repository's copyright holder" until Yaharu settles it.
   - Keep the build script in the object folder: `build_<id>_<slug>.py`.
3. Check the repo is consistent before adding anything:
   - `python3 scripts/build_site.py` must pass. It fails with "Catalogue/folder mismatch" when an
     object folder has no `collection.json` entry (or the reverse). If it fails before you start,
     tell Yaharu which folder is unregistered and ask whether to fix it in this build; do not
     silently fix someone else's object.
   - Next id = highest id among the folders **and** `collection.json`, plus one. Ids are never reused.
4. Never touch other uncommitted or in-progress objects unless Yaharu asks.

## 1. Read the source

Extract only: **object type** (generic English name), **every moving part**, **dimensions**,
and anything that defines how it combines with other objects (e.g. pallet footprint, fork pocket
height). Never extract brand/series names, colour names, photos, logos or signature styling.

| Input | How to read it |
| --- | --- |
| Product link (IKEA, kaiserkraft, ...) | WebFetch the page; dimension tab / technical-data table. If blocked, ask for a PDF, screenshot or saved page. |
| PDF datasheet | Read it with the pdf skill / Read tool (`pages`); use the dimension drawing and data table. |
| Spreadsheet row | `openpyxl` on `references/mesh-reference-sources.xlsx` (sheet "Sources"; columns Source, Category, URL, Real dimensions, 3D viewer, CAD / 3D download, Formats, Licence / ship in repo?, Good for, What we checked). Then open the row's URL for the specific product. |
| Plain spec | Use it as given; fill the rest from common size classes. |

**Missing dimensions:** Yaharu gives full freedom. Choose sensible values from the size class and
mark them "chosen by us" in the reference table.

**Licence (flag, don't refuse):** the repo is BSD-3, so only CC0 files (Poly Haven, ambientCG,
Kenney) may be shipped. If the source offers CAD/meshes/textures under any other licence
(GrabCAD, TraceParts, Sketchfab BY-NC/ND, manufacturer CAD, IKEA 3D viewer), say clearly
"⚠ licence: <source> files are reference-only, not shippable" and carry on using it for
dimensions and shape only. Never download a manufacturer model into the repo.

## 2. Design our own version (the variation rule)

We never copy the source's exact dimensions or design. Take the type and size class, then make
**at least three deliberate changes, from at least two of these kinds**, and record each one:

| Kind | Examples |
| --- | --- |
| Profile / section | square legs → round tube; U-profile upright → rectangular tube; flat handle → round bar |
| Proportion | change W, D or H by 5–15 % and round to our own step (10 mm furniture, 50 mm large machines); change top or board thickness |
| Module split | 2 drawers → 3 shallower ones; one wide door → two narrow doors; open shelf instead of a drawer |
| Layout / handing | cabinet on the left instead of the right; hinge on the other edge; controls on the other side |
| Mechanism style | (keep the mechanism *set* the source has) drawer pulls → recessed grips; hinged flap → lift-off lid only if it stays the same joint type |
| Edges and details | sharp corners → 6 mm radius or chamfer; closed side panel → open frame or perforated sheet; foot rail → levelling feet or castors |
| Material mix | within our palette: beech top → steel top, sheet front → graphite frame + steel panel |

Keep **interface dimensions** exact where the object must fit a standard or another object:
EPAL 1200 × 800 pallet footprint and pocket heights, ergonomic work heights (ISO 14738 range),
rack beam pitches, forklift fork spacing. Say "kept: interface" for those.

Before building, post a short plan (id, generic name, category, our size W × D × H in mm,
moving joints, the changes) and carry on without waiting; Yaharu reviews the finished build.

## 3. The build script (template: #171 / #170)

Copy the layout of
`objects/articulated/tables-desks/171-workbench_drawers_cupboard/build_171_workbench_drawers_cupboard.py`.
One script rebuilds everything; it has five parts, each with a banner comment:

1. **Reference dimensions** — every size as a named constant with a comment: the source value,
   our value, and whether it is "reference", "changed by us" or "chosen by us". Source URL at the top.
2. **Building blocks** — the shared dataclasses `Box(centre, size, material)`,
   `Frame(name, xyz, purpose, rpy)`, `Joint(type, origin, axis, lower, upper, inspect)`,
   `Link(part, boxes, joint, frames)` and the `PALETTE`. Add a `Cylinder` block when the design
   uses round parts (e.g. tube legs), exported as a mesh and collided as a URDF `<cylinder>`.
3. **The object** — one function per part (`build_body()`, `build_drawers()`, ...).
4. **Combining** — place frames that let other objects sit on this one with no offset maths,
   e.g. `<slug>_pallet_position_1` on a rack beam, `<slug>_worktop_surface`. Put them where the
   other object's origin goes (floor centre of its footprint, Z up, front −Y).
5. **Output** — Blender scene, one GLB per link, URDF, timeline, renders, save.

Conventions: metres, Z up, front −Y, origin at floor level in the centre of the footprint
(wall-mounted: back-bottom edge centre). Links `<slug>_<part>`, root `<slug>_body`, joints
`<slug>_<part>_joint`, frames `<slug>_<purpose_name>`. Joints, limits and inspection poses follow
the PROMPT.md table exactly; pick inspection poses so the open render clearly differs.

Output details that bite:
- GLB export `export_yup=True`; URDF visual `<origin rpy="1.5707963 0 0"/>`.
- Collision: boxes/cylinders per part, never a hull over a cavity.
- Timeline: frame 1 rest, 60 inspection, 120 rest, linear.
- `bpy.context.preferences.filepaths.save_version = 0` so no `model.blend1` is written.
- Under 60k triangles per object; bevel visible edges ~1 mm where cheap.
- `--no-render` flag to skip Cycles while iterating.

**Environment:** use `blender -b --python build_...py` if Blender is on the path; otherwise a
Python 3.13 venv with `pip install bpy` (5.x; the repo's .blend files are saved by Blender 5.2).
Run the script from the object folder.

## 4. The palette (pinned from the existing GLBs)

Gray and orange: two or three neutral grays per object plus **one** orange accent for handles,
controls and moving grips. Linear RGB in Blender (sRGB hex for reference), Principled BSDF:

| Key | Use | Linear RGB | ≈ sRGB | Metallic | Roughness |
| --- | --- | --- | --- | --- | --- |
| `graphite` | frames, legs, bases | 0.035, 0.038, 0.038 | #353737 | 0 | 0.42 |
| `steel` | sheet panels, fronts, bare metal | 0.62, 0.63, 0.62 | #ced0ce | 1 | 0.33 |
| `front` | light painted / laminate surfaces | 0.86, 0.845, 0.80 | #efede7 | 0 | 0.38 |
| `stone` | mid gray plastic, housings | 0.397, 0.402, 0.371 | #a9aaa4 | 0 | 0.55 |
| `rubber` | tyres, feet, seals | 0.019, 0.022, 0.021 | #262928 | 0 | 0.85 |
| `accent` | handles, levers, buttons (orange) | 0.30, 0.085, 0.042 | #95523a | 0 | 0.42 |
| `clay` | larger orange parts, if any | 0.552, 0.136, 0.05 | #c4673f | 0 | 0.45 |
| `beech` / `pine` | wood tops, pallets only | 0.42, 0.27, 0.13 / 0.40, 0.205, 0.075 | | 0 | 0.60 |
| `glass` | glazing | 0.80, 0.86, 0.86 | | 0 | 0.03 |

Name materials with these keys so the GLBs stay consistent. No other hues.

**Renders:** copy `render()` from #171: Cycles 96 samples + denoise, 1200 × 960 WEBP q90, AgX,
world (0.8, 0.8, 0.79) strength 0.45, grey floor plane (0.42, 0.42, 0.41), key area light
900 W + fill 300 W, 50 mm camera three-quarter front-right, tracked to the object's centre.
Same camera for `renders/rest.webp` (frame 1) and `renders/open.webp` (frame 60); frame it on the
open pose so open parts stay in shot. Look at both renders yourself before moving on.

## 5. README.md and NOTICE.md

Follow PROMPT.md section 5 and #171's README, with two tables after the conventions paragraph:

- `## Reference dimensions` — `| Part | Size (mm) | Source |`, Source = `reference`, `chosen by us`.
- `## Design changes from the reference` — `| Part | Reference | Ours | Why |`, one row per
  deliberate change (and `kept: interface` rows for dimensions held on purpose).

Then `## Moving parts` and `## Interaction frames` tables and the closing "does not model"
sentence. README mentions the build script. No brand or series names anywhere except the
URL in NOTICE.

NOTICE.md: copy #171's. One line `Typology reference: <url>`, the "used only for the kind of
object and its dimensions" line, not-a-replica line, licence "to be confirmed", reuse condition.

## 6. Register the object

1. `objects/articulated/collection.json`: append an entry with `slug, name, desc, size [W, D, H] m,
   joints [{name, type, lower, upper, inspect}], frames [{name, link, purpose}], id ("172"),
   category, added (today), fingerprint {type, joints {type: count}, size_m}, variant_of, folder`.
   Check duplicates per PROMPT.md section 2 (same type + joint set, every dim within ±15 %).
2. Category `README.md`: add a row (closed render, open render, `**[#id Name](./folder/)**<br>desc`,
   size in cm, joints like `2× slides, 1× hinges, 4× spins/rolls`, frame count) and bump "N objects".
3. Counts: `README.md` ("N models"), `objects/README.md` ("N furniture ... models"),
   `objects/articulated/README.md` category table count.

## 7. Check (all must pass)

- `python3 scripts/validate_resources.py`
- `python3 -m pytest -q`
- `python3 scripts/build_site.py` (catalogue/folder match, mobility, counts)
- Parse `model.urdf` with `yourdfpy` (or `urdf_parser_py`): joint and frame counts match README
  and collection.json; every mesh path resolves inside the folder.
- Reopen `model.blend` headless; frames 1/60/120 show rest/inspect/rest. No `model.blend1`.
- Triangle count under 60k. `grep -ri` the folder for the source's brand/series names (only the
  NOTICE URL may contain them).
- `git status` shows only the new folder plus the registry/README/count edits.

## 8. Update the living reference doc

Update the Claude Doc "Production Site Reference Guide"
(https://claude.ai/artifact/SXxyhiRyKLHoEHYQiYLX9Q) with the Claude Docs tools: in
"Object list for a basic production site", mark the object as built with its id, our size and
the reference; add any new source to "Reference sources"; note open questions. Load the docs
guide first and follow its suggestion rules.

## 9. Stop for review

Do **not** commit, push or open a PR. Reply to Yaharu with: the id and name, both renders
attached or linked, the design-changes table, joints and frames, check results, any ⚠ licence
flag, and anything chosen by us that they may want to change. Wait for their review; commit
only when they say so.
