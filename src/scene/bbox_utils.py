from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from src.camera.radius_policy import BBoxMetrics


@dataclass(frozen=True)
class BBoxInfo:
    min_xyz: tuple[float, float, float]
    max_xyz: tuple[float, float, float]
    center_xyz: tuple[float, float, float]
    size_xyz: tuple[float, float, float]
    diagonal: float


def compute_bbox_info(objects: list[Any]) -> BBoxInfo:
    if not objects:
        raise ValueError("Cannot compute BBox for empty objects")

    all_points: list[np.ndarray] = []
    for obj in objects:
        bbox = np.asarray(obj.get_bound_box(), dtype=np.float64)
        if bbox.shape != (8, 3):
            raise ValueError("Each object bbox must be shape (8,3)")
        all_points.append(bbox)

    points = np.concatenate(all_points, axis=0)
    min_v = points.min(axis=0)
    max_v = points.max(axis=0)
    size = max_v - min_v
    center = (min_v + max_v) * 0.5
    diag = float(np.linalg.norm(size))

    return BBoxInfo(
        min_xyz=(float(min_v[0]), float(min_v[1]), float(min_v[2])),
        max_xyz=(float(max_v[0]), float(max_v[1]), float(max_v[2])),
        center_xyz=(float(center[0]), float(center[1]), float(center[2])),
        size_xyz=(float(size[0]), float(size[1]), float(size[2])),
        diagonal=diag,
    )


def to_metrics(info: BBoxInfo) -> BBoxMetrics:
    sx, sy, sz = info.size_xyz
    return BBoxMetrics(size_xyz=info.size_xyz, max_edge=max(sx, sy, sz), height=sz, diagonal=info.diagonal)
