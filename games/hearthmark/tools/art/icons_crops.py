"""32 x 32 item icons for the 45 crops added on Dec 18, and their seed packets.

Same look as icons32.py: shaded shapes lit from the top left, then a tinted
outline (icons32.done). Every produce picture is a function draw(im, cx, cy, s)
so the same drawing is used full size for the item (s = 1) and small inside
the seed packet's window (s = 0.42).

Preview: python3 icons_crops.py -> /tmp/icons_crops.png
"""
import math
from pal import hexc, mix, new, put, line, rect, opaque
import icons32 as I32
from icons32 import R, sphere, fillpoly, S, SHINE, done


def P(x, y, cx, cy, s):
    """Map a point from the 32 x 32 design grid (centre 16, 16) to (cx, cy) at scale s."""
    return (cx + (x - 16) * s, cy + (y - 16) * s)


def ball(im, x, y, r, c, cx, cy, s, shine=True, ry=None):
    px, py = P(x, y, cx, cy, s)
    sphere(im, px, py, max(0.8, r * s), max(0.8, (ry or r) * s), c, shine=shine and s > 0.6)


def poly(im, pts, c, cx, cy, s, dirv=(0.4, 0.9)):
    fillpoly(im, [P(x, y, cx, cy, s) for x, y in pts], c, dirv)


def ln(im, x0, y0, x1, y1, c, cx, cy, s, w=1):
    a, b = P(x0, y0, cx, cy, s), P(x1, y1, cx, cy, s)
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n):
        t = i / max(1, n - 1)
        x, y = round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t)
        for k in range(w if s > 0.6 else 1):
            put(im, x + k, y, c)


def leafy(im, x, y, ang, L, wd, c, cx, cy, s):
    """A pointed leaf from (x, y) along ang (radians, 0 = right, up = pi/2)."""
    ca, sa = math.cos(ang), -math.sin(ang)
    tip = (x + ca * L, y + sa * L)
    mid1 = (x + ca * L * 0.45 - sa * wd / 2, y + sa * L * 0.45 + ca * wd / 2)
    mid2 = (x + ca * L * 0.45 + sa * wd / 2, y + sa * L * 0.45 - ca * wd / 2)
    poly(im, [(x, y), mid1, tip, mid2], c, cx, cy, s, (0.5, 0.8))
    if s > 0.6:
        ln(im, x, y, x + ca * L * 0.8, y + sa * L * 0.8, R(c)[3], cx, cy, s)


def taper(im, x0, y0, x1, y1, w0, c, cx, cy, s, bands=True):
    """A root that tapers from width w0 at (x0, y0) to a point at (x1, y1)."""
    n = 24
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    pts = []
    for i in range(n + 1):
        t = i / n
        w = w0 * (1 - t) ** 0.8 / 2
        pts.append((x0 + dx * t + nx * w, y0 + dy * t + ny * w))
    for i in range(n, -1, -1):
        t = i / n
        w = w0 * (1 - t) ** 0.8 / 2
        pts.append((x0 + dx * t - nx * w, y0 + dy * t - ny * w))
    poly(im, pts, c, cx, cy, s, (nx * 0.6 + 0.3, ny * 0.6 + 0.6))
    if bands and s > 0.6:                          # growth rings across the root
        r = R(c)
        for t in (0.3, 0.5, 0.7):
            w = w0 * (1 - t) ** 0.8 / 2 * 0.7
            ln(im, x0 + dx * t - nx * w, y0 + dy * t - ny * w, x0 + dx * t, y0 + dy * t, r[1], cx, cy, s)


# ----------------------------------------------------------------- produce drawings

