"""Use the same growth stages in the White Garden viewer and catalogue."""
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from growth_web import write_status
from render_white_garden_gallery import ASSETS, build_scene
from white_garden_layout import NATURAL
from white_garden_unclipped import natural_stage
from portal_previews import render_stage_tiles, transparent_background

SIZES = (.23,.48,.76,1)
FLOWERS = {"rose","delphinium","geranium"}
HEDGES = {"yew","low-yew","ring"}


def stage_collection(kind, mature, stage, cache):
    if stage < 3 and (kind in HEDGES or kind == "lawn"):
        key = kind, stage
        if key not in cache:
            cache[key] = natural_stage(kind,stage)
        return cache[key]
    if kind not in FLOWERS or stage == 3:
        return mature
    key = kind, stage == 2
    if key in cache:
        return cache[key]
    group = bpy.data.collections.new(kind+(" first flowers" if stage==2 else " foliage"))
    for obj in mature.objects:
        clone = obj.copy()
        clone.data = obj.data.copy()
        petals = {i for i,mat in enumerate(clone.data.materials)
                  if mat.name.startswith(("Ivory petal","Cream petal","Pollen"))}
        edit = bmesh.new()
        edit.from_mesh(clone.data)
        hidden = [f for f in edit.faces if f.material_index in petals
                  and (stage<2 or f.calc_center_median().x>0)]
        bmesh.ops.delete(edit,geom=hidden,context="FACES")
        edit.to_mesh(clone.data)
        edit.free()
        group.objects.link(clone)
    cache[key] = group
    return group


def apply_stage(obj, kind, mature, scale, stage, cache):
    obj.hide_render = obj.hide_viewport = stage < 0
    if stage < 0:
        return
    factor = SIZES[stage]
    factors = (1,1,1) if kind in HEDGES or kind == "lawn" else (factor,)*3
    obj.scale = tuple(s*f for s,f in zip(scale,factors))
    obj.instance_collection = stage_collection(kind,mature,stage,cache)


def render_days(output, record, simulation):
    plan = record["config"]["groundPlan"]
    scene, instances = build_scene(plan["parts"],plan["rotation"],plan["seed"],link=False)
    units = {f"plant-{i}":(obj,obj.instance_collection,tuple(obj.scale))
             for i,obj in enumerate(instances)}
    cache = {}
    for day in simulation["days"]:
        n = day["day"]
        write_status(output,state="rendering",day=n,message=f"{n}ステップ目の庭を描画しています。")
        for plant in day["plants"]:
            obj,mature,scale = units[plant["id"]]
            apply_stage(obj,plant["species"],mature,scale,plant["stage"],cache)
        scene.render.filepath = str(output/f"day-{n}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"garden.blend"),compress=True)


def render_catalogue_stages(kind):
    bpy.ops.wm.open_mainfile(filepath=str(ASSETS/f"{kind}.blend"))
    scene = bpy.context.scene
    mature = bpy.data.collections.new(kind+" mature")
    for obj in list(scene.objects):
        if obj.type=="MESH" and obj.name!="Studio backdrop":
            for group in list(obj.users_collection):
                group.objects.unlink(obj)
            mature.objects.link(obj)
    camera = scene.camera
    cell = camera.data.ortho_scale
    right = camera.rotation_euler.to_quaternion() @ Vector((1,0,0))
    cache = {}
    for stage in range(4):
        obj = bpy.data.objects.new(f"{kind}-{stage}",None)
        scene.collection.objects.link(obj)
        obj.instance_type = "COLLECTION"
        obj.location = right*((stage-1.5)*cell)
        apply_stage(obj,kind,mature,(1,1,1),stage,cache)
    camera.data.ortho_scale = 4*cell
    scene.cycles.samples = 10
    transparent_background(scene, "Studio backdrop")
    render_stage_tiles(scene, ASSETS / kind, len(SIZES))


if __name__ == "__main__":
    for plant in json.loads((ROOT/"themes/white/mature-growth.json").read_text())["plants"]:
        if plant["id"] not in NATURAL:
            render_catalogue_stages(plant["id"])
