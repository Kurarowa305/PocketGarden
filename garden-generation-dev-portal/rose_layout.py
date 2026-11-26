"""Generate a mature three-bed rose garden from its layout seed."""
import json
from collections import Counter
from math import cos, hypot, pi, sin, tau
from random import Random
import sys

from shapely import LineString, Point, Polygon, box, constrained_delaunay_triangles, contains_xy, line_merge


def extend_foliage_groups(plants, seed):
    """Repeat the bed's foliage mix on nearby rose sites, retaining each flower colour."""
    rng = Random(f"rose-foliage:{seed}")
    for zone in ("left", "center", "right"):
        bed = [p for p in plants if p["zone"] == zone]
        foliage = Counter(p["asset"] for p in bed if not p["asset"].startswith("rose-"))
        available = []
        colours = set()
        for p in bed:
            if not p["asset"].startswith("rose-") or p["asset"].endswith("-climber"):
                continue
            colour = p["asset"].split("-")[1]
            if colour in colours:
                available.append(p)
            colours.add(colour)
        # Add three copies of each initial group, keeping the total number of sites fixed.
        for _ in range(3):
            for species, count in foliage.items():
                if not available:
                    break
                center = rng.choice(available)
                available.sort(key=lambda p: hypot(p["x"]-center["x"],p["y"]-center["y"]))
                for p in available[:count]:
                    p.update(asset=species, scale=rng.uniform(.72,.91))
                del available[:count]


def scatter_foliage(plants, regions, walk, fixed, seed):
    """Sample individual foliage sites while preserving the established inventory."""
    for zone in ("left", "center", "right"):
        bed = [p for p in plants if p["zone"] == zone]
        foliage = [p for p in bed if not p["asset"].startswith("rose-")]
        sites = [(p["x"], p["y"]) for p in bed]
        rng = Random(f"rose-scatter:{seed}:{zone}")
        edging = [p for p in foliage if p["asset"] == "alchemilla"]
        boxwoods = [p for p in foliage if p["asset"] == "boxwood"]
        foliage = edging + boxwoods
        # Space crowns around the full boundary instead of filling a single corner.
        rim = line_merge(regions[zone].boundary.intersection(walk.boundary))
        sections = list(getattr(rim, "geoms", [rim]))
        def along_walk(fraction):
            distance = fraction*rim.length
            for line in sections:
                if distance <= line.length:
                    return line.interpolate(distance)
                distance -= line.length
            return sections[-1].interpolate(sections[-1].length)
        start = rng.random()
        remaining = sites.copy()
        selected = []
        for i in range(len(edging)):
            target = along_walk((start+i/len(edging))%1)
            site = min(remaining, key=lambda q: hypot(q[0]-target.x,q[1]-target.y))
            remaining.remove(site)
            selected.append(site)
        selected.extend(rng.sample(remaining,len(boxwoods)))
        occupied = set(selected)
        vacated = [(p["x"], p["y"]) for p in foliage if (p["x"], p["y"]) not in occupied]
        # Only roses displaced by a foliage plant need to move. Place them at
        # the closest free sites to retain the local colour and height pattern.
        for p in bed:
            position = (p["x"], p["y"])
            if p["asset"].startswith("rose-") and position in occupied:
                nearest = min(vacated, key=lambda q: hypot(q[0]-position[0], q[1]-position[1]))
                p["x"], p["y"] = nearest
                vacated.remove(nearest)
        for p, (x, y) in zip(foliage, selected):
            p.update(x=x, y=y)

        # Vary the gaps around the whole rim, then scatter crowns across a band
        # of soil. Use a separate stream to leave the other plants in place.
        edge_rng = Random(f"alchemilla-edge:{seed}:{zone}")
        gaps = [edge_rng.uniform(.35,1.8)**2 for _ in edging]
        total = sum(gaps)
        band = regions[zone].buffer(-.075).intersection(walk.buffer(.34))
        xmin,ymin,xmax,ymax = band.bounds
        sample_count = max(600,round(120*rim.length*(xmax-xmin)*(ymax-ymin)/band.area))
        xs = [edge_rng.uniform(xmin,xmax) for _ in range(sample_count)]
        ys = [edge_rng.uniform(ymin,ymax) for _ in range(sample_count)]
        candidates = [(x,y) for x,y,inside in zip(xs,ys,contains_xy(band,xs,ys)) if inside]
        occupied = [(p["x"],p["y"]) for p in bed+fixed if p["asset"]!="alchemilla"]
        position = edge_rng.random()
        for plant,gap in zip(edging,gaps):
            position = (position+gap/total)%1
            target = along_walk(position)
            # Among nearby clear spots pick one at random, allowing the leaf fans
            # to step inward or outward instead of tracing a parallel line.
            tx,ty = target.coords[0]
            nearest = sorted(candidates,key=lambda q:hypot(q[0]-tx,q[1]-ty))
            choices = []
            for x,y in nearest:
                if all(hypot(x-u,y-v)>.30 for u,v in occupied):
                    choices.append((x,y))
                    if len(choices)==15:
                        break
            if not choices:
                # A very short frontage can need a second staggered row.
                outer = regions[zone].buffer(-.075).intersection(walk.buffer(.62))
                fallback = [q for q in sites if outer.covers(Point(q))
                            and all(hypot(q[0]-u,q[1]-v)>.26 for u,v in occupied)]
                if not fallback:
                    raise ValueError(f"No path-facing foliage site in {zone} for seed {seed}")
                choices = sorted(fallback,key=lambda q:hypot(q[0]-tx,q[1]-ty))[:4]
            plant["x"],plant["y"] = edge_rng.choice(choices)
            occupied.append((plant["x"],plant["y"]))


