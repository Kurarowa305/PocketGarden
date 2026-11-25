"""Throwaway Blender PoC for daily garden placement and style comparison."""

import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import random
import sys
import tempfile
from time import perf_counter
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parent
ORDER = ("S", "A", "B", "C")
LIMITS = {"landmark": (2.5, 2.9), "S": (2.2, 2.8), "A": (1.45, 1.4),
          "B": (1.25, 1.1), "C": (0.7, 0.4)}
HALF_SIDE = 4
SINGLE_MODELS = {
    "cherry-blossom-tree", "apple-tree", "oak-tree",
    "flower-planter", "garden-trellis", "ivy-vine",
    "hedge-row", "ae90090d-cafb-4431-a74f-8cded15f93e1",  # Grab3D Hedge Row and Megascans Boxwood
}
PLANT_GROUP_COUNT = 50
PLACEMENT_RADIUS_FACTOR = 0.5
GOLDEN_ANGLE = math.pi * (3 - math.sqrt(5))
PATH_HALF_WIDTH = 0.6
CURVED_PATHS = tuple(
    tuple((x * HALF_SIDE, y * HALF_SIDE) for x, y in route)
    for route in (
        ((-1, -0.28), (-0.9, -0.26), (-0.6, -0.2), (-0.3, -0.07),
         (0, 0.1), (0.3, 0.23), (0.6, 0.28), (1, 0.28)),
        ((0, 0.1), (0.11, -0.025), (0.20, -0.21), (0.25, -0.43),
         (0.36, -0.64), (0.49, -0.82), (0.53, -1)),
    )
)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("style", choices=("cartoon", "realistic"))
    parser.add_argument("--selector", choices=("rules", "decisions"), default="rules")
    parser.add_argument("--base", choices=("curve",), default="curve")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--ranks", nargs=7, choices=(*ORDER, "missing"),
                        default=["C", "A", "S", "B", "missing", "S", "A"])
    parser.add_argument("--size", type=int, default=640)
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--available", action="store_true",
                        help="Run with the available subset, with at least one asset per rank.")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def source_models(args):
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))[args.style]
    assets = ROOT / "generated" / "assets" / args.style
    models, missing = [], []
    for item in catalog:
        files = sorted(
            file for file in (assets / item["id"]).rglob("*")
            if file.suffix.lower() in (".glb", ".gltf", ".fbx", ".blend")
        )
        if len(files) > 1:
            raise ValueError(f"Choose one model in {assets / item['id']}")
        if files:
            models.append((item, files[0]))
        else:
            missing.append(f'{item["label"]}: {item["source"]}')
    expected_ranks = {item["rank"] for item in catalog}
    complete_ranks = {item["rank"] for item, _ in models} == expected_ranks
    if missing and (not args.available or not complete_ranks):
        raise ValueError(f"Missing {len(missing)} assets under {assets}:\n" + "\n".join(missing))
    return models, missing


def import_template(item, path):
    old = set(bpy.data.objects)
    if path.suffix.lower() == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(path))
    elif path.suffix.lower() == ".blend":
        with bpy.data.libraries.load(str(path), link=False) as (source, target):
            target.objects = source.objects
        for obj in target.objects:
            if obj:
                bpy.context.scene.collection.objects.link(obj)
    else:
        bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    objects = set(bpy.data.objects) - old
    meshes = [obj for obj in objects if obj.type == "MESH"]
    corners = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
    if not corners:
        raise ValueError(f"No mesh found in {path}")
    minima = [min(point[i] for point in corners) for i in range(3)]
    maxima = [max(point[i] for point in corners) for i in range(3)]
    anchor = [(minima[i] + maxima[i]) / 2 for i in range(2)] + [minima[2]]
    width = max(maxima[i] - minima[i] for i in range(2))
    height = maxima[2] - minima[2]
    target_width, target_height = LIMITS[item["rank"]]
    scale = min(1.0, target_width / max(width, 0.001), target_height / max(height, 0.001))
    radius = max(math.hypot(point.x - anchor[0], point.y - anchor[1]) for point in corners) * scale
    template = bpy.data.collections.new(item["id"])
    for obj in objects:
        if obj.type not in ("MESH", "EMPTY", "ARMATURE"):
            continue
        for collection in list(obj.users_collection):
            collection.objects.unlink(obj)
        template.objects.link(obj)
    for obj in objects:
        if obj.type not in ("MESH", "EMPTY", "ARMATURE"):
            bpy.data.objects.remove(obj, do_unlink=True)
    return {**item, "scale": scale, "radius": radius, "anchor": anchor,
            "template": template, "instance_count": 1}


