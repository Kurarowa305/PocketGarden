"""Rebuild the static PoC report from one Blender run."""

import argparse
from collections import Counter
from html import escape
import json
import math
from pathlib import Path
import shutil
from statistics import median

from PIL import Image


TOOL = Path(__file__).resolve().parent
REPORT = TOOL.parents[1] / "docs" / "garden-poc"
ASSET_STYLE = "cartoon"
SUPPLIER_URL = "https://grab3d.com/packs/farming-sim-pack/"
BASE = "曲線の石畳"
RANK = {"landmark": "S - ランドマーク", "missing": "未記録"}
PAGE_TITLE = "生成を試す"
HISTORY_MARKER = "<!-- generation-history -->"
RANKS = ("S", "A", "B", "C", "missing")
DEFAULT_RANKS = ("C", "A", "S", "B", "missing", "S", "A")
STATUS = {"valid": "有効", "boundary": "占有円が土台外", "path": "道に干渉", "overlap": "既存要素に干渉"}


def rank(value):
    return RANK.get(value, value)


def table(label, headings, rows):
    header = "".join(f'<th scope="col">{title}</th>' for title in headings)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return (f'<div class="table-wrap" role="region" aria-label="{label}" tabindex="0">'
            f'<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>')


def generation_page(content, css="/report.css", title=PAGE_TITLE):
    active = ' aria-current="page"' if title == PAGE_TITLE else ""
    title = escape(title)
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Slumber Garden ローカルPoC</title><link rel="stylesheet" href="{css}"></head>
<body><a class="skip" href="#main">本文へ移動</a>
<header class="top"><div class="top-inner"><a class="brand" href="/">Slumber Garden <span>ローカルPoC</span></a>
<nav class="site-nav" aria-label="資料のページ"><a href="/index.html">3Dシーン生成の流れ</a>
<a href="/generate"{active}>{PAGE_TITLE}</a>{HISTORY_MARKER}</nav>
</div></header><main class="wrap" id="main"><h1>{title}</h1>{content}</main></body></html>"""


def rank_form(selected=DEFAULT_RANKS, disabled=False):
    controls = " disabled" if disabled else ""
    fields = []
    for day, value in enumerate(selected, 1):
        options = "".join(
            f'<option value="{key}"{" selected" if key == value else ""}>{rank(key)}</option>'
            for key in RANKS
        )
        fields.append(f'<label>{day}日目<select name="day{day}" required{controls}>{options}</select></label>')
    return (f'<form method="post" action="/generate"><div class="rank-fields">{"".join(fields)}</div>'
            f'<button class="poc-generate" type="submit"{controls}>生成</button></form>')


def image(style, base, n, caption):
    url = f"evidence/{style}/{base}/day-{n:02}.webp"
    alt = f"{BASE}の{n}日目の庭"
    return (f'<figure class="render"><a class="image-link" href="{url}" aria-label="{alt}の原寸画像">'
            f'<img src="{url}" width="640" height="640" loading="lazy" alt="{alt}"></a>'
            f'<figcaption>{caption}</figcaption></figure>')


def map_svg(state, previous, day, nearest_asset):
    trace = day["trace"]
    half = state["side_m"] / 2
    paths = state["paths"] if "paths" in state else [state["path"]]
    road = "".join(
        f'<polyline class="map-path" points="{" ".join(f"{x},{-y}" for x, y in path)}" '
        f'stroke-width="{2*state["path_half_width"]}"/>'
        for path in paths
    )
    board = f'<rect class="map-board" x="{-half}" y="{-half}" width="{half*2}" height="{half*2}"/>{road}'
    previous_objects = []
    for asset in previous:
        kind = "prior nearest-asset" if asset is nearest_asset else "prior"
        previous_objects.append(f'<circle class="{kind}" cx="{asset["x"]:.4f}" cy="{-asset["y"]:.4f}" r="{asset["radius"]:.4f}"/>')
    marks = [
        f'<circle class="point {point["status"]}" cx="{point["x"]:.4f}" cy="{-point["y"]:.4f}" r=".047"/>'
        for point in trace["placement_sites"]
    ]
    selected = trace["selected_placement"]
    x, y, yaw = selected["x"], -selected["y"], selected["yaw"]
    tx, ty = x + 0.55 * math.cos(yaw), y - 0.55 * math.sin(yaw)
    marks.append(f'<circle class="chosen-footprint" cx="{x:.4f}" cy="{y:.4f}" r="{day["added"]["radius"]:.4f}"/>'
                 f'<line class="heading-line" x1="{x:.4f}" y1="{y:.4f}" x2="{tx:.4f}" y2="{ty:.4f}"/>'
                 f'<circle class="chosen" cx="{x:.4f}" cy="{y:.4f}" r=".10"/>')
    return (f'<svg class="site-map" viewBox="{-half-.04:.2f} {-half-.04:.2f} {2*half+.08:.2f} {2*half+.08:.2f}" '
            'role="img" aria-label="全候補点の判定と採用位置の平面図">'
            f'<title>全候補点の判定と採用位置</title>{board}{"".join(previous_objects)}{"".join(marks)}</svg>')


def placement_decision(state, previous, day, labels):
    trace = day["trace"]
    selected = trace["selected_placement"]
    counts = Counter(p["status"] for p in trace["placement_sites"])
    legend = "".join(f'<li><span class="dot {key}"></span>{label} <b>{counts[key]}</b></li>'
                     for key, label in STATUS.items())
    nearest_asset = None
    if selected["mode"] == "asset_contact":
        nearest_asset = min(previous, key=lambda asset:
            math.hypot(selected["x"] - asset["x"], selected["y"] - asset["y"]) - asset["radius"])
        name = escape(labels.get(nearest_asset["id"], nearest_asset["name"]))
        existing_gap = f'最寄りの{name}との間隔 {selected["nearest_gap"]*100:.3f} cm。'
        legend += '<li><span class="dot nearest-asset"></span>採用点に最も近い既存要素</li>'
    else:
        existing_gap = ""
    if "road_gap" in selected:
        road_gap = f'道の除外帯の縁との間隔 {selected["road_gap"]*100:.3f} cm。'
        explanation = (f'<p>{road_gap} {existing_gap}'
                       f'間隔の合計 {selected["score"]*100:.3f} cm。目標は0 cm。</p>')
    elif existing_gap:
        explanation = f'<p>{existing_gap} 補助スコア {selected["tiebreak_score"]:.3f}。</p>'
    else:
        explanation = f'<p>道との間隔と中央からの距離を評価。スコア {selected["score"]:.3f}。</p>'
    return (f'<p><strong>{trace["sites_generated"]}点 → 有効 {counts["valid"]}点 → 採用1点</strong>。'
            f'採用座標 ({selected["x"]:.2f}, {selected["y"]:.2f}) m、向き {math.degrees(selected["yaw"]):.0f}°。</p>'
            f'{explanation}<div class="map-pair">{map_svg(state, previous, day, nearest_asset)}<div>'
            f'<ul class="map-legend">{legend}<li><span class="dot chosen"></span>採用点とその占有範囲</li>'
            '<li><span class="dot prior"></span>既存要素の占有範囲</li><li><span class="dot road"></span>道の除外帯</li></ul>'
            '<p class="fine">上が +Y、右が +X。複数の条件に触れる点は、土台外 → 道 → 既存要素の順に最初の理由を表示。</p></div></div>')


def addition_steps(state, previous, attempt, labels, prefix):
    trace = attempt["trace"]
    added = attempt["added"]
    chosen_order = trace.get("asset_choice_order", [])
    chosen_rank = {asset_id: i for i, asset_id in enumerate(chosen_order, 1)}
    rows = []
    for candidate in trace["assets_checked"]:
        candidate_id = candidate["id"]
        position = chosen_rank.get(candidate_id)
        decision = f"候補 {position}" if position else "除外"
        if added and candidate_id == added["id"]:
            decision = "<strong>候補1を採用</strong>"
        rows.append([rank(candidate["rank"]), escape(labels.get(candidate_id, candidate["name"])),
                     str(candidate["valid_sites"]), str(candidate["previous_uses"]), decision])
    pool = " → ".join(rank(value) for value in attempt["ranks_checked"])
    if added:
        candidate = next(asset for asset in trace["assets_checked"] if asset["id"] == added["id"])
        n_tied = sum(c["id"] in chosen_rank and c["previous_uses"] == candidate["previous_uses"]
                     for c in trace["assets_checked"])
        reason = f'使用回数が最少の{candidate["previous_uses"]}回。'
        if n_tied > 1:
            reason += f"同数の{n_tied}種のうち、カタログ順で最初。"
        if added["instance_count"] > 1:
            reason += f'元モデル{added["instance_count"]}点を群生させ、ひとまとまりで配置。'
        choice = f'<p><strong>{escape(labels.get(added["id"], added["name"]))}</strong>。{reason}</p>'
        placement = placement_decision(state, previous, attempt, labels)
    else:
        reason = "配置できる別の花がなく、ここまでの配置を引き継いだ。" if prefix else "有効な候補がなく、前日の庭を引き継いだ。"
        choice = f"<p>{reason}</p>"
        placement = "<p>配置するアセットがないため、この工程はスキップ。</p>"
    return [
        (f"{prefix}置けるアセットを絞る",
         f"<p>探索区分 {pool}。有効な点が1件以上あるアセットが候補になる。</p>"
         + table("アセット候補", ["区分", "アセット", "有効な点", "使用回数", "判定"], rows)),
        (f"{prefix}アセットを選ぶ", choice),
        (f"{prefix}配置を決める", placement),
    ]


def transition(style, base, state, day, labels):
    n = day["day"]
    previous = list(state["days"][n - 2]["placed"]) if n > 1 else []
    attempts = day.get("placements", [day])
    names = [labels.get(a["id"], a["name"]) for a in (attempt["added"] for attempt in attempts) if a]
    selected = "・".join(names) or "追加なし"
    stages = [(f"{n-1}日目の画像", image(style, base, n-1, "判定に使った庭の状態"))]
    for i, attempt in enumerate(attempts, 1):
        prefix = f"{i}種目 · " if len(attempts) > 1 else ""
        stages.extend(addition_steps(state, previous, attempt, labels, prefix))
        if attempt["added"]:
            previous.append(attempt["added"])
    stages.append((f"{n}日目の画像", image(style, base, n, f"{escape(selected)}を反映した庭" if names else "引き継いだ庭")))
    steps = "".join(f'<li><h4>{title}</h4>{content}</li>' for title, content in stages)
    opened = " open" if n == 1 else ""
    return (f'<details class="day-trace" id="{base}-day-{n}"{opened}>'
            f'<summary><span><b>{n-1}日目 → {n}日目</b><small>睡眠評価 {rank(day["evaluation"])}</small></span>'
            f'<span class="summary-asset">{escape(selected)}</span></summary>'
            f'<ol class="transition-flow">{steps}</ol></details>')


def result_page(style, state, catalog, output, title):
    labels = {asset["id"]: asset["label"] for asset in catalog}
    base, days = state["base"], state["days"]
    images = "".join(image(style, base, n, f"{n}日目") for n in range(len(days) + 1))
    transitions = "".join(transition(style, base, state, day, labels) for day in days)
    rows = []
    total_instances = 0
    gaps_cm = []
    used_ids = set()
    for day in days:
        attempts = day.get("placements", [day])
        additions = [attempt["added"] for attempt in attempts if attempt["added"]]
        used_ids.update(asset["id"] for asset in additions)
        instances = sum(asset["instance_count"] for asset in additions)
        total_instances += instances
        ranks = "・".join(dict.fromkeys(rank(asset["rank"]) for asset in additions))
        names = "・".join(escape(labels.get(asset["id"], asset["name"])) for asset in additions)
        rows.append([str(day["day"]), rank(day["evaluation"]), ranks or "—",
                     names or "—", str(instances) if additions else "—", f'{day["render_seconds"]:.2f} 秒'])
        gaps_cm.extend(attempt["trace"]["selected_placement"]["nearest_gap"] * 100
                       for attempt in attempts if attempt["added"]
                       and attempt["trace"]["selected_placement"]["mode"] == "asset_contact")
    elapsed = sum(day["render_seconds"] for day in days)
    rows.append(["合計", "—", "—", "1〜7日目", str(total_instances), f"{elapsed:.2f} 秒"])
    daily_table = table(f"{BASE}の日別の配置", ["日", "評価", "採用区分", "追加アセット", "構成モデル数", "描画・保存"], rows)
    spacing = (f'<li>既存要素への近接を優先した{len(gaps_cm)}件で、'
               f'最寄りの既存要素との占有円の間隔の中央値は{median(gaps_cm):.1f} cm。</li>' if gaps_cm else "")
    selected = tuple(day["evaluation"] for day in days)
    credits = "".join(
        f'<li><a href="{escape(asset["source"], quote=True)}" target="_blank" rel="noopener noreferrer">'
        f'{escape(asset["name"])}</a> · {escape(asset["credit"])}</li>'
        for asset in catalog if asset["id"] in used_ids and asset.get("credit")
    )
    missing_models = set(state.get("missing_models", ()))
    missing = [asset for asset in catalog if any(entry.endswith(f': {asset["source"]}') for entry in missing_models)]
    flower_count = sum(asset["rank"] == "A" for asset in catalog)
    flower_count -= sum(asset["rank"] == "A" for asset in missing)
    notice = ""
    if missing:
        names = "・".join(escape(asset["label"]) for asset in missing)
        notice = f'<p><strong>暫定結果</strong>　{names}が未取得のため、取得済みの花{flower_count}種で生成しました。</p>'
    ground = "土の地面と" if state.get("ground_surface") == "soil" else ""
    road = "途中で枝分かれする曲線の石畳" if "paths" in state else "曲線の石畳"
    rule = ("道との間隔と最寄りの既存要素との間隔の合計が最小の有効点を採用する。"
            if "paths" in state else "最寄りの既存要素との間隔が最小の有効点を採用する。")
    content = f'''{notice}<p>睡眠評価 {escape(" → ".join(rank(value) for value in selected))}</p>
<section id="results"><h2>1. 0〜7日目の作成結果</h2><div class="results-gallery">{images}</div></section>
<section id="timeline"><h2>2. 日ごとの生成フロー（詳細）</h2>
<p>{ground}{road}を土台にしたルールベースの結果。各日を開くと、前日の画像から当日の画像までの判断を順に確認できる。</p>
{transitions}</section>
<section id="placements"><h2>3. 日別の配置</h2>
<p>処理時間は各日のレンダリングとPNG保存。0日目・Blender起動・アセットの読み込みは合計に含めない。</p>
{daily_table}</section>
<section id="findings"><h2>4. 確認できたこと</h2>
<ul><li>曲線の石畳で7日分の画像を生成した。採用点と前日までの配置は日別フローで確認できる。</li>
<li>単体と{state.get("plant_group_count", 10)}点の群生の両方で、算出した半径に{state["placement_radius_factor"]:.1f}を掛けた占有円を配置の判定と評価に使った。</li>
<li>{rule}</li>{spacing}</ul>
<ul class="refs"><li><a href="evidence/{style}/{base}/scene.json">配置ログ</a></li>
<li><a href="{SUPPLIER_URL}" target="_blank" rel="noopener noreferrer">Grab3Dの配布元</a></li>{credits}</ul>
</section>'''
    pending = output / "results.html.part"
    pending.write_text(generation_page(content, css="report.css", title=title), encoding="utf-8")
    pending.replace(output / "results.html")


def build_report(run, output, title="生成結果"):
    state = json.loads((run / "scene.json").read_text(encoding="utf-8"))
    if (state["style"] != ASSET_STYLE or state["selector"] != "rules" or state["base"] != "curve"
            or state["side_m"] != 8 or state.get("placement_radius_factor") not in (0.5, 0.7) or len(state["days"]) != 7):
        raise ValueError(f"Unexpected run: {run}")
    catalog = json.loads((TOOL / "catalog.json").read_text(encoding="utf-8"))[ASSET_STYLE]
    target = output / "evidence" / ASSET_STYLE / state["base"]
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(run / "scene.json", target / "scene.json")
    for n in range(8):
        with Image.open(run / f"day-{n:02}.png") as source:
            if source.size != (640, 640):
                raise ValueError(f"Unexpected image size for day {n}: {source.size}")
            source.convert("RGB").save(target / f"day-{n:02}.webp", quality=90, method=6)
    shutil.copyfile(REPORT / "report.css", output / "report.css")
    result_page(ASSET_STYLE, state, catalog, output, title)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="The curved rule-based Blender run directory")
    parser.add_argument("output", type=Path, help="The output directory for this report")
    args = parser.parse_args()
    build_report(args.run, args.output)


if __name__ == "__main__":
    main()
