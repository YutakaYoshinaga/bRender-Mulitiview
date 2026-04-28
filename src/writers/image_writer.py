from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from src.annotation.naming import mask_filename, preview_filename, rgb_filename


def _to_uint8_rgb(arr: np.ndarray) -> np.ndarray:
    arr = np.asarray(arr)
    if arr.dtype == np.uint8:
        return arr
    arr_f = arr.astype(np.float32)
    max_v = float(np.nanmax(arr_f)) if arr_f.size > 0 else 0.0
    if max_v <= 1.0:
        arr_f = np.clip(arr_f, 0.0, 1.0) * 255.0
    else:
        arr_f = np.clip(arr_f, 0.0, 255.0)
    return arr_f.astype(np.uint8)


def rgb_array_to_image(rgb_array: np.ndarray) -> Image.Image:
    return Image.fromarray(_to_uint8_rgb(rgb_array), mode="RGB")


def normalize_depth_for_visualization(
    depth_array: np.ndarray,
    mask_array: np.ndarray | None = None,
    percentile_min: float = 1.0,
    percentile_max: float = 99.0,
) -> np.ndarray:
    depth = np.asarray(depth_array, dtype=np.float32)
    finite = np.isfinite(depth) & (depth > 0.0)
    if mask_array is not None:
        obj_mask = np.asarray(mask_array) > 0
        valid = finite & obj_mask
    else:
        valid = finite

    if valid.any():
        d_valid = depth[valid]
        d_min = float(np.percentile(d_valid, percentile_min))
        d_max = float(np.percentile(d_valid, percentile_max))
        if d_max <= d_min:
            d_min = float(d_valid.min())
            d_max = float(d_valid.max())
        denom = max(1e-8, d_max - d_min)
        depth_norm = (depth - d_min) / denom
    else:
        depth_norm = np.zeros_like(depth, dtype=np.float32)

    return np.clip(np.nan_to_num(depth_norm, nan=0.0, posinf=1.0, neginf=0.0), 0.0, 1.0)


def save_rgb(
    rgb_array: np.ndarray,
    out_dir: Path,
    frame_id: int,
    radius: float | None = None,
    theta_deg: float | None = None,
    phi_deg: float | None = None,
) -> Path:
    out_path = out_dir / rgb_filename(frame_id, radius=radius, theta_deg=theta_deg, phi_deg=phi_deg)
    img = rgb_array_to_image(rgb_array)
    img.save(out_path)
    return out_path


def save_preview(
    preview_img: Image.Image,
    out_dir: Path,
    frame_id: int,
    radius: float | None = None,
    theta_deg: float | None = None,
    phi_deg: float | None = None,
) -> Path:
    out_path = out_dir / preview_filename(frame_id, radius=radius, theta_deg=theta_deg, phi_deg=phi_deg)
    preview_img.save(out_path)
    return out_path


def save_depth(
    depth_array: np.ndarray,
    out_dir: Path,
    frame_id: int,
    radius: float | None = None,
    theta_deg: float | None = None,
    phi_deg: float | None = None,
    mask_array: np.ndarray | None = None,
    percentile_min: float = 1.0,
    percentile_max: float = 99.0,
) -> Path:
    out_path = out_dir / rgb_filename(frame_id, radius=radius, theta_deg=theta_deg, phi_deg=phi_deg)
    depth_norm = normalize_depth_for_visualization(
        depth_array=depth_array,
        mask_array=mask_array,
        percentile_min=percentile_min,
        percentile_max=percentile_max,
    )
    img = Image.fromarray((depth_norm * 65535.0).astype(np.uint16), mode="I;16")
    img.save(out_path)
    return out_path


def save_normal(
    normal_array: np.ndarray,
    out_dir: Path,
    frame_id: int,
    radius: float | None = None,
    theta_deg: float | None = None,
    phi_deg: float | None = None,
) -> Path:
    out_path = out_dir / rgb_filename(frame_id, radius=radius, theta_deg=theta_deg, phi_deg=phi_deg)
    n = ((normal_array + 1.0) * 0.5).clip(0.0, 1.0)
    img = Image.fromarray((n * 255.0).astype(np.uint8), mode="RGB")
    img.save(out_path)
    return out_path


def save_mask(
    mask_array: np.ndarray,
    out_dir: Path,
    frame_id: int,
    radius: float | None = None,
    theta_deg: float | None = None,
    phi_deg: float | None = None,
) -> Path:
    out_path = out_dir / mask_filename(frame_id, radius=radius, theta_deg=theta_deg, phi_deg=phi_deg)
    m = (mask_array > 0).astype(np.uint8) * 255
    img = Image.fromarray(m, mode="L")
    img.save(out_path)
    return out_path