def group_plants(asset):
    """Use one footprint for the whole group and allow leaves to overlap inside it."""
    if asset["rank"] == "landmark" or asset["id"] in SINGLE_MODELS:
        return asset

    cluster = bpy.data.collections.new(f'{asset["name"]} group')
    radius = asset["radius"]
    group_radius = 0
    for index in range(PLANT_GROUP_COUNT):
        angle = index * GOLDEN_ANGLE
        distance = 0.42 * math.sqrt(index)
        x, y = distance * math.cos(angle), distance * math.sin(angle)
        size = 1 - 0.035 * (index % 7)
        member = bpy.data.objects.new(f'{asset["name"]} {index + 1}', None)
        cluster.objects.link(member)
        member.instance_type = "COLLECTION"
        member.instance_collection = asset["template"]
        member.rotation_euler.z = angle
        scale = asset["scale"] * size
        member.scale = (scale,) * 3
        anchor_offset = member.rotation_euler.to_matrix() @ (Vector(asset["anchor"]) * scale)
        member.location = Vector((x * radius, y * radius, 0)) - anchor_offset
        group_radius = max(group_radius, (math.hypot(x, y) + size) * radius)

    return {**asset, "template": cluster, "radius": group_radius, "scale": 1.0,
            "anchor": (0, 0, 0), "instance_count": PLANT_GROUP_COUNT}


