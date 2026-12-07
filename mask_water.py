import csv
import json
from functools import cache
from pathlib import Path

from PIL import Image
from tqdm import tqdm

from functions import create_water_mask, get_location_bbox, get_water_polygons
from variables import settings

locations = json.loads(Path(settings.locations_path).read_text())


@cache
def get_location_mask(location_name: str) -> Image.Image:
    bbox = get_location_bbox(locations[location_name], settings.tile_size_in_meters)
    meters_per_pixel = settings.tile_size_in_meters / settings.image_size_in_pixels
    margin_in_pixels = round(settings.shore_margin_in_meters / meters_per_pixel)
    return create_water_mask(get_water_polygons(bbox), bbox, settings.image_size_in_pixels, margin_in_pixels)


def mask_tile(jpg_path: Path, location_name: str, label: str):
    masked_path = settings.output_dir / "jpgs_masked" / label / jpg_path.name
    masked_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(jpg_path) as image:
        land = Image.new("RGB", image.size)
        Image.composite(image, land, get_location_mask(location_name)).save(masked_path, "JPEG", quality=95)


def main():
    with open(settings.output_dir / "manifest.csv", newline="") as file:
        tiles = [row for row in csv.DictReader(file) if row["file"]]
    for tile in tqdm(tiles, desc="Masking tiles", unit="tile"):
        mask_tile(Path(tile["file"]), tile["location"], tile["label"])


if __name__ == "__main__":
    main()
