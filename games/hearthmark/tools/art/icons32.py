"""32 x 32 item icons (Dec 17 redraw, replaces the 16 x 16 ones in icons.py),
plus the tools as held in the hand (held_<tool>, drawn at map scale).

Every icon is built from a few shaded shapes lit from the top left:
    sphere()   round things (potatoes, pumpkins, wool, cheese wheels)
    cyl()      bottles, jars, bowls seen from the side
    box()      bars, blocks, books
    fillpoly() any flat shape, shaded along a direction
then outlined with selout() (a darker copy of the colour it touches).
Colours are ramps from pal.py: index 0 darkest, 2 base, 4 lightest.

To change one icon, edit its function below and run tools/art/make_art.py.
"""
import math, random
from pal import *

S = 32
L = (-0.55, -0.75, 0.6)       # light direction (x, y, toward the viewer)
_n = math.sqrt(sum(v * v for v in L))
L = tuple(v / _n for v in L)
SHINE = (255, 250, 236, 255)

def R(c, dark=2, light=2):
    return ramp(c, dark, light)

def shade_idx(d, cuts=(-0.15, 0.25, 0.6, 0.86)):
    i = 0
    for c in cuts:
        if d > c:
            i += 1
    return i

# ---------------------------------------------------------------- shapes

def sphere(im, cx, cy, rx, ry, c, shine=True, cuts=(-0.15, 0.25, 0.6, 0.86), mask=None):
    r = R(c)
    pts = []
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x + 0.5 - cx) / rx
            ny = (y + 0.5 - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 > 1.0 or (mask and not mask(x, y)):
                continue
            nz = math.sqrt(max(0.0, 1 - d2))
            d = nx * L[0] + ny * L[1] + nz * L[2]
            put(im, x, y, r[shade_idx(d, cuts)])
            pts.append((d, x, y))
    if shine and pts:
        pts.sort(reverse=True)
        for _, x, y in pts[:max(1, int(rx * ry / 14))]:
            put(im, x, y, mix(r[4], SHINE, 0.6))
    return r

def cyl(im, x0, x1, y0, y1, c, shine=True):
    """A vertical cylinder from x0 to x1 (inclusive), rows y0..y1."""
    r = R(c)
    w = x1 - x0 + 1
    for x in range(x0, x1 + 1):
        nx = (x + 0.5 - x0) / w * 2 - 1
        d = nx * L[0] + math.sqrt(max(0, 1 - nx * nx)) * L[2]
        for y in range(y0, y1 + 1):
            put(im, x, y, r[shade_idx(d, (-0.2, 0.2, 0.55, 0.9))])
    if shine:
        sx = x0 + max(1, w // 4)
        for y in range(y0 + 1, y1):
            put(im, sx, y, mix(r[4], SHINE, 0.5))
    return r

def box(im, x, y, w, h, c, top=0):
    """A block: front face (base), a lighter top band of height `top`, dark right and bottom edge."""
    r = R(c)
    rect(im, x, y, w, h, r[2])
    if top:
        rect(im, x, y, w, top, r[3])
        rect(im, x, y, w, 1, r[4])
    rect(im, x + w - 1, y, 1, h, r[1])
    rect(im, x, y + h - 1, w, 1, r[1])
    rect(im, x, y + top, 1, h - top, r[3])
    return r

def fillpoly(im, pts, c, dirv=(0.4, 0.9), shades=(1, 2, 3)):
    """Fills a polygon, shading it in bands along dirv (lighter at the start)."""
    r = R(c)
    tmp = new(S, S)
    poly(tmp, pts, (255, 0, 0, 255))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    proj = [x * dirv[0] + y * dirv[1] for x, y in pts]
    lo, hi = min(proj), max(proj)
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            if opaque(tmp, x, y):
                t = ((x * dirv[0] + y * dirv[1]) - lo) / max(0.01, hi - lo)
                k = shades[min(len(shades) - 1, int((1 - t) * len(shades)))]
                put(im, x, y, r[k])
    return r

def thick_line(im, x0, y0, x1, y1, c, w=2):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n):
        t = i / max(n - 1, 1)
        x = round(x0 + (x1 - x0) * t); y = round(y0 + (y1 - y0) * t)
        for k in range(w):
            put(im, x + k, y, c)

def handle(im, x0, y0, x1, y1, c="8a5636", w=2):
    """A wooden handle: a light top edge, base, and a dark underside."""
    r = R(c)
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n):
        t = i / max(n - 1, 1)
        x = round(x0 + (x1 - x0) * t); y = round(y0 + (y1 - y0) * t)
        put(im, x, y, r[3])
        put(im, x + 1, y, r[2])
        if w > 2:
            put(im, x + 2, y, r[1])
        put(im, x + 1, y + 1, r[1])
        if i % 5 == 2:
            put(im, x + 1, y, r[1])   # grain

def speckle(im, region, c, n, seed, size=1):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    for _ in range(n):
        x = rnd.randint(x0, x1); y = rnd.randint(y0, y1)
        if opaque(im, x, y):
            for dx in range(size):
                for dy in range(size):
                    if opaque(im, x + dx, y + dy):
                        put(im, x + dx, y + dy, c)

def shine_px(im, pts):
    for x, y in pts:
        put(im, x, y, SHINE)

def done(im):
    return selout(im, 3)

def mask_of(im):
    return lambda x, y: opaque(im, x, y)

# ---------------------------------------------------------------- tools

IRON = "8e93a6"
STEEL = "a6b4c8"
WOOD = "8a5636"
BRASS = "c89a3c"

def hoe():
    im = new(S, S)
    handle(im, 6, 27, 22, 7, WOOD)
    r = R(IRON)
    # socket and blade, bent forward
    rect(im, 21, 5, 4, 4, r[1]); rect(im, 21, 5, 3, 1, r[3])
    fillpoly(im, [(24, 4), (29, 6), (29, 14), (26, 15), (25, 8)], IRON, (-0.6, 0.8))
    line(im, 28, 7, 28, 13, r[4])
    line(im, 26, 15, 29, 14, r[0])
    return done(im)

