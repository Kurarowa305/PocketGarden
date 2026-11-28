"""Unclipped yew and unmown turf for the first three growth stages."""
from math import cos, pi, sin
from random import Random

import bpy
from mathutils import Vector
from white_garden_details import Surface, TAU, UP, radial, stem


def palette(name, colors):
    materials = []
    for index, color in enumerate(colors):
        mat = bpy.data.materials.new(f"{name} {index}")
        mat.diffuse_color = (*color, 1)
        materials.append(mat)
    return materials


def shoot(surface, origin, direction, width, color):
    side = direction.cross(UP).normalized() * width
    mid = origin + direction*.57
    surface.patch([origin, mid-side, mid+UP*width, mid+side, origin+direction],
                  [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],color)


def yew(surface, kind, stage):
    ring = kind == "ring"
    count = 18 if ring else 7
    height = {"yew":1.72,"low-yew":.65,"ring":2.2}[kind] * (.24,.62,1.02)[stage]
    for i in range(count):
        rng = Random(3841+i)
        if ring:
            angle = (i//9)*pi + .48 + (pi-.96)*(i%9)/8
            root = radial(angle)*(1.345+rng.uniform(-.04,.04))
        else:
            root = Vector((-1.14+2.28*i/(count-1),rng.uniform(-.075,.075),0))
        h = height*rng.uniform(.78,1.14)
        leader = UP*h + radial(rng.random()*TAU)*(.08*h)
        stem(surface,root,root+leader,.012+.009*h,0)
        for j in range((13,25,40)[stage]):
            r = Random(6217*i+j)
            t = r.uniform(.09,.96)
            a = TAU*r.random()
            outward = radial(a)
            reach = (.13,.23,.34)[stage]*(1.18-.70*t)*r.uniform(.72,1.25)
            branch = outward*reach + UP*(reach*r.uniform(.38,1.30))
            start = root+leader*t
            stem(surface,start,start+branch,.006,0)
            for k in range(7):
                pos = start+branch*k/8
                for sign in (-1,1):
                    twig = radial(a+sign*.78)*reach*(.63-.047*k)+UP*reach*.22
                    color = 1+r.randrange(3)
                    shoot(surface,pos,twig,reach*.053,color)
                    for n in range(4):
                        needle=radial(a+sign*(1.05+n*.13))*reach*.21+UP*reach*.10
                        shoot(surface,pos+twig*n/4,needle,.006,color)


def turf(surface, stage):
    # Persistent tussock centres: early shoots spread and colonise the intervening ground.
    for i in range((52,170,380)[stage]):
        r=Random(9109+i)
        x,y=r.uniform(-1.45,1.45),r.uniform(-1.15,1.15)
        tall=r.uniform(.6,1.4)*(.085,.15,.235)[stage]
        spread=(.045,.080,.105)[stage]
        for j in range((16,28,40)[stage]):
            a=r.random()*TAU
            root=Vector((x,y,.008))+radial(a)*spread*r.random()
            direction=radial(a)*tall*r.uniform(.25,.85)+UP*tall*r.uniform(.45,1.23)
            shoot(surface,root,direction,r.uniform(.005,.012),r.randrange(3))


def natural_stage(kind, stage):
    if kind=="lawn":
        mesh=Surface("Unmown turf",palette("Grass",[(.06,.16,.025),(.14,.29,.045),(.29,.38,.07)]))
        turf(mesh,stage)
    else:
        mesh=Surface("Unclipped yew",palette("Yew",[(.13,.081,.034),(.022,.072,.014),
                                                    (.048,.14,.026),(.11,.22,.042)]))
        yew(mesh,kind,stage)
    obj=mesh.finish()
    group=bpy.data.collections.new(f"{kind} natural stage {stage+1}")
    for owner in list(obj.users_collection):
        owner.objects.unlink(obj)
    group.objects.link(obj)
    return group
