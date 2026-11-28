"""Build the immature collections and their catalogue renders in Blender."""
import json
import sys
from math import cos, sin, pi, tau
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build as model

PORTAL = ROOT.parents[1]
PLANTS = json.loads((PORTAL / 'growth-plants.json').read_text())['plants']
UP = model.up
radial = model.radial
TREE = {'yew', 'boxwood', 'goldcrest'}
WOODY = {'rose', 'mock', 'lilac', 'climber', 'jasmine'}
VINES = {'climber', 'jasmine'}
SPIKES = {'delphinium', 'foxglove', 'salvia', 'nepeta', 'lupin', 'sage', 'ajuga', 'lambsear', 'lilac'}


def bud(point, radius, palette, hanging=False):
    axis = -UP if hanging else UP
    rings = []
    for height, width in ((0,.17),(.35,.56),(.86,.47),(1.28,.06)):
        rings.append([point + axis*radius*height + radial(i*tau/7)*radius*width for i in range(7)])
    for j, (lower, upper) in enumerate(zip(rings,rings[1:])):
        for i in range(7):
            model.face([lower[i-1],lower[i],upper[i],upper[i-1]],
                       model.greens[1] if j==0 else palette[i%len(palette)])


def leaf(key, base, angle, length):
    color = model.rng.choice(model.silver if key in {'lambsear','sage'} else model.greens)
    if key in {'lupin','geranium','delphinium','peony','alchemilla'}:
        tip = base + radial(angle)*length*.42
        model.stem(base,tip,.002,model.greens[1])
        for i in range(-2,3):
            model.blade(tip,radial(angle+i*.56)*length+UP*length*.23,
                        length*(.13 if key=='lupin' else .25),color,key=='geranium')
    else:
        model.blade(base,radial(angle)*length+UP*length*.28,
                    length*(.14 if key=='nepeta' else .31),color)


def lawn(stage):
    model.slab(0,0,0,1.4,1,.04,model.earth[2])
    for i in range((290,1850,5600)[stage]):
        x,y = model.rand(-.69,.69),model.rand(-.49,.49)
        p = Vector((x,y,.041))
        if stage==0:
            model.blade(p,radial(i*2.4)*.012+UP*.004,.002,model.wood[2])
        else:
            model.blade(p,radial(i*2.4)*.014+UP*model.rand(.016,.032)*stage,
                        .0025,model.rng.choice(model.greens))


def evergreen(key, stage, height):
    factor=(.27,.51,.76)[stage]
    top=UP*height*factor
    model.stem(UP*0,top,.014*factor,model.wood[0])
    for i in range((7,24,65)[stage]):
        a=i*2.4
        level=model.rand(.06,.87)
        reach=(1-level if key=='goldcrest' else sin(pi*(.10+.8*level)))*.36*factor
        model.sprig(top*level,a,.19*factor,reach,
                    model.gold if key=='goldcrest' else model.greens,key!='boxwood')


def flower_palette(key):
    if key in {'rose','peony','foxglove','climber'}: return model.pink
    if key in {'delphinium','lupin'}: return model.blue
    if key in {'jasmine','mock','lilac','orlaya','potted'}: return model.white
    return model.purple