def d_sheaf(head, stalk="c8a24a", style="barley"):
    def f(im, cx, cy, s):
        tops = [(7, 10), (10, 7), (13, 5), (16, 4), (19, 5), (22, 7), (25, 10)]
        st = R(stalk)
        for i, (tx, ty) in enumerate(tops):
            ln(im, 11 + i * 1.7, 29, 16, 20, st[1 + i % 2], cx, cy, s)
            ln(im, 16, 20, tx, ty + 6, st[2 + i % 2], cx, cy, s)
        g = R(head)
        for (tx, ty) in tops:
            if style == "oats":                    # loose hanging spikelets
                for (dx, dy) in ((-2, 2), (2, 1), (-1, 5), (1, 4), (-2, 7), (2, 6)):
                    ln(im, tx, ty + 3, tx + dx, ty + dy + 3, g[3], cx, cy, s)
                    px, py = P(tx + dx, ty + dy + 3, cx, cy, s)
                    put(im, round(px), round(py), g[4]); put(im, round(px), round(py) + 1, g[2])
            elif style == "rice":                  # drooping panicle
                d = 1 if tx >= 16 else -1
                for k in range(6):
                    px, py = P(tx + d * k * 0.7, ty + 2 + k * 1.1, cx, cy, s)
                    put(im, round(px), round(py), g[4] if k % 2 else g[3]); put(im, round(px) + d, round(py), g[2])
            else:                                  # barley / rye: a slim ear, long awns
                ang = math.atan2(ty + 6 - 20, tx - 16)
                for k in range(7 if style == "rye" else 6):
                    ex = tx + math.cos(ang) * (k - 3) * 0.9
                    ey = ty + 3 + math.sin(ang) * (k - 3) * 0.9 - k * 0.3
                    px, py = P(ex, ey, cx, cy, s)
                    put(im, round(px), round(py), g[4] if k % 2 else g[2])
                    if style == "barley":
                        put(im, round(px) - 1, round(py), g[3]); put(im, round(px) + 1, round(py), g[1])
                L = 6 if style == "barley" else 3
                ln(im, tx, ty, tx + (2 if tx > 16 else -2), ty - L, g[4], cx, cy, s)
                ln(im, tx + 1, ty + 1, tx + (3 if tx > 16 else -1), ty - L + 1, g[3], cx, cy, s)
        tw = R("a0704a")
        a = P(13, 19, cx, cy, s)
        rect(im, round(a[0]), round(a[1]), max(2, round(7 * s)), max(1, round(3 * s)), tw[2])
    return f


def d_pile(c, n=9, tri=False):
    """A little heap of seeds or groats."""
    def f(im, cx, cy, s):
        spots = [(10, 24), (15, 25), (20, 24), (12, 20), (17, 20), (22, 21), (14, 16), (19, 16), (16, 12)][:n]
        for (x, y) in spots:
            if tri:
                poly(im, [(x - 3, y + 2), (x, y - 3), (x + 3, y + 2)], c, cx, cy, s)
            else:
                ball(im, x, y, 3.2, c, cx, cy, s)
    return f


def d_carrot(root="ec7a28", top="5aa040", w=8, length=20, fronds=True):
    def f(im, cx, cy, s):
        if fronds:
            for a in (1.2, 1.6, 2.0):
                ln(im, 11, 9, 11 + math.cos(a) * 9, 9 - math.sin(a) * 9 + 1, R(top)[2], cx, cy, s, 2)
                ln(im, 11 + math.cos(a) * 9, 9 - math.sin(a) * 9 + 1, 11 + math.cos(a) * 9 + 1, 9 - math.sin(a) * 9, R(top)[3], cx, cy, s)
        taper(im, 11, 10, 11 + length * 0.55, 10 + length * 0.83, w, root, cx, cy, s)
    return f


def d_round_root(c, r=8, tail=True, leaves="4a8a3a", stems=None, tip=None):
    def f(im, cx, cy, s):
        if leaves:
            for a in (1.25, 1.9):
                if stems:
                    ln(im, 16, 12, 16 + math.cos(a) * 7, 12 - math.sin(a) * 7, hexc(stems), cx, cy, s, 2)
                leafy(im, 16 + math.cos(a) * 6, 12 - math.sin(a) * 6, a, 7, 5, leaves, cx, cy, s)
        ball(im, 16, 19, r, c, cx, cy, s, ry=r * 0.92)
        if tail:
            ln(im, 16, 19 + r, 17, 19 + r + 4, R(c)[1], cx, cy, s)
        if tip:
            ball(im, 16, 19 + r * 0.7, r * 0.45, tip, cx, cy, s, shine=False)
    return f


