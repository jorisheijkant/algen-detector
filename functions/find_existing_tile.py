from datetime import date
from pathlib import Path


def find_existing_tile(jpg_dir: Path, slug: str, period: dict) -> Path | None:
    for path in sorted(jpg_dir.glob(f"{slug}_*.jpg")):
        image_date = date.fromisoformat(path.stem.removeprefix(f"{slug}_"))
        if period["start_date"] <= image_date <= period["end_date"]:
            return path
    return None
