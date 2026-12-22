# Instructions for Claude in this repository

## Object building rules

Follow `objects/articulated/PROMPT.md` for every new object: input and duplicate rules,
workflow, model build rules (frame, joints, collision, interaction frames, look),
README/NOTICE format, originality and brand rules, and the done checklist.

@objects/articulated/PROMPT.md

## How this repository differs from PROMPT.md

- The collection is published by this repo, not by an Artifact page: add each object to
  `objects/articulated/collection.json` and its category `README.md`, update the model
  counts in `README.md`, `objects/README.md` and `objects/articulated/README.md`, and let
  `scripts/build_site.py` build the catalogue.
- Build scripts live in `scripts/build_<slug>.py` (no id in the name), like upstream's
  laboratory scripts. `HERE` in the script points at the object folder it writes into.
  Turn off `.blend1` backups when saving.
- Ids continue from the highest id upstream **and** here (#186–#190 are ours, so the next is
  #191). Never reuse an upstream id. Fetch `upstream/main` before picking one.
- Authorship and licence of every new object, as in #186–#190:
  - README and NOTICE line: "Original concept model by Haneesh Mekala."
  - NOTICE: "Copyright (c) 2026, Haneesh Mekala. Licensed under the BSD 3-Clause License
    (SPDX: BSD-3-Clause), see LICENSE.txt in this folder. Keep this NOTICE.md and LICENSE.txt
    with every copy."
  - A `LICENSE.txt` in the folder (copy #186's), and the object added to the "Contribution by
    Haneesh Mekala" section of `NOTICE.md` and the matching entry in `rights.json`.
- Every object folder needs `semantics.json` (upstream's tests check it). Generate it with
  `~/.virtualenvs/cram-env/bin/python scripts/annotate_semantics_local.py <id> --write-semantics`
  (fork-only wrapper around `scripts/annotate_semantics.py` for the local package checkout).
- Python environment: `scripts/setup_env.sh` creates `.venv` (Python 3.13, pinned in
  `requirements.lock`). Run `source .venv/bin/activate` first; it unsets `PYTHONPATH` so a
  sourced ROS setup cannot leak its Python 3.12 packages in. Run build scripts from the repo
  root: `python scripts/build_<slug>.py [--no-render]` or `blender -b --python scripts/build_<slug>.py`.
- Before committing, run `python3 scripts/validate_resources.py`, `python3 -m pytest -q tests`
  and `python3 scripts/build_site.py` (then delete `dist/`).
- Upstream PRs (to sunava/semantic_digital_twin_meshes) carry **objects only**: a branch from
  `upstream/main` with the object folders, their scripts and the catalogue/README/NOTICE/rights
  edits. CLAUDE.md, `docs/`, `environments/production_cell/`, `scripts/setup_env.sh`,
  `scripts/annotate_semantics_local.py` and the requirements files stay on the fork.

## Working with Yaharu

- Ground every object in a real, citable reference (catalogue page or standard); never
  invent sizes. Cite it in the object's `NOTICE.md`.
- Keep the living reference doc up to date before and after each build:
  "Production Site Reference Guide", https://claude.ai/artifact/SXxyhiRyKLHoEHYQiYLX9Q
- Explain what you build and why, step by step, so Yaharu can learn and take part.
