#!/usr/bin/env python3
"""Run Slumber Garden image-generation prompt trials with Gemini.

The script reads prompt templates from markdown code blocks, replaces simple
{placeholders}, and saves every output plus the rendered prompt for review.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


DEFAULT_PROMPT_FILE = Path("prompt/verification_image_generation.md")
DEFAULT_OUTPUT_DIR = Path("prompt/generated")
DEFAULT_MODEL = "gemini-3-pro-image-preview"
DEFAULT_ASPECT_RATIO = "1:1"
DEFAULT_IMAGE_SIZE = "1K"
COMMON_SECTION = "共通 inpainting 制約"
PLACEHOLDER_PATTERN = re.compile(r"\{([A-Za-z0-9_]+)\}")


@dataclass(frozen=True)
class RenderedPrompt:
    section: str
    text: str
    variables: dict[str, str]


def slugify(value: str) -> str:
    normalized = re.sub(r"\s+", "-", value.strip())
    normalized = re.sub(r"[^\w_.-]+", "-", normalized, flags=re.UNICODE)
    normalized = normalized.strip("-")
    return normalized or "trial"


def load_markdown(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8")


def iter_headings(markdown: str) -> Iterable[tuple[int, str, int, int]]:
    pattern = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
    matches = list(pattern.finditer(markdown))
    for index, match in enumerate(matches):
        level = len(match.group(1))
        title = match.group(2).strip()
        start = match.end()
        end = len(markdown)
        for next_match in matches[index + 1 :]:
            if len(next_match.group(1)) <= level:
                end = next_match.start()
                break
        yield level, title, start, end


def list_sections(markdown: str) -> list[str]:
    sections: list[str] = []
    for _level, title, start, end in iter_headings(markdown):
        body = markdown[start:end]
        if "```" in body:
            sections.append(title)
    return sections


def extract_first_code_block(markdown: str, section_title: str) -> str:
    for _level, title, start, end in iter_headings(markdown):
        if title != section_title:
            continue
        body = markdown[start:end]
        match = re.search(r"```(?:[A-Za-z0-9_-]+)?\n(.*?)\n```", body, re.DOTALL)
        if not match:
            raise ValueError(f"No fenced code block found under section: {section_title}")
        return match.group(1).strip()
    raise ValueError(f"Section not found: {section_title}")


def parse_vars(values: list[str]) -> dict[str, str]:
    variables: dict[str, str] = {}
    for value in values:
        if "=" not in value:
            raise ValueError(f"--var must be KEY=VALUE, got: {value}")
        key, parsed_value = value.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"--var key is empty: {value}")
        variables[key] = parsed_value.strip()
    return variables


def load_dotenv_if_present(paths: Iterable[Path]) -> None:
    for path in paths:
        if not path.exists():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def render_prompt(prompt_file: Path, section: str, variables: dict[str, str], allow_placeholders: bool) -> RenderedPrompt:
    markdown = load_markdown(prompt_file)
    template = extract_first_code_block(markdown, section)

    if "{COMMON_INPAINTING_CONSTRAINT}" in template:
        common = extract_first_code_block(markdown, COMMON_SECTION)
        template = template.replace("{COMMON_INPAINTING_CONSTRAINT}", common)

    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in variables:
            return variables[key]
        return match.group(0)

    rendered = PLACEHOLDER_PATTERN.sub(replace, template)
    missing = sorted(set(PLACEHOLDER_PATTERN.findall(rendered)))
    if missing and not allow_placeholders:
        missing_text = ", ".join(missing)
        raise ValueError(f"Missing values for placeholders: {missing_text}")

    return RenderedPrompt(section=section, text=rendered, variables=variables)


def load_image(path: Path):
    from PIL import Image

    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")
    image = Image.open(path)
    image.load()
    return image


def image_extension(mime_type: str | None, fallback: str = ".png") -> str:
    if not mime_type:
        return fallback
    return mimetypes.guess_extension(mime_type) or fallback


def save_response_outputs(response, out_dir: Path) -> list[Path]:
    saved: list[Path] = []
    text_chunks: list[str] = []
    image_index = 0

    parts = getattr(response, "parts", None) or []
    for part in parts:
        inline_data = getattr(part, "inline_data", None)
        if inline_data and getattr(inline_data, "data", None):
            ext = image_extension(getattr(inline_data, "mime_type", None))
            output_path = out_dir / f"image_{image_index:02d}{ext}"
            output_path.write_bytes(inline_data.data)
            saved.append(output_path)
            image_index += 1
            continue

        text = getattr(part, "text", None)
        if text:
            text_chunks.append(text)

    if not parts:
        response_text = getattr(response, "text", None)
        if response_text:
            text_chunks.append(response_text)

    if text_chunks:
        text_path = out_dir / "response.txt"
        text_path.write_text("\n\n".join(text_chunks), encoding="utf-8")
        saved.append(text_path)

    if not saved:
        raise RuntimeError("Gemini returned no image or text parts.")

    return saved


def call_gemini(
    rendered: RenderedPrompt,
    *,
    model: str,
    aspect_ratio: str,
    image_size: str,
    input_image: Path | None,
    mask_image: Path | None,
    out_dir: Path,
) -> list[Path]:
    from google import genai
    from google.genai import types

    load_dotenv_if_present([Path(".env"), Path("tools/image_generation/.env")])
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError("GEMINI_API_KEY is not set.")

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    contents: list[object] = [rendered.text]
    if input_image:
        contents.append(load_image(input_image))
    if mask_image:
        contents.append(
            "The following image is the inpainting mask. White means editable area; black means protected area."
        )
        contents.append(load_image(mask_image))

    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "IMAGE"],
            image_config=types.ImageConfig(
                aspect_ratio=aspect_ratio,
                image_size=image_size,
            ),
        ),
    )

    return save_response_outputs(response, out_dir)


def write_run_files(
    rendered: RenderedPrompt,
    out_dir: Path,
    *,
    model: str,
    aspect_ratio: str,
    image_size: str,
    prompt_file: Path,
    input_image: Path | None,
    mask_image: Path | None,
    dry_run: bool,
    extra_metadata: dict[str, object] | None = None,
    prompt_translation: str | None = None,
    prompt_translation_error: str | None = None,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "prompt.txt").write_text(rendered.text + "\n", encoding="utf-8")
    if prompt_translation:
        (out_dir / "prompt_ja.txt").write_text(prompt_translation.rstrip() + "\n", encoding="utf-8")
    metadata = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "dry_run": dry_run,
        "model": model,
        "aspect_ratio": aspect_ratio,
        "image_size": image_size,
        "prompt_file": str(prompt_file),
        "section": rendered.section,
        "variables": rendered.variables,
        "input_image": str(input_image) if input_image else None,
        "mask_image": str(mask_image) if mask_image else None,
        "prompt_translation": "prompt_ja.txt" if prompt_translation else None,
        "prompt_translation_error": prompt_translation_error,
    }
    if extra_metadata:
        metadata.update(extra_metadata)
    (out_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Gemini image trials for Slumber Garden.")
    parser.add_argument("--prompt-file", type=Path, default=DEFAULT_PROMPT_FILE)
    parser.add_argument("--section", help="Markdown heading that contains the prompt code block.")
    parser.add_argument("--list-sections", action="store_true")
    parser.add_argument("--var", action="append", default=[], help="Template variable as KEY=VALUE. Repeatable.")
    parser.add_argument("--allow-placeholders", action="store_true")
    parser.add_argument("--input-image", type=Path, help="Current garden image for edit/inpainting trials.")
    parser.add_argument("--mask-image", type=Path, help="Black/white inpainting mask image.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--aspect-ratio", default=DEFAULT_ASPECT_RATIO)
    parser.add_argument("--image-size", default=DEFAULT_IMAGE_SIZE)
    parser.add_argument("--dry-run", action="store_true", help="Render prompt and metadata without calling Gemini.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    markdown = load_markdown(args.prompt_file)
    if args.list_sections:
        for section in list_sections(markdown):
            print(section)
        return 0

    if not args.section:
        parser.error("--section is required unless --list-sections is used.")

    variables = parse_vars(args.var)
    rendered = render_prompt(args.prompt_file, args.section, variables, args.allow_placeholders)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = args.out_dir / f"{timestamp}_{slugify(args.section)}"
    write_run_files(
        rendered,
        out_dir,
        model=args.model,
        aspect_ratio=args.aspect_ratio,
        image_size=args.image_size,
        prompt_file=args.prompt_file,
        input_image=args.input_image,
        mask_image=args.mask_image,
        dry_run=args.dry_run,
    )

    if args.dry_run:
        print(f"Rendered prompt: {out_dir / 'prompt.txt'}")
        print(f"Metadata: {out_dir / 'metadata.json'}")
        return 0

    saved = call_gemini(
        rendered,
        model=args.model,
        aspect_ratio=args.aspect_ratio,
        image_size=args.image_size,
        input_image=args.input_image,
        mask_image=args.mask_image,
        out_dir=out_dir,
    )

    print(f"Run directory: {out_dir}")
    for path in saved:
        print(f"Saved: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
