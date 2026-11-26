"""Render isolated asset previews using the cottage scene's meshes and materials."""
from pathlib import Path
import runpy
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "web" / "assets"
sys.path.insert(0, str(ROOT))

from cottage_paving import build_paving
from render_cottage_ground import build_ground


def meshes_with_prefix(scene, *prefixes):
    return [obj for obj in scene.objects if obj.type == "MESH" and obj.name.startswith(prefixes)]


def paving_plan(style):
    a, b, c, d = (-1.15, -1.45), (1.15, -1.45), (1.15, 1.45), (-1.15, 1.45)
    return {
        "pavement": [(a, b, c), (a, c, d)],
        "pavedArea": 2.3 * 2.9,
        "tileExtent": 5,
        "paving": style,
    }


def render(scene, filename, objects, frame=None):
    if not objects:
        raise ValueError(f"No preview geometry for {filename}")
    visible = set(objects)
    for obj in scene.objects:
        if obj.type == "MESH":
            obj.hide_render = obj not in visible

    camera = scene.camera
    view_rotation = camera.rotation_euler.to_quaternion()
    bpy.context.view_layer.update()
    corners = frame or [obj.matrix_world @ Vector(corner) for obj in objects for corner in obj.bound_box]
    view_points = [view_rotation.inverted() @ corner for corner in corners]
    lower = Vector(tuple(min(point[i] for point in view_points) for i in range(3)))
    upper = Vector(tuple(max(point[i] for point in view_points) for i in range(3)))
    camera.location = view_rotation @ ((lower + upper) / 2 + Vector((0, 0, 24)))
    camera.data.ortho_scale = max((upper - lower)[:2]) * 1.18

    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 256
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(OUT / f"{filename}.png")
    bpy.ops.render.render(write_still=True)


def main():
    env = runpy.run_path(str(ROOT / "original_scene.py"))
    scene = bpy.context.scene
    for name, prefixes in {
        "soil-base": ("Square earth", "Warm visible", "Dark planting"),
        "limestone-edge": ("Border limestone edging",),
        "stone-wall": ("Old limestone wall", "Wall coping"),
        "arbor": ("Arbor ", "Trellis "),
        "bench": ("Bench ",),
        "terracotta-pots": ("Terracotta pots", "Terracotta rims", "Potting soil"),
    }.items():
        objects = meshes_with_prefix(scene, *prefixes)
        if name == "limestone-edge":
            objects = [obj for obj in objects if obj.location.x > 0 and abs(obj.location.y) < 1.3]
        elif name == "stone-wall":
            objects = [obj for obj in objects if abs(obj.location.x) < 1.4]
        elif name == "terracotta-pots":
            # Isolate the larger pot and its soil to make both visible at thumbnail size.
            for obj in objects:
                mesh = bmesh.new()
                mesh.from_mesh(obj.data)
                bmesh.ops.delete(mesh, geom=[vert for vert in mesh.verts if vert.co.x < 0],
                                 context="VERTS")
                mesh.to_mesh(obj.data)
                mesh.free()
        render(scene, f"cottage-asset-{name}", objects)

    bricks = [obj for obj in meshes_with_prefix(scene, "Brick | circular garden walk")
              if obj.location.y < -2.65 and abs(obj.location.x) < 1.4]
    render(scene, "rose-asset-brick-edge", bricks)

    for style in ("brick", "stone", "gravel"):
        build_paving(env, paving_plan(style))
        objects = meshes_with_prefix(scene, "Garden walk and forecourt")
        render(scene, f"cottage-asset-paving-{style}", objects)
        bpy.data.objects.remove(objects[0], do_unlink=True)

    plan = paving_plan("stone") | {
        "version": 2, "partitionRules": 4, "branch": "interior", "seed": 0,
        "routes": [[(0, -4.9), (0, 2.8)]], "paths": [[(0, -4.9), (0, 2.8)]],
        "lawn": None,
    }
    for kind, prefixes in {
        "pavilion": ("Oak post", "Pavilion ", "Pitched roof", "Roof ridge"),
        "shed": ("Potting shed", "Painted timber", "Shed door", "Door latch",
                 "Window frame", "Window pane", "Pitched roof", "Roof ridge"),
        "well": ("Oak post", "Well ", "Pitched roof", "Roof ridge"),
        "bath": ("Stone plinth", "Stone pedestal", "Birdbath "),
    }.items():
        existing = set(scene.objects)
        build_ground(env, [], plan | {"focal": kind})
        render(scene, f"cottage-asset-{kind}", meshes_with_prefix(scene, *prefixes))
        for obj in set(scene.objects) - existing:
            bpy.data.objects.remove(obj, do_unlink=True)


if __name__ == "__main__":
    main()