def d_bigroot(c, leaves):
    """Mangel / sugar beet: a big, fat cone of a root with broad leaves."""
    def f(im, cx, cy, s):
        for a in (1.2, 1.9):
            leafy(im, 16 + math.cos(a) * 4, 9 - math.sin(a) * 4, a, 8, 6, leaves, cx, cy, s)
        poly(im, [(7, 12), (10, 9), (22, 9), (25, 12), (23, 20), (18, 28), (16, 31), (14, 28), (9, 20)], c, cx, cy, s, (0.6, 0.5))
        if s > 0.6:
            r = R(c)
            for (y, w) in ((15, 6), (20, 4), (25, 2)):
                ln(im, 16 - w, y, 16 - w + 3, y + 1, r[1], cx, cy, s)
    return f


def d_onion(c, papery=True, cloves=False):
    def f(im, cx, cy, s):
        ball(im, 16, 19, 9, c, cx, cy, s, ry=8)
        poly(im, [(13, 12), (16, 4), (19, 12)], c, cx, cy, s)
        r = R(c)
        if s > 0.6:
            for x in ((12, 16, 20) if not cloves else (11, 16, 21)):
                ln(im, 16, 12, x, 26, r[1] if not cloves else r[2], cx, cy, s)
            ln(im, 15, 27, 17, 29, R("8a7a5a")[1], cx, cy, s)
    return f


def d_leek(im, cx, cy, s):
    poly(im, [(13, 30), (13, 15), (19, 15), (19, 30)], "e8ecd8", cx, cy, s, (1, 0))
    poly(im, [(13, 16), (8, 3), (12, 3), (16, 15)], "5a8a5a", cx, cy, s, (1, 0))
    poly(im, [(16, 16), (21, 2), (24, 4), (19, 16)], "4a7a4e", cx, cy, s, (1, 0))
    poly(im, [(14, 17), (16, 6), (18, 17)], "6a9a62", cx, cy, s, (1, 0))
    for x in (14, 16, 18):
        ln(im, x, 29, x, 30, R("b0a890")[1], cx, cy, s)


def d_cabbage(c="7aac70", head="c8e0a8"):
    def f(im, cx, cy, s):
        for (x, y, a) in ((10, 20, 2.4), (22, 20, 0.75), (9, 25, 3.0), (23, 25, 0.15)):
            leafy(im, x, y, a, 8, 9, c, cx, cy, s)
        ball(im, 16, 18, 10, head, cx, cy, s, ry=9.5)
        if s > 0.6:
            r = R(head)
            for (x0, y0, x1, y1) in ((7, 19, 15, 9), (25, 20, 18, 27), (9, 23, 14, 27)):
                ln(im, x0, y0, x1, y1, r[1], cx, cy, s)
    return f


def d_kale(im, cx, cy, s):
    for (a, c) in ((1.25, "3a6a4c"), (1.9, "4a7e5a"), (1.57, "5a9468")):
        leafy(im, 16, 29, a, 24, 11, c, cx, cy, s)
    if s > 0.6:                                     # ruffled edges
        for y in range(6, 26, 2):
            for x in range(4, 28):
                if opaque(im, x, y) and not opaque(im, x - 1, y):
                    put(im, x - 1, y, R("6aa878")[3])


def d_pod(c, peas=True, open_=True, long_=False):
    def f(im, cx, cy, s):
        if long_:                                   # two green beans
            for (dx, dy) in ((0, 0), (5, 2)):
                pts = [(5 + dx, 8 + dy), (8 + dx, 6 + dy), (25 + dx, 22 + dy), (24 + dx, 26 + dy), (21 + dx, 25 + dy)]
                poly(im, pts, c, cx, cy, s)
            return
        poly(im, [(4, 20), (10, 12), (22, 8), (29, 10), (24, 18), (12, 24)], c, cx, cy, s)
        if peas and open_:
            poly(im, [(8, 18), (12, 14), (22, 11), (25, 12), (21, 16), (12, 20)], R(c)[0] and c, cx, cy, s)
            for (x, y) in ((11, 17), (15, 15), (19, 13), (23, 12)):
                ball(im, x, y, 2.4, mix(hexc(c), hexc("c8f088"), 0.35) if isinstance(c, str) else c, cx, cy, s)
    return f


