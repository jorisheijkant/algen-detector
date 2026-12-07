from PIL import Image, ImageChops, ImageDraw, ImageFilter


def create_water_mask(polygons: list, bbox: list[float], size_in_pixels: int, margin_in_pixels: int) -> Image.Image:
    mask = Image.new("L", (size_in_pixels, size_in_pixels), 0)
    for rings in polygons:
        mask = ImageChops.lighter(mask, _draw_polygon(rings, bbox, size_in_pixels))
    return mask.filter(ImageFilter.MinFilter(2 * margin_in_pixels + 1))


def _draw_polygon(rings: list, bbox: list[float], size_in_pixels: int) -> Image.Image:
    west, south, east, north = bbox
    layer = Image.new("L", (size_in_pixels, size_in_pixels), 0)
    draw = ImageDraw.Draw(layer)
    for index, ring in enumerate(rings):
        points = [
            ((lon - west) / (east - west) * size_in_pixels, (north - lat) / (north - south) * size_in_pixels)
            for lon, lat, *_ in ring
        ]
        is_outline = index == 0
        draw.polygon(points, fill=255 if is_outline else 0)
    return layer
