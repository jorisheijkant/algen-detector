from pathlib import Path

from PIL import Image


def convert_tiff_to_jpg(tiff_path: Path, jpg_path: Path):
    partial_path = jpg_path.with_suffix(".part")
    with Image.open(tiff_path) as image:
        image.convert("RGB").save(partial_path, "JPEG", quality=95)
    partial_path.replace(jpg_path)
