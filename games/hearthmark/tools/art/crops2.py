"""Hearthmark crops, second pass (Dec 18).

Each crop is a strip of 5 frames, 16 wide x 26 tall, base at the bottom centre
(the game draws the last frame when the crop is ready, the others as it grows):
  0 seed sprout, 1 young, 2 growing, 3 mature (not ripe), 4 ripe.
Lit from the upper left like everything else. The soil tile is drawn under it,
so each frame only adds a soft dark patch where the plant meets the ground.
Preview: python3 crops2.py -> /tmp/crops2.png
"""
import math
import random
from pal import *

W, H = 16, 26
BASE = 24                      # the row where stems leave the ground
G = [hexc(h) for h in ("12301e", "1e4a26", "2e6a2e", "45883a", "64a446", "8cc25a", "b8dc7a")]
GOLD = [hexc(h) for h in ("5a3a14", "8a5c1e", "b8862e", "d8aa44", "ecc862", "f8e494")]
STRAW = [hexc(h) for h in ("6a4a22", "9a7434", "c09a4a", "dcbc6a")]


def ground(im, w=5):
    for x in range(8 - w, 8 + w):
        put(im, x, BASE + 1, (40, 26, 18, 90))


def stem(im, x0, y0, x1, y1, c, c2=None):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        put(im, x, y, c)
        if c2 is not None:
            put(im, x + 1, y, c2)


def blade(im, x, y, ang, ln, droop=0.0, ramp=G, width=1):
    """A curved leaf from (x, y) at angle ang (radians, 0 = right, pi/2 = up).
    Lit side (upper) light, underside dark; tapers at the tip."""
    for i in range(int(ln)):
        a = ang - droop * (i / ln) ** 1.5 * (1 if math.cos(ang) >= 0 else -1)
        px, py = x + math.cos(a) * i, y - math.sin(a) * i
        t = i / ln
        c = ramp[5] if t < 0.5 else ramp[4]
        if math.cos(ang) > 0.2:
            c = ramp[4] if t < 0.5 else ramp[3]     # the right side turns away from the light
        put(im, round(px), round(py), c)
        if width > 1 and t < 0.6:
            put(im, round(px), round(py) + 1, ramp[2])


def ribbon(im, x0, y0, d, ln, rise, droop, ramp, w0=2):
    """A long arching leaf (corn): out along d (+1 right / -1 left), rising then
    falling under its own weight. Upper edge lit, lower edge shaded, tapering."""
    pts = []
    for i in range(int(ln * 3)):
        t = i / (ln * 3 - 1)
        x = x0 + d * ln * t
        y = y0 - rise * math.sin(math.pi * min(1.0, t * 1.1)) * 0.9 + droop * t * t
        pts.append((round(x), round(y), t))
    for (x, y, t) in pts:
        put(im, x, y, ramp[5] if d < 0 else ramp[4])
        if t < 0.65 and w0 > 1:
            put(im, x, y + 1, ramp[3] if d < 0 else ramp[2])
    x, y, _ = pts[-1]
    put(im, x, y, ramp[3])


def ball(im, cx, cy, rx, ry, ramp, rim=True):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = nx * nx + ny * ny
            if d > 1:
                continue
            nz = math.sqrt(1 - d)
            l = -0.5 * nx - 0.6 * ny + 0.62 * nz
            i = 4 if l > 0.85 else 3 if l > 0.6 else 2 if l > 0.3 else 1 if l > 0.05 else 0
            put(im, x, y, ramp[min(len(ramp) - 1, i)])


