"""Stage meshes for the optional cottage planting palette, in root-local coordinates."""
from math import cos, sin, pi, tau

SPECIES = {'lupin','sage','vinca','ajuga','lambsear','jasmine','peony','lilac','goldcrest'}


def draw(env, key, stage, last, side=-1):
    ell, rod = env['ell'], env['rod']
    green, light, stem = env['leaf'], env['leaflight'], env['stemmat']
    silver = env['bpy'].data.materials.get('Silver foliage') or env['mat']('Silver foliage',(.41,.52,.40))
    t = stage / last
    size = .28 + .72*t
    flower = stage == last
    buds = stage >= last-1

    def leaf(x,y,z,a,length,mat=green):
        ell('Foliage',(x+.42*length*cos(a),y+.42*length*sin(a),z+length*.13),
            (length*.31,length*.14,length*.60),mat,axis=(cos(a),sin(a),.34))

    def blossom(x,y,z,r,color,n=5):
        for k in range(n):
            a=tau*k/n
            ell('Petal',(x+.51*r*cos(a),y+.51*r*sin(a),z+.02*r),
                (.33*r,.17*r,.59*r),color,axis=(cos(a+.30),sin(a+.30),.18))
        ell('Eye',(x,y,z+.02*r),(.19*r,.19*r,.14*r),env['yellow'])

    if key=='jasmine':
        for strand in range(2):
            previous=(0,strand*.42,0)
            for j in range(1,4+int(36*t)):
                u=j/39
                if u<.75:
                    x=.085*cos(u*32+strand); z=2.31*u/.75
                else:
                    a=(u-.75)*2*pi
                    x=side*1.03*(cos(a)-1); z=2.31+.58*sin(a)
                y=strand*.42+.085*sin(u*32+strand)
                rod('Twining stem',previous,(x,y,z),.022,stem,n=5)
                previous=(x,y,z)
                for k in range(2): leaf(x,y,z,j*2.4+k*pi,.13,light if j%4==0 else green)
                if buds and j%3==0:
                    if flower: blossom(x,y-.06,z+.045,.095,env['white'])
                    else: ell('Buds',(x,y-.04,z),(.035,.035,.055),env['white'])
        return
    if key=='goldcrest':
        h=1.15*size
        rod('Trunk',(0,0,0),(0,0,h),.045*size,env['wood'],r2=.012)
        for j in range(8):
            z=h*(.10+j*.106)
            width=(.34-.034*j)*size
            for k in range(7):
                a=tau*k/7+j*.7
                ell('Cypress spray',(width*.57*cos(a),width*.57*sin(a),z),
                    (width*.57,width*.58,h*.16),env['leaflight'] if (k+j)%5==0 else green,
                    axis=(.33*cos(a),.33*sin(a),1))
        return
    count={'lupin':4,'sage':6,'vinca':8,'ajuga':6,'lambsear':6,'peony':5,'lilac':9}[key]
    height={'lupin':1.13,'sage':.56,'vinca':.19,'ajuga':.46,'lambsear':.52,'peony':.88,'lilac':1.46}[key]
    for i in range(2+int((count-2)*size)):
        a=i*2.4
        width=(.48 if key in ('peony','lilac') else .28)*size
        x,y=width*cos(a),width*sin(a)
        h=height*size*(.75+.25*(i%3)/2)
        rod('Branch',(0,0,.015),(x,y,h),(.033 if key=='lilac' else .016)*size,
            env['wood'] if key=='lilac' else stem,r2=.009*size)
        for j in range(3):
            u=.23+j*.24
            for k in range(2):
                angle=a+j+k*pi
                length=(.35 if key in ('lambsear','peony','lilac') else .23)*size
                leaf(x*u,y*u,h*u*(.45 if key in ('ajuga','lambsear') else 1),
                     angle,length,silver if key in ('lambsear','sage') else green)
                if key=='lupin':
                    for offset in (-.65,.65): leaf(x*u,y*u,h*u,angle+offset,length*.88)
        if not buds: continue
        if key=='peony':
            if flower:
                for ring in range(3):
                    radius=(.15-ring*.047)*size
                    for k in range(8-ring):
                        b=tau*k/(8-ring)+ring*.5
                        ell('Peony petals',(x+radius*cos(b),y+radius*sin(b),h+ring*.041),
                            (.083,.051,.10),env['pinklight'] if ring!=1 else env['pink'],axis=(cos(b),sin(b),.85))
            else: ell('Peony bud',(x,y,h),(.09,.09,.10),env['pinklight'])
        elif key=='vinca':
            if flower: blossom(x,y,h,.115,env['purple'])
            else: ell('Bud',(x,y,h),(.03,.03,.055),env['purple'])
        else:
            color={'lupin':'blue','lilac':'white','sage':'lilac','lambsear':'lilac','ajuga':'purple'}[key]
            levels=7 if key in ('lupin','lilac') else 4
            for j in range(levels):
                radius=(1-j/levels*.8)*(.115 if key in ('lupin','lilac') else .065)*size
                for k in range(4 if flower else 2):
                    b=k*pi*.5+j*1.3
                    r=(.055 if flower else .032)*size
                    ell('Flower cluster',(x+radius*cos(b),y+radius*sin(b),h*(.72+j*.068)),
                        (r,r*.85,r*1.15),env[color] if flower or j<2 else light)


def replace_adult_meshes(env,layout):
    bpy=env['bpy']
    scene=bpy.context.scene
    replacements={u['id']:u for u in layout if u['species'] in SPECIES}
    if not replacements: return
    for ob in list(scene.objects):
        if ob.name.partition('.')[0] in replacements:
            bpy.data.objects.remove(ob,do_unlink=True)
    cache={}
    env['batches'].clear()
    for uid,u in replacements.items():
        key=(u['species'],u.get('archSide',-1))
        if key not in cache:
            draw(env,key[0],1,1,key[1])
            cache[key]=[]
            for (_,mat),(verts,faces) in env['batches'].items():
                mesh=bpy.data.meshes.new(key[0])
                mesh.from_pydata(verts,[],faces)
                mesh.materials.append(bpy.data.materials[mat])
                for face in mesh.polygons: face.use_smooth=True
                cache[key].append(mesh)
            env['batches'].clear()
        for mesh in cache[key]:
            ob=bpy.data.objects.new(uid,mesh)
            scene.collection.objects.link(ob)
            ob.location=(u['x'],u['y'],u['z'])
            ob.scale=(u['scale'],)*3
