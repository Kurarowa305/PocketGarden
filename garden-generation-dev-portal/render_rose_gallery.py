"""Render mature rose layouts with Blender. Pass integer seeds after -- to render a subset."""
import json
from math import atan2, cos, hypot, pi, sin
from pathlib import Path
from random import Random
import runpy
import subprocess
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from cottage_paving import build_paving
from portal_previews import transparent_background
from build_rose_candidates import Plant, WHORLS

THEME = ROOT / "themes/spring-rose"


def setup():
    env = runpy.run_path(str(ROOT / "original_scene.py"))
    scene = bpy.context.scene
    prototypes = {}
    keep = ("Square earth","Warm visible","Dark planting","Arbor ","Trellis ","Studio floor","Border limestone edging","Front border edging","Bench ")
    for obj in list(scene.objects):
        if obj.type == "MESH" and not obj.name.startswith(keep):
            bpy.data.objects.remove(obj, do_unlink=True)
    for i in range(25):
        env["box"]("Rear limestone edging",(-4.8+i*.4,4.99,.17),
                   (.37,.16,.19),env["stones"][i%3],.035)
    scene.render.resolution_x = scene.render.resolution_y = 1080
    scene.cycles.samples = 12
    return env, prototypes


def trained_climber(collection, side, seed, mature_height=None):
    """Bend the mature flowering canes up the post and over its half of the crown."""
    source = collection.objects[0]
    mesh = source.data.copy()
    coords = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get("co", coords)
    spread, depth, z = coords.reshape(-1,3).T.copy()
    # Measure height along the cane, then follow the same ellipse as the arbor.
    distance = z / (mature_height or z.max()) * 3.78
    turn = np.clip((distance-2.36)/1.42, 0, 1) * np.pi/2
    x = side*((1.03+depth)*np.cos(turn)-1.03)
    y = spread*.76
    height = np.minimum(distance,2.36) + (.58+depth)*np.sin(turn)
    mesh.vertices.foreach_set("co",np.column_stack((x,y,height)).astype(np.float32).ravel())
    trained = bpy.data.collections.new(collection.name+" trained "+str(side))
    trained.objects.link(bpy.data.objects.new(trained.name,mesh))
    if mature_height is not None:
        mesh.update()
        return trained
    # Replace the library flower heads with blossoms sampled on this plant's vines.
    edit = bmesh.new()
    edit.from_mesh(mesh)
    petals = [face for face in edit.faces if face.material_index >= 3]
    bmesh.ops.delete(edit,geom=petals,context='FACES')
    edit.to_mesh(mesh)
    edit.free()
    mesh.update()
    # Flowering laterals sit outside the rafters so the canopy is visible from above.
    colour = source.name.split("-")[1]
    growth = Plant(seed)
    rng = growth.rng
    for row in range(5):
        offset = (row-2)*.14 + rng.uniform(-.045,.045)
        phase = rng.uniform(0,2*pi)
        runner = []
        for j in range(36):
            t = j/35
            bend = max(0,(t-.58)/.42)*pi/2
            runner.append(Vector((side*(1.17*cos(bend)-1.03),
                                  offset+.062*sin(10*t+phase),
                                  min(1,t/.58)*2.36+.83*sin(bend))))
        growth.cane(runner,.014)
        for j in range(1,len(runner)):
            point = runner[j-1].lerp(runner[j],rng.random())
            for sign in (-1,1):
                growth.leaf(point,phase+j*2.4+sign*.85,rng.uniform(.15,.23))
        for _ in range(rng.randint(4,8)):
            distance = rng.uniform(.25,.99)*(len(runner)-1)
            j = int(distance)
            stem = runner[j].lerp(runner[j+1],distance-j)
            tip = stem+Vector((side*.04,rng.uniform(-.07,.07),rng.uniform(.045,.105)))
            growth.cane([stem,tip],.004)
            growth.flower(tip,rng.uniform(.081,.115),WHORLS[colour][2],rng.uniform(.5,1.2),.025)
    tips = bpy.data.meshes.new("Flowering laterals")
    tips.from_pydata(growth.vertices,[],growth.faces)
    for material in mesh.materials:
        tips.materials.append(material)
    tips.polygons.foreach_set("material_index",growth.indices)
    tips.polygons.foreach_set("use_smooth",[True]*len(growth.faces))
    tips.update()
    trained.objects.link(bpy.data.objects.new(tips.name,tips))
    return trained


