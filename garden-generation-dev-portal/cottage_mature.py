"""Place the approved mature asset collections in a seeded cottage layout."""
from math import ceil, floor, pi
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector
import numpy as np

LIBRARY = Path(__file__).parent / "themes/cottage-review/cottage-mature.blend"


def parcel_mask(triangles, extent, name):
    """Rasterize the exact plan in garden coordinates for clipped tile materials."""
    size = 1024
    pixels = np.zeros((size, size, 4), dtype=np.float32)
    pixels[:, :, 3] = 1
    for triangle in triangles:
        a, b, c = (np.asarray(triangle) / (2 * extent) + .5) * size
        xmin, ymin = np.maximum(0, np.floor(np.minimum(np.minimum(a,b),c))).astype(int)
        xmax, ymax = np.minimum(size, np.ceil(np.maximum(np.maximum(a,b),c))).astype(int)
        y, x = np.ogrid[ymin:ymax, xmin:xmax]
        tests = [(v[0]-u[0])*(y+.5-u[1])-(v[1]-u[1])*(x+.5-u[0])
                 for u,v in ((a,b),(b,c),(c,a))]
        inside = np.logical_or(np.minimum.reduce(tests)>=0, np.maximum.reduce(tests)<=0)
        pixels[ymin:ymax,xmin:xmax,:3][inside] = 1
    image = bpy.data.images.new(name, size, size, alpha=False)
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image, pixels[:,:,0]


def tile_material(mat, mask, extent):
    mat = mat.copy()
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    coord = nodes.new('ShaderNodeVectorMath')
    coord.operation = 'MULTIPLY_ADD'
    coord.inputs[1].default_value = (1/(2*extent),1/(2*extent),0)
    coord.inputs[2].default_value = (.5,.5,0)
    link(nodes.new('ShaderNodeNewGeometry').outputs['Position'], coord.inputs[0])
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = mask
    tex.extension = 'CLIP'
    tex.interpolation = 'Closest'
    link(coord.outputs[0],tex.inputs['Vector'])
    mix = nodes.new('ShaderNodeMixShader')
    output = next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    link(output.inputs['Surface'].links[0].from_socket, mix.inputs[2])
    link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    link(tex.outputs['Color'],mix.inputs[0])
    link(mix.outputs[0],output.inputs['Surface'])
    return mat


def mask_collection(collection, image, extent):
    for obj in collection.objects:
        for slot in obj.material_slots:
            clipped = tile_material(slot.material, image, extent)
            slot.link = 'OBJECT'
            slot.material = clipped


def load_growth_stages(species, lawn_mask, extent):
    """Load one local collection per stage, shared by all plants of its species."""
    with bpy.data.libraries.load(str(LIBRARY.with_name('cottage-stages.blend'))) as (source, target):
        names = [name for name in source.collections if name.rpartition('-stage-')[0] in species]
        target.collections = names.copy()
    stages = {}
    for name, collection in zip(names, target.collections):
        key, _, index = name.rpartition('-stage-')
        stages[key, int(index)] = collection
        if key == 'lawn':
            mask_collection(collection, lawn_mask, extent)
    return stages


def build_mature_garden(layout, plan):
    scene = bpy.context.scene
    for obj in list(scene.objects):
        if obj.type == 'MESH' and obj.name != 'Studio floor':
            bpy.data.objects.remove(obj, do_unlink=True)

    with bpy.data.libraries.load(str(LIBRARY)) as (source, target):
        target.collections = list(source.collections)
        keys = list(source.collections)
    models = dict(zip(keys, target.collections))

    def place(key, x, y, z, scale=(1,1,1), angle=0, name=None):
        obj = bpy.data.objects.new(name or key, None)
        obj.instance_type = 'COLLECTION'
        obj.instance_collection = models[key]
        obj.empty_display_size = .08
        scene.collection.objects.link(obj)
        obj.location = (x,y,z)
        obj.scale = scale
        obj.rotation_euler.z = angle
        return obj

    lawn_mask = None
    extent = plan['tileExtent']
    def tiled(key, triangles, width, depth, z, name):
        image, pixels = parcel_mask(triangles, extent, key+' region')
        mask_collection(models[key], image, extent)
        size = pixels.shape[0]
        for i in range(ceil(2*extent/width)):
            for j in range(ceil(2*extent/depth)):
                xmin, ymin = i*width, j*depth
                region = pixels[floor(ymin*size/(2*extent)):ceil((ymin+depth)*size/(2*extent)),
                                floor(xmin*size/(2*extent)):ceil((xmin+width)*size/(2*extent))]
                if region.any():
                    place(key,xmin-extent+width/2,ymin-extent+depth/2,z,name=name)
        return image

    base = place('base',0,0,-.82,(2*extent/1.68,2*extent/1.68,2.38))
    # The source collection is displayed away from the origin in its library.
    base_model = models['base']
    soil_top = max((obj.matrix_world @ Vector(corner)).z for obj in base_model.objects
                   for corner in obj.bound_box) - base_model.instance_offset.z
    lawn_z = base.location.z + base.scale.z * soil_top
    style = plan['paving']
    surface = {'brick':'brick','stone':'flags','gravel':'gravel'}[style]
    tiled(surface,plan['pavement'],1.5 if style=='gravel' else 1.6,
          1 if style=='gravel' else 1.15,.115,'Garden walk and forecourt')
    entry = plan['routes'][0][0][0]
    fx,fy = plan['routes'][0][-1]
    # Finish each continuous run of stone at the planned path opening.
    def border(start,end,side):
        if end-start < .12: return
        count = max(1,round((end-start)/1.9))
        length = (end-start)/count
        for i in range(count):
            mid = start+(i+.5)*length
            if side=='back':
                place('wall',mid,4.88,.115,(length/1.96,1,1))
            elif side=='front':
                place('edge',mid,-4.97,.115,(length/1.89,1,1))
            else:
                place('edge',side,mid,.115,(length/1.89,1,1),pi/2)

    border(-extent,extent,'back')
    exits = {'front':[entry], -4.97:[], 4.97:[]}
    if plan['branch']=='edge':
        x,y = plan['paths'][1][-1]
        if abs(x)>abs(y): exits[4.97 if x>0 else -4.97].append(y)
        elif y<0: exits['front'].append(x)
    for side,gaps in exits.items():
        start=-extent
        for gap in sorted(gaps):
            border(start,min(extent,gap-.76),side)
            start=max(start,gap+.76)
        border(start,extent,side)

    place('arbor',entry,-3.67,.115,(1.72,1.45,1.55))
    place(plan['focal'],fx,fy,.18,(1.38,1.38,1.38))
    rng=Random(plan['seed'])
    for unit in layout:
        key=unit['species']
        if key=='lawn':
            lawn_mask = tiled(key,plan['lawn']['triangles'],1.4,1,lawn_z,unit['id'])
            continue
        x,y,z=unit['x'],unit['y'],.115
        s=unit['scale']
        scale=(s,)*3
        angle=rng.uniform(-pi,pi)
        if key in ('jasmine','climber'):
            scale=(1.55,1.1,1.67)
            angle=0 if x<entry else pi
        elif key=='potted':
            z=unit['z']
            height=(z-.115)/.515
            place('pots',x,y,.115,(height,)*3)
        place(key,x,y,z,scale,angle,unit['id'])
    return lawn_mask
