"""Refresh comparison captions from the same saved seeds as the Blender renders."""
import json
import re
from pathlib import Path

from procedural_cottage import prepare

tool = Path(__file__).resolve().parent
page = tool / 'web' / 'index.html'
config = json.loads((tool / 'growth-plants.json').read_text())
names = {p['id']: p['name'] for p in config['plants']}
seeds = json.loads((tool / 'gallery-seeds.json').read_text())
cards = []
for seed in seeds:
    garden = prepare(config, seed, 42)
    plan = garden['groundPlan']
    area = (2 * plan['tileExtent'])**2
    lawn = 100 * plan['lawn']['area'] / area
    paving = 100 * plan['pavedArea'] / area
    title = {'edge':'外縁に開く芝生','loop':'園路に囲まれた芝の島'}[plan['branch']]
    focal = {'well':'井戸','bath':'石の水盤','bench':'木製ベンチ','pavilion':'あずまや','shed':'園芸小屋'}[plan['focal']]
    surface = {'stone':'石敷き','brick':'レンガ','gravel':'砂利'}[plan['paving']]
    present = {u['species'] for u in garden['layout']}
    hedge, = present & {'yew','goldcrest'}
    arch, = present & {'climber','jasmine'}
    flowers = '、'.join(names[k] for k in names if k in present - {hedge,arch,'potted','lawn','boxwood'})
    check = garden['completionCheck']
    img = f'assets/cottage-procedural-{seed}.png'
    cards.append(f'''  <figure class="render" id="plan-{seed}">
    <a class="image-link" href="{img}"><img src="{img}" width="1024" height="1024" alt="配置シード{seed}。{surface}の園路が{focal}へ続く。" loading="lazy"></a>
    <figcaption>
      <strong>配置シード {seed}</strong><br>
      {title} ／ {surface}の園路と{focal}<br>
      芝生 {lawn:.1f}% ／ 舗装 {paving:.1f}% ／ 花壇 {100-lawn-paving:.1f}%
      <p>生け垣は{names[hedge]}、アーチは{names[arch]}。</p>
      <p>花壇の花木と草花　{flowers}</p>
      <p>まとまって植えられる面積　合計 {100*plan["bedCore"]:.1f}% ／ 最大の一区画 {100*plan["mainBedCore"]:.1f}%</p>
      <p>7ステップ目の完成数　{check["days"][-1]["mature"]} / {check["count"]} 単位完成</p>
      <p><a href="generate.html?theme=cottage&amp;layoutSeed={seed}">この配置で7ステップの成長を試す</a></p>
    </figcaption>
  </figure>''')
html, changes = re.subn(
    r'(<div class="results-gallery" id="cottage-gallery">).*?(</div>)',
    lambda match: '\n'.join((match[1], *cards, match[2])),
    page.read_text(),
    flags=re.S,
)
if changes != 1:
    raise ValueError('Expected one gallery in the cottage theme page')
page.write_text(html)
