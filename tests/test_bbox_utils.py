from __future__ import annotations

import numpy as np

from src.scene.bbox_utils import compute_bbox_info, to_metrics


class FakeObj:
    def __init__(self, bbox_points: np.ndarray) -> None:
        self._bbox = bbox_points

    def get_bound_box(self) -> np.ndarray:
        return self._bbox


def _cube_bbox(min_xyz, max_xyz) -> np.ndarray:
    x0, y0, z0 = min_xyz
    x1, y1, z1 = max_xyz
    return np.array(
        [
            [x0, y0, z0],
            [x1, y0, z0],
            [x0, y1, z0],
            [x1, y1, z0],
            [x0, y0, z1],
            [x1, y0, z1],
            [x0, y1, z1],
            [x1, y1, z1],
        ],
        dtype=np.float64,
    )


def test_compute_bbox_info_with_two_objects() -> None:
    o1 = FakeObj(_cube_bbox((0, 0, 0), (1, 1, 1)))
    o2 = FakeObj(_cube_bbox((-2, -1, 0), (0, 1, 2)))

    info = compute_bbox_info([o1, o2])
    assert info.min_xyz == (-2.0, -1.0, 0.0)
    assert info.max_xyz == (1.0, 1.0, 2.0)
    assert info.size_xyz == (3.0, 2.0, 2.0)

    metrics = to_metrics(info)
    assert metrics.max_edge == 3.0
    assert metrics.height == 2.0