# --------------------------------------------------------------------- wheat
def wheat(stage):
    """A thick tuft of wheat: a darker back row and a lit front row of stalks,
    no outline (an outline turns thin stalks into a dark block)."""
    im = new(W, H)
    ground(im)
    if stage == 0:
        for (x, a) in ((7, 1.9), (9, 1.25), (8, 1.6)):
            blade(im, x, BASE, a, 4)
        return selout(im)
    hts = [0, 7, 12, 16, 17][stage]
    ripe = stage == 4
    rows = [  # (x at top, height factor, lean, depth 0 back / 1 front)
        (2, 0.80, -1, 0), (5, 0.92, 0, 0), (8, 0.98, 0, 0), (11, 0.9, 1, 0), (14, 0.78, 1, 0),
        (3, 0.70, -1, 1), (7, 0.84, 0, 1), (10, 0.80, 1, 1), (13, 0.66, 1, 1)]
    for (tx, k, lean, depth) in rows:
        h = int(hts * k)
        dark = depth == 0
        S = (STRAW if ripe else G[1:])
        col = S[1] if dark else S[2]
        col_hi = S[2] if dark else S[3]
        bx = 7 + (tx - 7) // 3 + depth
        stem(im, bx, BASE, tx, BASE - h, col)
        put(im, tx, BASE - h + 2, col_hi)
        if stage >= 3:
            ramp = GOLD if ripe else G
            hx, hy = tx + (lean if ripe else 0), BASE - h
            for j in range(4):
                put(im, hx, hy - j, ramp[3 - dark] if j % 2 else ramp[4 - dark])
                put(im, hx + 1, hy - j, ramp[2 - dark] if j % 2 else ramp[3 - dark])
            put(im, hx, hy - 4, ramp[5 - dark])
            if ripe and not dark:
                put(im, hx - 1, hy - 5, GOLD[5])                # awns catching the light
    lr = (STRAW + [STRAW[3]] * 3) if ripe else G
    blade(im, 7, BASE - 1, 2.6, 5, droop=0.7, ramp=lr)
    blade(im, 9, BASE - 1, 0.5, 5, droop=0.7, ramp=lr)
    # a dark edge only along the bottom so the tuft sits on the soil
    for x in range(2, 15):
        if im.getpixel((x, BASE))[3]:
            put(im, x, BASE + 1, (30, 20, 14, 200))
    return im


# --------------------------------------------------------------------- cotton
COTTON = [hexc(h) for h in ("8a8696", "b8b4c2", "dcd8e2", "f2f0f4", "ffffff")]
BRACT = [hexc(h) for h in ("3a2016", "5c3424", "7e4c30")]


def boll(im, x, y):
    """An open cotton boll: a fluffy four-lobed puff on a dark star of dried bracts."""
    for (dx, dy) in ((-1, 2), (1, 2), (0, 2)):
        put(im, x + dx, y + dy, BRACT[1])          # dried bracts under the boll
    ball(im, x, y, 1.9, 1.6, COTTON)               # a small fluffy puff
    put(im, x - 1, y - 1, COTTON[4])
    put(im, x, y, COTTON[2])                       # the crease between the locks


def cotton_leaf(im, x, y, ramp):
    """A small three-lobed leaf seen from above."""
    for (dx, dy) in ((0, 0), (-1, 0), (1, 0), (0, -1), (-1, -1), (1, -1), (-2, -1), (2, -1), (0, 1)):
        put(im, x + dx, y + dy, ramp[4] if dx < 0 or dy < 0 else ramp[3])
    put(im, x - 2, y - 2, ramp[5]); put(im, x, y - 2, ramp[5]); put(im, x + 2, y - 2, ramp[4])
    put(im, x, y, ramp[2])


def cotton(stage):
    im = new(W, H)
    ground(im)
    if stage == 0:
        blade(im, 8, BASE, 2.2, 3); blade(im, 8, BASE, 0.9, 3); stem(im, 8, BASE, 8, BASE - 2, G[3])
        return selout(im)
    h = [0, 6, 11, 15, 15][stage]
    ripe = stage == 4
    wood = BRACT[2] if stage >= 3 else G[2]
    # a woody main stem with side branches angling up
    stem(im, 8, BASE, 8, BASE - h, wood)
    branches = [(BASE - h + 4, -5), (BASE - h + 6, 5), (BASE - h + 10, -5), (BASE - h + 11, 5), (BASE - h + 1, 3)]
    tips = []
    for (y, dx) in branches[: 1 + stage]:
        stem(im, 8, y, 8 + dx, y - 3, wood)
        tips.append((8 + dx, y - 3))
    tips.append((8, BASE - h))
    # leaves: a full green bush around the branches (Alex: more green at harvest too)
    lr = G if not ripe else [mix(c, hexc("a89a3a"), 0.12) for c in G]
    leafy = [(8, BASE - h + 4), (5, BASE - h + 8), (11, BASE - h + 10), (4, BASE - h + 13), (12, BASE - h + 6),
             (8, BASE - h + 9), (3, BASE - h + 6), (13, BASE - h + 13), (6, BASE - h + 3), (10, BASE - h + 2),
             (8, BASE - h + 13)]
    n_leaf = [0, 2, 3, 7, 7][stage]
    for i, (x, y) in enumerate(leafy[:n_leaf]):
        cotton_leaf(im, x, y, lr)
    if stage == 2:
        for (x, y) in tips[:2]:
            put(im, x, y, hexc("f4e6a8")); put(im, x + 1, y, hexc("e8c8d8"))   # cream flowers
    if stage == 3:
        for (x, y) in tips:
            ball(im, x, y, 1.6, 1.8, G[2:])                                     # green bolls
            put(im, x, y - 2, G[1])
    if ripe:
        for (x, y) in tips:
            boll(im, x, y)
    return selout(im)