def increase_planting(plants, regions, walk, seed):
    """Increase each bed's planting by the same proportion, sampling sites uniformly."""
    for zone, region in regions.items():
        rng = Random(f"rose-additional-plants:{seed}:{zone}")
        bed = [p for p in plants if p["zone"] == zone]
        count = round(len(bed)*.32)
        green_count = sum(not p["asset"].startswith("rose-") for p in bed)
        extra_green = round(count*green_count/len(bed))
        roles = ["foliage"]*extra_green + ["rose"]*(count-extra_green)
        rng.shuffle(roles)
        roses = [p for p in bed if p["asset"].startswith("rose-") and not p["asset"].endswith("-climber")]
        soil = region.buffer(-.22)
        xmin,ymin,xmax,ymax = soil.bounds
        roots = [(p["x"],p["y"]) for p in bed]
        # All sites that fit inside the soil with minimum stem clearance have
        # the same chance of selection, regardless of how much bare soil surrounds them.
        for role in roles:
            for _ in range(10000):
                x,y = rng.uniform(xmin,xmax),rng.uniform(ymin,ymax)
                point = Point(x,y)
                if soil.covers(point) and all(hypot(x-u,y-v)>=.245 for u,v in roots):
                    break
            else:
                raise ValueError(f"No additional planting site in {zone} for seed {seed}")
            if role == "rose":
                nearest = min(roses,key=lambda p:hypot(x-p["x"],y-p["y"]))
                asset = nearest["asset"]
            else:
                asset = "alchemilla" if walk.distance(point)<=.34 else "boxwood"
            plants.append(dict(zone=zone,asset=asset,x=x,y=y,scale=rng.uniform(.87,1.04),
                               angle=rng.uniform(0,tau)))
            roots.append((x,y))


def reference_walk_area(rng):
    """Area budget of the original rose layout, including its seeded loop width."""
    rx, ry = rng.uniform(3.05, 3.36), rng.uniform(2.55, 2.82)
    phases = [rng.uniform(0, tau) for _ in range(3)]
    outline = []
    for i in range(120):
        a = tau*i/120
        r = 1 + .055*cos(3*a+phases[0]) + .032*sin(2*a+phases[1]) + .018*cos(5*a+phases[2])
        outline.append((rx*r*cos(a), -.48+ry*r*sin(a)))
    island = Polygon(outline)
    extent = 5.1
    walk = island.buffer(rng.uniform(.70,.82)).union(box(-.64,-extent,.64,extent)).difference(island)
    return walk.area


