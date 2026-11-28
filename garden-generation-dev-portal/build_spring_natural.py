"""Build mature spring garden meshes and render their catalogue portraits in Blender."""
from math import cos, sin, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
PICTURES = ROOT / "web/assets"
rng = Random(41)
greens = [(0.08, .23, .052), (.16, .34, .065), (.28, .46, .095), (.38, .52, .13)]
wood = (.25, .16, .10)


parts = {}


def mesh(name, vertices, faces, color):
    points, polygons = parts.setdefault((name, color), ([], []))
    offset = len(points)
    points.extend(vertices)
    polygons.extend(tuple(offset + i for i in face) for face in faces)


def make_object(name, vertices, faces, color):
    material = bpy.data.materials.get(str(color))
    if material is None:
        material = bpy.data.materials.new(str(color))
        material.diffuse_color = (*color, 1)
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.materials.append(material)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)


def direction(angle):
    return Vector((cos(angle), sin(angle), 0))


def branch(start, end, radius, tip, color=wood):
    start, end = Vector(start), Vector(end)
    rotation = (end-start).to_track_quat('Z', 'Y')
    verts = [p + rotation @ (direction(i*tau/8)*r)
             for p, r in [(start, radius), (end, tip)] for i in range(8)]
    faces = [(i, (i+1)%8, (i+1)%8+8, i+8) for i in range(8)]
    mesh("Stem", verts, faces + [tuple(range(8, 16))], color)


def blade(p, angle, length, width, rise, arch, color=None):
    verts = []
    for t, spread in [(0, .045), (.28, .78), (.60, 1), (.86, .56), (1, .012)]:
        mid = Vector(p) + direction(angle)*length*t
        mid.z += rise*t + arch*sin(t*tau/2)
        side = direction(angle+tau/4)*width*spread
        verts.extend([mid-side, mid+Vector((0, 0, width*.25*spread)), mid+side])
    faces = [(i, i+1, i+4, i+3) for i in range(12) if i%3 != 2]
    mesh("Folded blade", verts, faces, color or rng.choice(greens))


def canopy(shrub=False):
    height = 1.9 if shrub else 5.8
    for i in range(6 if shrub else 1):
        angle = i*2.4
        root = direction(angle)*(.12 if shrub else 0)
        crown = root + direction(angle)*(.42 if shrub else .09)
        crown.z = height
        branch(root, crown, height*.033, height*.004)
        for j in range(12):
            level = .22 + j*.056
            start = root.lerp(crown, level)
            a = j*2.4 + i + rng.uniform(-.27,.27)
            span = height*(1-level)**.55*rng.uniform(.32,.54)
            elbow = start + direction(a)*span*.56 + Vector((0,0,height*.09))
            branch(start, elbow, height*.014, height*.008)
            for k in range(3):
                b = a+(k-1)*.71
                end = elbow + direction(b)*span*.58 + Vector((0,0,height*.12))
                branch(elbow, end, height*.009, height*.002)
                for n in range(9):
                    shoot = elbow.lerp(end, n/10) + direction(b+(-1)**n)*height*.06
                    branch(elbow.lerp(end,n/10), shoot, height*.002, height*.001)
                    for l in range(5):
                        blade(shoot, l*2.4+n, height*.075, height*.026,
                              rng.uniform(-.045,.045)*height, height*.016)


def sedge():
    for i in range(95):
        a = i*2.4
        blade(direction(a)*rng.uniform(.01,.12), a, rng.uniform(.17,.43),
              rng.uniform(.005,.013), rng.uniform(.12,.41), rng.uniform(.12,.21))


def fern():
    for i in range(12):
        angle = i*2.4
        scale = rng.uniform(.65,1)
        old = Vector((0,0,0))
        for j in range(1,16):
            t = j/15
            p = direction(angle)*(.63*t*t*scale)
            p.z = (.46*t+.27*sin(t*3.14))*scale
            branch(old, p, .009*(1-.7*t), .007*(1-.7*t), greens[0])
            for sign in [-1,1]:
                blade(p, angle+sign*(1.15-.32*t), (.14*sin(t*3.14)+.01)*scale,
                      .022*(1-.6*t), .027, .015)
            old = p


def groundcover():
    for i in range(8):
        angle = i*2.4
        for j in range(6):
            t = j/6
            p = direction(angle)*(.48*t)
            p.z = .025+.018*sin(j)
            branch(p, p+direction(angle)*.085, .005,.004, greens[0])
            for k in range(3):
                blade(p, angle+.55+(k-1)*.79+(-1)**j, .095, .035,.03,.018)


