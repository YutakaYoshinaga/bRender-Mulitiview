from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RenderResult:
    colors: list
    depth: list | None
    normals: list | None
    masks: list | None


def _extract_masks(data: dict[str, Any]) -> list | None:
    for key in ("class_segmaps", "instance_segmaps", "segmentation"):
        if key in data:
            return data[key]
    return None


def render_frames(bproc: Any, width: int, height: int, samples: int) -> RenderResult:
    if hasattr(bproc.renderer, "set_max_amount_of_samples"):
        bproc.renderer.set_max_amount_of_samples(int(samples))

    if hasattr(bproc.camera, "set_resolution"):
        bproc.camera.set_resolution(int(width), int(height))
    elif hasattr(bproc.renderer, "set_resolution"):
        bproc.renderer.set_resolution(int(width), int(height))
    else:
        raise AttributeError("No compatible set_resolution API found in bproc.camera/bproc.renderer")

    data = bproc.renderer.render()

    return RenderResult(
        colors=data.get("colors", []),
        depth=data.get("depth") or data.get("distance"),
        normals=data.get("normals"),
        masks=_extract_masks(data),
    )
