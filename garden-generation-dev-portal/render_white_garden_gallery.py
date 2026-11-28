"""Render the published gallery or arbitrary layout seeds passed after Blender's --."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from white_garden_layout import NATURAL, layout

ASSETS = ROOT / "web/assets/white-garden"
THEME = ROOT / "themes/white"


def build_scene(parts, rotation, seed, *, link=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    library = {}
    instances = []
    for kind, x, y, z, scale, angle in parts:
        if kind not in library:
            folder = ROOT/"themes/spring-natural" if kind in NATURAL else ASSETS
            with bpy.data.libraries.load(str(folder/f"{kind}.blend"), link=link) as (src,dst):
                dst.objects = ([kind] if kind in NATURAL else
                               [name for name in src.objects if name not in ("Studio backdrop","Camera","Area")])
            group = bpy.data.collections.new(kind)
            for obj in dst.objects:
                if obj.type == "MESH":
                    group.objects.link(obj)
            if not group.objects:
                raise ValueError(f"Empty {kind} collection")
            library[kind] = group
        inst = bpy.data.objects.new(kind,None)
        scene.collection.objects.link(inst)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = library[kind]
        inst.location = (x*math.cos(rotation)-y*math.sin(rotation),
                         x*math.sin(rotation)+y*math.cos(rotation),z)
        inst.rotation_euler.z = angle+rotation
        inst.scale = scale
        inst.empty_display_size = .15
        instances.append(inst)

    bpy.ops.object.camera_add(location=(10,-16,17.8))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((0,0,.30))-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 23.3
    scene.camera = camera
    scene.world = bpy.data.worlds.new("Soft summer light")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.74,.79,.71,1)
    bg.inputs["Strength"].default_value = .52
    bpy.ops.object.light_add(type="SUN")
    bpy.context.object.rotation_euler = (.56,-.48,-.50)
    bpy.context.object.data.energy = 2.4
    bpy.context.object.data.angle = .20
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene["layout_seed"] = str(seed)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    return scene, instances


def render(seed, output, images):
    garden = layout(seed)
    scene, _ = build_scene(garden.parts, garden.rotation, seed)
    output.mkdir(parents=True,exist_ok=True)
    images.mkdir(parents=True,exist_ok=True)
    scene.render.filepath = str(images/f"garden-{seed}.png")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output/f"garden-{seed}.blend"),compress=True,relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("seeds",nargs="*",type=int)
    parser.add_argument("--output",type=Path,help="Directory for newly generated scenes and previews")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    seeds = args.seeds or json.loads((THEME/"gallery-seeds.json").read_text())
    for seed in seeds:
        render(seed,args.output or THEME/"gardens",args.output or ASSETS)
