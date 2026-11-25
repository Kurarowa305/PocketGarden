"""A stable field of instanced grass clumps shared by every growth stage."""
from math import cos, sin, hypot, tau
from random import Random
import bpy


def mesh_object(name, vertices, faces):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    return bpy.data.objects.new(name,mesh)


def turf(env, lawn, seed, stage, name):
    ring=lawn['ring']
    rng=Random(seed)
    edges=list(zip(ring,ring[1:]+ring[:1]))
    xs,ys=zip(*ring)
    xmin,xmax=min(xs),max(xs)
    ymin,ymax=min(ys),max(ys)
    roots=[]; sizes=[]
    step=.122
    for j in range(int((ymax-ymin)/step)+1):
        for i in range(int((xmax-xmin)/step)+1):
            x=xmin+(i+rng.random())*step; y=ymin+(j+rng.random())*step
            rank,variation=rng.random(),rng.uniform(.8,1.22)
            inside=False
            distance=.15
            for (ax,ay),(bx,by) in edges:
                if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax: inside=not inside
                dx,dy=bx-ax,by-ay
                t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,1e-12)))
                distance=min(distance,hypot(x-ax-t*dx,y-ay-t*dy))
            if not inside or rank>(.13,.31,.66,1)[stage] or distance<.009: continue
            size=min(variation*(.91+.12*sin(2*x+y)),distance/.115)
            roots.append((x,y,.159 if stage==3 else .128))
            sizes.append(size*(.35,.55,.82,1)[stage])
    verts=[];faces=[]
    for i in range(7):
        angle=i*2.4
        dx,dy=cos(angle),sin(angle)
        length=(.08+.011*(i%4))*(.45 if stage==0 else 1)
        h=(.105+.024*(i%3))*(.28 if stage==0 else 1)
        start=len(verts)
        for u,z,w in [(0,0,.021),(.44,h*.68,.017),(1,h,.001)]:
            for side in (-1,1):
                verts.append((dx*(.009+u*length)-dy*w*side,dy*(.009+u*length)+dx*w*side,z))
        faces.extend([(start,start+1,start+3,start+2),(start+2,start+3,start+5,start+4)])
    clump=mesh_object('Grass tuft prototype',verts,faces)
    for key in (('seedmat','seedmat','seedmat') if stage==0 else ('leaf','grass','grass2')):
        clump.data.materials.append(env[key])
    for i,face in enumerate(clump.data.polygons): face.material_index=(i//2)%3
    field=mesh_object(name,roots,[])
    bpy.context.scene.collection.objects.link(field)
    attr=field.data.attributes.new('tuft_size','FLOAT','POINT')
    attr.data.foreach_set('value',sizes)
    group=bpy.data.node_groups.new('Cottage grass clumps','GeometryNodeTree')
    for direction in ('INPUT','OUTPUT'):
        group.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
    nodes,link=group.nodes,group.links.new
    source=nodes.new('NodeGroupInput');out=nodes.new('NodeGroupOutput')
    prototype=nodes.new('GeometryNodeObjectInfo');prototype.inputs['Object'].default_value=clump
    instance=nodes.new('GeometryNodeInstanceOnPoints')
    scale=nodes.new('GeometryNodeInputNamedAttribute');scale.data_type='FLOAT';scale.inputs['Name'].default_value='tuft_size'
    spin=nodes.new('FunctionNodeRandomValue');spin.data_type='FLOAT_VECTOR'
    spin.inputs[0].default_value=(0,0,0);spin.inputs[1].default_value=(0,0,tau)
    link(source.outputs[0],instance.inputs['Points']);link(prototype.outputs['Geometry'],instance.inputs['Instance'])
    link(scale.outputs['Attribute'],instance.inputs['Scale']);link(spin.outputs[0],instance.inputs['Rotation'])
    link(instance.outputs['Instances'],out.inputs[0])
    field.modifiers.new('Grass clumps','NODES').node_group=group
    objects=[field]
    if stage==3:
        verts=[(x,y,.155) for tri in lawn['triangles'] for x,y in tri]
        surface=mesh_object(name,verts,[(i,i+1,i+2) for i in range(0,len(verts),3)])
        surface.data.materials.append(env['grass'])
        bpy.context.scene.collection.objects.link(surface)
        objects.append(surface)
    return objects
