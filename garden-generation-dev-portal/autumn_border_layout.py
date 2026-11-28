"""Deterministic mature planting plan, in metres; the central path can follow either garden axis."""
from dataclasses import dataclass, replace
from math import pi, tau
from random import Random


# Model footprint along the path (left, right) and towards the edging.
ORNAMENT_BOUNDS = {"birdbath":(-.32,.32,.32), "sundial":(-.22,.22,.22),
                   "watering-can":(-.156,.411,.156), "ladder":(-.28,.28,.30),
                   "chair":(-.25,.25,.27)}


@dataclass(frozen=True)
class Unit:
    asset: str
    x: float
    y: float
    z: float = 0
    angle: float = 0
    scale: tuple = (1, 1, 1)


def layout(seed):
    if not 0 <= seed < 2**32:
        raise ValueError("Expected an unsigned 32-bit layout seed")
    rng = Random(seed)
    length = 8.0  # Same footprint as the spring natural garden.
    path_width = 2.0
    brick_width = .135
    bed_start = (path_width / 2) + brick_width
    bed_width = length/2 - bed_start
    boundary = rng.choice(("fence", "brick-wall"))
    surface = rng.choice(("gravel", "turf"))
    # One bulb and one bedding flower frame the walk. A shrub anchors the
    # middle tier and at least one tall grass gives the back its silhouette.
    front = {rng.choice(("saffron","colchicum")):(3,7),
             rng.choice(("viola","petunia","marigold")):(3,6)}
    middle = {"spiraea":(2,4)}
    middle.update({kind:(4,8) for kind in rng.sample(("aster","sedum","rudbeckia","echinacea"),2)})
    back = {rng.choice(("panicum","calamagrostis","miscanthus")):(2,5)}
    back.update({kind:(2,4) for kind in rng.sample(("dahlia","anemone","cosmos","helenium"),2)})
    units = []

    def row(asset, span, pitch, y, z, angle=0, depth_scale=1):
        count = round(span / pitch)
        for i in range(count):
            x = ((i + .5) / count - .5) * span
            units.append(Unit(asset, x, y, z, angle, (span/count/pitch, depth_scale, 1)))

    paving_z = .018
    units.append(Unit(surface,0,0,paving_z))

    def drift(palette, pitch, depth, facing, stagger):
        count = round(length / pitch)
        sequence = []
        while len(sequence) < count:
            for kind in rng.sample(list(palette), len(palette)):
                sequence.extend([kind] * rng.randint(*palette[kind]))
        for i, kind in enumerate(sequence[:count]):
            fraction = i + stagger + rng.uniform(-.10,.10)
            x = (fraction / count - .5) * (length - .28)
            y = facing * (bed_start + depth*bed_width + rng.uniform(-.036,.036))
            size = rng.uniform(.92,1.06)
            units.append(Unit(kind,x,y,angle=rng.random()*tau,scale=(size,)*3))

    for facing in (1, -1):
        angle = 0 if facing == 1 else pi
        for strip in range(2):
            depth = bed_start + (strip+.5)*bed_width/2
            row("bed", length, 2.4, facing*depth, 0, depth_scale=bed_width/3.6)
        row("brick", length, .31, facing*(bed_start-brick_width/2), -.035)
        # +Y is far before rotation; on odd seeds it becomes -X, also far
        # from the fixed camera at (+10,-10).
        if facing < 0:
            units.append(Unit("low-fence",0,facing*(length/2-.09),angle=angle))
        elif boundary == "fence":
            units.append(Unit("fence",0,facing*(length/2-.09),angle=angle))
        else:
            units.append(Unit("brick-wall",0,facing*(length/2-.105),angle=angle))

        # Low tufts knit the entire planting surface together under the crowns.
        for band in range(14):
            count = round(length / .31)
            for i in range(count):
                x = ((i+.35+.30*(band%2))/count-.5)*(length-.22)
                y = facing*(bed_start + (band+.5)*bed_width/14 + rng.uniform(-.04,.04))
                units.append(Unit("sesleria",x,y,angle=rng.random()*tau,
                                  scale=(.86,.86,rng.uniform(.38,.54))))
        for depth, stagger in ((.05,.26),(.115,.74),(.18,.26)):
            drift(front,.22,depth,facing,stagger)
        for depth, stagger in ((.245,.28),(.346,.72),(.447,.28)):
            drift(middle,.39,depth,facing,stagger)
        for depth, stagger in ((.548,.30),(.652,.70),(.756,.30),(.860,.70),(.946,.30)):
            drift(back,.48,depth,facing,stagger)
    sites = [(x,side) for x in (-2.7,0,2.7) for side in (-1,1)]
    remaining = list(ORNAMENT_BOUNDS)
    for x,side in rng.sample(sites,rng.randint(1,2)):
        group = rng.sample(remaining,rng.randint(1,2))
        angle = 0 if side>0 else pi
        center = x+rng.uniform(-.55,.55)
        rims = []
        for kind in group:
            left,right,depth = ORNAMENT_BOUNDS[kind]
            rims.append((left,right,depth) if side>0 else (-right,-left,depth))
        gap = rng.uniform(.025,.05)
        width = sum(right-left for left,right,_ in rims)+gap*(len(group)-1)
        cursor = center-width/2
        for kind,(left,right,depth) in zip(group,rims):
            units.append(Unit(kind,cursor-left,side*(path_width/2-depth-.025),paving_z,angle))
            cursor += right-left+gap
            remaining.remove(kind)
    # With the fixed diagonal camera, the near end is on the left on the Y axis.
    if seed % 2:
        units = [replace(u, x=-u.y, y=u.x, angle=u.angle + pi/2) for u in units]
    return length, boundary, units
