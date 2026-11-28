"""Build the seed comparison sheet from finished Blender PNGs."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

assets=Path(__file__).resolve().parent / 'web' / 'assets'
cell=300
paper='#f7f7f0'
sheet=Image.new('RGB',(5*cell,2*cell),paper)
try:
    font=ImageFont.truetype('DejaVuSans.ttf',19)
except OSError:
    font=ImageFont.load_default()
seeds=json.loads(Path(__file__).with_name('gallery-seeds.json').read_text())
for index,seed in enumerate(seeds):
    with Image.open(assets/f'cottage-procedural-{seed}.png') as image:
        preview=image.convert('RGBA').resize((cell,cell),Image.Resampling.LANCZOS)
    tile=Image.new('RGB',(cell,cell),paper)
    tile.paste(preview,mask=preview.getchannel('A'))
    draw=ImageDraw.Draw(tile)
    draw.rounded_rectangle((8,8,20+int(draw.textlength(str(seed),font=font)),38),radius=5,fill='#f6f4eb')
    draw.text((14,22),str(seed),fill='#34543d',font=font,anchor='lm')
    sheet.paste(tile,((index%5)*cell,(index//5)*cell))
sheet.save(assets/'cottage-procedural-overview.png')
