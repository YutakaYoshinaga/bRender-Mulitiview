from __future__ import annotations

import argparse
import random
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from src.annotation.frame_metadata import FrameMetadataInput, build_frame_metadata
from src.annotation.camera_plotter import save_camera_hemisphere_plot
from src.annotation.overlay_drawer import draw_overlay
from src.camera.intrinsics import apply_intrinsics_to_blenderproc, resolve_intrinsics
from src.camera.pose_generator import generate_camera_pose
from src.camera.radius_policy import RadiusPolicyInput, compute_camera_radius, select_representative_size
from src.camera.spherical_sampler import sample_spherical
from src.loaders.object_loader import load_objects_with_blenderproc
from src.render.render_passes import configure_render_passes
from src.render.renderer import render_frames
from src.render.visibility_check import validate_camera_radius
from src.scene.bbox_utils import compute_bbox_info, to_metrics
from src.scene.lighting_builder import build_lighting
from src.scene.object_normalizer import normalize_objects
from src.scene.object_styler import apply_object_appearance
from src.scene.scene_initializer import init_scene
from src.utils.config import load_config
from src.utils.logger import build_logger
from src.utils.path import prepare_output_dirs, save_config_snapshot
from src.writers.csv_writer import write_summary_csv
from src.writers.gif_writer import write_gif
from src.writers.hdf5_writer import write_hdf5_if_enabled
from src.writers.image_writer import normalize_depth_for_visualization, rgb_array_to_image, save_depth, save_mask, save_normal, save_preview, save_rgb
from src.writers.json_writer import write_frame_json, write_jsonl


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render rotation dataset with BlenderProc")
    parser.add_argument("--config", type=str, required=True, help="Path to experiment YAML")
    parser.add_argument("--object-path", type=str, default=None, help="Path to object file")
    parser.add_argument("--run-name", type=str, default=None, help="Override run name")
    return parser.parse_args()


def _build_overlay_lines(meta: dict[str, Any], representative_size: float) -> list[str]:
    return [
        f"run: {meta['run_name']}",
        f"object: {meta['object_name']}",
        f"frame: {meta['frame_id']}",
        f"theta/phi: {meta['theta_deg']:.2f} / {meta['phi_deg']:.2f} deg",
        f"radius: {meta['camera_radius']:.4f}",
        f"bbox_rep_size: {representative_size:.4f}",
        f"scale_factor: {meta['scale_factor']:.4f}",
    ]


