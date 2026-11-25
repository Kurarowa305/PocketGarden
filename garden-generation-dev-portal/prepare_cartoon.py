import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
DEST = ROOT / "generated" / "assets" / "cartoon"


def download(asset):
    slug = asset["id"]
    folder = DEST / slug
    target = folder / "model.glb"
    if target.is_file():
        with target.open("rb") as stream:
            if stream.read(4) == b"glTF":
                return
    url = asset.get("download", f"https://grab3d.com/dl/{slug}/{slug}.glb")
    if url is None:
        if not any(file.suffix.lower() in {".glb", ".gltf", ".fbx", ".blend"} for file in folder.rglob("*")):
            return f'{asset["label"]}: {asset["source"]} → {folder}'
        return None
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=40) as response:
        data = response.read()
    if data[:4] != b"glTF" or len(data) != int.from_bytes(data[8:12], "little"):
        raise ValueError(f"Invalid GLB: {url}")
    folder.mkdir(parents=True, exist_ok=True)
    pending = target.with_suffix(".part")
    pending.write_bytes(data)
    pending.replace(target)


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=8) as pool:
        missing = [result for result in pool.map(download, CATALOG["cartoon"]) if result]
    if missing:
        raise SystemExit("Place these manually downloaded models in their asset folders:\n" + "\n".join(missing))
    print(f"Ready: {len(CATALOG['cartoon'])} models in {DEST}")