def young_plant(key, stage, last, height):
    if key=='lawn':
        lawn(stage)
        return
    if key in TREE:
        evergreen(key,stage,height)
        return
    if key=='orlaya' and stage<2:
        if stage==0:
            model.slab(0,0,0,.18,.13,.015,model.earth[1])
            for i in range(4):
                bud(radial(i*2.4)*.038+UP*.015,.015,model.wood)
        else:
            model.stem(UP*0,UP*.045,.002,model.greens[1])
            for i in range(2):
                model.blade(UP*.044,radial(.4+i*pi)*.057+UP*.018,.013,model.greens[2])
        return
    if key=='peony' and stage==0:
        for i in range(3):
            bud(radial(i*2.4)*.034,.071,model.pink[:1]+model.wood[:1])
        return
    t=(stage+1)/(last+1)
    count=max(1,round((22 if key in WOODY else 18)*t**1.65))
    rosette=(key in {'foxglove','ajuga','delphinium','lupin'} and stage<2
             or key=='lambsear' and stage<3)
    budding=stage==last-1 and key not in {'alchemilla','lambsear'}
    if key=='foxglove': budding=stage>=3
    for i in range(count):
        model.rng.seed(f'cottage:{key}:shoot:{i}')
        a=i*2.4+model.rand(-.17,.17)
        reach=model.rand(.09,.30)*t
        h=height*t*model.rand(.63,1)
        root=radial(a)*.045*t
        if rosette:
            if key=='ajuga' and stage>0:
                offset=radial(a)*t*.23
                model.stem(root,root+offset+UP*.01,.003,model.greens[0])
                root+=offset
            for j in range(5+stage*2):
                leaf(key,root+UP*.012,a+j*2.4,(.067+.035*stage)*model.rand(.83,1.14))
        top=radial(a)*reach+UP*(h*.24 if rosette else h)
        if key=='vinca':
            top=root+radial(a)*(.10+.36*t)+UP*h*.38
        if key in VINES:
            top=Vector((.11*t*sin(i)+.52*(h/height)**4,.13*t*cos(i),h))
        mid=root.lerp(top,.49)+radial(a+.5)*.034*t
        m=model.wood[0] if key in WOODY else model.greens[0]
        model.stem(root,mid,.008*(.43+t),m)
        model.stem(mid,top,.005*(.43+t),model.greens[0])
        leaves=max(2,round(7*t))
        for n in range(leaves):
            frac=(n+1)/(leaves+1)
            site=root.lerp(top,frac*(.64 if key in SPIKES else .96))
            if key in {'salvia','sage','nepeta'} and stage>=2 and n%2==0:
                tip=site+radial(a+n*2.4)*.085*t+UP*h*.17
                model.stem(site,tip,.0035,model.greens[0])
                leaf(key,tip,a+n*2.4,.073*t)
            angle=a+n*2.4
            if key in WOODY and stage>=2:
                end=site+radial(angle)*.11*t+UP*.065*t
                model.stem(site,end,.0035,m)
                for j in range(3):
                    leaf(key,site.lerp(end,(j+1)/3),angle+(-1)**j*.66,.085*t)
            if key=='sage':
                leaf(key,site,angle+pi,.12*(.35+t))
            leaf(key,site,angle,model.rand(.084,.15)*(.40+.73*t))
        if key in {'alchemilla','orlaya'} and stage>=last-2:
            for j in range(5):
                end=top+radial(j*2.4)*.069*t+UP*.044
                model.stem(top,end,.002,model.greens[1])
                if budding: bud(end,.015,model.white)
        elif budding and key in SPIKES:
            for j in range(8):
                level=j/8
                site=top-UP*h*.32*(1-level)+radial(a+j*2.4)*.025
                if key=='foxglove' and stage==last-1 and j<4:
                    model.bell(site,.054*(1-level*.4),model.pink)
                else:
                    bud(site,(.033 if key=='foxglove' else .020)*(1-.52*level),
                        flower_palette(key),key=='foxglove')
        elif budding:
            bud(top,.063 if key=='peony' else .037,flower_palette(key))


def frame_adult(camera, collection):
    # Adult and intermediate images share the adult camera and root alignment.
    camera.rotation_euler=(-Vector((3,-5,3))).to_track_quat('-Z','Y').to_euler()
    rotation=camera.rotation_euler.to_matrix()
    inv=rotation.transposed()
    points=[inv@v.co for ob in collection.objects for v in ob.data.vertices]
    limits=[(min(p[i] for p in points),max(p[i] for p in points)) for i in (0,1)]
    camera.location=rotation@Vector((sum(limits[0])/2,sum(limits[1])/2,7))
    camera.data.ortho_scale=max(b-a for a,b in limits)*1.14


def main():
    camera=model.setup_camera()
    with bpy.data.libraries.load(str(ROOT/'cottage-mature.blend')) as (_, imported):
        imported.collections=[p['id'] for p in PLANTS]
    stages=set()
    for plant,adult in zip(PLANTS,imported.collections):
        key=plant['id']
        frame_adult(camera,adult)
        last=len(plant['stages'])-1
        # Direct mesh bounds give the same local height used by the approved model.
        height=max(v.co.z for ob in adult.objects for v in ob.data.vertices)
        for stage in range(last):
            name=f'{key}-stage-{stage}'
            model.rng.seed(f'cottage:{key}')
            model.batches={}
            young_plant(key,stage,last,height)
            col=model.finish(name)
            col['species']=key
            col['stage']=stage
            col['label']=plant['stages'][stage]
            model.scene.render.filepath=str(PORTAL/'web/assets'/f'cottage-{name}.png')
            bpy.ops.render.render(write_still=True)
            model.scene.collection.children.unlink(col)
            stages.add(col)
    bpy.data.libraries.write(str(ROOT/'cottage-stages.blend'),stages,compress=True)


if __name__=='__main__':
    main()
