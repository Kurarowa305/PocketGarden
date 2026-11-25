"""Build transparent growth-stage images from the cottage garden primitives."""
import bpy, math, random, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/garden-poc/assets'
REFERENCE=Path('/mnt/c/Users/PC_User/.codex/visualizations/2026/11/22/01a20444-0b6e-76a1-bad2-294d08adcad9')
source=(ROOT/'tools/garden_poc/cottage_primitives.py').read_text(encoding='utf-8-sig')
exec(source[:source.index('# Square plinth')])
exec(source[source.index('# Botanical helpers'):source.index('# Repeated drift')])
OUT=ROOT/'docs/garden-poc/assets'
data=json.loads((ROOT/'tools/garden_poc/growth-plants.json').read_text())
# Preserve the original soil, paving, architecture and empty pots.
if not (OUT/'cottage-base.png').exists():
 bpy.ops.wm.open_mainfile(filepath=str(REFERENCE/'english-garden.blend'))
 keep=['Square earth','Warm visible','Dark planting','Brick |','Border limestone','Front border','Old limestone','Wall coping','Arbor','Trellis','Bench','Terracotta','Potting soil','Studio floor']
 for obj in bpy.data.objects:
  if obj.type=='MESH':obj.hide_render=not any(obj.name.startswith(k) for k in keep)
 scene=bpy.context.scene
 scene.render.resolution_x=1024;scene.render.resolution_y=1024;scene.cycles.samples=16
 scene.render.filepath=str(OUT/'cottage-base.png');bpy.ops.render.render(write_still=True)
# Recreate materials and helpers after loading the base file.
exec(source[:source.index('# Square plinth')])
exec(source[source.index('# Botanical helpers'):source.index('# Repeated drift')])
OUT=ROOT/'docs/garden-poc/assets'
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True
scene.render.resolution_x=256;scene.render.resolution_y=256;scene.render.resolution_percentage=100
scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.3
world=scene.world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[1].default_value=.5
for loc,power in [((-5,-7,13),1700),((6,2,9),650)]:
 ld=bpy.data.lights.new('Studio','AREA');lo=bpy.data.objects.new('Studio',ld);scene.collection.objects.link(lo);lo.location=loc;ld.energy=power;ld.size=7;lo.rotation_euler=(-lo.location).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',cd);scene.collection.objects.link(cam);cd.type='ORTHO';scene.camera=cam
