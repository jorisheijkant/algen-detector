import csv
from pathlib import Path


def read_cloud_fractions(manifest_path: Path) -> dict[str, str]:
    if manifest_path.exists():
        with open(manifest_path, newline="") as file:
            return {row["file"]: row["cloud_fraction"] for row in csv.DictReader(file) if row["file"]}
    return {}


def write_manifest(manifest_path: Path, results: list[dict]):
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
