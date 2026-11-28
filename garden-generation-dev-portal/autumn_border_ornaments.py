"""Turned stone and weathered metal ornaments for the autumn border."""
from math import cos, pi, sin, tau

from mathutils import Vector
from build_spring_natural import branch, mesh

STONE = (.38, .34, .265)
BRONZE = (.16, .117, .062)
PATINA = (.115, .195, .158)
TIN = (.265, .29, .26)


def turned(name, profile, color, segments=40):
    rings = [(r*cos(i*tau/segments), r*sin(i*tau/segments), z)
             for r,z in profile for i in range(segments)]
    faces = []
    for row in range(len(profile)-1):
        for i in range(segments):
            j = (i+1)%segments
            a = row*segments
            faces.append((a+i,a+j,a+segments+j,a+segments+i))
    mesh(name,rings,faces,color)


def stone_plinth():
    turned("Carved limestone",[(.20,0),(.20,.045),(.16,.06),(.16,.09),(.11,.115),
           (.08,.19),(.069,.44),(.088,.52),(.12,.55),(.12,.58)],STONE)
    turned("Weathered collar",[(.112,.11),(.118,.12),(.107,.13)],(.31,.284,.21))


def birdbath():
    stone_plinth()
    turned("Dished stone basin",[(.105,.57),(.16,.58),(.24,.62),(.31,.68),
           (.32,.71),(.312,.725),(.292,.723),(.27,.695),(.20,.67),(.001,.644)],STONE)
    turned("Still water",[(.001,.688),(.248,.688)],(.19,.28,.255))


def sundial():
    stone_plinth()
    turned("Cast bronze dial",[(.118,.577),(.214,.602),(.22,.625),(.204,.632),
           (.001,.632)],PATINA)
    for i in range(24):
        a = i*tau/24
        inner = .163 if i%2==0 else .181
        branch((inner*cos(a),inner*sin(a),.634),(.198*cos(a),.198*sin(a),.634),
               .002,.002,BRONZE)
    vertices=[(x,y,z) for y in (-.005,.005) for x,z in
              ((-.13,.635),(.144,.635),(.144,.82))]
    mesh("Triangular gnomon",vertices,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],BRONZE)


def watering_can():
    turned("Galvanised can",[(.001,.01),(.148,.01),(.156,.026),(.148,.32),
           (.129,.385),(.096,.388),(.09,.375)],TIN)
    for z in (.043,.29,.33):
        turned("Pressed seam",[(.147,z),(.153,z+.005),(.146,z+.012)],(.202,.235,.216))
    branch((.11,0,.10),(.32,0,.37),.056,.025,TIN)
    branch((.32,0,.37),(.365,0,.41),.025,.061,BRONZE)
    for i in range(30):
        a,b = i*pi/30,(i+1)*pi/30
        branch((.137*cos(a),0,.345+.20*sin(a)),(.137*cos(b),0,.345+.20*sin(b)),
               .009,.009,BRONZE)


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


def ladder():
    oak = (.33,.22,.12)
    for side in (-1,1):
        for leg in (-1,1):
            oak_rail((side*.25,leg*.27,0),(side*.19,leg*.028,1.30),.048,.052,oak)
        branch((side*.25,-.15,.59),(side*.25,.15,.59),.009,.009,BRONZE)
    for i in range(1,6):
        z = i*.223
        half = .25-.06*z/1.3
        y = -.27+.242*z/1.3
        oak_rail((-half,y,z),(half,y,z),.055,.072,(.39,.28,.16))
    oak_rail((-.225,0,1.30),(.225,0,1.30),.058,.14,oak)


def chair():
    oak = (.275,.175,.093)
    for side in (-1,1):
        oak_rail((side*.224,-.206,0),(side*.19,-.17,.444),.043,.045,oak)
        oak_rail((side*.21,.18,0),(side*.195,.244,.92),.046,.045,oak)
        oak_rail((side*.205,-.19,.195),(side*.205,.188,.195),.032,.032,oak)
        oak_rail((side*.19,-.20,.422),(side*.19,.20,.422),.052,.038,oak)
    for i in range(5):
        y = -.162+i*.081
        oak_rail((-.222,y,.455),(.222,y,.455),.030,.075,(.36,.237,.127))
    for z in (.59,.88):
        y = .18+.064*z/.92
        oak_rail((-.195,y,z),(.195,y,z),.06,.036,oak)
    for i in range(-2,3):
        branch((i*.065,.219,.60),(i*.07,.240,.86),.013,.010,oak)


ORNAMENTS = [("birdbath",birdbath),("sundial",sundial),("watering-can",watering_can),
             ("ladder",ladder),("chair",chair)]
