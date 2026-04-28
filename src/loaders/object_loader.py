from __future__ import annotations

from pathlib import Path
from typing import Any

from src.loaders.asset_validator import validate_loaded_objects, validate_object_path


def load_objects_with_blenderproc(bproc: Any, object_path: Path) -> list[Any]:
    validate_object_path(object_path)

    ext = object_path.suffix.lower()
    loader = bproc.loader

    if ext == ".obj":
        objects = loader.load_obj(str(object_path))
    elif ext == ".ply":
        if not hasattr(loader, "load_ply"):
            raise RuntimeError("BlenderProc loader does not support PLY in this version")
        objects = loader.load_ply(str(object_path))
    elif ext in {".fbx", ".dae"}:
        if not hasattr(loader, "load_fbx"):
            raise RuntimeError("BlenderProc loader does not support FBX/DAE in this version")
        objects = loader.load_fbx(str(object_path))
    elif ext == ".blend":
        objects = loader.load_blend(str(object_path))
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

    if not isinstance(objects, list):
        objects = [objects]

    validate_loaded_objects(objects)
    return objects
