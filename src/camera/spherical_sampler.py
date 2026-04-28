from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class CameraSample:
    azimuth_deg: float
    elevation_deg: float
    radius_scale: float = 1.0


def _linspace(spec: dict[str, Any]) -> np.ndarray:
    start = float(spec["start"])
    end = float(spec["end"])
    num = int(spec["num"])
    endpoint = bool(spec.get("endpoint", True))
    if num <= 0:
        raise ValueError("num must be positive")
    return np.linspace(start, end, num=num, endpoint=endpoint)


def sample_spherical(config: dict[str, Any]) -> list[CameraSample]:
    mode = config.get("mode", "spherical_grid")
    hemisphere = config.get("hemisphere", "full")

    if mode == "spherical_grid":
        azimuths = _linspace(config["azimuth_deg"])
        elevations = _linspace(config["elevation_deg"])
        samples = [CameraSample(float(az), float(el)) for el in elevations for az in azimuths]
    elif mode == "horizontal_ring":
        azimuths = _linspace(config["azimuth_deg"])
        el = float(config.get("fixed_elevation_deg", 0.0))
        samples = [CameraSample(float(az), el) for az in azimuths]
    elif mode == "fixed_elevation":
        azimuths = _linspace(config["azimuth_deg"])
        el = float(config["fixed_elevation_deg"])
        samples = [CameraSample(float(az), el) for az in azimuths]
    elif mode == "random_sphere":
        count = int(config.get("random_count", 32))
        rng = np.random.default_rng(int(config.get("random_seed", 42)))
        azimuths = rng.uniform(0.0, 360.0, size=count)
        if hemisphere == "upper":
            elevations = rng.uniform(0.0, 90.0, size=count)
        else:
            elevations = rng.uniform(-90.0, 90.0, size=count)
        samples = [CameraSample(float(az), float(el)) for az, el in zip(azimuths, elevations)]
    else:
        raise ValueError(f"Unsupported sampler mode: {mode}")

    if hemisphere == "upper":
        samples = [s for s in samples if s.elevation_deg >= 0.0]

    return samples
