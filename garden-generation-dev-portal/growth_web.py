"""Local growth-PoC pages and validated, persistent simulation inputs."""
from datetime import datetime
from html import escape
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore
from urllib.parse import parse_qs
import json
from pathlib import Path
import re
import subprocess
import shutil
from uuid import uuid4
from zoneinfo import ZoneInfo

TOOL = Path(__file__).resolve().parent
PAGES = TOOL / "web"
RESULTS = TOOL / "generated" / "growth-results"
RESULT_PATH = re.compile(r"/growth-results/([a-f0-9]{32})")
THEMES = {"cottage": TOOL / "growth-plants.json", "spring-rose": TOOL / "themes/spring-rose/growth.json"}
THEMES["spring-natural"] = TOOL / "themes/spring-natural/growth.json"
THEMES["early-summer-white"] = TOOL / "themes/white/mature-growth.json"
THEMES["autumn-border"] = TOOL / "themes/autumn-border/growth.json"
THEME_PAGES = {"spring-natural", "spring-rose", "early-summer-white", "autumn-border"}
STATIC = {"seeds.html", "generate.html", "growth.css", "growth-data.js", "growth-engine.js",
          "growth-sprites.js", "growth-ui.js", "site-nav.js"} | {
              f"{theme}.html" for theme in THEME_PAGES
          }


def write_status(directory, **value):
    temporary = directory / 'status.tmp'
    temporary.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')
    temporary.replace(directory / 'status.json')


def render_result(directory, blender):
    try:
        write_status(directory, state='rendering', message='成長状態を計算し、Blenderを起動しています。')
        subprocess.run(['node', str(TOOL / 'simulate_growth.cjs'), str(directory / 'input.json'),
                        str(directory / 'simulation.json')], check=True, timeout=30)
        with (directory / 'blender.log').open('w', encoding='utf-8') as log:
            subprocess.run([blender, '-b', '-t', '6', '--python-exit-code', '1',
                            '--python', str(TOOL / 'render_growth_scene.py'), '--', str(directory)],
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1800)
        if not all((directory / f'day-{day}.png').is_file() for day in range(8)) or not (directory / 'garden.blend').is_file():
            raise RuntimeError('Blender output is incomplete')
        write_status(directory, state='complete', message='0〜7日目のレンダリングが完了しました。')
    except Exception as error:
        print(f'Growth render {directory.name}: {error}', flush=True)
        write_status(directory, state='failed', message='レンダリングに失敗しました。生成を試すページから再実行してください。')


def handle_get(handler, path):
    if path == "/generate":
        handler.file(PAGES / "generate.html")
    elif path.startswith("/themes/") and path.removeprefix("/themes/") in THEME_PAGES:
        handler.redirect("/" + path.removeprefix("/themes/") + ".html")
    elif path == "/theme-data.js":
        data = {key: json.loads(file.read_text(encoding="utf-8")) for key, file in THEMES.items()}
        handler.respond("globalThis.GardenThemes = " + json.dumps(data, ensure_ascii=False) + ";", kind="application/javascript; charset=utf-8")
    elif path == "/growth-history":
        history = []
        for entry in RESULTS.glob("*/input.json"):
            try:
                item = json.loads(entry.read_text(encoding="utf-8"))
                if item.get("renderMode") != "blender":
                    continue
                history.append({"title": item["title"], "created": item["created"],
                                "url": "/growth-results/" + entry.parent.name})
            except (OSError, ValueError, KeyError):
                continue
        handler.respond(json.dumps(sorted(history, key=lambda item: item["created"], reverse=True)),
                        kind="application/json; charset=utf-8")
    elif match := re.fullmatch(r'/growth-results/([a-f0-9]{32})/(status|simulation\.json|garden\.blend|day-[0-7]\.png)', path):
        directory = RESULTS / match[1]
        if match[2] == 'status':
            file = directory / 'status.json'
            if not file.is_file():
                handler.send_error(404)
            else:
                status = json.loads(file.read_text(encoding='utf-8'))
                future = getattr(handler.server, 'growth_jobs', {}).get(match[1])
                if status['state'] in ('queued', 'rendering') and future is None:
                    status = dict(state='failed', message='サーバーの停止により生成が中断されました。もう一度生成してください。')
                handler.respond(json.dumps(status), kind='application/json; charset=utf-8')
        else:
            handler.file(directory / match[2])
    elif match := RESULT_PATH.fullmatch(path):
        handler.file(RESULTS / match[1] / "results.html")
    elif path.removeprefix("/") in STATIC:
        handler.file(PAGES / path.removeprefix("/"))
    elif path.startswith("/assets/"):
        name = path.removeprefix("/assets/")
        if not re.fullmatch(r"[a-z0-9-]+\.(png|json)|white-garden/[a-z0-9-]+\.(png|blend)", name):
            handler.send_error(404)
        else:
            handler.file(PAGES / "assets" / name)
    else:
        return False
    return True


WHITE_RENDER_SLOT = BoundedSemaphore(1)


