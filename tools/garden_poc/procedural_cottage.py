"""Construct and save exact paving and planting parcels before Blender starts."""
import json
from pathlib import Path
from math import hypot, cos, sin, tau
from random import Random
from shapely import constrained_delaunay_triangles, line_merge, union_all
from shapely.affinity import translate
from shapely.geometry import box, Point, LineString
from cottage_ground import rounded, FLOWERS

EDGE = 5.04
PATH_RADIUS = .55
PATH_WIDTH = 2 * PATH_RADIUS
GATE_EXIT = -3.0
CORNER_FOLIAGE = json.loads(Path(__file__).with_name("corner-foliage.json").read_text())
TILE = box(-EDGE,-EDGE,EDGE,EDGE)
OPEN_EDGES = LineString([(-EDGE,EDGE),(-EDGE,-EDGE),(EDGE,-EDGE),(EDGE,EDGE)])


def triangles(poly):
    return [list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(poly).geoms]



def circulation(rng, entry, fx, fy, preferred=None):
    main = [(entry,-EDGE),(entry,-3.8),(rng.uniform(-2.9,2.9),-2),
            (rng.uniform(-2.5,2.5),.1),(rng.uniform(-2.8,2.8),1.75),(fx,fy)]
    if preferred=='loop':
        # Put a loop off-centre so that the opposite border can hold a deep bed.
        side=rng.choice((-1,1))
        outer=side*rng.uniform(3.65,4.30)
        inner=-side*rng.uniform(1.45,2.50)
        front=rng.uniform(-2.38,-2.02)
        back=min(fy-.55,rng.uniform(2.25,3.02))
        join=max(min(entry,max(inner,outer)-.7),min(inner,outer)+.7)
        split=(join,front)
        merge=(fx*.25+(inner+outer)*.375,back)
        common=[(entry,-EDGE),(entry,GATE_EXIT),(entry,GATE_EXIT+.28),split]
        arms=[]
        for flank in (inner,outer):
            arms.append(rounded([split,(flank,front+.10),(flank,back-.15),merge]))
        approach=[common[0]]+rounded(common[1:])
        path=approach+arms[0][1:]+[(fx,fy)]
        return common+[(inner,front+.10),(inner,back-.15),merge,(fx,fy)], [path,arms[1]], 'loop'
    # The arbor extends to y=-3.36. Round the walk only beyond its exit.
    main[1]=(entry,GATE_EXIT+.45)
    path=[(entry,-EDGE)]+rounded([(entry,GATE_EXIT)]+main[1:])
    paths=[path]
    a,b = path[6], path[-4]
    side = -1 if sum(x for x,y in paths[0])>0 else 1
    branch = preferred or rng.choices(('loop','edge'),weights=(6,4))[0]
    if branch=='loop':
        outer=side*rng.uniform(3.0,4.0)
        paths.append(rounded([a,(outer,-1.95),(outer+rng.uniform(-.3,.3),.65),b]))
    elif branch=='edge':
        paths.append(rounded([b,(side*rng.uniform(2.3,3.5),rng.uniform(-.5,1.6)),(side*EDGE,rng.uniform(-2,.8))]))
    return main,paths,branch


def partition(routes, terrace):
    _,paths,branch=routes
    paving=union_all([terrace]+[LineString(path).buffer(PATH_RADIUS,cap_style='flat') for path in paths]).intersection(TILE)
    free=TILE.difference(paving)
    parcels=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    # A usable bed must fit a drift several plants long even after edge clearance.
    if any(p.area<3 or p.buffer(-.38).area<1.2 for p in parcels):
        return None
    if len(parcels)!=2:
        return None
    for lawn in sorted(parcels,key=lambda p:p.area):
        share=lawn.area/TILE.area
        core=lawn.buffer(-PATH_RADIUS)
        if lawn.interiors or core.is_empty or core.geom_type!='Polygon':
            continue
        contact = line_merge(lawn.boundary.intersection(OPEN_EDGES))
        spans = getattr(contact,'geoms',[contact])
        longest = max((span.length for span in spans),default=0)
        if branch=='edge' and longest<2*PATH_WIDTH:
            continue
        if branch=='loop' and (longest>0 or share<.20):
            continue
        if .16<=share<=.34 and core.area>=.35*lawn.area:
            return routes,paving,parcels,lawn
    return None



