from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


def write_summary_csv(out_path: Path, records: list[dict[str, Any]]) -> Path:
    if not records:
        with out_path.open("w", encoding="utf-8") as f:
            f.write("")
        return out_path

    fieldnames = [
        "frame_id",
        "object_name",
        "run_name",
        "scale_factor",
        "bbox_diagonal",
        "camera_radius",
        "azimuth_deg",
        "elevation_deg",
        "theta_deg",
        "phi_deg",
        "image_width",
        "image_height",
        "seed",
        "config_hash",
    ]

    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rec in records:
            row = {k: rec.get(k) for k in fieldnames}
            writer.writerow(row)

    return out_path
