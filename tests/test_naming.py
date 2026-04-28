from __future__ import annotations

from src.annotation.naming import frame_json_filename, frame_stem, mask_filename, preview_filename, rgb_filename


def test_naming_consistency() -> None:
    assert frame_stem(0) == "frame_0000"
    assert rgb_filename(12) == "frame_0012.png"
    assert preview_filename(9) == "frame_0009_overlay.png"
    assert frame_json_filename(123) == "frame_0123.json"


def test_naming_with_spherical_suffix() -> None:
    name = rgb_filename(1, radius=2.5, theta_deg=30.0, phi_deg=-10.0)
    assert name.startswith("frame_0001_r2d500_thp030d00_phm010d00")
    assert mask_filename(1, radius=2.5, theta_deg=30.0, phi_deg=-10.0).endswith("_mask.png")
