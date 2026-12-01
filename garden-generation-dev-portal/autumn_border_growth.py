"""Blender stage geometry shared by the day renderer and plant catalogue."""
import json
from pathlib import Path
import sys
from math import tau

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from build_autumn_border import MODELS, build_scene
from build_spring_natural import UP, blade, branch, direction, parts, petal
from growth_web import write_status
from portal_previews import render_stage_tiles

GREEN = (.10,.21,.06)
BUDS = {
    "colchicum": (.67,.32,.69), "saffron": (.48,.24,.61), "aster": (.43,.25,.58),
    "sedum": (.50,.18,.28), "rudbeckia": (.85,.45,.035), "echinacea": (.61,.24,.36),
    "anemone": (.82,.79,.68), "dahlia": (.57,.16,.06), "helenium": (.60,.19,.04),
    "cosmos": (.64,.22,.43), "marigold": (.81,.29,.03), "viola": (.53,.37,.67),
    "petunia": (.62,.28,.53),
}


def juvenile(spec, stage, mature):
    """Build a shared, root-centred juvenile mesh in the mature asset's units."""
    kind, habit = spec["id"], spec["habit"]
    width, _, height = mature.dimensions
    spread = width * (.09,.23,.36)[stage]
    h = height * (.15,.39,.70)[stage]
    parts.clear()
    shoots = (4,12,25)[stage] if habit == "grass" else (2,5,9)[stage]
    for i in range(shoots):
        a = i*2.4
        root = direction(a)*spread*.25
        top = root + direction(a)*spread*.69 + UP*h*(.72+.28*((i*7)%11)/10)
        if habit == "grass":
            blade(root,a,spread,.008*width,top.z,h*.21,GREEN)
            if stage == 2 and i%3 == 0:
                branch(root,top,.002,.001,GREEN)
                blade(top,a,.02*width,.004*width,.08*h,.004,(.45,.37,.16))
            continue
        stalk = (.19,.12,.064) if habit == "shrub" else GREEN
        branch(root,top,.007*height,.003*height,stalk)
        if habit != "bulb" or kind == "saffron":
            leaf = (.32,.19,.054) if habit=="shrub" and stage==2 else GREEN
            for j in range(2+stage*2):
                node = root.lerp(top,.16+.105*j)
                blade(node,a+j*2.4,spread*.46,spread*(.025 if kind in ("cosmos","saffron") else .11),
                      h*.09,h*.026,leaf)
        if stage == 2 and habit in ("bulb","flower"):
            for j in range(5):
                petal(top,UP,j*tau/5,.016*height,.010*height,.047*height,BUDS[kind])

    vertices, faces, indices, materials = [], [], [], []
    for (_,color),(points,polys) in parts.items():
        mat = bpy.data.materials.get(str(color)) or bpy.data.materials.new(str(color))
        mat.diffuse_color = (*color,1)
        offset = len(vertices)
        vertices.extend(points)
        faces.extend(tuple(offset+j for j in face) for face in polys)
        indices.extend([len(materials)]*len(polys))
        materials.append(mat)
    mesh = bpy.data.meshes.new(f"{kind}-stage-{stage+1}")
    mesh.from_pydata(vertices,[],faces)
    for mat in materials:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index",indices)
    obj = bpy.data.objects.new(mesh.name,mesh)
    col = bpy.data.collections.new(mesh.name)
    col.objects.link(obj)
    parts.clear()
    return col


def render_days(output, record, simulation):
    objects = {}
    scene = build_scene(record["layoutSeed"],objects)
    specs = {p["id"]:p for p in record["config"]["plants"]}
    stages = {}
    for slot in simulation["layout"]:
        obj = objects[slot["id"]]
        kind = slot["species"]
        if kind not in stages:
            full = obj.instance_collection
            stages[kind] = [juvenile(specs[kind],i,full.objects[0]) for i in range(3)] + [full]
    for day in simulation["days"]:
        n = day["day"]
        write_status(output,state="rendering",day=n,message=f"{n}ステップ目の庭を描画しています。")
        for plant in day["plants"]:
            obj = objects[plant["id"]]
            stage = plant["stage"]
            obj.hide_render = obj.hide_viewport = stage < 0
            if stage >= 0:
                obj.instance_collection = stages[plant["species"]][stage]
        scene.render.filepath = str(output/f"day-{n}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"garden.blend"),compress=True)


def catalogue(spec):
    kind = spec["id"]
    bpy.ops.wm.open_mainfile(filepath=str(MODELS/f"{kind}.blend"))
    scene = bpy.context.scene
    full = scene.objects[kind]
    camera = scene.camera
    cell = camera.data.ortho_scale
    right = camera.rotation_euler.to_quaternion() @ Vector((1,0,0))
    for i in range(3):
        obj = bpy.data.objects.new(f"{kind}-preview-{i}",None)
        scene.collection.objects.link(obj)
        obj.instance_type = 'COLLECTION'
        obj.instance_collection = juvenile(spec,i,full)
        obj.location = right*(i-3)*cell
    camera.location -= right*1.5*cell
    camera.data.ortho_scale = 4*cell
    render_stage_tiles(scene, ROOT/f"web/assets/autumn-border-{kind}", 4)


if __name__ == "__main__":
    for species in json.loads((MODELS/"growth.json").read_text())["plants"]:
        catalogue(species)
