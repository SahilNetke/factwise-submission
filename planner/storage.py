
import json
from pathlib import Path
from threading import RLock

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "db"
OUT_DIR = BASE_DIR / "out"

DB_DIR.mkdir(exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)

_lock = RLock()


def read_data(filename):
    path = DB_DIR / filename

    with _lock:
        if not path.exists():
            return {}

        with path.open("r", encoding="utf-8") as file:
            return json.load(file)


def write_data(filename, data):
    path = DB_DIR / filename
    temp_path = path.with_suffix(path.suffix + ".tmp")

    with _lock:
        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

        temp_path.replace(path)