def bench_plan(island, loop, rng, tile, arches):
    """Place the seat on soil with a gravel apron overlapping the loop in front."""
    center = island.centroid
    for _ in range(48):
        angle = rng.uniform(0,tau)
        dx,dy = cos(angle),sin(angle)
        ray = LineString([(center.x,center.y),(center.x+12*dx,center.y+12*dy)])
        edge = loop.boundary.intersection(ray)
        if edge.geom_type != "Point":
            continue
        def at(width,depth):
            return (edge.x+dx*depth-dy*width,edge.y+dy*depth+dx*width)
        pad = Polygon([at(-1.14,-.48),at(1.14,-.48),at(1.14,1.18),at(-1.14,1.18)])
        seat = Polygon([at(-.86,.32),at(.86,.32),at(.86,1.02),at(-.86,1.02)])
        if not tile.buffer(-.18).covers(pad) or not pad.disjoint(island) or seat.intersects(loop):
            continue
        if any(pad.distance(Point(x,y))<1.55 for x,y,_ in arches):
            continue
        if any(pad.distance(Point(x,-4.32))<.60 for x in (-1.18,1.18)):
            continue
        x,y = at(0,.67)
        return dict(x=x,y=y,angle=angle-pi/2,pad=list(pad.exterior.coords)[:-1]),pad,seat
    return None


def partition(seed, target):
    rng = Random(f"rose-parcels:{seed}")
    extent = 5.1
    tile = box(-extent,-extent,extent,extent)
    left_exit = rng.choice((False,True))
    for attempt in range(2400):
        # Some area budgets leave little usable soil along one exit orientation.
        # Try the opposite boundary too before exhausting the candidate pool.
        if attempt and attempt % 600 == 0:
            left_exit = not left_exit
        offset = rng.uniform(.7,2.7)
        angle = pi/2 if left_exit else 0
        # In camera view the -X and +Y boundaries are the upper left and upper right.
        arches = [(-d,offset,angle) if left_exit else (offset,d,angle)
                  for d in (3.24,3.97,4.70)]
        cx,cy = rng.uniform(-.65,.65),rng.uniform(-.6,.2)
        rx,ry = rng.uniform(2.65,3.4),rng.uniform(2.35,2.85)
        rotation = rng.uniform(-.85,.85)
        phase = rng.uniform(0,tau)
        lobes = rng.choice((2,3,4))
        points = []
        for i in range(100):
            a = tau*i/100
            r = 1+.12*cos(lobes*a+phase)+.045*sin(3*a-phase)
            x,y = rx*r*cos(a),ry*r*sin(a)
            points.append((cx+x*cos(rotation)-y*sin(rotation),cy+x*sin(rotation)+y*cos(rotation)))
        island = Polygon(points)
        entry = LineString([(0,-extent),(0,-4.15),(rng.uniform(-.65,.65),-3.25),(cx,cy)])
        # Connect the island to the gateway upstream of the first arch. Only the
        # straight segment passes under the three frames, all the way to the edge.
        tail = [(-2.05,offset),(-extent,offset)] if left_exit else [(offset,2.05),(offset,extent)]
        exit_path = LineString([(cx,cy),*tail])
        spurs = entry.buffer(.64,cap_style="flat").union(exit_path.buffer(.64,cap_style="flat"))
        terrace = Polygon()
        def paving(width):
            return island.buffer(width).union(spurs).union(terrace).difference(island).intersection(tile)
        def width_for_budget(upper):
            lo,hi = .42,upper
            if not paving(lo).area <= target <= paving(hi).area:
                return None
            for _ in range(19):
                mid = (lo+hi)/2
                if paving(mid).area < target:
                    lo = mid
                else:
                    hi = mid
            return (lo+hi)/2,hi

        initial_width = width_for_budget(1.18)
        if initial_width is None:
            continue
        candidate = bench_plan(island,island.buffer(initial_width[0]),rng,tile,arches)
        if candidate is None:
            continue
        bench,terrace,seat = candidate
        # Include the apron in the existing paving budget, then recheck the beds.
        adjusted = width_for_budget(initial_width[1])
        if adjusted is None:
            continue
        width,_ = adjusted
        route = island.buffer(width).union(spurs).difference(island)
        if route.intersection(terrace).area<.22 or route.intersects(seat):
            continue
        walk = paving(width)
        free = tile.difference(walk.union(island))
        if free.geom_type != "MultiPolygon" or len(free.geoms)!=2:
            continue
        flank = {}
        for name,side in (("left",-1),("right",1)):
            for piece in free.geoms:
                if piece.covers(Point(side*1.18,-4.32)):
                    flank[name] = piece
        if len(flank)!=2 or flank["left"].equals(flank["right"]):
            continue
        beds = dict(left=flank["left"],center=island,right=flank["right"])
        # Use the cottage edge clearance and require a continuous plantable core
        # large enough for all three foliage groups and the rose colour groups.
        cores = [bed.buffer(-.55) for bed in beds.values()]
        if any(c.geom_type!="Polygon" or c.area<6 or c.area<.35*b.area
               or b.buffer(-.38).area<1.2 for b,c in zip(beds.values(),cores)):
            continue
        corridor = box(-extent,offset-.64,-2.79,offset+.64) if left_exit else box(offset-.64,2.79,offset+.64,extent)
        frame_band = (box(-extent,offset-1.05,-2.79,offset+1.05) if left_exit
                      else box(offset-1.05,2.79,offset+1.05,extent))
        if walk.intersection(frame_band).symmetric_difference(corridor).area > 1e-7:
            continue
        feet = [Point(x+sign*1.05*cos(angle),y+sign*1.05*sin(angle))
                for x,y,angle in arches for sign in (-1,1)]
        if not all(any(b.buffer(-.12).covers(pt) for b in flank.values()) for pt in feet):
            continue
        return island,walk,beds,arches,bench
    raise ValueError(f"No plantable rose layout found for seed {seed}")


