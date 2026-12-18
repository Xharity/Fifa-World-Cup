"""Draw the moving background used behind every report page: a floodlit pitch at night. Mowing stripes sit still while two
floodlight beams sweep slowly across and light specks drift through them. Writes a looping GIF plus a still PNG of the pitch."""
import math
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "powerbi" / "assets"
W, H, FRAMES = 800, 500, 32
BG = np.array([6, 20, 15], float)
rng = np.random.default_rng(1930)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# Still layer: mowing stripes, a faint centre circle and halfway line, darker towards the edges.
stripe = ((xx // 60) % 2 == 0) * 4.0
vign = 1 - 0.45 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.45) / H) ** 2)
r = np.hypot(xx - W / 2, yy - H * 0.58)
lines = (np.abs(r - 95) < 1.0) * 10.0 + (np.abs(xx - W / 2) < 0.8) * 9.0
base = np.clip((BG[None, None, :] + np.stack([stripe * 0.4, stripe, stripe * 0.6], -1) + lines[..., None] * np.array([0.5, 1, 0.75]))
               * vign[..., None], 0, 255)

specks = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 1.8), rng.uniform(0, 2 * math.pi)) for _ in range(90)]


def beam(t, x0, phase):
    """Soft wedge of light from a floodlight at the top edge, swinging gently."""
    ang = math.radians(90 + 24 * math.sin(2 * math.pi * t / FRAMES + phase))
    dx, dy = math.cos(ang), math.sin(ang)
    vx, vy = xx - x0, yy + 30
    along = vx * dx + vy * dy
    across = np.abs(-vx * dy + vy * dx)
    width = 20 + along * 0.32
    return np.clip(1 - across / np.maximum(width, 1), 0, 1) ** 1.6 * np.clip(1 - along / 750, 0, 1) * (along > 0)


def frame(t):
    img = base.copy()
    light = 0.5 * beam(t, 200, 0.0) + 0.5 * beam(t, W - 200, math.pi)
    img += light[..., None] * np.array([55, 78, 48])
    for x, y, s, ph in specks:
        y2 = (y - t * 3) % H
        x2 = x + 5 * math.sin(2 * math.pi * t / FRAMES + ph)
        k = 0.5 + 0.5 * math.sin(2 * math.pi * t / FRAMES * 2 + ph)
        x0, y0 = int(x2), int(y2)
        if 1 <= x0 < W - 2 and 1 <= y0 < H - 2:
            boost = 1.0 + 2.5 * light[y0, x0]
            img[y0:y0 + 2, x0:x0 + 2] += np.array([60, 70, 50]) * s * k * boost * 0.8
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    frames = [frame(t) for t in range(FRAMES)]
    pal = frames[FRAMES // 4].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(OUT / "pitch.gif", save_all=True, append_images=q[1:], duration=120, loop=0, disposal=1)
    Image.fromarray(base.astype(np.uint8)).save(OUT / "pitch.png")
    frames[FRAMES // 4].save(OUT / "pitch_preview.png")
    print("pitch written", (OUT / "pitch.gif").stat().st_size // 1024, "KB")
