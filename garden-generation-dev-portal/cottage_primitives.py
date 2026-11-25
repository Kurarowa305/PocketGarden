import bpy, math, random, os
from pathlib import Path
from mathutils import Vector
from collections import defaultdict
random.seed(37)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
def mat(name,c):
 m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*c,1); bs.inputs['Roughness'].default_value=.78; return m
soil=mat('Warm earth',(.22,.115,.065)); soilband=mat('Terracotta earth stratum',(.36,.21,.12)); dirt=mat('Rich mulched borders',(.15,.105,.06)); grass=mat('Fresh lawn',(.30,.47,.10)); grass2=mat('Lawn fine accents',(.43,.58,.17))
leaf=mat('Leaf green',(.16,.33,.075)); leaflight=mat('Young leaf green',(.29,.47,.12)); darkleaf=mat('Deep yew green',(.055,.19,.08)); hedgehi=mat('Yew highlights',(.10,.27,.105)); stemmat=mat('Stems',(.13,.27,.065))
pink=mat('Rose blush',(.95,.39,.48)); pinklight=mat('Rose shell pink',(.99,.65,.67)); pinkdeep=mat('Rose heart',(.72,.16,.28)); white=mat('Ivory petals',(.97,.94,.80)); purple=mat('Geranium violet',(.43,.24,.65)); blue=mat('Delphinium blue',(.28,.36,.79)); lilac=mat('Nepeta lavender',(.54,.45,.78)); fox=mat('Foxglove magenta',(.73,.26,.49)); yellow=mat('Flower pollen',(.96,.66,.15)); lime=mat('Alchemilla chartreuse',(.66,.72,.19))
wood=mat('Honey oak',(.42,.25,.11)); woodlight=mat('Cut oak edges',(.61,.41,.21)); iron=mat('Sage painted arbor',(.38,.49,.32)); potmat=mat('Terracotta pottery',(.66,.29,.14)); potlight=mat('Pot rims',(.8,.40,.22))
bricks=[mat('Handmade brick '+str(i),c) for i,c in enumerate([(.49,.24,.16),(.59,.31,.21),(.66,.38,.25),(.55,.28,.19),(.70,.43,.30)])]
stones=[mat('Limestone '+str(i),c) for i,c in enumerate([(.55,.53,.40),(.64,.61,.47),(.71,.67,.53)])]
# Batch organic geometry by plant group and material. Every flower remains true 3D geometry.
batches={}
def addgeo(group,material,verts,faces):
 key=(group,material.name)
 if key not in batches: batches[key]=[[],[]]
 vv,ff=batches[key]; off=len(vv); vv.extend(verts); ff.extend([tuple(off+i for i in f) for f in faces])
unitverts=[]; unitfaces=[]; seg=10; rings=6
for j in range(rings+1):
 a=math.pi*j/rings
 for i in range(seg):
  t=math.tau*i/seg; unitverts.append(Vector((math.sin(a)*math.cos(t),math.sin(a)*math.sin(t),math.cos(a))))
for j in range(rings):
 for i in range(seg): unitfaces.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
def ell(group,loc,scale,material,axis=None):
 q=Vector((0,0,1)).rotation_difference(Vector(axis).normalized()) if axis else None
 vs=[]
 for v in unitverts:
  w=Vector((v.x*scale[0],v.y*scale[1],v.z*scale[2])); w=q@w if q else w; vs.append(tuple(w+Vector(loc)))
 addgeo(group,material,vs,unitfaces)
def rod(group,a,b,r,material,r2=None,n=7):
 a=Vector(a); b=Vector(b); q=Vector((0,0,1)).rotation_difference((b-a).normalized()); vs=[]; r2=r if r2 is None else r2
 for p,rr in [(a,r),(b,r2)]:
  for i in range(n):
   t=math.tau*i/n; vs.append(tuple(p+q@Vector((rr*math.cos(t),rr*math.sin(t),0))))
 fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 addgeo(group,material,vs,fs)