def fixed_plants(units, beds, lawn, entry, fx, fy, anchors):
    layout=[]

    occupied=[]
    for item in units:
        u=dict(item)
        s=u['species']
        if s in FLOWERS:
            continue
        if s=='lawn':
            root=lawn.representative_point()
            u.update(x=root.x,y=root.y)
        elif s in {'boxwood','climber'}:
            u['x']+=entry
            u['y']=-3.98 if s=='climber' else -4.74
        elif s=='potted':
            u['x']+=fx; u['y']+=fy-4.03
        elif s in {'rose','mock','yew'}:
            if any(hypot(u['x']-x,u['y']-y)<(.80 if s!='yew' else .46) for x,y in anchors): continue
            if not beds.buffer(-(.54 if s!='yew' else .18)).covers(Point(u['x'],u['y'])): continue
        layout.append(u)
        if s!='lawn': occupied.append((u['x'],u['y'],.88 if s in {'rose','mock'} else .46))
    return layout,occupied


def bed_capacity(beds, occupied):
    exclusions=union_all([Point(x,y).buffer(r) for x,y,r in occupied])
    core=beds.difference(exclusions).buffer(-PATH_RADIUS)
    parts=getattr(core,'geoms',[core])
    return core.area/TILE.area, max((p.area for p in parts),default=0)/TILE.area


def corner_sites(terrace, paths, beds):
    walk=union_all([LineString(path).buffer(PATH_RADIUS) for path in paths])
    anchors=[]
    for x,y in list(terrace.exterior.coords)[:-1]:
        if walk.distance(Point(x,y))<.22:
            continue
        # At canopy height the camera projects a root ~(.13,-.17) in front of its target.
        candidates=[]
        masks=list(CORNER_FOLIAGE['assets'].values())[len(anchors)]
        directions=CORNER_FOLIAGE['directions']
        for r,mask in zip(CORNER_FOLIAGE['radii'],masks):
            for i in range(directions):
                if not mask & (1 << i): continue
                px,py=x+r*cos(tau*i/directions),y+r*sin(tau*i/directions)
                root=Point(px,py)
                if beds.covers(root) and walk.distance(root)>.18:
                    error=hypot(px-.13-x,py+.17-y)
                    if error<.27: candidates.append((error,px,py))
        if not candidates:
            return None
        _,px,py=min(candidates)
        anchors.append((px,py))
    return anchors


def choose_partition(rng, seed, entry, fx, fy, units=None):
    terrace=box(fx-1.3,fy-.96,fx+1.3,fy+.84)
    def review(routes):
        result=partition(routes,terrace)
        if result is None: return None
        _,_,parcels,lawn=result
        beds=union_all([parcel for parcel in parcels if parcel is not lawn])
        anchors=corner_sites(terrace,routes[1],beds)
        if anchors is None: return None
        if units is not None:
            _,occupied=fixed_plants(units,beds,lawn,entry,fx,fy,anchors)
            total,largest=bed_capacity(beds,occupied)
            if total<.10 or largest<.075: return None
        return result
    initial=circulation(rng,entry,fx,fy)
    # Keep some enclosed lawns in the mix. Each must pass the same neck test.
    preferred='loop' if initial[2]=='loop' and Random(seed+593).random()<.30 else 'edge'
    # At 45 degrees, an upright feature casts a screen-space footprint behind it.
    blockers=union_all([Point(entry+side,-3.98).buffer(.25).union(
        Point(entry+side-1.65,-1.78).buffer(.25)).convex_hull for side in (-1,1)])
    best=None
    best_score=float('-inf')
    for attempt in range(48):
        kind=preferred if attempt<32 or best is not None else 'edge'
        routes=initial if attempt==0 and initial[2]==kind else circulation(rng,entry,fx,fy,kind)
        result=review(routes)
        if not result: continue
        lawn=result[-1]
        share=lawn.area/TILE.area
        hidden=lawn.intersection(blockers).area/lawn.area
        score=-abs(share-.25)-hidden*.55
        if score>best_score:
            best,best_score=result,score
        if .20<=share<=.30 and hidden<.10:
            return result
    return best