def flowers(anemone):
    for i in range(7):
        p = direction(i*2.4)*(.085*i**.5)
        for j in range(7):
            blade(p, j*2.4+i, rng.uniform(.07,.14), .028, .035,.035)
        for k in range(2 if not anemone else 1):
            a = rng.random()*tau
            top = p + direction(a)*.042
            top.z = rng.uniform(.13,.22) if anemone else rng.uniform(.07,.12)
            branch(p, top, .003,.002, greens[0])
            if anemone:
                for j in range(3):
                    blade(p.lerp(top,.65), a+j*tau/3, .07,.016,.013,.01)
            petals = 6 if anemone else 5
            for j in range(petals):
                blade(top, a+j*tau/petals, .036,.016,.015,.003,
                      (.96,.93,.82) if anemone else (.94,.78,.33))
            branch(top, top+Vector((0,0,.009)),.009,.007,(.80,.46,.05))


UP = Vector((0, 0, 1))
CREAM = (.98, .92, .79)
PLUM = (.18, .055, .22)
POLLEN = (.93, .58, .075)


def petal(center, axis, angle, length, width, lift, color):
    """A cupped, round-ended petal in the plane perpendicular to the flower axis."""
    rotation = Vector(axis).to_track_quat('Z', 'Y')
    outward = rotation @ direction(angle)
    across = rotation @ direction(angle + tau / 4)
    normal = Vector(axis).normalized()
    points = []
    for t, w in [(0, .1), (.36, .67), (.72, 1), (.92, .83), (1, .44)]:
        mid = center + outward * length * t + normal * lift * t ** 1.5
        edge = normal * width * .26 * w
        points.extend([mid - across*width*w + edge, mid, mid + across*width*w + edge])
    faces = [(i, i+1, i+4, i+3) for i in range(12) if i % 3 != 2]
    mesh("Petal", points, faces, color)


def trumpet(p, axis, radius, depth, lobes, color):
    rotation = axis.to_track_quat('Z', 'Y')
    vertices = []
    segments = lobes * 6
    for level, width in [(0, .20), (.44, .36), (.76, .68), (1, 1)]:
        for j in range(segments):
            a = tau*j/segments
            wave = (1 + cos(lobes*a))/2 if level == 1 else 0
            v = direction(a)*radius*width*(1+.13*wave) + UP*depth*(level+.15*wave)
            vertices.append(p + rotation @ v)
    faces = [(r*segments+j, r*segments+(j+1)%segments,
              (r+1)*segments+(j+1)%segments, (r+1)*segments+j)
             for r in range(3) for j in range(segments)]
    mesh("Lobed corolla", vertices, faces, color)


def flowering_stems(count, spread, height, leaf_length, leaf_width, leaves=6):
    for i in range(count):
        a = i*2.4
        root = direction(a)*spread*(i/max(1,count-1))**.5
        top = root + direction(a)*spread*.45 + UP*height*rng.uniform(.76, 1.07)
        branch(root, top, height*.014, height*.006, greens[0])
        for j in range(leaves):
            base = root.lerp(top, .06 + .43*j/leaves)
            blade(base, a+j*2.4, leaf_length, leaf_width, leaf_length*.55, leaf_length*.24)
        yield root, top, a


def low_flower(kind):
    # Mature height and leaf proportions are relative to the metre-sized bench.
    profiles = {
        "tulip": (6,.21,.38,.105,.033), "petunia": (12,.22,.16,.075,.028),
        "orlaya": (7,.21,.48,.083,.009), "poppy": (7,.23,.42,.080,.013),
        "calamint": (11,.19,.35,.052,.019), "pansy": (8,.18,.16,.055,.024),
        "viola": (14,.19,.115,.040,.017),
    }
    for root, top, a in flowering_stems(*profiles[kind]):
        face = (direction(a)*.57 + UP).normalized()
        if kind == "tulip":
            for j in range(6):
                petal(top, UP, a+j*tau/6, .036, .026, .080 if j%2 else .071,
                      (.92,.43,.44) if j%2 else (.95,.56,.49))
        elif kind == "petunia":
            trumpet(top, face, .047, .040, 5, (.68,.32,.59))
        elif kind == "poppy":
            for j in range(4):
                petal(top, face, a+j*tau/4, .055,.043,.023, (.91,.21,.11))
            branch(top, top+face*.012,.013,.012,(.10,.07,.065))
        elif kind in ("pansy", "viola"):
            radius = .043 if kind == "pansy" else .024
            face = (direction(a) + UP*.58).normalized()
            for j in range(5):
                angle = tau*j/5
                color = (.40,.21,.61) if j < 2 else (.89,.69,.32)
                if kind == "viola":
                    color = (.50,.36,.74) if j < 4 else CREAM
                petal(top,face,angle,radius,radius*.67,radius*.18,color)
                petal(top+face*.002,face,angle,radius*.49,radius*.19,radius*.12,PLUM)
            branch(top,top+face*.004,radius*.14,radius*.12,POLLEN)
        elif kind == "orlaya":
            for j in range(8):
                end = top + direction(a+j*2.4)*(.060 if j else .008) + UP*.030
                branch(top,end,.0018,.0013,greens[1])
                for k in range(5):
                    center = end + direction(k*tau/5)*.012
                    for n in range(5):
                        petal(center,UP,n*tau/5,.011,.004,.003,CREAM)
        elif kind == "calamint":
            for j in range(6):
                start = root.lerp(top,.51+j*.091)
                for sign in (-1,1):
                    axis = (direction(a+j+sign) + UP*.6).normalized()
                    tip = start + axis*.035
                    branch(start,tip,.0018,.0012,greens[0])
                    blade(start,a+j+sign,.034,.012,.012,.009)
                    trumpet(tip,axis,.009,.012,5,(.80,.68,.88))


