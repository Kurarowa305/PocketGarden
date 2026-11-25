"""Extract original cottage plants without changing geometry, RNG order or placement."""
import bpy, json, math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs/garden-poc/assets'
REF=Path('/mnt/c/Users/PC_User/.codex/visualizations/2026/11/22/01a20444-0b6e-76a1-bad2-294d08adcad9')
source=(ROOT/'tools/garden_poc/cottage_primitives.py').read_text(encoding='utf-8-sig')
units=[]
current_unit=None
def begin(species,x,y,z=.17,reuse=False):
 global current_unit
 if reuse:
  current_unit=next(u['id'] for u in units if u['species']==species)
  return
 current_unit='original-'+str(len(units)+1)
 units.append(dict(id=current_unit,species=species,x=x,y=y,z=z,scale=1))
def end():
 global current_unit
 current_unit=None
source=source.replace('key=(group,material.name)','key=(current_unit or group,material.name)')
source=source.replace("ell('Lawn',(0,-.05,.105)","begin('lawn',0,-.05)\nell('Lawn',(0,-.05,.105)")
source=source.replace('# Ring of individual','end()\n# Ring of individual')
source=source.replace('  y=.1+k*.35',"  y=.1+k*.35\n  begin('yew',side*4.65,y)")
source=source.replace('  x=side*(1.65+k*.4)',"  x=side*(1.65+k*.4)\n  begin('yew',x,4.5)")
source=source.replace('# Arbor:','end()\n# Arbor:')
source=source.replace(' group=kind; mound'," begin(kind.lower(),x,y)\n group=kind; mound")
source=source.replace('# Large rear shrubs:', 'end()\n# Large rear shrubs:')
source=source.replace(' x=side*3.42; y=3.14'," x=side*3.42; y=3.14\n begin('rose' if side<0 else 'mock',x,y)")
source=source.replace('# Climbing roses','end()\n# Climbing roses')
source=source.replace(' for k in range(28):'," begin('climber',side*1.03,2.96)\n for k in range(28):")
source=source.replace('# Rounded boxwood','end()\n# Rounded boxwood')
source=source.replace(' x=side*1.04; y=-4.25'," x=side*1.04; y=-4.25\n begin('boxwood',x,y)")
source=source.replace('# Pots beside','end()\n# Pots beside')
source=source.replace(' s=.34\n', ' s=.34\n')
source=source.replace('for x,y,s in [(1.65,4.03,.34),(-1.62,4.05,.26)]:','for x,y,s in [(1.65,4.03,.34),(-1.62,4.05,.26)]:\n end()')
source=source.replace(' for j in range(7):'," begin('potted',x,y,.23+s*1.5)\n for j in range(7):")
source=source.replace('# Sparse tiny lawn',"end()\nbegin('lawn',0,-.05,reuse=True)\n# Sparse tiny lawn")
source=source.replace('# Build all batched','end()\n# Build all batched')
source=source[:source.index('bpy.ops.wm.save_as_mainfile')]
exec(source)