def d_tomato(im, cx, cy, s):
    ball(im, 16, 18, 11, "d83a24", cx, cy, s, ry=10)
    for a in range(5):
        t = a / 5 * math.tau - 1.57
        leafy(im, 16, 9, -t, 5, 3, "4a8a34", cx, cy, s)
    ln(im, 16, 8, 17, 5, R("4a8a34")[2], cx, cy, s, 2)


def d_long(c, spines=None, neck=False):
    def f(im, cx, cy, s):
        if neck:                                    # squash: bulb + neck
            ball(im, 19, 21, 9, c, cx, cy, s)
            poly(im, [(11, 6), (15, 4), (23, 16), (14, 18)], c, cx, cy, s)
            ln(im, 12, 5, 10, 2, R("6a7a3a")[1], cx, cy, s, 2)
            return
        poly(im, [(6, 25), (5, 20), (22, 5), (27, 6), (27, 11), (11, 27)], c, cx, cy, s, (0.6, 0.6))
        if spines and s > 0.6:
            for (x, y) in ((10, 20), (14, 16), (18, 12), (22, 9), (13, 22), (17, 18), (21, 14)):
                put(im, x, y, hexc(spines))
    return f


def d_melon(im, cx, cy, s):
    ball(im, 16, 18, 13, "7aa848", cx, cy, s, ry=11)
    if s > 0.6:
        r = R("7aa848")
        for x0 in (8, 13, 18, 23):
            for y in range(8, 29):
                x = x0 + round(math.sin(y * 0.35) * 1.2)
                if opaque(im, x, y):
                    put(im, x, y, r[0]); put(im, x + 1, y, r[1])
    ln(im, 16, 7, 18, 4, R("6a7a3a")[2], cx, cy, s, 2)


def d_berries(c, spots, r=4.0, leaf=None, drupelets=False):
    def f(im, cx, cy, s):
        if leaf:
            leafy(im, 16, 10, 2.2, 10, 7, leaf, cx, cy, s)
            leafy(im, 16, 10, 0.9, 10, 7, leaf, cx, cy, s)
        for (x, y) in spots:
            ball(im, x, y, r, c, cx, cy, s)
            if drupelets and s > 0.6:
                rr = R(c)
                for (dx, dy) in ((-1, -1), (1, 1), (-1, 2), (2, -1)):
                    px, py = P(x + dx * 1.6, y + dy * 1.6, cx, cy, s)
                    put(im, round(px), round(py), rr[1])
            elif s > 0.6:                             # blueberry crown
                px, py = P(x, y - r + 1.5, cx, cy, s)
                put(im, round(px), round(py), R(c)[0])
    return f


def d_strawberry(im, cx, cy, s):
    poly(im, [(6, 12), (26, 12), (24, 20), (16, 30), (8, 20)], "d42a32", cx, cy, s)
    for y in range(14, 27, 3):
        for x in range(9, 25, 4):
            px, py = P(x + (y % 2) * 2, y, cx, cy, s)
            if opaque(im, round(px), round(py)):
                put(im, round(px), round(py), hexc("f8e0a0"))
    for a in (0.3, 1.0, 1.57, 2.1, 2.8):
        leafy(im, 16, 12, a, 7, 4, "4a9a3a", cx, cy, s)


def d_grapes(im, cx, cy, s):
    rows = [(4, 10), (4, 15), (3, 20), (2, 25), (1, 29)]
    for j, (n, y) in enumerate(rows):
        for q in range(n):
            ball(im, 16 - (n - 1) * 2.5 + q * 5, y, 3.0, "6a3a88", cx, cy, s)
    leafy(im, 16, 7, 0.6, 11, 9, "5a9a3a", cx, cy, s)
    ln(im, 16, 8, 15, 3, R("7a5630")[2], cx, cy, s, 2)


def d_cone(im, cx, cy, s):
    """A hop cone: rows of overlapping papery bracts, staggered like scales."""
    ball(im, 16, 17, 8, "9ab858", cx, cy, s, ry=11, shine=False)
    if s > 0.6:
        r = R("b4cc68")
        for j, y in enumerate(range(9, 27, 3)):
            off = 2 if j % 2 else 0
            for x in range(10 + off, 23, 4):
                if opaque(im, x, y) and opaque(im, x, y + 2):
                    put(im, x, y, r[4]); put(im, x + 1, y, r[3]); put(im, x - 1, y + 1, r[3])
                    put(im, x, y + 1, r[2]); put(im, x + 1, y + 2, r[1]); put(im, x - 1, y + 2, r[1])
    ln(im, 16, 6, 18, 2, R("6a8a3a")[2], cx, cy, s, 2)


