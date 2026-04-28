from __future__ import annotations

from src.scene.bbox_utils import BBoxInfo


def validate_camera_radius(radius: float, bbox: BBoxInfo) -> None:
    if radius <= 0.0:
        raise ValueError("Camera radius must be positive")
    max_edge = max(bbox.size_xyz)
    if max_edge <= 0.0:
        raise ValueError("Object bbox is degenerate")
    if radius < max_edge * 0.25:
        raise ValueError("Camera radius too small relative to object size")
