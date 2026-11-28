"""Additional masonry and foliage for the White Garden asset catalogue."""
import math

from mathutils import Vector
from white_garden_details import Surface, blade, radial, rng, stem, UP


def tower(material, block):
    mortar = material("Recessed lime joints",(.13,.085,.052),(.31,.23,.16),23)
    block("Tower core",(0,0,1.91),(1.52,1.52,3.82),mortar,.012)
    bricks = [material(f"Kiln brick {i}",(.13+.02*i,.044+.007*i,.021),
                       (.37+.025*i,.12+.014*i,.059+.006*i),20) for i in range(5)]
    # Batch the brick faces so the assembled tower can be instanced as a single mesh.
    masonry=Surface("Running-bond brickwork",bricks)
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for row in range(26):
        for side in range(4):
            along=radial(side*math.pi/2)
            outward=radial((side-1)*math.pi/2)
            for i in range(6):
                left=max(-.8,-.8+i*.32-(row%2)*.16)
                right=min(.8,-.8+(i+1)*.32-(row%2)*.16)
                if right-left<.04:
                    continue
                if abs((right+left)/2)<.19 and row in (14,15,16,17,18):
                    continue
                pts=[along*x+outward*y+UP*z for z in (row*.147+.003,(row+1)*.147-.006)
                     for x,y in ((left+.004,.74),(right-.004,.74),(right-.004,.80),(left+.004,.80))]
                masonry.patch(pts,faces,rng.randrange(5))
    obj=masonry.finish()
    for face in obj.data.polygons:
        face.use_smooth=False
    cap=material("Weathered sandstone",(.22,.16,.105),(.49,.36,.22),27)
    block("Plinth",(0,0,.095),(1.76,1.76,.19),cap,.025)
    block("Parapet string course",(0,0,3.84),(1.76,1.76,.15),cap,.02)
    for side in range(4):
        angle=side*math.pi/2
        for i in (-1,0,1):
            point=radial(angle)*.70+radial(angle+math.pi/2)*(.49*i)
            block("Brick parapet merlon",(point.x,point.y,4.04),(.29,.29,.32),bricks[1],.014)


def herbaceous(material,kind):
    colors=[material(f"{kind} leaf {i}",(.015+.008*i,.052+.016*i,.017),
                     (.10+.038*i,.23+.043*i,.07+.012*i),29) for i in range(3)]
    mesh=Surface(kind+" foliage",colors)
    count={"hosta":38,"bergenia":28,"hartstongue":43}[kind]
    for j in range(count):
        a=j*2.39996+rng.uniform(-.12,.12)
        d=radial(a)
        root=d*rng.uniform(0,.13)
        length=rng.uniform(.22,.48)
        h=rng.uniform(.12,.28)
        neck=root+d*.06+UP*h
        stem(mesh,root,neck,.009,0)
        if kind=="hartstongue":
            blade(mesh,neck,d*length+UP*rng.uniform(.06,.25),.042,1+j%2,.28,3)
            continue
        # Broad cupped blades with raised radiating ribs, rounded on bergenia.
        side=radial(a+math.pi/2)
        vs=[]; fs=[]
        for row in range(17):
            t=row/16
            width=(.14 if kind=="hosta" else .19)*max(.006,math.sin(math.pi*t)**(.72 if kind=="hosta" else .43))
            for col in range(13):
                u=(col-6)/6
                rib=abs(math.cos(u*math.pi*3+.75*t))*.010
                rise=.16*math.sin(t*math.pi)-.07*t+(abs(u)*.042+rib)*math.sin(t*math.pi)
                vs.append(neck+d*(t*length)+side*(u*width)+UP*rise)
                if row and col:
                    n=row*13+col
                    fs.append((n-14,n-13,n,n-1))
        mesh.patch(vs,fs,j%3)
    mesh.finish()