def can():
    im = new(S, S)
    c = "5f8f6a"   # painted green tin
    r = cyl(im, 8, 21, 12, 25, c)
    # rim and base bands
    rect(im, 8, 11, 14, 2, R(BRASS)[3]); rect(im, 8, 12, 14, 1, R(BRASS)[1])
    rect(im, 8, 25, 14, 2, R(BRASS)[1])
    # spout
    for i in range(9):
        thick_line(im, 21 + i, 21 - i, 21 + i, 22 - i, r[2 if i < 6 else 3], 1)
        put(im, 21 + i, 23 - i, r[1])
    rect(im, 28, 10, 3, 3, R(BRASS)[2]); put(im, 28, 10, R(BRASS)[4])
    # handle arc over the top
    rb = R("4a4e58")
    for a in range(0, 181, 12):
        x = 14.5 + math.cos(math.radians(a)) * 7
        y = 11 - math.sin(math.radians(a)) * 7
        put(im, round(x), round(y), rb[3 if a > 90 else 2])
        put(im, round(x), round(y) + 1, rb[1])
    # a drop of water
    put(im, 30, 15, (120, 190, 240, 255)); put(im, 30, 16, (80, 150, 220, 255))
    return done(im)

def pickaxe():
    im = new(S, S)
    handle(im, 7, 28, 19, 9, WOOD)
    r = R(IRON)
    # curved double head
    pts = []
    for i in range(-11, 12):
        x = 19 + i
        y = 9 - int(round(4.5 * (1 - (i / 11.0) ** 2))) + (abs(i) // 6)
        pts.append((x, y))
    for k, (x, y) in enumerate(pts):
        t = abs(k - 11) / 11.0
        th = 3 if t < 0.6 else 2
        for j in range(th):
            put(im, x, y + j, r[3] if j == 0 else (r[2] if j == 1 else r[1]))
    put(im, pts[0][0], pts[0][1] + 2, r[0]); put(im, pts[-1][0], pts[-1][1] + 2, r[0])
    rect(im, 18, 7, 4, 5, r[1]); rect(im, 18, 7, 3, 1, r[4])
    return done(im)

def sword():
    im = new(S, S)
    r = R(STEEL)
    # blade from the hilt (bottom left) to the tip (top right)
    for i in range(18):
        x, y = 9 + i, 22 - i
        put(im, x, y, r[4]); put(im, x + 1, y, r[3]); put(im, x + 1, y + 1, r[2]); put(im, x + 2, y + 1, r[1])
    put(im, 27, 4, r[4]); put(im, 28, 3, r[3])
    line(im, 11, 21, 25, 7, r[2])          # fuller
    # crossguard, grip, pommel
    rb = R(BRASS)
    thick_line(im, 5, 19, 12, 26, rb[2], 2); put(im, 5, 19, rb[4]); put(im, 6, 20, rb[3])
    handle(im, 4, 28, 7, 24, "5a3424")
    sphere(im, 3.5, 28.5, 2, 2, BRASS, shine=False)
    return done(im)

# ---------------------------------------------------------------- seeds (paper packets)

def packet(pic, paper="e8d8b0", band="b4553a"):
    im = new(S, S)
    r = R(paper)
    rect(im, 7, 4, 18, 25, r[3])
    rect(im, 24, 5, 1, 24, r[1]); rect(im, 7, 28, 18, 1, r[1])
    rect(im, 7, 4, 1, 24, r[4])
    # folded top with a little tear line
    rect(im, 7, 4, 18, 3, R(band)[2]); rect(im, 7, 6, 18, 1, R(band)[1])
    for x in range(8, 24, 2):
        put(im, x, 4, R(band)[3])
    # picture window
    rect(im, 9, 9, 14, 13, (250, 244, 226, 255))
    pic(im)
    # writing lines
    rect(im, 10, 24, 12, 1, r[1]); rect(im, 10, 26, 8, 1, r[1])
    return done(im)

def _wheat_pic(im):
    g = R("d8b048")
    line(im, 16, 21, 16, 12, R("8a9a40")[2])
    for i in range(4):
        y = 11 + i * 2
        put(im, 14, y, g[3]); put(im, 15, y + 1, g[2]); put(im, 17, y, g[3]); put(im, 18, y + 1, g[2])
    put(im, 16, 10, g[4]); put(im, 16, 9, g[3])

def _cotton_pic(im):
    line(im, 16, 21, 16, 16, R("5a7a3a")[2])
    sphere(im, 16, 14, 4.5, 3.8, "f4f0e8", shine=False)
    put(im, 13, 17, R("7a5030")[2]); put(im, 19, 17, R("7a5030")[2])

def _potato_pic(im):
    sphere(im, 16, 16, 5, 4, "b08048", shine=False)
    put(im, 14, 15, R("b08048")[0]); put(im, 18, 17, R("b08048")[0])
    line(im, 16, 12, 18, 10, R("5a8a3a")[2]); put(im, 19, 10, R("5a8a3a")[3])

def _corn_pic(im):
    sphere(im, 16, 15, 2.8, 5, "f0c840", shine=False)
    for y in range(11, 20, 2):
        put(im, 15, y, R("f0c840")[1])
    fillpoly(im, [(12, 20), (16, 13), (15, 21)], "6a9a40", (1, 0))
    fillpoly(im, [(20, 20), (16, 13), (17, 21)], "6a9a40", (-1, 0))

def _pumpkin_pic(im):
    sphere(im, 16, 16, 5.5, 4.2, "e07a28", shine=False)
    line(im, 16, 13, 16, 19, R("e07a28")[1])
    rect(im, 16, 10, 1, 2, R("5a7a30")[2])

def wheat_seeds(): return packet(_wheat_pic, band="b8862e")
def cotton_seeds(): return packet(_cotton_pic, band="6a7ab0")
def potato_seeds(): return packet(_potato_pic, band="8a5a34")
def corn_seeds(): return packet(_corn_pic, band="5a8a3a")
def pumpkin_seeds(): return packet(_pumpkin_pic, band="c8602a")

# ---------------------------------------------------------------- crops and raw goods

def wheat():
    im = new(S, S)
    stalk = R("c8a24a")
    # stalks fan out above and below the tie
    tops = [(7, 9), (11, 6), (16, 5), (21, 6), (25, 9)]
    for i, (tx, ty) in enumerate(tops):
        bx = 12 + i * 2
        line(im, bx, 29, 16, 20, stalk[1 + i % 2])
        line(im, 16, 20, tx, ty + 6, stalk[2 + i % 2])
    g = R("e6bc52")
    for i, (tx, ty) in enumerate(tops):
        # an ear of grain: a narrow shaded ellipse with kernels
        ang = math.atan2(ty + 6 - 20, tx - 16)
        for k in range(7):
            cx = tx + math.cos(ang) * (k - 3) * 0.9
            cy = ty + 3 + math.sin(ang) * (k - 3) * 0.9 - k * 0.3
            put(im, round(cx) - 1, round(cy), g[3]); put(im, round(cx) + 1, round(cy), g[1])
            put(im, round(cx), round(cy), g[4] if k % 2 else g[2])
        line(im, tx, ty, tx + (1 if tx > 16 else -1), ty - 3, g[4])   # whiskers
    tw = R("a0704a")
    rect(im, 13, 19, 7, 3, tw[2]); rect(im, 13, 19, 7, 1, tw[3]); put(im, 19, 21, tw[1])
    return done(im)

def cotton():
    im = new(S, S)
    br = R("7a5030")
    fillpoly(im, [(9, 22), (16, 16), (23, 22), (16, 28)], "7a5030", (0, 1))
    for cx, cy, rr in ((11, 15, 6), (21, 15, 6), (16, 11, 6.5), (16, 19, 5.5)):
        sphere(im, cx, cy, rr, rr * 0.9, "eeeae2", shine=False, cuts=(-0.4, 0.0, 0.45, 0.8))
    put(im, 16, 5, SHINE); put(im, 12, 10, SHINE)
    return done(im)

def potato():
    im = new(S, S)
    blob = new(S, S)
    sphere(blob, 15, 17, 11, 8.5, "b08048", shine=False)
    sphere(blob, 20, 14, 7, 6, "b08048", shine=False)
    im.alpha_composite(blob)
    r = R("b08048")
    sphere(im, 16, 17, 11, 8.5, "b08048", shine=False, mask=mask_of(blob))
    for x, y in ((10, 15), (17, 21), (21, 12), (13, 19)):
        put(im, x, y, r[0]); put(im, x + 1, y, r[1])
    speckle(im, (6, 9, 27, 26), r[1], 14, 3)
    shine_px(im, [(10, 12), (11, 11)])
    return done(im)

def milk():
    im = new(S, S)
    glass = R("cfe0e8")
    cyl(im, 10, 21, 11, 27, "f6f4ee")
    # shoulders and neck
    fillpoly(im, [(10, 11), (13, 7), (19, 7), (22, 11)], "f6f4ee", (1, 0))
    rect(im, 13, 4, 6, 3, R("3a6ab0")[2]); rect(im, 13, 4, 6, 1, R("3a6ab0")[3])   # blue cap
    # glass edge and label
    rect(im, 10, 11, 1, 17, glass[1]); rect(im, 21, 11, 1, 17, glass[0])
    rect(im, 11, 17, 10, 5, R("3a6ab0")[2]); rect(im, 11, 17, 10, 1, R("3a6ab0")[3])
    rect(im, 14, 19, 4, 1, (250, 250, 250, 255))
    shine_px(im, [(12, 12), (12, 13), (12, 14), (12, 24)])
    return done(im)

def wool():
    im = new(S, S)
    base = new(S, S)
    for cx, cy, rr in ((10, 17, 7), (22, 17, 7), (16, 12, 7.5), (16, 21, 7)):
        sphere(base, cx, cy, rr, rr * 0.85, "ece4d4", shine=False)
    im.alpha_composite(base)
    r = R("ece4d4")
    # curls
    for x, y in ((9, 14), (14, 9), (20, 11), (24, 17), (12, 20), (18, 22), (16, 15)):
        put(im, x, y, r[1]); put(im, x + 1, y + 1, r[1]); put(im, x + 1, y, r[3])
    return done(im)

def rawhide():
    im = new(S, S)
    pts = [(5, 10), (10, 6), (16, 8), (22, 5), (27, 10), (25, 16), (28, 23), (21, 26), (16, 24), (10, 27), (4, 22), (7, 16)]
    fillpoly(im, pts, "c49a6c", (0.5, 0.8))
    r = R("c49a6c")
    speckle(im, (6, 8, 26, 25), r[1], 18, 7)
    speckle(im, (6, 8, 26, 25), r[3], 10, 8)
    # lacing holes along the edge
    for x, y in ((8, 9), (24, 8), (26, 22), (6, 21)):
        put(im, x, y, r[0])
    return done(im)

def leather():
    im = new(S, S)
    r = R("8a4e2c")
    # a rolled hide: a long cylinder lying down with a spiral end
    for y in range(11, 23):
        ny = (y + 0.5 - 17) / 6
        d = ny * L[1] + math.sqrt(max(0, 1 - ny * ny)) * L[2]
        for x in range(5, 24):
            put(im, x, y, r[shade_idx(d, (-0.2, 0.2, 0.55, 0.9))])
    sphere(im, 24, 17, 4, 6, "a86a40", shine=False)
    for a in range(0, 540, 30):
        rr = 0.5 + a / 540 * 3.2
        put(im, round(24 + math.cos(math.radians(a)) * rr * 0.65), round(17 + math.sin(math.radians(a)) * rr), r[0])
    # strap
    rect(im, 12, 10, 3, 14, R("4a3020")[2]); rect(im, 12, 10, 1, 14, R("4a3020")[3])
    rect(im, 12, 16, 3, 2, R(BRASS)[3])
    return done(im)

def iron_ore():
    im = new(S, S)
    sphere(im, 16, 18, 11, 9, "7a7470", shine=False)
    sphere(im, 10, 15, 5, 4, "8a847e", shine=False)
    r = R("7a7470")
    rus = R("c06a34")
    for x, y in ((12, 14), (18, 12), (20, 19), (14, 21), (23, 16), (9, 18)):
        put(im, x, y, rus[3]); put(im, x + 1, y, rus[2]); put(im, x, y + 1, rus[1])
    # facets
    line(im, 8, 21, 16, 24, r[1]); line(im, 16, 24, 25, 20, r[1]); line(im, 13, 11, 20, 10, r[3])
    return done(im)

def coal():
    im = new(S, S)
    for cx, cy, rx, ry in ((11, 19, 7, 6), (21, 20, 7, 5.5), (16, 13, 6, 5)):
        sphere(im, cx, cy, rx, ry, "34303a", cuts=(-0.1, 0.35, 0.7, 0.93))
    r = R("34303a")
    for x, y in ((9, 16), (19, 17), (15, 10)):
        put(im, x, y, (150, 160, 190, 255))
    line(im, 6, 21, 12, 24, r[0])
    return done(im)

def ingot(c):
    im = new(S, S)
    r = R(c)
    # a trapezoid bar in 3/4 view: top face, front face, end face
    fillpoly(im, [(6, 14), (11, 10), (27, 10), (22, 14)], c, (0, 1), (4, 3))
    fillpoly(im, [(6, 14), (22, 14), (22, 22), (5, 22)], c, (1, 0), (2, 2, 1))
    fillpoly(im, [(22, 14), (27, 10), (27, 18), (22, 22)], c, (0, 1), (1, 0))
    line(im, 11, 11, 25, 11, r[4])
    line(im, 7, 15, 20, 15, r[3])
    shine_px(im, [(13, 11), (14, 11)])
    # a stamped mark
    rect(im, 12, 17, 4, 2, r[1])
    return done(im)

def iron_bar(): return ingot("8e8a90")
def steel_bar(): return ingot("9ab0cc")

def needles():
    im = new(S, S)
    # a red pincushion with needles and a thread
    sphere(im, 16, 20, 10, 6.5, "b83a3a")
    r = R("b83a3a")
    line(im, 16, 14, 16, 26, r[1]); line(im, 7, 20, 25, 20, r[1])
    rect(im, 7, 24, 18, 3, R("8a6a40")[2]); rect(im, 7, 24, 18, 1, R("8a6a40")[3])
    st = R(STEEL)
    for x0, y0, x1, y1 in ((11, 17, 8, 5), (16, 15, 17, 3), (21, 17, 25, 6)):
        line(im, x0, y0, x1, y1, st[3])
        put(im, x1, y1, st[4])
    rect(im, 16, 3, 2, 2, R("d8b048")[3])   # a pin head
    return done(im)

def horseshoes():
    im = new(S, S)
    r = R("7e828e")
    for a in range(-20, 201, 4):
        for rr in (8, 9, 10, 11):
            x = 16 + math.cos(math.radians(a)) * rr
            y = 15 - math.sin(math.radians(a)) * rr * 1.05
            k = 3 if rr == 8 else (2 if rr < 11 else 1)
            if a > 100:
                k = max(0, k - 1)
            put(im, round(x), round(y), r[k])
    for a in (20, 60, 120, 160):
        put(im, round(16 + math.cos(math.radians(a)) * 9.5), round(15 - math.sin(math.radians(a)) * 10), r[0])
    rect(im, 4, 18, 4, 3, r[2]); rect(im, 25, 18, 4, 3, r[1])
    return done(im)

def cookpot():
    im = new(S, S)
    r = R("4a4650")
    for y in range(13, 26):
        ny = (y - 13) / 13
        half = 11 - int(ny * ny * 3)
        for x in range(16 - half, 16 + half):
            nx = (x + 0.5 - 16) / half
            d = nx * L[0] + math.sqrt(max(0, 1 - nx * nx)) * L[2] - ny * 0.2
            put(im, x, y, r[shade_idx(d, (-0.2, 0.2, 0.5, 0.85))])
    rect(im, 4, 11, 24, 3, r[3]); rect(im, 4, 11, 24, 1, r[4]); rect(im, 4, 13, 24, 1, r[1])
    rect(im, 2, 13, 3, 2, r[2]); rect(im, 27, 13, 3, 2, r[1])          # handles
    rect(im, 8, 26, 3, 2, r[0]); rect(im, 21, 26, 3, 2, r[0])          # feet
    shine_px(im, [(9, 16), (9, 17), (10, 18)])
    return done(im)

def corn():
    im = new(S, S)
    # cob on a diagonal with husks peeled back
    k = R("f0c840")
    for i in range(16):
        cx, cy = 10 + i * 0.8, 24 - i * 1.1
        for j in range(-3, 4):
            x, y = round(cx + j * 0.8), round(cy + j * 0.55)
            t = (j + 3) / 6
            put(im, x, y, k[4 if (i + j) % 2 == 0 and t < 0.5 else (3 if t < 0.5 else (2 if t < 0.8 else 1))])
    fillpoly(im, [(4, 28), (9, 18), (14, 22), (12, 30)], "6a9a40", (1, -1))
    fillpoly(im, [(10, 31), (17, 20), (19, 26)], "7aaa48", (0, -1))
    line(im, 22, 7, 26, 2, R("c09048")[3]); line(im, 23, 8, 28, 4, R("c09048")[2])  # silk
    return done(im)

def pumpkin():
    im = new(S, S)
    c = "e07a28"
    sphere(im, 16, 19, 12, 9, c)
    r = R(c)
    for x in (10, 16, 22):
        for y in range(11, 28):
            if opaque(im, x, y):
                put(im, x, y, r[1])
    rect(im, 15, 6, 3, 5, R("6a5a30")[2]); rect(im, 15, 6, 1, 5, R("6a5a30")[3])
    fillpoly(im, [(18, 8), (25, 5), (24, 10)], "5a8a3a", (0, 1))
    return done(im)

def flour():
    im = new(S, S)
    c = "e8e0cc"
    fillpoly(im, [(8, 10), (24, 10), (27, 28), (5, 28)], c, (1, 0.3), (3, 2, 2, 1))
    r = R(c)
    # tied neck with a flared top
    fillpoly(im, [(10, 4), (22, 4), (20, 10), (12, 10)], c, (1, 0))
    rect(im, 11, 9, 10, 2, R("a0704a")[2])
    # a printed wheat mark
    g = R("c8a24a")
    line(im, 16, 24, 16, 15, g[2])
    for i in range(3):
        put(im, 15, 16 + i * 2, g[3]); put(im, 17, 16 + i * 2, g[3])
    speckle(im, (6, 22, 26, 28), (255, 255, 255, 255), 6, 11)
    return done(im)

def butter():
    im = new(S, S)
    plate = R("e8eef2")
    for y in range(20, 27):
        for x in range(3, 30):
            nx = (x - 16) / 13; ny = (y - 23.5) / 3.5
            if nx * nx + ny * ny <= 1:
                put(im, x, y, plate[3] if ny < 0 else plate[2])
    c = "f2d86a"
    fillpoly(im, [(8, 13), (13, 9), (26, 9), (21, 13)], c, (0, 1), (4, 3))
    fillpoly(im, [(8, 13), (21, 13), (21, 22), (8, 22)], c, (1, 0), (2,))
    fillpoly(im, [(21, 13), (26, 9), (26, 18), (21, 22)], c, (0, 1), (1,))
    shine_px(im, [(14, 10), (15, 10)])
    return done(im)

def folded(c, c2=None, stripes=False):
    """A stack of folded fabric."""
    im = new(S, S)
    r = R(c)
    for k, y in enumerate((19, 13, 7)):
        fillpoly(im, [(5, y + 2), (9, y), (27, y), (27, y + 7), (5, y + 9)], c, (0, 1), (3, 2, 2, 1))
        rect(im, 5, y + 8, 22, 1, r[0])
        line(im, 9, y, 27, y, r[4])
        if c2:
            for x in range(6, 27, 4 if stripes else 6):
                line(im, x, y + 2, x, y + 7, R(c2)[2])
            if not stripes:
                line(im, 6, y + 5, 26, y + 5, R(c2)[1])
    rect(im, 26, 7, 2, 21, r[1])
    return done(im)

def cloth(): return folded("e6dcc4")
def wool_cloth(): return folded("6a7a9a", "b84a3a")

def hollow_dust():
    im = new(S, S)
    glass = R("d0d8e8")
    cyl(im, 10, 21, 11, 27, "9a5ac8", shine=False)
    r = R("9a5ac8")
    for y in range(11, 15):
        rect(im, 10, y, 12, 1, glass[3] if y > 11 else glass[2])   # empty top of the vial
    rect(im, 12, 6, 8, 5, R("8a6a40")[2]); rect(im, 12, 6, 8, 1, R("8a6a40")[3])   # cork
    rect(im, 10, 11, 1, 17, glass[1]); rect(im, 21, 11, 1, 17, glass[0])
    speckle(im, (11, 16, 20, 26), (230, 200, 255, 255), 8, 5)
    shine_px(im, [(12, 13), (12, 18), (12, 19)])
    return done(im)

def old_coin():
    im = new(S, S)
    sphere(im, 16, 16, 11, 11, "c8a040", shine=False, cuts=(-0.1, 0.3, 0.6, 0.85))
    r = R("c8a040")
    for a in range(0, 360, 6):
        put(im, round(16 + math.cos(math.radians(a)) * 9), round(16 + math.sin(math.radians(a)) * 9), r[1])
    # a worn lantern stamp
    rect(im, 14, 11, 4, 9, r[1]); rect(im, 15, 12, 2, 5, r[4]); rect(im, 13, 20, 6, 1, r[1]); rect(im, 15, 9, 2, 2, r[1])
    shine_px(im, [(9, 10), (10, 9)])
    return done(im)

def wedge():
    im = new(S, S)
    fillpoly(im, [(6, 8), (26, 13), (26, 19), (6, 24)], "8a8c9a", (0, 1), (3, 2, 1))
    r = R("8a8c9a")
    line(im, 6, 8, 26, 13, r[4])
    rect(im, 4, 8, 3, 17, r[1]); rect(im, 4, 8, 1, 17, r[3])   # struck head, mushroomed
    line(im, 26, 13, 26, 19, r[0])
    put(im, 10, 13, r[1]); put(im, 15, 16, r[1])
    return done(im)

def lantern(body="4a4650", glow="ffd060", big=False):
    im = new(S, S)
    r = R(body)
    # handle ring
    for a in range(0, 181, 15):
        put(im, round(16 + math.cos(math.radians(a)) * 4), round(6 - math.sin(math.radians(a)) * 3), r[3])
    rect(im, 11, 6, 10, 3, r[2]); rect(im, 11, 6, 10, 1, r[4])     # cap
    g = R(glow)
    for y in range(9, 24):
        for x in range(10, 22):
            d = abs(x - 15.5) / 6 + abs(y - 16) / 9
            put(im, x, y, g[4] if d < 0.45 else (g[3] if d < 0.8 else g[2]))
    for x in (10, 15, 16, 21):
        rect(im, x, 9, 1, 15, r[1])
    rect(im, 9, 24, 14, 3, r[2]); rect(im, 9, 24, 14, 1, r[3]); rect(im, 9, 26, 14, 1, r[0])   # base
    rect(im, 14, 14, 4, 5, (255, 250, 220, 255))                     # flame core
    put(im, 15, 12, g[4]); put(im, 16, 13, g[4])
    return done(im)

def flare(): return lantern("8a3a2a", "ff9a40")
def steel_lantern(): return lantern("7a8ca8", "ffe08a")

def steel_knife():
    im = new(S, S)
    r = R(STEEL)
    fillpoly(im, [(13, 19), (27, 5), (29, 6), (18, 20)], STEEL, (1, 1), (4, 3, 2))
    line(im, 14, 19, 27, 6, r[4])
    rect(im, 11, 19, 3, 3, R(BRASS)[2])
    handle(im, 4, 28, 11, 21, "3a2a20", 3)
    for x, y in ((6, 26), (9, 23)):
        put(im, x, y, R(BRASS)[3])     # rivets
    return done(im)

# ---------------------------------------------------------------- clothes

def shirt(c="f0ece0", c2=None):
    im = new(S, S)
    r = R(c)
    pts = [(9, 5), (13, 4), (16, 7), (19, 4), (23, 5), (30, 11), (26, 15), (24, 13), (24, 28), (8, 28), (8, 13), (6, 15), (2, 11)]
    fillpoly(im, pts, c, (0.6, 1), (3, 2, 2, 1))
    # collar, placket and buttons
    fillpoly(im, [(13, 4), (16, 9), (19, 4), (17, 6), (16, 7), (15, 6)], c, (0, 1), (4,))
    line(im, 16, 9, 16, 27, r[1])
    for y in (12, 17, 22):
        put(im, 17, y, R("8a6a50")[2])
    line(im, 8, 14, 8, 27, r[3]); line(im, 24, 14, 24, 27, r[0])
    line(im, 10, 6, 6, 10, r[3])
    return done(im)

def gloves():
    im = new(S, S)
    c = "b07a4a"
    r = R(c)
    g = new(S, S)
    # palm and cuff
    sphere(g, 15, 17, 8, 7, c, shine=False)
    rect(g, 9, 22, 12, 7, r[2]); rect(g, 9, 22, 12, 1, r[3])
    # four fingers with rounded tips
    for i, h in enumerate((8, 10, 9, 7)):
        x = 8 + i * 4
        sphere(g, x + 1.5, 12 - h * 0.5, 1.9, h * 0.6, c, shine=False)
    # thumb out to the side
    sphere(g, 23, 17, 2.4, 4, c, shine=False)
    im.alpha_composite(g)
    for i in range(3):
        line(im, 11 + i * 4, 8, 11 + i * 4, 13, r[0])      # gaps between fingers
    rect(im, 9, 23, 12, 2, R("6a4428")[2]); rect(im, 9, 27, 12, 2, R("6a4428")[1])   # cuff bands
    line(im, 12, 16, 18, 16, r[1])                        # stitching
    return done(im)

def hat():
    im = new(S, S)
    c = "8a5a30"
    r = R(c)
    for y in range(18, 25):
        for x in range(1, 31):
            nx = (x - 15.5) / 14.5; ny = (y - 21.5) / 3.5
            if nx * nx + ny * ny <= 1:
                put(im, x, y, r[3] if ny < -0.2 else (r[2] if ny < 0.5 else r[1]))
    sphere(im, 16, 15, 8, 7, c, shine=False, mask=lambda x, y: y <= 20)
    rect(im, 8, 17, 16, 3, R("3a2a20")[2]); rect(im, 8, 17, 16, 1, R("3a2a20")[3])   # band
    put(im, 10, 18, R(BRASS)[4])
    line(im, 16, 9, 16, 14, r[1])
    return done(im)

def boots():
    im = new(S, S)
    c = "6a3e22"
    r = R(c)
    for ox in (0, 10):
        b = new(S, S)
        fillpoly(b, [(5 + ox, 5), (13 + ox, 5), (13 + ox, 20), (18 + ox, 22), (18 + ox, 27), (5 + ox, 27)], c, (1, 0.3), (3, 2, 1))
        rect(b, 5 + ox, 26, 14, 2, R("2a2024")[2])     # sole
        rect(b, 5 + ox, 5, 8, 2, r[4])                  # turned top
        for y in (9, 12, 15):
            put(b, 11 + ox, y, R(BRASS)[3])
        im.alpha_composite(b)
    return done(im)

def coat(c="6a5a8a"):
    im = new(S, S)
    r = R(c)
    pts = [(9, 4), (14, 3), (16, 6), (18, 3), (23, 4), (29, 10), (27, 27), (23, 27), (23, 30), (9, 30), (9, 27), (5, 27), (3, 10)]
    fillpoly(im, pts, c, (0.6, 1), (3, 2, 2, 1))
    fillpoly(im, [(14, 3), (16, 13), (18, 3), (21, 6), (16, 16), (11, 6)], c, (0, 1), (4, 3))   # lapels
    line(im, 16, 14, 16, 29, r[0])
    for y in (17, 21, 25):
        put(im, 14, y, R(BRASS)[3]); put(im, 18, y, R(BRASS)[3])
    rect(im, 10, 22, 4, 1, r[1]); rect(im, 19, 22, 4, 1, r[1])   # pockets
    return done(im)

def tailored_coat(): return coat("3a3a5a")

def fine_dress():
    im = new(S, S)
    c = "b84a6a"
    r = R(c)
    fillpoly(im, [(12, 4), (20, 4), (21, 13), (11, 13)], c, (1, 0), (3, 2))       # bodice
    fillpoly(im, [(11, 13), (21, 13), (29, 29), (3, 29)], c, (1, 0.2), (3, 2, 2, 1))   # skirt
    for x in (8, 13, 19, 24):
        line(im, 16, 14, x, 29, r[1])
    rect(im, 11, 13, 10, 2, R("f0e0c8")[3])      # sash
    put(im, 16, 13, R(BRASS)[4])
    line(im, 12, 4, 10, 8, r[3]); line(im, 20, 4, 22, 8, r[1])   # straps
    rect(im, 3, 28, 26, 1, R("f0e0c8")[2])        # lace hem
    return done(im)

# ---------------------------------------------------------------- food

def bowl(soup, garnish=None):
    im = new(S, S)
    b = R("c8b8a0")
    # soup surface (ellipse) and bowl body
    for y in range(12, 28):
        for x in range(2, 30):
            nx = (x + 0.5 - 16) / 13.5
            if y < 17:
                ny = (y + 0.5 - 15) / 3
                if nx * nx + ny * ny <= 1:
                    put(im, x, y, R(soup)[3] if ny < 0 else R(soup)[2])
            else:
                ny = (y - 15) / 12
                if nx * nx + ny * ny <= 1:
                    d = nx * L[0] + math.sqrt(max(0, 1 - nx * nx)) * 0.8
                    put(im, x, y, b[shade_idx(d, (-0.2, 0.15, 0.45, 0.8))])
    rect(im, 3, 16, 26, 1, b[4])
    rect(im, 11, 27, 10, 2, b[1])
    if garnish:
        garnish(im)
    # steam
    for x, y in ((12, 9), (13, 7), (12, 5), (19, 8), (20, 6), (19, 4)):
        put(im, x, y, (255, 255, 255, 140))
    return done(im)

def porridge():
    return bowl("eee2c8", lambda im: [put(im, x, y, R("8a5030")[2]) for x, y in ((12, 14), (17, 15), (20, 14))])

def stew():
    def g(im):
        for x, y, c in ((10, 14, "e07a28"), (15, 15, "b08048"), (19, 14, "e07a28"), (22, 15, "6a9a40"), (13, 13, "8a4e2c")):
            put(im, x, y, R(c)[3]); put(im, x + 1, y, R(c)[2])
    return bowl("8a4a2a", g)

def pumpkin_soup():
    def g(im):
        for a in range(0, 360, 30):
            put(im, round(16 + math.cos(math.radians(a)) * 4), round(15 + math.sin(math.radians(a)) * 1.2), (250, 240, 220, 255))
        put(im, 16, 14, R("5a8a3a")[3]); put(im, 17, 14, R("5a8a3a")[2])
    return bowl("e8862a", g)

def bread():
    im = new(S, S)
    c = "c8843a"
    sphere(im, 16, 18, 13, 8, c, cuts=(-0.3, 0.1, 0.5, 0.85))
    r = R(c)
    for x0 in (9, 15, 21):
        line(im, x0, 14, x0 + 3, 20, R("f0d8a0")[3]); line(im, x0 + 1, 14, x0 + 4, 20, R("f0d8a0")[2])
    speckle(im, (5, 12, 27, 24), R("f0e8d8")[4], 8, 4)    # flour dust
    return done(im)

def cornbread():
    im = new(S, S)
    c = "e8b848"
    fillpoly(im, [(5, 13), (11, 8), (27, 8), (21, 13)], c, (0, 1), (4, 3))
    fillpoly(im, [(5, 13), (21, 13), (21, 23), (5, 23)], "c88a30", (1, 0), (2,))
    fillpoly(im, [(21, 13), (27, 8), (27, 18), (21, 23)], "c88a30", (0, 1), (1,))
    speckle(im, (6, 9, 26, 12), R(c)[2], 10, 9)
    speckle(im, (6, 14, 20, 22), R("c88a30")[3], 12, 10)
    rect(im, 12, 7, 6, 2, R("f2d86a")[4]); rect(im, 12, 8, 6, 1, R("f2d86a")[2])   # a pat of butter
    return done(im)

def cheese(aged=False):
    im = new(S, S)
    c = "f0c850" if not aged else "e0a838"
    r = R(c)
    if aged:
        # a wheel with a wedge cut out
        for y in range(10, 26):
            for x in range(3, 30):
                nx = (x + 0.5 - 16) / 13
                top = 10 + 5 * math.sqrt(max(0, 1 - nx * nx)) * 0
                ny_top = (y + 0.5 - 13) / 4
                if abs(nx) <= 1 and (y >= 13 or nx * nx + ny_top * ny_top <= 1):
                    if y < 13 or (nx * nx + ny_top * ny_top <= 1 and y < 17):
                        put(im, x, y, r[3])
                    elif y < 26 - int(4 * nx * nx) + 4 * 0:
                        put(im, x, y, R("b87a2a")[2 if nx < 0.3 else 1])
        fillpoly(im, [(16, 13), (28, 11), (28, 22), (16, 25)], c, (0, 1), (3, 2))   # the cut face
        for x, y in ((19, 16), (23, 19), (25, 14)):
            put(im, x, y, r[1])
        line(im, 3, 17, 16, 17, R("b87a2a")[3])
    else:
        fillpoly(im, [(4, 20), (26, 9), (28, 13), (28, 25), (4, 25)], c, (0.3, 1), (3, 2))
        fillpoly(im, [(4, 20), (26, 9), (28, 13), (7, 22)], c, (0, 1), (4,))
        for x, y, rr in ((10, 22, 1.5), (18, 19, 2), (23, 23, 1.5), (14, 24, 1)):
            sphere(im, x, y, rr, rr, "c89830", shine=False)
    return done(im)

def aged_cheese():
    im = new(S, S)
    rind = R("b87a2a")
    c = "f0c050"
    r = R(c)
    cx, rx, ty, ry, h = 16, 13, 13, 4.5, 9
    # side band (rind), then the top face
    for x in range(cx - rx, cx + rx + 1):
        nx = (x + 0.5 - cx) / rx
        if abs(nx) > 1:
            continue
        e = ry * math.sqrt(max(0, 1 - nx * nx))
        d = nx * L[0] + math.sqrt(max(0, 1 - nx * nx)) * L[2]
        for y in range(int(ty), int(ty + e + h) + 1):
            put(im, x, y, rind[shade_idx(d, (-0.2, 0.2, 0.55, 0.9))])
        for y in range(int(ty - e), int(ty + e) + 1):
            put(im, x, y, mix(rind[4], (250, 236, 190, 255), 0.35))
        put(im, x, int(ty + e), rind[1])
    # a wedge cut out at the front right shows the pale inside
    fillpoly(im, [(16, 13), (29, 13), (29, 22), (16, 22 + 1)], c, (1, 0), (3, 2))
    fillpoly(im, [(16, 13), (29, 13), (26, 16), (16, 17.5)], c, (0, 1), (4,))
    for x, y in ((19, 19), (23, 20), (25, 16), (21, 15)):
        put(im, x, y, r[1])
    line(im, 16, 13, 16, 23, r[0])
    put(im, 8, 11, SHINE); put(im, 9, 11, SHINE)
    return done(im)

def potato_pie():
    im = new(S, S)
    # pie tin, golden lattice top
    tin = R("9a9aa8")
    for y in range(18, 27):
        for x in range(2, 30):
            nx = (x + 0.5 - 16) / 14
            if abs(nx) <= 1 - (y - 18) * 0.02:
                put(im, x, y, tin[2] if y < 24 else tin[1])
    c = "d89a48"
    for y in range(10, 21):
        for x in range(3, 29):
            nx = (x + 0.5 - 16) / 13; ny = (y + 0.5 - 16) / 5.5
            if nx * nx + ny * ny <= 1:
                put(im, x, y, R(c)[3] if ny < -0.3 else R(c)[2])
    for x in range(6, 27, 5):
        line(im, x, 11, x + 2, 20, R(c)[4])
    for y in (13, 17):
        line(im, 4, y, 28, y, R(c)[1])
    return done(im)

def butter_cake():
    im = new(S, S)
    sponge = R("f0d088")
    icing = R("fff4e0")
    for y in range(12, 27):
        for x in range(4, 28):
            put(im, x, y, sponge[2] if x < 24 else sponge[1])
    rect(im, 4, 18, 24, 2, R("e05a5a")[2])                 # jam layer
    fillpoly(im, [(4, 12), (10, 7), (28, 7), (27, 12)], "fff4e0", (0, 1), (4, 3))
    for x in range(5, 27, 4):
        rect(im, x, 12, 2, 2 + (x % 3), icing[3])          # drips
    sphere(im, 18, 6, 2.5, 2.5, "d83a3a")                  # a cherry
    line(im, 18, 4, 20, 1, R("5a7a30")[2])
    return done(im)

# ---------------------------------------------------------------- keepsakes

def ribbon():
    im = new(S, S)
    c = "d84a6a"
    r = R(c)
    fillpoly(im, [(16, 14), (4, 6), (3, 20)], c, (1, 0), (3, 2, 1))
    fillpoly(im, [(16, 14), (28, 6), (29, 20)], c, (-1, 0), (3, 2, 1))
    fillpoly(im, [(14, 15), (10, 29), (14, 27), (16, 17)], c, (0, 1), (2, 1))
    fillpoly(im, [(18, 15), (22, 29), (18, 27), (16, 17)], c, (0, 1), (2, 1))
    sphere(im, 16, 14, 3.5, 3.5, c)
    line(im, 6, 9, 13, 13, r[4])
    return done(im)

def pact_ring():
    im = new(S, S)
    g = R("d8b048")
    for a in range(0, 360, 4):
        for rr in (7, 8, 9):
            x = 16 + math.cos(math.radians(a)) * rr * 1.1
            y = 19 + math.sin(math.radians(a)) * rr * 0.55
            k = 4 if (rr == 7 and 200 < a < 300) else (3 if a > 180 else (2 if rr < 9 else 1))
            put(im, round(x), round(y), g[k])
    # a green stone in a setting
    rect(im, 12, 9, 8, 5, g[2])
    sphere(im, 16, 9, 4, 3.5, "3aa070")
    shine_px(im, [(14, 7)])
    return done(im)


# ---------------------------------------------------------------- deep ores (Dec 17, Alex's idea)
# Strayheart: matter from another star's system, caught in the world's core as it formed.
# Coldstar: a shard of a cold white dwarf, the densest thing in the Old Town.

def strayheart_ore():
    im = new(S, S)
    sphere(im, 16, 18, 11, 9, "3a2e44", shine=False)
    sphere(im, 11, 14, 5, 4.5, "4a3c56", shine=False)
    r = R("3a2e44")
    # veins of something that isn't from here: teal and magenta, crystalline
    vein = [(8, 14), (11, 16), (14, 15), (17, 18), (21, 17), (24, 20)]
    for (x0, y0), (x1, y1) in zip(vein, vein[1:]):
        line(im, x0, y0, x1, y1, (90, 230, 210, 255))
        line(im, x0, y0 + 1, x1, y1 + 1, (40, 140, 150, 255))
    for x, y in ((13, 21), (19, 13), (22, 23)):
        rect(im, x, y, 2, 2, (220, 90, 210, 255)); put(im, x, y, (255, 190, 250, 255))
    shine_px(im, [(14, 15), (21, 17)])
    line(im, 7, 22, 16, 26, r[0])
    return done(im)

def coldstar_shard():
    im = new(S, S)
    # a cluster of pale blue-white crystal, faintly lit from inside
    for pts, c in (([(9, 27), (6, 14), (11, 9), (14, 27)], "b8cce8"),
                   ([(13, 28), (13, 6), (17, 2), (21, 7), (20, 28)], "e8f2ff"),
                   ([(19, 28), (22, 12), (27, 15), (25, 28)], "c8d8f0")):
        fillpoly(im, pts, c, (1, 0.2), (4, 3, 2))
    line(im, 16, 4, 16, 26, (255, 255, 255, 255))
    line(im, 17, 4, 19, 26, mix(hexc("e8f2ff"), (150, 180, 230, 255), 0.5))
    for x, y in ((15, 12), (16, 18), (8, 18), (23, 19)):
        put(im, x, y, (255, 255, 255, 255))
    out = done(im)
    # a soft cold halo behind it
    halo = new(S, S)
    for y in range(S):
        for x in range(S):
            d = math.hypot(x - 16, y - 16) / 15
            if d < 1 and not opaque(out, x, y):
                a = int(70 * (1 - d) ** 2)
                if a > 4:
                    halo.putpixel((x, y), (170, 210, 255, a))
    halo.alpha_composite(out)
    return halo

def deep_rock(kind):
    """16 x 16 map rocks for the deep ores, drawn on nature.py's plain rock."""
    import nature
    im = nature.rock("stone")
    px = im.load()
    for y in range(16):
        for x in range(16):
            c = px[x, y]
            if c[3] > 0:
                k = 0.55 if kind == "strayheart" else 0.25
                tint = (30, 22, 40) if kind == "strayheart" else (200, 220, 250)
                px[x, y] = mix(c, tint + (255,), k)
    if kind == "strayheart":
        for (x, y) in ((5, 9), (6, 10), (7, 10), (8, 11), (10, 9), (11, 10)):
            put(im, x, y, (90, 230, 210, 255))
        put(im, 9, 7, (230, 110, 220, 255)); put(im, 12, 12, (230, 110, 220, 255))
    else:
        for pts in (((6, 12), (6, 5), (8, 4), (8, 12)), ((9, 12), (10, 6), (12, 8), (11, 12))):
            poly(im, list(pts), (236, 244, 255, 255))
        put(im, 7, 5, (255, 255, 255, 255)); put(im, 10, 7, (255, 255, 255, 255))
    return im

ROCKS = {"strayheart": deep_rock("strayheart"), "coldstar": deep_rock("coldstar")}

# ---------------------------------------------------------------- held tools (map scale, grip at the bottom)

HELD_GRIP = {}   # name -> (x, y) of the hands on the sprite, in its pixels

def held_tool(kind):
    if kind == "can":
        im = new(14, 12)
        c = "5f8f6a"
        cyl(im, 1, 8, 3, 10, c, shine=True)
        rect(im, 1, 2, 8, 1, R(BRASS)[3])
        for i in range(5):
            put(im, 9 + i, 8 - i, R(c)[2]); put(im, 9 + i, 9 - i, R(c)[1])
        put(im, 13, 3, R(BRASS)[3])
        for x, y in ((2, 1), (3, 0), (4, 0), (5, 0), (6, 0), (7, 1)):
            put(im, x, y, R("4a4e58")[3])
        HELD_GRIP["can"] = (4.5, 1)
        return selout(im, 3)
    im = new(12, 22)
    r = R(IRON)
    for y in range(5, 22):
        put(im, 5, y, R(WOOD)[3]); put(im, 6, y, R(WOOD)[1])
    if kind == "pickaxe":
        for x in range(0, 12):
            dy = int(round(2.5 * ((x - 5.5) / 5.5) ** 2))
            put(im, x, 2 + dy, r[3]); put(im, x, 3 + dy, r[2])
        rect(im, 4, 1, 4, 4, r[1]); rect(im, 4, 1, 3, 1, r[4])
    elif kind == "hoe":
        rect(im, 4, 3, 3, 3, r[1])
        for x in range(6, 12):
            put(im, x, 2, r[3]); put(im, x, 3, r[2])
        rect(im, 10, 2, 2, 7, r[2]); put(im, 10, 2, r[4])
    elif kind == "sword":
        im = new(8, 24)
        st = R(STEEL)
        for y in range(1, 16):
            put(im, 3, y, st[4]); put(im, 4, y, st[2])
        put(im, 3, 0, st[3])
        rect(im, 1, 16, 6, 2, R(BRASS)[2]); rect(im, 1, 16, 6, 1, R(BRASS)[3])
        rect(im, 3, 18, 2, 4, R("5a3424")[2])
        rect(im, 3, 22, 2, 1, R(BRASS)[3])
        HELD_GRIP["sword"] = (4, 20)
        return selout(im, 3)
    HELD_GRIP[kind] = (6, 19)
    return selout(im, 3)

# ---------------------------------------------------------------- the table

I = {}
for _name in ["hoe", "can", "pickaxe", "sword", "wheat_seeds", "cotton_seeds", "potato_seeds", "corn_seeds",
              "pumpkin_seeds", "wheat", "cotton", "potato", "milk", "wool", "rawhide", "leather", "shirt", "gloves",
              "hat", "boots", "coat", "bread", "porridge", "cheese", "stew", "iron_ore", "coal", "iron_bar", "needles",
              "horseshoes", "cookpot", "corn", "pumpkin", "flour", "butter", "cloth", "wool_cloth", "fine_dress",
              "tailored_coat", "aged_cheese", "pumpkin_soup", "potato_pie", "butter_cake", "cornbread", "steel_bar",
              "steel_knife", "steel_lantern", "hollow_dust", "old_coin", "ribbon", "pact_ring", "wedge", "flare", "strayheart_ore", "coldstar_shard"]:
    I[_name] = globals()[_name]()

HELD = {k: held_tool(k) for k in ("hoe", "pickaxe", "can", "sword")}

if __name__ == "__main__":
    import sys
    names = list(I)
    cols = 10
    sc = 3
    sheet = new(cols * 36 * sc, ((len(names) + cols - 1) // cols) * 36 * sc)
    bg = Image.new("RGBA", sheet.size, (62, 52, 46, 255))
    for i, n in enumerate(names):
        im = I[n].resize((32 * sc, 32 * sc), Image.NEAREST)
        bg.alpha_composite(im, ((i % cols) * 36 * sc + 2 * sc, (i // cols) * 36 * sc + 2 * sc))
    bg.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/icons32.png")
