#!/usr/bin/env python3
"""Local web UI server for Slumber Garden image-generation trials."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import mimetypes
import os
import re
import shutil
import sys
from datetime import datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode, unquote, urlparse
from urllib.request import Request, urlopen

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
STATIC_DIR = SCRIPT_DIR / "static"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from gemini_image_trial import (  # noqa: E402
    DEFAULT_ASPECT_RATIO,
    DEFAULT_IMAGE_SIZE,
    DEFAULT_MODEL,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_PROMPT_FILE,
    PLACEHOLDER_PATTERN,
    RenderedPrompt,
    call_gemini,
    list_sections,
    load_dotenv_if_present,
    load_markdown,
    render_prompt,
    slugify,
    write_run_files,
)

MAX_JSON_BYTES = 120 * 1024 * 1024
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
TEXT_EXTENSIONS = {".txt", ".json", ".md"}
TRIAL_SECTIONS = [
    "初期状態生成プロンプト",
    "S ランク inpainting",
    "AA pair prompt",
    "A ランク inpainting",
    "B ランク inpainting",
    "C ランク inpainting",
]
TRANSLATION_CHUNK_LIMIT = 4500
TRANSLATION_CACHE: dict[str, dict[str, str | None]] = {}

OBJECT_CATALOG: dict[str, list[dict[str, str]]] = {
    "S": [
        {"key": "gazebo", "label": "Gazebo", "size": "S Large"},
        {"key": "fountain_large", "label": "Large Fountain", "size": "S Large"},
        {"key": "circular_flower_bed", "label": "Circular Flower Bed", "size": "S Large"},
        {"key": "fountain_small", "label": "Small Fountain", "size": "S Medium"},
        {"key": "birdbath", "label": "Birdbath", "size": "S Medium"},
        {"key": "garden_statue", "label": "Garden Statue", "size": "S Medium"},
        {"key": "sundial", "label": "Sundial", "size": "S Medium"},
        {"key": "decorative_pot", "label": "Decorative Pot", "size": "S Small"},
        {"key": "small_statue", "label": "Small Statue", "size": "S Small"},
        {"key": "mini_fountain", "label": "Mini Fountain", "size": "S Small"},
    ],
    "AA": [
        {"key": "rose_bush", "label": "Rose Bush", "size": "AA/A"},
        {"key": "lavender_bush", "label": "Lavender Bush", "size": "AA/A"},
        {"key": "hydrangea_bush", "label": "Hydrangea Bush", "size": "AA/A"},
        {"key": "delphinium", "label": "Delphinium", "size": "AA/A"},
        {"key": "foxglove", "label": "Foxglove", "size": "AA/A"},
        {"key": "small_flowering_tree", "label": "Small Flowering Tree", "size": "AA/A"},
        {"key": "flower_cluster", "label": "Flower Cluster", "size": "AA/A"},
    ],
    "A": [
        {"key": "rose_bush", "label": "Rose Bush", "size": "AA/A"},
        {"key": "lavender_bush", "label": "Lavender Bush", "size": "AA/A"},
        {"key": "hydrangea_bush", "label": "Hydrangea Bush", "size": "AA/A"},
        {"key": "delphinium", "label": "Delphinium", "size": "AA/A"},
        {"key": "foxglove", "label": "Foxglove", "size": "AA/A"},
        {"key": "small_flowering_tree", "label": "Small Flowering Tree", "size": "AA/A"},
        {"key": "flower_cluster", "label": "Flower Cluster", "size": "AA/A"},
    ],
    "B": [
        {"key": "perennial_plant", "label": "Perennial Plant", "size": "B"},
        {"key": "small_wildflowers", "label": "Small Wildflowers", "size": "B"},
        {"key": "fern", "label": "Fern", "size": "B"},
        {"key": "herb_bush", "label": "Herb Bush", "size": "B"},
        {"key": "low_shrub", "label": "Low Shrub", "size": "B"},
    ],
    "C": [
        {"key": "short_grass", "label": "Short Grass", "size": "C"},
        {"key": "clover_patch", "label": "Clover Patch", "size": "C"},
        {"key": "tiny_sprouts", "label": "Tiny Sprouts", "size": "C"},
    ],
}

SIZE_PRESETS: dict[str, dict[str, int | float]] = {
    "S Large": {
        "maskWidth": 375,
        "maskHeight": 270,
        "visualRadiusX": 191.25,
        "visualRadiusY": 140.625,
        "footprintRadiusX": 82.5,
        "footprintRadiusY": 60,
    },
    "S Medium": {
        "maskWidth": 315,
        "maskHeight": 225,
        "visualRadiusX": 180,
        "visualRadiusY": 123.75,
        "footprintRadiusX": 54,
        "footprintRadiusY": 36,
    },
    "S Small": {
        "maskWidth": 225,
        "maskHeight": 157.5,
        "visualRadiusX": 130.5,
        "visualRadiusY": 90,
        "footprintRadiusX": 39,
        "footprintRadiusY": 27,
    },
    "AA/A": {
        "maskWidth": 240,
        "maskHeight": 172.5,
        "visualRadiusX": 97.5,
        "visualRadiusY": 67.5,
        "footprintRadiusX": 42,
        "footprintRadiusY": 28.5,
    },
    "B": {
        "maskWidth": 157.5,
        "maskHeight": 108,
        "visualRadiusX": 63,
        "visualRadiusY": 42,
        "footprintRadiusX": 27,
        "footprintRadiusY": 18,
    },
    "C": {
        "maskWidth": 90,
        "maskHeight": 60,
        "visualRadiusX": 36,
        "visualRadiusY": 24,
        "footprintRadiusX": 18,
        "footprintRadiusY": 12,
    },
}

WORKFLOW_STEPS = [
    {"id": "step1", "label": "初期庭生成", "description": "空の庭土台を生成"},
    {"id": "step2", "label": "OpenCV解析", "description": "foundationTopPolygonを確認"},
    {"id": "step3", "label": "生成条件設定", "description": "ランクと追加オブジェクトを設定"},
    {"id": "step4", "label": "配置・マスク生成", "description": "配置計算結果とinpaintingマスクを確認"},
    {"id": "step5", "label": "AI inpainting", "description": "前回画像 + マスク + promptで生成"},
]

DEFAULT_DAY_PLAN = [
    {"day": 1, "sleepScore": 82, "sleepHours": 7.1, "rank": "A", "status": "pending"},
    {"day": 2, "sleepScore": 68, "sleepHours": 6.2, "rank": "B", "status": "pending"},
    {"day": 3, "sleepScore": 91, "sleepHours": 7.8, "rank": "AA", "status": "pending"},
    {"day": 4, "sleepScore": 57, "sleepHours": 5.4, "rank": "C", "status": "pending"},
    {"day": 5, "sleepScore": 76, "sleepHours": 6.8, "rank": "A", "status": "pending"},
    {"day": 6, "sleepScore": 63, "sleepHours": 6.0, "rank": "B", "status": "pending"},
    {"day": 7, "sleepScore": 96, "sleepHours": 8.2, "rank": "S", "status": "pending"},
]


def point_dict(x: float, y: float) -> dict[str, int]:
    return {"x": int(round(x)), "y": int(round(y))}


def image_to_data_url(image, *, fmt: str = "PNG") -> str:
    buffer = io.BytesIO()
    image.save(buffer, format=fmt)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    mime = "image/png" if fmt.upper() == "PNG" else f"image/{fmt.lower()}"
    return f"data:{mime};base64,{encoded}"


def debug_image_payload(image_id: str, label: str, image) -> dict[str, str]:
    return {
        "id": image_id,
        "label": label,
        "fileName": f"{image_id}.png",
        "dataUrl": image_to_data_url(image),
    }


def load_payload_image(payload: dict[str, object]):
    from PIL import Image

    image_path = payload.get("inputImagePath")
    if isinstance(image_path, str) and image_path:
        path = safe_generated_path(image_path)
        if not path.exists() or path.suffix.lower() not in IMAGE_EXTENSIONS:
            raise ValueError("Selected image is not available.")
        image = Image.open(path)
        image.load()
        return image.convert("RGB")

    data_url = payload.get("inputImageDataUrl")
    if isinstance(data_url, str) and data_url:
        if "," not in data_url:
            raise ValueError("Invalid image data URL.")
        _header, encoded = data_url.split(",", 1)
        image = Image.open(io.BytesIO(base64.b64decode(encoded)))
        image.load()
        return image.convert("RGB")

    raise ValueError("inputImagePath or inputImageDataUrl is required.")


def fallback_polygon(width: int, height: int) -> dict[str, dict[str, int]]:
    return {
        "top": point_dict(width * 0.50, height * 0.25),
        "right": point_dict(width * 0.78, height * 0.50),
        "bottom": point_dict(width * 0.50, height * 0.75),
        "left": point_dict(width * 0.22, height * 0.50),
    }


def draw_foundation_overlay(image, polygon: dict[str, dict[str, int]]):
    from PIL import ImageDraw

    overlay = image.convert("RGBA")
    draw = ImageDraw.Draw(overlay)
    width, _height = image.size
    points = [polygon["top"], polygon["right"], polygon["bottom"], polygon["left"], polygon["top"]]
    line_width = max(3, width // 300)
    draw.line([(point["x"], point["y"]) for point in points], fill=(155, 47, 37, 255), width=line_width)
    for label, point in polygon.items():
        radius = max(5, width // 160)
        draw.ellipse(
            (point["x"] - radius, point["y"] - radius, point["x"] + radius, point["y"] + radius),
            fill=(155, 47, 37, 255),
        )
        draw.text((point["x"] + radius + 2, point["y"] - radius), f"{label} ({point['x']}, {point['y']})", fill=(155, 47, 37, 255))
    return overlay


def analyze_foundation_layout(image) -> dict[str, object]:
    """Extract the foundation top polygon for trial review.

    方針:
    - green_mask_strict は安全確認・デバッグ用に残す
    - green_mask_layout は strict より少し緩め、レイアウト推定用に使う
    - green_mask_layout から green_closed を作る
    - selected_green_contours の点群から convexHull を作る
    - convexHull 上の代表点として top / right / bottom / left を選ぶ
    - shrink はしない
    - minAreaRect は使わない
    - approxPolyDP による強制4点化も使わない
    """
    from PIL import Image

    width, height = image.size
    engine = "opencv"
    polygon = fallback_polygon(width, height)

    confidence = 0.0
    contour_area = 0.0
    detected_area_ratio = 0.0
    polygon_area = 0.0
    polygon_area_ratio = 0.0
    hull_area = 0.0
    hull_area_ratio = 0.0
    total_contour_count = 0
    selected_contour_count = 0
    fallback_used = False
    fallback_reason = ""
    polygon_method = ""
    debug_images: list[dict[str, str]] = []
    path_mask_area = 0
    path_mask_area_ratio = 0.0
    path_mask_image = Image.new("L", image.size, 0)

    try:
        import cv2
        import numpy as np

        image_area = max(1, width * height)

        min_contour_area_ratio = 0.002
        min_detected_area_ratio = 0.05
        min_polygon_area_ratio = 0.05
        max_polygon_area_ratio = 0.75

        background_diff_threshold = 25.0

        def remove_point_outliers(
            points: np.ndarray,
            x_lower_percentile: float = 0.5,
            x_upper_percentile: float = 99.5,
            y_lower_percentile: float = 0.5,
            y_upper_percentile: float = 99.5,
        ) -> np.ndarray:
            """Remove extreme x/y outlier points before hull calculation."""
            if len(points) < 8:
                return points

            x_low, x_high = np.percentile(
                points[:, 0],
                [x_lower_percentile, x_upper_percentile],
            )
            y_low, y_high = np.percentile(
                points[:, 1],
                [y_lower_percentile, y_upper_percentile],
            )

            filtered_points = points[
                (points[:, 0] >= x_low)
                & (points[:, 0] <= x_high)
                & (points[:, 1] >= y_low)
                & (points[:, 1] <= y_high)
            ]

            if len(filtered_points) < 4:
                return points

            return filtered_points.astype(np.float32)

        def pick_representative_4_points_from_hull(
            points: np.ndarray,
        ) -> dict[str, np.ndarray]:
            """Pick top/right/bottom/left representative points from convex hull.

            4点化のために形状近似は行わず、実際の hull 上の点から代表点を選ぶ。
            """
            if len(points) < 4:
                raise ValueError("At least 4 hull points are required")

            top_index = int(np.argmin(points[:, 1]))
            right_index = int(np.argmax(points[:, 0]))
            bottom_index = int(np.argmax(points[:, 1]))
            left_index = int(np.argmin(points[:, 0]))

            indices = {
                "top": top_index,
                "right": right_index,
                "bottom": bottom_index,
                "left": left_index,
            }

            if len(set(indices.values())) == 4:
                return {
                    label: points[index].astype(np.float32)
                    for label, index in indices.items()
                }

            center = points.mean(axis=0)
            angles = np.arctan2(points[:, 1] - center[1], points[:, 0] - center[0])

            targets = {
                "top": -np.pi / 2,
                "right": 0.0,
                "bottom": np.pi / 2,
                "left": np.pi,
            }

            selected: dict[str, np.ndarray] = {}
            used_indices: set[int] = set()

            for label, target in targets.items():
                available_indices = [
                    index for index in range(len(points)) if index not in used_indices
                ]

                selected_index = min(
                    available_indices,
                    key=lambda item: abs(
                        np.arctan2(
                            np.sin(angles[item] - target),
                            np.cos(angles[item] - target),
                        )
                    ),
                )

                selected[label] = points[selected_index].astype(np.float32)
                used_indices.add(selected_index)

            return selected

        def ordered_polygon_array(points_by_label: dict[str, np.ndarray]) -> np.ndarray:
            """Return polygon array in top -> right -> bottom -> left order."""
            return np.array(
                [
                    points_by_label["top"],
                    points_by_label["right"],
                    points_by_label["bottom"],
                    points_by_label["left"],
                ],
                dtype=np.float32,
            )

        def extract_external_shadow_mask(
            saturation: np.ndarray,
            value: np.ndarray,
            not_background_mask: np.ndarray,
            side_surface_mask: np.ndarray,
        ) -> np.ndarray:
            """Extract only dark low-saturation regions connected to image borders."""
            dark_low_saturation_mask = np.where(
                (value < 115) & (saturation < 110),
                255,
                0,
            ).astype(np.uint8)

            dark_low_saturation_mask = cv2.bitwise_and(
                dark_low_saturation_mask,
                not_background_mask,
            )
            dark_low_saturation_mask = cv2.bitwise_and(
                dark_low_saturation_mask,
                cv2.bitwise_not(side_surface_mask),
            )

            dark_low_saturation_mask = cv2.morphologyEx(
                dark_low_saturation_mask,
                cv2.MORPH_OPEN,
                np.ones((5, 5), np.uint8),
            )
            dark_low_saturation_mask = cv2.morphologyEx(
                dark_low_saturation_mask,
                cv2.MORPH_CLOSE,
                np.ones((9, 9), np.uint8),
            )

            num_labels, labels, stats, _centroids = cv2.connectedComponentsWithStats(
                dark_low_saturation_mask,
                connectivity=8,
            )

            external_shadow_mask = np.zeros_like(dark_low_saturation_mask)
            border_margin = max(2, min(width, height) // 80)
            min_shadow_area = image_area * 0.0005

            for label_index in range(1, num_labels):
                x, y, w, h, area = stats[label_index]

                if area < min_shadow_area:
                    continue

                touches_border = (
                    x <= border_margin
                    or y <= border_margin
                    or x + w >= width - border_margin
                    or y + h >= height - border_margin
                )

                if touches_border:
                    external_shadow_mask[labels == label_index] = 255

            return external_shadow_mask

        rgb = np.array(image.convert("RGB"))
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)

        hue = ((hsv[:, :, 0].astype(np.float32) / 179) * 255).astype(np.uint8)
        saturation = hsv[:, :, 1]
        value = hsv[:, :, 2]

        debug_images.append(
            debug_image_payload(
                "01_hsv_hue",
                "HSV hue channel",
                Image.fromarray(hue).convert("L"),
            )
        )

        # 1. 背景除外
        corner_size = max(8, min(width, height) // 12)
        corner_samples = np.concatenate(
            [
                rgb[:corner_size, :corner_size].reshape(-1, 3),
                rgb[:corner_size, width - corner_size :].reshape(-1, 3),
                rgb[height - corner_size :, :corner_size].reshape(-1, 3),
                rgb[height - corner_size :, width - corner_size :].reshape(-1, 3),
            ],
            axis=0,
        ).astype(np.float32)

        background_rgb = corner_samples.mean(axis=0)
        background_distance = np.linalg.norm(
            rgb.astype(np.float32) - background_rgb,
            axis=2,
        )

        not_background_mask = np.where(
            background_distance > background_diff_threshold,
            255,
            0,
        ).astype(np.uint8)

        debug_images.append(
            debug_image_payload(
                "02_not_background_mask",
                "background exclusion mask",
                Image.fromarray(not_background_mask).convert("L"),
            )
        )

        # 2. 側面候補
        brown_lower = np.array([5, 80, 20], dtype=np.uint8)
        brown_upper = np.array([30, 255, 185], dtype=np.uint8)

        side_surface_mask = cv2.bitwise_and(
            cv2.inRange(hsv, brown_lower, brown_upper),
            not_background_mask,
        )

        side_surface_mask = cv2.morphologyEx(
            side_surface_mask,
            cv2.MORPH_OPEN,
            np.ones((3, 3), np.uint8),
        )

        debug_images.append(
            debug_image_payload(
                "03_side_surface_mask",
                "side surface mask",
                Image.fromarray(side_surface_mask).convert("L"),
            )
        )

        # 3. 芝生候補: strict
        # 安全確認・デバッグ用。従来に近い厳しめの条件。
        strict_green_lower = np.array([35, 35, 45], dtype=np.uint8)
        strict_green_upper = np.array([95, 255, 255], dtype=np.uint8)

        green_mask_strict = cv2.inRange(
            hsv,
            strict_green_lower,
            strict_green_upper,
        )
        green_mask_strict = cv2.bitwise_and(
            green_mask_strict,
            not_background_mask,
        )

        strict_bright_enough_mask = np.where(
            value > 55,
            255,
            0,
        ).astype(np.uint8)

        green_mask_strict = cv2.bitwise_and(
            green_mask_strict,
            strict_bright_enough_mask,
        )

        # 3.5 芝生候補: layout relaxed
        # レイアウト推定用。暗い芝生・低彩度の芝生・黄緑寄りの芝生を拾いやすくする。
        layout_green_lower = np.array([30, 22, 38], dtype=np.uint8)
        layout_green_upper = np.array([105, 255, 255], dtype=np.uint8)

        green_mask_layout = cv2.inRange(
            hsv,
            layout_green_lower,
            layout_green_upper,
        )
        green_mask_layout = cv2.bitwise_and(
            green_mask_layout,
            not_background_mask,
        )

        layout_bright_enough_mask = np.where(
            value > 42,
            255,
            0,
        ).astype(np.uint8)

        green_mask_layout = cv2.bitwise_and(
            green_mask_layout,
            layout_bright_enough_mask,
        )
        green_mask_layout_raw = green_mask_layout.copy()

        # 側面境界のにじみを削る。
        # green_mask_layout は緩めているため、側面除外は維持する。
        expanded_side_mask = cv2.dilate(
            side_surface_mask,
            np.ones((9, 9), np.uint8),
        )

        green_mask_strict = cv2.bitwise_and(
            green_mask_strict,
            cv2.bitwise_not(expanded_side_mask),
        )

        green_mask_layout = cv2.bitwise_and(
            green_mask_layout,
            cv2.bitwise_not(expanded_side_mask),
        )

        # ノイズ除去
        green_mask_strict = cv2.morphologyEx(
            green_mask_strict,
            cv2.MORPH_OPEN,
            np.ones((3, 3), np.uint8),
        )

        green_mask_layout = cv2.morphologyEx(
            green_mask_layout,
            cv2.MORPH_OPEN,
            np.ones((3, 3), np.uint8),
        )

        debug_images.append(
            debug_image_payload(
                "04_green_mask_strict",
                "green mask strict",
                Image.fromarray(green_mask_strict).convert("L"),
            )
        )

        debug_images.append(
            debug_image_payload(
                "04b_green_mask_layout",
                "green mask layout relaxed",
                Image.fromarray(green_mask_layout).convert("L"),
            )
        )

        # 4. 外周接続している背景影のみ抽出
        external_shadow_mask = extract_external_shadow_mask(
            saturation=saturation,
            value=value,
            not_background_mask=not_background_mask,
            side_surface_mask=side_surface_mask,
        )

        debug_images.append(
            debug_image_payload(
                "05_external_shadow_mask",
                "external shadow mask",
                Image.fromarray(external_shadow_mask).convert("L"),
            )
        )

        path_mask_raw = np.where(
            (saturation < 120)
            & (value > 70)
            & (not_background_mask > 0),
            255,
            0,
        ).astype(np.uint8)
        path_mask_raw = cv2.bitwise_and(
            path_mask_raw,
            cv2.bitwise_not(side_surface_mask),
        )
        path_mask_raw = cv2.bitwise_and(
            path_mask_raw,
            cv2.bitwise_not(green_mask_layout_raw),
        )
        path_mask_raw = cv2.bitwise_and(
            path_mask_raw,
            cv2.bitwise_not(external_shadow_mask),
        )
        path_mask_area = int(cv2.countNonZero(path_mask_raw))
        path_mask_area_ratio = path_mask_area / image_area
        path_mask_image = Image.fromarray(path_mask_raw).convert("L")

        debug_images.append(
            debug_image_payload(
                "05b_path_mask_raw",
                "path mask raw",
                path_mask_image,
            )
        )

        # 5. レイアウト推定用の芝生マスクを整形
        # ここで strict ではなく layout を使う。
        green_for_layout = cv2.bitwise_and(
            green_mask_layout,
            cv2.bitwise_not(external_shadow_mask),
        )

        close_kernel_size = max(35, min(width, height) // 22)
        if close_kernel_size % 2 == 0:
            close_kernel_size += 1

        green_closed = cv2.morphologyEx(
            green_for_layout,
            cv2.MORPH_CLOSE,
            np.ones((close_kernel_size, close_kernel_size), np.uint8),
        )

        green_closed = cv2.morphologyEx(
            green_closed,
            cv2.MORPH_OPEN,
            np.ones((7, 7), np.uint8),
        )

        debug_images.append(
            debug_image_payload(
                "06_green_closed",
                "green closed from layout green mask",
                Image.fromarray(green_closed).convert("L"),
            )
        )

        # 6. green_closed から contour を抽出
        green_contours, _green_hierarchy = cv2.findContours(
            green_closed,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE,
        )

        total_contour_count = len(green_contours)
        min_green_contour_area = image_area * min_contour_area_ratio

        selected_green_contours = [
            contour
            for contour in green_contours
            if cv2.contourArea(contour) >= min_green_contour_area
        ]

        selected_contour_count = len(selected_green_contours)

        selected_overlay = rgb.copy()

        if green_contours:
            cv2.drawContours(
                selected_overlay,
                green_contours,
                -1,
                (37, 99, 235),
                max(2, width // 600),
            )

        if selected_green_contours:
            cv2.drawContours(
                selected_overlay,
                selected_green_contours,
                -1,
                (34, 197, 94),
                max(3, width // 420),
            )

        debug_images.append(
            debug_image_payload(
                "07_selected_green_contours_overlay",
                "selected green contours overlay",
                Image.fromarray(selected_overlay).convert("RGB"),
            )
        )

        if not selected_green_contours:
            fallback_reason = "no_green_contours_above_area_threshold"
            mask = green_closed
        else:
            contour_area = float(
                sum(cv2.contourArea(contour) for contour in selected_green_contours)
            )
            detected_area_ratio = contour_area / image_area

            layout_points = np.concatenate(
                [contour.reshape(-1, 2) for contour in selected_green_contours],
                axis=0,
            ).astype(np.float32)

            if len(layout_points) < 4:
                fallback_reason = "not_enough_green_points_for_hull"
                mask = green_closed
            else:
                filtered_layout_points = remove_point_outliers(layout_points)

                points_overlay = rgb.copy()
                step = max(1, len(filtered_layout_points) // 800)

                for point in filtered_layout_points.astype(np.int32)[::step]:
                    cv2.circle(
                        points_overlay,
                        tuple(point),
                        max(1, width // 900),
                        (234, 88, 12),
                        -1,
                    )

                debug_images.append(
                    debug_image_payload(
                        "08_filtered_layout_points_overlay",
                        "filtered layout points overlay",
                        Image.fromarray(points_overlay).convert("RGB"),
                    )
                )

                if len(filtered_layout_points) < 4:
                    fallback_reason = "not_enough_filtered_points_for_hull"
                    mask = green_closed
                else:
                    # 7. convexHull を作る
                    hull = cv2.convexHull(filtered_layout_points)
                    hull_points = hull.reshape(-1, 2).astype(np.float32)

                    hull_area = float(abs(cv2.contourArea(hull.astype(np.float32))))
                    hull_area_ratio = hull_area / image_area

                    hull_overlay = rgb.copy()

                    cv2.drawContours(
                        hull_overlay,
                        selected_green_contours,
                        -1,
                        (34, 197, 94),
                        max(2, width // 600),
                    )

                    cv2.polylines(
                        hull_overlay,
                        [hull.astype(np.int32)],
                        True,
                        (59, 130, 246),
                        max(3, width // 420),
                    )

                    debug_images.append(
                        debug_image_payload(
                            "09_convex_hull_overlay",
                            "convex hull overlay",
                            Image.fromarray(hull_overlay).convert("RGB"),
                        )
                    )

                    # 8. hull 上の代表4点を選ぶ
                    representative_points_by_label = (
                        pick_representative_4_points_from_hull(hull_points)
                    )
                    representative_points = ordered_polygon_array(
                        representative_points_by_label
                    )

                    polygon_method = "convex_hull_representative_4_points_relaxed_green"

                    polygon_area = float(
                        abs(cv2.contourArea(representative_points.astype(np.float32)))
                    )
                    polygon_area_ratio = polygon_area / image_area

                    polygon_to_hull_score = polygon_area / max(1.0, hull_area)
                    polygon_to_hull_score = max(
                        0.0,
                        min(1.0, polygon_to_hull_score),
                    )

                    area_score = min(
                        1.0,
                        detected_area_ratio / min_detected_area_ratio,
                    )

                    confidence = max(
                        0.0,
                        min(1.0, polygon_to_hull_score * area_score),
                    )

                    polygon_overlay = rgb.copy()

                    cv2.drawContours(
                        polygon_overlay,
                        selected_green_contours,
                        -1,
                        (34, 197, 94),
                        max(2, width // 600),
                    )

                    cv2.polylines(
                        polygon_overlay,
                        [np.round(representative_points).astype(np.int32)],
                        True,
                        (220, 38, 38),
                        max(3, width // 360),
                    )

                    for label, point in representative_points_by_label.items():
                        x, y = point.astype(int)
                        cv2.circle(
                            polygon_overlay,
                            (x, y),
                            max(4, width // 220),
                            (127, 29, 29),
                            -1,
                        )
                        cv2.putText(
                            polygon_overlay,
                            f"{label} ({x}, {y})",
                            (x + 6, y + 4),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            max(0.35, width / 2400),
                            (127, 29, 29),
                            max(1, width // 700),
                            cv2.LINE_AA,
                        )

                    debug_images.append(
                        debug_image_payload(
                            "10_representative_4_points_overlay",
                            "representative 4 points overlay",
                            Image.fromarray(polygon_overlay).convert("RGB"),
                        )
                    )

                    if detected_area_ratio < min_detected_area_ratio:
                        fallback_reason = "detected_area_ratio_too_small"
                    elif polygon_area_ratio < min_polygon_area_ratio:
                        fallback_reason = "polygon_area_too_small"
                    elif polygon_area_ratio > max_polygon_area_ratio:
                        fallback_reason = "polygon_area_too_large"
                    elif confidence < 0.3:
                        fallback_reason = "confidence_too_low"
                    else:
                        polygon = {
                            "top": point_dict(
                                *representative_points_by_label["top"]
                            ),
                            "right": point_dict(
                                *representative_points_by_label["right"]
                            ),
                            "bottom": point_dict(
                                *representative_points_by_label["bottom"]
                            ),
                            "left": point_dict(
                                *representative_points_by_label["left"]
                            ),
                        }

                    mask = green_closed

        debug_images.append(
            debug_image_payload(
                "11_layout_source_mask",
                "layout source mask",
                Image.fromarray(mask).convert("L"),
            )
        )

        mask_image = Image.fromarray(mask).convert("L")

    except Exception as exc:  # noqa: BLE001
        engine = "opencv-fallback-error"
        fallback_used = True
        fallback_reason = f"opencv_exception:{type(exc).__name__}"
        polygon_method = "error"
        mask_image = Image.new("L", image.size, 0)

    if fallback_reason:
        polygon = fallback_polygon(width, height)
        fallback_used = True

        if engine == "opencv":
            engine = "opencv-fallback-low-confidence"

    overlay = draw_foundation_overlay(image, polygon)

    debug_images.append(
        debug_image_payload(
            "12_final_polygon_overlay",
            "final polygon overlay",
            overlay.convert("RGB"),
        )
    )

    return {
        "engine": engine,
        "imageWidth": width,
        "imageHeight": height,
        "foundationTopPolygon": polygon,
        "pathMask": {
            "available": path_mask_area > 0,
            "width": width,
            "height": height,
            "source": "opencv_low_saturation_raw",
        },
        "pathMaskDataUrl": image_to_data_url(path_mask_image),
        "foundationOverlayDataUrl": image_to_data_url(overlay.convert("RGB")),
        "opencvDebugImages": debug_images,
        "metrics": {
            "detectedAreaPixels": int(contour_area),
            "detectedAreaRatio": detected_area_ratio,
            "polygonAreaPixels": int(polygon_area),
            "polygonAreaRatio": polygon_area_ratio,
            "hullAreaPixels": int(hull_area),
            "hullAreaRatio": hull_area_ratio,
            "pathMaskAreaPixels": path_mask_area,
            "pathMaskAreaRatio": path_mask_area_ratio,
            "totalContourCount": total_contour_count,
            "selectedContourCount": selected_contour_count,
            "confidence": confidence,
            "fallbackUsed": fallback_used,
            "fallbackReason": fallback_reason,
            "polygonMethod": polygon_method,
        },
    }

def repo_path(path: Path) -> Path:
    return REPO_ROOT / path


def output_dir() -> Path:
    return repo_path(DEFAULT_OUTPUT_DIR)


def prompt_file() -> Path:
    return repo_path(DEFAULT_PROMPT_FILE)


def read_json_body(handler: SimpleHTTPRequestHandler) -> dict[str, object]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length > MAX_JSON_BYTES:
        raise ValueError("Request is too large.")
    raw = handler.rfile.read(length)
    if not raw:
        return {}
    return json.loads(raw.decode("utf-8"))


def send_json(handler: SimpleHTTPRequestHandler, payload: object, status: int = 200) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(encoded)))
    handler.end_headers()
    handler.wfile.write(encoded)


def send_error_json(handler: SimpleHTTPRequestHandler, message: str, status: int = 400) -> None:
    send_json(handler, {"error": message}, status=status)


def relative_to_repo(path: Path) -> str:
    return str(path.relative_to(REPO_ROOT))


def safe_generated_path(relative_path: str) -> Path:
    cleaned = unquote(relative_path).lstrip("/")
    candidate = (output_dir() / cleaned).resolve()
    base = output_dir().resolve()
    if candidate != base and base not in candidate.parents:
        raise ValueError("Path is outside generated directory.")
    return candidate


def data_url_extension(header: str) -> str:
    match = re.match(r"data:([^;,]+)", header)
    if not match:
        return ".bin"
    return mimetypes.guess_extension(match.group(1)) or ".bin"


def save_data_url(data_url: str, dest_dir: Path, stem: str) -> Path:
    if "," not in data_url:
        raise ValueError("Invalid data URL.")
    header, payload = data_url.split(",", 1)
    ext = data_url_extension(header)
    dest_dir.mkdir(parents=True, exist_ok=True)
    path = dest_dir / f"{stem}{ext}"
    path.write_bytes(base64.b64decode(payload))
    return path


def copy_generated_input(relative_path: str, dest_dir: Path, stem: str) -> Path:
    source = safe_generated_path(relative_path)
    if not source.exists() or source.suffix.lower() not in IMAGE_EXTENSIONS:
        raise ValueError("Selected generated image is not available.")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{stem}{source.suffix.lower()}"
    shutil.copy2(source, dest)
    return dest


def save_debug_image_entries(entries: object, dest_dir: Path) -> list[dict[str, str]]:
    if not isinstance(entries, list):
        return []

    saved: list[dict[str, str]] = []
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            continue
        data_url = entry.get("dataUrl")
        if not isinstance(data_url, str) or not data_url:
            continue
        image_id = str(entry.get("id") or f"debug_{index:02d}")
        label = str(entry.get("label") or image_id)
        stem = f"{index:02d}_{slugify(image_id) or 'opencv_debug'}"
        path = save_data_url(data_url, dest_dir, stem)
        saved.append(
            {
                "id": image_id,
                "label": label,
                "path": str(path.relative_to(output_dir())),
            }
        )
    return saved


def file_url(path: Path) -> str:
    rel = path.relative_to(output_dir())
    return "/generated/" + "/".join(part for part in rel.parts)


def run_summary(run_dir: Path, include_text: bool = False) -> dict[str, object]:
    metadata_path = run_dir / "metadata.json"
    metadata: dict[str, object] = {}
    if metadata_path.exists():
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            metadata = {}

    images = [
        {"name": path.name, "url": file_url(path), "path": str(path.relative_to(output_dir()))}
        for path in sorted(run_dir.iterdir())
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]

    input_dir = run_dir / "inputs"
    inputs = []
    if input_dir.exists():
        inputs = [
            {"name": path.name, "url": file_url(path), "path": str(path.relative_to(output_dir()))}
            for path in sorted(input_dir.iterdir())
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        ]

    prompt_text = ""
    prompt_path = run_dir / "prompt.txt"
    if include_text and prompt_path.exists():
        prompt_text = prompt_path.read_text(encoding="utf-8")

    prompt_translation = ""
    prompt_translation_path = run_dir / "prompt_ja.txt"
    if include_text and prompt_translation_path.exists():
        prompt_translation = prompt_translation_path.read_text(encoding="utf-8")

    return {
        "id": run_dir.name,
        "workflowId": metadata.get("workflow_run_id", ""),
        "createdAt": metadata.get("created_at") or run_dir.name[:15],
        "section": metadata.get("section", ""),
        "model": metadata.get("model", ""),
        "metadata": metadata,
        "images": images,
        "inputs": inputs,
        "promptText": prompt_text,
        "promptTranslation": prompt_translation,
    }


def list_runs() -> list[dict[str, object]]:
    base = output_dir()
    if not base.exists():
        return []
    dirs = [path.parent for path in base.rglob("metadata.json") if path.parent.is_dir()]
    dirs.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    return [run_summary(path, include_text=True) for path in dirs]


def placeholder_list(text: str) -> list[str]:
    return sorted(set(PLACEHOLDER_PATTERN.findall(text)))


def build_variables(payload: dict[str, object]) -> dict[str, str]:
    variables = payload.get("variables", {})
    if not isinstance(variables, dict):
        raise ValueError("variables must be an object.")
    return {str(key): "" if value is None else str(value) for key, value in variables.items()}


def render_prompt_for_payload(payload: dict[str, object]) -> RenderedPrompt:
    section = str(payload.get("section", ""))
    if not section:
        raise ValueError("section is required.")
    variables = build_variables(payload)
    allow_placeholders = bool(payload.get("allowPlaceholders", True))
    return render_prompt(prompt_file(), section, variables, allow_placeholders)


def split_translation_chunks(text: str, limit: int = TRANSLATION_CHUNK_LIMIT) -> list[str]:
    chunks: list[str] = []
    current = ""
    for part in re.split(r"(\n\n+)", text):
        if not part:
            continue
        if len(current) + len(part) <= limit:
            current += part
            continue
        if current:
            chunks.append(current)
            current = ""
        if len(part) <= limit:
            current = part
            continue
        for line in part.splitlines(keepends=True):
            if len(current) + len(line) <= limit:
                current += line
                continue
            if current:
                chunks.append(current)
                current = ""
            while len(line) > limit:
                chunks.append(line[:limit])
                line = line[limit:]
            current = line
    if current:
        chunks.append(current)
    return chunks


def translate_prompt_to_japanese(text: str) -> dict[str, str | None]:
    text = text.strip()
    if not text:
        return {"text": "", "error": None, "provider": None}

    cache_key = hashlib.sha256(text.encode("utf-8")).hexdigest()
    cached = TRANSLATION_CACHE.get(cache_key)
    if cached:
        return cached

    try:
        from deep_translator import GoogleTranslator

        translator = GoogleTranslator(source="en", target="ja")
        translated = "".join(translator.translate(chunk) for chunk in split_translation_chunks(text))
        result = {"text": translated, "error": None, "provider": "google"}
    except ModuleNotFoundError:
        result = translate_prompt_to_japanese_direct(text)
    except Exception as exc:  # noqa: BLE001
        result = {"text": "", "error": str(exc), "provider": None}

    TRANSLATION_CACHE[cache_key] = result
    return result


def translate_prompt_to_japanese_direct(text: str) -> dict[str, str | None]:
    try:
        translated_chunks: list[str] = []
        for chunk in split_translation_chunks(text):
            query = urlencode({"client": "gtx", "sl": "en", "tl": "ja", "dt": "t", "q": chunk})
            request = Request(
                f"https://translate.googleapis.com/translate_a/single?{query}",
                headers={"User-Agent": "SlumberGardenTrialUI/1.0"},
            )
            with urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
            translated_chunks.append("".join(segment[0] for segment in payload[0] if segment and segment[0]))
        return {"text": "".join(translated_chunks), "error": None, "provider": "google-direct"}
    except Exception as exc:  # noqa: BLE001
        return {"text": "", "error": str(exc), "provider": None}


def workflow_run_id(payload: dict[str, object], server_values: dict[str, object] | None = None) -> str | None:
    raw = payload.get("workflowRunId")
    if not raw and server_values:
        raw = server_values.get("workflowRunId")
    if not isinstance(raw, str) or not raw.strip():
        return None
    return slugify(raw)


def create_run_directory(section: str, workflow_id: str | None = None) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    parent = output_dir() / workflow_id if workflow_id else output_dir()
    parent.mkdir(parents=True, exist_ok=True)
    base = parent / f"{timestamp}_{slugify(section)}"
    candidate = base
    index = 2
    while candidate.exists():
        candidate = parent / f"{base.name}-{index}"
        index += 1
    return candidate


class TrialUIHandler(SimpleHTTPRequestHandler):
    server_version = "SlumberGardenTrialUI/1.0"

    def log_message(self, format: str, *args: object) -> None:
        sys.stderr.write("%s - %s\n" % (self.log_date_time_string(), format % args))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/":
                self.serve_file(STATIC_DIR / "index.html")
            elif path.startswith("/static/"):
                self.serve_file(STATIC_DIR / path.removeprefix("/static/"))
            elif path.startswith("/generated/"):
                self.serve_generated(path.removeprefix("/generated/"))
            elif path == "/api/config":
                self.api_config()
            elif path == "/api/prompt-file":
                self.api_get_prompt_file()
            elif path == "/api/runs":
                send_json(self, {"runs": list_runs()})
            else:
                send_error_json(self, "Not found.", HTTPStatus.NOT_FOUND)
        except Exception as exc:  # noqa: BLE001
            send_error_json(self, str(exc), HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/render-prompt":
                self.api_render_prompt()
            elif parsed.path == "/api/translate-prompt":
                self.api_translate_prompt()
            elif parsed.path == "/api/analyze-layout":
                self.api_analyze_layout()
            elif parsed.path == "/api/save-step":
                self.api_save_step()
            elif parsed.path == "/api/generate":
                self.api_generate()
            else:
                send_error_json(self, "Not found.", HTTPStatus.NOT_FOUND)
        except Exception as exc:  # noqa: BLE001
            send_error_json(self, str(exc), HTTPStatus.BAD_REQUEST)

    def do_PUT(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/prompt-file":
                self.api_put_prompt_file()
            else:
                send_error_json(self, "Not found.", HTTPStatus.NOT_FOUND)
        except Exception as exc:  # noqa: BLE001
            send_error_json(self, str(exc), HTTPStatus.BAD_REQUEST)

    def serve_file(self, path: Path) -> None:
        resolved = path.resolve()
        static_root = STATIC_DIR.resolve()
        if resolved != static_root and static_root not in resolved.parents:
            send_error_json(self, "Path is outside static directory.", HTTPStatus.FORBIDDEN)
            return
        if not resolved.exists() or not resolved.is_file():
            send_error_json(self, "File not found.", HTTPStatus.NOT_FOUND)
            return
        content_type = mimetypes.guess_type(resolved.name)[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(resolved.stat().st_size))
        self.end_headers()
        with resolved.open("rb") as file:
            shutil.copyfileobj(file, self.wfile)

    def serve_generated(self, relative_path: str) -> None:
        path = safe_generated_path(relative_path)
        if not path.exists() or not path.is_file():
            send_error_json(self, "File not found.", HTTPStatus.NOT_FOUND)
            return
        if path.suffix.lower() not in IMAGE_EXTENSIONS | TEXT_EXTENSIONS:
            send_error_json(self, "File type is not allowed.", HTTPStatus.FORBIDDEN)
            return
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(path.stat().st_size))
        self.end_headers()
        with path.open("rb") as file:
            shutil.copyfileobj(file, self.wfile)

    def api_config(self) -> None:
        load_dotenv_if_present([REPO_ROOT / ".env", SCRIPT_DIR / ".env"])
        markdown = load_markdown(prompt_file())
        available_sections = list_sections(markdown)
        send_json(
            self,
            {
                "sections": [section for section in TRIAL_SECTIONS if section in available_sections],
                "defaults": {
                    "model": DEFAULT_MODEL,
                    "aspectRatio": DEFAULT_ASPECT_RATIO,
                    "imageSize": DEFAULT_IMAGE_SIZE,
                    "promptFile": relative_to_repo(prompt_file()),
                    "outputDir": relative_to_repo(output_dir()),
                    "apiKeyConfigured": bool(os.environ.get("GEMINI_API_KEY") or (SCRIPT_DIR / ".env").exists()),
                    "translationConfigured": True,
                    "translationProvider": "google",
                },
                "objectCatalog": OBJECT_CATALOG,
                "sizePresets": SIZE_PRESETS,
                "workflowSteps": WORKFLOW_STEPS,
                "defaultDayPlan": DEFAULT_DAY_PLAN,
            },
        )

    def api_get_prompt_file(self) -> None:
        send_json(self, {"path": relative_to_repo(prompt_file()), "content": load_markdown(prompt_file())})

    def api_put_prompt_file(self) -> None:
        payload = read_json_body(self)
        content = payload.get("content")
        if not isinstance(content, str):
            raise ValueError("content is required.")
        prompt_file().write_text(content, encoding="utf-8")
        send_json(self, {"ok": True, "path": relative_to_repo(prompt_file())})

    def api_render_prompt(self) -> None:
        payload = read_json_body(self)
        rendered = render_prompt_for_payload(payload)
        translation = {"text": "", "error": None}
        if bool(payload.get("translatePrompt", False)):
            translation = translate_prompt_to_japanese(rendered.text)
        send_json(
            self,
            {
                "section": rendered.section,
                "text": rendered.text,
                "variables": rendered.variables,
                "missingPlaceholders": placeholder_list(rendered.text),
                "translation": translation,
            },
        )

    def api_translate_prompt(self) -> None:
        payload = read_json_body(self)
        text = payload.get("text")
        if not isinstance(text, str):
            raise ValueError("text is required.")
        send_json(self, {"translation": translate_prompt_to_japanese(text)})

    def api_analyze_layout(self) -> None:
        payload = read_json_body(self)
        image = load_payload_image(payload)
        analysis = analyze_foundation_layout(image)
        send_json(self, {"layout": analysis})

    def api_save_step(self) -> None:
        payload = read_json_body(self)
        opencv_debug_images = payload.get("opencvDebugImages")
        has_debug_images = isinstance(opencv_debug_images, list) and any(
            isinstance(entry, dict) and isinstance(entry.get("dataUrl"), str) and bool(entry.get("dataUrl"))
            for entry in opencv_debug_images
        )
        has_artifact = any(
            isinstance(payload.get(key), str) and payload[key]
            for key in (
                "inputImagePath",
                "inputImageDataUrl",
                "maskImagePath",
                "maskImageDataUrl",
                "overlayImageDataUrl",
                "foundationOverlayDataUrl",
            )
        ) or has_debug_images
        has_metadata = any(
            payload.get(key) is not None
            for key in (
                "layoutData",
                "sleepRecord",
                "placementData",
                "objectHistory",
                "dayPlan",
                "latestImagePath",
            )
        )
        if not has_artifact and not has_metadata and not bool(payload.get("allowMetadataOnly", False)):
            raise ValueError("No step artifact was provided.")

        step_id = str(payload.get("stepId") or "step")
        step_label = str(payload.get("stepLabel") or "Step")
        server_values = payload.get("serverValues", {})
        if not isinstance(server_values, dict):
            server_values = {}
        workflow_id = workflow_run_id(payload, server_values)
        run_dir = create_run_directory(f"{step_id}_{step_label}", workflow_id)
        run_dir.mkdir(parents=True, exist_ok=True)
        input_dir = run_dir / "inputs"

        current_image: Path | None = None
        input_image_path = payload.get("inputImagePath")
        if isinstance(input_image_path, str) and input_image_path:
            current_image = copy_generated_input(input_image_path, input_dir, "current_image")
        elif isinstance(payload.get("inputImageDataUrl"), str) and payload["inputImageDataUrl"]:
            current_image = save_data_url(str(payload["inputImageDataUrl"]), input_dir, "current_image")

        mask_image: Path | None = None
        mask_image_path = payload.get("maskImagePath")
        if isinstance(mask_image_path, str) and mask_image_path:
            mask_image = copy_generated_input(mask_image_path, run_dir, "image_01_mask")
        elif isinstance(payload.get("maskImageDataUrl"), str) and payload["maskImageDataUrl"]:
            mask_image = save_data_url(str(payload["maskImageDataUrl"]), run_dir, "image_01_mask")

        overlay_image: Path | None = None
        if isinstance(payload.get("overlayImageDataUrl"), str) and payload["overlayImageDataUrl"]:
            overlay_image = save_data_url(str(payload["overlayImageDataUrl"]), run_dir, "image_00_mask_overlay")

        foundation_overlay: Path | None = None
        if isinstance(payload.get("foundationOverlayDataUrl"), str) and payload["foundationOverlayDataUrl"]:
            foundation_overlay = save_data_url(str(payload["foundationOverlayDataUrl"]), run_dir, "image_00_foundation_overlay")

        saved_debug_images = save_debug_image_entries(opencv_debug_images, run_dir / "opencv_debug")

        prompt_text = payload.get("promptText")
        if isinstance(prompt_text, str) and prompt_text.strip():
            (run_dir / "prompt.txt").write_text(prompt_text.rstrip() + "\n", encoding="utf-8")

        prompt_translation = payload.get("promptTranslation")
        if isinstance(prompt_translation, str) and prompt_translation.strip():
            (run_dir / "prompt_ja.txt").write_text(prompt_translation.rstrip() + "\n", encoding="utf-8")

        metadata = {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "source": "web-ui",
            "workflow_run_id": workflow_id,
            "step_kind": "artifact",
            "step_id": step_id,
            "step_label": step_label,
            "section": step_label,
            "server_values": server_values,
            "input_image": str(current_image) if current_image else None,
            "mask_image": str(mask_image) if mask_image else None,
            "overlay_image": str(overlay_image) if overlay_image else None,
            "foundation_overlay": str(foundation_overlay) if foundation_overlay else None,
            "opencv_debug_images": saved_debug_images,
            "layout_data": payload.get("layoutData"),
            "sleep_record": payload.get("sleepRecord"),
            "placement_data": payload.get("placementData"),
            "object_history": payload.get("objectHistory"),
            "day_plan": payload.get("dayPlan"),
            "latest_image_path": payload.get("latestImagePath"),
            "prompt_translation_provider": payload.get("promptTranslationProvider"),
        }
        (run_dir / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        send_json(self, {"run": run_summary(run_dir, include_text=True), "runs": list_runs()})

    def api_generate(self) -> None:
        payload = read_json_body(self)
        section = str(payload.get("section", ""))
        if not section:
            raise ValueError("section is required.")

        variables = build_variables(payload)
        prompt_text = str(payload.get("promptText") or "")
        if prompt_text:
            rendered = RenderedPrompt(section=section, text=prompt_text, variables=variables)
        else:
            rendered = render_prompt(prompt_file(), section, variables, allow_placeholders=False)

        unresolved = placeholder_list(rendered.text)
        if unresolved and not bool(payload.get("allowPlaceholders", False)):
            raise ValueError("Unresolved placeholders: " + ", ".join(unresolved))

        server_values = payload.get("serverValues", {})
        if not isinstance(server_values, dict):
            server_values = {}

        step_id = str(server_values.get("stepId") or ("step1" if section == "初期状態生成プロンプト" else "step5"))
        step_label = str(server_values.get("stepLabel") or ("初期状態生成" if step_id == "step1" else "inpainting実施"))
        workflow_id = workflow_run_id(payload, server_values)
        run_dir = create_run_directory(f"{step_id}_{step_label}_{section}", workflow_id)
        input_dir = run_dir / "inputs"

        input_image: Path | None = None
        mask_image: Path | None = None

        input_image_path = payload.get("inputImagePath")
        if isinstance(input_image_path, str) and input_image_path:
            input_image = copy_generated_input(input_image_path, input_dir, "current_image")
        elif isinstance(payload.get("inputImageDataUrl"), str) and payload["inputImageDataUrl"]:
            input_image = save_data_url(str(payload["inputImageDataUrl"]), input_dir, "current_image")

        mask_image_path = payload.get("maskImagePath")
        if isinstance(mask_image_path, str) and mask_image_path:
            mask_image = copy_generated_input(mask_image_path, input_dir, "mask_image")
        elif isinstance(payload.get("maskImageDataUrl"), str) and payload["maskImageDataUrl"]:
            mask_image = save_data_url(str(payload["maskImageDataUrl"]), input_dir, "mask_image")

        model = str(payload.get("model") or DEFAULT_MODEL)
        aspect_ratio = str(payload.get("aspectRatio") or DEFAULT_ASPECT_RATIO)
        image_size = str(payload.get("imageSize") or DEFAULT_IMAGE_SIZE)
        prompt_translation = str(payload.get("promptTranslation") or "")
        prompt_translation_provider = str(payload.get("promptTranslationProvider") or "")
        prompt_translation_error = None
        if not prompt_translation:
            translation = translate_prompt_to_japanese(rendered.text)
            prompt_translation = translation.get("text") or ""
            prompt_translation_error = translation.get("error")
            prompt_translation_provider = translation.get("provider") or ""

        write_run_files(
            rendered,
            run_dir,
            model=model,
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            prompt_file=prompt_file(),
            input_image=input_image,
            mask_image=mask_image,
            dry_run=False,
            extra_metadata={
                "source": "web-ui",
                "workflow_run_id": workflow_id,
                "step_kind": "generate",
                "step_id": step_id,
                "step_label": step_label,
                "server_values": server_values,
                "prompt_translation_provider": prompt_translation_provider,
                "unresolved_placeholders": unresolved,
            },
            prompt_translation=prompt_translation,
            prompt_translation_error=prompt_translation_error,
        )

        call_gemini(
            rendered,
            model=model,
            aspect_ratio=aspect_ratio,
            image_size=image_size,
            input_image=input_image,
            mask_image=mask_image,
            out_dir=run_dir,
        )

        send_json(self, {"run": run_summary(run_dir, include_text=True), "runs": list_runs()})


def main() -> int:
    os.chdir(REPO_ROOT)
    port = int(os.environ.get("SLUMBER_GARDEN_TRIAL_UI_PORT", "8765"))
    host = os.environ.get("SLUMBER_GARDEN_TRIAL_UI_HOST", "127.0.0.1")
    server = ThreadingHTTPServer((host, port), TrialUIHandler)
    print(f"Slumber Garden image trial UI: http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
