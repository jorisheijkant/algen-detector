def build_bounds(bbox: list[float]) -> dict:
    return {
        "properties": {"crs": "http://www.opengis.net/def/crs/OGC/1.3/CRS84"},
        "bbox": bbox,
    }
