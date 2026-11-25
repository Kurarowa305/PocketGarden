"""Bake tested root offsets where mature Alchemilla covers a terrace corner at 45 degrees."""
import json
import runpy
from math import cos, sin, tau
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

tool = Path(__file__).resolve().parent
env = runpy.run_path(str(tool/'original_scene.py'))
scene = env['bpy'].context.scene
deps = env['bpy'].context.evaluated_depsgraph_get()
direction = Vector((.6,-.8,1)).normalized()
data = {'radii':[.12,.19,.26], 'directions':24, 'assets':{}}
plants = [u for u in env['units'] if u['species']=='alchemilla']
for u in plants[:4]:
    trees = [BVHTree.FromObject(obj,deps) for obj in scene.objects if obj.name.partition('.')[0]==u['id']]
    masks = []
    for radius in data['radii']:
        mask = 0
        for i in range(data['directions']):
            angle = tau*i/data['directions']
            start = Vector((u['x']-radius*cos(angle),u['y']-radius*sin(angle),.184))
            if any(tree.ray_cast(start,direction,1)[0] is not None for tree in trees):
                mask |= 1 << i
        masks.append(mask)
    data['assets'][u['id']]=masks
(tool/'corner-foliage.json').write_text(json.dumps(data,indent=2)+'\n')
