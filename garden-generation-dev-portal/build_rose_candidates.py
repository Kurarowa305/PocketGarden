"""Build five growth stages per rose and render them at the mature plant's scale."""
from math import cos, pi, sin
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "themes/spring-rose/plants"
PREVIEWS = ROOT / "web/assets"
FORMS = ("standard", "cluster", "climber", "groundcover")
# Petal colours, from the outer edge to the heart, for each growth habit.
PALETTES = {
    "yellow": ("ffed66:e7a516", "ffeda0:eeb84f", "fff2bb:ebcf67", "ffd641:eaa007"),
    "orange": ("ffe2ba:f08746", "ffab53:e55a15", "e9a36f:b45026", "ff927f:e55742"),
    "red": ("cf2944:890d2c", "f3453f:c61527", "a73955:61172f", "ea395e:b80c36"),
    "pink": ("ffe0e6:ee95b2", "f5a4c1:db548b", "ffdae3:e9a6bc", "ed5895:fff4ec"),
    "white": ("fff9ed:f2deb0", "fffefe:f0e7d9", "fffcf0:efe5c7", "fffefa:fff3da"),
    "lavender": ("e4d6f5:ac8ecb", "cea5ce:9e629e", "dcc9ed:b697d4", "ceb7d3:9e7da9"),
}
# Petals per whorl, outside first. Single flowers expose the golden stamens.
WHORLS = {
    "yellow": ((8,7,6,5,4), (7,6,5), (7,6), (5,)),
    "orange": ((11,10,9,7,5), (7,6), (8,7,6), (8,7,5)),
    "red": ((8,7,6,5,4), (7,5), (9,8,7,6), (7,5)),
    "pink": ((9,8,7,5), (10,9,8,7), (7,6,5), (5,)),
    "white": ((8,7,6,5), (7,5), (6,5), (5,)),
    "lavender": ((9,8,7,6), (7,6,5), (8,7,5), (7,6,5)),
}


def linear(hex_colour):
    return Vector(tuple(((int(hex_colour[i:i+2], 16) / 255 + .055) / 1.055) ** 2.4
                        for i in (0, 2, 4)))


class Plant:
    def __init__(self, seed):
        self.rng = Random(seed)
        self.vertices, self.faces, self.indices = [], [], []

    def patch(self, rows, material):
        width = len(rows[0])
        start = len(self.vertices)
        for row in rows:
            self.vertices.extend(row)
        for i in range(len(rows)-1):
            for j in range(width-1):
                k = start + i*width + j
                self.faces.append((k, k+1, k+width+1, k+width))
                self.indices.append(material)

    def cane(self, points, radius):
        rings = []
        for i, point in enumerate(points):
            tangent = points[min(i+1, len(points)-1)] - points[max(0, i-1)]
            rot = tangent.to_track_quat("Z", "Y")
            r = radius * (1 - .55*i/(len(points)-1))
            rings.append([point + rot @ Vector((r*cos(j*pi/3), r*sin(j*pi/3), 0))
                          for j in range(7)])
        self.patch(rings, 0)

    def leaf(self, start, angle, length):
        axis = Vector((cos(angle), sin(angle), .34))
        side = Vector((-sin(angle), cos(angle), 0))
        rows = []
        for j in range(9):
            t = j/8
            width = length * (.015 + .29*sin(pi*t)) * (1 if j%2 else .83)
            mid = start + axis*length*t + Vector((0,0,.15*length*sin(pi*t)))
            rows.append([mid-side*width, mid+Vector((0,0,.18*width)), mid+side*width])
        self.patch(rows, self.rng.choice((1,1,2)))

    def flower(self, center, radius, whorls, tilt, ripple):
        up = Vector((self.rng.uniform(-.5,.5), self.rng.uniform(-.75,.3), tilt))
        rot = up.to_track_quat("Z", "Y")
        for layer, count in enumerate(whorls):
            scale = 1 - .77*layer/max(1,len(whorls)-1)
            for k in range(count):
                a = 2*pi*k/count + layer*2.4 + self.rng.uniform(-.08,.08)
                rows = []
                for j in range(6):
                    t = j/5
                    row = []
                    for h in range(9):
                        u = (h-4)/4
                        theta = a + u*(.27+.58*t)*6/count + .19*t
                        r = radius*scale*(.12+.88*t)*(1-.24*u*u)
                        z = radius*(.14*layer + scale*(.60*t + .15*sin(pi*t)
                                    - .23*t*u*u + ripple*t*t*cos(u*8)))
                        row.append(center + rot @ Vector((r*cos(theta), r*sin(theta), z)))
                    rows.append(row)
                self.patch(rows, 3 + round(3*layer/max(1,len(whorls)-1)))
        if len(whorls) <= 2:
            for k in range(14):
                a = 2*pi*k/14
                tip = center + rot @ Vector((.18*radius*cos(a), .18*radius*sin(a), .32*radius))
                self.patch([[tip + rot @ Vector((x*radius,y*radius,z*radius))
                             for x in (-.039,.039)] for y,z in ((-.035,0),(0,.06),(.035,0))], 7)

    def bud(self, base, radius):
        rings = []
        for height, width in ((0,.03), (.15,.24), (.43,.32), (.68,.21), (.85,.015)):
            rings.append([base + radius*Vector((width*cos(k*pi/5),width*sin(k*pi/5),height))
                          for k in range(11)])
        self.patch(rings[:3], 1)
        self.patch(rings[2:], 4)


