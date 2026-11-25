"""Render original collection-based gardens with per-instance growth stages."""
import bpy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collection_theme import load_theme,stage_collection
output=Path(sys.argv[sys.argv.index('--')+1]).resolve()
record=json.loads((output/'input.json').read_text());simulation=json.loads((output/'simulation.json').read_text())
units,records=load_theme(record['theme'])
assert {p['id'] for p in units}=={p['id'] for p in simulation['layout']}
for expected,actual in zip(record['config']['layout'],units):
 assert all(expected[k]==actual[k] for k in ['id','species','objectName','x','y','z','scale','rotation'])
scene=bpy.context.scene;scene.render.resolution_x=1024;scene.render.resolution_y=1024;scene.render.resolution_percentage=100
scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.render.film_transparent=False;scene.render.use_border=False;scene.render.use_compositing=False
plants={p['id']:p for p in record['config']['plants']};variants={}
for name,(col,bare) in records.items():
 for stage in range(len(plants[name]['stages'])):variants[name,stage]=stage_collection(col,stage,len(plants[name]['stages']))
for day in simulation['days']:
 temp=output/'status.tmp';temp.write_text(json.dumps(dict(state='rendering',day=day['day'],message=f"{day['day']}日目の3Dシーンをレンダリングしています（0〜7日目）。"),ensure_ascii=False));temp.replace(output/'status.json')
 for plant in day['plants']:
  ob=bpy.data.objects[plant['objectName']];ob.hide_render=plant['stage']<0
  if plant['stage']>=0:ob.instance_collection=variants[plant['species'],plant['stage']]
 scene.render.filepath=str(output/f"day-{day['day']}.png");bpy.ops.render.render(write_still=True)
 if day['day']==7:
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(output/'garden.blend'))
 print('DAY_RENDERED',day['day'],flush=True)