def box(name,loc,scale,material,bevel=.035,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; o.rotation_euler[2]=rot; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material)
 if bevel:
  mod=o.modifiers.new('Soft crafted edges','BEVEL'); mod.width=bevel; mod.segments=2; mod=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return o
# Square plinth, rounded corners, visible earth layers.
box('Square earth foundation',(0,0,-.37),(10.4,10.4,.72),soil,.16)
box('Warm visible soil layer',(0,0,-.16),(10.44,10.44,.19),soilband,.09)
box('Dark planting soil',(0,0,.025),(10.25,10.25,.19),dirt,.10)
# Lawn inset, deliberately clean silhouette.
ell('Lawn',(0,-.05,.105),(2.37,2.12,.15),grass)
# Ring of individual bricks, radial courses around the lawn.
for row in range(3):
 rx=2.52+row*.25; ry=2.28+row*.25; count=round(math.tau*((rx+ry)/2)/.38)
 for k in range(count):
  a=math.tau*(k+(row%2)*.5)/count; x=rx*math.cos(a); y=-.05+ry*math.sin(a)
  angle=math.atan2(ry*math.cos(a),-rx*math.sin(a))
  box('Brick | circular garden walk',(x,y,.16),(.355,.23,.12),random.choice(bricks),.022,angle)
# Entrance and rear approach laid in running bond.
for y0,y1 in [(-5.02,-2.92),(2.82,4.25)]:
 for j in range(math.ceil((y1-y0)/.25)):
  y=y0+j*.25
  for i in range(4):
   x=(i-1.5)*.38
   box('Brick | axial approach',(x,y,.16),(.36,.23,.12),random.choice(bricks),.022)
# Discrete stone edging on the exposed side and front borders.
for x in [-4.99,4.99]:
 for i in range(25): box('Border limestone edging',(x,-4.8+i*.39,.17),(.16,.36,.19),random.choice(stones),.035)
for side in [-1,1]:
 for i in range(10): box('Front border edging',(side*(1.05+i*.4),-4.99,.17),(.37,.16,.19),random.choice(stones),.035)
# Low rear stone wall, four courses, with a central bench bay.
for j in range(3):
 for i in range(16):
  x=-4.7+i*.60+(j%2)*.28
  if x<4.9: box('Old limestone wall',(x,4.88,.28+j*.25),(.57,.32,.235),random.choice(stones),.045)
for i in range(17): box('Wall coping',(-4.8+i*.59,4.88,.96),(.57,.44,.14),stones[2],.035)
# Yew hedges form a low evergreen boundary behind flowers.
for side in [-1,1]:
 for k in range(13):
  y=.1+k*.35
  ell('Yew boundary',(side*4.65,y,.72),(.38,.31,.66),darkleaf)
  ell('Yew boundary',(side*4.49,y-.05,.94),(.20,.24,.33),hedgehi)
 for k in range(8):
  x=side*(1.65+k*.4)
  ell('Rear yew',(x,4.5,.91),(.30,.28,.79),darkleaf)
# Arbor: two trellis screens, curved double arch, connecting rafters.
for x in [-1.03,1.03]:
 for y in [2.96,3.58]:
  box('Arbor upright',(x,y,1.32),(.115,.115,2.44),iron,.022)
 for z in [.38,.95,1.52,2.08]: box('Trellis crossbar',(x,3.27,z),(.065,.70,.055),iron,.012)
 for y in [3.1,3.27,3.44]: box('Trellis vertical',(x,y,1.22),(.055,.045,1.85),iron,.01)
for y in [2.96,3.58]:
 for i in range(32):
  t1=math.pi*i/32; t2=math.pi*(i+1)/32
  rod('Arbor curved crown',(1.03*math.cos(t1),y,2.48+.58*math.sin(t1)),(1.03*math.cos(t2),y,2.48+.58*math.sin(t2)),.065,iron,n=8)
