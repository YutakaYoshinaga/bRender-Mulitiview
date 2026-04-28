from __future__ import annotations

from typing import Any


def _resolve_blender_obj(obj: Any) -> Any:
    if hasattr(obj, "blender_obj"):
        return obj.blender_obj
    if hasattr(obj, "obj"):
        return obj.obj
    if hasattr(obj, "get_name"):
        import bpy

        return bpy.data.objects.get(obj.get_name())
    return None


def apply_object_appearance(objects: list[Any], appearance_cfg: dict[str, Any]) -> None:
    if not bool(appearance_cfg.get("colorize", False)):
        return

    import bpy

    base_color = appearance_cfg.get("base_color", [0.8, 0.8, 0.8, 1.0])
    if len(base_color) == 3:
        base_color = [float(base_color[0]), float(base_color[1]), float(base_color[2]), 1.0]
    elif len(base_color) == 4:
        base_color = [float(c) for c in base_color]
    else:
        raise ValueError("object.appearance.base_color must be length 3 or 4")

    roughness = float(appearance_cfg.get("roughness", 0.4))
    metallic = float(appearance_cfg.get("metallic", 0.0))

    mat = bpy.data.materials.new(name="RotationDatasetObjectMaterial")
    mat.use_nodes = True

    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        raise RuntimeError("Principled BSDF node not found in material")

    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    for obj in objects:
        bo = _resolve_blender_obj(obj)
        if bo is None or getattr(bo, "type", None) != "MESH":
            continue

        bo.data.materials.clear()
        bo.data.materials.append(mat)