def build(colour, index, stage=4):
    plant = Plant(91 + 17*list(PALETTES).index(colour) + index)
    rng = plant.rng
    height, spread, canes, blooms, radius = (
        (.96,.42,8,1,.118), (.74,.46,7,4,.073),
        (1.85,.65,6,5,.070), (.33,.54,10,3,.060))[index]
    visible_canes = max(2, round(canes*(.30,.58,.85,1,1)[stage]))
    for i in range(visible_canes):
        a = i*2.4 + rng.uniform(-.18,.18)
        length = spread*rng.uniform(.48,1)
        top = height*rng.uniform(.68,1.07)
        points = []
        for j in range(10):
            t = j/9
            x = length*cos(a)*t + (.13*sin(5*t+i)*t if index == 2 else 0)
            y = length*sin(a)*t*(.32 if index == 2 else 1)
            z = top*(t + (.48 if index == 3 else .13)*sin(pi*t))
            points.append(Vector((x,y,z)))
        plant.cane(points,.011 if index == 2 else .008)
        for j in range(2,9, (3,2,1,1,1)[stage]):
            angle = a+j*2.4
            axis = Vector((cos(angle),sin(angle),.30))
            start = points[j]
            stalk = start + axis*.088
            plant.cane([start,stalk], .0025)
            for t in (.45,.85):
                for sign in (-1,1):
                    plant.leaf(start.lerp(stalk,t),angle+sign*.89,.062)
            plant.leaf(stalk,angle,.079)
        for k in range(blooms if stage >= 3 else 0):
            source = points[9-k] if index == 2 else points[-2]
            b = a+k*2.4
            offset = .085 if blooms > 1 else .018
            end = source + Vector((offset*cos(b),offset*sin(b),rng.uniform(.055,.12)))
            plant.cane([source,end],.0035)
            if stage == 3:
                plant.bud(end, radius)
            else:
                plant.flower(end, radius*rng.uniform(.83,1.1), WHORLS[colour][index],
                             rng.uniform(.38,1.1), .095 if index == 1 else .025)
    key = f"rose-{colour}-{FORMS[index]}"
    if stage < 4:
        key += f"-stage-{stage}"
        scale = (.32,.55,.79,.93)[stage]
        plant.vertices = [v*scale for v in plant.vertices]
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata(plant.vertices, [], plant.faces)
    mesh.update()
    obj = bpy.data.objects.new(key, mesh)
    bpy.context.collection.objects.link(obj)
    outer, inner = map(linear, PALETTES[colour][index].split(":"))
    colours = [linear(s) for s in ("566638","396944","648250")]
    colours += [outer.lerp(inner,j/3) for j in range(4)] + [linear("ffbd37")]
    for name, rgb in zip(("Cane","Foliage","New leaves","Outer petal","Petal","Inner petal","Heart","Pollen"), colours):
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*rgb,1)
        mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index", plant.indices)
    mesh.polygons.foreach_set("use_smooth", [True]*len(plant.faces))
    obj.asset_mark()
    return obj


def studio():
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Studio daylight")
    scene.world.color = (.43,.43,.43)
    for location, power, size in [((-3,-4,6),410,5), ((3,1,4),250,4)]:
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.rotation_euler = (-light.location).to_track_quat("-Z","Y").to_euler()
        light.data.energy, light.data.size = power,size
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.type = "ORTHO"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 448
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Standard"
    return scene


def render_stages(stages):
    scene = studio()
    for obj in stages:
        obj.hide_render = True
    camera = scene.camera
    direction = Vector((.32,-1,.43)).normalized()
    rotation = direction.to_track_quat("Z","Y")
    inverse = rotation.inverted()
    corners = [inverse @ v.co for obj in stages for v in obj.data.vertices]
    low = Vector([min(v[k] for v in corners) for k in range(3)])
    high = Vector([max(v[k] for v in corners) for k in range(3)])
    camera.location = rotation @ ((low+high)/2) + direction*5
    camera.rotation_euler = rotation.to_euler()
    camera.data.ortho_scale = max((high-low)[:2])*1.13
    for obj in stages:
        obj.hide_render = False
        collection = bpy.data.collections.new(obj.name)
        collection.objects.link(obj)
        bpy.data.libraries.write(str(MODELS / (obj.name+".blend")), {collection}, fake_user=True, compress=True)
        scene.render.filepath = str(PREVIEWS / (obj.name+".png"))
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(obj, do_unlink=True)


def main():
    MODELS.mkdir(parents=True,exist_ok=True)
    for colour in PALETTES:
        for index in range(4):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            stages = [build(colour,index,stage) for stage in range(5)]
            render_stages(stages)


if __name__ == "__main__":
    main()