for i in range(9):
 t=math.pi*i/8; x=1.03*math.cos(t); z=2.48+.58*math.sin(t)
 box('Arbor overhead rafter',(x,3.27,z+.045),(.08,.88,.08),iron,.018)
# Bench with slatted seat, back, arms, and four legs.
for x in [-.72,.72]:
 for y in [3.86,4.25]: box('Bench leg',(x,y,.36),(.10,.10,.48),wood,.018)
 box('Bench back support',(x,4.28,.80),(.10,.10,1.23),wood,.018)
 box('Bench arm',(x,4.02,.85),(.13,.64,.09),woodlight,.025)
 box('Bench arm upright',(x,3.81,.63),(.075,.075,.40),wood,.012)
for j in range(4): box('Bench seat slat',(0,3.85+j*.14,.60),(1.65,.12,.085),woodlight,.02)
for j in range(3): box('Bench back slat',(0,4.25,.87+j*.19),(1.62,.085,.145),woodlight,.02)
# Botanical helpers, designed for readable toy-like silhouettes.
def leafstem(group,x,y,h):
 rod(group,(x,y,.17),(x,y,.17+h),.012,stemmat)
 for k in range(3):
  z=.27+h*k*.22; t=random.random()*math.tau; d=Vector((math.cos(t)*.14,math.sin(t)*.14,.07))
  ell(group,Vector((x,y,z))+d,(.065,.035,.18),leaflight,axis=d)
def daisy(group,p,r,material,petals=6):
 x,y,z=p
 for j in range(petals):
  a=j*math.tau/petals; ell(group,(x+math.cos(a)*r*.62,y+math.sin(a)*r*.62,z),(.43*r,.28*r,.18*r),material,axis=(math.cos(a),math.sin(a),.35))
 ell(group,(x,y,z+.025),(r*.25,r*.25,r*.19),yellow)
def rose(p,r=.13):
 x,y,z=p
 for layer,nn,rad in [(0,7,r*.72),(1,5,r*.43),(2,3,r*.18)]:
  for j in range(nn):
   a=j*math.tau/nn+layer*.7
   ell('Roses',(x+math.cos(a)*rad,y+math.sin(a)*rad,z+layer*r*.20),(r*(.51-layer*.1),r*(.43-layer*.08),r*.34),[pinklight,pink,pinkdeep][layer])
def mound(group,x,y,r=.28):
 for k in range(5):
  a=random.random()*math.tau
  ell(group,(x+math.cos(a)*r*.5,y+math.sin(a)*r*.5,.22+r*.25),(r*.68,r*.62,r*.47),random.choice([leaf,leaflight]))
def perennial(kind,x,y):
 group=kind; mound(group,x,y,.24 if kind!='Alchemilla' else .30)
 if kind in ['Delphinium','Foxglove','Salvia']:
  count=3 if kind!='Salvia' else 6
  for s in range(count):
   xx=x+random.uniform(-.18,.18); yy=y+random.uniform(-.18,.18)
   h=random.uniform(1.0,1.65) if kind=='Delphinium' else random.uniform(.8,1.35) if kind=='Foxglove' else random.uniform(.45,.8)
   leafstem(group,xx,yy,h)
   for j in range(9):
    z=.17+h*.43+j*h*.065; rad=.085*(1-j*.055)
    for k in range(3):
     a=k*math.tau/3+j*.9; px=xx+math.cos(a)*.07; py=yy+math.sin(a)*.07
     if kind=='Foxglove':
      ell(group,(px,py,z),(rad,rad,.09),fox,axis=(math.cos(a),math.sin(a),-.4)); ell(group,(px+math.cos(a)*.045,py+math.sin(a)*.045,z-.04),(rad*.48,rad*.48,.035),pinkdeep)
     else: ell(group,(px,py,z),(rad,rad,rad*.85),blue if kind=='Delphinium' else purple)
 elif kind in ['Geranium','Nepeta']:
  for j in range(9):
   xx=x+random.uniform(-.26,.26); yy=y+random.uniform(-.26,.26); h=random.uniform(.25,.48); leafstem(group,xx,yy,h)
   daisy(group,(xx,yy,.17+h),.09,purple if kind=='Geranium' else lilac,5)
 elif kind=='Orlaya':
  for j in range(4):
   xx=x+random.uniform(-.2,.2); yy=y+random.uniform(-.2,.2); h=random.uniform(.45,.75); leafstem(group,xx,yy,h)
   for k in range(6):
    a=k*math.tau/6; daisy(group,(xx+.11*math.cos(a),yy+.11*math.sin(a),h+.18),.055,white,5)
 else:
  for j in range(16): ell(group,(x+random.uniform(-.27,.27),y+random.uniform(-.27,.27),random.uniform(.36,.53)),(.055,.055,.05),lime)
