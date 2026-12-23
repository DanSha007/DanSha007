"""Draws the tower on the profile page, once for day and once for night.

Edit goals.json, then run: python build.py (needs fonttools and Windows' Bahnschrift).
Each goal is a floor under construction. Its progress bar fills as "done" goes up.
"""
import json, random
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).parent
SRC = r"C:\Windows\Fonts\bahnschrift.ttf"
W, H = 1000, 2170
L, R, S = 130, 870, 762            # building left, right, and where the lift shaft starts
CTRL, PDF, GATE, GROUND, BASE = 920, 1220, 1520, 1820, 2070

class Face:
    def __init__(s, wght, wdth):
        s.f = instantiateVariableFont(TTFont(SRC), {"wght": wght, "wdth": wdth})
        s.g, s.c, s.u = s.f.getGlyphSet(), s.f.getBestCmap(), s.f["head"].unitsPerEm
        s.cap = s.f["OS/2"].sCapHeight / s.u
    def width(s, t, size): return sum(s.g[s.c[ord(ch)]].width for ch in t) * size / s.u
    def __call__(s, t, x, y, size, fill, anchor="start"):
        x -= s.width(t, size) * {"start": 0, "middle": .5, "end": 1}[anchor]
        k, pen = size / s.u, SVGPathPen(s.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for ch in t:
            n = s.c[ord(ch)]
            s.g[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += s.g[n].width * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

BIG, BOLD, REG = Face(700, 75), Face(700, 92), Face(400, 92)

def rect(x, y, w, h, f, rx=0, extra=""): return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}" rx="{rx}" {extra}/>'
def circ(x, y, r, f, extra=""): return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{f}" {extra}/>'
def path(d, s="none", w=0, f="none", extra=""): return f'<path d="{d}" stroke="{s}" stroke-width="{w}" fill="{f}" {extra}/>'
def g(inner, cls="", tr=""):
    return f'<g{f" transform=%s" % chr(34) + tr + chr(34) if tr else ""}{f" class=%s" % chr(34) + cls + chr(34) if cls else ""}>{"".join(inner)}</g>'

DAY = dict(sky=("#5CC8BE", "#BFE8D2", "#FFE9B8"), orb="#FFF6D6", name="#17302E", far="#8FD3C4", near="#5FB5A8", win="#D8F3E6",
           cloud="#FFFFFF", wall="#F3E4C8", edge="#17302E", steel="#D9482B", board="#FFF8E7", ink="#17302E", dim="#4B5F5A",
           soil=("#8A5A3C", "#6B4330"), rock="#A87350", grass="#3E9B62", bar="#E8D5B0", shaft="#D9C7A4")
NIGHT = dict(sky=("#1A0F24", "#5A1F4B", "#F0703F"), orb="#FFE7B0", name="#FFE7B0", far="#4A1B42", near="#2B1230", win="#FFC24D",
           cloud="#8A3A5E", wall="#3A2036", edge="#120912", steel="#FF8A3D", board="#2A1428", ink="#FFE7B0", dim="#E0B79B",
           soil=("#2C1820", "#1C0F16"), rock="#4A2B33", grass="#28523F", bar="#54304C", shaft="#241020")

CSS = """
.lift{animation:lift 32s ease-in-out infinite}
@keyframes lift{0%,7%{transform:translateY(0)}14%,24%{transform:translateY(-242px)}31%,41%{transform:translateY(-542px)}48%,58%{transform:translateY(-842px)}68%,78%{transform:translateY(-1654px)}94%,100%{transform:translateY(0)}}
.trolley{animation:trolley 18s ease-in-out infinite alternate}@keyframes trolley{from{transform:translateX(-108px)}to{transform:translateX(52px)}}
.load{animation:sway 4s ease-in-out infinite alternate;transform-origin:600px 322px}@keyframes sway{from{transform:rotate(-2.5deg)}to{transform:rotate(2.5deg)}}
.drift{animation:drift 60s linear infinite alternate}.drift.b{animation-duration:85s;animation-direction:alternate-reverse}@keyframes drift{from{transform:translateX(-90px)}to{transform:translateX(120px)}}
.tw{animation:tw 3.6s ease-in-out infinite}@keyframes tw{50%{opacity:.25}}
.spark{animation:spark 2.4s steps(1) infinite}@keyframes spark{0%,30%{opacity:0}34%{opacity:1}38%{opacity:0}42%{opacity:1}52%{opacity:0}56%{opacity:1}60%,100%{opacity:0}}
.trace{stroke-dasharray:560;animation:trace 9s linear infinite}@keyframes trace{0%{stroke-dashoffset:560}60%,92%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}
.alarm{opacity:1;animation:alarm 9s linear infinite}@keyframes alarm{0%,40%{opacity:0}43%{opacity:1}50%{opacity:.35}57%{opacity:1}64%{opacity:.35}71%,92%{opacity:1}100%{opacity:0}}
.type{animation:type .5s ease-in-out infinite alternate}@keyframes type{to{transform:translateY(-4px)}}
.ok{animation:ok 9s linear infinite}.ok.b{animation-delay:-3s}@keyframes ok{0%{transform:translateX(-120px)}32%,38%{transform:translateX(330px)}76%,100%{transform:translateX(800px)}}
.no{animation:no 9s linear infinite;animation-delay:-6s}@keyframes no{0%{transform:translateX(-120px)}32%,42%{transform:translateX(330px)}47%{transform:translateX(316px) rotate(-7deg)}80%,100%{transform:translateX(-120px)}}
.stamp{animation:stamp 9s steps(1) infinite}.stamp.b{animation-delay:-3s}@keyframes stamp{0%{opacity:0}36%,100%{opacity:1}}
.red{opacity:0;animation:red 9s steps(1) infinite;animation-delay:-6s}@keyframes red{0%,31%{opacity:0}32%{opacity:1}50%,100%{opacity:0}}
.arm{animation:arm 8s ease-in-out infinite}@keyframes arm{0%,10%{transform:translate(0,-46px)}28%,40%{transform:translate(0,0)}56%,100%{transform:translate(0,-46px)}}
.held{animation:held 8s steps(1) infinite}@keyframes held{0%{opacity:1}36%,100%{opacity:0}}
.set{animation:set 8s steps(1) infinite}@keyframes set{0%{opacity:0}36%,94%{opacity:1}98%,100%{opacity:0}}
.rev{animation:rev 8s ease-out infinite}@keyframes rev{0%,42%{transform:translateX(-70px);opacity:0}52%,94%{transform:none;opacity:1}100%{opacity:0}}
.tail{animation:tail 1.8s ease-in-out infinite alternate;transform-origin:391px 1500px}@keyframes tail{from{transform:rotate(-10deg)}to{transform:rotate(14deg)}}
.flag{animation:flag 2.2s ease-in-out infinite alternate;transform-origin:180px 340px}@keyframes flag{from{transform:skewY(-3deg)}to{transform:skewY(4deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

def person(x, y, coat, skin="#B9734A", hat=None, hair="#2A1A18", arm=""):
    """Standing figure, feet at (x, y)."""
    p = [rect(x - 11, y - 30, 9, 30, "#2B2430"), rect(x + 2, y - 30, 9, 30, "#2B2430"),
         rect(x - 15, y - 70, 30, 44, coat, 11), circ(x, y - 83, 12, skin),
         path(f"M{x-12} {y-84}a12 12 0 0 1 24 0z", f=hair)]
    if hat: p += [path(f"M{x-14} {y-86}a14 13 0 0 1 28 0z", f=hat), rect(x - 17, y - 88, 34, 4, hat, 2)]
    return "".join(p) + arm

def sky(c, night):
    rnd, p = random.Random(7), []
    p.append(rect(0, 0, W, GROUND, "url(#sky)"))
    if night:
        p += [circ(rnd.uniform(10, 990), rnd.uniform(10, 800), rnd.uniform(1.2, 3), "#FFE7B0",
              f'class="tw" style="animation-delay:-{rnd.uniform(0, 3.6):.1f}s"') for _ in range(70)]
        p += [circ(846, 420, 58, c["orb"]), circ(824, 404, 52, "#33142F")]
    else:
        p += [circ(850, 430, 92, c["orb"], 'opacity=".45"'), circ(850, 430, 62, c["orb"])]
    def cloud(x, y, k): return g([rect(0, 0, 190, 34, c["cloud"], 17), circ(62, 0, 30, c["cloud"]), circ(108, -8, 40, c["cloud"])], tr=f"translate({x} {y}) scale({k})")
    p.append(g([cloud(20, 520, .9), cloud(800, 700, 1)], "drift"))
    p.append(g([cloud(-40, 900, 1.1), cloud(860, 1010, .8)], "drift b"))
    for col, lo, hi, step in ((c["far"], 760, 1180, 74), (c["near"], 1120, 1500, 92)):
        x = -20
        while x < W:
            w, top = step + rnd.randint(-14, 22), rnd.randint(lo, hi)
            p.append(rect(x, top, w, GROUND - top, col))
            for wy in range(top + 24, GROUND - 40, 46):
                for wx in range(int(x) + 14, int(x + w) - 18, 26):
                    if (wx < L - 14 or wx > R) and rnd.random() < (.5 if night else .75):
                        p.append(rect(wx, wy, 11, 18, c["win"], 0, 'opacity=".7"'))
            x += w + rnd.randint(2, 14)
    return p

def crane(c):
    s, p = c["steel"], []
    p.append(path(f"M914 {GROUND+52}V262M950 {GROUND+52}V262", s, 7))
    p.append(path("".join(f"M914 {y}L950 {y-36}M950 {y}L914 {y-36}" for y in range(GROUND + 52, 340, -36)), s, 3))
    p.append(path("M40 322H990M932 262L300 306M932 262L990 306M40 306H990", s, 6))
    p.append(path("".join(f"M{x} 322L{x+17} 306L{x+34} 322" for x in range(40, 890, 34)), s, 3))
    p += [rect(958, 322, 40, 46, c["edge"], 4), rect(902, 322, 44, 40, "#F4C542", 5), rect(908, 328, 24, 20, "#CDEFF0", 3)]
    p.append(g([rect(576, 318, 48, 12, c["edge"], 4), g([path("M600 328V358M600 358L548 380M600 358L652 380", c["edge"], 3.5),
             rect(530, 380, 140, 14, "#F4C542", 2)], "load")], "trolley"))
    return [g(p, tr="translate(0 -52)")]

def site(c, goals):
    p, s, top = [], c["steel"], 402
    n, fh = len(goals), (CTRL - 402) / len(goals)
    p.append(path("".join(f"M{x} {top}V{CTRL}" for x in (L + 6, S, R - 6)), s, 12))
    for i in range(n):
        y = top + i * fh
        p.append(path(f"M{S} {y+fh:.0f}L{R-6} {y:.0f}M{S} {y:.0f}L{R-6} {y+fh:.0f}", s, 3, extra='opacity=".6"'))
        p.append(rect(L - 6, y, R - L + 12, 12, s))
    for i, q in enumerate(goals):                      # first goal sits lowest and gets built first
        y = CTRL - (i + 1) * fh + 23
        f = min(1, q["done"] / q["target"])
        x, w, h = L + 24, S - L - 36, fh - 34
        p += [rect(x, y, w, h, c["board"], 5), BOLD(q["name"], x + 18, y + 38, 33, c["ink"]),
              BOLD(f'{q["done"]} of {q["target"]}', x + w - 18, y + 38, 31, c["steel"] if c is NIGHT else "#B5341A", "end"),
              REG(q["short"], x + 18, y + 70, 27, c["dim"]), rect(x + 18, y + h - 13, w - 36, 7, c["bar"], 3)]
        if f: p.append(rect(x + 18, y + h - 13, (w - 36) * f, 7, s, 3))
    p.append(path("M180 402V338", c["edge"], 5))
    p.append(g([path("M182 338H372L352 363L372 388H182z", f="#F4C542"), BOLD("Top 1%", 200, 375, 34, "#1D1520")], "flag"))
    p.append(person(400, 402, "#F28C28", hat="#F4C542"))
    p.append(person(742, 402, "#3E9B62", "#8D5637", hat="#FFFFFF"))
    p.append(g([path("M438 400l-12-20M438 400l2-27M438 400l17-19M438 400l24-7", "#FFF3B0", 4), circ(438, 400, 7, "#FFFFFF")], "spark"))
    return p

def shell(c):
    p = [rect(L - 14, CTRL, R - L + 28, GROUND - CTRL, c["wall"]), rect(S, CTRL, R - S, BASE - CTRL, c["shaft"])]
    return p

def slab(c, y): return rect(L - 24, y - 7, R - L + 48, 14, c["edge"])

def control():
    y, p = CTRL, []
    p.append(rect(L, y, S - L, 300, "#0F2B22"))
    p.append(path("".join(f"M{L} {k}H{S}" for k in range(y + 40, y + 300, 40)), "#164034", 2))
    p += [BOLD("Control room", L + 24, y + 58, 42, "#B8F26B"), REG("Finds what broke, and when", L + 24, y + 94, 27, "#D4EBCF")]
    p += [rect(492, y + 30, 250, 158, "#061510", 10), rect(492, y + 30, 250, 158, "none", 10, 'stroke="#3F7A5E" stroke-width="5"')]
    p.append(path("".join(f"M506 {k}H728" for k in range(y + 64, y + 180, 30)), "#143B2D", 2))
    p.append(path(f"M506 {y+160}L530 {y+150}L552 {y+157}L576 {y+146}L600 {y+154}L618 {y+148}L640 {y+62}L660 {y+150}L684 {y+144}L706 {y+152}L728 {y+142}", "#B8F26B", 5, extra='class="trace" stroke-linejoin="round"'))
    p.append(g([circ(640, y + 62, 17, "none", 'stroke="#FF5A45" stroke-width="5"'), circ(640, y + 62, 6, "#FF5A45")], "alarm"))
    p += [rect(L + 24, y + 124, 322, 72, "#061510", 6), REG("requests", L + 38, y + 153, 25, "#F4C542"),
          REG("| where success == false", L + 38, y + 183, 25, "#D4EBCF")]
    p += [rect(180, y + 238, 540, 12, "#D98B3A", 3), rect(206, y + 250, 12, 43, "#8C5522"), rect(682, y + 250, 12, 43, "#8C5522")]
    p += [rect(560, y + 200, 62, 38, "#B8F26B", 4), rect(586, y + 230, 10, 8, "#3F7A5E")]
    # seated operator
    p += [rect(474, y + 190, 40, 62, "#E0563B", 13), circ(494, y + 176, 14, "#8D5637"), path(f"M479 {y+177}a15 15 0 0 1 30 0l-4 -2h-22z", f="#1D1520"),
          g([path(f"M508 {y+208}L546 {y+226}", "#E0563B", 11, extra='stroke-linecap="round"')], "type"), rect(484, y + 252, 20, 41, "#2B2430")]
    p += [rect(238, y + 214, 20, 24, "#F3E4C8", 3), path(f"M258 {y+220}q11 5 0 12", "#F3E4C8", 4)]
    p += [g([rect(330, y + 206, 26, 32, "#C2673A", 3), path(f"M343 {y+208}q-24-14-14-32q14 8 14 32q0-26 18-30q4 20-18 30", f="#5FB56A")], tr="translate(332 0)")]
    return p

def workshop():
    y, p = PDF, []
    p.append(rect(L, y, S - L, 300, "#FF9E9A"))
    p.append("".join(circ(k, j, 3, "#F58580") for j in range(y + 24, y + 290, 26) for k in range(L + 16 + (j // 26 % 2) * 13, S, 26)))
    p += [BOLD("PDF workshop", L + 24, y + 58, 42, "#4A1030"), REG("Edits a page, keeps the original", L + 24, y + 94, 27, "#4A1030")]
    # sheet on an easel
    p += [path(f"M560 {y+290}L596 {y+60}M726 {y+290}L690 {y+60}", "#4A1030", 9), rect(562, y + 74, 162, 196, "#FFFDF6", 3), rect(552, y + 268, 182, 11, "#4A1030", 3)]
    for i, w in enumerate((90, 126, 126, 0, 126, 104, 126, 70)):
        if w: p.append(rect(580, y + 96 + i * 21, w, 10 if i else 13, "#4A1030" if not i else "#C9B7B4", 2))
    p.append(rect(578, y + 156, 130, 16, "none", 2, 'stroke="#D61F5C" stroke-width="2.5" stroke-dasharray="6 4"'))
    p.append(rect(580, y + 159, 126, 10, "#D61F5C", 2, 'class="set"'))
    p.append(rect(500, y + 14, 250, 10, "#4A1030", 3))
    p.append(g([rect(636, y - 40, 14, 160, "#7A2A52"), rect(618, y + 116, 50, 14, "#4A1030", 4), path(f"M622 {y+130}V{y+154}M664 {y+130}V{y+154}", "#4A1030", 7),
                rect(580, y + 159, 126, 10, "#D61F5C", 2, 'class="held"')], "arm"))
    # revisions on a bench: the original stays put
    p += [rect(150, y + 250, 330, 13, "#4A1030", 3), rect(170, y + 263, 12, 30, "#4A1030"), rect(448, y + 263, 12, 30, "#4A1030")]
    for i in range(3):
        x = 164 + i * 80
        p.append(g([rect(x, y + 146, 70, 104, "#FFFDF6", 3), rect(x + 10, y + 160, 50, 7, "#4A1030", 2), rect(x + 10, y + 174, 50, 5, "#C9B7B4", 2), rect(x + 10, y + 185, 38, 5, "#D61F5C" if i else "#C9B7B4", 2),
                    BOLD(f"v{i+1}", x + 35, y + 236, 33, "#4A1030", "middle")], "rev" if i == 2 else ""))
    # workshop cat
    cat = [g([path("M391 1500q34 4 30-30", "#2B2430", 9, extra='stroke-linecap="round"')], "tail"),
           path("M340 1512q-4-44 26-46q32 0 30 46z", f="#2B2430"), circ(350, 1462, 17, "#2B2430"), path("M335 1456l2-20l12 9zM365 1456l-2-20l-12 9z", f="#2B2430"),
          circ(344, 1461, 2.6, "#F4C542"), circ(356, 1461, 2.6, "#F4C542")]
    p.append(g(cat, tr="translate(154 0)"))
    return [f'<g clip-path="url(#pdf)">{"".join(p)}</g>']

def gateway():
    y, p, f = GATE, [], GROUND - 8
    p.append(rect(L, y, S - L, 300, "#F6B73C"))
    p.append('<g clip-path="url(#gate)">' + "".join(path(f"M{446+dx} {f}L{446+dx*5} {y}", "#F9C75F", 16) for dx in (-90, -60, -30, 0, 30, 60, 90)) + "</g>")
    p += [rect(L, y, 392, 112, "#F6B73C"), BOLD("API gateway", L + 24, y + 58, 42, "#12343B"), REG("Checks everyone at the door", L + 24, y + 94, 27, "#12343B")]
    p += [path(f"M396 {f}V{y+190}a65 65 0 0 1 130 0V{f}", "#12343B", 22), path(f"M396 {f}V{y+190}a65 65 0 0 1 130 0V{f}", "#1F8A84", 9)]
    p += [circ(461, y + 160, 17, "#3ED08A"), circ(461, y + 160, 17, "#E5392F", 'class="red"')]
    def packet(t, col, cls, stamp=""):
        return g([rect(0, f - 58, 86, 48, col, 7), rect(10, f - 10, 12, 10, "#12343B", 5), rect(64, f - 10, 12, 10, "#12343B", 5),
                  BOLD(t, 43, f - 25, 27, "#FFFFFF", "middle"), g([circ(82, f - 58, 14, "#3ED08A"), path(f"M75 {f-58}l5 6l9-11", "#FFFFFF", 4)], stamp) if stamp else ""], cls)
    p.append(f'<g clip-path="url(#street)">{packet("GET", "#1F6F8B", "ok", "stamp")}{packet("PUT", "#7A3E9D", "ok b", "stamp b")}{packet("401", "#C9302C", "no")}</g>')
    p.append(person(572, f, "#12343B", hat="#1F8A84"))
    p += [rect(640, f - 54, 104, 54, "#12343B", 5), rect(648, f - 66, 88, 12, "#1F8A84", 3), circ(692, f - 27, 9, "#F6B73C")]
    return p

def under(c):
    rnd, p = random.Random(3), []
    p += [rect(0, GROUND, W, H - GROUND, c["soil"][0]), path(f"M0 2010Q250 1975 500 2020T1000 2000V{H}H0z", f=c["soil"][1])]
    for _ in range(46):
        x, yy = rnd.uniform(0, W), rnd.uniform(GROUND + 40, H - 12)
        if x < L - 30 or x > R + 30 or yy > BASE + 22: p.append(f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{rnd.uniform(6,17):.0f}" ry="{rnd.uniform(4,9):.0f}" fill="{c["rock"]}"/>')
    # ammonite and a lost floppy disk
    p.append(path("M66 1950a8 8 0 0 1 16 0a16 16 0 0 1-32 0a25 25 0 0 1 50 0a34 34 0 0 1-68 0", "#E9D3A6", 6))
    p.append(g([rect(0, 0, 54, 54, "#1D1520", 4), rect(12, 0, 28, 18, "#CFC4B0"), rect(9, 27, 36, 27, "#F3E4C8")], tr="translate(914 1990) rotate(17)"))
    p.append(rect(0, GROUND - 6, W, 18, c["grass"]))
    p += [rect(L - 14, GROUND, R - L + 28, BASE - GROUND + 14, c["edge"]), rect(L, GROUND + 7, S - L, BASE - GROUND - 7, "#5B3A8C"), rect(S, GROUND, R - S, BASE - GROUND, c["shaft"])]
    y = GROUND
    p += [BOLD("Tool room", L + 24, y + 58, 42, "#FFD3F0"), REG("What it all runs on", L + 246, y + 56, 27, "#E9D8FF")]
    tools = [("Python", "#F4C542"), ("FastAPI", "#3ED0A0"), ("React", "#6FD6F2"), ("TypeScript", "#8FB8FF"), ("PowerShell", "#FF9E9A"), ("Cloudflare", "#FF9A3D")]
    for i, (t, col) in enumerate(tools):
        x, yy = L + 22 + (i % 3) * 200, y + 82 + (i // 3) * 82
        p += [rect(x, yy, 188, 60, col, 4), rect(x, yy, 188, 9, "#1D1520", 0, 'opacity=".18"'), BOLD(t, x + 94, yy + 44, 29, "#1D1520", "middle")]
        if i % 3 == 0: p.append(rect(L + 10, yy + 60, 612, 9, "#2B174A", 2))
    return p

def street(c, night):
    p = []
    for x in (36, 968):
        p += [rect(x - 5, 1752, 10, 64, "#7A4A2E"), circ(x, 1726, 38, c["grass"]), circ(x - 20, 1746, 24, c["grass"]), circ(x + 20, 1746, 24, c["grass"])]
    if night: p.append(path("M98 1814V1690h-24", "#120912", 6) + circ(74, 1696, 10, "#FFE7B0") + path("M74 1700L30 1814H112z", f="#FFE7B0", extra='opacity=".22"'))
    return p

def lift(c):
    x, b = S + 9, GROUND + 242
    mid = S + 54
    return [path(f"M{mid} 402V{BASE}", c["edge"], 3, extra='opacity=".5"'),
            g([rect(x, b - 126, 90, 126, "#F4C542", 6), rect(x + 8, b - 116, 74, 108, "#FFF3CF", 3), person(mid, b - 8, "#D61F5C"), rect(x, b - 8, 90, 8, "#1D1520", 3)], "lift")]

def draw(c, night, goals):
    fit = BIG.width("DANSHA007", 100); size = 100 * (W - 90) / fit
    out = sky(c, night) + [BIG("DANSHA007", 45, 26 + size * BIG.cap, size, c["name"])] + crane(c) + street(c, night) + under(c)
    out += site(c, goals) + shell(c) + control() + workshop() + gateway() + lift(c)
    out += [slab(c, y) for y in (CTRL, PDF, GATE, GROUND)]
    label = "A cutaway tower for DanSha007. Finished floors: control room, PDF workshop, API gateway, tool room. Floors under construction: " + "; ".join(f'{q["what"]}, {q["done"]} of {q["target"]}' for q in goals)
    a, b, d = c["sky"]
    defs = (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{d}"/></linearGradient>'
            f'<clipPath id="all"><rect width="{W}" height="{H}" rx="18"/></clipPath><clipPath id="street"><rect x="0" y="{GATE}" width="{S}" height="300"/></clipPath><clipPath id="gate"><rect x="{L}" y="{GATE}" width="{S-L}" height="300"/></clipPath><clipPath id="pdf"><rect x="{L}" y="{PDF}" width="{S-L}" height="300"/></clipPath></defs>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{label}"><title>{label}</title><style>{CSS}</style>{defs}<g clip-path="url(#all)">{"".join(out)}</g></svg>\n'

if __name__ == "__main__":
    goals = json.loads((HERE / "goals.json").read_text(encoding="utf-8"))["goals"]
    for name, c in (("day", DAY), ("night", NIGHT)):
        (HERE / "assets" / f"tower-{name}.svg").write_text(draw(c, c is NIGHT, goals), encoding="utf-8")
