from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class BBoxMetrics:
    size_xyz: tuple[float, float, float]
    max_edge: float
    height: float
    diagonal: float


@dataclass(frozen=True)
class RadiusPolicyInput:
    bbox: BBoxMetrics
    fov_deg: float
    representative_metric: str = "max_edge"
    frame_fill_ratio: float = 0.75
    safety_margin: float = 1.0
    distance_scale: float = 1.0


def select_representative_size(bbox: BBoxMetrics, metric: str) -> float:
    if metric == "max_edge":
        return bbox.max_edge
    if metric == "height":
        return bbox.height
    if metric == "diagonal":
        return bbox.diagonal
    raise ValueError(f"Unsupported representative metric: {metric}")


def compute_camera_radius(policy_input: RadiusPolicyInput) -> float:
    if policy_input.fov_deg <= 0.0 or policy_input.fov_deg >= 179.0:
        raise ValueError("fov_deg must be in (0, 179)")
    if policy_input.frame_fill_ratio <= 0.0 or policy_input.frame_fill_ratio >= 1.0:
        raise ValueError("frame_fill_ratio must be in (0,1)")

    size = select_representative_size(policy_input.bbox, policy_input.representative_metric)
    fov_rad = math.radians(policy_input.fov_deg)

    target_span = size / policy_input.frame_fill_ratio
    base_radius = (target_span * 0.5) / math.tan(fov_rad * 0.5)

    return base_radius * policy_input.safety_margin * policy_input.distance_scale