def tall_flower(kind):
    height = {"foxglove":1.35, "allium":1.10, "salvia":.82,
              "lupin":1.05, "snapdragon":.92, "campanula":.87}[kind]
    count = 4 if kind in ("allium", "foxglove") else 6
    for root, top, a in flowering_stems(count,.22,height,.13,.026,
                                        leaves=0 if kind in ("allium","lupin") else 8):
        if kind == "allium":
            for j in range(5):
                blade(root,a+j*2.4,.21,.019,.18,.09)
            for j in range(100):
                z = 1 - 2*(j+.5)/100
                axis = direction(j*2.4)*(1-z*z)**.5 + UP*z
                head = top + axis*.105
                branch(top,head,.0012,.001,greens[1])
                for k in range(6):
                    petal(head,axis,k*tau/6,.013,.0038,.006,(.57,.36,.74))
            continue
        if kind == "lupin":
            for j in range(7):
                start = root.lerp(top, .08 + .047*j)
                hub = start + direction(a+j*2.4)*.10 + UP*.027
                branch(start,hub,.003,.002,greens[0])
                for k in range(8):
                    blade(hub,k*tau/8,.083,.013,.015,.01)
        levels = {"foxglove":13, "salvia":9, "lupin":16, "snapdragon":11, "campanula":7}[kind]
        for j in range(levels):
            t = j/levels
            base = root.lerp(top,.56+.44*t)
            size = 1-.48*t
            repeats = {"salvia":6,"lupin":7,"snapdragon":2}.get(kind,1)
            for k in range(repeats):
                angle = a+j*2.4+k*tau/repeats
                side = direction(angle)
                if kind in ("foxglove","campanula"):
                    head = base + side*(.045 if kind == "foxglove" else .10)*size
                    branch(base,head,.003,.002,greens[0])
                    axis = (side*.68-UP*.82).normalized()
                    if kind == "foxglove":
                        trumpet(head,axis,.028*size,.077*size,4,(.86,.43,.60))
                    else:
                        trumpet(head,axis,.043*size,.050*size,5,(.42,.41,.76))
                elif kind == "lupin":
                    head = base + side*.021*size
                    petal(head,side,0,.042*size,.024*size,.022*size,(.52,.41,.80))
                    petal(head,side,tau/2,.028*size,.021*size,.033*size,(.36,.24,.64))
                else:
                    axis = (side+UP*.26).normalized()
                    length = (.037 if kind == "salvia" else .057)*size
                    color = (.35,.22,.62) if kind == "salvia" else (.93,.59,.46)
                    trumpet(base,axis,length*.35,length*.68,2,color)
                    lips = base + axis*length*.65
                    for lip in (0,tau/2):
                        petal(lips,axis,lip,length*.49,length*.40,length*.28,color)


def board(name, location, size, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color,1)
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("Worn edges","BEVEL")
    bevel.width = .012
    bevel.segments = 2
    bpy.ops.object.modifier_apply(modifier=bevel.name)


def weathered_slat(name, y, z, depth, height, paint, chips):
    # Cut splinters along the grain where the front and upper faces meet.
    half_length = .74
    front, back = y - depth/2, y + depth/2
    bottom, top = z - height/2, z + height/2
    edge = .003
    stations = [(-half_length, 0)]
    for center, length, loss in chips:
        for t, fraction in [(0, 0), (.15, .48), (.31, .40), (.46, 1),
                             (.68, .62), (.84, .70), (1, 0)]:
            stations.append((center + (t-.5)*length, fraction*loss))
    stations.append((half_length, 0))
    rings = []
    for x, loss in stations:
        rings.append([(x,front,bottom+edge), (x,front+edge,bottom),
                      (x,back-edge,bottom), (x,back,bottom+edge),
                      (x,back,top-edge), (x,back-edge,top),
                      (x,front+edge+loss,top), (x,front,top-edge-loss*.75)])
    mesh(name, rings[0], [tuple(reversed(range(8)))], paint)
    mesh(name, rings[-1], [tuple(range(8))], paint)
    for i, (left, right) in enumerate(zip(rings, rings[1:])):
        for side in range(8):
            after = (side+1) % 8
            color = paint
            if side == 6 and max(stations[i][1], stations[i+1][1]) > 0:
                color = (.36,.255,.155) if i % 3 else (.45,.335,.215)
            mesh(name,[left[side], left[after], right[after], right[side]],
                 [(0,1,2),(0,2,3)],color)


