from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class OutputPaths:
    run_root: Path
    rgb_dir: Path
    depth_dir: Path
    normal_dir: Path
    mask_dir: Path
    preview_dir: Path
    metadata_dir: Path
    plots_dir: Path
    gif_dir: Path
    logs_dir: Path
    config_snapshot_dir: Path


def prepare_output_dirs(output_root: Path, run_name: str) -> OutputPaths:
    run_root = output_root / run_name
    paths = OutputPaths(
        run_root=run_root,
        rgb_dir=run_root / "rgb",
        depth_dir=run_root / "depth",
        normal_dir=run_root / "normal",
        mask_dir=run_root / "mask",
        preview_dir=run_root / "preview",
        metadata_dir=run_root / "metadata",
        plots_dir=run_root / "plots",
        gif_dir=run_root / "gif",
        logs_dir=run_root / "logs",
        config_snapshot_dir=run_root / "config_snapshot",
    )
    for p in paths.__dict__.values():
        p.mkdir(parents=True, exist_ok=True)
    return paths


def save_config_snapshot(config: dict[str, Any], snapshot_dir: Path) -> Path:
    snapshot_path = snapshot_dir / "resolved_config.yaml"
    with snapshot_path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False, allow_unicode=True)
    return snapshot_path