def d_sunflower(im, cx, cy, s):
    for a in range(14):
        t = a / 14 * math.tau
        leafy(im, 16 + math.cos(t) * 6, 16 + math.sin(t) * 6, -t, 8, 4, "f4b820", cx, cy, s)
    ball(im, 16, 16, 7, "5a3418", cx, cy, s, shine=False)
    if s > 0.6:
        for (x, y) in ((14, 14), (17, 15), (15, 18), (18, 18), (13, 17)):
            put(im, x, y, hexc("8a5a2a"))


def d_sprig(flower_c, leaf_c="5a9a40", kind="cluster", stems=3):
    """A cut sprig or small bunch of a flowering herb, tied with twine."""
    def f(im, cx, cy, s):
        tops = [(10, 6), (16, 4), (22, 6)][:stems]
        for (tx, ty) in tops:
            ln(im, 16, 28, tx, ty + 4, R(leaf_c)[2], cx, cy, s)
            leafy(im, (16 + tx) / 2, 18, 2.3 if tx < 16 else 0.8, 6, 4, leaf_c, cx, cy, s)
        for (tx, ty) in tops:
            if kind == "cluster":
                for (dx, dy) in ((0, 0), (-2, 2), (2, 2), (0, 3), (-1, 5), (1, 5)):
                    ball(im, tx + dx, ty + dy + 1, 2.2, flower_c, cx, cy, s, shine=False)
            elif kind == "spike":
                for k in range(6):
                    ball(im, tx + (k % 2) - 0.5, ty + k * 1.8, 1.8, flower_c, cx, cy, s, shine=False)
            elif kind == "daisy":
                for a in range(8):
                    t = a / 8 * math.tau
                    ball(im, tx + math.cos(t) * 2.8, ty + 3 + math.sin(t) * 2.8, 1.6, "f4f2ea", cx, cy, s, shine=False)
                ball(im, tx, ty + 3, 1.8, "f8d030", cx, cy, s, shine=False)
            elif kind == "ball":
                ball(im, tx, ty + 3, 3.4, flower_c, cx, cy, s)
            elif kind == "pea":
                for k in range(4):
                    ball(im, tx + (k % 2) * 1.5 - 0.7, ty + k * 2, 1.6, flower_c, cx, cy, s, shine=False)
        tw = R("c8b48a")
        a = P(13, 22, cx, cy, s)
        rect(im, round(a[0]), round(a[1]), max(2, round(6 * s)), max(1, round(2 * s)), tw[2])
    return f


def d_bundle(c, tied="c8b48a", heads=None):
    """A bundle of stalks or fibres (flax, hemp, alfalfa hay)."""
    def f(im, cx, cy, s):
        for i in range(7):
            x = 10 + i * 2
            ln(im, x + (i - 3) * 0.6, 29, 13 + i, 4, R(c)[1 + i % 3], cx, cy, s, 2)
            if heads:
                ball(im, 13 + i, 4, 1.7, heads, cx, cy, s, shine=False)
        tw = R(tied)
        a = P(10, 17, cx, cy, s)
        rect(im, round(a[0]), round(a[1]), max(3, round(13 * s)), max(1, round(3 * s)), tw[2])
        if s > 0.6:
            rect(im, round(a[0]), round(a[1]), round(13 * s), 1, tw[3])
    return f


def d_leaves(c, n=3, dye=None):
    """A bunch of cut leaves (woad, indigo, tea), optionally beside a little pot of dye."""
    def f(im, cx, cy, s):
        for i, a in enumerate((1.2, 1.57, 1.95)[:n]):
            leafy(im, 16, 29, a, 24, 9, c, cx, cy, s)
        if dye:
            ball(im, 23, 25, 6, dye, cx, cy, s, ry=4)
    return f


