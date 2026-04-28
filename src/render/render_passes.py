from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RenderPassConfig:
    rgb: bool
    depth: bool
    normal: bool
    mask: bool


def configure_render_passes(bproc: Any, outputs_cfg: dict) -> RenderPassConfig:
    rgb = bool(outputs_cfg.get("rgb", True))
    depth = bool(outputs_cfg.get("depth", False))
    normal = bool(outputs_cfg.get("normal", False))
    mask = bool(outputs_cfg.get("mask", False))

    if depth:
        bproc.renderer.enable_depth_output(activate_antialiasing=False)
    if normal:
        bproc.renderer.enable_normals_output()
    if mask:
        try:
            bproc.renderer.enable_segmentation_output(map_by=["class"])
        except TypeError:
            bproc.renderer.enable_segmentation_output(map_by="class")

    return RenderPassConfig(rgb=rgb, depth=depth, normal=normal, mask=mask)