def render_mature_white(handler):
    port = handler.server.server_port
    if handler.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
        handler.send_error(403)
        return
    try:
        length = int(handler.headers.get("Content-Length", "0"))
        if not 0 < length <= 64:
            raise ValueError
        fields = parse_qs(handler.rfile.read(length).decode("ascii"), strict_parsing=True)
        values = fields.get("layoutSeed", [])
        if len(values) != 1 or not re.fullmatch(r"[0-9]{1,10}",values[0]):
            raise ValueError
        seed = int(values[0])
        if seed > 0xffffffff:
            raise ValueError
    except (UnicodeError, ValueError):
        handler.send_error(400, "Invalid layout seed")
        return
    filename = f"garden-{seed}.png"
    published = PAGES / "assets/white-garden" / filename
    if published.is_file():
        handler.redirect("/assets/white-garden/" + filename)
        return
    if not handler.server.blender or not shutil.which(handler.server.blender):
        handler.respond("Blender の実行ファイルを確認してください。",503)
        return
    if not WHITE_RENDER_SLOT.acquire(blocking=False):
        handler.respond("別のホワイトガーデンを描画中です。少し待って再度お試しください。",409)
        return
    try:
        with TemporaryDirectory(prefix="white-garden-") as directory:
            subprocess.run([handler.server.blender,"-b","-t","6","--python-exit-code","1","-P",
                            str(TOOL/"render_white_garden_gallery.py"),"--",str(seed),
                            "--output",directory], check=True,timeout=240)
            handler.file(Path(directory)/filename)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"White Garden render failed: {error}",flush=True)
        handler.respond("庭を描画できませんでした。",500)
    finally:
        WHITE_RENDER_SLOT.release()


def handle_post(handler):
    if handler.path == "/white-garden-render":
        render_mature_white(handler)
        return True
    if handler.path != "/growth-results":
        return False
    port = handler.server.server_port
    if handler.headers.get("Origin") not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
        handler.send_error(403)
        return True
    try:
        length = int(handler.headers.get("Content-Length", "0"))
        if not 0 < length <= 4096:
            raise ValueError("Invalid length")
        body = json.loads(handler.rfile.read(length))
        ranks, seed = body["ranks"], body["seed"]
        theme = body.get("theme", "cottage")
        if theme not in THEMES:
            raise ValueError("Invalid theme")
        config = json.loads(THEMES[theme].read_text(encoding="utf-8"))
        if body.get("version") != config["version"]:
            raise ValueError("Invalid theme or version")
        if not isinstance(ranks, list) or len(ranks) != 7:
            raise ValueError("Invalid ranks")
        if any(not isinstance(rank, str) or rank not in ("gussuri", "suyasuya", "missing") for rank in ranks):
            raise ValueError("Invalid rank")
        layout_seed = body.get("layoutSeed", 0)
        if type(layout_seed) is not int or not 0 <= layout_seed <= 4294967295:
            raise ValueError("Invalid layout seed")
        if type(seed) is not int or not 0 <= seed <= 4294967295:
            raise ValueError("Invalid seed")
    except (ValueError, KeyError, TypeError, UnicodeError):
        handler.send_error(400)
        return True
    blender = handler.server.blender
    if not blender or not shutil.which(blender):
        handler.respond(json.dumps({'error': 'Blenderが見つかりません。サーバーの --blender 設定を確認してください。'}), 503, 'application/json; charset=utf-8')
        return True
    try:
        if theme == "cottage":
            from procedural_cottage import prepare
            config = prepare(config, layout_seed, seed)
        elif theme == "early-summer-white":
            from white_garden_layout import prepare_growth
            config = prepare_growth(config, layout_seed)
        elif theme == "autumn-border":
            from autumn_border_layout import prepare_growth
            config = prepare_growth(config, layout_seed)
        elif theme == "spring-natural":
            from spring_natural_layout import prepare_growth
            config = prepare_growth(config, layout_seed)
        elif theme == "spring-rose":
            from rose_layout import layout
            ground = layout(layout_seed)
            config["layout"] = ground.pop("plants")
            for plant in config["layout"]:
                plant["species"] = plant.pop("asset")
            config["groundPlan"] = ground
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f'{theme} plan generation failed: {error}', flush=True)
        handler.respond(json.dumps({'error': '庭の配置を生成できませんでした。配置シードを変えて再度お試しください。'}), 500, 'application/json; charset=utf-8')
        return True
    created = datetime.now(ZoneInfo("Asia/Tokyo"))
    title = "生成結果_" + config["theme"] + "_" + created.strftime("%Y%m%d %H:%M")
    record = {"layoutSeed": layout_seed, "theme": theme, "ranks": ranks, "seed": seed, "version": config["version"],
              "renderMode": "blender", "created": created.isoformat(), "title": title,
              "config": config}
    identifier = uuid4().hex
    directory = RESULTS / identifier
    try:
        directory.mkdir(parents=True)
        payload = json.dumps(record, ensure_ascii=False).replace("<", "\u003c")
        template = (TOOL / "growth_result_template.html").read_text(encoding="utf-8")
        page = template.replace("__TITLE__", escape(title)).replace("__INPUT__", payload)
        (directory / "results.html").write_text(page, encoding="utf-8")
        write_status(directory, state='queued', message='レンダリングの順番を待っています。')
        # Publish the history entry only after the result page is complete.
        (directory / "input.json").write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    except OSError:
        handler.send_error(500)
        return True
    if not hasattr(handler.server, 'growth_jobs'):
        handler.server.growth_jobs = {}
    handler.server.growth_jobs[identifier] = handler.server.worker.submit(render_result, directory, blender)
    handler.respond(json.dumps({"url": "/growth-results/" + identifier}), status=202,
                    kind="application/json; charset=utf-8")
    return True
