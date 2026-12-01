"""Daily plant geometry and catalogue previews for the spring natural garden."""
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from render_spring_natural_gallery import THEME, build_scene
from spring_natural_layout import LOW, TALL
from portal_previews import render_stage_tiles, transparent_background

STAGE_SCALE = (.23, .48, .76, 1.0)


def stage_mesh(kind, mature, stage, cache):
    if kind not in LOW + TALL or stage == 3:
        return mature
    # Keep green stems/leaves as a shared juvenile mesh; open half the patch at stage 2.
    key = (kind, stage == 2)
    if key not in cache:
        green = set()
        for i, mat in enumerate(mature.materials):
            r, g, b, _ = mat.diffuse_color
            if g > r and g > b:
                green.add(i)
        edit = bmesh.new()
        edit.from_mesh(mature)
        hidden = [face for face in edit.faces if face.material_index not in green
                  and (stage < 2 or face.calc_center_median().x > 0)]
        bmesh.ops.delete(edit, geom=hidden, context='FACES')
        data = mature.copy()
        edit.to_mesh(data)
        edit.free()
        data.update()
        cache[key] = data
    return cache[key]


def render_days(output, record, simulation):
    from growth_web import write_status
    scene, objects = build_scene(record["config"]["groundPlan"], simulation["layout"], link=False)
    mature = {unit["species"]: objects[unit["id"]].data for unit in simulation["layout"]}
    cache = {}
    for day in simulation["days"]:
        n = day["day"]
        write_status(output, state="rendering", day=n, message=f"{n}ステップ目の庭を描画しています。")
        for unit in day["plants"]:
            obj = objects[unit["id"]]
            stage = unit["stage"]
            obj.hide_render = obj.hide_viewport = stage < 0
            if stage < 0:
                continue
            kind = unit["species"]
            obj.data = stage_mesh(kind, mature[kind], stage, cache)
            obj.scale = (unit["scale"] * STAGE_SCALE[stage],) * 3
        scene.render.filepath = str(output / f"day-{n}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "garden.blend"), compress=True)


def render_catalogue_stages(kind):
    bpy.ops.wm.open_mainfile(filepath=str(THEME / f"{kind}.blend"))
    scene = bpy.context.scene
    plant = scene.objects[kind]
    camera = scene.camera
    cell = camera.data.ortho_scale
    right = camera.rotation_euler.to_quaternion() @ Vector((1,0,0))
    cache = {}
    for stage, scale in enumerate(STAGE_SCALE[:-1]):
        obj = bpy.data.objects.new(f"{kind}-{stage}", stage_mesh(kind, plant.data, stage, cache))
        scene.collection.objects.link(obj)
        obj.location = plant.location + right * (stage-3) * cell
        obj.scale = (scale,) * 3
    camera.location -= right * cell * 1.5
    camera.data.ortho_scale = 4 * cell
    transparent_background(scene)
    render_stage_tiles(scene, ROOT / "web" / "assets" / f"spring-natural-{kind}", len(STAGE_SCALE))


if __name__ == "__main__":
    for species in json.loads((THEME/"growth.json").read_text())["plants"]:
        render_catalogue_stages(species["id"])
