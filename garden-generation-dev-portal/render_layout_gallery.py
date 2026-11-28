"""Render the procedural cottage gallery, including seed zero and its unplanted base."""
import json, subprocess
import runpy
import sys
from pathlib import Path

import bpy

tool = Path(__file__).resolve().parent
sys.path.insert(0, str(tool))
from render_cottage_ground import build_ground
from portal_previews import transparent_background

seeds = [int(arg) for arg in sys.argv[sys.argv.index("--")+1:]] if "--" in sys.argv else [0]+json.loads((tool/"gallery-seeds.json").read_text())

for seed in seeds:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    env = runpy.run_path(str(tool / 'original_scene.py'))
    env['bpy'].data.orphans_purge(do_recursive=True)
    scene = env['bpy'].context.scene
    scene.render.resolution_x = scene.render.resolution_y = 1024
    scene.cycles.samples = 32
    transparent_background(scene, "Studio floor")
    config=json.loads(subprocess.check_output(['python3',str(tool/'procedural_cottage.py'),str(seed)]))
    layout, ground = config['layout'], config['groundPlan']
    build_ground(env, layout, ground)
    scene.render.filepath = str(env['DEST'] / f'cottage-procedural-{seed}.png')
    env['bpy'].ops.render.render(write_still=True)
    if seed==0:
        ids={u['id'] for u in layout}
        for obj in scene.objects:
            if obj.name.partition('.')[0] in ids: obj.hide_render=True
        scene.render.filepath=str(env['DEST']/'cottage-procedural-base.png')
        env['bpy'].ops.render.render(write_still=True)
    print('Completed layout', seed, flush=True)

if '--' not in sys.argv:
    subprocess.run(['python3', str(tool/'layout_overview.py')], check=True)
    subprocess.run(['python3', str(tool/'update_cottage_gallery.py')], check=True)
