"""Run scripts/annotate_semantics.py with the local semantic_digital_twin checkout (fork-only helper).

    ~/.virtualenvs/cram-env/bin/python scripts/annotate_semantics_local.py 191 --write-semantics

The cram-env package is older than upstream's annotate_semantics.py expects, so this puts the
newer checkout (CRAM_CHECKOUT, default ~/Documents/Acramly_Forked/cognitive_robot_abstract_machine)
first on the path. That checkout keeps HasDoors/HasDrawers/HasHandle in semantic_annotations.mixins
instead of part_whole.furniture_parts, so the old module name is mapped onto mixins.
Not for upstream PRs: upstream runs annotate_semantics.py directly.
"""
import os
import runpy
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHECKOUT = Path(os.environ.get("CRAM_CHECKOUT",
                               Path.home() / "Documents/Acramly_Forked/cognitive_robot_abstract_machine"))
sys.path[:0] = [str(p) for p in sorted(CHECKOUT.glob("*/src")) + sorted(CHECKOUT.glob("domain_models/*/src"))]

import semantic_digital_twin.semantic_annotations.part_whole as part_whole  # noqa: E402
from semantic_digital_twin.semantic_annotations import mixins  # noqa: E402

if not hasattr(part_whole, "__path__"):
    part_whole.__path__ = []
    sys.modules["semantic_digital_twin.semantic_annotations.part_whole.furniture_parts"] = mixins

os.chdir(REPO)
sys.argv = ["scripts/annotate_semantics.py"] + sys.argv[1:]
runpy.run_path(str(REPO / "scripts/annotate_semantics.py"), run_name="__main__")
