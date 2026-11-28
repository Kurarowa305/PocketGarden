"""Build the mature White Garden asset library and its catalogue photographs in Blender."""
from pathlib import Path
from math import cos, sin, pi
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "web/assets/white-garden"
sys.path.insert(0, str(ROOT))
from portal_previews import transparent_background
from white_garden_details import Surface, foliage, flowers, grass, rng


from white_garden_additions import herbaceous, tower


def material(name, dark, light, scale):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*dark, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    for stop, color in zip(ramp.color_ramp.elements, (dark, light)):
        stop.color = (*color, 1)
    shader = nodes.get("Principled BSDF")
    links.new(noise.outputs["Fac"], ramp.inputs[0])
    links.new(ramp.outputs[0], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = .002 if name.startswith(("Leaf", "Ivory", "Cream", "Pollen")) else .013
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    return mat


def block(name, center, size, mat, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    soften(obj, bevel)
    return obj


def soften(obj, width):
    bevel = obj.modifiers.new("Rounded edges", "BEVEL")
    bevel.width = width
    bevel.segments = 3
    obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")


def hedge(ring=False):
    mat = material("Clipped yew", (.009,.020,.002), (.072,.109,.009), 38)
    if not ring:
        block("Tall clipped yew", (0,0,.86), (2.6,.62,1.72), mat, .055)
        foliage(material, False)
        return
    for side in (0, pi):
        verts, faces = [], []
        for step in range(49):
            angle = side + .37 + (pi - .74) * step / 48
            for radius, z in ((1.15,0),(1.54,0),(1.54,2.20),(1.15,2.20)):
                verts.append((radius*cos(angle), radius*sin(angle), z))
            if step:
                for i in range(4):
                    a = (step-1)*4
                    j = (i+1)%4
                    faces.append((a+i,a+j,a+j+4,a+i+4))
        faces.extend([(3,2,1,0),(192,193,194,195)])
        mesh = bpy.data.meshes.new("Curved yew")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new("Clipped yew arc", mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat)
        soften(obj, .035)
    foliage(material, True)


def lawn():
    for i in range(8):
        level = 1 + .07*(i%2)
        mat = material("Mown turf", (.04,.12,.02), (.20*level,.40*level,.07), 80)
        block("Mown strip", (0,(i-3.5)*.3,.035), (3,.3,.07), mat, 0)


    grass(material)


def mineral_surface(soil):
    width, depth, height = (2.5,2.5,.36) if soil else (.55,.55,.085)
    tones = ((.047,.023,.009),(.19,.097,.034)) if soil else ((.25,.22,.16),(.64,.57,.43))
    bed = material("Garden loam" if soil else "Honed limestone", *tones, 19)
    block("Earth block" if soil else "Paving slab", (0,0,height/2), (width,depth,height),bed,.017)
    grains = Surface("Soil crumbs" if soil else "Mineral inclusions",
                     [material("Aggregate "+str(i), tuple(c*v for c in tones[0]),
                               tuple(c*v for c in tones[1]),42) for i,v in enumerate((.65,1,1.5))])
    for _ in range(8400 if soil else 1800):
        size = rng.uniform(.005,.037) if soil else rng.uniform(.0008,.004)
        x,y,z = rng.uniform(-width/2,width/2),rng.uniform(-depth/2,depth/2),height
        if soil and rng.random()<.32:
            z=rng.uniform(.01,height)
            if rng.random()<.5: x=rng.choice((-width/2,width/2))
            else: y=rng.choice((-depth/2,depth/2))
        points=[(x-size,y,z),(x,y-size*.74,z),(x+size,y,z),(x,y+size*.74,z),
                (x+size*.2,y,z+size*.66),(x,y,z-size*.5)]
        grains.patch(points,[(i,(i+1)%4,4) for i in range(4)]+[((i+1)%4,i,5) for i in range(4)],
                     rng.randrange(3))
    grains.finish()


def wall():
    mortar = material("Lime mortar", (.29,.23,.16), (.45,.39,.29), 32)
    for x in (-.79,.79):
        block("Mortared pier", (x,0,.68), (.82,.21,1.36), mortar, .008)
    brick = [material("Fired clay", (.16+.03*i,.055,.032), (.42+.035*i,.18,.10), 28)
             for i in range(4)]
    for row in range(10):
        for i in range(7):
            left = max(-1.2, -1.2 + .4*i - .2*(row%2))
            right = min(1.2, -1.2 + .4*(i+1) - .2*(row%2))
            if left < 0: right = min(right,-.38)
            else: left = max(left,.38)
            if right-left > .015:
                block("Running bond brick", ((left+right)/2,0,.068+row*.135),
                      (right-left-.012,.24,.125), brick[(i*3+row)%4], .007)


    coping = material("Weathered stone coping",(.14,.12,.068),(.46,.40,.26),24)
    block("Stone lintel",(0,0,1.415),(2.44,.27,.13),coping,.012)
    for i in range(9):
        block("Coping stone",((i-4)*.28,0,1.525),(.274,.33,.10),coping,.014)


def photograph(key):
    scene = bpy.context.scene
    objects = list(scene.objects)
    for obj in objects:
        if obj.type == "MESH":
            obj.select_set(True)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.view_settings.view_transform = "Standard"
    scene.cycles.use_denoising = True
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.41,.42,.37,1)
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    camera.rotation_euler = Vector((4,6,-4.6)).to_track_quat("-Z","Y").to_euler()
    rotation = camera.rotation_euler.to_quaternion()
    points = [rotation.inverted() @ (obj.matrix_world @ Vector(p))
              for obj in objects if obj.type == "MESH" for p in (v.co for v in obj.data.vertices)]
    low, high = [Vector([func(p[i] for p in points) for i in range(3)]) for func in (min,max)]
    camera.location = rotation @ ((high+low)/2 + Vector((0,0,24)))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(high.x-low.x, (high.y-low.y)*1.25)*1.12
    scene.camera = camera
    bpy.ops.object.light_add(type="AREA", location=(-3,-4,7))
    lamp = bpy.context.object
    lamp.rotation_euler = (-lamp.location).to_track_quat("-Z","Y").to_euler()
    lamp.data.energy, lamp.data.shape, lamp.data.size = 720, "DISK", 4
    scene.render.resolution_x, scene.render.resolution_y = 700, 560
    scene.render.resolution_percentage = 100
    ground_z = min((obj.matrix_world @ Vector(p)).z for obj in objects for p in obj.bound_box)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,ground_z-.004))
    floor = bpy.context.object
    floor.name = "Studio backdrop"
    paper = bpy.data.materials.new("Warm ivory studio paper")
    paper.use_nodes = True
    nodes = paper.node_tree.nodes
    links = paper.node_tree.links
    occlusion = nodes.new("ShaderNodeAmbientOcclusion")
    occlusion.inputs["Distance"].default_value = .48
    tone = nodes.new("ShaderNodeValToRGB")
    tone.color_ramp.elements[0].color = (.51,.45,.34,1)
    tone.color_ramp.elements[1].color = (.94,.91,.85,1)
    links.new(occlusion.outputs["AO"], tone.inputs[0])
    glow = nodes.new("ShaderNodeEmission")
    links.new(tone.outputs[0], glow.inputs["Color"])
    links.new(glow.outputs[0], nodes["Material Output"].inputs["Surface"])
    floor.visible_diffuse = False
    floor.data.materials.append(paper)
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = "//" + key + ".png"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (key + ".blend")), compress=True)
    transparent_background(scene, "Studio backdrop")
    bpy.ops.render.render(write_still=True)


OUT.mkdir(parents=True, exist_ok=True)
builders = {"yew":hedge, "ring":lambda: hedge(True), "lawn":lawn, "brick":wall,
            "base":lambda: mineral_surface(True), "stone":lambda: mineral_surface(False)}
def low_yew():
    hedge()
    for obj in bpy.context.scene.objects:
        obj.location.z *= .38
        obj.scale.z *= .38


builders["low-yew"] = low_yew
builders["tower"] = lambda: tower(material,block)
for kind in ("hosta","bergenia","hartstongue"):
    builders[kind] = lambda kind=kind: herbaceous(material,kind)
keys = (*builders, "rose", "delphinium", "geranium", "lambs-ear")
if "--" in sys.argv:
    keys = sys.argv[sys.argv.index("--")+1:]
for key in keys:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if key in builders:
        builders[key]()
    else:
        flowers(material,key)
    bpy.context.view_layer.update()
    photograph(key)
