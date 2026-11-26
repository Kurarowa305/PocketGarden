"""Build dedicated rose-garden foliage meshes and their growth-stage previews."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_rose_candidates import MODELS, Plant, linear, render_stages


def radial(angle):
    return Vector((cos(angle), sin(angle), 0))


UP = Vector((0, 0, 1))


def box_leaf(plant, base, angle, length, material):
    forward, side = radial(angle), radial(angle + pi/2)
    rows = []
    for j in range(9):
        t = j/8
        width = length * (.008 + .29*sin(pi*t)**.65)
        ridge = base + length*t*forward + length*(.36*t + .16*sin(pi*t))*UP
        rows.append([ridge - width*side - width*.19*UP, ridge,
                     ridge + width*side - width*.19*UP])
    plant.patch(rows, material)


def boxwood(plant, stage):
    # Ascending leaders fork into flattened, opposing sprays of oval leaves.
    size = (.38, .63, .84, 1)[stage]
    for i in range((3, 5, 7, 9)[stage]):
        angle = 2.40*i + plant.rng.uniform(-.20, .20)
        reach = (.10 + .18*abs(sin(i*2.1))) * size
        height = (.43 + .24*(1+cos(i*1.7))/2) * size
        def leader(t):
            return radial(angle)*reach*t**.85 + UP*height*t
        plant.cane([leader(t) for t in (0,.32,.63,1)], .012*size)
        for j in range(2, 7):
            t = j/7
            start = leader(t)
            for sign in (-1,1):
                bearing = angle + sign*(.78+.28*sin(j))
                tip = start + size*(radial(bearing)*(.14-.06*t) + UP*(.09+.04*t))
                plant.cane([start,tip],.0036*size)
                for k in range(1,5):
                    joint = start.lerp(tip,k/4)
                    for flank in (-1,1):
                        box_leaf(plant,joint,bearing+flank*.90, size*(.066-.003*k),
                                 3 if k==4 and j>4 else 1+(i+j+k)%2)


def fan_leaf(plant, base, bearing, radius, colour):
    # Seven lobes share one deeply pleated blade, open at the petiole.
    rows = []
    for ring in range(5):
        t = .015 + .985*ring/4
        row = []
        for j in range(57):
            u = j/56
            angle = bearing + (u-.5)*1.66*pi
            fold = -cos(7*tau*u)
            edge = .91 + .076*fold + .014*(j%2)
            reach = t*radius*edge
            z = radius*(.22*sin(pi*t) - .23*t*t + .10*t*fold - .13*t*cos(angle-bearing))
            row.append(base + radial(angle)*reach + UP*z)
        rows.append(row)
    plant.patch(rows,colour)


def alchemilla(plant, stage):
    size = (.35,.56,.81,.95,1)[stage]
    for i in range((4,8,14,17,19)[stage]):
        a = i*2.40 + plant.rng.uniform(-.16,.16)
        outer = (i%3)/2
        reach = size*(.075+.16*outer)
        tip = radial(a)*reach + UP*size*(.23-.09*outer+plant.rng.uniform(-.025,.025))
        plant.cane([Vector((0,0,0)),tip*.54+UP*.025*size,tip], .005*size)
        fan_leaf(plant,tip,a,size*plant.rng.uniform(.105,.15),1+i%3)
    if stage < 3:
        return
    for i in range(5):
        a=i*2.40
        stem=radial(a)*.14 + UP*(.29+.08*plant.rng.random())
        plant.cane([Vector((0,0,0)),stem*.5,stem],.005)
        for j in range(4):
            angle = a+j*2.4
            sprig=stem + radial(angle)*.058 + UP*.052
            plant.cane([stem,sprig],.0024)
            if stage == 4:
                for k in range(5):
                    d=radial(k*2.4+j)
                    tip=sprig+d*.028+UP*plant.rng.uniform(.005,.035)
                    plant.cane([sprig,tip],.0014)
                    rim=[tip+radial(n*tau/8)*(.012 if n%2==0 else .005)
                         +UP*(.004 if n%2==0 else 0) for n in range(9)]
                    plant.patch([[tip+UP*.001]*9,rim],4)


def build(key, stage, last):
    plant = Plant(47 if key=="boxwood" else 19)
    if key=="boxwood":
        boxwood(plant,stage)
        colours=("756448","365c3b","528051","88ab69")
    else:
        alchemilla(plant,stage)
        colours=("859751","689852","83ac64","a0ba73","cddc65")
    name = "rose-foliage-"+key + (f"-stage-{stage}" if stage<last else "")
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(plant.vertices,[],plant.faces)
    for label,colour in zip(("Stem","Mature leaves","Leaf green","New leaves","Blossoms"),colours):
        material=bpy.data.materials.new(label)
        material.diffuse_color=(*linear(colour),1)
        mesh.materials.append(material)
    mesh.polygons.foreach_set("material_index",plant.indices)
    mesh.polygons.foreach_set("use_smooth",[True]*len(plant.faces))
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.asset_mark()
    return obj


if __name__=="__main__":
    MODELS.mkdir(parents=True,exist_ok=True)
    for key,last in (("boxwood",3),("alchemilla",4)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        render_stages([build(key,i,last) for i in range(last+1)])
