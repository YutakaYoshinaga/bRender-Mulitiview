from __future__ import annotations

from pathlib import Path
from typing import Any


def write_hdf5_if_enabled(bproc: Any, output_dir: Path, data: dict, enabled: bool) -> None:
    if not enabled:
        return
    if not hasattr(bproc, "writer") or not hasattr(bproc.writer, "write_hdf5"):
        raise RuntimeError("This BlenderProc version does not expose writer.write_hdf5")
    bproc.writer.write_hdf5(str(output_dir), data)
