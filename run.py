import blenderproc as bproc
import sys
from pathlib import Path


def _find_project_root() -> Path:
    candidates = []

    here = Path(__file__).resolve().parent
    candidates.extend([here, *here.parents])

    cwd = Path.cwd().resolve()
    candidates.extend([cwd, *cwd.parents])

    seen = set()
    unique_candidates = []
    for c in candidates:
        if c in seen:
            continue
        seen.add(c)
        unique_candidates.append(c)

    for root in unique_candidates:
        if (root / "src" / "main" / "render_rotation_dataset.py").exists():
            return root

    raise RuntimeError(
        "Could not locate project root containing src/main/render_rotation_dataset.py. "
        "Run blenderproc from the project directory."
    )


PROJECT_ROOT = _find_project_root()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.main.render_rotation_dataset import main


if __name__ == "__main__":
    main()
