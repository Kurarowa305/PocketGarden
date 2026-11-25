"""Growth-stage meshes; executed with the original scene materials and helpers."""
def build(plant,stage):
 key=plant['id'];last=len(plant['stages'])-1;t=stage/last
 if key=='lawn':
  if stage==0:
   for i in range(80):ell('Seeds',(random.uniform(-1.8,1.8),random.uniform(-1.5,1.5),.02),(.025,.02,.015),seedmat)
  else:
   if stage==last:ell('Lawn',(0,0,.03),(2.25,2,.05),grass)
   for i in range(stage*90):
    x=random.uniform(-2,2);y=random.uniform(-1.8,1.8)
    if (x/2.2)**2+(y/1.95)**2<1:rod('Grass',(x,y,0),(x+.02,y,.06),.012,grass2,n=4)
  return
 if key=='orlaya' and stage==0:
  for i in range(5):ell('Seeds',(random.uniform(-.1,.1),random.uniform(-.1,.1),.015),(.025,.015,.015),seedmat)
  return
 if key in ['yew','boxwood']:
  h=.24+t*.8;rod('Trunk',(0,0,0),(0,0,h*.7),.035,wood)
  count=3+stage*7
  for i in range(count):
   a=i*2.4;z=.15+random.random()*h*.65;r=(.08+t*.24)*math.sqrt(random.random())
   ell('Evergreen',(math.cos(a)*r,math.sin(a)*r,z),(.12+t*.06,.10+t*.08,.13+t*.06),darkleaf if i%2 else hedgehi)
  if key=='boxwood' and stage==last:ell('Clipped crown',(0,0,.5),(.40,.40,.4),darkleaf)
  return
 if key in ['rose','mock','climber']:
  h=(.35+t*1.05) if key!='climber' else (.25+t*2.7)
  for i in range(2+stage):
   x=math.sin(i*2.4)*(.10+t*.35);y=math.cos(i*2.4)*(.08+t*.28);z=h*(.55+.45*(i+1)/(stage+2))
   rod('Branch',(0,0,0),(x,y,z),.022,wood,r2=.009)
   for j in range(2+stage):
    a=j*2.4;ell('Leaves',(x+.10*math.cos(a),y+.10*math.sin(a),z*(.4+.6*(j+1)/(stage+2))),(.07+t*.05,.04,.13),leaflight)
   if stage==last-1:ell('Bud',(x,y,z),(.045,.045,.07),colors[key])
   if stage==last:
    if key=='mock':daisy('Blossom',(x,y,z),.12,white,4)
    else:rose((x,y,z),.12)
  return
 if key=='orlaya' and stage==1:
  rod('Seedling stem',(0,0,0),(0,0,.13),.01,stemmat)
  for side in [-1,1]:ell('Cotyledon',(side*.055,0,.14),(.03,.018,.065),leaflight,axis=(side,0,.25))
  return
 h=.12+t*plant['height'];count=2+stage
 if key=='foxglove' and stage<2:h=.12+.07*stage
 for i in range(count):
  a=i*2.4;x=.13*math.cos(a);y=.13*math.sin(a)
  rod('Stem',(x,y,0),(x,y,h),.012,stemmat)
  for j in range(2+stage):
   z=.03+h*.6*j/(stage+1);direction=(math.cos(a+j),math.sin(a+j),.4)
   leafshape=(.09+t*.04,.025,.10+t*.04) if key=='alchemilla' else (.05+t*.03,.025,.09+t*.05)
   ell('Leaves',(x+direction[0]*.07,y+direction[1]*.07,z),leafshape,leaflight,axis=direction)
  if stage==last-1:ell('Bud',(x,y,h),(.04,.04,.065),colors[key])
  if stage==last or (key=='foxglove' and stage==last-1):
   if plant['kind']=='spike':
    for j in range(7 if stage==last else 3):
     for k in range(3):
      a=k*math.tau/3+j*.5;ell('Flower',(x+.05*math.cos(a),y+.05*math.sin(a),h*.55+j*h*.055),(.06,.055,.06),colors[key])
   else:daisy('Flower',(x,y,h),.09,colors[key],5)