ROSE_PATTERNS = (
    ("yellow", "orange", "red", "pink", "lavender", "white"),
    ("red", "pink", "lavender"),
    ("white",),
    ("lavender", "white", "pink"),
    ("red", "pink", "white"),
    ("yellow", "orange"),
    ("red", "yellow", "orange"),
)


def apply_rose_pattern(seed, palettes, plants):
    # Cycle through all seven patterns per block of seeds, rotating the first
    # pattern in each block. Colour selection consumes no placement randomness.
    block, offset = divmod(seed, len(ROSE_PATTERNS))
    colours = ROSE_PATTERNS[(block + offset) % len(ROSE_PATTERNS)]
    if colours == ROSE_PATTERNS[0]:
        return colours
    replacements = {}
    for i, (zone, original) in enumerate(palettes.items()):
        mapping = {old: colours[(i+j) % len(colours)] for j, old in enumerate(original)}
        replacements[zone] = mapping
        palettes[zone] = list(dict.fromkeys(mapping.values()))
    for plant in plants:
        if plant["asset"].startswith("rose-"):
            _, colour, form = plant["asset"].split("-")
            plant["asset"] = f"rose-{replacements[plant['zone']][colour]}-{form}"
    return colours


def layout(seed):
    rng = Random(seed)
    colours = ["yellow", "orange", "red", "pink", "lavender", "white"]
    rng.shuffle(colours)
    palettes = {}
    for i, zone in enumerate(("left", "center", "right")):
        pair = colours[2*i:2*i+2]
        if rng.randrange(2):
            pair.append(rng.choice([c for c in colours if c not in pair]))
        palettes[zone] = pair

    target = reference_walk_area(rng)
    island, walk, regions, arches, bench = partition(seed, target)
    outline = list(island.exterior.coords)[:-1]
    plants = []

    def plant(zone, asset, x, y, size, angle=None):
        plants.append(dict(zone=zone, asset=asset, x=x, y=y, scale=size,
                           angle=rng.uniform(0,tau) if angle is None else angle))

    for sign, zone in ((-1,"left"), (1,"right")):
        plant(zone,"boxwood",sign*1.18,-4.32,.90)
    for i, (cx,cy,angle) in enumerate(arches):
        for sign in (-1,1):
            x,y = cx+sign*1.05*cos(angle),cy+sign*1.05*sin(angle)
            zone = next(k for k,bed in regions.items() if bed.covers(Point(x,y)))
            plant(zone,f"rose-{palettes[zone][0]}-climber",x,y,1,angle)
            plants[-1].update(archSide=sign,archIndex=i)
    bed_start = len(plants)  # Entrance boxwoods and arch climbers have fixed positions.
    spacing = .49
    for zone, bed in regions.items():
        interior = bed.buffer(-.30)
        reserved = [(p["x"],p["y"]) for p in plants if p["zone"] == zone]
        sites = []
        for j in range(24):
            for i in range(22):
                x = -4.89 + spacing*(i+.5*(j%2)) + rng.uniform(-.053,.053)
                y = -4.88 + .445*j + rng.uniform(-.05,.05)
                if interior.covers(Point(x,y)) and all(hypot(x-u,y-v)>.55 for u,v in reserved):
                    sites.append((x,y))
        # Pick compact groups of adjacent planting sites, spaced across the bed.
        centers = []
        # Keep three planting groups so each seed retains its foliage quota.
        for species in rng.sample(["boxwood","alchemilla","extra-foliage"],3):
            count = rng.randint(3,4)
            candidates = []
            for center in sites:
                group = sorted(sites,key=lambda pt:hypot(pt[0]-center[0],pt[1]-center[1]))[:count]
                if hypot(group[-1][0]-center[0],group[-1][1]-center[1]) <= .80:
                    separation = min((hypot(center[0]-u,center[1]-v) for u,v in centers), default=0)
                    candidates.append((separation+rng.uniform(0,1.5),center,group))
            _,center,group = max(candidates)
            centers.append(center)
            for x,y in group:
                plant(zone,species,x,y,rng.uniform(.72,.91))
                sites.remove((x,y))
        # Spread colour anchors across each bed, then repeat the nearest hue in drifts.
        anchors = [rng.choice(sites)]
        for _ in palettes[zone][1:]:
            anchors.append(max(sites,key=lambda pt:min(hypot(pt[0]-x,pt[1]-y) for x,y in anchors)))
        for x,y in sites:
            size = rng.uniform(.87,1.04)
            nearest = min(range(len(anchors)),key=lambda i:hypot(x-anchors[i][0],y-anchors[i][1]))
            colour = palettes[zone][nearest]
            if y < -.85 and (y < -2.1 or bed.boundary.distance(Point(x,y)) < .85):
                form = "groundcover"
            elif rng.random() < (.72 if y>0 else .37):
                form = "standard"
            else:
                form = "cluster"
            plant(zone,f"rose-{colour}-{form}",x,y,size)
    extend_foliage_groups(plants, seed)
    # Resolve the third group after expansion so it keeps its own size and sites.
    extra_species = Random(f"rose-extra-foliage:{seed}")
    by_zone = {zone: extra_species.choice(("boxwood", "alchemilla")) for zone in regions}
    for p in plants:
        if p["asset"] == "extra-foliage":
            p["asset"] = by_zone[p["zone"]]
    scatter_foliage(plants[bed_start:], regions, walk, plants[:bed_start], seed)
    pattern = apply_rose_pattern(seed, palettes, plants)
    increase_planting(plants, regions, walk, seed)
    boundary = island.exterior
    count = round(boundary.length/.36)
    bricks = [list(boundary.interpolate(i/count,normalized=True).coords[0]) for i in range(count)]
    triangles = constrained_delaunay_triangles(walk)
    return dict(seed=seed,bench=bench,arches=arches,roseColours=pattern,palettes=palettes,island=outline,bricks=bricks,plants=plants,
                paving=dict(pavement=[list(t.exterior.coords)[:3] for t in triangles.geoms],
                            pavedArea=walk.area,tileExtent=5.12,paving="gravel"))


if __name__ == "__main__":
    print(json.dumps(layout(int(sys.argv[1]))))
