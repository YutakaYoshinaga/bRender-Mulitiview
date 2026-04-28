from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any

import yaml


class ConfigError(ValueError):
    """Raised when configuration is invalid."""


@dataclass(frozen=True)
class LoadedConfig:
    """Resolved configuration and metadata."""

    config: dict[str, Any]
    source_path: Path
    config_hash: str


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ConfigError(f"Config not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ConfigError(f"Config root must be dict: {path}")
    return data


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(base)
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    return merged


def _resolve_extends(config_path: Path) -> dict[str, Any]:
    raw = _read_yaml(config_path)
    extends = raw.pop("extends", [])
    if extends is None:
        extends = []
    if not isinstance(extends, list):
        raise ConfigError("'extends' must be a list")

    resolved: dict[str, Any] = {}
    for ext in extends:
        ext_path = (config_path.parent / ext).resolve()
        resolved = _deep_merge(resolved, _resolve_extends(ext_path))

    return _deep_merge(resolved, raw)


def _ensure_required(config: dict[str, Any], keys: list[str]) -> None:
    for key in keys:
        cursor: Any = config
        for part in key.split("."):
            if not isinstance(cursor, dict) or part not in cursor:
                raise ConfigError(f"Missing required config key: {key}")
            cursor = cursor[part]


def validate_config(config: dict[str, Any]) -> None:
    required = [
        "run.run_name",
        "run.output_root",
        "camera.intrinsics.mode",
        "camera.sampler.mode",
        "render.width",
        "render.height",
    ]
    _ensure_required(config, required)


def load_config(config_path: Path, object_path_override: str | None = None) -> LoadedConfig:
    resolved = _resolve_extends(config_path.resolve())
    if object_path_override:
        resolved.setdefault("object", {})["object_path"] = object_path_override
    validate_config(resolved)

    serialized = yaml.safe_dump(resolved, sort_keys=True, allow_unicode=True)
    digest = sha256(serialized.encode("utf-8")).hexdigest()

    return LoadedConfig(config=resolved, source_path=config_path.resolve(), config_hash=digest)
