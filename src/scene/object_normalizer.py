from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.camera.radius_policy import select_representative_size
from src.scene.bbox_utils import compute_bbox_info, to_metrics


@dataclass(frozen=True)
class NormalizationResult:
    scale_applied: float
    translation_applied: tuple[float, float, float]


def _translate_objects(objects: list[Any], dx: float, dy: float, dz: float) -> None:
    for obj in objects:
        loc = obj.get_location()
        obj.set_location([loc[0] + dx, loc[1] + dy, loc[2] + dz])


def _scale_objects_uniform(objects: list[Any], scale: float) -> None:
    for obj in objects:
        loc = obj.get_location()
        obj.set_location([loc[0] * scale, loc[1] * scale, loc[2] * scale])
        s = obj.get_scale()
        obj.set_scale([s[0] * scale, s[1] * scale, s[2] * scale])


def normalize_objects(objects: list[Any], normalization_cfg: dict) -> NormalizationResult:
    info = compute_bbox_info(objects)
    cx, cy, cz = info.center_xyz
    min_z = info.min_xyz[2]

    origin_mode = normalization_cfg.get("origin_mode", "bbox_center")
    if origin_mode == "bbox_center":
        tx, ty, tz = -cx, -cy, -cz
    elif origin_mode == "bottom_center":
        tx, ty, tz = -cx, -cy, -min_z
    else:
        raise ValueError(f"Unsupported origin_mode: {origin_mode}")

    _translate_objects(objects, tx, ty, tz)

    target_size = float(normalization_cfg.get("target_size", 1.0))
    metric_name = normalization_cfg.get("representative_metric", "max_edge")
    scale_factor = float(normalization_cfg.get("scale_factor", 1.0))

    post_info = compute_bbox_info(objects)
    rep_size = select_representative_size(to_metrics(post_info), metric_name)
    if rep_size <= 0.0:
        raise ValueError("Representative BBox size must be positive")

    uniform_scale = (target_size / rep_size) * scale_factor
    _scale_objects_uniform(objects, uniform_scale)

    return NormalizationResult(scale_applied=uniform_scale, translation_applied=(tx, ty, tz))
