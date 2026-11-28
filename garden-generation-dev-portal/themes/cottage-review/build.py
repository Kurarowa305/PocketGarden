"""Build the mature cottage catalogue. Run with Blender in background mode."""
import bpy, math, random
from shutil import copyfile
from mathutils import Vector
from math import sin, cos, pi, tau
from pathlib import Path
ROOT=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
rng=random.Random(83)
V=Vector
up=V((0,0,1))
def radial(a): return V((cos(a),sin(a),0))
def rand(a,b): return rng.uniform(a,b)
def tone(group, colors):
    result=[]
    for i,c in enumerate(colors.split()):
        m=bpy.data.materials.new(group+' '+str(i+1))
        rgb=[(int(c[k:k+2],16)/255)**2.2 for k in (0,2,4)]
        m.diffuse_color=(*rgb,1)
        m.use_nodes=True
        nodes=m.node_tree.nodes
        link=m.node_tree.links.new
        bs=nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=.83
        tex=nodes.new('ShaderNodeTexCoord')
        scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
        woody=group in ('Weathered oak','Sage paint')
        scale.inputs[1].default_value=(4,45,38) if woody else (1,1,1)
        link(tex.outputs['Object'],scale.inputs[0])
        noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=2.7 if woody else 28
        noise.inputs['Detail'].default_value=3
        link(scale.outputs[0],noise.inputs['Vector'])
        ramp=nodes.new('ShaderNodeValToRGB')
        for stop,pos,factor in zip(ramp.color_ramp.elements,(.22,.78),(.54,1.3)):
            stop.position=pos;stop.color=tuple(min(1,c*factor) for c in rgb)+(1,)
        link(noise.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.22
        bump.inputs['Distance'].default_value=.008 if group in ('Earth','Limestone','Fired clay') else .0018
        link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        result.append(m)
    return result
greens=tone('Foliage','385638 587746 759052 889962')
silver=tone('Glaucous leaf','849485 a4af9d b3b8a6')
gold=tone('Golden shoots','738241 9fa54e c4bd63')
wood=tone('Weathered oak','776049 917557 a18869')
paint=tone('Sage paint','63786a 829084')
stone=tone('Limestone','acaa95 b9b69f 989780 c6bda8')
brick=tone('Fired clay','a06e58 b67c61 946453 c18e70')
earth=tone('Earth','564535 795b44 6a503b')
iron=tone('Iron','4e5750')
water=tone('Water','718e87')
slate=tone('Slate','667371 768380 596969')
pink=tone('Blush petals','e5a6b0 f0bdc6 d78c9e')
purple=tone('Violet petals','836ea2 a08bb7 74669c')
blue=tone('Blue petals','797faa 9099c3 666f9e')
white=tone('Ivory petals','fff4df e7e4d3')
yellow=tone('Pollen','c9af69')
def face(points,mat):
    vs,fs=batches.setdefault(mat,([],[]))
    fs.append(tuple(range(len(vs),len(vs)+len(points))))
    vs.extend(points)
def stem(a,b,r,m,end=.65):
    axis=(b-a).normalized()
    u=axis.cross(V((0,1,0))).normalized()
    if u.length<.01: u=axis.cross(up).normalized()
    v=axis.cross(u)
    rim=[(u*cos(i*tau/6)+v*sin(i*tau/6))*r for i in range(6)]
    for i,p in enumerate(rim):
        q=rim[i-1]
        face([a+p,a+q,b+q*end,b+p*end],m)
def blade(p,d,w,m,lobed=False):
    side=V((-d.y,d.x,0)).normalized()
    last=None
    for i in range(9):
        t=i/8
        width=w*(.014+sin(pi*t)**.8)*(1 if not lobed or i%2 else .58)
        mid=p+d*t+up*(d.length*.14*sin(pi*t))
        row=[mid+side*width,mid+up*width*.20,mid-side*width]
        if last:
            for j in (0,1): face([last[j],last[j+1],row[j+1],row[j]],m)
        last=row
def bloom(p,r,col,n=5,layers=1):
    for k in range(layers):
        for j in range(n):
            a=tau*j/n+k*1.8
            length=r*(1-.17*k)*rand(.9,1.09)
            out=radial(a);side=radial(a+pi/2);m=rng.choice(col);prev=None
            for step in range(8):
                t=step/7
                width=length*(.02+.53*sin(pi*t**1.48)**.59)
                mid=p+out*length*t+up*r*(.06*k+(.13+.15*k)*sin(pi*t)+(.12+.08*k)*t*t)
                row=[mid+side*width+up*width*.22,mid,mid-side*width+up*width*.20]
                if prev:
                    for q in (0,1): face([prev[q],prev[q+1],row[q+1],row[q]],m)
                prev=row
    stem(p,p+up*r*.22,r*.12,yellow[0])
def bell(p,r,col):
    rings=[]
    for z,w in [(0,.18),(-.35,.51),(-.86,.58),(-1,.71)]:
        rings.append([p+radial(i*tau/10)*r*w+V((r*.38*-z,0,r*(z+.10*(i%2) if z==-1 else z))) for i in range(10)])
    for a,b in zip(rings,rings[1:]):
        m=rng.choice(col)
        for i in range(10): face([a[i-1],a[i],b[i],b[i-1]],m)
def sprig(p,a,h,reach,col,needle=False):
    tip=p+radial(a)*reach+up*h
    stem(p,tip,max(.002,.011*h),wood[0])
    for j in range(9):
        base=p.lerp(tip,(j+.5)/10)
        for side in (-1,1):
            length=(.095 if needle else .075)*rand(.66,1.22)
            blade(base,radial(a+side*.88)*length+up*length*.48,length*(.085 if needle else .29),rng.choice(col))
def plant(k):
    if k in ('yew','boxwood','goldcrest'):
        for j in range(135 if k!='goldcrest' else 195):
            a=j*2.4
            z=rand(.08,.95)
            radius={'yew':.38*(1-.18*z),'boxwood':.39*sin(pi*(.09+.82*z))**.63,'goldcrest':.43*(1-z)**.72}[k]
            if k=='yew': radius*=1/(max(abs(cos(a)),abs(sin(a)))+.04)
            base=radial(a)*radius*.25+up*z*(1.25 if k=='goldcrest' else .65)
            sprig(base,a,.15+z*.2,radius*.9,gold if k=='goldcrest' else greens,k!='boxwood')
        return
    if k=='lawn':
        for j in range(10000):
            p=V((rand(-.70,.70),rand(-.50,.50),0))
            blade(p,radial(rand(0,tau))*.014+up*rand(.022,.054),.003,rng.choice(greens))
        return
    shrub=k in ('rose','mock','lilac','climber','jasmine')
    tall=k in ('foxglove','lupin','delphinium','salvia','sage','nepeta','ajuga','lambsear','lilac')
    heights={'rose':.98,'mock':1.17,'lilac':1.24,'climber':1.65,'jasmine':1.65,'delphinium':1.26,'foxglove':1.20,'lupin':1.05,'salvia':.76,'sage':.65,'nepeta':.46,'ajuga':.23,'lambsear':.39,'orlaya':.77,'geranium':.40,'alchemilla':.44,'peony':.87,'vinca':.21,'potted':.31}
    for j in range(26 if shrub else 18):
        a=j*2.4+rand(-.15,.15)
        h=heights[k]*rand(.62,1)
        spread=(.42 if shrub else .27)*rand(.28,1)
        clim=k in ('climber','jasmine')
        root=radial(a)*rand(.01,.09)
        top=radial(a)*spread+up*h
        if clim: top=V((.13*sin(j)+.58*(h/1.65)**4,rand(-.15,.15),h))
        mid=root.lerp(top,.47)+radial(a+.6)*.056
        stem(root,mid,.012 if shrub else .006,wood[0] if shrub else greens[0])
        stem(mid,top,.008 if shrub else .004,greens[0])
        for i in range(7):
            p=root.lerp(mid,i/4) if i<4 else mid.lerp(top,(i-3)/4)
            if tall: p=root.lerp(top,(i+1)*.072)
            ang=a+i*2.4
            if shrub:
                tip=p+radial(ang)*rand(.095,.22)+up*rand(.06,.14)
                stem(p,tip,.0045,wood[0] if i<3 else greens[0])
                for v in range(5):
                    site=p.lerp(tip,(v+1)/6)
                    blade(site,radial(ang+(-1)**v*.8)*.082+up*.025,.025,rng.choice(greens))
                if i%3==2 and k!='lilac':
                    bloom(tip,.047,pink if k in ('rose','climber') else white,6 if k in ('rose','climber') else 4,3 if k in ('rose','climber') else 1)
            length=rand(.07,.15)*(.70 if k=='potted' else 1)
            col=silver if k in ('sage','lambsear') else greens
            if k in ('alchemilla','geranium','lupin','peony','delphinium'):
                hub=p+radial(ang)*length*.5
                stem(p,hub,.002,greens[1])
                for t in range(-2,3): blade(hub,radial(ang+t*.57)*length+up*.027,length*(.12 if k=='lupin' else .25),rng.choice(col),k=='geranium')
            else:
                blade(p,radial(ang)*length+up*.035,length*(.13 if k=='nepeta' else .31),rng.choice(col))
        if tall:
            for n in range(10 if k!='lilac' else 16):
                t=n/(16 if k=='lilac' else 10)
                p=top-up*h*.38*(1-t)+radial(a+n*2.4)*.028*(1-t)
                if k=='foxglove': bell(p,.065*(1-.45*t),pink)
                else:
                    col=white if k=='lilac' else blue if k in ('lupin','delphinium') else purple
                    for m in range(5 if k=='lupin' else 3):
                        axis=radial(m*2.1+n*2.4)
                        tip=p+axis*(.037 if k=='lilac' else .023)*(1-.75*t)
                        if k=='lupin':
                            blade(tip,axis*.027*(1-.65*t)+up*.018,.013*(1-.55*t),rng.choice(col))
                        else: bloom(tip,(.040 if k=='delphinium' else .023)*(1-.52*t),col,4)
        elif k in ('alchemilla','orlaya'):
            for n in range(7):
                tip=top+radial(n*2.4)*.074+up*rand(.015,.04)
                stem(top,tip,.002,greens[2])
                for m in range(4): bloom(tip+radial(m*1.57)*.011,.013,white if k=='orlaya' else gold,5)
        else:
            col=pink if k in ('rose','climber','peony') else purple if k in ('geranium','vinca') else white
            double=k in ('rose','peony','climber')
            bloom(top,.105 if k=='peony' else .073 if double else .046,col,8 if double else 5,4 if double else 1)
def slab(x,y,z,w,d,h,m,angle=0):
    # Slight irregularity along the arrises catches the light on individual units.
    rim=[(-w/2+.008,-d/2),(w/2-.008,-d/2),(w/2,-d/2+.008),(w/2,d/2-.008),(w/2-.008,d/2),(-w/2+.008,d/2),(-w/2,d/2-.008),(-w/2,-d/2+.008)]
    def pos(a,b,c): return V((x+a*cos(angle)-b*sin(angle),y+a*sin(angle)+b*cos(angle),c))
    low=[pos(a,b,z) for a,b in rim]; high=[pos(a*.992,b*.992,z+h) for a,b in rim]
    face(high,m)
    face(low[::-1],m)
    for i in range(8): face([low[i-1],low[i],high[i],high[i-1]],m)
def lathe(profile,m,n=18):
    for (r,z),(s,h) in zip(profile,profile[1:]):
        for j in range(n):
            a=j*tau/n;b=(j+1)*tau/n
            face([radial(a)*r+up*z,radial(b)*r+up*z,radial(b)*s+up*h,radial(a)*s+up*h],m)
def structure(k):
    if k in ('base','edge','wall','brick','flags','gravel'):
        if k=='base':
            for i in range(6): slab(0,0,i*.065,1.7-i*.004,1.7-i*.004,.067,earth[[0,1,1,2,0,2][i]])
        elif k in ('edge','wall'):
            rows=1 if k=='edge' else 4
            for j in range(rows):
                for i in range(5): slab((i-2)*.38+(j%2)*.10,0,j*.16,.372,rand(.24,.27),.154,rng.choice(stone))
            if k=='wall':
                for i in range(5): slab((i-2)*.39+.06,0,.64,.382,.33,.085,stone[3])
        elif k=='gravel':
            slab(0,0,0,1.5,1,.04,stone[2])
            for j in range(1700):
                p=V((rand(-.745,.745),rand(-.495,.495),.04))
                rim=[p+radial(i*tau/5)*rand(.009,.024) for i in range(5)]
                peak=p+up*rand(.009,.023); m=rng.choice(stone)
                for i in range(5): face([rim[i-1],rim[i],peak],m)
        else:
            for j in range(5):
                count=4 if k=='brick' else 3
                widths=[rand(.62,1.4) if k=='flags' else (.5 if j%2 and i in (0,count) else 1) for i in range(count+(j%2))]
                x=-.8
                for w in widths:
                    w=w/sum(widths)*1.6
                    slab(x+w/2,(j-2)*.23,0,w-.008,.222,.06,rng.choice(brick if k=='brick' else stone));x+=w
        return
    if k=='pots':
        lathe([(.22,0),(.33,.51),(.355,.52),(.355,.58),(.31,.58),(.30,.50),(0,.49)],brick[1])
        lathe([(.30,.515),(0,.515)],earth[0]);return
    if k=='bath':
        lathe([(.32,0),(.32,.06),(.24,.12),(.15,.16),(.13,.59),(.19,.66),(.38,.71),(.46,.80),(.46,.85),(.41,.85),(.34,.78),(.05,.74)],stone[1],24)
        lathe([(.36,.798),(0,.798)],water[0],32);return
    if k=='bench':
        for x in (-.6,.6):
            for y in (-.2,.2): slab(x,y,0,.075,.075,.46,wood[0])
            slab(x,.20,.41,.075,.075,.53,wood[0])
            slab(x,0,.42,.09,.55,.075,wood[1])
        for j in range(5): slab(0,(j-2)*.10,.48,1.5,.091,.052,rng.choice(wood))
        for j in range(3): slab(0,.21,.63+j*.12,1.49,.047,.084,rng.choice(wood))
        return
    if k=='arbor':
        for x in (-.6,.6):
            for y in (-.27,.27): slab(x,y,0,.093,.09,1.53,paint[0])
            for j in range(7): slab(x,0,.24+j*.18,.044,.56,.032,paint[1])
            for j in (-1,0,1): slab(x+.018,j*.17,.16,.032,.027,1.18,paint[0])
        for y in (-.29,.29):
            prev=None
            for j in range(25):
                a=j*pi/24;p=V((.6*cos(a),y,1.51+.35*sin(a)))
                if prev is not None: stem(prev,p,.038,paint[0],1)
                if j%4==0: slab(p.x,0,p.z,.051,.72,.04,paint[1])
                prev=p
        return
    if k=='well':
        for j in range(4):
            for i in range(14):
                a=(i+j*.5)*tau/14
                slab(.48*cos(a),.48*sin(a),j*.14,.218,.15,.134,rng.choice(stone),a+pi/2)
        lathe([(.405,.29),(0,.29)],water[0])
        for x in (-.52,.52): slab(x,0,0,.085,.095,1.45,wood[0])
        stem(V((-.55,0,.92)),V((.55,0,.92)),.049,wood[1],1)
    else:
        for x in (-.67,.67):
            for y in (-.46,.46): slab(x,y,0,.082,.082,1.42,wood[0])
        for j in range(10): slab((j-4.5)*.145,0,0,.14,1,.075,wood[1])
        if k=='shed':
            for y in (-.46,.46):
                for j in range(15):
                    x=(j-7)*.091
                    slab(x,y,1.36,.09,.055,max(.03,.39-abs(x)*.51),wood[j%3])
            for j in range(12):
                for y in (-.46,.46):
                    if y<0 and 6<=j<=9: continue
                    slab((j-5.5)*.118,y,.075,.114,.06,1.30,paint[j%2])
            for x in (-.67,.67):
                for j in range(8): slab(x,(j-3.5)*.12,.06,.075,.116,1.32,paint[j%2])
            for z in (.07,.61,1.24): slab(.30,-.47,z,.50,.08,.07,wood[2])
            slab(.30,-.47,.62,.035,.05,.62,wood[2])
            slab(.30,-.435,.10,.45,.02,1.16,slate[1])
            for j in range(4): slab(-.36+j*.094,-.51,.08,.09,.04,1.12,wood[1])
            slab(-.13,-.55,.57,.052,.043,.043,iron[0])
        else:
            for j in range(5): slab(0,.45,.23+j*.12,1.38,.06,.083,wood[1])
            for x in (-.53,.53): slab(x,.27,.05,.08,.26,.32,wood[0])
            slab(0,.27,.38,1.25,.32,.07,wood[2])
    width=.72 if k=='well' else .84
    depth=.86 if k=='well' else 1.18
    for side in (-1,1):
        for row in range(5):
            for j in range(8):
                x=width*row/5; y=depth*(j/8-.5)
                def roofpt(t,u): return V((side*(x+t),y+u,1.79-(x+t)*.51+.012*(4-row)))
                face([roofpt(0,0),roofpt(width/5+.015,0),roofpt(width/5+.015,depth/8-.002),roofpt(0,depth/8-.002)],rng.choice(slate))
        for y in (-depth/2,depth/2):
            stem(V((0,y,1.79)),V((side*width,y,1.79-width*.51)),.046,wood[0],1)
plants='yew boxwood delphinium foxglove salvia nepeta geranium alchemilla orlaya rose mock climber lawn potted lupin sage vinca ajuga lambsear jasmine peony lilac goldcrest'.split()
hard='base edge wall brick flags gravel arbor bench pavilion shed well bath pots'.split()
def finish(key):
    col=bpy.data.collections.new(key)
    scene.collection.children.link(col)
    col.asset_mark()
    for m,(vs,fs) in batches.items():
        mesh=bpy.data.meshes.new(key+' '+m.name)
        mesh.from_pydata(vs,[],fs);mesh.materials.append(m);mesh.update()
        ob=bpy.data.objects.new(mesh.name,mesh);col.objects.link(ob)
    return col
def render_preview(key):
    # The substrate is a studio prop. A planted lawn shares the garden's topsoil.
    if key != 'lawn':
        bpy.ops.render.render(write_still=True)
        return
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,-.021))
    sample = bpy.context.object
    sample.dimensions = (1.4,1,.04)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sample.data.materials.append(earth[2])
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        bpy.data.objects.remove(sample, do_unlink=True)


