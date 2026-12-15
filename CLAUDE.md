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
- Keep the build script `build_<id>_<slug>.py` inside the object's folder, and turn off
  `.blend1` backups when saving.
- Python environment: `scripts/setup_env.sh` creates `.venv` (Python 3.13, pinned in
  `requirements.lock`). Run `source .venv/bin/activate` first; it unsets `PYTHONPATH` so a
  sourced ROS setup cannot leak its Python 3.12 packages in. Run build scripts with
  `.venv/bin/python build_<id>_<slug>.py` or `blender -b --python build_<id>_<slug>.py`.
- Before committing, run `python3 scripts/validate_resources.py`, `python3 -m pytest -q tests`
  and `python3 scripts/build_site.py` (then delete `dist/`).

## Working with Yaharu

- Ground every object in a real, citable reference (catalogue page or standard); never
  invent sizes. Cite it in the object's `NOTICE.md`.
- Keep the living reference doc up to date before and after each build:
  "Production Site Reference Guide", https://claude.ai/artifact/SXxyhiRyKLHoEHYQiYLX9Q
- Explain what you build and why, step by step, so Yaharu can learn and take part.
