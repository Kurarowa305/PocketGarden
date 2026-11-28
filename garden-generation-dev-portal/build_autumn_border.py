"""Build the mature border modules and a planted example in Blender."""
from math import sin, sqrt, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from build_spring_natural import UP, blade, board, branch, direction, export, mesh, petal

from autumn_border_additions import ADDITIONS

THEME = "autumn-border"
MODELS = ROOT / "themes" / THEME
rng = Random(401)
green = (.075, .22, .045)


def colchicum():
    for i in range(11):
        angle = i * 2.4
        foot = direction(angle) * (.036 * i ** .5)
        axis = (UP + direction(angle) * rng.uniform(.15, .48)).normalized()
        throat = foot + axis * rng.uniform(.065, .12)
        branch(foot, throat, .004, .006, (.74, .67, .64))
        for j in range(6):
            petal(throat, axis, angle + j*tau/6, .043, .015,
                  .064 if j % 2 else .056, (.69, .34, .71) if j % 2 else (.84, .49, .81))
            stamen = throat + direction(j*tau/6)*.004
            branch(stamen, stamen + axis*.037, .0013, .002, (.98, .62, .06))


def marigold():
    for i in range(13):
        a = i*2.4
        root = direction(a)*(.012*i**.5)
        head = root + direction(a)*(.032*i**.5) + UP*rng.uniform(.16, .24)
        branch(root, head, .003, .002, green)
        for j in range(6):
            node = root.lerp(head, .16+.105*j)
            b = a+j*2.4
            tip = node + direction(b)*.078 + UP*.029
            branch(node, tip, .0016, .0006, green)
            for k in range(5):
                for side in (-1, 1):
                    blade(node.lerp(tip,k/5), b+side*.82, .029-.003*k,
                          .0045, .012, .002, green)
        for ring, count in enumerate((13, 10, 7)):
            for j in range(count):
                petal(head+UP*.005*ring, UP, a+j*tau/count, .031-.006*ring,
                      .010, .007+.002*ring, ((.60,.075,.014), (.98,.30,.024), (.98,.55,.035))[ring])


def planting_bed():
    board("Earth", (0,0,-.08), (2.4,1.8,.16), (.16,.089,.045))
    for _ in range(1250):
        p = Vector((rng.uniform(-1.18,1.18),rng.uniform(-.88,.88),.0008))
        a = rng.random()*tau
        r = rng.uniform(.008,.032)
        rim = [p+direction(a+j*tau/5)*r for j in range(5)]
        mesh("Soil crumbs", rim+[p+UP*r*.35], [(j,(j+1)%5,5) for j in range(5)],
             rng.choice([(.105,.057,.031),(.22,.133,.078),(.18,.092,.047)]))


def grass(kind):
    height, spread, stems = {"sesleria": (.53,.16,29), "panicum": (1.31,.23,42),
                             "calamagrostis": (1.80,.22,46)}[kind]
    olive = [(.12,.17,.043),(.18,.20,.055),(.23,.22,.081),(.081,.13,.052)]
    straw = [(.43,.32,.14),(.56,.44,.21),(.36,.26,.14)]
    for i in range(240):
        a = i*2.4
        root = direction(a)*spread*rng.random()
        blade(root,a,spread*rng.uniform(.48,1.4),rng.uniform(.002,.006),
              height*rng.uniform(.10,.58),height*rng.uniform(.07,.19),rng.choice(olive))
    for i in range(stems):
        a = i*2.4
        foot = direction(a)*spread*rng.random()
        top = foot + direction(a)*rng.uniform(.04,spread) + UP*height*rng.uniform(.72,1)
        branch(foot,top,.0024,.0009,rng.choice(olive))
        for j in range(13):
            t = j/13
            b = a+j*2.4
            start = foot.lerp(top,.77+.22*t)
            if kind == "panicum":
                sprig = start+direction(b)*(.095*(1-t)+.015)+UP*.065
                branch(start,sprig,.0011,.0005,straw[0])
                for k in range(4):
                    p = sprig-direction(b)*(.014*k)
                    tip = p+direction(b+k)*.012+UP*.017
                    branch(p,tip,.0007,.0004,straw[0])
                    blade(tip,b+k,.006,.0015,.008,.001,rng.choice(straw))
            else:
                for k in range(5):
                    blade(start,b+k*1.26,.009*(1-t)+.003,.0021,
                          (.039 if kind=="calamagrostis" else .014)*(1-.4*t),
                          .002,rng.choice(straw))


