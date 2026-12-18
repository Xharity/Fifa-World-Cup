"""Draw simplified national flags as small SVGs for every World Cup host and winner.
Each flag is written into data/model/flags.csv as an image URL (an SVG data URI), so Power BI can show
the flag of whichever country a card or table names."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "model" / "flags.csv"
PREVIEW = ROOT / "powerbi" / "assets" / "flags"

W, H = 30, 20


def stripes_h(*colours):
    h = H / len(colours)
    return "".join(f'<rect y="{i * h:.3f}" width="{W}" height="{h + 0.05:.3f}" fill="{c}"/>' for i, c in enumerate(colours))


def stripes_v(*colours):
    w = W / len(colours)
    return "".join(f'<rect x="{i * w:.3f}" width="{w + 0.05:.3f}" height="{H}" fill="{c}"/>' for i, c in enumerate(colours))


def star(cx, cy, r, fill, points=5, inner=0.38, rot=-90):
    pts = []
    for k in range(points * 2):
        rr = r if k % 2 == 0 else r * inner
        a = math.radians(rot + k * 180 / points)
        pts.append(f"{cx + rr * math.cos(a):.3f},{cy + rr * math.sin(a):.3f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def sun(cx, cy, r, fill="#F6B40E", rays=16):
    body = f'<circle cx="{cx}" cy="{cy}" r="{r * 0.55:.3f}" fill="{fill}"/>'
    for k in range(rays):
        a = math.radians(k * 360 / rays)
        x1, y1 = cx + r * 0.6 * math.cos(a), cy + r * 0.6 * math.sin(a)
        x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a)
        body += f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{fill}" stroke-width="0.7"/>'
    return body


FLAGS = {
    "Argentina": stripes_h("#74ACDF", "#FFFFFF", "#74ACDF") + sun(15, 10, 3.2),
    "Brazil": f'<rect width="{W}" height="{H}" fill="#009C3B"/><polygon points="15,2.2 27.6,10 15,17.8 2.4,10" fill="#FFDF00"/>'
              '<circle cx="15" cy="10" r="4.6" fill="#002776"/>'
              '<path d="M10.6,9.1 Q15,7.6 19.5,11" stroke="#FFFFFF" stroke-width="0.9" fill="none"/>',
    "Chile": '<rect width="30" height="10" fill="#FFFFFF"/><rect y="10" width="30" height="10" fill="#D52B1E"/>'
             '<rect width="10" height="10" fill="#0039A6"/>' + star(5, 5, 3, "#FFFFFF"),
    "England": '<rect width="30" height="20" fill="#FFFFFF"/><rect x="12.6" width="4.8" height="20" fill="#CE1124"/>'
               '<rect y="7.6" width="30" height="4.8" fill="#CE1124"/>',
    "France": stripes_v("#0055A4", "#FFFFFF", "#EF4135"),
    "Germany": stripes_h("#000000", "#DD0000", "#FFCE00"),
    "Italy": stripes_v("#009246", "#FFFFFF", "#CE2B37"),
    "Mexico": stripes_v("#006847", "#FFFFFF", "#CE1126") + '<circle cx="15" cy="10" r="2.4" fill="#8C5A2B"/>'
              '<circle cx="15" cy="10" r="1.2" fill="#E9B44C"/>',
    "Russia": stripes_h("#FFFFFF", "#0039A6", "#D52B1E"),
    "South Africa": '<rect width="30" height="20" fill="#FFFFFF"/><rect width="30" height="6.67" fill="#E03C31"/>'
                    '<rect y="13.33" width="30" height="6.67" fill="#001489"/>'
                    '<polygon points="0,0 4.5,0 13.5,7.8 30,7.8 30,12.2 13.5,12.2 4.5,20 0,20" fill="#FFFFFF"/>'
                    '<polygon points="0,1.4 3,1.4 12.4,8.8 30,8.8 30,11.2 12.4,11.2 3,18.6 0,18.6" fill="#007749"/>'
                    '<polygon points="0,3.4 9.4,10 0,16.6" fill="#FFB612"/><polygon points="0,4.8 7.4,10 0,15.2" fill="#000000"/>',
    "Spain": '<rect width="30" height="20" fill="#AA151B"/><rect y="5" width="30" height="10" fill="#F1BF00"/>',
    "Sweden": '<rect width="30" height="20" fill="#006AA7"/><rect x="9" width="3.4" height="20" fill="#FECC00"/>'
              '<rect y="8.3" width="30" height="3.4" fill="#FECC00"/>',
    "Switzerland": '<rect width="30" height="20" fill="#DA291C"/><rect x="13.4" y="4.2" width="3.2" height="11.6" fill="#FFFFFF"/>'
                   '<rect x="9.2" y="8.4" width="11.6" height="3.2" fill="#FFFFFF"/>',
    "United States": "".join(f'<rect y="{k * 20 / 13:.3f}" width="30" height="{20 / 13 + 0.03:.3f}" fill="{"#B22234" if k % 2 == 0 else "#FFFFFF"}"/>'
                             for k in range(13)) + '<rect width="12" height="10.77" fill="#3C3B6E"/>'
                     + "".join(star(1.3 + c * 2.35, 1.3 + r * 2.1, 0.65, "#FFFFFF") for r in range(5) for c in range(5)),
    "Uruguay": "".join(f'<rect y="{k * 20 / 9:.3f}" width="30" height="{20 / 9 + 0.03:.3f}" fill="{"#FFFFFF" if k % 2 == 0 else "#0038A8"}"/>'
                       for k in range(9)) + '<rect width="11" height="11.11" fill="#FFFFFF"/>' + sun(5.5, 5.55, 3.6),
    "South Korea": '<rect width="30" height="20" fill="#FFFFFF"/><g transform="rotate(33.7 15 10)">'
                   '<circle cx="15" cy="10" r="5" fill="#0047A0"/><path d="M10,10 A5,5 0 0 1 20,10 Z" fill="#CD2E3A"/>'
                   '<circle cx="12.5" cy="10" r="2.5" fill="#CD2E3A"/><circle cx="17.5" cy="10" r="2.5" fill="#0047A0"/></g>'
                   + "".join(f'<rect x="{x}" y="{y}" width="4" height="0.8" fill="#000000" transform="rotate({r} {x + 2} {y + 0.4})"/>'
                             for x, y, r in ((3.5, 3.6, 34), (3.5, 5.0, 34), (22.5, 14.4, 34), (22.5, 15.8, 34),
                                             (22.5, 3.6, -34), (22.5, 5.0, -34), (3.5, 14.4, -34), (3.5, 15.8, -34))),
    "Japan": '<rect width="30" height="20" fill="#FFFFFF"/><circle cx="15" cy="10" r="6" fill="#BC002D"/>',
}


def svg(inner, w=W, h=H):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 4}" height="{h * 4}">'
            f'<clipPath id="r"><rect width="{w}" height="{h}" rx="1.6"/></clipPath><g clip-path="url(#r)">{inner}</g>'
            f'<rect x="0.15" y="0.15" width="{w - 0.3}" height="{h - 0.3}" rx="1.6" fill="none" stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="0.3"/></svg>')


def joint(a, b):
    """The joint 2002 host: the centre of each flag, side by side in one image."""
    return (f'<clipPath id="lh"><rect width="15" height="20"/></clipPath><clipPath id="rh"><rect x="15" width="15" height="20"/></clipPath>'
            f'<g clip-path="url(#lh)"><g transform="translate(-7.5 0)">{FLAGS[a]}</g></g>'
            f'<g clip-path="url(#rh)"><g transform="translate(7.5 0)">{FLAGS[b]}</g></g>'
            '<rect x="14.8" width="0.4" height="20" fill="#0B2219"/>')


rows = {k: svg(v) for k, v in FLAGS.items()}
rows["Korea/Japan"] = svg(joint("South Korea", "Japan"))

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["country", "flag"])
        for k in sorted(rows):
            # plain SVG text in the URL: Power BI tables draw this form ("#" must be written as %23)
            w.writerow([k, "data:image/svg+xml;utf8," + rows[k].replace("#", "%23")])
            (PREVIEW / f"{k.replace('/', '_').replace(' ', '_')}.svg").write_text(rows[k])
    print("flags written:", len(rows))
