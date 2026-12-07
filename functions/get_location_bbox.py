import math

METERS_PER_DEGREE_LAT = 111_320


def get_location_bbox(location: dict, tile_size_in_meters: int) -> list[float]:
    half_size = tile_size_in_meters / 2
    meters_per_degree_lon = METERS_PER_DEGREE_LAT * math.cos(math.radians(location["lat"]))
    center_lat = location["lat"] + location["offset_north_in_meters"] / METERS_PER_DEGREE_LAT
    center_lon = location["lon"] + location["offset_east_in_meters"] / meters_per_degree_lon
    delta_lat = half_size / METERS_PER_DEGREE_LAT
    delta_lon = half_size / meters_per_degree_lon
    return [
        center_lon - delta_lon,
        center_lat - delta_lat,
        center_lon + delta_lon,
        center_lat + delta_lat,
    ]