def autumn_flower(dahlia=False):
    height = 1.13 if dahlia else .74
    for i in range(11 if dahlia else 21):
        a = i*2.4
        root = direction(a)*rng.uniform(.01,.09)
        top = root + direction(a)*rng.uniform(.08,.26) + UP*height*rng.uniform(.68,.98)
        stalk = (.12,.072,.045) if dahlia else green
        branch(root,top,.005 if dahlia else .003,.0018,stalk)
        for j in range(10):
            b = a+j*2.4
            node = root.lerp(top,.12+.071*j)
            if dahlia:
                leaf = rng.choice([(.079,.042,.037),(.11,.065,.050),(.094,.10,.049)])
                tip = node+direction(b)*.105+UP*.036
                branch(node,tip,.0018,.001,stalk)
                for k in range(3):
                    for side in (-1,1):
                        blade(node.lerp(tip,.25+.29*k),b+side*.67,.072,.017,.018,.009,leaf)
                blade(tip,b,.071,.017,.021,.010,leaf)
            else:
                blade(node,b,.066,.009,.024,.008,(.084,.16,.053))
        for k in range(1 if dahlia else 5):
            foot = root.lerp(top,.73+.05*k)
            head = top if dahlia else foot+direction(a+k*2.4)*rng.uniform(.035,.095)+UP*rng.uniform(.04,.095)
            branch(foot,head,.002,.0013,stalk)
            axis = (UP + direction(a+k)*rng.uniform(.23,1.3)).normalized()
            if dahlia:
                for ring in range(6):
                    count = 22-ring*2
                    for n in range(count):
                        petal(head+axis*.003*ring,axis,n*tau/count+ring*2.4,
                              .071-.009*ring,.011-.001*ring,.006+.004*ring,
                              rng.choice([(.50,.115,.042),(.65,.20,.080),(.71,.245,.10)]))
            else:
                for n in range(19):
                    petal(head,axis,n*tau/19,.019,.0026,.002,
                          rng.choice([(.35,.20,.49),(.48,.29,.61),(.56,.36,.64)]))
                branch(head,head+axis*.004,.0048,.004, (.69,.41,.066))


def spiraea():
    colors = [(.29,.138,.036),(.36,.16,.038),(.31,.21,.054),(.23,.22,.061),(.23,.102,.035)]
    for i in range(30):
        a = i*2.4
        root = direction(a)*rng.uniform(0,.10)
        mid = root+direction(a)*.095+UP*rng.uniform(.29,.49)
        top = mid+direction(a)*rng.uniform(.15,.29)+UP*rng.uniform(.19,.34)
        branch(root,mid,.0055,.003, (.14,.087,.048))
        branch(mid,top,.003,.0015, (.18,.11,.061))
        for j in range(9):
            b = a+j*2.4
            start = mid.lerp(top,j/10)
            tip = start+direction(b)*rng.uniform(.06,.13)+UP*.07
            branch(start,tip,.0018,.00065,(.17,.10,.05))
            for k in range(8):
                blade(start.lerp(tip,k/8),b+(-1)**k*.96,.034,.009,.016,.006,rng.choice(colors))


def gravel():
    from autumn_border_layout import PATH_WIDTH
    board("Compacted gravel",(0,0,-.018),(8,PATH_WIDTH,.036),(.24,.21,.16))
    for _ in range(round(8*PATH_WIDTH*2625)):
        p = Vector((rng.uniform(-3.99,3.99),rng.uniform(-PATH_WIDTH/2+.012,PATH_WIDTH/2-.012),.001))
        r = rng.uniform(.003,.010)
        a = rng.random()*tau
        rim = [p+direction(a+j*tau/5)*r*rng.uniform(.69,1.18) for j in range(5)]
        shade = rng.uniform(.57,1.52)
        mesh("Broken flint",rim+[p+UP*r*.7],[(j,(j+1)%5,5) for j in range(5)],
             tuple(round(c*shade,2) for c in (.35,.31,.24)))