# --------------------------------------------------------------------- potato
SPUD = [hexc(h) for h in ("4a2e1c", "7a5232", "a87c4c", "c8a06a", "e4c896")]


def spud(im, x, y, rx=2.2, ry=1.6):
    """One potato with its own dark rim, so a heap reads as separate spuds."""
    for yy in range(int(y - ry) - 1, int(y + ry) + 2):
        for xx in range(int(x - rx) - 1, int(x + rx) + 2):
            nx, ny = (xx + 0.5 - x) / (rx + 0.8), (yy + 0.5 - y) / (ry + 0.8)
            if nx * nx + ny * ny <= 1.0:
                put(im, xx, yy, SPUD[0])
    ball(im, x, y, rx, ry, SPUD[1:] + [hexc("f0dcb0")])
    put(im, int(x) + 1, int(y), SPUD[1])           # an eye
    put(im, int(x) - 1, int(y) + 1, SPUD[2])


def potato(stage):
    im = new(W, H)
    ground(im, 6)
    if stage == 0:
        for (a, l) in ((2.1, 3), (1.0, 3), (1.6, 4)):
            blade(im, 8, BASE, a, l)
        return selout(im)
    r = [0, 3, 4.5, 5.5, 5.5][stage]
    ripe = stage == 4
    lr = G if not ripe else [mix(c, hexc("a09a3a"), 0.3) for c in G]
    for (dx, dy, k) in ((-3, -1, 0.7), (3, -1, 0.7), (0, -3, 0.8), (-2, 1, 0.75), (2, 1, 0.75)):
        ball(im, 8 + dx * r / 5, BASE - r * 0.8 + dy * r / 5, r * k, r * k * 0.75, lr[1:])
    for (x, y) in ((6, BASE - 4), (10, BASE - 5), (8, BASE - 7)):
        if stage >= 2 and im.getpixel((x, y))[3]:
            put(im, x, y, lr[1])
    if stage >= 3:
        for (x, y) in ((6, BASE - 2 - int(r * 1.5)), (10, BASE - 1 - int(r * 1.4)), (8, BASE - 3 - int(r * 1.6))):
            put(im, x, y, hexc("f4f0fa")); put(im, x + 1, y, hexc("d8c8f0")); put(im, x, y + 1, hexc("c8b0e8"))
            put(im, x + 1, y + 1, hexc("f8d860"))
    im = selout(im)
    if ripe:
        # each spud on its own layer with its own outline, so they never merge
        for (x, y, rx, ry) in ((3.5, BASE - 1.5, 2.1, 1.6), (12.5, BASE - 1.5, 2.1, 1.6), (8, BASE - 1, 2.4, 1.8)):
            lay = new(W, H)
            ball(lay, x, y, rx, ry, SPUD[1:] + [hexc("f0dcb0")])
            put(lay, int(x) + 1, int(y), SPUD[1]); put(lay, int(x) - 1, int(y) + 1, SPUD[2])
            im.alpha_composite(selout(lay, 3))
    return im


# --------------------------------------------------------------------- corn
HUSK = [hexc(h) for h in ("2a4220", "5a7a34", "8aa84e", "b4cc72", "d4e294")]
HUSK_DRY = [hexc(h) for h in ("5a5a2a", "8a8a4a", "b0aa66", "d0c888", "e8e0aa")]


