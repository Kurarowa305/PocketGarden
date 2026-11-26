"""Render the ten published mature gardens, or pass layout seeds after --."""
import json
import sys
from math import sin
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from spring_natural_layout import HALF, layout, path_center, path_width

THEME = ROOT / "themes/spring-natural"
SCENES = THEME / "gardens"


def build_scene(plan, units, *, link=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    library = {}

    def instance(kind, location=(0,0,0), scale=(1,1,1), angle=0):
        if kind not in library:
            with bpy.data.libraries.load(str(THEME / f"{kind}.blend"), link=link) as (src,dst):
                dst.objects = [kind]
            library[kind] = dst.objects[0].data
        obj = bpy.data.objects.new(kind, library[kind])
        scene.collection.objects.link(obj)
        obj.location, obj.scale, obj.rotation_euler.z = location, scale, angle
        return obj

    instance("soil",scale=(2*HALF/3,2*HALF/3,1))
    # Remap four lengths of the grass-fringed path onto one continuous centreline.
    for segment in range(4):
        obj = instance("path")
        obj.data = obj.data.copy()
        for v in obj.data.vertices:
            x,y,z = v.co
            t = (y+1)/2
            world_y = -HALF + 2*segment + 2*t
            offset = (x-.28*sin(t*5.5))/(.34+.055*sin(t*9))
            if z < .006 and (abs(y+1)<.0001 or abs(y-1)<.0001):
                offset = 1 if offset > 0 else -1
            v.co = (path_center(plan["path"],world_y) + offset*path_width(plan["path"],world_y),
                    world_y, z+.003)
        obj.data.update()
    bx,by,angle = plan["bench"]
    instance("bench",(bx,by,0),angle=angle)
    objects = {}
    for unit in units:
        obj = instance(unit["species"], (unit["x"],unit["y"],0),
                       (unit["scale"],)*3, unit["angle"])
        objects[unit["id"]] = obj

    target = Vector((0,0,.90))
    bpy.ops.object.camera_add(location=(7.8,-12.8,11.6))
    camera = bpy.context.object
    camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 12.2
    scene.camera = camera
    scene.world = bpy.data.worlds.new("Spring daylight")
    scene.world.color = (.66,.66,.66)
    bpy.ops.object.light_add(type='SUN')
    bpy.context.object.rotation_euler = (.45,-.60,-.35)
    bpy.context.object.data.energy = 2.2
    bpy.context.object.data.angle = .24
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene["layout_seed"] = str(plan["seed"])
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.color_type = "MATERIAL"
    bpy.context.preferences.filepaths.save_version = 0
    return scene, objects


def render(seed):
    plan = layout(seed)
    units = [dict(id=i, species=kind, x=x, y=y, scale=size, angle=angle)
             for i,(kind,x,y,size,angle) in enumerate(plan["plants"])]
    scene, _ = build_scene(plan, units)
    scene.render.filepath = str(ROOT / f"web/assets/spring-natural-garden-{seed}.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES/f"garden-{seed}.blend"),compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    seeds = ([int(value) for value in sys.argv[sys.argv.index("--")+1:]]
             if "--" in sys.argv else json.loads((THEME/"gallery-seeds.json").read_text()))
    SCENES.mkdir(parents=True,exist_ok=True)
    for seed in seeds:
        render(seed)
