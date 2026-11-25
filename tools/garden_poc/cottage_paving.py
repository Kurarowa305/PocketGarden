"""Render the exact clipped walk as one indexed, continuously surfaced mesh."""
from collections import Counter


def surface_material(env, style):
    brick = style == 'brick'
    gravel = style == 'gravel'
    palette = env['bricks'] if brick else env['stones']
    material = palette[0].copy()
    material.name = 'Cottage ' + style + ' paving'
    nodes = material.node_tree.nodes
    link = material.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    coords = nodes.new('ShaderNodeTexCoord').outputs['Object']
    bump = nodes.new('ShaderNodeBump')
    if gravel:
        grain = nodes.new('ShaderNodeTexVoronoi')
        grain.inputs['Scale'].default_value = 27
        link(coords, grain.inputs['Vector'])
        mix = nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value = (.43,.39,.29,1)
        mix.inputs[2].default_value = (.77,.69,.52,1)
        link(grain.outputs['Distance'], mix.inputs[0])
        link(mix.outputs[0], shader.inputs['Base Color'])
        link(grain.outputs['Distance'], bump.inputs['Height'])
    else:
        tiles = nodes.new('ShaderNodeTexBrick')
        link(coords, tiles.inputs['Vector'])
        for key,value in [('Scale',1),('Brick Width',.43 if brick else .69),
                          ('Row Height',.24 if brick else .46),('Mortar Size',.012),
                          ('Mortar Smooth',.8)]:
            tiles.inputs[key].default_value = value
        tiles.inputs['Color1'].default_value = palette[0].diffuse_color
        tiles.inputs['Color2'].default_value = palette[2].diffuse_color
        tiles.inputs['Mortar'].default_value = (.32,.29,.22,1)
        link(tiles.outputs['Color'],shader.inputs['Base Color'])
        link(tiles.outputs['Fac'],bump.inputs['Height'])
        bump.invert = True
    bump.inputs['Strength'].default_value = .25
    bump.inputs['Distance'].default_value = .018
    link(bump.outputs[0],shader.inputs['Normal'])
    return material


def build_paving(env, plan):
    bpy = env['bpy']
    points = {}
    top = []
    edges = Counter()
    for tri in plan['pavement']:
        a,b,c = tri
        cross = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
        face = tuple(points.setdefault(tuple(p),len(points)) for p in (tri if cross>0 else reversed(tri)))
        top.append(face)
        edges.update(zip(face,face[1:]+face[:1]))
    count = len(points)
    verts = [(x,y,z) for z in (.184,.12) for x,y in points]
    faces = top + [tuple(i+count for i in reversed(f)) for f in top]
    for a,b in edges:
        if (b,a) not in edges:
            faces.append((b,a,a+count,b+count))
    mesh = bpy.data.meshes.new('Clipped paving mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    area = sum(poly.area for poly in list(mesh.polygons)[:len(top)])
    if mesh.validate() or abs(area-plan['pavedArea'])>.0002:
        raise ValueError('Walk mesh differs from accepted paving area')
    if any(max(abs(v.co.x),abs(v.co.y))>plan['tileExtent']+1e-6 for v in mesh.vertices):
        raise ValueError('Walk mesh outside garden')
    mesh.materials.append(surface_material(env,plan['paving']))
    obj = bpy.data.objects.new('Garden walk and forecourt',mesh)
    bpy.context.scene.collection.objects.link(obj)
