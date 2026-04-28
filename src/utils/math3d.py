from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SphericalCoord:
    azimuth_deg: float
    elevation_deg: float
    radius: float


def deg2rad(value: float) -> float:
    return value * math.pi / 180.0


def spherical_to_cartesian(coord: SphericalCoord) -> np.ndarray:
    az = deg2rad(coord.azimuth_deg)
    el = deg2rad(coord.elevation_deg)
    r = coord.radius
    x = r * math.cos(el) * math.cos(az)
    y = r * math.cos(el) * math.sin(az)
    z = r * math.sin(el)
    return np.array([x, y, z], dtype=np.float64)


def normalize(v: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    n = np.linalg.norm(v)
    if n < eps:
        raise ValueError("Zero-length vector")
    return v / n


def look_at_matrix(camera_position: np.ndarray, target: np.ndarray, up: np.ndarray) -> np.ndarray:
    """Create camera-to-world matrix with Blender convention (-Z forward, Y up in camera local)."""
    forward = normalize(target - camera_position)
    right = np.cross(forward, up)
    if np.linalg.norm(right) < 1e-8:
        fallback_up = np.array([0.0, 1.0, 0.0], dtype=np.float64)
        right = np.cross(forward, fallback_up)
    right = normalize(right)
    true_up = normalize(np.cross(right, forward))

    rot = np.eye(3, dtype=np.float64)
    rot[:, 0] = right
    rot[:, 1] = true_up
    rot[:, 2] = -forward

    pose = np.eye(4, dtype=np.float64)
    pose[:3, :3] = rot
    pose[:3, 3] = camera_position
    return pose