def planting_plan(units, seed):
    rng = Random(seed)
    # If the entry and destination leave too little space, move them and retry.
    # Seed zero supplies a verified final geometry for the cottage asset catalog.
    for attempt in range(9):
        if attempt == 8:
            rng = Random(0)
        entry = rng.uniform(-2.55, 2.55)
        focal = rng.choice(('well', 'bath', 'bench', 'pavilion', 'shed'))
        fx, fy = rng.uniform(-2.45, 2.45), rng.uniform(2.55, 3.55)
        style = rng.choice(('stone','brick','gravel'))
        result=choose_partition(rng,0 if attempt == 8 else seed,entry,fx,fy,units)
        if result is not None:
            break
    else:
        raise ValueError('No layout satisfies the lawn and planting requirements')
    (main,paths,branch),pavement,parcels,lawn=result
    beds=union_all([p for p in parcels if p is not lawn])
    interior = beds.buffer(-.28)
    terrace=box(fx-1.3,fy-.96,fx+1.3,fy+.84)
    anchors=corner_sites(terrace,paths,beds)
    layout,occupied=fixed_plants(units,beds,lawn,entry,fx,fy,anchors)
    total_core,largest_core=bed_capacity(beds,occupied)
    flowers=[dict(u) for u in units if u['species'] in FLOWERS]
    for (px,py),asset_id in zip(anchors,CORNER_FOLIAGE['assets']):
        flower=next(u for u in flowers if u['id']==asset_id)
        flowers.remove(flower)
        flower.update(x=px,y=py)
        layout.append(flower)
        occupied.append((px,py,.36))
    sites=[]
    for j in range(18):
        for i in range(17):
            x=-4.6+i*.55+(j%2)*.21+rng.uniform(-.075,.075)
            y=-4.63+j*.54+rng.uniform(-.075,.075)
            if interior.covers(Point(x,y)) and all(hypot(x-a,y-b)>r for a,b,r in occupied):
                sites.append((x,y))
    rng.shuffle(flowers)
    flowers=flowers[:min(len(flowers),len(sites))]
    flowers.sort(key=lambda u:u['species'])
    walk_distance={p:pavement.distance(Point(p)) for p in sites}
    foreground = translate(lawn,xoff=.90,yoff=-1.20)
    tall_priority={p:p[1]+walk_distance[p]-(4 if foreground.covers(Point(p)) else 0)
                   for p in sites}
    for i,u in enumerate(flowers):
        if i%5==0 or u['species']!=flowers[i-1]['species']:
            choices=rng.choices(sites,k=5)
            if u['species'] in {'foxglove','delphinium'}:
                anchor=max(choices,key=tall_priority.get)
            elif u['species'] in {'nepeta','alchemilla','geranium'}:
                anchor=min(choices,key=walk_distance.get)
            else:
                anchor=choices[0]
        pos=min(sites,key=lambda p:hypot(p[0]-anchor[0],p[1]-anchor[1]))
        u.update(x=pos[0],y=pos[1])
        layout.append(u);sites.remove(pos)
    # Draw once per planting role. Keep the established drifts, density and colour balance.
    palette_rng=Random(f'cottage-palette-{seed}')
    alternatives={
        'delphinium': ('delphinium','lupin'), 'salvia': ('salvia','sage'),
        'geranium': ('geranium','vinca'), 'nepeta': ('nepeta','ajuga','lambsear'),
        'rose': ('rose','peony'), 'mock': ('mock','lilac'),
        'yew': ('yew','goldcrest'), 'climber': ('climber','jasmine'),
    }
    selected={role:palette_rng.choice(options) for role,options in alternatives.items()}
    for unit in layout:
        role=unit['species']
        unit['species']=selected.get(role,role)
        if unit['species']=='jasmine':
            unit['archSide']=-1 if unit['x']<entry else 1
    layout.sort(key=lambda u:int(u['id'].split('-')[-1]))
    plan=dict(version=2, partitionRules=4, pavedArea=pavement.area, tileExtent=EDGE, cornerSites=anchors, bedCore=total_core, mainBedCore=largest_core, seed=seed, routes=[main], paths=paths, focal=focal, paving=style,
              branch=branch, parcels=len(parcels), pavement=triangles(pavement),
              lawn=dict(ring=list(lawn.exterior.coords)[:-1],
              triangles=triangles(lawn),area=lawn.area))
    return layout,plan


def prepare(config, layout_seed, growth_seed):
    import json
    import subprocess
    from pathlib import Path
    config = dict(config)
    config['layout'],config['groundPlan']=planting_plan(config['layout'],layout_seed)
    script=Path(__file__).with_name('check_cottage_completion.cjs')
    result=subprocess.run(['node',str(script)],input=json.dumps(dict(config=config,seed=growth_seed)),
                          capture_output=True,text=True,check=True,timeout=30)
    config['completionCheck']=json.loads(result.stdout)
    return config


if __name__=='__main__':
    import sys,json
    from pathlib import Path
    config=json.loads(Path(__file__).with_name('growth-plants.json').read_text())
    print(json.dumps(prepare(config,int(sys.argv[1]),42)))