def ear(im, ax, ay, ripe, lr, d=1):
    """One ear of corn growing off the stalk at (ax, ay) on side d. Drawn on
    its own layer with a dark outline so it reads against the leaves: a slim
    ear leaning out and up, 2 px wide in the middle and tapered at both ends,
    silk from the tip. Unripe: pale green husk with a lit edge. Ripe: the
    husk splits and peels down so a yellow cob shows."""
    lay = new(W, H)
    path = [(0, 0), (0, -1), (1, -2), (1, -3), (1, -4), (2, -5), (2, -6), (2, -7)]
    H_ = HUSK_DRY if ripe else HUSK
    for j, (ox, oy) in enumerate(path):
        x, y = ax + ox * d, ay + oy
        wide = 2 <= j <= 6
        if ripe and 2 <= j <= 6:
            put(lay, x, y, GOLD[5] if j % 2 else GOLD[4])
            put(lay, x + d, y, GOLD[4] if j % 2 else GOLD[3])
        else:
            put(lay, x, y, H_[4] if j < 7 else H_[3])
            if wide:
                put(lay, x + d, y, H_[2])
    if ripe:                                     # husk leaves peeled back down
        for (ox, oy, c) in ((1, -1, 3), (2, 0, 2), (2, 1, 2), (3, 2, 1)):
            put(lay, ax + ox * d, ay + oy, H_[c])
    lay = selout(lay, 3, dark=lr[1], sides=(1, 1, 1, 1))
    im.alpha_composite(lay)
    tx, ty = ax + 2 * d, ay - 8
    put(im, tx + d, ty, hexc("8a4a2a") if ripe else hexc("e8d88a"))   # silk
    put(im, tx + d, ty - 1, hexc("6a3a22") if ripe else hexc("c0a050"))


def corn_leaf(im, x0, y0, d, out, up, hang, ramp):
    """A real corn leaf: a long thin strap that leaves the stalk at a steep
    angle, arches over and droops at the tip. 1 px line with a lit top face;
    a darker underside pixel only near the stalk where the blade is widest."""
    prev = None
    n = 48
    for i in range(n + 1):
        t = i / n
        x = x0 + d * (1 + out * t)
        y = y0 - up * math.sin(min(1.0, t / 0.4) * math.pi / 2) + hang * max(0.0, (t - 0.4) / 0.6) ** 1.5
        px, py = round(x), round(y)
        if (px, py) == prev:
            continue
        prev = (px, py)
        put(im, px, py, ramp[5] if t < 0.55 else ramp[4] if t < 0.85 else ramp[3])
        if t < 0.35:
            put(im, px, py + 1, ramp[3])


def corn(stage):
    """One corn stalk: a straight jointed stem with long leaves arching out
    both ways (gaps between them so the stalk reads), a tassel on top, and up
    to three ears hugging the stalk."""
    im = new(W, H)
    ground(im)
    if stage == 0:
        corn_leaf(im, 8, BASE - 1, -1, 3, 3, 1, G); corn_leaf(im, 7, BASE - 2, 1, 3, 3, 1, G)
        put(im, 7, BASE, G[4]); put(im, 8, BASE, G[3])
        return selout(im, 2, sides=(0, 1, 0, 1))
    ripe = stage == 4
    lr = G if not ripe else [mix(c, hexc("a8964a"), 0.45) for c in G]
    h = [0, 9, 15, 21, 21][stage]
    # leaves: (height above ground, side, reach out, rise, droop)
    leaves = [(2, -1, 6, 2, 5), (4, 1, 6, 3, 6), (8, -1, 6, 3, 6), (11, 1, 6, 3, 6),
              (14, -1, 5, 3, 5), (17, 1, 4, 2, 4)]
    for (hy, d, out, up, hang) in leaves:
        if hy > h - 3:
            continue
        corn_leaf(im, 7 if d < 0 else 8, BASE - hy, d, out, up, hang, lr)
    for y in range(BASE - h, BASE + 1):                                # stalk over leaf bases
        put(im, 7, y, lr[5]); put(im, 8, y, lr[3])
        if (BASE - y) % 4 == 2:
            put(im, 7, y, lr[6]); put(im, 8, y, lr[4])                   # joints
    if stage >= 3:
        ty = BASE - h
        T = STRAW if not ripe else [hexc(x) for x in ("6a4a22", "9a7434", "c09a4a", "e0c070")]
        for (dx, dy) in ((0, -1), (0, -2), (0, -3), (-1, -2), (-2, -1), (1, -2), (2, -1), (-1, 0), (1, 0)):
            put(im, 7 + dx, ty + dy, T[3] if dx <= 0 else T[2])         # branched tassel
        for (ex, ey, d) in ((9, BASE - 12, 1), (6, BASE - 8, -1), (9, BASE - 4, 1)):
            ear(im, ex, ey, ripe, lr, d)
    elif stage == 2:
        put(im, 9, BASE - 8, lr[5]); put(im, 9, BASE - 9, lr[4])        # an ear starting to form
    return selout(im, 2, sides=(0, 1, 0, 1))


