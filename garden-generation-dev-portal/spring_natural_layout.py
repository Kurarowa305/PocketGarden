"""Deterministic placement of mature spring garden assets, in metres."""
from math import cos, hypot, pi, sin, tau
from random import Random

LOW = ("primrose", "wood-anemone", "tulip", "petunia", "orlaya", "poppy",
       "calamint", "pansy", "viola")
TALL = ("foxglove", "allium", "salvia", "lupin", "snapdragon", "campanula")
HALF = 4.0


def path_center(plan, y):
    t = (y - plan["bend_y"]) * plan["frequency"]
    return plan["offset"] + plan["swing"] * cos(t) + plan["lean"] * (y-plan["bend_y"])**2/16


def path_width(plan, y):
    """Half-width including the path asset's grassy fringe."""
    return .49 + .055*sin(2.1*y + plan["phase"])


def layout(seed):
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("配置シードは 0〜4294967295 の整数です。")
    rng = Random(seed)
    side = rng.choice((-1, 1))
    plan = dict(offset=rng.uniform(-.48,.48), swing=side*rng.uniform(.80,1.42),
                bend_y=rng.uniform(-1.0,1.35), frequency=rng.uniform(.72,.96),
                lean=rng.uniform(-.26,.26), phase=rng.uniform(0,tau))
    by = plan["bend_y"]
    bx = path_center(plan, by) + side*(path_width(plan, by)+.30)
    plants = []

    def plant(kind, x, y, scale):
        plants.append((kind, x, y, scale, rng.uniform(0,tau)))

    def room(x, y, radius, tall=False):
        if max(abs(x), abs(y)) + radius > HALF:
            return False
        if abs(x - path_center(plan, y)) < path_width(plan,y) + radius*1.35:
            return False
        # Include the footwell and keep the bench visible from the path.
        if abs(y-by) < .83+radius and -.36-radius < (bx-x)*side < .88+radius:
            return False
        return not (tall and abs(y-by) < .9+radius and 0 < (bx-x)*side < 2.4)

    # Tree foliage can overhang a bed. Keep its trunk clear of the route.
    trees = []
    candidates = [(x,y) for x in (-2.85,-1.85,1.85,2.85)
                  for y in (1.85,2.8) if room(x,y,.56,True) and hypot(x-bx,y-by)>1.85]
    rng.shuffle(candidates)
    tree_target = rng.randint(1,2)
    for x,y in candidates:
        if all(hypot(x-a,y-b)>2.7 for a,b in trees):
            trees.append((x,y))
            plant("field-maple", x,y,rng.uniform(.54,.69))
            if len(trees) == tree_target:
                break

    shrubs = []
    spots = [(x*.40,y*.40) for x in range(-8,9) for y in range(-5,9)]
    rng.shuffle(spots)
    for x,y in spots:
        if room(x,y,.49,True) and all(hypot(x-a,y-b)>1.15 for a,b in trees+shrubs):
            shrubs.append((x,y))
            plant("hazel", x,y,rng.uniform(.48,.67))
            if len(shrubs) == 6:
                break

    low_palette = rng.sample(LOW,rng.randint(2,4))
    tall_palette = rng.sample(TALL,rng.randint(1,2))
    # Several neighbouring clumps of the same species make a legible drift.
    drifts = low_palette + tall_palette
    drifts += rng.choices(low_palette,k=9-len(low_palette))
    drifts += rng.choices(tall_palette,k=4-len(tall_palette))
    rng.shuffle(drifts)
    blooms = []

    def flower_room(kind, x, y):
        if not room(x,y,.33,kind in TALL):
            return False
        if any(hypot(x-a,y-b)<.74 for a,b in trees+shrubs):
            return False
        if any(hypot(x-a,y-b)<.38 for a,b in blooms):
            return False
        if kind == "wood-anemone":
            return any(hypot(x-a,y-b)<1.70 for a,b in trees+shrubs)
        return kind == "primrose" or all(hypot(x-a,y-b)>1.15 for a,b in trees)

    for kind in drifts:
        for _ in range(500):
            cx,cy = rng.uniform(-3.6,3.6),rng.uniform(-3.6,3.6)
            if flower_room(kind,cx,cy) and all(hypot(cx-a,cy-b)>.85 for a,b in blooms):
                break
        else:
            continue
        blooms.append((cx,cy))
        plant(kind,cx,cy,rng.uniform(1.12,1.40))
        neighbours = rng.randint(2,4) if kind in LOW else rng.randint(1,2)
        for _ in range(100):
            angle = rng.uniform(0,tau)
            distance = rng.uniform(.40,.83)
            x,y = cx+cos(angle)*distance, cy+sin(angle)*distance
            if flower_room(kind,x,y):
                plant(kind,x,y,rng.uniform(1.06,1.36))
                blooms.append((x,y))
                neighbours -= 1
                if neighbours == 0:
                    break

    drift = rng.uniform(0,tau)
    for i in range(19):
        for j in range(19):
            x = -3.82+i*.425+rng.uniform(-.12,.12)
            y = -3.82+j*.425+rng.uniform(-.12,.12)
            if not room(x,y,.15):
                continue
            under = any(hypot(x-a,y-b)<.70 for a,b in shrubs+trees)
            low = under or any(hypot(x-a,y-b)<.52 for a,b in blooms)
            if low or rng.random()<.23:
                kind = "ivy"
            elif sin(x*1.8+drift)+cos(y*1.4-drift)+rng.uniform(-1.2,1.2)>0:
                kind = "fern"
            else:
                kind = "sedge"
            scale = rng.uniform(.65,.95)
            if kind != "ivy" and not room(x,y,.41*scale):
                kind = "ivy"
            plant(kind,x,y,scale)
    return dict(seed=seed, path=plan, bench=(bx,by,-side*pi/2), plants=plants)



def prepare_growth(config, seed):
    from math import ceil
    ground = layout(seed)
    units = [dict(species=kind, x=x, y=y, scale=size, angle=angle)
             for kind, x, y, size, angle in ground.pop("plants")]
    return dict(config, groundPlan=ground, layout=units,
                planting=dict(gussuri=ceil(len(units)/3), suyasuya=ceil(len(units)/5),
                              missing=ceil(len(units)/5)))
