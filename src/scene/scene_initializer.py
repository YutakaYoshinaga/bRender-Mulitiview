from __future__ import annotations

from typing import Any


def init_scene(bproc: Any, scene_cfg: dict) -> None:
    bproc.init()

    if not scene_cfg.get("use_world_background", True):
        return

    strength = float(scene_cfg.get("world_background_strength", 1.0))
    color = scene_cfg.get("world_background_color", [1.0, 1.0, 1.0])
    if len(color) != 3:
        raise ValueError("scene.world_background_color must be [r,g,b]")

    import bpy

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world

    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is None:
        raise RuntimeError("World background node not found")

    bpy.context.scene.render.film_transparent = False
    bg.inputs[0].default_value = (float(color[0]), float(color[1]), float(color[2]), 1.0)
    bg.inputs[1].default_value = strength