def point_on_segment(x, y, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    ratio = ((x - start[0]) * dx + (y - start[1]) * dy) / (dx * dx + dy * dy)
    ratio = max(0, min(1, ratio))
    return start[0] + dx * ratio, start[1] + dy * ratio


def path_distance(x, y, paths):
    return min(math.hypot(x - px, y - py)
               for path in paths
               for px, py in (point_on_segment(x, y, a, b) for a, b in zip(path, path[1:])))


def candidates(asset, placed, sites, paths, trace_points=None):
    radius = asset["radius"]
    valid = []
    for x, y, angle in sites:
        distance = path_distance(x, y, paths)
        clearance = min((math.hypot(x - p["x"], y - p["y"]) - radius - p["radius"]
                         for p in placed), default=None)
        if abs(x) + radius > HALF_SIDE or abs(y) + radius > HALF_SIDE:
            status = "boundary"
        elif distance < PATH_HALF_WIDTH + radius:
            status = "path"
        elif clearance is not None and clearance < 0:
            status = "overlap"
        else:
            status = "valid"
            road_gap = distance - (PATH_HALF_WIDTH + radius)
            score = road_gap + (clearance if clearance is not None else 0)
            valid.append((score, x, y, angle, distance, road_gap, clearance))
        if trace_points is not None:
            trace_points.append({"x": x, "y": y, "status": status})
    return valid


def placement_order(option):
    score, x, y, angle, *_ = option
    return score, math.hypot(x, y), x, y, angle


def shortlist(options):
    selected = []
    for option in sorted(options, key=placement_order):
        _, x, y, *_ = option
        if all(math.hypot(x - previous[1], y - previous[2]) >= 0.75 for previous in selected):
            selected.append(option)
            if len(selected) == 8:
                break
    return selected


def placement_values(option):
    score, x, y, yaw, distance, road_gap, nearest_gap = option
    return {"x": x, "y": y, "yaw": yaw, "path_distance": distance,
            "road_gap": road_gap, "nearest_gap": nearest_gap, "score": score,
            "center_distance": math.hypot(x, y)}


def decide_placement(asset, placed, sites, paths, context, key, trace):
    options = candidates(asset, placed, sites, paths, trace["placement_sites"])
    if not key:
        mode = "asset_contact" if placed else "first_asset"
        return {"mode": mode, **placement_values(min(options, key=placement_order))}, None

    trace["shortlist"] = [
        {"id": f"p{i}", **placement_values(option)} for i, option in enumerate(shortlist(options))
    ]
    labels = {
        point["id"]: f'x={point["x"]:.2f}, y={point["y"]:.2f}, '
                     f'road gap={point["road_gap"]:.3f} m, existing asset gap={point["nearest_gap"]}, '
                     f'yaw={math.degrees(point["yaw"]):.0f} degrees'
        for point in trace["shortlist"]
    }
    slot_id, call = choose(
        labels, "Aim for zero clearance to the road and to the nearest existing asset where present. "
                "The camera looks from the positive X and negative Y side.",
        {**context, "selected_asset": asset["name"]}, key,
    )
    point = next(point for point in trace["shortlist"] if point["id"] == slot_id)
    return {"mode": "decisions", **point}, call


def choose(criteria, instruction, context, key):
    if not key or len(criteria) == 1:
        return next(iter(criteria)), None
    body = {
        "model": "gemini-decision-1",
        "input": json.dumps(context, ensure_ascii=False),
        "questions": {"garden": {"type": "choice", "instructions": instruction, "criteria": criteria}},
    }
    request = Request("https://generativelanguage.googleapis.com/v1beta/decisions",
                      data=json.dumps(body).encode(), method="POST",
                      headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urlopen(request, timeout=45) as response:
            result = json.load(response)
    except HTTPError as error:
        detail = json.load(error).get("error", {})
        raise RuntimeError(f"Decisions API HTTP {error.code}: {detail.get('message', '')}") from None
    answer = result["answers"]["garden"]
    if answer["choice"] not in criteria:
        raise ValueError("Decisions API returned an unknown option.")
    return answer["choice"], {"confidence": answer.get("confidence"), "usage": result.get("usage")}


def pick_for_day(rank, pool, models, placed, sites, paths, key):
    explored, checked_assets = [], []
    counts = Counter(item["id"] for item in placed)
    trace = {"sites_generated": len(sites), "assets_checked": checked_assets,
             "placement_sites": [], "shortlist": [], "selected_placement": None}
    for group in pool:
        explored.append(group)
        feasible = []
        for asset in models:
            if asset["rank"] != group:
                continue
            options = candidates(asset, placed, sites, paths)
            checked_assets.append({
                "id": asset["id"], "name": asset["name"], "rank": group,
                "valid_sites": len(options), "previous_uses": counts[asset["id"]],
                "instance_count": asset["instance_count"],
            })
            if options:
                feasible.append(asset)
        if not feasible:
            continue
        feasible.sort(key=lambda a: counts[a["id"]])
        trace["asset_choice_order"] = [asset["id"] for asset in feasible]
        context = {"evaluation": rank, "placement_rank": group, "paths": paths,
                   "existing": placed, "counts": dict(counts)}
        labels = {f"a{i}": f'{asset["name"]}, {asset["instance_count"]} model instances, radius {asset["radius"]:.2f} m'
                  for i, asset in enumerate(feasible)}
        asset_id, asset_call = choose(labels, "Pick a compatible asset for a layered English garden.", context, key)
        asset = feasible[int(asset_id[1:])]
        point, placement_call = decide_placement(asset, placed, sites, paths, context, key, trace)
        trace["selected_placement"] = point
        slot = (point["x"], point["y"], point["yaw"])
        return asset, slot, explored, [call for call in (asset_call, placement_call) if call], trace
    return None, None, explored, [], trace


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1)
    return mat


def block(name, location, size, mat, bevel, angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = angle
    obj.data.materials.append(mat)
    modifier = obj.modifiers.new("Rounded edges", "BEVEL")
    modifier.width, modifier.segments = bevel, 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def soil_material():
    soil = material("Garden soil", (0.20, 0.115, 0.062))
    nodes, links = soil.node_tree.nodes, soil.node_tree.links
    surface = nodes.get("Principled BSDF")
    surface.inputs["Roughness"].default_value = 0.94

    patches = nodes.new("ShaderNodeTexNoise")
    patches.inputs["Scale"].default_value = 16
    colors = nodes.new("ShaderNodeValToRGB")
    colors.color_ramp.elements[0].color = (0.145, 0.080, 0.042, 1)
    colors.color_ramp.elements[1].color = (0.26, 0.16, 0.091, 1)
    links.new(patches.outputs["Fac"], colors.inputs["Fac"])
    links.new(colors.outputs["Color"], surface.inputs["Base Color"])

    grains = nodes.new("ShaderNodeTexNoise")
    grains.inputs["Scale"].default_value = 160
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.19
    bump.inputs["Distance"].default_value = 0.025
    links.new(grains.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], surface.inputs["Normal"])
    return soil


def build_base(paths, seed):
    foundation = material("Earth", (0.21, 0.14, 0.085))
    stone = [material(f"Stone {i}", (tone, tone * 0.97, tone * 0.88))
             for i, tone in enumerate((0.29, 0.35, 0.40, 0.45, 0.49))]
    floor = material("Backdrop", (0.29, 0.34, 0.32))
    block("Backdrop", (0, 0, -0.64), (200, 200, 0.1), floor, 0)
    block("Earth foundation", (0, 0, -0.31), (2 * HALF_SIDE, 2 * HALF_SIDE, 0.52), foundation, 0.16)
    block("Soil surface", (0, 0, -0.065), (2 * HALF_SIDE, 2 * HALF_SIDE, 0.13), soil_material(), 0.055)
    rng = random.Random(seed)
    main_stones = []
    for route_index, path in enumerate(paths):
        segments = list(zip(path, path[1:]))
        lengths = [math.dist(start, end) for start, end in segments]
        start_margin = 0.32 if route_index == 0 else 0
        end_margin = 0.25 if route_index == 0 else 0.35
        span = sum(lengths) - start_margin - end_margin
        stone_count = round(span / 0.48) + 1
        for row, offset in enumerate((-0.38, 0, 0.38)):
            for index in range(stone_count):
                remaining = start_margin + index * span / (stone_count - 1)
                if row == 1 and 0 < index < stone_count - 1:
                    remaining += 0.08
                for (a, b), length in zip(segments, lengths):
                    if remaining > length:
                        remaining -= length
                        continue
                    dx, dy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
                    x = a[0] + remaining * dx - offset * dy
                    y = a[1] + remaining * dy + offset * dx
                    if route_index == 0:
                        main_stones.append((x, y))
                    # Share paving at the junction instead of stacking two rows of stones.
                    if route_index == 0 or all(math.dist((x, y), pos) >= 0.36 for pos in main_stones):
                        angle = math.atan2(dy, dx) + rng.uniform(-0.055, 0.055)
                        block("Cobblestone", (x, y, 0.025), (0.43, 0.34, 0.1),
                              rng.choice(stone), 0.052, angle)
                    break


def setup_camera(args):
    scene = bpy.context.scene
    bpy.ops.object.camera_add(location=(15, -18, 16))
    scene.camera = bpy.context.object
    scene.camera.rotation_euler = (Vector((0, 0, 0.15)) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.type = "ORTHO"
    scene.camera.data.ortho_scale = 3.6 * HALF_SIDE
    bpy.ops.object.light_add(type="AREA", location=(-5, -7, 15))
    light = bpy.context.object
    light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
    light.data.energy, light.data.shape, light.data.size = 2900, "DISK", 11
    scene.world = bpy.data.worlds.new("Garden sky")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.48, 0.56, 0.71, 1)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.48
    scene.render.engine = "CYCLES"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    return scene


def place(asset, slot):
    x, y, angle = slot
    obj = bpy.data.objects.new(asset["name"], None)
    bpy.context.scene.collection.objects.link(obj)
    obj.instance_type = "COLLECTION"
    obj.instance_collection = asset["template"]
    obj.rotation_euler.z = angle
    obj.scale = (asset["scale"],) * 3
    offset = obj.rotation_euler.to_matrix() @ (Vector(asset["anchor"]) * asset["scale"])
    obj.location = Vector((x, y, 0)) - offset
    return {key: asset[key] for key in ("id", "name", "rank", "scale", "radius", "source", "instance_count")} | {
        "x": x, "y": y, "z": 0.0, "yaw": angle,
    }


def render(scene, output, day):
    scene.render.filepath = str(output / f"day-{day:02}.png")
    bpy.ops.render.render(write_still=True)


def main():
    args = arguments()
    models, missing = source_models(args)
    key = os.environ.get("GEMINI_API_KEY") if args.selector == "decisions" else None
    if args.selector == "decisions" and not key:
        raise ValueError("Set GEMINI_API_KEY for --selector decisions.")
    rng = random.Random(args.seed)
    base, paths = args.base, CURVED_PATHS
    output_root = ROOT / "generated" / "runs"
    output_root.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix=f"{args.style}-{args.selector}-{base}-", dir=output_root))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    templates = [group_plants(import_template(item, path)) for item, path in models]
    for asset in templates:
        # Apply the margin once, after the full footprint is calculated.
        asset["radius"] *= PLACEMENT_RADIUS_FACTOR
    build_base(paths, args.seed)
    scene = setup_camera(args)
    placed, days = [], []
    state = {"style": args.style, "selector": args.selector, "seed": args.seed,
             "base": base, "ground_surface": "soil", "side_m": 2 * HALF_SIDE, "paths": paths, "path_half_width": PATH_HALF_WIDTH,
             "placement_radius_factor": PLACEMENT_RADIUS_FACTOR, "plant_group_count": PLANT_GROUP_COUNT,
             "model_count": len(templates), "missing_models": missing, "days": days}
    print(f"OUTPUT {output}", flush=True)
    render(scene, output, 0)
    for day, rank in enumerate(args.ranks, 1):
        started = perf_counter()
        sites = [(rng.uniform(-HALF_SIDE, HALF_SIDE), rng.uniform(-HALF_SIDE, HALF_SIDE),
                  rng.uniform(-math.pi, math.pi)) for _ in range(400)]
        effective = "C" if rank == "missing" else rank
        target_count = 2 if args.style == "cartoon" and rank == "S" else 1
        pool = list(ORDER[ORDER.index("A" if target_count > 1 else effective):])
        if rank == "S" and all(item["rank"] != "landmark" for item in placed):
            pool.insert(0, "landmark")
        placements = []
        eligible = templates
        for _ in range(target_count):
            asset, slot, explored, calls, trace = pick_for_day(rank, pool, eligible, placed, sites, paths, key)
            addition = place(asset, slot) if asset else None
            placements.append({"ranks_checked": explored, "added": addition, "decision_calls": calls, "trace": trace})
            if addition:
                placed.append(addition)
            if not addition or addition["rank"] != "A" or len(placements) == target_count:
                break
            eligible = [model for model in eligible if model["id"] != addition["id"]]
            pool = ["A"]
        selection_seconds = perf_counter() - started
        render(scene, output, day)
        days.append({"day": day, "evaluation": rank, "placements": placements,
                     "selection_seconds": round(selection_seconds, 3),
                     "render_seconds": round(perf_counter() - started - selection_seconds, 3),
                     "placed": list(placed)})
        (output / "scene.json").write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        names = ", ".join(attempt["added"]["name"] for attempt in placements if attempt["added"])
        print(f"DAY {day}: {names or 'unchanged'}", flush=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "day-07.blend"))


if __name__ == "__main__":
    main()
