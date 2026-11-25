"""Stage the user-authorized Fab downloads for the local garden prototype."""

import argparse
import json
from pathlib import Path, PurePosixPath
import re
import shutil
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
# Same order as the realistic catalog. Prefixes are the marketplace filenames.
PREFIXES = (
    "urban_european_park_fountain_stone_medium", "urban_european_park_bench_stone_medium_02",
    "urban_european_park_vase_stone_large_01", "historic_medieval_churchruin_gate_metal_fence_01",
    "old_stone_well", "bay_laurel", "elderberry", "bush_europeanspindle_set_01", "boxwood",
    "rose_hip", "field_poppy", "chamomile", "lily_of_the_valley", "rush_daffodil", "periwinkle",
    "spotted_laurel", "red_fountain_grass", "lady_fern", "sage", "oregano", "english_ivy",
    "leafy_dandelions", "wild_grass", "wood_sorrel", "clover_varieties",
)


def stage_archive(archive, destination):
    with ZipFile(archive) as bundle:
        entries = bundle.infolist()
        source = next(entry for entry in entries if entry.filename.endswith("_nonUE.gltf"))
        data = json.loads(bundle.read(source))
        scene = data["scenes"][data.get("scene", 0)]
        choices = [
            index for index in scene["nodes"]
            if "mesh" in data["nodes"][index]
            and not re.search(r"_LOD[1-9]\d*", data["nodes"][index].get("name", ""))
        ]
        if not choices:
            raise ValueError(f"No base mesh in {archive.name}")
        scene["nodes"] = choices[:1]
        for entry in entries:
            relative = PurePosixPath(entry.filename)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"Unsafe archive entry in {archive.name}")
            if entry.is_dir() or relative.suffix.lower() not in (".jpg", ".jpeg", ".png", ".bin"):
                continue
            target = destination.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(entry) as source_file, target.open("wb") as output:
                shutil.copyfileobj(source_file, output)
        target = destination.joinpath(*PurePosixPath(source.filename).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("downloads", type=Path)
    args = parser.parse_args()
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["realistic"]
    prepared = 0
    for asset, prefix in zip(catalog, PREFIXES, strict=True):
        folder = ROOT / "generated" / "assets" / "realistic" / asset["id"]
        files = sorted(args.downloads.glob(f"{prefix}_*_low.*"))
        files = [file for file in files if file.suffix == ".glb" or file.name.endswith("_ue_low.zip")]
        if not files:
            print(f"Missing: {asset['name']} · {asset['source']}")
            continue
        archive = files[0]
        folder.mkdir(parents=True, exist_ok=True)
        if archive.suffix == ".glb":
            with archive.open("rb") as stream:
                if stream.read(4) != b"glTF":
                    raise ValueError(f"Invalid GLB: {archive.name}")
            shutil.copyfile(archive, folder / "model.glb")
        else:
            stage_archive(archive, folder)
        prepared += 1
    print(f"Prepared {prepared}/{len(catalog)} Megascans assets.")
    if prepared != len(catalog):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
