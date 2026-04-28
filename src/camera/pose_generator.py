from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from src.camera.spherical_sampler import CameraSample
from src.utils.math3d import SphericalCoord, look_at_matrix, spherical_to_cartesian


@dataclass(frozen=True)
class CameraPoseRecord:
    frame_id: int
    azimuth_deg: float
    elevation_deg: float
    radius: float
    location_xyz: tuple[float, float, float]
    c2w: np.ndarray


def generate_camera_pose(
    frame_id: int,
    sample: CameraSample,
    radius: float,
    target_xyz: tuple[float, float, float],
    up_xyz: tuple[float, float, float],
) -> CameraPoseRecord:
    coord = SphericalCoord(
        azimuth_deg=sample.azimuth_deg,
        elevation_deg=sample.elevation_deg,
        radius=radius * sample.radius_scale,
    )
    offset = spherical_to_cartesian(coord)
    target = np.array(target_xyz, dtype=np.float64)
    up = np.array(up_xyz, dtype=np.float64)
    camera_pos = target + offset
    c2w = look_at_matrix(camera_pos, target, up)

    return CameraPoseRecord(
        frame_id=frame_id,
        azimuth_deg=sample.azimuth_deg,
        elevation_deg=sample.elevation_deg,
        radius=radius * sample.radius_scale,
        location_xyz=(float(camera_pos[0]), float(camera_pos[1]), float(camera_pos[2])),
        c2w=c2w,
    )
