from datetime import date, timedelta

from .build_bounds import build_bounds

URL = "https://sh.dataspace.copernicus.eu/api/v1/statistics"

# SCL classes: 3 = cloud shadow, 8/9 = cloud, 10 = cirrus
EVALSCRIPT = """
//VERSION=3
function setup() {
  return {
    input: ["SCL", "dataMask"],
    output: [{ id: "cloud", bands: 1 }, { id: "dataMask", bands: 1 }]
  }
}

function evaluatePixel(sample) {
  return {
    cloud: [[3, 8, 9, 10].includes(sample.SCL) ? 1 : 0],
    dataMask: [sample.dataMask]
  }
}
"""


def get_daily_cloud_fractions(oauth, bbox, period: dict, size_in_pixels: int) -> dict[date, float]:
    request = {
        "input": {"bounds": build_bounds(bbox), "data": [{"type": "sentinel-2-l2a"}]},
        "aggregation": {
            "timeRange": {
                "from": f"{period['start_date']}T00:00:00Z",
                "to": f"{period['end_date'] + timedelta(days=1)}T00:00:00Z",
            },
            "aggregationInterval": {"of": "P1D"},
            "width": size_in_pixels,
            "height": size_in_pixels,
            "evalscript": EVALSCRIPT,
        },
    }
    response = oauth.post(URL, json=request)
    response.raise_for_status()

    fractions = {}
    for interval in response.json()["data"]:
        stats = interval["outputs"]["cloud"]["bands"]["B0"]["stats"]
        is_fully_covered = stats["noDataCount"] == 0
        if is_fully_covered:
            fractions[date.fromisoformat(interval["interval"]["from"][:10])] = stats["mean"]
    return fractions
