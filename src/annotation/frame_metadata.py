from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.camera.pose_generator import CameraPoseRecord
from src.scene.bbox_utils import BBoxInfo


@dataclass(frozen=True)
class FrameMetadataInput:
    frame_id: int
    object_path: Path
    object_name: str
    run_name: str
    scale_factor: float
    bbox: BBoxInfo
    pose: CameraPoseRecord
    look_at: tuple[float, float, float]
    image_size: tuple[int, int]
    intrinsics: dict[str, float]
    render_passes: dict[str, bool]
    seed: int
    config_hash: str


def build_frame_metadata(inp: FrameMetadataInput) -> dict[str, Any]:
    return {
        "frame_id": inp.frame_id,
        "object_path": str(inp.object_path),
        "object_name": inp.object_name,
        "run_name": inp.run_name,
        "scale_factor": inp.scale_factor,
        "bbox_size": list(inp.bbox.size_xyz),
        "bbox_diagonal": inp.bbox.diagonal,
        "camera_radius": inp.pose.radius,
        "azimuth_deg": inp.pose.azimuth_deg,
        "elevation_deg": inp.pose.elevation_deg,
        "theta_deg": inp.pose.azimuth_deg,
        "phi_deg": inp.pose.elevation_deg,
        "camera_location": list(inp.pose.location_xyz),
        "look_at_point": list(inp.look_at),
        "image_width": inp.image_size[0],
        "image_height": inp.image_size[1],
        "intrinsics": inp.intrinsics,
        "render_passes": inp.render_passes,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "seed": inp.seed,
        "config_hash": inp.config_hash,
    }