seedmat=mat('Seed',(.47,.24,.10))
metadata=json.loads((OUT/"stages.json").read_text()) if (OUT/"stages.json").exists() else {}
selected=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
colors={'delphinium':blue,'foxglove':fox,'salvia':purple,'nepeta':lilac,'geranium':purple,'alchemilla':lime,'orlaya':white,'rose':pinklight,'mock':white,'climber':pink,'potted':white}
def build(plant,stage):
 key=plant['id'];last=len(plant['stages'])-1;t=stage/last
 if key=='orlaya' and stage==0:
  for i in range(5):ell('Seeds',(random.uniform(-.1,.1),random.uniform(-.1,.1),.015),(.025,.015,.015),seedmat)
  return
 if key in ['yew','boxwood']:
  h=.24+t*.8;rod('Trunk',(0,0,0),(0,0,h*.7),.035,wood)
  count=3+stage*7
  for i in range(count):
   a=i*2.4;z=.15+random.random()*h*.65;r=(.08+t*.24)*math.sqrt(random.random())
   ell('Evergreen',(math.cos(a)*r,math.sin(a)*r,z),(.12+t*.06,.10+t*.08,.13+t*.06),darkleaf if i%2 else hedgehi)
  if key=='boxwood' and stage==last:ell('Clipped crown',(0,0,.5),(.40,.40,.4),darkleaf)
  return
 if key in ['rose','mock','climber']:
  h=(.35+t*1.05) if key!='climber' else (.25+t*2.7)
  for i in range(2+stage):
   x=math.sin(i*2.4)*(.10+t*.35);y=math.cos(i*2.4)*(.08+t*.28);z=h*(.55+.45*(i+1)/(stage+2))
   rod('Branch',(0,0,0),(x,y,z),.022,wood,r2=.009)
   for j in range(2+stage):
    a=j*2.4;ell('Leaves',(x+.10*math.cos(a),y+.10*math.sin(a),z*(.4+.6*(j+1)/(stage+2))),(.07+t*.05,.04,.13),leaflight)
   if stage==last-1:ell('Bud',(x,y,z),(.045,.045,.07),colors[key])
   if stage==last:
    if key=='mock':daisy('Blossom',(x,y,z),.12,white,4)
    else:rose((x,y,z),.12)
  return
 if key=='orlaya' and stage==1:
  rod('Seedling stem',(0,0,0),(0,0,.13),.01,stemmat)
  for side in [-1,1]:ell('Cotyledon',(side*.055,0,.14),(.03,.018,.065),leaflight,axis=(side,0,.25))
  return
 h=.12+t*plant['height'];count=2+stage
 if key=='foxglove' and stage<2:h=.12+.07*stage
 for i in range(count):
  a=i*2.4;x=.13*math.cos(a);y=.13*math.sin(a)
  rod('Stem',(x,y,0),(x,y,h),.012,stemmat)
  for j in range(2+stage):
   z=.03+h*.6*j/(stage+1);direction=(math.cos(a+j),math.sin(a+j),.4)
   leafshape=(.09+t*.04,.025,.10+t*.04) if key=='alchemilla' else (.05+t*.03,.025,.09+t*.05)
   ell('Leaves',(x+direction[0]*.07,y+direction[1]*.07,z),leafshape,leaflight,axis=direction)
  if stage==last-1:ell('Bud',(x,y,h),(.04,.04,.065),colors[key])
  if stage==last or (key=='foxglove' and stage==last-1):
   if plant['kind']=='spike':
    for j in range(7 if stage==last else 3):
     for k in range(3):
      a=k*math.tau/3+j*.5;ell('Flower',(x+.05*math.cos(a),y+.05*math.sin(a),h*.55+j*h*.055),(.06,.055,.06),colors[key])
   else:daisy('Flower',(x,y,h),.09,colors[key],5)
sys.path.insert(0,str(ROOT/'tools/garden_poc'))
from cottage_species import SPECIES, draw
for plant in data['plants']:
 if plant['id']=='lawn' or (selected and plant['id'] not in selected):continue
 key=plant['id'];entries=[]
 span=5.8 if key=='lawn' else 3.8 if key in ('climber','jasmine') else 2.8 if key in ['rose','mock','lilac'] else 2.3
 target=Vector((0,0,0 if key=='lawn' else 1.25 if key in ('climber','jasmine') else .65));cam.location=target+Vector((12,-16,20));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cd.ortho_scale=span
 bpy.context.view_layer.update();anchor=world_to_camera_view(scene,cam,Vector((0,0,0)))
 for stage in range(len(plant['stages'])):
  if key not in SPECIES and stage == len(plant['stages']) - 1:
   entries.append(metadata[key][-1])
   continue
  random.seed(37)
  if key in SPECIES: draw(globals(),key,stage,len(plant["stages"])-1)
  else: build(plant,stage)
  for (name,mname),(verts,faces) in batches.items():
   mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.materials.append(bpy.data.materials[mname]);mesh.update();ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob)
   for p in mesh.polygons:p.use_smooth=True
  batches.clear()
  filename=f'{key}-{stage}.png';scene.render.filepath=str(OUT/filename);bpy.ops.render.render(write_still=True)
  entries.append(dict(file=filename,span=span,anchor=[anchor.x,1-anchor.y]))
  for obj in list(bpy.data.objects):
   if obj.type=='MESH':
    mesh=obj.data;bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
 metadata[key]=entries
 print('PLANT_DONE',key,flush=True)
(OUT/'stages.json').write_text(json.dumps(metadata))
(ROOT/'docs/garden-poc/growth-sprites.js').write_text('globalThis.GardenSprites = '+json.dumps(metadata)+';')
if not selected or 'lawn' in selected:
 import runpy
 runpy.run_path(str(ROOT/'tools/garden_poc/render_turf_assets.py'))
print('GROWTH_ASSETS_DONE',flush=True)
