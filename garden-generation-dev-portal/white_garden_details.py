"""Fine geometry for the mature White Garden catalogue models (Blender)."""
import math
import random

import bpy
from mathutils import Vector

TAU = math.tau
rng = random.Random(241)
UP = Vector((0, 0, 1))


class Surface:
    """Collect many small botanical forms into one editable mesh."""
    def __init__(self, name, materials):
        self.name = name
        self.materials = materials
        self.vertices = []
        self.faces = []
        self.indices = []

    def patch(self, vertices, faces, color):
        offset = len(self.vertices)
        self.vertices.extend(tuple(v) for v in vertices)
        self.faces.extend(tuple(offset+i for i in face) for face in faces)
        self.indices.extend([color]*len(faces))

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        for mat in self.materials:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.indices)
        for polygon in mesh.polygons:
            polygon.use_smooth = True
        return obj


def radial(angle):
    return Vector((math.cos(angle), math.sin(angle), 0))


def blade(surface, p, direction, width, color, fold=.13, lobes=0):
    side = direction.cross(UP)
    if side.length < .0001:
        side = Vector((1,0,0))
    side.normalize()
    ridge = side.cross(direction).normalized()
    if ridge.z < 0:
        ridge.negate()
    vs, fs = [], []
    for j in range(17):
        t = j/16
        spread = max(.008, math.sin(math.pi*t)**.8)
        if color in (3,4):
            spread = max(.02, math.sin(math.pi*t)**.42 * (.57+.67*t))
        if lobes:
            spread *= .78+.22*math.cos(lobes*TAU*t)
        middle = p+direction*t+UP*(width*.52*math.sin(math.pi*t))
        for u in (-1,0,1):
            vs.append(middle + side*(u*width*spread) + ridge*((1-abs(u))*width*fold*spread))
        if j:
            a=(j-1)*3
            fs.extend([(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)])
    surface.patch(vs,fs,color)


def stem(surface, a, b, radius, color):
    axis=(b-a).normalized()
    side=axis.cross(Vector((.7,.3,.1))).normalized()
    other=axis.cross(side)
    vs=[point+(side*math.cos(j*TAU/5)+other*math.sin(j*TAU/5))*r
        for point,r in ((a,radius),(b,radius*.68)) for j in range(5)]
    surface.patch(vs,[(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)],color)


def foliage(mat, ring):
    colors=[mat("Yew needles "+str(i), (.012*v,.031*v,.004*v), (.10*v,.17*v,.023*v),24)
            for i,v in enumerate((.58,1.05,1.58,2.10))]
    mesh=Surface("Yew sprays",colors)
    for _ in range(22500 if ring else 7800):
        if ring:
            angle=rng.choice((0,math.pi))+rng.uniform(.37,math.pi-.37)
            radius=rng.choice((1.15,1.54))
            normal=radial(angle)*(1 if radius>1.3 else -1)
            z=rng.uniform(.015,2.195)
            if rng.random()<.32:
                normal=UP
                radius=rng.uniform(1.15,1.54)
                z=2.20
            p=radial(angle)*radius+UP*z
        else:
            x,y,z=rng.uniform(-1.3,1.3),rng.uniform(-.31,.31),rng.uniform(.02,1.72)
            face=rng.random()
            if face<.65:
                y=rng.choice((-.31,.31)); normal=Vector((0,1 if y>0 else -1,0))
            elif face<.80:
                x=rng.choice((-1.3,1.3)); normal=Vector((1 if x>0 else -1,0,0))
            else:
                z=1.72; normal=UP
            p=Vector((x,y,z))
        axis=(normal*.7+radial(rng.random()*TAU)*.5+UP*.9).normalized()
        side=axis.cross(Vector((.3,.8,.1))).normalized()
        color=rng.randrange(4)
        for j in range(5):
            root=p+axis*(.012*j)
            for sign in (-1,1):
                tip=root+axis*.028+side*sign*(.023-.002*j)
                mesh.patch([root-axis*.005,root+normal*.010,tip],[(0,1,2)],color)
    mesh.finish()


