#!/usr/bin/env bash
# Create .venv with the pinned tools from requirements.lock (needs uv: https://docs.astral.sh/uv/).
# Usage: scripts/setup_env.sh            install the pinned versions
#        scripts/setup_env.sh --update   re-resolve requirements.txt into requirements.lock first
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ "${1:-}" == "--update" ]]; then
  uv pip compile requirements.txt --python-version 3.13 -o requirements.lock
fi

uv venv --clear --python 3.13 .venv
# Keep other Python installs out: a sourced ROS setup puts its Python 3.12 packages on PYTHONPATH.
cat >> .venv/bin/activate <<'ACTIVATE'

# Added by scripts/setup_env.sh: isolate this environment from ROS and other PYTHONPATH entries.
unset PYTHONPATH
ACTIVATE
uv pip sync --python .venv/bin/python requirements.lock
env -u PYTHONPATH .venv/bin/python -c "import bpy, PIL, trimesh, yourdfpy; print('bpy', bpy.app.version_string, '- environment ready')"
