import json
import os
import re
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv
from oauthlib.oauth2 import OAuth2Error
from tqdm import tqdm

from classes import SentinelSession
from functions import (
    convert_tiff_to_jpg,
    find_existing_tile,
    get_daily_cloud_fractions,
    get_location_bbox,
    get_sentinel_visual,
    read_cloud_fractions,
    read_periods,
    select_image_date,
    write_manifest,
)
from variables.settings import (
    image_size_in_pixels,
    locations_path,
    max_cloud_fraction,
    output_dir,
    spreadsheet_path,
    tile_size_in_meters,
)

SENTINEL_RESOLUTION_IN_METERS = 10


def create_session():
    load_dotenv()
    return SentinelSession(os.environ["SENTINEL_CLIENT_ID"], os.environ["SENTINEL_CLIENT_SECRET"])


def describe_result(period, status, jpg_path="", image_date="", cloud_fraction="") -> dict:
    return {
        **period,
        "image_date": image_date,
        "cloud_fraction": cloud_fraction,
        "file": str(jpg_path),
        "status": status,
    }


def fetch_tile(session, period, location, slug) -> dict:
    bbox = get_location_bbox(location, tile_size_in_meters)
    native_size = tile_size_in_meters // SENTINEL_RESOLUTION_IN_METERS
    cloud_fractions = get_daily_cloud_fractions(session, bbox, period, native_size)
    image_date = select_image_date(cloud_fractions, period["target_date"], max_cloud_fraction)
    if image_date is None:
        return describe_result(period, "no clear image")

    file_name = f"{slug}_{image_date}"
    tiff_path = output_dir / "geotiffs" / period["label"] / f"{file_name}.tiff"
    jpg_path = output_dir / "jpgs" / period["label"] / f"{file_name}.jpg"
    for path in (tiff_path, jpg_path):
        path.parent.mkdir(parents=True, exist_ok=True)

    get_sentinel_visual(session, bbox, image_date, image_size_in_pixels, tiff_path)
    convert_tiff_to_jpg(tiff_path, jpg_path)
    return describe_result(period, "ok", jpg_path, image_date, round(cloud_fractions[image_date], 4))


def process_period(session, period, location, known_cloud_fractions) -> dict:
    slug = re.sub(r"\W+", "_", period["location"].lower()).strip("_")
    existing_path = find_existing_tile(output_dir / "jpgs" / period["label"], slug, period)
    if existing_path:
        image_date = existing_path.stem.removeprefix(f"{slug}_")
        cloud_fraction = known_cloud_fractions.get(str(existing_path), "")
        return describe_result(period, "ok", existing_path, image_date, cloud_fraction)

    try:
        return fetch_tile(session, period, location, slug)
    except (OSError, KeyError, OAuth2Error) as error:
        tqdm.write(f"Failed: {period['location']} {period['target_date']}: {error!r}")
        return describe_result(period, "failed")


def main():
    locations = json.loads(Path(locations_path).read_text())
    manifest_path = output_dir / "manifest.csv"
    known_cloud_fractions = read_cloud_fractions(manifest_path)
    periods = read_periods(spreadsheet_path)
    session = create_session()

    results = []
    for period in tqdm(periods, desc="Fetching tiles", unit="tile"):
        results.append(process_period(session, period, locations[period["location"]], known_cloud_fractions))
    write_manifest(manifest_path, results)

    statuses = Counter(result["status"] for result in results)
    print(", ".join(f"{count} {status}" for status, count in statuses.items()))


if __name__ == "__main__":
    main()
