"""Choose seven sleep ranks and run the local Blender PoC."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import re
import shutil
import subprocess
from threading import Lock
from urllib.parse import parse_qs, unquote, urlsplit
from uuid import uuid4
from zoneinfo import ZoneInfo

import growth_web

from build_report import (ASSET_STYLE, DEFAULT_RANKS, HISTORY_MARKER, RANKS, REPORT, TOOL,
                          build_report, generation_page, rank_form)


PORT = 8765
REPORTS = TOOL / "generated" / "reports"
JOB_PATH = re.compile(r"/jobs/([a-f0-9]{32})(/status)?")
REPORT_PATH = re.compile(
    r"/reports/([a-f0-9]{32})/(results\.html|report\.css|"
    r"evidence/cartoon/curve/(?:day-0[0-7]\.webp|scene\.json))"
)


def report_title(created):
    return created.astimezone(ZoneInfo("Asia/Tokyo")).strftime("生成結果_%Y%m%d %H:%M")


def report_history():
    history = []
    for entry in REPORTS.glob("*/results.html"):
        job_id = entry.parent.name
        if not re.fullmatch(r"[a-f0-9]{32}", job_id):
            continue
        timestamp = entry.parent / "created-at"
        try:
            created = (datetime.fromisoformat(timestamp.read_text(encoding="utf-8")) if timestamp.is_file()
                       else datetime.fromtimestamp(entry.stat().st_mtime, tz=ZoneInfo("Asia/Tokyo")))
        except (OSError, ValueError):
            continue
        history.append((created, job_id))
    return sorted(history, reverse=True)


def history_links(history, current):
    if not history:
        return ""
    links = []
    for created, job_id in history:
        href = f"/reports/{job_id}/results.html"
        active = ' aria-current="page"' if href == current else ""
        links.append(f'<a class="history-link" href="{href}"{active}>{escape(report_title(created))}</a>')
    return f'<div class="report-history">{"".join(links)}</div>'


def form(selected=DEFAULT_RANKS, notice=""):
    return generation_page(f"""{notice}{rank_form(selected)}
<p>土の地面と枝分かれする曲線の石畳を土台に、ルールベースで0〜7日目の庭を生成します。未記録日は配置上Cとして扱います。</p>""")


def status_page(job_id, job):
    return generation_page(f"""{rank_form(job["ranks"], disabled=True)}