def d_roots(c):
    """Madder: a hank of red roots."""
    def f(im, cx, cy, s):
        for (x0, y0, x1, y1) in ((10, 6, 6, 28), (14, 5, 13, 29), (18, 5, 20, 29), (22, 6, 26, 27), (16, 5, 16, 26)):
            ln(im, x0, y0, x1, y1, R(c)[2], cx, cy, s, 2)
            ln(im, x0 + 1, y0, x1 + 1, y1, R(c)[1], cx, cy, s)
        ln(im, 9, 5, 23, 5, R("6a8a3a")[2], cx, cy, s, 2)
    return f


def d_saffron(im, cx, cy, s):
    for a in (0.6, 1.57, 2.5):                       # three crocus petals
        leafy(im, 16, 22, a, 13, 8, "9a6ac8", cx, cy, s)
    for (x1, y1) in ((10, 6), (16, 4), (22, 7)):    # red threads
        ln(im, 16, 20, x1, y1, R("d83818")[2], cx, cy, s, 2)
        ln(im, x1, y1, x1, y1 - 1, R("d83818")[3], cx, cy, s, 2)


def d_tea(im, cx, cy, s):
    ln(im, 16, 29, 16, 6, R("6a5a3a")[2], cx, cy, s, 2)
    for (y, a) in ((22, 2.4), (18, 0.7), (13, 2.2), (9, 0.9)):
        leafy(im, 16, y, a, 10, 6, "3e7a3a", cx, cy, s)
    leafy(im, 16, 7, 1.57, 6, 3, "8ac460", cx, cy, s)     # the bud


def d_asparagus(im, cx, cy, s):
    for i, x in enumerate((10, 13, 16, 19, 22)):
        ln(im, x, 30, x + (i - 2) * 0.5, 6 + abs(i - 2), R("6aa050")[2 + (i % 2)], cx, cy, s, 2)
        ball(im, x + (i - 2) * 0.5 + 0.5, 6 + abs(i - 2), 1.9, "8a6a9a", cx, cy, s, shine=False)
    tw = R("c8b48a")
    a = P(9, 21, cx, cy, s)
    rect(im, round(a[0]), round(a[1]), max(3, round(15 * s)), max(1, round(2 * s)), tw[2])


def d_rhubarb(im, cx, cy, s):
    for i, (x0, x1) in enumerate(((8, 14), (13, 17), (18, 20))):
        ln(im, x0, 30, x1, 10, R("c43a4a")[2 + i % 2], cx, cy, s, 3)
    leafy(im, 15, 11, 2.1, 12, 12, "5a9a3a", cx, cy, s)
    leafy(im, 17, 11, 1.0, 12, 12, "4a8a34", cx, cy, s)


def d_clover(im, cx, cy, s):
    ln(im, 16, 29, 14, 12, R("5a8a3a")[2], cx, cy, s, 2)
    for a in (0.5, 1.57, 2.64):
        ball(im, 14 + math.cos(a) * 5, 16 - math.sin(a) * 5 + 8, 4.5, "5aa040", cx, cy, s)
    ln(im, 16, 20, 21, 9, R("5a8a3a")[2], cx, cy, s)
    ball(im, 22, 8, 5, "d0608a", cx, cy, s)


