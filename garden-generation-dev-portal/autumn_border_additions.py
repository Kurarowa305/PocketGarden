"""Mature flowers, seed heads and mown grass for the autumn border."""
from math import tau
from random import Random

from mathutils import Vector

from build_spring_natural import UP, blade, board, branch, direction, flowering_stems, low_flower, mesh, petal

rng = Random(1801)


def saffron():
    for i in range(10):
        a = i*2.4
        root = direction(a)*(.038*i**.5)
        axis = (UP+direction(a)*.32).normalized()
        head = root+axis*rng.uniform(.07,.11)
        branch(root,head,.003,.005,(.52,.45,.51))
        for j in range(6):
            petal(head,axis,j*tau/6+a,.038,.014,.054,(.49,.26,.68))
        for j in range(3):
            tip = head+axis*.052+direction(a+j*2.1)*.016
            branch(head,tip,.0012,.002,(.78,.044,.008))
        for j in range(5):
            blade(root,a+j,.07,.0018,.12,.025,(.057,.17,.060))


def sedum():
    for _, top, a in flowering_stems(13,.18,.52,.073,.028):
        for j in range(7):
            hub = top+direction(a+j*2.4)*(.020*j**.5)+UP*(.045-.002*j)
            branch(top,hub,.0022,.001,(.22,.20,.11))
            for k in range(8):
                flower = hub+direction(k*2.4)*(.007*k**.5)
                for n in range(5):
                    petal(flower,UP,n*tau/5,.005,.0015,.002,(.54,.18,.27))


# Height, stems, rays, petal length, width, lift and central cone height.
DAISIES = {
    "rudbeckia": (.72,12,14,.056,.012,-.019,.020,(.95,.49,.033),(.085,.046,.022)),
    "echinacea": (.84,9,18,.064,.011,-.044,.037,(.65,.24,.37),(.42,.16,.042)),
    "helenium": (1.12,16,14,.038,.012,-.018,.018,(.68,.17,.025),(.33,.16,.039)),
    "cosmos": (1.22,12,8,.051,.024,.009,.007,(.72,.22,.45),(.77,.44,.043)),
    "anemone": (1.05,11,6,.044,.024,.015,.010,(.91,.86,.79),(.87,.58,.09)),
}


def composite(kind):
    h, stems, rays, length, width, lift, cone, color, disc = DAISIES[kind]
    for root, top, a in flowering_stems(stems,.19,h,.105,.022,leaves=0 if kind=="cosmos" else 8):
        if kind=="cosmos":
            for j in range(9):
                node = root.lerp(top,.12+.068*j)
                b = a+j*2.4
                tip = node+direction(b)*.135+UP*.037
                branch(node,tip,.0018,.0006,(.10,.19,.065))
                for k in range(9):
                    for side in (-1,1):
                        blade(node.lerp(tip,k/10),b+side*.78,.042,.0017,.014,.004,(.12,.22,.074))
        axis = (UP+direction(a)*.52).normalized()
        for j in range(rays):
            petal(top,axis,a+j*tau/rays,length,width,lift,color)
        for k in range(70):
            level = (k+.5)/70
            p = top+direction(k*2.4)*(.015*(1-level**2)**.5)+axis*(cone*level)
            branch(p,p+axis*.0028,.0019,.0012,disc)


def miscanthus():
    for i in range(145):
        a = i*2.4
        blade(direction(a)*rng.uniform(.01,.15),a,rng.uniform(.24,.54),.008,
              rng.uniform(.30,.79),.24,(.17,.21,.069))
    for i in range(26):
        a = i*2.4
        root = direction(a)*rng.uniform(.01,.15)
        top = root+direction(a)*rng.uniform(.13,.28)+UP*rng.uniform(1.16,1.51)
        branch(root,top,.003,.0016,(.28,.24,.103))
        for j in range(16):
            node = root.lerp(top,.81+.012*j)
            b = a+j*2.4
            tip = node+direction(b)*(.105-.004*j)+UP*.105
            branch(node,tip,.0012,.0005,(.52,.42,.28))
            for k in range(12):
                blade(node.lerp(tip,k/12),b+k,.016,.0014,.025,.004,(.72,.62,.49))


def turf():
    from autumn_border_layout import PATH_WIDTH
    length, width = 8, PATH_WIDTH
    # One continuous sod surface; scatter blades across its full footprint.
    board("Mown turf",(0,0,-.018),(length,width,.036),(.084,.155,.047))
    grass_rng = Random(1802)
    for _ in range(round(length*width*2000)):
        a = grass_rng.random()*tau
        root = Vector((grass_rng.uniform(-length/2+.01,length/2-.01), grass_rng.uniform(-width/2+.01,width/2-.01), 0))
        side = direction(a)*.0022
        tip = root + direction(a+tau/4)*.009 + UP*grass_rng.uniform(.009,.025)
        mesh("Cut grass",[root-side,root+side,tip],[(0,1,2)],
             grass_rng.choice([(.078,.15,.037),(.12,.21,.053),(.19,.26,.073)]))


ADDITIONS = [
    ("viola",lambda:low_flower("viola")), ("petunia",lambda:low_flower("petunia")),
    ("saffron",saffron), ("sedum",sedum),
    *((kind,lambda kind=kind:composite(kind)) for kind in DAISIES),
    ("miscanthus",miscanthus), ("turf",turf),
]