<p id="status" role="status">{escape(job["message"])}</p>
<p><a href="/jobs/{job_id}">進捗を更新</a></p>
<script>
const progress = document.querySelector('#status');
async function poll() {{
  try {{
    const response = await fetch('/jobs/{job_id}/status', {{cache: 'no-store'}});
    if (!response.ok) throw new Error();
    const job = await response.json();
    if (job.result) {{ location.replace(job.result); return; }}
    progress.textContent = job.message;
    if (job.failed) {{ location.reload(); return; }}
  }} catch {{
    progress.textContent = '進捗を取得できませんでした。再接続します。';
  }}
  setTimeout(poll, 1500);
}}
setTimeout(poll, 1000);
</script>""")


class GardenServer(ThreadingHTTPServer):
    def __init__(self, blender):
        super().__init__(("127.0.0.1", PORT), Handler)
        self.blender = blender
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.lock = Lock()
        self.active = None
        self.jobs = {}

    def start_job(self, ranks):
        with self.lock:
            if self.active:
                return self.active, False
            job_id = uuid4().hex
            self.active = job_id
            self.jobs[job_id] = {"ranks": ranks, "message": "Blenderを起動しています。"}
        self.worker.submit(self.render, job_id, ranks)
        return job_id, True

    def update_job(self, job_id, **updates):
        with self.lock:
            self.jobs[job_id].update(updates)

    def job(self, job_id):
        with self.lock:
            return self.jobs.get(job_id, {}).copy()

    def render(self, job_id, ranks):
        output = REPORTS / job_id
        try:
            output.mkdir(parents=True)
            run = None
            command = [self.blender, "-b", "-t", "4", "--python-exit-code", "1",
                       "--python", str(TOOL / "render.py"), "--", ASSET_STYLE, "--ranks", *ranks]
            with (output / "blender.log").open("w", encoding="utf-8") as log:
                with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, encoding="utf-8", errors="replace") as process:
                    for line in process.stdout:
                        log.write(line)
                        if line.startswith("OUTPUT "):
                            run = Path(line.removeprefix("OUTPUT ").strip())
                            self.update_job(job_id, message="0日目の庭を描画しています。")
                        day = re.fullmatch(r"DAY ([1-7]): .*", line.rstrip())
                        if day:
                            self.update_job(job_id, message=f'{day[1]} / 7 日目まで描画しました。')
                    if process.wait() or run is None:
                        raise RuntimeError(f"Blender failed. See {output / 'blender.log'}")
            self.update_job(job_id, message="実施結果を作成しています。")
            created = datetime.now(ZoneInfo("Asia/Tokyo"))
            (output / "created-at").write_text(created.isoformat(), encoding="utf-8")
            build_report(run, output, report_title(created))
            self.update_job(job_id, result=f"/reports/{job_id}/results.html")
        except Exception as error:
            print(f"Generation {job_id}: {error}", flush=True)
            self.update_job(job_id, failed=True, message="生成に失敗しました。詳しくは起動したターミナルを確認してください。")
        finally:
            with self.lock:
                self.active = None


class Handler(BaseHTTPRequestHandler):
    def respond(self, data, status=200, kind="text/html; charset=utf-8"):
        if HISTORY_MARKER in data:
            data = data.replace(HISTORY_MARKER, history_links(report_history(), urlsplit(self.path).path))
        body = data.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def redirect(self, url):
        self.send_response(303)
        self.send_header("Location", url)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def file(self, path):
        if not path.is_file():
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(path.stat().st_size))
        self.end_headers()
        with path.open("rb") as file:
            shutil.copyfileobj(file, self.wfile)

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        if growth_web.handle_get(self, path):
            return
        if path == "/generate":
            self.respond(form())
        elif match := JOB_PATH.fullmatch(path):
            job_id, status = match.groups()
            job = self.server.job(job_id)
            result = f"/reports/{job_id}/results.html"
            if not job and (REPORTS / job_id / "results.html").is_file():
                job = {"result": result}
            if not job:
                self.send_error(404)
            elif status:
                self.respond(json.dumps(job), kind="application/json; charset=utf-8")
            elif job.get("result"):
                self.redirect(result)
            elif job.get("failed"):
                self.respond(form(job["ranks"], f'<p role="alert">{escape(job["message"])}</p>'))
            else:
                self.respond(status_page(job_id, job))
        elif match := REPORT_PATH.fullmatch(path):
            file = REPORTS / match[1] / match[2]
            if match[2] == "results.html" and file.is_file():
                html = file.read_text(encoding="utf-8")
                if HISTORY_MARKER not in html:
                    created = datetime.fromtimestamp(file.stat().st_mtime, tz=ZoneInfo("Asia/Tokyo"))
                    start = html.index('<section id="results">')
                    end = html.index("</main>", start)
                    html = generation_page(html[start:end], title=report_title(created))
                self.respond(html)
            else:
                self.file(file)
        elif path in ("/", "/index.html"):
            self.respond((REPORT / "index.html").read_text(encoding="utf-8"))
        elif path == "/report.css":
            self.file(REPORT / "report.css")
        elif path == "/tools/garden_poc/README.md":
            self.file(TOOL / "README.md")
        elif path == "/画像生成設計.md":
            self.file(REPORT.parent / "画像生成設計.md")
        else:
            self.send_error(404)

    def do_POST(self):
        if growth_web.handle_post(self):
            return
        if self.path != "/generate":
            self.send_error(404)
            return
        if self.headers.get("Origin") not in (f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"):
            self.send_error(403)
            return
        length = self.headers.get("Content-Length", "")
        if not length.isascii() or not length.isdecimal() or len(length) > 4 or not 0 < int(length) <= 1024:
            self.send_error(400)
            return
        try:
            fields = parse_qs(self.rfile.read(int(length)).decode("ascii"),
                              keep_blank_values=True, max_num_fields=7)
        except (ValueError, UnicodeError):
            fields = {}
        selections = [fields.get(f"day{day}", []) for day in range(1, 8)]
        if any(len(values) != 1 or values[0] not in RANKS for values in selections):
            self.respond(form(notice='<p role="alert">1〜7日目それぞれのランクを選んでください。</p>'), 400)
            return
        ranks = tuple(values[0] for values in selections)
        job_id, started = self.server.start_job(ranks)
        if started:
            self.redirect(f"/jobs/{job_id}")
        else:
            self.respond(form(ranks, f'<p role="alert">別の生成が進行中です。'
                                     f'<a href="/jobs/{job_id}">進捗を確認</a></p>'), 409)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", help="Blender executable")
    args = parser.parse_args()
    bundled = TOOL / "generated/runtime/blender-4.5.16-linux-x64/blender"
    blender = args.blender or (str(bundled) if bundled.is_file() else shutil.which("blender"))
    with GardenServer(blender) as server:
        print(f"http://127.0.0.1:{PORT}/generate", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.worker.shutdown()


if __name__ == "__main__":
    main()
