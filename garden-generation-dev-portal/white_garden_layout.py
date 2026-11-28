"""Seeded rectangular garden rooms, connected paths and mature planting."""
from dataclasses import dataclass, field, replace
from itertools import combinations
from math import ceil, pi, tau
from random import Random

NATURAL = {"field-maple", "hazel", "ivy", "sedge", "fern"}
HALF = 8
BRANCH = .76
GREENS = ('sedge','fern','lambs-ear','hosta','bergenia','hartstongue')


@dataclass
class Room:
    left: float
    right: float
    front: float
    back: float
    entry_at_front: bool
    lawn: bool = False

    @property
    def width(self):
        return self.right-self.left

    @property
    def depth(self):
        return self.back-self.front


@dataclass
class Garden:
    seed: int
    axis: float
    rotation: float
    parts: list = field(default_factory=list)
    rooms: list = field(default_factory=list)
    branches: int = 0
    groups: int = 0

    def place(self, asset, x, y, z=0, scale=(1,1,1), angle=0):
        self.parts.append((asset,x,y,z,scale,angle))


def layout(seed):
    if type(seed) is not int or not 0 <= seed <= 0xffffffff:
        raise ValueError("Layout seed must be an unsigned 32-bit integer")
    rng = Random(seed)
    g = Garden(seed,rng.uniform(-1.65,1.65),rng.choice((0,pi/2,pi,-pi/2)))
    crown = rng.uniform(5.0,5.65)
    end = crown-2.30

    def path(x,y,length,width,vertical=False):
        n = max(1,round(length/.56))
        step = length/n
        for i in range(n):
            along = (i+.5)*step-length/2
            for lane in (-width/4,width/4):
                dx,dy = (lane,along) if vertical else (along,lane)
                g.place("stone",x+dx,y+dy,.085,((width/2-.008)/.55,(step-.008)/.55,.55),
                        0 if vertical else pi/2)

    def turf(x0,x1,y0,y1):
        g.place("lawn",(x0+x1)/2,(y0+y1)/2,.005,((x1-x0)/3,(y1-y0)/2.4,1))

    def hedge(x,y,length,high=False,vertical=False):
        if length > .08:
            g.place("yew" if high else "low-yew",x,y,.045,
                    (length/2.6,.61 if high else .53,rng.uniform(.87,1.04)),pi/2 if vertical else 0)

    g.place("base",0,0,-.5,(6.4,6.4,.5/.36))
    path(g.axis,0,16,1,True)
    g.place("ring",g.axis,crown,.075,(1.4,1.4,1),pi/2)

    for side in (-1,1):
        left,right = (-HALF,g.axis-.5) if side<0 else (g.axis+.5,HALF)
        rows = rng.choice((2,3))
        weights = [rng.uniform(.45,2.1) for _ in range(rows)]
        free = end+HALF-(rows-1)*BRANCH
        y = -HALF
        for i,w in enumerate(weights):
            stop = y+2.1+(free-rows*2.1)*w/sum(weights)
            if i<rows-1:
                path((left+right)/2,stop+BRANCH/2,right-left,BRANCH)
                g.branches += 1
            spans = [(left,right)]
            if right-left>6 and rng.random()<.57:
                split = rng.uniform(left+2.45,right-2.45)
                spans = [(left,split-BRANCH/2),(split+BRANCH/2,right)]
                path(split,(y+stop)/2,stop-y,BRANCH,True)
                g.branches += 1
            # Every room opens directly onto an adjoining transverse path.
            entry_front = i>0 and (i==rows-1 or rng.random()<.5)
            g.rooms.extend(Room(a,b,y,stop,entry_front) for a,b in spans)
            y=stop+BRANCH

    lawns = rng.sample(g.rooms,rng.randint(1,max(1,len(g.rooms)//2)))
    # The original model turfed the whole rear terrace and the sampled rooms.
    # Preserve its per-seed area baseline while retaining at least one whole lawn room.
    rear_depth = HALF-end
    target = (16*rear_depth+sum(r.width*r.depth for r in lawns))/2
    options = (subset for n in range(1,len(g.rooms)-1) for subset in combinations(g.rooms,n))
    def rear_width(subset):
        return (target-sum(r.width*r.depth for r in subset))/rear_depth
    chosen = min((subset for subset in options if 4.4 <= rear_width(subset) <= 10.4),
                 key=lambda subset: (abs(rear_width(subset)-7),sum(r not in lawns for r in subset)),
                 default=())
    if not chosen:
        # If whole rooms cannot meet the budget, bisect the sampled lawns and
        # plant one half of each. Their entrances still face the same branch.
        chosen=[]
        for room in lawns:
            split=(room.left+room.right)/2
            g.rooms.append(replace(room,left=split))
            room.right=split
            chosen.append(room)
    for room in chosen:
        room.lawn=True
    stripe=rear_width(chosen)
    rear_left=max(-HALF,min(HALF-stripe,g.axis-stripe/2))
    rear_right=rear_left+stripe
    turf(rear_left,rear_right,end,HALF)
    wings=[(-HALF,rear_left),(rear_right,HALF)]
    a,b = rng.choice([(a,b) for a,b in wings if b-a>=2.4])
    tx=rng.uniform(a+1.05,b-1.05)
    ty=rng.uniform(end+1.1,HALF-1.1)
    g.place("tower",tx,ty,.045,(1,1,rng.uniform(.95,1.08)),rng.randrange(4)*pi/2)

    def plant_border(left,right,front,back,exclude_tower=False):
        width,depth=right-left,back-front
        def cells(spacing):
            nx,ny=ceil(width/spacing),ceil(depth/spacing)
            for ix in range(nx):
                for iy in range(ny):
                    x=left+(ix+.5)*width/nx
                    y=front+(iy+.5)*depth/ny
                    if exclude_tower and abs(x-tx)<1.02 and abs(y-ty)<1.02:
                        continue
                    yield x,y
        for x,y in cells(.36):
            g.place("ivy",x,y,.025,(1.08,1.08,.8),rng.random()*tau)
        points=list(cells(.80))
        if not points:
            return
        # A compact island of a single white species within each green drift.
        cx,cy=rng.choice(points)
        whites=set(sorted(points,key=lambda p:(p[0]-cx)**2+(p[1]-cy)**2)
                   [:max(1,round(.20*len(points)))])
        flower=rng.choice(("rose","delphinium","geranium"))
        green_patch=rng.sample(GREENS,3)
        g.groups+=1
        for x,y in points:
            kind=flower if (x,y) in whites else rng.choice(green_patch)
            size=min(1,width/ceil(width/.80)/.85,depth/ceil(depth/.80)/.85)*rng.uniform(.90,1.06)
            g.place(kind,x,y,.055,(size,)*3,rng.random()*tau)

    for a,b in wings:
        if b>a:
            plant_border(a,b,end,HALF,exclude_tower=True)
    beds = [r for r in g.rooms if not r.lawn]
    by_area = sorted(beds,key=lambda r:r.width*r.depth,reverse=True)
    maple_room,hazel_room = by_area[:2]
    brick_room = max(g.rooms,key=lambda r:r.width)
    for room in g.rooms:
        l,r,b,t = room.left,room.right,room.front,room.back
        w,d = room.width,room.depth
        mid=(l+r)/2
        door=rng.uniform(l+w*.4,l+w*.6)
        gate_y = b+.18 if room.entry_at_front else t-.18
        gate_width = 1.06
        if room is brick_room:
            gate_width=2.64
            door=mid
            g.place("brick",door,gate_y,.055,(1.1,1,1.06))
        for lo,hi in ((l+.14,door-gate_width/2),(door+gate_width/2,r-.14)):
            hedge((lo+hi)/2,gate_y,hi-lo)
        back_y = t-.18 if room.entry_at_front else b+.18
        hedge(mid,back_y,w-.24,high=rng.random()<.48)
        # One long side frames the room; the other stays open to the next view.
        outer = l+.17 if mid<g.axis else r-.17
        hedge(outer,(b+t)/2,d-.44,high=room is maple_room or rng.random()<.50,vertical=True)
        if room.lawn:
            turf(l,r,b,t)
            continue
        # A paved walk from the entrance divides two fully planted borders.
        walk=.65
        entry = b if room.entry_at_front else t
        path(door,(entry+back_y)/2,abs(back_y-entry),walk,True)
        for a,z in ((l,door-walk/2),(door+walk/2,r)):
            plant_border(a,z,b,t)
        if room is maple_room or room is hazel_room:
            a,z = (l,door-walk/2) if door-l>r-door else (door+walk/2,r)
            kind = "field-maple" if room is maple_room else "hazel"
            size = min(.82,(z-a)/4) if kind=="field-maple" else min(.96,(z-a)/2.4)
            g.place(kind,(a+z)/2,(b+t)/2,.055,(size,)*3,rng.random()*tau)

    return g


def prepare_growth(config, seed):
    garden = layout(seed)
    plants = {plant["id"] for plant in config["plants"]}
    units = [dict(id=f"plant-{i}", species=kind, x=x, y=y)
             for i,(kind,x,y,*_) in enumerate(garden.parts) if kind in plants]
    return dict(config, groundPlan=dict(parts=garden.parts, rotation=garden.rotation, seed=seed),
                layout=units, planting=dict(gussuri=ceil(len(units)/3),
                                            suyasuya=ceil(len(units)/5), missing=ceil(len(units)/5)))