def grass(mat):
    colors=[mat("Grass blades "+str(i),(.035*v,.083*v,.005),(.17*v,.29*v,.027),48)
            for i,v in enumerate((.72,1,1.32))]
    mesh=Surface("Individual cut blades",colors)
    for _ in range(38000):
        x,y=rng.uniform(-1.5,1.5),rng.uniform(-1.2,1.2)
        stripe=int((y+1.2)/.3)%2
        p=Vector((x,y,.069))
        tip=p+Vector((.013 if stripe else -.013,rng.uniform(-.01,.01),rng.uniform(.018,.042)))
        mesh.patch([p,p+Vector((.005,.004,0)),tip],[(0,1,2)],rng.choice((stripe,stripe+1)))
    mesh.finish()


def flowers(mat, kind):
    silver=kind=="lambs-ear"
    green=(.16,.23,.13) if silver else (.021,.065,.009)
    bright=(.53,.59,.46) if silver else (.15,.26,.033)
    mats=[mat("Leaf "+str(i),tuple(x*v for x in green),tuple(x*v for x in bright),35)
          for i,v in enumerate((.68,.91,1.18))]
    mats+= [mat("Ivory petal",(.76,.72,.58),(.99,.98,.92),32),
            mat("Cream petal",(.80,.77,.68),(.99,.99,.96),46),
            mat("Pollen",(.26,.15,.025),(.79,.56,.14),29)]
    mesh=Surface(kind+" mature clump",mats)
    def bloom(center,r,layers,petals):
        for layer in range(layers):
            for j in range(petals):
                angle=TAU*j/petals+layer*1.8+rng.uniform(-.10,.10)
                outward=radial(angle)
                size=r*(1-.18*layer)
                start=center+UP*r*.13*layer+outward*r*.04
                blade(mesh,start,outward*size+UP*size*(.25+.24*layer+rng.uniform(-.1,.1)),
                      size*(.54 if layers>1 else .66),3+(j+layer)%2,-.32)
        for j in range(7):
            q=center+radial(TAU*j/7)*r*.10
            stem(mesh,q,q+UP*(r*.21),r*.035,5)
    for _ in range(32 if silver else 29):
        a=rng.random()*TAU
        root=radial(a)*(.39*math.sqrt(rng.random()))
        height=rng.uniform(.42,.85) if kind=="rose" else rng.uniform(.24,.49)
        if kind=="delphinium": height=rng.uniform(.58,1.33)
        if silver: height=.12+.20*(1-root.length/.40)+rng.uniform(.01,.10)
        top=root+radial(a)*rng.uniform(.025,.16)+UP*height
        stem(mesh,root,top,.009,0)
        for j in range(8 if silver else 6):
            anchor=root.lerp(top,(j+1)/10)
            angle=rng.random()*TAU
            d=radial(angle)*rng.uniform(.12,.28)+UP*rng.uniform(.015,.14)
            if silver:
                blade(mesh,anchor,d+UP*.055,d.length*.27,rng.randrange(3),.26)
            elif kind in ("geranium","delphinium"):
                leaf_base = anchor + radial(angle)*.055
                stem(mesh,anchor,leaf_base,.0035,1)
                color = rng.randrange(3)
                for k in range(-2,3):
                    reach = d.length*(1-.13*abs(k))
                    blade(mesh,leaf_base,radial(angle+k*.50)*reach+UP*(.025+.06*math.sin(j)),
                          reach*.225,color,.24,4)
            else:
                for k in (-1,1):
                    blade(mesh,anchor,radial(angle+k*.48)*d.length+UP*.06,d.length*.24,rng.randrange(3),.25,6)
        if kind=="delphinium":
            for j in range(13):
                pos=root.lerp(top,.52+.038*j)+radial(j*2.4)*(.045-.002*j)
                bloom(pos,.058-.0026*j,1,5)
        elif kind=="rose":
            bloom(top,.092,4,8)
        elif kind=="geranium":
            bloom(top,.062,1,5)
    mesh.finish()
