from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
root=Path(__file__).resolve().parent
plants=[(p['id'],p['name']) for p in json.loads((root.parent.parent/'growth-plants.json').read_text())['plants']]
hard=list(zip('base edge wall brick flags gravel arbor bench pavilion shed well bath pots'.split(),'土台・土層・植栽土 石灰岩の縁石 笠石付きの石壁 レンガ敷き 石敷き 砂利敷き アーチと格子 木製ベンチ あずまや 園芸小屋 井戸 石の水盤 テラコッタ鉢・鉢土'.split()))
font=lambda n:ImageFont.truetype('/usr/share/fonts/opentype/ipaexfont-gothic/ipaexg.ttf',n)
for name,title,items in [('plants-1','植物　1 / 2',plants[:12]),('plants-2','植物　2 / 2',plants[12:]),('hardscape','構造物・舗装・小物',hard)]:
 w,h=286,255
 sheet=Image.new('RGB',(4*w+36,92+((len(items)+3)//4)*h),(247,247,240));draw=ImageDraw.Draw(sheet)
 draw.text((22,12),'初夏のコテージガーデン',font=font(16),fill='#516553');draw.text((20,38),title,font=font(28),fill='#213829')
 for i,(key,label) in enumerate(items):
    x=18+(i%4)*w;y=84+(i//4)*h
    im=Image.open(root/(key+'.png')).convert('RGBA')
    assert im.getbbox() and im.getbbox()[0]>0 and im.getbbox()[2]<360
    im.thumbnail((220,220),Image.Resampling.LANCZOS)
    sheet.paste(im,(x+(w-im.width)//2,y),im)
    draw.text((x+w/2,y+217),label,anchor='mt',font=font(18),fill='#213829')
 sheet.save(root/(name+'-review.jpg'),quality=94)
