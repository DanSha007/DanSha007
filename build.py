"""Draws the profile artwork. Edit goals.json, then run: python build.py (needs fonttools)."""
import json, datetime as dt
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).parent
SRC = r"C:\Windows\Fonts\bahnschrift.ttf"
Y, K, DIM = "#FFD21F", "#141414", "#8C8C86"

class Face:
    def __init__(s, wght, wdth):
        s.f = instantiateVariableFont(TTFont(SRC), {"wght": wght, "wdth": wdth})
        s.g, s.c, s.u = s.f.getGlyphSet(), s.f.getBestCmap(), s.f["head"].unitsPerEm
        s.cap = s.f["OS/2"].sCapHeight / s.u
    def width(s, t, size, track=0):
        return sum(s.g[s.c[ord(ch)]].width for ch in t) * size / s.u + track * (len(t) - 1)
    def draw(s, t, x, y, size, fill, anchor="start", track=0):
        if anchor == "end": x -= s.width(t, size, track)
        k, pen = size / s.u, SVGPathPen(s.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for ch in t:
            n = s.c[ord(ch)]
            s.g[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += s.g[n].width * k + track
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

BIG, BOLD, REG = Face(700, 75), Face(700, 100), Face(400, 100)
def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" {extra}/>'
def save(name, w, h, label, parts):
    (HERE / "assets" / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
        f'<title>{label}</title>' + "".join(parts) + "</svg>\n", encoding="utf-8")

def header():
    W, H, M = 1200, 390, 44
    name = "DANSHA007"
    size = 100 * (W - 2 * M) / BIG.width(name, 100)
    cap = size * BIG.cap
    p = [rect(0, 0, W, H, Y, 'rx="10"')]
    p.append(BOLD.draw("API gateways, document tools, cloud", M, 60, 25, K))
    p.append(BOLD.draw("2027", W - M, 60, 25, K, "end"))
    p.append(BIG.draw(name, M, 92 + cap, size, K))
    for i in range(53):                       # one tick per week
        x = M + i * (W - 2 * M - 3) / 52
        p.append(rect(x, H - (40 if i % 13 == 0 else 22), 3, 40 if i % 13 == 0 else 22, K))
    print("header name bottom", 92 + cap)
    save("header.svg", W, H, "DanSha007. API gateways, document tools, cloud.", p)

def year():
    d = json.loads((HERE / "goals.json").read_text(encoding="utf-8")); yr = d["year"]
    W, M, top, row = 900, 34, 172, 104
    H = top + row * len(d["goals"]) + 24
    j1 = dt.date(yr, 1, 1); days = (dt.date(yr + 1, 1, 1) - j1).days
    X = lambda day: M + (W - 2 * M) * day / days
    off = lambda s: (dt.date(yr, *map(int, s.split("-"))) - j1).days
    p = [rect(0, 0, W, H, K, 'rx="10"'), BIG.draw(f"{yr}: top 1%", M, 82, 58, Y)]
    p.append(REG.draw("The target, and the work that has to back it up", W - M, 80, 23, "#F4F4EF", "end"))
    for m in range(12):
        x = X((dt.date(yr, m + 1, 1) - j1).days)
        p += [rect(x, 118, 1.5, H - 142, "#343432"), REG.draw(dt.date(yr, m + 1, 1).strftime("%b"), x + 8, 136, 19, "#B5B5AE")]
    for i, g in enumerate(d["goals"]):
        y = top + i * row; a, b = X(off(g["start"])), X(off(g["due"]) + 1)
        frac = min(1, g["done"] / g["target"])
        label = f'{g["done"]} of {g["target"]}'
        p.append(rect(M, y - 6, W - 2 * M, 44, K))          # keep month lines out of the text
        p.append(BOLD.draw(g["name"], M, y + 22, 27, "#F4F4EF"))
        p.append(REG.draw(g["what"], M + 170, y + 22, 23, "#D0D0C9"))
        p.append(BOLD.draw(label, W - M, y + 22, 25, Y, "end"))
        p.append(rect(a, y + 44, b - a, 20, "#4A430F"))
        if frac: p.append(rect(a, y + 44, (b - a) * frac, 20, Y))
        p.append(rect(b - 6, y + 38, 6, 32, Y))
    label = f"{yr} goals: " + "; ".join(f'{g["what"]}, {g["done"]} of {g["target"]}' for g in d["goals"])
    save("year.svg", W, H, label, p)

header(); year()
