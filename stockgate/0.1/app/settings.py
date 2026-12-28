"""Where the portal keeps its files."""
import os
from pathlib import Path

DATA = "STOCKGATE_DATA"


def data_folder() -> Path:
    folder = Path(os.environ.get(DATA, "data")).resolve()
    (folder / "documents").mkdir(parents=True, exist_ok=True)
    return folder