PRODUCE = {
    "barley": d_sheaf("e0c070", style="barley"),
    "oats": d_sheaf("e8dca0", "c8b878", style="oats"),
    "rye": d_sheaf("b89a64", "a08a5a", style="rye"),
    "rice": d_sheaf("f0e4a4", "c8b45a", style="rice"),
    "buckwheat": d_pile("7a5a3a", 9, tri=True),
    "field_peas": d_pile("d0c878", 9),
    "carrot": d_carrot(),
    "parsnip": d_carrot("ece0bc", w=9),
    "radish": d_round_root("e0404e", 7, tip="f4f0ee"),
    "beetroot": d_round_root("7a1a3a", 8, stems="a83a5a", leaves="3a6a30"),
    "mangel": d_bigroot("d06a40", "4a8a3a"),
    "sugar_beet": d_bigroot("eae4d4", "4a8a3a"),
    "onion": d_onion("d8963a"),
    "garlic": d_onion("eee8e2", cloves=True),
    "leek": d_leek,
    "cabbage": d_cabbage(),
    "kale": d_kale,
    "peas": d_pod("6aaa44"),
    "green_beans": d_pod("4e9036", long_=True),
    "tomato": d_tomato,
    "cucumber": d_long("4a8a34", spines="c8e8a0"),
    "squash": d_long("e8a42e", neck=True),
    "melon": d_melon,
    "strawberry": d_strawberry,
    "blueberry": d_berries("3a4e98", [(11, 18), (20, 15), (16, 23), (21, 24)], 4.6, leaf="3e7a3a"),
    "raspberry": d_berries("c4304a", [(12, 18), (21, 20), (16, 25)], 5.2, leaf="4a8a3a", drupelets=True),
    "lingonberry": d_berries("c42430", [(10, 20), (15, 17), (20, 20), (13, 24), (18, 25), (23, 24)], 3.2, leaf="2e5a2a"),
    "grapes": d_grapes,
    "hops": d_cone,
    "sunflower": d_sunflower,
    "rapeseed": d_sprig("f0d030", "4a7a5a"),
    "woad": d_leaves("5a8a72"),
    "indigo": d_leaves("2e5a3a"),
    "weld": d_sprig("d0cc48", "5a8a3a", kind="spike"),
    "lavender": d_sprig("8a6ac0", "6a8a7a", kind="spike"),
    "chamomile": d_sprig("f4f2ea", "6a9a4a", kind="daisy"),
    "clover": d_clover,
    "alfalfa": d_bundle("6a9a3a", heads="8a68c0"),
    "flax": d_bundle("c8b47a", heads="7a90d8"),
    "hemp": d_bundle("7a9a48"),
    "madder": d_roots("b8362a"),
    "saffron": d_saffron,
    "tea": d_tea,
    "asparagus": d_asparagus,
    "rhubarb": d_rhubarb,
}

BANDS = {  # seed packet band colour per crop
    "barley": "b8862e", "oats": "a89a5a", "rye": "8a6a4a", "rice": "6a9ab8", "buckwheat": "8a4a3a",
    "field_peas": "8a9a3a", "carrot": "d8701e", "parsnip": "b8a878", "radish": "c43a48", "beetroot": "7a1a3a",
    "mangel": "b85a34", "sugar_beet": "9a9a8a", "onion": "b8782e", "garlic": "8a7a9a", "leek": "4a7a5a",
    "cabbage": "5a8a6a", "kale": "3a5a4a", "peas": "5a8a3a", "green_beans": "3a7a2e", "tomato": "c4301e",
    "cucumber": "3a6a2a", "squash": "d0902a", "melon": "6a9a3a", "strawberry": "c42a32", "blueberry": "3a4a8a",
    "raspberry": "a82a44", "lingonberry": "9a1e2a", "grapes": "5a2e6e", "hops": "7a9a3a", "sunflower": "d89a18",
    "rapeseed": "c8a820", "woad": "3a5a8a", "indigo": "2a3a6a", "weld": "a8a030", "lavender": "6a4a9a",
    "chamomile": "a8a060", "clover": "a8406a", "alfalfa": "6a4a9a", "flax": "5a6ab0", "hemp": "5a7a3a",
    "madder": "8a2a22", "saffron": "7a4aa8", "tea": "2e5a2a", "asparagus": "5a7a4a", "rhubarb": "a8304a",
}


def item(cid):
    im = new(S, S)
    PRODUCE[cid](im, 16, 16, 1.0)
    return done(im)


def seeds(cid):
    def pic(im):
        PRODUCE[cid](im, 16, 15.5, 0.42)
    return I32.packet(pic, band=BANDS.get(cid, "b4553a"))


I = {}
for _c in PRODUCE:
    I[_c] = item(_c)
    I[_c + "_seeds"] = seeds(_c)


if __name__ == "__main__":
    from PIL import Image
    ids = list(PRODUCE)
    cols = 10
    rows = (len(ids) + cols - 1) // cols
    c = Image.new("RGBA", (cols * 72, rows * 36), (58, 46, 40, 255))
    for n, k in enumerate(ids):
        x, y = (n % cols) * 72, (n // cols) * 36
        c.alpha_composite(I[k], (x + 2, y + 2)); c.alpha_composite(I[k + "_seeds"], (x + 36, y + 2))
    c.resize((c.width * 3, c.height * 3), Image.NEAREST).save("/tmp/icons_crops.png")
    print("wrote /tmp/icons_crops.png")
