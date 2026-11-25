"""Render the four turf catalogue cutouts using the garden's clump geometry."""
from pathlib import Path
import json
import runpy
from bpy_extras.object_utils import world_to_camera_view
import sys
from mathutils import Vector

tool=Path(__file__).resolve().parent
sys.path.insert(0,str(tool))
from cottage_turf import turf
env=runpy.run_path(str(tool/'original_scene.py'))
scene=env['bpy'].context.scene
for obj in scene.objects:
    if obj.type=='MESH': obj.hide_render=True
env['seedmat']=env['mat']('Grass seed',(.46,.30,.12))
ring=[(-.95,-.68),(.95,-.68),(.95,.68),(-.95,.68)]
patch=dict(ring=ring,triangles=[ring[:3],[ring[0],ring[2],ring[3]]])
env['box']('Soil sample',(0,0,.064),(1.90,1.36,.123),env['dirt'],.025)
camera=scene.camera
target=Vector((0,0,.14))
camera.location=target+Vector((12,-16,20))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale=2.64
scene.render.resolution_x=scene.render.resolution_y=320
scene.render.resolution_percentage=100
scene.cycles.samples=18
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA'
for stage in range(4):
    objs=turf(env,patch,0,stage,'Turf sample')
    scene.render.filepath=str(env['DEST']/f'cottage-turf-{stage}.png')
    env['bpy'].ops.render.render(write_still=True)
    for obj in objs: obj.hide_render=True


scene.view_layers[0].update()
anchor=world_to_camera_view(scene,camera,Vector((0,0,0)))
assets=env['DEST']
metadata=json.loads((assets/'stages.json').read_text())
metadata['lawn']=[dict(file=f'cottage-turf-{stage}.png',span=camera.data.ortho_scale,
                       anchor=[anchor.x,1-anchor.y]) for stage in range(4)]
(assets/'stages.json').write_text(json.dumps(metadata))
(assets.parent/'growth-sprites.js').write_text('globalThis.GardenSprites = '+json.dumps(metadata)+';')
