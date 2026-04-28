from __future__ import annotations

from typing import Any


def build_lighting(bproc: Any, lighting_cfg: dict) -> None:
    light_type = lighting_cfg.get("type", "point")
    if light_type == "point":
        point_cfg = lighting_cfg.get("point", {})
        light = bproc.types.Light()
        light.set_type("POINT")
        light.set_location(point_cfg.get("location", [2.5, -2.0, 3.0]))
        light.set_energy(float(point_cfg.get("energy", 700.0)))
        return

    raise ValueError(f"Unsupported lighting type: {light_type}")
