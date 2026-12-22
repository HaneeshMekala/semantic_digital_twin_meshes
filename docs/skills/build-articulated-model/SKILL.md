---
name: build-articulated-model
description: Turn a real-world reference (product link, PDF datasheet, spreadsheet row or plain spec) into a new articulated object for the semantic_digital_twin_meshes collection, checked and left for the contributor to review. For anyone contributing objects to the collection.
---

# Build a model from a reference

This skill turns one real product reference into one new 3D object for the
[semantic_digital_twin_meshes](https://github.com/sunava/semantic_digital_twin_meshes) collection:
a Blender model, a URDF a robot simulator can load, two renders and the documentation, all
registered in the catalogue and passing the repository's checks.

**What you give it:** a source for the object. Any of these works:

- a product page link (manufacturer or shop);
- a PDF datasheet;
- a row from a spreadsheet of sources, if you keep one;
- a plain written spec ("a 1500 mm workbench with two drawers").

**What you get:** a new folder under `objects/articulated/<category>/<id>-<slug>/`, a build script
in `scripts/build_<slug>.py`, and the catalogue updates. **Nothing is committed**: the skill stops
so you can review the result first.

**How to start it:** `/build-articulated-model <object name>, reference: <link, file or spec>`

While it works, Claude explains each step in a sentence or two (why a joint slides, why collision
is boxes), so you can follow along and learn the process.

---

## Before the first build: who and where

The skill works for any contributor. At the start of a session, settle these once and reuse them:

| What | How the skill finds it |
| --- | --- |
| **Contributor** (author and copyright holder of the new objects) | Ask the person. `git config user.name` is a hint, not an answer: confirm the name they want printed. |
| **Repository** | The current folder must be a clone of `sunava/semantic_digital_twin_meshes` or a fork of it. If `upstream` is not a remote and `origin` is a fork, add it: `git remote add upstream https://github.com/sunava/semantic_digital_twin_meshes.git`. |
| **Working branch** | Use the current branch if the person says so. Otherwise create one from the latest upstream: `git fetch upstream && git switch -c add-<slug> upstream/main`. |
| **Reference doc** (optional) | Only if the person names one (a doc listing planned objects and their references). Then update it in step 8. |
| **Spreadsheet of sources** (optional) | Only if the person names one. |
| **Explain as you go** (optional) | If the person wants to learn, explain each step in a sentence or two. Otherwise keep updates short. |

Everywhere below, **<Contributor>** means the confirmed contributor's name.

---

## Step 0. Read the rules and check the repo

1. **Read `objects/articulated/PROMPT.md`.** It is the rulebook: the joints table (section 4), the
   interaction-frames table, geometry, collision and mass rules, the README shape (section 5), the
   originality rules (section 7) and the done checklist (section 8).
2. **Where this repo differs from PROMPT.md.** PROMPT.md was written for a web page; here the
   repository itself is the collection.
   - No artifact page and no zip upload. Register the object in
     `objects/articulated/collection.json` and its category README; `scripts/build_site.py`
     builds the public catalogue (https://sunava.github.io/semantic_digital_twin_meshes/) from them.
   - The README and NOTICE say **"Original concept model by <Contributor>."** instead of
     PROMPT.md's `<OWNER>`/`<AUTHOR>` line.
   - Licence: BSD-3-Clause with the contributor's copyright, and a `LICENSE.txt` in every folder.
   - The build script lives in `scripts/build_<slug>.py` (no id in the name), like the other
     build scripts. Its `HERE` constant points at the object folder it writes into.
3. **Get the latest state.** `git fetch upstream`, and work on the working branch from the table above.
4. **Check the repo is consistent before adding anything.** `python3 scripts/build_site.py` must
   pass. If it reports "Catalogue/folder mismatch" before you start, someone's object is not
   registered: say which folder, and ask before fixing it. Never change other people's
   uncommitted or in-progress objects.
5. **Find the templates.** The examples below use #186 (Euro pallet), #187 (workbench with
   drawers and cupboard) and #190 (fire extinguisher), with their scripts in `scripts/`. If they
   are not in your clone yet, use the closest object in the collection instead: any
   `objects/articulated/*/*/LICENSE.txt` for the licence text, and an existing `scripts/build_*.py`
   for the script layout.
6. **Pick the id.** Take the highest id among the object folders, `collection.json` and
   `git show upstream/main:objects/articulated/collection.json` (count `objects/laboratory/` too),
   and add one. Upstream keeps adding objects, so never reuse one of its ids. Ids are never
   renumbered once published.

## Step 1. Read the source

Take only four things from the source:

- **Object type**, as a generic English name ("pillar drill", not a product name).
- **Every moving part**: doors, drawers, levers, wheels, sliding or telescoping parts.
- **Dimensions**: outer size, and the sizes of the moving parts.
- **Interfaces**: anything that decides how it fits with other objects, such as a pallet
  footprint or a fork-pocket height.

Never take brand or series names, colour names, photos, logos or a product's signature styling.

| Source | How to read it |
| --- | --- |
| Product link | Fetch the page and use its dimension or technical-data table. If the site blocks fetching, ask for a PDF, screenshot or saved page. |
| PDF datasheet | Read the dimension drawing and the data table. |
| Spreadsheet row | Read the row (for example with `openpyxl`), then open its URL for the product itself. |
| Plain spec | Use it as given, and fill the gaps from the object's usual size class. |

**Missing dimensions:** choose sensible values from the size class, and mark them "chosen by us".

**Licences (flag, don't refuse):** the repository is BSD-3, so only CC0 files (Poly Haven,
ambientCG, Kenney) may be shipped in it. If the source offers CAD files, meshes or textures under
any other licence (GrabCAD, TraceParts, Sketchfab BY-NC/ND, manufacturer CAD, shop 3D viewers),
say clearly "⚠ licence: <source> files are reference only, not shippable", and keep using the
source for dimensions and shape only. Never download a manufacturer's model into the repo.

## Step 2. Design our own version

We build a generic object of the same kind and size, not a copy of the product. Make **at least
three deliberate changes, of at least two different kinds**, and write each one down:

| Kind of change | Examples |
| --- | --- |
| Profile or section | square legs → round tube; U-profile upright → rectangular tube; flat handle → round bar |
| Proportion | change width, depth or height by 5–15 % and round to our own step (10 mm for furniture, 50 mm for large machines); change a top or board thickness |
| Module split | 2 drawers → 3 shallower ones; one wide door → two narrow doors; an open shelf instead of a drawer |
| Layout or handing | cabinet on the left instead of the right; hinge on the other edge; controls on the other side |
| Mechanism style | keep the same set of joints, change how they look: drawer pulls → recessed grips |
| Edges and details | sharp corners → 6 mm radius; closed side panel → open frame or perforated sheet; foot rail → levelling feet or castors |
| Material mix | within the palette: wood top → steel top; sheet front → graphite frame with a steel panel |

**Keep interface dimensions exact** wherever the object must fit a standard or another object:
the 1200 × 800 mm Euro pallet footprint and pocket heights, ergonomic work heights (ISO 14738),
rack beam pitches, forklift fork spacing. Record these as "kept: interface".

Before building, post a short plan: id, generic name, category, our size W × D × H in mm, moving
joints and the design changes. Then carry on without waiting; the review comes at the end.

## Step 3. Write the build script

One script, `scripts/build_<slug>.py`, rebuilds every file of the object. Start from
`scripts/build_workbench_drawers_cupboard.py` (#187) and keep its order:

1. **Reference dimensions.** Every size as a named constant at the top, the source URL in the
   docstring.
2. **Building blocks.** The shared dataclasses `Box(centre, size, material)`,
   `Frame(name, xyz, purpose, rpy)`, `Joint(type, origin, axis, lower, upper, inspect)`,
   `Link(part, boxes, joint, frames)` and the `PALETTE`. Add a `Cylinder` block for round parts
   (tube legs, wheels): exported as a mesh, collided as a URDF `<cylinder>`.
3. **The object.** One function per part: `build_body()`, `build_drawers()`, and so on.
4. **Combining.** Frames that let other objects sit on this one without offset maths, such as
   `<slug>_pallet_position_1` on a rack beam or `<slug>_worktop_surface`. Put each where the other
   object's origin will go (floor centre of its footprint, Z up, front toward −Y).
5. **Output.** The Blender scene, one GLB per link, the URDF, the timeline, the renders, and save.

**No comments in the script.** Write no `#` comments, banner comments or commented-out code. The
code explains itself through names instead: `TOP_THICKNESS`, `DRAWER_FRONT_H`, `build_drawers()`.
Keep one short module docstring with the object's id and name, the source URL, the run command
and what the script writes. Where each size comes from (reference, changed by us, chosen by us)
goes in the README's "Reference dimensions" and "Design changes" tables, not in the code.
(#186–#190 were written before this rule and still have comments.)

**Conventions**

- Metres, Z up, front toward −Y. The origin is at floor level in the centre of the footprint
  (wall-mounted objects: the back-bottom edge centre).
- Names: links `<slug>_<part>`, root link `<slug>_body`, joints `<slug>_<part>_joint`, frames
  `<slug>_<purpose_name>`, all snake_case.
- Joint types, limits and inspection poses follow the PROMPT.md table. Choose inspection poses so
  the open render clearly differs from the closed one.

**Details that are easy to get wrong**

- GLB export with `export_yup=True`, and the URDF visual `<origin rpy="1.5707963 0 0"/>`.
- Collision is boxes and cylinders per part, never one hull over a cavity, so drawers and
  cupboards stay open and reachable.
- Timeline: frame 1 rest, frame 60 inspection pose, frame 120 rest, linear interpolation.
- Set `bpy.context.preferences.filepaths.save_version = 0` so no `model.blend1` backup is written.
- Stay under 60k triangles per object; bevel visible edges about 1 mm where it is cheap.
- Support a `--no-render` flag to skip the slow renders while iterating.

**Running it:** from the repository root, `python scripts/build_<slug>.py [--no-render]` with the
`bpy` package (Python 3.13 venv, `pip install bpy`, version 5.x), or
`blender -b --python scripts/build_<slug>.py` if Blender is installed.

## Step 4. Colours and materials

The collection shares one look: **grey and white for most of the object, the real material where
it defines the object, and orange where you interact.**

**1. Grey and white by default.** Frames, panels, housings, carcasses and bare metal use the
neutral keys: `graphite`, `steel`, `alu`, `stone`, `front`, `white`, `rubber`. Most of every
object is these.

**2. The real material where it defines the object.** Some materials are what the object *is*,
and a robot or viewer needs to recognise them. Use them for those parts only, as the existing
models do:

- **Wood** for wooden tops and wooden goods: kitchen worktops and cabinet tops (`pine`, as on
  #014 and the kitchen units from #100), workbench tops (`beech`, #187), office desks (`office_ash`,
  #017, #025), pallets.
- **Glass** for glazing and glassware: cabinet and appliance doors (`glass`, `darkglass` for
  oven doors and displays), laboratory bottles and cylinders. The laboratory models (#174–#185,
  `scripts/laboratory_model.py`) add transparent and translucent plastics (`clear_pp`, `milky_pp`,
  `clear_pet`), `amber` glass and white `ptfe`.
- **Other recognisable surfaces** in the same spirit, when the real object is clearly made of
  them: rubber tyres and mats, transparent guards. Ask before adding a new material key.

Keep these to the parts that really are that material; the rest of the object stays grey and white.

**3. Orange where you interact.** Handles, levers, knobs, buttons, pins and grips are usually
small metal fittings: chromed, brushed or cast. Their real finish and fine shape cannot be
modelled accurately at this level of detail, and a fake metal look would only pretend to be
accurate. So we model them simply and colour them orange instead. That one colour then says two
things at a glance:

- **"Act here."** This is where a hand or a robot gripper interacts with the object.
- **"Simplified stand-in."** This is a functional fitting, not a faithful copy of the real one.

How to apply it:

- Use `accent` orange for every part a hand or gripper works: handles, grips, levers, knobs,
  buttons, switches, pins, feed handles, pendants and drawbars.
- A `grasp` or `control` frame on a fitting (handle, lever, knob, button, pin) sits on an orange
  part. If it sits on a grey fitting, the fitting should be orange or the frame is misplaced.
  Grip areas of a plain body, such as a pallet's fork pockets or a carton's sides, keep the
  body's colour: there is no separate fitting to mark.
- Use `clay`, a larger and lighter orange, only for big bodies that are strongly coloured in real
  life. Safety equipment is the main case: real fire extinguishers are signal red, but the
  palette has no red, so their bodies are `clay` orange (see #190).
- No other hues: no red, blue, green or yellow, even where the real product has them.

**The palette** (Principled BSDF, linear RGB as Blender uses it; sRGB hex for reference). Reuse
these keys and values so all GLBs stay consistent:

| Key | Use | Linear RGB | ≈ sRGB | Metallic | Roughness |
| --- | --- | --- | --- | --- | --- |
| `graphite` | frames, legs, bases | 0.035, 0.038, 0.038 | #353737 | 0 | 0.42 |
| `steel` | sheet panels, fronts, bare steel | 0.62, 0.63, 0.62 | #ced0ce | 1 | 0.33 |
| `alu` | aluminium parts | 0.462, 0.474, 0.462 | | 1 | 0.42 |
| `front` | light painted or laminate fronts | 0.86, 0.845, 0.80 | #efede7 | 0 | 0.38 |
| `white` | white carcasses and appliance bodies | 0.84, 0.82, 0.77 | | 0 | 0.55 |
| `stone` | mid-grey plastic, housings | 0.397, 0.402, 0.371 | #a9aaa4 | 0 | 0.55 |
| `rubber` | tyres, feet, seals | 0.019, 0.022, 0.021 | #262928 | 0 | 0.85 |
| `accent` | **interaction parts**: handles, levers, knobs, buttons, pins | 0.30, 0.085, 0.042 | #95523a | 0 | 0.42 |
| `clay` | large orange bodies, e.g. safety equipment | 0.552, 0.136, 0.05 | #c4673f | 0 | 0.45 |
| `pine` | kitchen worktops, cabinet tops, pallets | 0.40, 0.205, 0.075 | | 0 | 0.62 |
| `beech` | workbench tops | 0.42, 0.27, 0.13 | | 0 | 0.60 |
| `office_ash` | office desk tops | 0.50, 0.37, 0.24 | | 0 | 0.60 |
| `glass` | glazing, glassware | 0.92, 0.96, 0.94 | | 0 | 0.02 |
| `darkglass` | oven doors, displays | 0.012, 0.014, 0.014 | | 0 | 0.06 |

Laboratory materials (`clear_pp`, `milky_pp`, `clear_pet`, `amber`, `ptfe`) are defined with
their transparency in `scripts/laboratory_model.py`; copy them from there.

**Renders:** copy `render()` from #187. Cycles, 96 samples with denoising, 1200 × 960 WEBP at
quality 90, AgX view transform, world colour (0.8, 0.8, 0.79) at strength 0.45, grey floor plane
(0.42, 0.42, 0.41), a 900 W key area light and a 300 W fill, 50 mm camera from the front right at
three-quarter view, tracked to the object's centre. Use the same camera for `renders/rest.webp`
(frame 1) and `renders/open.webp` (frame 60), and frame it on the open pose so open parts stay in
shot. Look at both renders before moving on: check the orange parts are the ones you interact with, and that wood or glass appears only where the real object has it.

## Step 5. Write README.md, NOTICE.md and LICENSE.txt

**README.md** follows PROMPT.md section 5 (#187's README is a finished example, though it was
built before the design-changes table existed), with the "Original concept model by <Contributor>."
line and these tables after the conventions paragraph:

- `## Reference dimensions`: `| Part | Size (mm) | Source |`, where Source is `reference` or `chosen by us`.
- `## Design changes from the reference`: `| Part | Reference | Ours | Why |`, one row per
  deliberate change, plus `kept: interface` rows for dimensions held on purpose.
- `## Moving parts` and `## Interaction frames`, as in PROMPT.md.

It names the build script as `scripts/build_<slug>.py`, and ends with the sentence on what the
real product does that the model does not simulate (motors, dampers, load ratings, and so on).
No brand or series names anywhere except the reference URL in NOTICE.

**NOTICE.md** (copy #187's and adapt):

- "Original concept model by <Contributor>."
- `Typology reference: <url>`, and the line saying it was used only for the kind of object and its dimensions.
- The not-a-replica line.
- "Copyright (c) <year>, <Contributor>. Licensed under the BSD 3-Clause License
  (SPDX: BSD-3-Clause), see LICENSE.txt in this folder. Keep this NOTICE.md and LICENSE.txt with every copy."

**LICENSE.txt:** copy #186's, with the contributor's name and year.

## Step 6. Register the object

1. **`objects/articulated/collection.json`:** append an entry with `slug`, `name`, `desc`,
   `size` [W, D, H] in m, `joints` [{name, type, lower, upper, inspect}], `frames`
   [{name, link, purpose}], `id`, `category`, `added` (today), `fingerprint`
   {type, joints {type: count}, size_m}, `variant_of` and `folder`. A new category needs `key`,
   `code`, `title`, `blurb` and `added` (and `group` if one fits). Check for duplicates as
   PROMPT.md section 2 describes: the same type and joint set with every dimension within ±15 %.
2. **Category `README.md`:** add a row (closed render, open render,
   `**[#id Name](./folder/)**<br>description`, size in cm, joints such as
   `2× slides, 1× hinges, 4× spins/rolls`, frame count) and update its "N objects".
3. **Counts:** `README.md` ("N models" and "browse all N"), `objects/README.md` and
   `objects/articulated/README.md`.
4. **Authorship records:** add the object to the contributor's line in `README.md`, to their
   "Contribution by <Contributor>" section in `NOTICE.md`, and to their entry in `rights.json`
   (widen the id range). If the contributor has none yet, add them in the same shape as the others.
5. **`semantics.json`:** generate it with
   `python scripts/annotate_semantics.py <id> --write-semantics`. This needs the
   `semantic_digital_twin` package (from `cram2/cognitive_robot_abstract_machine`) at the version
   the script expects. If the import fails or a class is missing, say so plainly and ask the person
   which Python environment to use; do not hand-write the file. The tests fail without it.

## Step 7. Check everything

All of these must pass:

- `python3 scripts/validate_resources.py`
- `python3 -m pytest -q tests`
- `python3 scripts/build_site.py` (catalogue/folder match, counts), then delete `dist/`.
- Parse `model.urdf` with `yourdfpy` or `urdf_parser_py`: the joint and frame counts match the
  README and `collection.json`, and every mesh path resolves inside the object folder.
- Reopen `model.blend` headless: frames 1, 60 and 120 show rest, inspection and rest. No `model.blend1`.
- Under 60k triangles. Search the folder for the source's brand and series names; only the URL in
  NOTICE may contain them.
- Every handle, lever, knob, button and pin is orange, and its `grasp` or `control` frame sits on it (step 4).
- No comments in `scripts/build_<slug>.py`. This prints `[]`:
  `python3 -c "import sys, tokenize; print([t.start[0] for t in tokenize.generate_tokens(open(sys.argv[1]).readline) if t.type == tokenize.COMMENT])" scripts/build_<slug>.py`
- `git status` shows only the new folder, the new script and the registry, README and count edits.

## Step 8. Update the reference doc (only if one was named)

If the person named a reference doc, update it: mark the object as built with its id, our size
and the reference; add any new source; note open questions. Otherwise skip this step.

## Step 9. Stop for review

Do **not** commit, push or open a pull request until the contributor says so. Then reply with:

- the id and name, and both renders;
- the design-changes table;
- the joints and interaction frames;
- the check results;
- any ⚠ licence flag;
- anything "chosen by us" that the contributor may want to change.

When the contributor approves, commit to the working branch. Pull requests to upstream are the
contributor's to open, and carry **objects only**: the object folders, their
`scripts/build_<slug>.py` and the catalogue, README, NOTICE and rights edits. Personal tooling
(notes, environments, setup scripts) stays out of the pull request.
