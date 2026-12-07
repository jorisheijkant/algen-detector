import requests

URL = "https://api.pdok.nl/brt/top10nl/ogc/v1/collections/waterdeel_vlak/items"


def get_water_polygons(bbox: list[float]) -> list[list]:
    url, params = URL, {"bbox": ",".join(map(str, bbox)), "limit": 1000, "f": "json"}
    polygons = []
    while url:
        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()
        page = response.json()
        polygons += [feature["geometry"]["coordinates"] for feature in page["features"]]
        url, params = next((link["href"] for link in page["links"] if link["rel"] == "next"), None), None
    return polygons
