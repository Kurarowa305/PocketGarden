import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collection_theme import load_theme,stage_collection
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/garden-poc/assets'
base=json.loads((ROOT/'tools/garden_poc/growth-plants.json').read_text())
for key in ['white','autumn']:
 units,records=load_theme(key);scene=bpy.context.scene
 manifest=json.loads((ROOT/'tools/garden_poc/themes'/key/'manifest.json').read_text());byid={p['id']:p for p in manifest}
 data={k:base[k] for k in ['version','scores','planting','labels','individualVariation']}
 data.update(theme='英国のホワイトガーデン' if key=='white' else '英国の秋のナチュラリスティックガーデン',layout=units,plants=[])
 for name,(col,bare) in records.items():
  item=byid[name];kind='flower';stages=['苗','葉が増える','花茎が伸びる','つぼみ','開花'];thresholds=[0,3,8,14,20]
  if any(v in name for v in ['yew','boxwood']):kind='evergreen';stages=['苗木','新梢が伸びる','枝葉が密になる','整った樹形'];thresholds=[0,5,12,22]
  elif 'lambs' in name:kind='foliage';stages=['苗','葉が開く','株が広がる','銀葉の茂み'];thresholds=[0,3,8,16]
  elif any(v in name for v in ['calamagrostis','panicum']):kind='grass';stages=['若い株','葉が伸びる','穂が現れる','秋の穂'];thresholds=[0,4,11,20]
  elif 'sesleria' in name:kind='foliage';stages=['若い株','葉が伸びる','株が広がる','葉の茂み'];thresholds=[0,3,8,16]
  elif 'rowan' in name:kind='tree';stages=['育成苗','枝葉が伸びる','樹冠が広がる','実が色づく','秋の実と葉'];thresholds=[0,5,11,17,24]
  elif 'rose' in name:thresholds=[0,5,10,16,24]
  elif 'alyssum' in name:thresholds=[0,2,5,9,14]
  elif 'dahlia' in name:thresholds=[0,4,9,15,22]
  source='https://www.rhs.org.uk/plants/types/grasses/ornamental/growing-guide' if kind=='grass' else 'https://www.rhs.org.uk/plants/cosmos' if 'cosmos' in name else ''
  data['plants'].append(dict(id=name,name=item['name'].replace('のトレリス','').replace('白花入り石製鉢','石製鉢の白い草花').replace('テラコッタの花鉢','鉢植えの草花'),kind=kind,start=stages[0],stages=stages,thresholds=thresholds,height=item['dimensions'][2],source=source,zone='元シーンの固定位置',count=sum(u['species']==name for u in units)))
 (ROOT/'tools/garden_poc/themes'/key/'growth.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
 scene.render.resolution_x=1024;scene.render.resolution_y=1024;scene.render.resolution_percentage=100;scene.cycles.samples=16
 for unit in units:bpy.data.objects[unit['objectName']].hide_render=True
 scene.render.filepath=str(OUT/(key+'-base.png'));bpy.ops.render.render(write_still=True)
 bpy.data.collections['GARDEN / assembled layout'].hide_render=True
 bpy.data.objects['Studio floor'].hide_render=True
 scene.render.film_transparent=True;scene.render.resolution_x=256;scene.render.resolution_y=256;scene.cycles.samples=8
 cam=scene.camera
 for plant in data['plants']:
  col=records[plant['id']][0];points=[o.matrix_world@Vector(v) for o in col.objects for v in o.bound_box]
  target=(Vector((min(v.x for v in points),min(v.y for v in points),min(v.z for v in points)))+Vector((max(v.x for v in points),max(v.y for v in points),max(v.z for v in points))))/2
  cam.location=target+Vector((12,-16,20));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
  pts=[cam.matrix_world.inverted()@p for p in points];cam.data.ortho_scale=max(max(p.x for p in pts)-min(p.x for p in pts),max(p.y for p in pts)-min(p.y for p in pts))*1.35
  for stage in range(len(plant['stages'])):
   variant=stage_collection(col,stage,len(plant['stages']));scene.collection.children.link(variant)
   scene.render.filepath=str(OUT/f"{key}-{plant['id'].replace('_','-')}-stage-{stage}.png");bpy.ops.render.render(write_still=True);scene.collection.children.unlink(variant)
  print('STAGES_DONE',key,plant['id'],flush=True)
 print('THEME_PREPARED',key,len(units),flush=True)