# Repeated drift planting. Tall outer/back border, low inner/front border.
for side in [-1,1]:
 for row in range(3):
  for j in range(12):
   x=side*(3.32+row*.48)+random.uniform(-.09,.09); y=-3.95+j*.63+random.uniform(-.1,.1)
   if row==2: kind=['Foxglove','Delphinium','Delphinium','Orlaya'][j%4]
   elif row==1: kind=['Salvia','Geranium','Salvia','Orlaya'][j%4]
   else: kind=['Nepeta','Alchemilla','Geranium'][j%3]
   perennial(kind,x,y)
 # Front corners keep low and spilling.
 for i in range(6):
  for j in range(2): perennial(['Nepeta','Geranium','Alchemilla'][(i+j)%3],side*(1.45+i*.53),-4.48+j*.48)
 # Back planting in front of hedge.
 for i in range(4): perennial(['Delphinium','Orlaya'][i%2],side*(1.65+i*.57),3.69)
# Large rear shrubs: rose left, mock orange right.
for side in [-1,1]:
 x=side*3.42; y=3.14
 for k in range(32):
  a=random.random()*math.tau; rr=random.random()*.68; z=random.uniform(.55,1.48)
  xx=x+math.cos(a)*rr; yy=y+math.sin(a)*rr
  ell('Shrub rose' if side<0 else 'Mock orange',(xx,yy,z),(.28,.26,.30),random.choice([leaf,leaflight]))
  if k%2==0:
   if side<0: rose((xx,yy-.10,z+.22),.16)
   else:
    for t in range(3): daisy('Mock orange blossoms',(xx+random.uniform(-.1,.1),yy-.16,z+.20+t*.04),.105,white,4)
# Climbing roses spiral up both arbor sides and over crown.
for side in [-1,1]:
 for k in range(28):
  t=k/27; x=side*(1.02-.90*max(0,(t-.65)/.35)); y=2.88+.09*math.sin(k*1.8); z=.35+2.68*t
  ell('Climbing rose foliage',(x,y,z),(.18,.14,.22),leaf)
  if k%2==0: rose((x+random.uniform(-.1,.1),y-.12,z+.06),random.uniform(.10,.15))
# Rounded boxwood sentinels at entrance, with clustered surface leaves.
for side in [-1,1]:
 x=side*1.04; y=-4.25
 rod('Boxwood trunks',(x,y,.12),(x,y,.52),.065,wood)
 ell('Boxwood clipped sphere',(x,y,.73),(.44,.44,.43),darkleaf)
 for k in range(95):
  zz=random.uniform(-1,1); a=random.random()*math.tau; r=math.sqrt(1-zz*zz)
  ell('Boxwood clipped sphere',(x+.40*r*math.cos(a),y+.40*r*math.sin(a),.73+.39*zz),(.067,.067,.07),random.choice([leaf,hedgehi]))
