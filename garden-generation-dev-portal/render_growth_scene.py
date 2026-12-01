"""Render each requested growth day as a real, complete Blender scene."""
import sys, json, runpy, random
from pathlib import Path
TOOL=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
output=Path(args[0]).resolve()
portal_preview='--portal-preview' in args[1:]
simulation=json.loads((output/'simulation.json').read_text())
record=json.loads((output/'input.json').read_text())
if record['theme'] == 'autumn-border':
 sys.path.insert(0, str(TOOL))
 from autumn_border_growth import render_days
 render_days(output, record, simulation)
 sys.exit(0)
if record['theme'] == 'early-summer-white':
 sys.path.insert(0, str(TOOL))
 from white_garden_growth import render_days
 render_days(output,record,simulation)
 sys.exit(0)
if record['theme'] == 'spring-natural':
 sys.path.insert(0, str(TOOL))
 from spring_natural_growth import render_days
 render_days(output, record, simulation)
 sys.exit(0)
if record['theme'] == 'spring-rose':
 sys.path.insert(0, str(TOOL))
 from render_rose_gallery import render_growth
 render_growth(output, record['config'], simulation)
 sys.exit(0)
if record['theme'] in ('white','autumn'):
 runpy.run_path(str(TOOL/'render_collection_theme.py'),run_name='__main__')
 sys.exit(0)
# Reconstruct original geometry, including its fixed per-plant random details.
env=runpy.run_path(str(TOOL/'original_scene.py'))
bpy=env['bpy'];scene=bpy.context.scene
scene.render.resolution_x=1024;scene.render.resolution_y=1024
scene.render.resolution_percentage=100
scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=False
scene.render.use_border=False
scene.render.use_compositing=False
sys.path.insert(0, str(TOOL))
if portal_preview:
 from portal_previews import transparent_background
 transparent_background(scene, "Studio floor")
from cottage_species import SPECIES, draw
from cottage_layout import place_meshes
ground = record['config'].get('groundPlan')
lawn_mask = None
if ground:
 from render_cottage_ground import build_ground
 lawn_mask = build_ground(env, simulation['layout'], ground)
else:
 place_meshes(scene, env['units'], simulation['layout'], record['config'].get('arborOffset', 0))
original={unit['id']:[o for o in scene.objects if o.name==unit['id'] or o.name.startswith(unit['id']+'.')] for unit in simulation['layout']}
assert set(original)=={p['id'] for p in simulation['layout']}
assert all(original.values())
if lawn_mask is None:
 env['batches'].clear()
 env['seedmat']=env['mat']('Seed',(.47,.24,.10))
 env['colors']={key:env[color] for key,color in dict(delphinium='blue',foxglove='fox',salvia='purple',nepeta='lilac',geranium='purple',alchemilla='lime',orlaya='white',rose='pinklight',mock='white',climber='pink',potted='white').items()}
 exec((TOOL/'growth_geometry.py').read_text(),env)
plants={p['id']:p for p in record['config']['plants']}
if lawn_mask is not None:
 from cottage_mature import load_growth_stages
 species = {unit['species'] for unit in simulation['layout']}
 stages = load_growth_stages(species, lawn_mask, ground['tileExtent'])
 for key in species:
  for index in range(len(plants[key]['stages'])-1):
   if (key,index) not in stages:
    raise ValueError(f'Missing cottage stage {key} {index}')
 mature = {key:objects[0].instance_collection for key,objects in original.items()}
def status(**fields):
 temporary=output/'status.tmp'
 temporary.write_text(json.dumps(fields,ensure_ascii=False));temporary.replace(output/'status.json')
for day in simulation['days']:
 if portal_preview and day['day'] not in (0,2,4,7):
  continue
 status(state='rendering',day=day['day'],message=f"{day['day']}ステップ目の3Dシーンをレンダリングしています（0〜7ステップ）。")
 temporary_objects=[]
 for unit in day['plants']:
  final=unit['stage']==len(plants[unit['species']]['stages'])-1
  if lawn_mask is not None:
   stage = unit['stage']
   for ob in original[unit['id']]:
    ob.hide_render = ob.hide_viewport = stage < 0
    if stage >= 0:
     ob.instance_collection = mature[unit['id']] if final else stages[unit['species'],stage]
   continue
  for ob in original[unit['id']]:
   ob.hide_render=not final
   ob.hide_viewport=not final
  if unit['stage']<0 or final:continue
  random.seed(record['seed']+int(unit['id'].split('-')[-1]))
  if ground and ground.get('version')==2 and unit['species']=='lawn':
   from cottage_turf import turf
   temporary_objects.extend(turf(env,ground['lawn'],ground['seed'],unit['stage'],'Growing turf'))
   continue
  if ground and unit['species']=='lawn':
   from cottage_ground import in_lawn, near_segment, rounded
   routes=[rounded(path) for path in ground['routes']]
   for lawn in ground['lawns']:
    x,y,a,b,_,_=lawn
    for _ in range(int(a*b*(12+20*unit['stage']))):
     px=x+random.uniform(-max(a,b),max(a,b));py=y+random.uniform(-max(a,b),max(a,b))
     if in_lawn(px,py,lawn) and not any(near_segment(px,py,v,w,.55) for path in routes for v,w in zip(path,path[1:])):
      env['ell']('Grass', (px-unit['x'],py-unit['y'],0), (.027,.024,.018+unit['stage']*.009), env['grass2'] if unit['stage'] else env['seedmat'])
  elif unit['species'] in SPECIES:
   draw(env,unit['species'],unit['stage'],len(plants[unit['species']]['stages'])-1,unit.get('archSide',-1))
  else:
   env['build'](plants[unit['species']],unit['stage'])
  for (name,material),(verts,faces) in env['batches'].items():
   mesh=bpy.data.meshes.new('Growth '+name);mesh.from_pydata(verts,[],faces);mesh.materials.append(bpy.data.materials[material]);mesh.update()
   ob=bpy.data.objects.new('Growth '+unit['id'],mesh);scene.collection.objects.link(ob)
   ob.location=(unit['x'],unit['y'],unit['z']);ob.scale=(unit['scale'],)*3
   for face in mesh.polygons:face.use_smooth=True
   temporary_objects.append(ob)
  env['batches'].clear()
 scene.render.filepath=str(output/f"day-{day['day']}.png")
 bpy.ops.render.render(write_still=True)
 if day['day']==7 and not portal_preview:
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(output/'garden.blend'))
 for ob in temporary_objects:
  mesh=ob.data;bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(mesh)
 print('DAY_RENDERED',day['day'],flush=True)
