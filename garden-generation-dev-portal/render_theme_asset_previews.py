"""Render isolated asset previews using the cottage scene's meshes and materials."""
from math import cos, pi, sin
from pathlib import Path
from random import Random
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


def viola_stage(env, stage):
    """Build one stage of the compact, five-petalled viola used in the rose garden."""
    env["batches"].clear()
    ell, rod = env["ell"], env["rod"]
    petals = env["mat"]("Viola pale violet petals", (.63, .44, .85))
    throat = env["mat"]("Viola dark violet throat", (.30, .16, .53))
    rng = Random(25)
    for i in range((3, 7, 10, 12)[stage]):
        angle = i * 2.4
        x, y = cos(angle), sin(angle)
        spread = rng.uniform(.025, .09) + stage * .026
        z = rng.uniform(.04, .10)
        rod("Leaf stalk", (0, 0, .02), (x * spread, y * spread, z), .004, env["stemmat"])
        ell("Viola leaf", (x * spread, y * spread, z), (.027, .009, .043),
            env["leaflight"] if i % 3 == 0 else env["leaf"], (x, y, .3))
    for i in range((0, 0, 3, 5)[stage]):
        angle = i * 2.4
        x, y = .12 * cos(angle), .12 * sin(angle)
        z = rng.uniform(.15, .22)
        rod("Flower stem", (x / 3, y / 3, .03), (x, y, z), .005, env["stemmat"])
        if stage == 2:
            ell("Viola bud", (x, y, z), (.013, .010, .023), petals)
            continue
        for j in range(5):
            angle = j * 2 * pi / 5 + .15
            dx, dy = cos(angle), sin(angle)
            length = .029 if j == 3 else .023
            ell("Viola petal", (x + .023 * dx, y + .023 * dy, z - .012 * dy),
                (.015, .005, length), petals, (dx, dy, -.5 * dy))
        ell("Viola throat", (x, y - .005, z + .008), (.014, .011, .008), throat)
        ell("Viola eye", (x, y - .009, z + .013), (.006, .006, .004), env["yellow"])

    objects = []
    for (name, material), (vertices, faces) in env["batches"].items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        mesh.materials.append(bpy.data.materials[material])
        for face in mesh.polygons:
            face.use_smooth = True
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        objects.append(obj)
    return objects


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

    fixed_frame = [Vector((x, y, z)) for x in (-.25, .25) for y in (-.25, .25) for z in (0, .28)]
    for stage in range(4):
        objects = viola_stage(env, stage)
        render(scene, f"rose-viola-{stage}", objects, fixed_frame)
        for obj in objects:
            bpy.data.objects.remove(obj, do_unlink=True)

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
