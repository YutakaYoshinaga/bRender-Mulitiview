from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


def validate_object_path(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Object file not found: {path}")
    if not path.is_file():
        raise ValueError(f"Object path is not a file: {path}")


def validate_loaded_objects(objects: list[Any]) -> None:
    if not objects:
        raise ValueError("No objects were loaded")

    point_count = 0
    for obj in objects:
        bbox = np.asarray(obj.get_bound_box(), dtype=np.float64)
        if bbox.shape != (8, 3):
            raise ValueError("Invalid bbox shape in loaded object")
        span = bbox.max(axis=0) - bbox.min(axis=0)
        point_count += int((span > 0.0).sum())

    if point_count == 0:
        raise ValueError("Loaded object appears empty")