# --------------------------------------------------------------------- pumpkin
PUMP = [hexc(h) for h in ("6a2412", "a8461a", "d86c22", "f0943a", "fac062")]
PUMP_G = [hexc(h) for h in ("1e3a1e", "2e5a26", "4a7e34", "6a9e44", "92c060")]


def big_leaf(im, cx, cy, r, ramp=G):
    """A broad, lobed pumpkin leaf seen from above, with a light central vein."""
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            nx, ny = (x + 0.5 - cx) / r, (y + 0.5 - cy) / (r * 0.8)
            ang = math.atan2(ny, nx)
            rr = 1.0 - 0.18 * (0.5 + 0.5 * math.cos(ang * 5))   # five lobes
            d = math.hypot(nx, ny)
            if d > rr:
                continue
            l = -0.5 * nx - 0.6 * ny + 0.6
            i = 5 if l > 1.0 else 4 if l > 0.7 else 3 if l > 0.4 else 2
            put(im, x, y, ramp[i])
    put(im, int(cx), int(cy), ramp[6]); put(im, int(cx) - 1, int(cy) - 1, ramp[6])


def pumpkin(stage):
    im = new(W, H)
    ground(im, 7)
    if stage == 0:
        ball(im, 6.5, BASE - 1.5, 2, 1.4, G[2:]); ball(im, 9.5, BASE - 1.5, 2, 1.4, G[2:])
        stem(im, 8, BASE, 8, BASE - 1, G[3])
        return selout(im)
    # the vine along the ground with a curl
    for x in range(2, 15):
        put(im, x, BASE - (1 if x in (4, 5, 12) else 0), G[2])
    put(im, 14, BASE - 1, G[3]); put(im, 15, BASE - 2, G[3]); put(im, 14, BASE - 3, G[3])   # tendril
    leaves = [(5, BASE - 4, 3.6), (11, BASE - 5, 3.8), (8, BASE - 8, 3.4)]
    for (x, y, r) in leaves[: min(3, stage + 1)]:
        big_leaf(im, x, y, r)
    if stage == 2:
        put(im, 9, BASE - 2, hexc("f8d040")); put(im, 10, BASE - 2, hexc("e8b030")); put(im, 9, BASE - 3, hexc("fae070"))   # flower
    if stage >= 3:
        ripe = stage == 4
        pr = PUMP if ripe else PUMP_G
        rx, ry = (5.2, 4.0) if ripe else (3.6, 3.0)
        cx, cy = 8, BASE - ry + 0.5
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = nx * nx + ny * ny
                if d > 1:
                    continue
                nz = math.sqrt(1 - d)
                l = -0.5 * nx - 0.6 * ny + 0.62 * nz
                rib = abs(((x + 0.5 - cx) / rx * 2.2) % 1.0 - 0.5) < 0.12     # ribs
                i = 4 if l > 0.88 else 3 if l > 0.6 else 2 if l > 0.3 else 1 if l > 0.05 else 0
                if rib:
                    i = max(0, i - 1)
                put(im, x, y, pr[i])
        top = int(cy - ry)
        put(im, 8, top - 1, hexc("5a4a26")); put(im, 9, top - 2, hexc("7a6436")); put(im, 8, top, hexc("4a3a1e"))   # stem
    return selout(im)


CROPS = {"wheat": wheat, "cotton": cotton, "potato": potato, "corn": corn, "pumpkin": pumpkin}


def strip_for(kind):
    return strip([CROPS[kind](s) for s in range(5)])


if __name__ == "__main__":
    from PIL import Image
    rows = [strip_for(k) for k in CROPS]
    c = Image.new("RGBA", (rows[0].width + 8 + 4 * 5, len(rows) * (H + 4) + 4), (92, 62, 40, 255))
    for j, r in enumerate(rows):
        for i in range(5):
            c.alpha_composite(r.crop((i * W, 0, (i + 1) * W, H)), (4 + i * (W + 5), 2 + j * (H + 4)))
    c.resize((c.width * 6, c.height * 6), Image.NEAREST).save("/tmp/crops2.png")
