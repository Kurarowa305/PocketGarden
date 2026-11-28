"""Render the published autumn gallery, or pass unsigned layout seeds after --."""
import json
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from build_autumn_border import build_scene

THEME = ROOT / "themes/autumn-border"


def render(seed):
    scene = build_scene(seed)
    scene.render.filepath = f"//../../../web/assets/autumn-border-garden-{seed}.png"
    directory = THEME / "gardens"
    directory.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(directory/f"garden-{seed}.blend"),
                                compress=True, relative_remap=False)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    seeds = ([int(v) for v in sys.argv[sys.argv.index("--")+1:]] if "--" in sys.argv
             else json.loads((THEME/"gallery-seeds.json").read_text()))
    for seed in seeds:
        render(seed)