def setup_camera():
    scene.render.engine='CYCLES';scene.cycles.samples=8
    scene.cycles.use_denoising=True
    scene.render.resolution_x=scene.render.resolution_y=360
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Daylight');scene.world.color=(.72,.72,.72)
    scene.render.film_transparent=True
    bpy.ops.object.camera_add()
    cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
    bpy.ops.object.light_add(type='SUN',rotation=(.52,-.56,-.4))
    bpy.context.object.data.energy=2.4
    return cam

if __name__=='__main__':
    cam=setup_camera()
    cols=[]
    for index,key in enumerate(plants+hard):
        batches={}
        (plant if key in plants else structure)(key)
        col=finish(key);cols.append(col)
        bpy.context.view_layer.update()
        points=[V(c) for ob in col.objects for c in ob.bound_box]
        center=V([(min(v[i] for v in points)+max(v[i] for v in points))/2 for i in range(3)])
        cam.location=center+V((3,-5,3.0))
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
        bpy.context.view_layer.update()
        # Frame actual vertices so thin stems and open structures fill the preview.
        inv=cam.matrix_world.inverted()
        coords=[inv@v.co for ob in col.objects for v in ob.data.vertices]
        limits=[(min(p[i] for p in coords),max(p[i] for p in coords)) for i in (0,1)]
        cam.location+=cam.rotation_euler.to_matrix()@V((sum(limits[0])/2,sum(limits[1])/2,0))
        cam.data.ortho_scale=max(b-a for a,b in limits)*1.14
        scene.render.filepath=str(ROOT/(key+'.png'))
        render_preview(key)
        copyfile(scene.render.filepath, ROOT.parents[1] / "web/assets" / f"cottage-mature-{key}.png")
        col.hide_render=True
    for i,col in enumerate(cols):
        col.hide_render=False
        # Collection origin follows its display position for drag-and-drop instancing.
        off=V(((i%6)*2.5,(i//6)*2.5,0))
        col.instance_offset=off
        for ob in col.objects: ob.location+=off
    cam.location=(18,-18,18)
    cam.rotation_euler=(V((6,6,0))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=23
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'cottage-mature.blend'),compress=True)