def main() -> None:
    args = _parse_args()

    loaded = load_config(Path(args.config), object_path_override=args.object_path)
    cfg = loaded.config

    if args.run_name:
        cfg.setdefault("run", {})["run_name"] = args.run_name

    object_path_value = cfg.get("object", {}).get("object_path")
    if not object_path_value:
        raise ValueError("object.object_path is required (or pass --object-path)")

    run_name = cfg["run"]["run_name"]
    output_root = Path(cfg["run"]["output_root"])
    out = prepare_output_dirs(output_root=output_root, run_name=run_name)

    logger = build_logger(out.logs_dir / "run.log")
    snapshot_path = save_config_snapshot(cfg, out.config_snapshot_dir)

    seed = int(cfg.get("reproducibility", {}).get("seed", 1234))
    random.seed(seed)
    np.random.seed(seed)

    logger.info("Starting run '%s'", run_name)
    logger.info("Config snapshot: %s", snapshot_path)

    import blenderproc as bproc  # BlenderProc env import

    init_scene(bproc, cfg.get("scene", {}))

    object_path = Path(object_path_value).resolve()
    objects = load_objects_with_blenderproc(bproc, object_path)
    for obj in objects:
        if hasattr(obj, "set_cp"):
            obj.set_cp("category_id", 1)
    apply_object_appearance(objects, cfg.get("object", {}).get("appearance", {}))

    normalize_cfg = cfg.get("object", {}).get("normalization", {})
    norm_result = normalize_objects(objects, normalize_cfg)
    logger.info("Normalization applied: scale=%.6f, translation=%s", norm_result.scale_applied, norm_result.translation_applied)

    bbox_info = compute_bbox_info(objects)
    bbox_metrics = to_metrics(bbox_info)

    render_cfg = cfg.get("render", {})
    width = int(render_cfg.get("width", 640))
    height = int(render_cfg.get("height", 480))

    camera_cfg = cfg.get("camera", {})
    intr = resolve_intrinsics(camera_cfg, width=width, height=height)
    apply_intrinsics_to_blenderproc(bproc, intr)

    rp_cfg = camera_cfg.get("radius_policy", {})
    radius = compute_camera_radius(
        RadiusPolicyInput(
            bbox=bbox_metrics,
            fov_deg=float(intr.fov_deg or 50.0),
            representative_metric=str(rp_cfg.get("representative_metric", "max_edge")),
            frame_fill_ratio=float(rp_cfg.get("frame_fill_ratio", 0.75)),
            safety_margin=float(rp_cfg.get("safety_margin", 1.0)),
            distance_scale=float(rp_cfg.get("distance_scale", 1.0)),
        )
    )
    validate_camera_radius(radius, bbox_info)

    build_lighting(bproc, cfg.get("lighting", {}))

    samples = sample_spherical(camera_cfg.get("sampler", {}))
    if not samples:
        raise ValueError("No camera samples generated")

    look_at_cfg = camera_cfg.get("look_at", {})
    look_at = tuple(look_at_cfg.get("target", [0.0, 0.0, 0.0]))
    up = tuple(look_at_cfg.get("up", [0.0, 0.0, 1.0]))

    pose_records = []
    for frame_id, sample in enumerate(samples):
        pose = generate_camera_pose(frame_id=frame_id, sample=sample, radius=radius, target_xyz=look_at, up_xyz=up)
        bproc.camera.add_camera_pose(pose.c2w)
        pose_records.append(pose)

    pass_cfg = configure_render_passes(bproc, render_cfg.get("outputs", {}))
    result = render_frames(bproc, width=width, height=height, samples=int(render_cfg.get("samples", 32)))
    if pass_cfg.mask and result.masks is None:
        logger.warning("Mask output was enabled but no segmentation map was returned by BlenderProc.")

    records: list[dict[str, Any]] = []
    gif_rgb_frames: list[Image.Image] = []
    gif_depth_frames: list[Image.Image] = []
    gif_normal_frames: list[Image.Image] = []
    object_name = object_path.stem

    rep_metric = rp_cfg.get("representative_metric", "max_edge")
    rep_size = select_representative_size(bbox_metrics, rep_metric)

    for frame_id, pose in enumerate(pose_records):
        rgb = np.asarray(result.colors[frame_id])
        rgb_img = rgb_array_to_image(rgb)
        save_rgb(
            rgb,
            out.rgb_dir,
            frame_id,
            radius=pose.radius,
            theta_deg=pose.azimuth_deg,
            phi_deg=pose.elevation_deg,
        )
        gif_rgb_frames.append(rgb_img)

        metadata = build_frame_metadata(
            FrameMetadataInput(
                frame_id=frame_id,
                object_path=object_path,
                object_name=object_name,
                run_name=run_name,
                scale_factor=float(normalize_cfg.get("scale_factor", 1.0)),
                bbox=bbox_info,
                pose=pose,
                look_at=(float(look_at[0]), float(look_at[1]), float(look_at[2])),
                image_size=(width, height),
                intrinsics={
                    "fx": float(intr.fx or 0.0),
                    "fy": float(intr.fy or 0.0),
                    "cx": float(intr.cx or 0.0),
                    "cy": float(intr.cy or 0.0),
                    "fov_deg": float(intr.fov_deg or 0.0),
                },
                render_passes={"rgb": pass_cfg.rgb, "depth": pass_cfg.depth, "normal": pass_cfg.normal, "mask": pass_cfg.mask},
                seed=seed,
                config_hash=loaded.config_hash,
            )
        )
        metadata["config_snapshot"] = str(snapshot_path)

        preview_cfg = cfg.get("annotation", {}).get("preview", {})
        if bool(preview_cfg.get("enabled", True)):
            preview = draw_overlay(rgb_img, _build_overlay_lines(metadata, rep_size), preview_cfg)
            save_preview(
                preview,
                out.preview_dir,
                frame_id,
                radius=pose.radius,
                theta_deg=pose.azimuth_deg,
                phi_deg=pose.elevation_deg,
            )

        if pass_cfg.depth and result.depth is not None:
            mask_for_depth = np.asarray(result.masks[frame_id]) if result.masks is not None else None
            depth_frame = np.asarray(result.depth[frame_id])
            save_depth(
                depth_frame,
                out.depth_dir,
                frame_id,
                radius=pose.radius,
                theta_deg=pose.azimuth_deg,
                phi_deg=pose.elevation_deg,
                mask_array=mask_for_depth,
            )
            depth_vis = (normalize_depth_for_visualization(depth_frame, mask_array=mask_for_depth) * 255.0).astype(np.uint8)
            gif_depth_frames.append(Image.fromarray(depth_vis, mode="L").convert("RGB"))
        if pass_cfg.normal and result.normals is not None:
            normal_frame = np.asarray(result.normals[frame_id])
            save_normal(
                normal_frame,
                out.normal_dir,
                frame_id,
                radius=pose.radius,
                theta_deg=pose.azimuth_deg,
                phi_deg=pose.elevation_deg,
            )
            normal_vis = (((normal_frame + 1.0) * 0.5).clip(0.0, 1.0) * 255.0).astype(np.uint8)
            gif_normal_frames.append(Image.fromarray(normal_vis, mode="RGB"))
        if pass_cfg.mask and result.masks is not None:
            save_mask(
                np.asarray(result.masks[frame_id]),
                out.mask_dir,
                frame_id,
                radius=pose.radius,
                theta_deg=pose.azimuth_deg,
                phi_deg=pose.elevation_deg,
            )

        if bool(cfg.get("metadata", {}).get("write_frame_json", True)):
            write_frame_json(
                out.metadata_dir,
                frame_id,
                metadata,
                radius=pose.radius,
                theta_deg=pose.azimuth_deg,
                phi_deg=pose.elevation_deg,
            )

        records.append(metadata)

    if bool(cfg.get("metadata", {}).get("write_jsonl", True)):
        write_jsonl(out.metadata_dir / "frames.jsonl", records)
    if bool(cfg.get("metadata", {}).get("write_csv", True)):
        write_summary_csv(out.metadata_dir / "summary.csv", records)

    gif_cfg = render_cfg.get("gif", {})
    if bool(gif_cfg.get("enabled", False)):
        fps = int(gif_cfg.get("fps", 12))
        loop = int(gif_cfg.get("loop", 0))
        outputs_cfg = gif_cfg.get("outputs", {})
        gif_rgb_enabled = bool(outputs_cfg.get("rgb", True))
        gif_depth_enabled = bool(outputs_cfg.get("depth", False))
        gif_normal_enabled = bool(outputs_cfg.get("normal", False))

        if gif_rgb_enabled:
            if gif_rgb_frames:
                write_gif(gif_rgb_frames, out.gif_dir / "rotation_rgb.gif", fps=fps, loop=loop)
            else:
                logger.warning("GIF(rgb) enabled but RGB frames are empty.")
        if gif_depth_enabled:
            if gif_depth_frames:
                write_gif(gif_depth_frames, out.gif_dir / "rotation_depth.gif", fps=fps, loop=loop)
            else:
                logger.warning("GIF(depth) enabled but depth frames are empty.")
        if gif_normal_enabled:
            if gif_normal_frames:
                write_gif(gif_normal_frames, out.gif_dir / "rotation_normal.gif", fps=fps, loop=loop)
            else:
                logger.warning("GIF(normal) enabled but normal frames are empty.")

    camera_plot_cfg = cfg.get("annotation", {}).get("camera_plot", {})
    if bool(camera_plot_cfg.get("enabled", False)):
        try:
            save_camera_hemisphere_plot(
                poses=pose_records,
                out_path=out.plots_dir / "camera_positions.png",
                title=str(camera_plot_cfg.get("title", "Camera positions")),
                only_upper=bool(camera_plot_cfg.get("only_upper_hemisphere", False)),
            )
        except Exception as exc:
            logger.warning("Camera plot save failed: %s", exc)

    write_hdf5_if_enabled(
        bproc=bproc,
        output_dir=out.run_root,
        data={"colors": result.colors, "depth": result.depth, "normals": result.normals, "masks": result.masks},
        enabled=bool(render_cfg.get("outputs", {}).get("hdf5", False)),
    )

    logger.info("Finished run '%s' with %d frames", run_name, len(records))


if __name__ == "__main__":
    main()
