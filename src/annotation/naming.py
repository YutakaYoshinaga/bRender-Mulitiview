from __future__ import annotations


def frame_stem(frame_id: int) -> str:
    return f"frame_{frame_id:04d}"


def _fmt_angle(value: float) -> str:
    sign = "p" if value >= 0 else "m"
    return f"{sign}{abs(value):06.2f}".replace(".", "d")


def _angle_suffix(radius: float | None, theta_deg: float | None, phi_deg: float | None) -> str:
    if radius is None or theta_deg is None or phi_deg is None:
        return ""
    r = f"{radius:.3f}".replace(".", "d")
    th = _fmt_angle(theta_deg)
    ph = _fmt_angle(phi_deg)
    return f"_r{r}_th{th}_ph{ph}"


def rgb_filename(frame_id: int, radius: float | None = None, theta_deg: float | None = None, phi_deg: float | None = None) -> str:
    return f"{frame_stem(frame_id)}{_angle_suffix(radius, theta_deg, phi_deg)}.png"


def preview_filename(frame_id: int, radius: float | None = None, theta_deg: float | None = None, phi_deg: float | None = None) -> str:
    return f"{frame_stem(frame_id)}{_angle_suffix(radius, theta_deg, phi_deg)}_overlay.png"


def mask_filename(frame_id: int, radius: float | None = None, theta_deg: float | None = None, phi_deg: float | None = None) -> str:
    return f"{frame_stem(frame_id)}{_angle_suffix(radius, theta_deg, phi_deg)}_mask.png"


def frame_json_filename(frame_id: int, radius: float | None = None, theta_deg: float | None = None, phi_deg: float | None = None) -> str:
    return f"{frame_stem(frame_id)}{_angle_suffix(radius, theta_deg, phi_deg)}.json"
