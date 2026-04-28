from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Intrinsics:
    mode: str
    width: int
    height: int
    fov_deg: float | None = None
    fx: float | None = None
    fy: float | None = None
    cx: float | None = None
    cy: float | None = None


def resolve_intrinsics(camera_cfg: dict[str, Any], width: int, height: int) -> Intrinsics:
    intr_cfg = camera_cfg.get("intrinsics", {})
    mode = intr_cfg.get("mode", "fov")
    if mode == "fov":
        fov_deg = float(intr_cfg.get("fov_deg", 50.0))
        fov_rad = math.radians(fov_deg)
        fx = fy = (width * 0.5) / math.tan(fov_rad * 0.5)
        cx = width * 0.5
        cy = height * 0.5
        return Intrinsics(mode=mode, width=width, height=height, fov_deg=fov_deg, fx=fx, fy=fy, cx=cx, cy=cy)
    if mode == "k_matrix":
        fx = float(intr_cfg["fx"])
        fy = float(intr_cfg["fy"])
        cx = float(intr_cfg.get("cx", width * 0.5))
        cy = float(intr_cfg.get("cy", height * 0.5))
        fov_rad = 2.0 * math.atan((width * 0.5) / fx)
        return Intrinsics(mode=mode, width=width, height=height, fov_deg=math.degrees(fov_rad), fx=fx, fy=fy, cx=cx, cy=cy)
    raise ValueError(f"Unsupported intrinsics mode: {mode}")


def apply_intrinsics_to_blenderproc(bproc: Any, intr: Intrinsics) -> None:
    if intr.fx is None or intr.fy is None or intr.cx is None or intr.cy is None:
        raise ValueError("Invalid intrinsics")
    k = [[intr.fx, 0.0, intr.cx], [0.0, intr.fy, intr.cy], [0.0, 0.0, 1.0]]
    bproc.camera.set_intrinsics_from_K_matrix(k, intr.width, intr.height)
