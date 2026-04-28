from __future__ import annotations

from pathlib import Path

from PIL import Image


def write_gif(frames: list[Image.Image], out_path: Path, fps: int = 12, loop: int = 0) -> Path:
    if not frames:
        raise ValueError("No frames were provided for GIF output")
    duration_ms = max(1, int(1000 / max(1, fps)))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgb_frames = [f.convert("RGB") for f in frames]
    rgb_frames[0].save(
        out_path,
        save_all=True,
        append_images=rgb_frames[1:],
        duration=duration_ms,
        loop=loop,
        optimize=False,
    )
    return out_path
