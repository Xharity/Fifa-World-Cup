"""Draw the world map that sits behind the team scatter chart.
Plain equirectangular projection, so longitude and latitude map straight onto the chart's X and Y axes."""
import json
from pathlib import Path

from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parent.parent / "powerbi" / "assets"
LON0, LON1, LAT0, LAT1 = -180, 180, -60, 80  # must match the axis ranges set in build_report.py
W = 2400
H = round(W * (LAT1 - LAT0) / (LON1 - LON0))


def xy(lon, lat):
    return ((lon - LON0) / (LON1 - LON0) * W, (LAT1 - lat) / (LAT1 - LAT0) * H)


def rings(geom):
    if geom["type"] == "Polygon":
        yield from geom["coordinates"]
    elif geom["type"] == "MultiPolygon":
        for poly in geom["coordinates"]:
            yield from poly


if __name__ == "__main__":
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for lon in range(-180, 181, 30):
        d.line([xy(lon, LAT0), xy(lon, LAT1)], fill=(60, 140, 100, 45), width=1)
    for lat in range(-60, 81, 20):
        d.line([xy(LON0, lat), xy(LON1, lat)], fill=(60, 140, 100, 45), width=1)
    geo = json.loads((ASSETS / "countries_110m.geojson").read_text())
    for f in geo["features"]:
        for ring in rings(f["geometry"]):
            lons = [lon for lon, _ in ring]
            if max(lons) - min(lons) > 300:  # ring crosses the date line: draw it unwrapped, once on each side
                ring = [(lon + 360 if lon < 0 else lon, lat) for lon, lat in ring]
                shifts = (0, -360)
            else:
                shifts = (0,)
            for sh in shifts:
                pts = [xy(lon + sh, lat) for lon, lat in ring]
                d.polygon(pts, fill=(20, 62, 44, 235), outline=(64, 150, 108, 255))
    img.save(ASSETS / "world_map.png")
    print("world map written", W, "x", H)
