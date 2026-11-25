"""Use exact instances from the original white/autumn .blend files."""
import bpy
from pathlib import Path
from mathutils import Vector, Matrix
TOOL=Path(__file__).resolve().parent
MIXED={'15_rose_trellis':('Climber leaves','White climbing rose'),
       '17_stone_planter':('Potted stems','Potted flower'),
       '17_terracotta_planter':('Potted stems','Potted flower')}
def load_theme(key):
 bpy.ops.wm.open_mainfile(filepath=str(TOOL/'themes'/key/'garden.blend'))
 assembly=bpy.data.collections['GARDEN / assembled layout']
 records={};units=[]
 for instance in sorted(list(assembly.objects),key=lambda o:o.name):
  col=instance.instance_collection if instance.instance_type=='COLLECTION' else None
  if not col:continue
  name=col.name
  plant=name in MIXED or name in (['05_white_rose','06_delphinium','07_salvia','08_geranium','09_lambs_ear','10_cosmos','11_alyssum','12_yew','13_conical_boxwood'] if key=='white' else ['04_rowan','05_echinacea','06_rudbeckia','07_helenium','08_aster','09_dahlia','10_calamagrostis','11_panicum','12_sesleria','13_yew','14_boxwood'])
  if not plant:continue
  if name not in records:
   if name in MIXED:
    vegetation=bpy.data.collections.new(name+' vegetation');bare=bpy.data.collections.new(name+' structure')
    for ob in col.objects:
     (vegetation if ob.name.startswith(MIXED[name]) else bare).objects.link(ob)
    assert vegetation.objects and bare.objects
    records[name]=(vegetation,bare)
   else:records[name]=(col,None)
  vegetation,bare=records[name]
  if bare:
   structure=instance.copy();structure.name=instance.name+' structure';structure.instance_collection=bare;assembly.objects.link(structure)
  instance.instance_collection=vegetation
  units.append(dict(id='original-'+str(len(units)+1),species=name,objectName=instance.name,x=instance.location.x,y=instance.location.y,z=instance.location.z,scale=instance.scale.x,rotation=list(instance.rotation_euler)))
 return units,records

def stage_collection(original, stage, count):
 if stage==count-1:return original
 col=bpy.data.collections.new(original.name+' stage '+str(stage))
 t=stage/(count-1);size=.24+.76*t
 points=[o.matrix_world@Vector(v) for o in original.objects for v in o.bound_box]
 pivot=Vector((0,0,min(p.z for p in points)))
 for ob in original.objects:
  mats=' '.join(m.name for m in ob.data.materials) if ob.type=='MESH' else ''
  bloom=any(word in mats for word in ['white flowers','White flowers','Ivory petals','yellow','orange','aster','copper','berry','berries','seed centers','pollen','seed heads','Rose heart']) or ob.name.startswith(('Golden plume','Panicum seeds','Airy panicle','Raised seed cone','White rose','White climbing rose','Red berry'))
  if bloom and stage<count-2:continue
  clone=ob.copy();col.objects.link(clone)
  clone.matrix_world=Matrix.Translation(pivot)@Matrix.Scale(size,4)@Matrix.Translation(-pivot)@ob.matrix_world
  if bloom and stage==count-2:
   clone.data=ob.data.copy()
   # Compress flower geometry toward its bounding centre for a schematic bud stage.
   center=sum((v.co for v in clone.data.vertices),Vector())/max(1,len(clone.data.vertices))
   for v in clone.data.vertices:v.co=center+(v.co-center)*.45
 return col