def brick():
    board("Fired clay",(0,0,.048),(.305,.135,.096),(.33,.13,.064))
    ob = bpy.context.object
    clay = ob.data.materials[0]
    clay.use_nodes = True
    nodes = clay.node_tree.nodes
    links = clay.node_tree.links
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 43
    ramp = nodes.new("ShaderNodeValToRGB")
    for stop, color in zip(ramp.color_ramp.elements, ((.135,.057,.034,1),(.43,.20,.103,1))):
        stop.color = color
    links.new(noise.outputs["Fac"],ramp.inputs[0])
    shader = nodes.get("Principled BSDF")
    links.new(ramp.outputs[0],shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = .0018
    links.new(noise.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs[0],shader.inputs["Normal"])


def oak_rail(start, end, width, depth, color):
    """A chamfered timber with long grain lines following its axis."""
    start, end = Vector(start), Vector(end)
    rotation = (end-start).to_track_quat('Z','Y')
    w,d = width/2,depth/2
    cut = min(w,d)*.25
    profile = [(-w+cut,-d),(w-cut,-d),(w,-d+cut),(w,d-cut),
               (w-cut,d),(-w+cut,d),(-w,d-cut),(-w,-d+cut)]
    verts = [point+rotation@Vector((x,y,0)) for point in (start,end) for x,y in profile]
    faces = [(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
    mesh("Worn oak",verts,faces+[tuple(reversed(range(8))),tuple(range(8,16))],color)
    for i in range(4):
        offset = rotation@Vector((w*(-.61+i*.36),-d-.00015,0))
        p = start.lerp(end,.09+.07*i)+offset
        q = start.lerp(end,.73+.046*i)+offset
        mesh("Oak grain",[p,q,q+rotation@Vector((.0015,0,0))],[(0,1,2)],(.16,.095,.048))


def fence(low=False):
    timber = (.25,.209,.148)
    height = .48 if low else 2.20
    rails = (.18,.39) if low else (.39,.95,1.52,2.10)
    posts = [-3.95+i*7.90/5 for i in range(6)]
    for x in posts:
        board("Square oak post",(x,0,height/2),(.10,.10,height),timber)
    for z in rails:
        for left,right in zip(posts,posts[1:]):
            oak_rail((left,0,z),(right,0,z),.044,.082,timber)
        for x in posts:
            branch((x,-.05,z),(x,-.054,z),.006,.006,(.084,.074,.063))


def brick_wall():
    """An eight-metre run of lime mortar with staggered handmade bricks."""
    wall_rng = Random(311)
    courses = 28
    mortar_height = (courses-1)*.078+.035
    board("Lime mortar core",(0,0,mortar_height/2),(7.995,.144,mortar_height),(.33,.285,.224))
    clays = [(.29,.108,.064),(.36,.149,.084),(.24,.088,.058),
             (.38,.187,.113),(.31,.135,.088),(.26,.127,.084)]
    for course in range(courses):
        coping = course == courses-1
        pitch = .16 if coping else .25
        x = -4 - (0 if coping or course%2==0 else pitch/2)
        while x < 4-.004:
            left,right = max(-4,x)+.003,min(4,x+pitch)-.003
            half_depth = (.103 if coping else .080)+wall_rng.uniform(-.002,.002)
            bottom = course*.078+.002
            top = bottom+(.073 if coping else .071)+wall_rng.uniform(-.001,.001)
            # The narrow upper bevel catches light along the weathered courses.
            verts = [(xx,yy,z) for inset,z in ((0,bottom),(0,top-.003),(.003,top))
                     for xx,yy in ((left+inset,-half_depth+inset),(right-inset,-half_depth+inset),
                                   (right-inset,half_depth-inset),(left+inset,half_depth-inset))]
            faces = [(r+j,r+(j+1)%4,r+4+(j+1)%4,r+4+j) for r in (0,4) for j in range(4)]
            mesh("Red clay masonry",verts,faces+[(8,9,10,11)],wall_rng.choice(clays))
            x += pitch


def garden_base(side):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.23))
    base = bpy.context.object
    base.name = "Square garden base"
    base.dimensions = (side, side, .32)
    mat = bpy.data.materials.new("Earth section")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    texture = nodes.new("ShaderNodeTexNoise")
    texture.inputs["Scale"].default_value = 18
    links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], texture.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    for stop, color in zip(ramp.color_ramp.elements, ((.10,.054,.026), (.23,.14,.068))):
        stop.color = (*color, 1)
    links.new(texture.outputs["Fac"], ramp.inputs[0])
    shader = nodes.get("Principled BSDF")
    links.new(ramp.outputs[0], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = .018
    links.new(texture.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    base.data.materials.append(mat)



def build_scene(seed, growth_objects=None):
    from autumn_border_layout import layout
    length, boundary, units = layout(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    modules = {}
    for name in sorted({unit.asset for unit in units}):
        with bpy.data.libraries.load(str(MODELS/f"{name}.blend")) as (_, data):
            data.objects = [name]
        collection = bpy.data.collections.new(name)
        collection.objects.link(data.objects[0])
        modules[name] = collection

    # Geometry bounds include the actual model height and the per-plant scale.
    tops = {name:max((obj.matrix_world @ Vector(v)).z for obj in col.objects for v in obj.bound_box)
            for name,col in modules.items()}
    structures = {"turf","gravel","bed","brick","fence","low-fence","brick-wall"}
    tallest = max(u.z + u.scale[2]*tops[u.asset] for u in units
                  if u.asset not in structures)
    scene = bpy.context.scene

    garden_base(length)
    for i, unit in enumerate(units):
        obj = bpy.data.objects.new(unit.asset, None)
        scene.collection.objects.link(obj)
        obj.instance_type = 'COLLECTION'
        obj.instance_collection = modules[unit.asset]
        obj.location = (unit.x, unit.y, unit.z)
        obj.scale = unit.scale
        if unit.asset == boundary:
            obj.scale.z = tallest/tops[boundary]
        obj.rotation_euler.z = unit.angle
        if growth_objects is not None and unit.asset not in structures:
            growth_objects[f"plant-{i}"] = obj
    scene["layout_seed"] = str(seed)
    scene["length_m"] = length
    scene["fenced"] = boundary == "fence"
    scene["boundary"] = boundary
    target = Vector((0, 0, .15))
    bpy.ops.object.camera_add(location=target + Vector((10, -10, sqrt(200))))
    camera = bpy.context.object
    camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 13.4
    scene.camera = camera
    bpy.ops.object.light_add(type='SUN')
    bpy.context.object.rotation_euler = (.55,-.65,-.4)
    bpy.context.object.data.energy = 2.3
    bpy.context.object.data.angle = .25
    scene.world = bpy.data.worlds.new("Autumn daylight")
    scene.world.color = (.65,.62,.57)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 960, 960
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
    return scene


def example():
    scene = build_scene(1007183589)
    scene.render.filepath = "//../../web/assets/autumn-border-example.png"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(MODELS/"border.blend"),compress=True,relative_remap=False)
    bpy.ops.render.render(write_still=True)


BUILDERS = [
    ("colchicum", colchicum), ("marigold", marigold), ("bed", planting_bed),
    ("sesleria", lambda: grass("sesleria")), ("aster", autumn_flower), ("spiraea", spiraea),
    ("dahlia", lambda: autumn_flower(True)), ("panicum", lambda: grass("panicum")),
    ("calamagrostis", lambda: grass("calamagrostis")), ("gravel", gravel),
    ("brick", brick), ("fence", fence), ("low-fence", lambda: fence(low=True)), ("brick-wall", brick_wall), *ADDITIONS,
]


if __name__ == "__main__":
    for name, build in BUILDERS:
        export(name,build,theme=THEME)
    example()