# Pots beside the bench, with a visible rim and dark soil.
for x,y,s in [(1.65,4.03,.34),(-1.62,4.05,.26)]:
 rod('Terracotta pots',(x,y,.16),(x,y,.16+s*1.5),s*.66,potmat,r2=s,n=24)
 rod('Terracotta rims',(x,y,.12+s*1.5),(x,y,.22+s*1.5),s*1.06,potlight,n=24)
 ell('Potting soil',(x,y,.23+s*1.5),(s*.9,s*.9,.022),dirt)
 for j in range(7):
  xx=x+random.uniform(-s*.6,s*.6); yy=y+random.uniform(-s*.6,s*.6); z=.40+s*1.5+random.random()*.23
  rod('Potted daisies',(xx,yy,.2+s*1.5),(xx,yy,z),.012,stemmat); daisy('Potted daisies',(xx,yy,z),.095,white)
# Sparse tiny lawn blades add scale without obscuring the open green.
for k in range(180):
 x=random.uniform(-2.2,2.2); y=random.uniform(-2,2)
 if (x/2.18)**2+((y+.05)/1.94)**2<1:
  rod('Lawn blades',(x,y,.24),(x+.025,y,.28+random.random()*.035),.009,grass2,r2=.001,n=3)
# Build all batched organic meshes.
for (name,mname),(verts,faces) in batches.items():
 mesh=bpy.data.meshes.new(name+' mesh'); mesh.from_pydata(verts,[],faces); mesh.materials.append(bpy.data.materials[mname]); mesh.update()
 ob=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(ob)
 for p in mesh.polygons: p.use_smooth=True
# Soft studio background and daylight.
back=mat('Warm cream backdrop',(.77,.78,.69)); box('Studio floor',(0,0,-.83),(200,200,.12),back,0)
world=bpy.data.worlds.new('Soft daylight world'); bpy.context.scene.world=world; world.use_nodes=True; world.node_tree.nodes['Background'].inputs[0].default_value=(.77,.84,1,1); world.node_tree.nodes['Background'].inputs[1].default_value=.35
ld=bpy.data.lights.new('Large softbox sun','AREA'); lo=bpy.data.objects.new('Large softbox sun',ld); bpy.context.collection.objects.link(lo); lo.location=(-5,-7,13); ld.energy=1700; ld.shape='DISK'; ld.size=7; lo.rotation_euler=(Vector((0,0,0))-lo.location).to_track_quat('-Z','Y').to_euler()
ld=bpy.data.lights.new('Gentle fill','AREA'); lo=bpy.data.objects.new('Gentle fill',ld); bpy.context.collection.objects.link(lo); lo.location=(6,2,9); ld.energy=650; ld.size=8; lo.rotation_euler=(Vector((0,0,0))-lo.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene
camd=bpy.data.cameras.new('45 degree orthographic'); cam=bpy.data.objects.new('45 degree orthographic',camd); bpy.context.collection.objects.link(cam)
target=Vector((0,0,.60)); cam.location=target+Vector((12,-16,20)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); camd.type='ORTHO'; camd.ortho_scale=16.5; scene.camera=cam
scene.render.engine='CYCLES'; scene.cycles.samples=48; scene.cycles.use_denoising=True
scene.render.resolution_x=2048; scene.render.resolution_y=2048; scene.render.resolution_percentage=100
OUT=Path(__file__).resolve().parent/'generated'/'reference'
OUT.mkdir(parents=True, exist_ok=True)
scene.render.image_settings.file_format='PNG'; scene.render.filepath=os.path.join(OUT,'english-garden.png')
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.view_settings.exposure=.3
scene['Design']='Early summer English cottage garden: rose arbor, perennial drifts, lawn, handmade brick path, clipped yew, limestone wall.'
scene['Camera elevation degrees']=45
scene['Seed']=37
# Open the saved file directly in the intended camera view.
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D': area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'english-garden.blend'))
bpy.ops.render.render(write_still=True)
print('GARDEN_COMPLETE')
