from __future__ import annotations

import numpy as np

from src.camera.pose_generator import generate_camera_pose
from src.camera.spherical_sampler import CameraSample


def test_generate_camera_pose_translation_matches_radius() -> None:
    sample = CameraSample(azimuth_deg=0.0, elevation_deg=0.0)
    pose = generate_camera_pose(
        frame_id=0,
        sample=sample,
        radius=2.0,
        target_xyz=(0.0, 0.0, 0.0),
        up_xyz=(0.0, 0.0, 1.0),
    )
    assert np.allclose(np.array(pose.location_xyz), np.array([2.0, 0.0, 0.0]), atol=1e-6)


def test_generate_camera_pose_is_4x4_matrix() -> None:
    sample = CameraSample(azimuth_deg=45.0, elevation_deg=30.0)
    pose = generate_camera_pose(
        frame_id=1,
        sample=sample,
        radius=3.0,
        target_xyz=(0.0, 0.0, 0.0),
        up_xyz=(0.0, 0.0, 1.0),
    )
    assert pose.c2w.shape == (4, 4)
    assert np.isclose(pose.c2w[3, 3], 1.0)