def build_ground(env, plan):
    scene = bpy.context.scene
    bench = plan["bench"]
    transform = (Matrix.Translation((bench["x"],bench["y"],.064))
                 @ Matrix.Rotation(bench["angle"],4,"Z")
                 @ Matrix.Translation((0,-4.06,0)))
    for obj in list(scene.objects):
        if obj.name.startswith("Bench "):
            copy = obj.copy()
            copy.matrix_world = transform @ obj.matrix_world
            scene.collection.objects.link(copy)
            copy.hide_render = copy.hide_viewport = False
            obj.hide_render = obj.hide_viewport = True
    frames = [obj for obj in scene.objects if obj.name.startswith(("Arbor ","Trellis "))]
    # The template is centred on y=3.27. Its crown mesh has world-space vertices.
    for obj in frames:
        for x,y,angle in plan["arches"]:
            copy = obj.copy()
            copy.matrix_world = (Matrix.Translation((x,y,0)) @ Matrix.Rotation(angle,4,"Z")
                                 @ Matrix.Translation((0,-3.27,0)) @ obj.matrix_world)
            scene.collection.objects.link(copy)
            copy.hide_render = copy.hide_viewport = False
        obj.hide_render = obj.hide_viewport = True
    build_paving(env,plan["paving"])
    rng = Random(plan["seed"])
    bricks = plan["bricks"]
    for (x,y),(u,v) in zip(bricks, bricks[1:] + bricks[:1]):
        dx,dy = u-x,v-y
        env["box"]("Brick bed edge",(x+dx/2,y+dy/2,.19),
                   (hypot(dx,dy)-.015,.16,.13),rng.choice(env["bricks"]),.02,atan2(dy,dx))


def load_model(models, name):
    if name not in models:
        with bpy.data.libraries.load(str(THEME/"plants"/(name+".blend"))) as (_, data):
            data.collections = [name]
        models[name] = data.collections[0]
    return models[name]


def plant_collection(models, plant, seed, stage_suffix=""):
    key = plant["species"] if "species" in plant else plant["asset"]
    model = "rose-foliage-"+key if key in ("alchemilla","boxwood") else key
    collection = load_model(models, model+stage_suffix)
    if key.endswith("-climber"):
        side = plant["archSide"]
        pattern = (3.24,3.97,4.70)[plant["archIndex"]]
        mature_height = None
        if stage_suffix:
            mature_height = max(v.co.z for v in load_model(models,model).objects[0].data.vertices)
        return trained_climber(collection,side,f"{seed}:{side}:{pattern}",mature_height)
    return collection


def instance_plant(plant, collection):
    obj = bpy.data.objects.new(collection.name,None)
    obj.instance_type = "COLLECTION"
    obj.instance_collection = collection
    obj.location = (plant["x"],plant["y"],.12)
    obj.rotation_euler.z = plant["angle"]
    obj.scale = (plant["scale"],)*3
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_scene(env, prototypes, plan):
    build_ground(env, plan)
    for plant in plan["plants"]:
        instance_plant(plant, plant_collection(prototypes, plant, plan["seed"]))


def render_growth(output, config, simulation):
    env, models = setup()
    ground = config["groundPlan"]
    build_ground(env, ground)
    scene = bpy.context.scene
    last_stage = {p["id"]:len(p["stages"])-1 for p in config["plants"]}
    instances = {}
    for day in simulation["days"]:
        index = day["day"]
        status = dict(state="rendering",day=index,message=f"{index}ステップ目の庭をレンダリングしています（0〜7ステップ）。")
        temporary = output/"status.tmp"
        temporary.write_text(json.dumps(status))
        temporary.replace(output/"status.json")
        for plant in day["plants"]:
            key, stage = plant["id"], plant["stage"]
            if stage < 0 or (key in instances and instances[key][0] == stage):
                continue
            suffix = "" if stage == last_stage[plant["species"]] else f"-stage-{stage}"
            collection = plant_collection(models, plant, ground["seed"], suffix)
            if key in instances:
                obj = instances[key][1]
                obj.instance_collection = collection
            else:
                obj = instance_plant(plant,collection)
            instances[key] = (stage,obj)
        scene.render.filepath = str(output/f"day-{index}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output/"garden.blend"),compress=True)


def main():
    seeds = ([int(arg) for arg in sys.argv[sys.argv.index("--")+1:]] if "--" in sys.argv
             else json.loads((THEME/"gallery-seeds.json").read_text()))
    env, prototypes = setup()
    scene = bpy.context.scene
    transparent_background(scene, "Studio floor")
    for seed in seeds:
        before = set(scene.objects)
        plan = json.loads(subprocess.check_output(["python3",str(ROOT/"rose_layout.py"),str(seed)]))
        build_scene(env,prototypes,plan)
        scene.render.filepath = str(ROOT/"web/assets"/f"rose-garden-{seed}.png")
        bpy.ops.render.render(write_still=True)
        for obj in set(scene.objects)-before:
            collection = obj.instance_collection
            bpy.data.objects.remove(obj,do_unlink=True)
            if collection and collection not in prototypes.values() and not collection.users:
                for part in list(collection.objects):
                    mesh = part.data
                    bpy.data.objects.remove(part,do_unlink=True)
                    bpy.data.meshes.remove(mesh)
                bpy.data.collections.remove(collection)


if __name__ == "__main__":
    main()
