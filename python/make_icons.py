"""Draw the original line icons used on the report's KPI cards, plus a spinning football for the page header.
Every icon is drawn here in code in the report's trophy gold, on a transparent background."""
import math
from pathlib import Path

import cairocffi as cairo
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "powerbi" / "assets" / "icons"
GOLD = (0xF2 / 255, 0xC1 / 255, 0x4E / 255)
S = 128
LW = 7


def canvas():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(surf)
    c.set_source_rgb(*GOLD)
    c.set_line_width(LW)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return surf, c


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def ball(c):
    c.arc(64, 64, 50, 0, 2 * math.pi); c.stroke()
    pts = [(64 + 18 * math.cos(math.radians(-90 + 72 * k)), 64 + 18 * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path(); c.fill()
    for x, y in pts:
        dx, dy = x - 64, y - 64
        c.move_to(64 + dx * 1.15, 64 + dy * 1.15); c.line_to(64 + dx * 2.6, 64 + dy * 2.6); c.stroke()


def cup(c):  # a generic two handled cup on a plinth
    c.move_to(38, 20); c.line_to(90, 20); c.curve_to(90, 62, 76, 74, 64, 74); c.curve_to(52, 74, 38, 62, 38, 20); c.stroke()
    c.move_to(38, 30); c.curve_to(18, 30, 18, 56, 42, 58); c.stroke()
    c.move_to(90, 30); c.curve_to(110, 30, 110, 56, 86, 58); c.stroke()
    c.move_to(64, 74); c.line_to(64, 92); c.stroke()
    rrect(c, 42, 92, 44, 16, 3); c.stroke()


def whistle(c):
    c.arc(52, 74, 30, 0, 2 * math.pi); c.stroke()
    c.move_to(70, 50); c.line_to(112, 42); c.line_to(112, 62); c.line_to(80, 66); c.stroke()
    c.arc(52, 74, 9, 0, 2 * math.pi); c.fill()
    c.move_to(30, 46); c.line_to(22, 30); c.stroke()


def goal(c):
    c.move_to(14, 108); c.line_to(14, 28); c.line_to(114, 28); c.line_to(114, 108); c.stroke()
    c.set_line_width(3)
    for x in range(30, 114, 16):
        c.move_to(x, 30); c.line_to(x, 104); c.stroke()
    for y in range(44, 108, 16):
        c.move_to(16, y); c.line_to(112, y); c.stroke()
    c.set_line_width(LW)
    c.move_to(6, 110); c.line_to(122, 110); c.stroke()


def stadium(c):
    c.save(); c.translate(64, 70); c.scale(1, 0.45); c.arc(0, 0, 54, 0, 2 * math.pi); c.restore(); c.stroke()
    c.save(); c.translate(64, 70); c.scale(1, 0.45); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore(); c.stroke()
    c.move_to(10, 70); c.line_to(10, 92); c.stroke(); c.move_to(118, 70); c.line_to(118, 92); c.stroke()
    c.save(); c.translate(64, 92); c.scale(1, 0.45); c.arc(0, 0, 54, 0, math.pi); c.restore(); c.stroke()
    for x in (26, 102):
        c.move_to(x, 46); c.line_to(x, 14); c.stroke()
        c.arc(x, 12, 6, 0, 2 * math.pi); c.fill()


def globe(c):
    c.arc(64, 64, 50, 0, 2 * math.pi); c.stroke()
    c.save(); c.translate(64, 64); c.scale(0.45, 1); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore(); c.stroke()
    c.move_to(14, 64); c.line_to(114, 64); c.stroke()
    c.move_to(22, 38); c.line_to(106, 38); c.stroke(); c.move_to(22, 90); c.line_to(106, 90); c.stroke()


def shield(c):
    c.move_to(64, 12); c.line_to(108, 26); c.curve_to(108, 76, 90, 102, 64, 116); c.curve_to(38, 102, 20, 76, 20, 26); c.close_path(); c.stroke()
    c.move_to(64, 30); c.line_to(64, 96); c.stroke()
    c.move_to(36, 56); c.line_to(92, 56); c.stroke()


def calendar(c):
    rrect(c, 16, 26, 96, 86, 10); c.stroke()
    c.move_to(16, 50); c.line_to(112, 50); c.stroke()
    for x in (40, 88):
        c.move_to(x, 14); c.line_to(x, 36); c.stroke()
    for i in range(3):
        for j in range(2):
            c.rectangle(32 + i * 26, 62 + j * 24, 12, 12); c.fill()


def stopwatch(c):
    c.arc(64, 72, 44, 0, 2 * math.pi); c.stroke()
    c.move_to(64, 28); c.line_to(64, 14); c.stroke(); c.move_to(50, 12); c.line_to(78, 12); c.stroke()
    c.move_to(64, 72); c.line_to(64, 46); c.stroke(); c.move_to(64, 72); c.line_to(84, 84); c.stroke()
    c.move_to(98, 34); c.line_to(106, 26); c.stroke()


def players(c):
    for cx, sc in ((44, 1.0), (86, 1.0)):
        c.arc(cx, 34, 14, 0, 2 * math.pi); c.stroke()
        c.move_to(cx - 26, 112); c.curve_to(cx - 26, 72, cx + 26, 72, cx + 26, 112); c.stroke()


def boot(c):
    c.move_to(26, 22); c.line_to(54, 22); c.line_to(58, 60); c.curve_to(80, 64, 112, 70, 112, 90); c.line_to(112, 96)
    c.line_to(20, 96); c.curve_to(18, 70, 24, 46, 26, 22); c.close_path(); c.stroke()
    for x in (34, 62, 90):
        c.move_to(x, 96); c.line_to(x, 110); c.stroke()


def plane(c):  # seen from above, nose up
    c.move_to(64, 10); c.curve_to(72, 10, 72, 24, 72, 30); c.line_to(72, 92); c.line_to(64, 116); c.line_to(56, 92); c.line_to(56, 30)
    c.curve_to(56, 24, 56, 10, 64, 10); c.close_path(); c.stroke()
    c.move_to(56, 50); c.line_to(12, 74); c.line_to(12, 84); c.line_to(56, 72); c.stroke()
    c.move_to(72, 50); c.line_to(116, 74); c.line_to(116, 84); c.line_to(72, 72); c.stroke()
    c.move_to(58, 98); c.line_to(40, 110); c.stroke(); c.move_to(70, 98); c.line_to(88, 110); c.stroke()


def handshake(c):
    c.move_to(8, 52); c.line_to(32, 40); c.line_to(58, 52); c.stroke()
    c.move_to(120, 52); c.line_to(96, 40); c.line_to(66, 50); c.line_to(46, 64); c.curve_to(40, 70, 48, 78, 56, 72); c.line_to(72, 62); c.stroke()
    c.move_to(32, 72); c.line_to(52, 92); c.curve_to(58, 98, 66, 96, 68, 90); c.stroke()
    c.move_to(58, 86); c.line_to(74, 98); c.curve_to(80, 102, 88, 98, 86, 90); c.stroke()
    c.move_to(72, 80); c.line_to(90, 90); c.curve_to(98, 92, 104, 84, 98, 78); c.line_to(96, 74); c.stroke()
    c.move_to(96, 74); c.line_to(108, 66); c.stroke()


def house(c):
    c.move_to(14, 62); c.line_to(64, 18); c.line_to(114, 62); c.stroke()
    c.move_to(28, 52); c.line_to(28, 110); c.line_to(100, 110); c.line_to(100, 52); c.stroke()
    rrect(c, 52, 74, 24, 36, 4); c.stroke()


def equals(c):
    c.arc(64, 64, 50, 0, 2 * math.pi); c.stroke()
    c.move_to(38, 52); c.line_to(90, 52); c.stroke(); c.move_to(38, 76); c.line_to(90, 76); c.stroke()


def chart(c):
    c.move_to(16, 16); c.line_to(16, 112); c.line_to(116, 112); c.stroke()
    for i, h in enumerate((30, 52, 40, 72)):
        c.rectangle(30 + i * 22, 104 - h, 14, h); c.fill()


def coins(c):
    for k, y in enumerate((92, 72, 52)):
        c.save(); c.translate(56, y); c.scale(1, 0.38); c.arc(0, 0, 36, 0, 2 * math.pi); c.restore(); c.stroke()
    c.move_to(20, 52); c.line_to(20, 92); c.stroke(); c.move_to(92, 52); c.line_to(92, 92); c.stroke()
    c.arc(98, 36, 18, 0, 2 * math.pi); c.stroke()


def flag(c):
    c.move_to(30, 116); c.line_to(30, 12); c.stroke()
    c.move_to(30, 16); c.line_to(104, 34); c.line_to(30, 56); c.close_path(); c.fill()
    c.save(); c.translate(30, 116); c.scale(1, 0.3); c.arc(0, 0, 22, math.pi, 2 * math.pi); c.restore(); c.stroke()


def gloves(c):
    rrect(c, 30, 40, 64, 70, 18); c.stroke()
    for x in (40, 56, 72):
        c.move_to(x + 4, 40); c.line_to(x + 4, 16); c.stroke()
    c.move_to(94, 70); c.curve_to(112, 66, 116, 48, 104, 42); c.stroke()
    c.move_to(38, 110); c.line_to(86, 110); c.stroke()


ICONS = {f.__name__: f for f in (ball, cup, whistle, goal, stadium, globe, shield, calendar, stopwatch, players, boot, plane, handshake,
                                 house, equals, chart, flag)}


def spinning_ball(frames=36, size=220):
    """A football turning slowly: the classic 12 pentagon pattern on a shaded sphere, viewed as it rotates."""
    phi = (1 + 5 ** 0.5) / 2
    pent = []
    for a in (-1, 1):
        for b in (-phi, phi):
            pent += [(0, a, b), (a, b, 0), (b, 0, a)]
    P = np.array(pent, float)
    hexc = []  # hexagon panels sit over the 20 faces of the icosahedron: the centroid of every triple of neighbouring vertices
    for i in range(12):
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                if all(abs(np.linalg.norm(P[u] - P[v]) - 2) < 1e-6 for u, v in ((i, j), (i, k), (j, k))):
                    hexc.append(tuple((P[i] + P[j] + P[k]) / 3))
    centres = np.array(pent + hexc, float)
    centres /= np.linalg.norm(centres, axis=1)[:, None]
    is_pent = np.arange(len(centres)) < 12
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    r = size / 2 - 3
    nx, ny = (xx - size / 2) / r, (yy - size / 2) / r
    inside = nx ** 2 + ny ** 2 <= 1
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    out = []
    for f in range(frames):
        th = 2 * math.pi * f / frames
        rot = np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
        tilt = np.array([[1, 0, 0], [0, math.cos(0.4), -math.sin(0.4)], [0, math.sin(0.4), math.cos(0.4)]])
        c = centres @ (tilt @ rot).T
        p = np.stack([nx, ny, nz], -1)
        dots = (p @ c.T) / np.where(is_pent, 2.32744, 2.26728)  # radial projection of a truncated icosahedron
        order = np.argsort(dots, axis=-1)
        first = np.take_along_axis(dots, order[..., -1:], -1)[..., 0]
        second = np.take_along_axis(dots, order[..., -2:-1], -1)[..., 0]
        patch = is_pent[order[..., -1]]
        seam = (first - second) < 0.0045
        light = np.clip(0.35 + 0.65 * (-0.4 * nx - 0.5 * ny + 0.77 * nz), 0, 1)
        rgb = np.zeros((size, size, 3))
        base = np.array([250, 246, 236.0])
        rgb[:] = base * light[..., None]
        rgb[patch] = (np.array([18, 52, 38.0]) * (0.6 + 0.4 * light[patch, None]))
        rgb[seam] = np.array([214, 172, 72.0]) * light[seam, None]
        edge = (nx ** 2 + ny ** 2 > 0.94) & inside
        rgb[edge] = np.array([242, 193, 78.0])
        alpha = np.where(inside, 255, 0)
        img = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
        out.append(Image.fromarray(img, "RGBA"))
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in ICONS.items():
        surf, c = canvas()
        fn(c)
        surf.write_to_png(str(OUT / f"{name}.png"))
    frames = spinning_ball()
    # GIF transparency: map transparent pixels to one palette index
    pal_frames = []
    for im in frames:
        a = im.getchannel("A")
        p = im.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=63)
        p.paste(63, mask=Image.eval(a, lambda v: 255 if v < 128 else 0))
        pal_frames.append(p)
    pal_frames[0].save(OUT.parent / "spinning_ball.gif", save_all=True, append_images=pal_frames[1:], duration=70, loop=0,
                       transparency=63, disposal=2)
    print("icons written:", len(ICONS), "and spinning_ball.gif", (OUT.parent / "spinning_ball.gif").stat().st_size // 1024, "KB")
