"""Draw an original, shaded gold trophy: a two handled cup with a football on top, on a dark plinth.
It sits beside the report title and replaces the line cup icon on the KPI cards."""
import math
from pathlib import Path

import cairocffi as cairo

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "powerbi" / "assets"


def gold(c, x0, x1):
    """A metallic gold sweep from left to right, bright in the middle."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for t, rgb in ((0.0, (0.55, 0.36, 0.06)), (0.22, (0.93, 0.72, 0.25)), (0.42, (1.0, 0.93, 0.62)),
                   (0.6, (0.95, 0.76, 0.30)), (0.85, (0.70, 0.48, 0.10)), (1.0, (0.48, 0.30, 0.04))):
        g.add_color_stop_rgb(t, *rgb)
    c.set_source(g)


def draw(size):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    c = cairo.Context(surf)
    c.scale(size / 200, size / 200)
    # plinth: two dark tiers with a gold band
    c.set_source_rgb(0.10, 0.16, 0.13)
    c.rectangle(52, 168, 96, 24); c.fill()
    c.rectangle(60, 154, 80, 16); c.fill()
    gold(c, 52, 148); c.rectangle(52, 176, 96, 5); c.fill()
    gold(c, 60, 140); c.rectangle(60, 160, 80, 3); c.fill()
    # stem and knot
    gold(c, 86, 114)
    c.move_to(80, 154); c.curve_to(88, 140, 92, 128, 93, 112); c.line_to(107, 112)
    c.curve_to(108, 128, 112, 140, 120, 154); c.close_path(); c.fill()
    gold(c, 84, 116); c.save(); c.translate(100, 122); c.scale(1.0, 0.45); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore(); c.fill()
    # handles
    for side in (-1, 1):
        c.save()
        gold(c, 30, 170)
        c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(100 + side * 44, 62)
        c.curve_to(100 + side * 78, 58, 100 + side * 78, 104, 100 + side * 30, 104)
        c.stroke(); c.restore()
    # bowl
    gold(c, 54, 146)
    c.move_to(54, 52); c.line_to(146, 52)
    c.curve_to(146, 92, 128, 112, 100, 114); c.curve_to(72, 112, 54, 92, 54, 52); c.close_path(); c.fill()
    # rim
    gold(c, 50, 150); c.save(); c.translate(100, 52); c.scale(1.0, 0.18); c.arc(0, 0, 48, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(0.35, 0.22, 0.02, 0.55); c.save(); c.translate(100, 52); c.scale(1.0, 0.13); c.arc(0, 0, 42, 0, 2 * math.pi)
    c.restore(); c.fill()
    # a highlight down the bowl
    c.set_source_rgba(1, 1, 1, 0.28)
    c.move_to(72, 60); c.curve_to(72, 86, 80, 100, 88, 106); c.curve_to(80, 96, 77, 80, 78, 60); c.close_path(); c.fill()
    # football resting on the rim
    bx, by, r = 100, 30, 21
    g = cairo.RadialGradient(bx - 7, by - 8, 2, bx, by, r)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.78, 0.80, 0.80)
    c.set_source(g); c.arc(bx, by, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.06, 0.09, 0.08)
    pent = [(bx + 8 * math.cos(math.radians(-90 + k * 72)), by + 8 * math.sin(math.radians(-90 + k * 72))) for k in range(5)]
    c.move_to(*pent[0]); [c.line_to(*p) for p in pent[1:]]; c.close_path(); c.fill()
    c.set_line_width(1.6)
    for px, py in pent:
        dx, dy = px - bx, py - by
        c.move_to(px, py); c.line_to(bx + dx * 2.45, by + dy * 2.45); c.stroke()
    c.save(); c.arc(bx, by, r, 0, 2 * math.pi); c.clip()
    for k in range(5):
        a = math.radians(-54 + k * 72)
        cx, cy = bx + 22 * math.cos(a), by + 22 * math.sin(a)
        c.arc(cx, cy, 6.5, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(1); c.arc(bx, by, r, 0, 2 * math.pi); c.stroke()
    return surf


if __name__ == "__main__":
    draw(400).write_to_png(str(ASSETS / "trophy.png"))
    draw(128).write_to_png(str(ASSETS / "icons" / "cup.png"))
    print("trophy written")
