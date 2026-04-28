from __future__ import annotations

from pathlib import Path

import numpy as np

from src.camera.pose_generator import CameraPoseRecord


def save_camera_hemisphere_plot(
    poses: list[CameraPoseRecord],
    out_path: Path,
    title: str = "Camera positions",
    only_upper: bool = False,
) -> None:
    try:
        import matplotlib.pyplot as plt
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("matplotlib is required for camera plot output") from exc

    points = np.array([p.location_xyz for p in poses], dtype=np.float64)
    if points.size == 0:
        raise ValueError("No camera poses for plotting")

    if only_upper:
        points = points[points[:, 2] >= 0.0]
        if points.size == 0:
            raise ValueError("No upper-hemisphere camera points to plot")

    fig = plt.figure(figsize=(7, 6))
    ax = fig.add_subplot(111, projection="3d")

    ax.scatter(points[:, 0], points[:, 1], points[:, 2], c=points[:, 2], cmap="viridis", s=22)
    ax.scatter([0.0], [0.0], [0.0], c="red", s=40, label="object center")

    max_range = float(np.abs(points).max())
    lim = max_range * 1.1 if max_range > 0 else 1.0
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(0.0 if only_upper else -lim, lim)

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_title(title)
    ax.legend(loc="upper right")

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)
