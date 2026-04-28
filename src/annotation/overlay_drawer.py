from __future__ import annotations

from typing import Any

from PIL import Image, ImageDraw, ImageFont


def _to_rgba(values: list[int], default_alpha: int = 255) -> tuple[int, int, int, int]:
    if len(values) == 3:
        return (values[0], values[1], values[2], default_alpha)
    if len(values) == 4:
        return (values[0], values[1], values[2], values[3])
    raise ValueError("Color must have 3 or 4 values")


def draw_overlay(image: Image.Image, text_lines: list[str], preview_cfg: dict[str, Any]) -> Image.Image:
    margin = int(preview_cfg.get("margin", 12))
    font_size = int(preview_cfg.get("font_size", 16))
    line_spacing = int(preview_cfg.get("line_spacing", 4))
    text_color = _to_rgba(preview_cfg.get("text_color", [255, 255, 255]), default_alpha=255)
    bg_color = _to_rgba(preview_cfg.get("background_color", [0, 0, 0, 128]), default_alpha=128)

    out = image.convert("RGBA")
    overlay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    try:
        font = ImageFont.truetype("arial.ttf", size=font_size)
    except Exception:
        font = ImageFont.load_default()

    line_heights = []
    max_width = 0
    for line in text_lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        line_heights.append(height)
        max_width = max(max_width, width)

    panel_h = sum(line_heights) + line_spacing * max(0, len(text_lines) - 1) + margin * 2
    panel_w = max_width + margin * 2

    draw.rectangle([(margin, margin), (margin + panel_w, margin + panel_h)], fill=bg_color)

    y = margin * 2
    for line, h in zip(text_lines, line_heights):
        draw.text((margin * 2, y), line, fill=text_color, font=font)
        y += h + line_spacing

    return Image.alpha_composite(out, overlay).convert("RGB")