def bench():
    paint = (.83, .765, .645)
    for x in [-.60,.60]:
        for y in [-.19,.19]:
            h = .84 if y>0 else .44
            board("Oak upright",(x,y,h/2),(.075,.075,h),paint)
        board("Seat rail",(x,0,.39),(.08,.51,.08),paint)
    seat_chips = [[(-.58,.19,.021), (.20,.22,.018), (.68,.09,.013)],
                  [(.40,.14,.012)], [(-.34,.16,.013)], []]
    for i, chips in enumerate(seat_chips):
        weathered_slat("Seat slat",-.20+.13*i,.45,.115,.052,paint,chips)
    back_chips = [[(-.31,.12,.013),(.59,.20,.022)],
                  [(-.64,.16,.028),(.12,.19,.019)]]
    for i, chips in enumerate(back_chips):
        weathered_slat("Back slat",.19,.63+.15*i,.049,.105,paint,chips)


def soil():
    board("Earth",(0,0,-.215),(3,3,.30),(.22,.14,.078))
    board("Leaf mould",(0,0,-.035),(3.01,3.01,.07),(.13,.09,.045))


def path():
    verts = []
    faces = []
    for i in range(30):
        t = i/29
        center = .28*sin(t*5.5)
        width = .34+.055*sin(t*9)
        for sign in [-1,0,1]:
            verts.append((center+sign*(width+rng.uniform(-.055,.055)), 2*t-1,
                          .014 if sign==0 else .004))
        if i:
            k = 3*i
            faces.extend([(k-3,k-2,k+1,k), (k-2,k-1,k+2,k+1)])
        for sign in [-1,1]:
            for j in range(4):
                blade((center+sign*(width+rng.uniform(-.045,.035)),2*t-1,.007),
                      rng.random()*tau,.045,.007,.043,.016)
    mesh("Trodden earth",verts,faces,(.33,.23,.14))


def export(name, build, theme='spring-natural'):
    models = ROOT / 'themes' / theme
    models.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts.clear()
    build()
    for (part_name, color), (points, faces) in parts.items():
        make_object(part_name, points, faces, color)
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    bpy.context.scene.cursor.location = (0,0,0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    obj.asset_mark()
    scene = bpy.context.scene
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    camera.rotation_euler = Vector((-3,5,-2.8)).to_track_quat('-Z','Y').to_euler()
    rotation = camera.rotation_euler.to_quaternion()
    points = [rotation.inverted() @ (obj.matrix_world @ v.co) for v in obj.data.vertices]
    lo, hi = [Vector([op(p[i] for p in points) for i in range(3)]) for op in (min,max)]
    camera.location = rotation @ ((lo+hi)/2 + Vector((0,0,16)))
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = max((hi-lo).x,(hi-lo).y)*1.17
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.world = bpy.data.worlds.new("Overcast daylight")
    scene.world.color = (.55,.55,.55)
    bpy.ops.object.light_add(type='SUN')
    bpy.context.object.rotation_euler = (.52,-.61,-.5)
    bpy.context.object.data.energy = 2
    bpy.context.object.data.angle = .3
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 384
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(PICTURES / f"{theme}-{name}.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_perspective = 'CAMERA'
                area.spaces.active.shading.color_type = 'MATERIAL'
    scene.render.filepath = f"//../../web/assets/{theme}-{name}.png"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(models / f"{name}.blend"), compress=True, relative_remap=False)


if __name__ == "__main__":
    for name, builder in [
        ("field-maple", canopy), ("hazel", lambda: canopy(True)), ("fern", fern),
        ("sedge", sedge), ("ivy", groundcover), ("primrose", lambda: flowers(False)),
        ("wood-anemone", lambda: flowers(True)), ("soil", soil), ("path", path), ("bench", bench),
    ]:
        export(name, builder)

    rng.seed(170)
    for name in ("tulip", "petunia", "orlaya", "poppy", "calamint", "pansy", "viola"):
        export(name, lambda: low_flower(name))
    for name in ("foxglove", "allium", "salvia", "lupin", "snapdragon", "campanula"):
        export(name, lambda: tall_flower(name))
