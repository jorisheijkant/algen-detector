from datetime import date

from .build_bounds import build_bounds

URL = "https://sh.dataspace.copernicus.eu/api/v1/process"

EVALSCRIPT = """
//VERSION=3
function setup() {
  return {
    input: ["B02", "B03", "B04"],
    output: { bands: 3 },
  }
}

function evaluatePixel(sample) {
  return [
    Math.cbrt(0.6 * sample.B04),
    Math.cbrt(0.6 * sample.B03),
    Math.cbrt(0.6 * sample.B02)
  ]
}
"""


def get_sentinel_visual(oauth, bbox, image_date: date, size_in_pixels: int, output_path: str):
    request = {
        "input": {
            "bounds": build_bounds(bbox),
            "data": [
                {
                    "type": "sentinel-2-l2a",
                    "dataFilter": {
                        "timeRange": {
                            "from": f"{image_date}T00:00:00Z",
                            "to": f"{image_date}T23:59:59Z",
                        }
                    },
                }
            ],
        },
        "output": {"width": size_in_pixels, "height": size_in_pixels},
        "evalscript": EVALSCRIPT,
    }
    response = oauth.post(URL, json=request, headers={"Accept": "image/tiff"})
    response.raise_for_status()

    with open(output_path, "wb") as file:
        file.write(response.content)
