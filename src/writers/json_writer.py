from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.annotation.naming import frame_json_filename


def write_frame_json(
    out_dir: Path,
    frame_id: int,
    metadata: dict[str, Any],
    radius: float | None = None,
    theta_deg: float | None = None,
    phi_deg: float | None = None,
) -> Path:
    out_path = out_dir / frame_json_filename(frame_id, radius=radius, theta_deg=theta_deg, phi_deg=phi_deg)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    return out_path


def write_jsonl(out_path: Path, records: list[dict[str, Any]]) -> Path:
    with out_path.open("w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return out_path
