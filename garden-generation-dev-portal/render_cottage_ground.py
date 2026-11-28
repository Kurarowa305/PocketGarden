"""Build lawn, paving and destination structures in the original Blender scene."""
from collections import defaultdict
from math import hypot, ceil, cos, sin, tau
from random import Random

from cottage_ground import contour, rounded, in_lawn, near_segment
from cottage_layout import place_meshes


def build_ground(env, layout, plan):
    if layout and plan.get('partitionRules', 0) >= 4:
        from cottage_mature import build_mature_garden
        return build_mature_garden(layout, plan)
    bpy=env['bpy']
    scene=bpy.context.scene
    place_meshes(scene, env['units'], layout, 0)
    ex=plan['routes'][0][0][0]
    fx,fy=plan['routes'][0][-1]
    lawn_id=next(u['id'] for u in env['units'] if u['species']=='lawn')
    absent={u['id'] for u in env['units']}-{u['id'] for u in layout}
    procedural=plan.get('version')==2
    clipped_walk=plan.get('partitionRules',0)>=4
    for obj in list(scene.objects):
        name=obj.name.partition('.')[0]
        if name.startswith(('Brick |','Front border edging')) or name==lawn_id or name in absent or (name.startswith('Bench ') and plan['focal']!='bench'):
            bpy.data.objects.remove(obj, do_unlink=True)
        elif clipped_walk and name=='Border limestone edging' and plan['branch']=='edge':
            last=plan['paths'][1][-2:]
            if near_segment(obj.location.x,obj.location.y,*last,.76):
                bpy.data.objects.remove(obj,do_unlink=True)
        elif name.startswith('Bench '):
            obj.location.x+=fx
            obj.location.y+=fy-4.02
        elif name.startswith(('Arbor ','Trellis ')):
            obj.location.x+=ex
            obj.location.y-=6.94
        elif name in ('Terracotta pots','Terracotta rims','Potting soil'):
            obj.location.x+=fx
            obj.location.y+=fy-4.03 if procedural else -.55

    rng=Random(plan['seed'])
    batches=defaultdict(lambda: ([],[]))
    def prism(name, outline, bottom, top, material):
        verts,faces=batches[name,material.name]
        n=len(outline); start=len(verts)
        verts.extend((x,y,z) for z in (bottom,top) for x,y in outline)
        faces.append(tuple(start+n+i for i in range(n)))
        faces.extend((start+i,start+(i+1)%n,start+n+(i+1)%n,start+n+i) for i in range(n))
    def disk(name,x,y,r,z,h,mat,n=32):
        prism(name,[(x+r*cos(t*tau/n),y+r*sin(t*tau/n)) for t in range(n)],z,z+h,mat)
    for lawn in plan.get('lawns',[]):
        prism(lawn_id,list(contour(lawn)),.12,.156,env['grass'])
    if procedural:
        if clipped_walk:
            from cottage_paving import build_paving
            build_paving(env,plan)
        else:
            for triangle in plan['pavement']:
                prism('Path foundation',triangle,.121,.177,env['stones'][1])
        if plan['lawn']:
            from cottage_turf import turf
            turf(env,plan['lawn'],plan['seed'],3,lawn_id)
    box=env['box']
    stone=env['stones']
    for x in [i*.4 for i in range(-12,13) if abs(i*.4-ex)> .86]:
        box('Seeded front edging',(x,-4.97,.17),(.375,.14,.17),rng.choice(stone),.026)

    paths=plan['paths'] if procedural else [rounded(path) for path in plan['routes']]
    for route_index,path in enumerate([] if clipped_walk else paths):
        # Sample by arc length and share cross-sections across adjoining flags.
        lengths=[hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(path,path[1:])]
        length=sum(lengths)
        style=plan['paving']
        rows=ceil(length/({'brick':.26,'stone':.48,'gravel':.29}[style]))
        def sample(distance):
            for a,b,seg in zip(path,path[1:],lengths):
                if distance<=seg:
                    t=distance/seg
                    return a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
                distance-=seg
            return path[-1]
        def point(d,side):
            x,y=sample(d)
            a,b=sample(max(0,d-.05)),sample(min(length,d+.05))
            dx,dy=b[0]-a[0],b[1]-a[1]
            mag=hypot(dx,dy)
            return (x-dy/mag*side,y+dx/mag*side)
        gravel=env['stones'][1]
        for j in range(rows):
            d,e=length*j/rows,length*(j+1)/rows
            z=.187+route_index*.012
            cuts=([-.53,-.18,.18,.53] if j%2 else [-.53,-.35,0,.35,.53]) if style=='brick' else [-.55,rng.uniform(-.15,.15),.55]
            if style=='gravel': cuts=[-.54,.54]
            for left,right in zip(cuts,cuts[1:]):
                gap=0 if style=='gravel' else .012
                outline=[point(d+gap,right-gap),point(e-gap,right-gap),point(e-gap,left+gap),point(d+gap,left+gap)]
                prism('Seeded walk',outline,.12,z,gravel if style=='gravel' else rng.choice(env['bricks'] if style=='brick' else stone))
            if style=='gravel':
                for k in range(9):
                    x,y=point(rng.uniform(d,e),rng.uniform(-.52,.52))
                    disk('Gravel grains',x,y,rng.uniform(.015,.037),z,.009,rng.choice(stone),6)
    # Small ground texture inside the lawn silhouette.
    for lawn in plan.get('lawns',[]):
        x,y,a,b,_,_=lawn
        for _ in range(int(a*b*32)):
            px=x+rng.uniform(-max(a,b),max(a,b)); py=y+rng.uniform(-max(a,b),max(a,b))
            if in_lawn(px,py,lawn) and not any(near_segment(px,py,v,w,.55) for path in paths for v,w in zip(path,path[1:])):
                disk(lawn_id,px,py,.017,.156,.012,env['grass2'],4)
    def block(name,x,y,z,dimensions,material):
        return box(name,(fx+x,fy+y,z),dimensions,material,.026)
    wood,light=env['wood'],env['woodlight']
    kind=plan['focal']
    def roof(width,depth,eave,height,material):
        for side in (-1,1):
            obj=block('Pitched roof',side*width/4,0,eave+height/2,(hypot(width/2,height)+.10,depth,.105),material)
            from math import atan2
            obj.rotation_euler.y=side*atan2(height,width/2)
        block('Roof ridge',0,0,eave+height+.035,(.13,depth+.04,.12),light)
    if kind=='shed':
        block('Potting shed',0,0,.99,(1.93,1.24,1.74),wood)
        for i in range(13):
            block('Painted timber siding',-.90+i*.15,-.646,1,(.139,.052,1.66),env['iron'])
        block('Shed door',-.41,-.69,.82,(.63,.075,1.35),wood)
        block('Door latch',-.19,-.75,.82,(.09,.08,.08),light)
        block('Window frame',.48,-.69,1.27,(.65,.10,.63),light)
        glass=env['mat']('Cottage window',(.21,.38,.41))
        for u in (-.135,.135):
            for v in (-.13,.13): block('Window pane',.48+u,-.75,1.27+v,(.225,.04,.21),glass)
        roof(2.24,1.57,1.85,.64,env['bricks'][0])
    elif kind in ('well','pavilion'):
        size=.70 if kind=='pavilion' else .53
        for side in (-1,1):
            for y in ((-.50,.50) if kind=='pavilion' else (0,)):
                block('Oak post',side*size,y,1.19,(.12,.12,2.10),wood)
        if kind=='well':
            for j in range(3):
                for k in range(12):
                    a=(k+j*.5)*tau/12; b=a+tau/12-.025
                    prism('Well masonry',[(fx+r*cos(t),fy+r*sin(t)) for r,t in ((.66,a),(.66,b),(.44,b),(.44,a))],.13+j*.23,.35+j*.23,rng.choice(stone))
            disk('Well water',fx,fy,.46,.27,.03,env['darkleaf'])
        else:
            block('Pavilion deck',0,0,.21,(1.65,1.23,.17),light)
            block('Pavilion seat',0,.30,.65,(1.43,.40,.12),wood)
            block('Pavilion back',0,.53,.94,(1.43,.10,.48),env['iron'])
        roof(size*2+.47,1.63,2.20,.54,env['iron'] if kind=='pavilion' else env['bricks'][1])
    elif kind=='bath':
        disk('Stone plinth',fx,fy,.52,.12,.21,stone[1])
        disk('Stone pedestal',fx,fy,.23,.33,.66,stone[0])
        for level in range(5):
            disk('Birdbath basin',fx,fy,.31+.085*level,.98+level*.085,.09,stone[2])
        disk('Birdbath water',fx,fy,.57,1.407,.015,env['mat']('Still blue water',(.28,.53,.58)))
    for (name,material),(verts,faces) in batches.items():
        mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.materials.append(bpy.data.materials[material])
        obj=bpy.data.objects.new(name,mesh); scene.collection.objects.link(obj)
    from cottage_species import replace_adult_meshes
    replace_adult_meshes(env, layout)
