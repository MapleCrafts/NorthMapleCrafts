"""Hearthmark crops, third set (Dec 18): the 45 crops added to the game.

Same format as crops2.py: a strip of 5 frames, 16 x 26, stems leave the
ground on row BASE (24). Frames: 0 sprout, 1 young, 2 growing, 3 mature,
4 ripe (what you harvest is clearly visible). Lit from the upper left; a
soft tinted outline (pal.selout) like the first five crops. Each crop is
drawn from one of a few plant families (grain, root, leafy, vine on a
stake, berry bush, ground fruit, flower/herb), with its own colours and
shape details, so the field reads as one set but every crop is easy to
tell apart.

Preview: python3 crops3.py [ids...] -> /tmp/crops3.png
"""
import math
import random
from pal import hexc, mix, new, put, get, selout, strip
from crops2 import W, H, BASE, G, GOLD, STRAW, ground, stem, blade, ball

R = lambda *hs: [hexc(h) for h in hs]

# shared ramps
DRY = [mix(c, hexc("a8964a"), 0.45) for c in G]          # leaves turning at harvest
BLUEG = R("16302c", "21463a", "2f6248", "45805a", "62a070", "88bc8a", "b4d8ac")   # blue-green (onion, leek, cabbage, rye)
DEEP = R("0e2418", "17361e", "22502a", "326a34", "4a8840", "68a452", "92c470")   # dark glossy (beet, tea, blueberry)
WOOD = R("3a2414", "5a3a20", "7e5630", "a07646", "c09a64")                       # stakes and canes
TWINE = hexc("c8b48a")


# ----------------------------------------------------------------- helpers

def pt(im, x, y, c):
    put(im, int(round(x)), int(round(y)), c)


def leaf(im, x, y, ang, ln, wd, ramp, vein=True):
    """A pointed oval leaf from its base (x, y) along angle ang (0 = right,
    pi/2 = up). Upper half lit, lower half shaded, light midrib."""
    ca, sa = math.cos(ang), -math.sin(ang)
    for i in range(int(ln * 2) + 1):
        t = i / (ln * 2)
        half = wd * math.sin(math.pi * min(1.0, t * 1.05)) * 0.5
        cx, cy = x + ca * ln * t, y + sa * ln * t
        steps = int(half * 2) + 1
        for k in range(-steps, steps + 1):
            o = k / 2.0
            if abs(o) > half:
                continue
            px, py = cx - sa * o, cy + ca * o          # perpendicular
            side = (-sa * o) * -1 + (ca * o) * -1      # >0 = toward upper-left light
            c = ramp[5] if side > 0.3 else ramp[4] if side > -0.3 else ramp[3]
            pt(im, px, py, c)
        if vein and 0.15 < t < 0.8:
            pt(im, cx, cy, ramp[6] if len(ramp) > 6 else ramp[5])


def sprout(im, ramp=G, kind="pair"):
    """Frame 0: a tiny seedling."""
    if kind == "grass":
        for (x, a) in ((7, 1.9), (9, 1.3), (8, 1.6)):
            blade(im, x, BASE, a, 4, ramp=ramp)
    elif kind == "spear":
        stem(im, 8, BASE, 8, BASE - 3, ramp[4]); put(im, 8, BASE - 4, ramp[5])
    else:
        stem(im, 8, BASE, 8, BASE - 2, ramp[3])
        leaf(im, 8, BASE - 2, 2.6, 3, 2.2, ramp, vein=False)
        leaf(im, 8, BASE - 2, 0.5, 3, 2.2, ramp, vein=False)
    return selout(im)


def flower(im, x, y, petal, centre, r=1):
    if r <= 1:
        put(im, x - 1, y, petal[0] if isinstance(petal, list) else petal)
        put(im, x + 1, y, petal[-1] if isinstance(petal, list) else petal)
        put(im, x, y - 1, petal[-1] if isinstance(petal, list) else petal)
        put(im, x, y + 1, petal[0] if isinstance(petal, list) else petal)
        put(im, x, y, centre)
    else:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1:
                    put(im, x + dx, y + dy, petal[1] if dx + dy < 0 else petal[0])
        put(im, x, y, centre)


def stake(im, x, top, c=WOOD):
    for y in range(top, BASE + 1):
        put(im, x, y, c[2]); put(im, x + 1, y, c[1])
    put(im, x, top, c[3]); put(im, x + 1, top, c[2])


def fruit(im, x, y, r, ramp, layer=True):
    """A round fruit on its own outlined layer so it pops off the leaves."""
    lay = new(W, H)
    ball(lay, x, y, r, r, ramp)
    im.alpha_composite(selout(lay, 3))


def bottom_edge(im):
    for x in range(1, 15):
        if im.getpixel((x, BASE))[3]:
            put(im, x, BASE + 1, (30, 20, 14, 200))


# ----------------------------------------------------------------- grains

def grain(stage, k):
    """Grass-family field crops in the style of wheat: back row darker, front
    row lit, heads shaped per crop."""
    im = new(W, H)
    ground(im)
    lr = k.get("leaf", G)
    if stage == 0:
        return sprout(im, lr, "grass")
    ripe = stage == 4
    hts = [0, 7, 12, 16, 17][stage]
    hts = int(hts * k.get("tall", 1.0))
    rows = [(2, 0.80, -1, 0), (5, 0.92, 0, 0), (8, 0.98, 0, 0), (11, 0.9, 1, 0), (14, 0.78, 1, 0),
            (3, 0.70, -1, 1), (7, 0.84, 0, 1), (10, 0.80, 1, 1), (13, 0.66, 1, 1)]
    if k.get("sparse"):
        rows = rows[1:4] + rows[5:8]
    S = k.get("straw", STRAW) if ripe else lr[1:]
    head = k.get("head_ripe", GOLD) if ripe else lr
    for (tx, f, lean, depth) in rows:
        h = int(hts * f)
        dark = depth == 0
        bx = 7 + (tx - 7) // 3 + depth
        stem(im, bx, BASE, tx, BASE - h, S[1] if dark else S[2])
        if stage < 3:
            continue
        hx, hy = tx, BASE - h
        style = k["style"]
        if style == "barley":                     # fat 2-row head, nodding when ripe, long awns up
            d = 1 if tx >= 8 else -1
            for j in range(4):
                xx = hx + (d * (j // 2) if ripe else 0)
                yy = hy - 3 + j + (1 if ripe else 0)
                put(im, xx, yy, head[4 - dark] if j % 2 else head[3 - dark])
                put(im, xx + d, yy, head[2 - dark])
                # awns: long whiskers sweeping up from each grain
                for q in range(1, 4):
                    put(im, xx - d * (q // 2), yy - q - 1, head[5 - dark] if q < 3 else head[4 - dark])
        elif style == "oats":                     # loose drooping spikelets on a panicle
            put(im, hx, hy - 1, S[2]); put(im, hx, hy - 2, S[2])
            for (dx, dy) in ((-2, 0), (2, -1), (-1, 2), (1, 1), (-2, -2), (2, 2)):
                put(im, hx + dx, hy + dy, head[4 - dark] if dy < 1 else head[3 - dark])
                put(im, hx + dx, hy + dy + 1, head[2 - dark])
        elif style == "rye":                      # long thin head, upright
            for j in range(5):
                put(im, hx, hy - j, head[4 - dark] if j % 2 else head[3 - dark])
            put(im, hx, hy - 5, head[5 - dark]); put(im, hx + 1, hy - 4, head[2])
        elif style == "rice":                     # panicle bending right over
            d = 1 if tx >= 7 else -1
            for j in range(4):
                put(im, hx + d * (j // 2), hy + j - 1, head[4 - dark] if j % 2 else head[3 - dark])
                put(im, hx + d * (j // 2) + d, hy + j, head[2 - dark] if j > 1 else head[3])
    lr2 = (k.get("straw", STRAW) + [STRAW[3]] * 3) if ripe else lr
    blade(im, 7, BASE - 1, 2.6, 5, droop=0.7, ramp=lr2)
    blade(im, 9, BASE - 1, 0.5, 5, droop=0.7, ramp=lr2)
    if k.get("water"):                            # rice stands in a shallow puddle
        for x in range(2, 14):
            put(im, x, BASE + 1, hexc("6a96b4") if 4 < x < 11 else hexc("587e98"))
        put(im, 5, BASE + 1, hexc("a8d0e8")); put(im, 6, BASE + 1, hexc("a8d0e8"))
    bottom_edge(im)
    return im


# ----------------------------------------------------------------- roots

def frond(im, x, y, ang, ln, ramp):
    """A feathery carrot/parsnip frond: a thin stem with tiny leaflets on
    both sides, lit on the left; it arches out a little at the top."""
    for i in range(int(ln) + 1):
        t = i / max(1, ln)
        a = ang + (0.35 * t * t if math.cos(ang) < -0.05 else -0.35 * t * t if math.cos(ang) > 0.05 else 0)
        px, py = x + math.cos(a) * i, y - math.sin(a) * i
        pt(im, px, py, ramp[3])
        if i >= 2 and i % 2 == 1:
            pt(im, px - 1, py, ramp[5]); pt(im, px + 1, py, ramp[4])
        if i == int(ln):
            pt(im, px, py - 1, ramp[5])


def root(stage, k):
    im = new(W, H)
    ground(im)
    lr = k.get("leaf", G)
    if stage == 0:
        return sprout(im, lr, "grass" if k["style"] in ("onion", "garlic", "leek") else "pair")
    ripe = stage == 4
    size = [0, 0.5, 0.75, 1.0, 1.0][stage]
    style = k["style"]
    if style in ("carrot", "parsnip"):
        n = [0, 3, 5, 7, 7][stage]
        angs = [1.57, 1.95, 1.2, 2.3, 0.85, 1.75, 1.4][:n]
        for a in angs:
            ln = (8 + (2 if a in (1.57, 1.75, 1.4) else 0)) * size + 1
            frond(im, 8, BASE - 1, a, ln, lr)
    elif style in ("radish", "beet", "mangel", "sugar_beet"):
        n = [0, 3, 4, 5, 5][stage]
        big = {"radish": 4, "beet": 6, "mangel": 8, "sugar_beet": 8}[style]
        angs = [1.57, 2.3, 0.85, 2.8, 0.35][:n]
        for a in angs:
            ln = big * size + 1
            leaf(im, 8, BASE - 2, a, ln, ln * 0.6, lr)
            if k.get("vein"):                    # red stems/veins on beets
                for i in range(1, int(ln * 0.7)):
                    pt(im, 8 + math.cos(a) * i, BASE - 2 - math.sin(a) * i, k["vein"])
    elif style in ("onion", "garlic", "leek"):
        n = [0, 3, 4, 5, 6][stage]
        lean = [0, -1, 1, -2, 2, 0]
        for i in range(n):
            h = int(([0, 6, 10, 13, 13][stage]) * (1.0 - abs(lean[i]) * 0.12))
            x0 = 8 + (lean[i] // 2 if style != "leek" else 0)
            for j in range(h):
                dx = round(lean[i] * (j / h) ** 2 * 2)
                c = lr[5] if lean[i] <= 0 else lr[4]
                if style in ("garlic", "leek") and j > h * 0.5:
                    c = lr[4] if lean[i] <= 0 else lr[3]
                put(im, x0 + dx, BASE - 2 - j, c)
                if style == "leek" and j < h * 0.7:
                    put(im, x0 + dx + (1 if lean[i] >= 0 else -1), BASE - 2 - j, lr[3])
            if ripe and style == "onion":         # tops start to flop when the bulb is ready
                put(im, x0 + lean[i] * 2 + (1 if lean[i] >= 0 else -1), BASE - 2 - h + 1, DRY[4])
        if style == "leek":                        # tall white shank
            sh = [0, 3, 5, 7, 7][stage]
            for j in range(sh):
                put(im, 7, BASE - j, hexc("e8ecd8") if j < sh - 2 else hexc("c8dca0"))
                put(im, 8, BASE - j, hexc("c8ccb8") if j < sh - 2 else hexc("a8c080"))
                put(im, 9, BASE - j, hexc("a8ac98"))
    im = selout(im)
    if stage >= 3:
        # the shoulder of the root shows above the soil; fully when ripe
        rc = k.get("root")
        if rc:
            lay = new(W, H)
            if style in ("carrot", "parsnip"):
                w = 2.7 if ripe else 1.8
                ball(lay, 8, BASE - 0.8, w, 2.0 if ripe else 1.2, rc)
            elif style in ("radish", "beet", "mangel", "sugar_beet"):
                r = {"radish": 2.3, "beet": 2.8, "mangel": 3.6, "sugar_beet": 3.4}[style] * (1.0 if ripe else 0.7)
                ball(lay, 8, BASE - r * 0.55, r, r * 0.85, rc)
                if style == "radish" and ripe:
                    put(lay, 8, BASE + 1, rc[1])
            elif style in ("onion", "garlic"):
                r = 3.0 if ripe else 2.0
                ball(lay, 8, BASE - r * 0.6, r, r * 0.8, rc)
                if style == "garlic":
                    put(lay, 7, BASE - 2, rc[1]); put(lay, 9, BASE - 2, rc[1])   # cloves
            if lay.getbbox():
                lay = selout(lay, 3)
                im.alpha_composite(lay)
                # leaves sprout from the top of the root
                stem(im, 8, BASE - 3, 8, BASE - 4, lr[3])
    return im


# ----------------------------------------------------------------- leafy greens

def cabbage(stage, k):
    """Wide wrapper leaves flat on the ground, a pale round head in the
    middle that swells as it grows."""
    im = new(W, H)
    ground(im, 6)
    lr = k.get("leaf", BLUEG)
    if stage == 0:
        return sprout(im, lr)
    r = [0, 3.5, 5, 6.2, 6.6][stage]
    for (a, s) in ((3.0, 1.0), (0.15, 1.0), (2.45, 0.9), (0.7, 0.9)):
        leaf(im, 8, BASE - 2, a, r, r * 0.95 * s, lr)
    im = selout(im)
    if stage >= 2:
        hr = [0, 0, 2.6, 3.6, 4.4][stage]
        head = [mix(c, hexc("d8ecb8"), 0.35) for c in lr]
        lay = new(W, H)
        ball(lay, 8, BASE - hr - 0.5, hr, hr * 0.92, head[1:])
        cy = BASE - hr - 0.5
        # the edge of a wrapping leaf curling across the head
        for x in range(int(8 - hr) + 1, int(8 + hr * 0.3)):
            put(lay, x, int(cy + hr * 0.15 + (x - 8) * 0.3), head[2])
        put(lay, 8, int(cy - hr * 0.4), head[5] if len(head) > 5 else head[4])
        im.alpha_composite(selout(lay, 3))
    return im


def kale(stage, k):
    """A fan of tall, ruffled blue-green leaves on short stalks."""
    im = new(W, H)
    ground(im)
    lr = k.get("leaf", R("142420", "1d382e", "28503c", "386a4c", "4c8660", "68a078", "8cbc96"))
    if stage == 0:
        return sprout(im, lr)
    n = [0, 3, 4, 5, 6][stage]
    s = [0, 0.55, 0.8, 1.0, 1.05][stage]
    angs = [(1.57, 11), (2.15, 10), (1.0, 10), (2.65, 8), (0.5, 8), (1.85, 9)][:n]
    for (a, ln) in angs:
        L = ln * s
        stem(im, 8, BASE, round(8 + math.cos(a) * 3), round(BASE - math.sin(a) * 3), lr[3])
        leaf(im, 8 + math.cos(a) * 2, BASE - math.sin(a) * 2, a, L, L * 0.55, lr)
    # ruffled rims: light notches along the top edge of each leaf
    for y in range(1, BASE):
        for x in range(1, W - 1):
            if get(im, x, y)[3] and not get(im, x, y - 1)[3] and (x + y) % 2 == 0:
                put(im, x, y - 1, lr[5])
                put(im, x, y, lr[3])
    if stage == 4:
        for (x, y) in ((6, BASE - 9), (10, BASE - 8), (8, BASE - 13)):
            if get(im, x, y)[3]:
                put(im, x, y, hexc("7a6aa8"))      # winter frost-purple veins
    return selout(im)


# ----------------------------------------------------------------- vines on stakes

def vine(stage, k):
    """Climbers: a stake (or trellis), the vine winding up it, leaves, and
    pods/fruit hanging when mature."""
    im = new(W, H)
    ground(im)
    lr = k.get("leaf", G)
    if stage == 0:
        return sprout(im, lr)
    style = k["style"]
    h = [0, 8, 14, 20, 20][stage]
    top = BASE - 21
    if style == "trellis":                         # grapes: two posts and a rail
        stake(im, 2, top + 2); stake(im, 13, top + 2)
        for x in range(2, 15):
            put(im, x, top + 3, WOOD[3]); put(im, x, top + 4, WOOD[1])
    elif style != "low":
        stake(im, 7, top)
        if style == "tall":                        # hops climb a twine
            for y in range(top - 1, BASE, 3):
                put(im, 9, y, TWINE)
    if style == "low":                             # field peas sprawl
        for (a, l) in ((2.8, 6), (0.3, 6), (2.2, 6), (0.9, 6), (1.57, 5))[: stage + 1]:
            stem(im, 8, BASE - 1, int(8 + math.cos(a) * l), int(BASE - 1 - math.sin(a) * l * 0.8), lr[3])
        leaves = [(4, BASE - 3), (12, BASE - 3), (6, BASE - 6), (10, BASE - 6), (8, BASE - 8)]
    else:
        # the vine winds up round the stake
        for j in range(h):
            dx = round(math.sin(j * 0.9) * 2)
            put(im, 8 + dx, BASE - j, lr[3] if dx >= 0 else lr[4])
        leaves = [(5, BASE - 3), (11, BASE - 6), (5, BASE - 9), (11, BASE - 12), (5, BASE - 15), (11, BASE - 18), (8, BASE - 20)]
        leaves = [l for l in leaves if l[1] >= BASE - h]
    shape = k.get("leaf_shape", "oval")
    for i, (x, y) in enumerate(leaves):
        a = 2.6 if x < 8 else 0.55
        if shape == "broad":                       # cucumber / grape / hops: broad lobed
            leaf(im, 8 if style != "low" else x, y, a, 4.5, 4.4, lr)
        else:
            leaf(im, 8 if style != "low" else x, y, a, 3.5, 2.6, lr)
    if stage == 2 and k.get("flower"):
        for (x, y) in leaves[1:3]:
            flower(im, x + (1 if x > 8 else -1), y - 1, k["flower"], hexc("f8e070"))
    im = selout(im)
    if stage >= 3:
        ripe = stage == 4
        hang = k["hang"]
        # produce hangs just outside the leaves on short stalks, on its own
        # outlined layer, so it always reads against the foliage
        spots = [(2, BASE - 8), (13, BASE - 11), (2, BASE - 15), (13, BASE - 18), (3, BASE - 3)]
        if style == "low":
            spots = [(3, BASE - 4), (12, BASE - 5), (8, BASE - 9)]
        if style == "trellis":
            spots = [(4, BASE - 15), (8, BASE - 13), (12, BASE - 15)]
        for i, (x, y) in enumerate(spots):
            if not ripe and i % 2:
                continue
            if style in ("stake", "tall"):
                sx = 7 if x < 8 else 9
                stem(im, sx, y - 2, x + (1 if x < 8 else 0), y - 1, lr[3])
            lay = new(W, H)
            if hang == "pod":                      # peas / beans: a plump pod hanging down
                c = k["pod"] if ripe else [mix(q, hexc("d8ec9a"), 0.25) for q in lr]
                L = 6 if k.get("long") else 5
                if style == "low":                 # field peas: dry pods lying on the leaves
                    for j in range(L):
                        put(lay, x + j - 2, y, c[5] if j % 2 else c[4]); put(lay, x + j - 2, y + 1, c[2])
                else:
                    for j in range(L):
                        put(lay, x, y + j, c[5] if j < L - 1 else c[4]); put(lay, x + 1, y + j, c[3])
                    if not k.get("long"):
                        for j in (1, 3):
                            put(lay, x, y + j, c[6] if len(c) > 6 else c[5])   # peas bulging in the pod
                    put(lay, x + (1 if x < 8 else 0), y + L, c[2])
            elif hang == "fruit":                  # tomato
                ball(lay, x + 0.5, y + 1.5, 1.9, 1.8, k["fruit"] if ripe else R("2e5a26", "4a7e34", "6a9e44", "8cbc5a", "b0d880"))
                put(lay, x, y - 1, lr[3]); put(lay, x + 1, y - 1, lr[4])
            elif hang == "cuke":                   # cucumber: long, bumpy, pale spines
                c = k["fruit"]
                L = 6 if ripe else 4
                for j in range(L):
                    put(lay, x, y + j, c[4]); put(lay, x + 1, y + j, c[3] if j % 2 else c[2])
                    if j % 2:
                        put(lay, x, y + j, hexc("d8ecb0"))
                put(lay, x, y + L, c[2]); put(lay, x + 1, y + L, c[1])
                if not ripe:
                    put(lay, x, y + L + 1, hexc("f0d040"))
            elif hang == "cone":                   # hops: papery green cones
                c = k["fruit"]
                for j in range(4):
                    put(lay, x, y + j, c[4] if j % 2 else c[3]); put(lay, x + 1, y + j, c[2] if j % 2 else c[3])
                put(lay, x, y + 4, c[2])
            elif hang == "bunch":                  # grapes
                c = k["fruit"] if ripe else R("2e4a26", "4a7034", "6a9444", "8cb45a", "b0d480")
                rows = [(0, 4), (0, 4), (0, 3), (1, 2), (1, 1)]
                for j, (o, n) in enumerate(rows):
                    for q in range(n):
                        put(lay, x - 1 + o + q, y + j, c[3] if (q + j) % 2 else c[4])
                put(lay, x, y - 1, WOOD[2])
                put(lay, x - 1, y, c[5] if len(c) > 5 else c[4])
            im.alpha_composite(selout(lay, 3))
    return im


# ----------------------------------------------------------------- pole beans and tomatoes
# (Dec 18, Alex: beans and tomatoes must hang naturally, at angles, lots of
# beans, and not look like corn.) Leaves and fruit are small hand-drawn
# stamps placed by hand per stage, so every frame has air between parts.

# bean leaflet, drooping to the right (mirrored for the left), lit from above
BLEAF = ["..oo..",
         ".ohlo.",
         "ohllmo",
         "omlmdo",
         ".omddo",
         "..oo.o"]
# smaller leaflet for young growth and the vine tip
BLEAF_S = [".oo.",
           "ohlo",
           "omdo",
           ".oo."]
# tomato leaf: cut, toothed, drooping
TLEAF = [".o.oo.",
         "ohollo",
         "omlmmo",
         ".odmdo",
         "..o.o."]
TLEAF_S = [".oo.",
           "ohlo",
           "omdo",
           "..o."]


def stamp(im, rows, x, y, cols, flip=False):
    for j, r in enumerate(rows):
        if flip:
            r = r[::-1]
        for i, ch in enumerate(r):
            if ch in cols:
                put(im, x + i, y + j, cols[ch])


def leafcols(lr):
    return {"o": lr[0], "d": lr[2], "m": lr[3], "l": lr[4], "h": lr[5]}


def pole(im, x, top):
    for y in range(top, BASE + 1):
        put(im, x, y, WOOD[3]); put(im, x + 1, y, WOOD[1])
    put(im, x, top, WOOD[4]); put(im, x + 1, top, WOOD[2])


def pod(im, x0, y0, L, c, lean, dark):
    """A slim bean pod hanging from (x0, y0): 1 px wide, lit top, darker tip,
    a dark pixel to its right so it stands off the leaves behind it."""
    pts = []
    for t in range(L):
        x = x0 + lean * t + (0.06 * t * t if lean > 0 else -0.06 * t * t if lean < 0 else 0)
        pts.append((int(round(x)), y0 + t))
    put(im, x0, y0 - 1, c[3])
    for t, (x, y) in enumerate(pts):
        if y >= BASE - 1:
            break
        put(im, x, y, c[3] if t == L - 1 else c[5] if t < 2 else c[4])
    for t, (x, y) in enumerate(pts):
        if y >= BASE - 1:
            break
        if (x + 1, y) not in pts:
            put(im, x + 1, y, dark)
    x, y = pts[min(len(pts), BASE - 1 - y0) - 1]
    put(im, x, y + 1, dark)


# where things go, per stage: (x, y, flip, small)
BEAN_LEAVES = {
    1: [(9, 17, False, 0), (3, 19, True, 0), (8, 14, False, 1)],
    2: [(9, 17, False, 0), (2, 19, True, 0), (1, 12, True, 0), (9, 11, False, 0), (7, 8, False, 1)],
    3: [(9, 18, False, 0), (1, 19, True, 0), (1, 12, True, 0), (10, 11, False, 0),
        (2, 5, True, 0), (9, 4, False, 0), (5, 15, True, 1), (9, 0, False, 1)],
}
BEAN_LEAVES[4] = BEAN_LEAVES[3]
BEAN_PODS = {
    3: [(2, 9, 4), (11, 8, 4), (4, 16, 4), (14, 15, 3), (13, 2, 3)],
    4: [(2, 9, 7), (5, 9, 6), (11, 8, 7), (14, 8, 6), (1, 16, 6), (4, 16, 6), (11, 15, 6), (14, 15, 5), (10, 2, 5), (13, 2, 5), (7, 12, 5), (8, 18, 4), (6, 4, 4), (15, 3, 4)],
}


def pole_bean(stage, k):
    im = new(W, H)
    ground(im)
    lr = k.get("leaf", DEEP)
    if stage == 0:
        return sprout(im, lr)
    top = 1
    pole(im, 7, top)
    h = [0, 10, 17, 24, 24][stage]
    lay = new(W, H)
    # vine twining round the pole: shows on the front side only
    for j in range(h):
        s = math.sin(j * 0.8)
        if s > -0.2:
            put(lay, 7 + (1 if s > 0.5 else 0), BASE - j, lr[4] if s > 0.5 else lr[3])
    for (x, y, flip, small) in BEAN_LEAVES[stage]:
        stamp(lay, BLEAF_S if small else BLEAF, x, y, leafcols(lr), flip)
    im.alpha_composite(lay)
    if stage == 2:
        for (x, y) in ((4, 17), (11, 15), (5, 10)):
            flower(im, x, y, k["flower"], hexc("f8e070"))
    if stage >= 3:
        c = k["pod"] if stage == 4 else [mix(q, hexc("d8ec9a"), 0.25) for q in G]
        for i, (x, y, L) in enumerate(BEAN_PODS[stage]):
            lean = (-0.35, 0.3, 0.0, 0.2, -0.25)[i % 5] if stage == 4 else (0.25 if x > 7 else -0.2)
            pod(im, x, y, L, c, lean, lr[0])
    return im


TOM_LEAVES = {
    1: [(1, 19, True, 0), (9, 18, False, 0), (6, 15, False, 1)],
    2: [(0, 19, True, 0), (10, 18, False, 0), (1, 13, True, 0), (9, 12, False, 0), (6, 9, False, 1)],
    3: [(0, 19, True, 0), (10, 19, False, 0), (0, 12, True, 0), (10, 12, False, 0),
        (3, 7, True, 0), (8, 6, False, 0), (5, 3, False, 1), (5, 15, True, 1)],
}
TOM_LEAVES[4] = TOM_LEAVES[3]
# trusses: stalk start, kink, then fruit centres and radii
TRUSSES = [((7, 11), (4, 13), [(2.5, 15.5, 1.5), (4.5, 18.0, 1.9), (1.8, 19.5, 1.5)]),
           ((9, 8), (12, 10), [(13.0, 12.5, 1.9), (10.6, 14.0, 1.5)]),
           ((9, 15), (12, 17), [(13.2, 19.5, 1.5), (11.0, 21.0, 1.5)])]
TOM_BIG = [".gGg.",
           "hhrrm",
           "hrrrm",
           "rrrmd",
           ".mdd."]
TOM_SMALL = [".g.",
             "hrm",
             "rmd",
             ".d."]
ORANGE = R("5a1e08", "a04414", "d8701e", "f0a040", "fcd080")
GREENF = R("1e4020", "3a6a2c", "5a8e3a", "84b450", "b0d880")


def tomato_plant(stage, k):
    im = new(W, H)
    ground(im, 6)
    lr = G
    if stage == 0:
        return sprout(im, lr)
    top = BASE - 21
    pole(im, 8, top)
    h = [0, 8, 14, 20, 20][stage]
    lay = new(W, H)
    for j in range(h):
        x = 7 if (j // 4) % 2 else 8
        put(lay, x, BASE - j, lr[2])
        if j % 7 == 5:
            put(lay, 8, BASE - j, TWINE); put(lay, 9, BASE - j, TWINE)
    # side branches out to each leaf
    for (x, y, flip, small) in TOM_LEAVES[stage]:
        tx = x + (4 if flip else 1)
        ty = y + 2
        n = abs(tx - 8)
        for t in range(n + 1):
            put(lay, 8 + (tx - 8) * t // max(1, n), ty + (1 if t == n // 2 else 0) - 1, lr[2])
    for (x, y, flip, small) in TOM_LEAVES[stage]:
        stamp(lay, TLEAF_S if small else TLEAF, x, y, leafcols(lr), flip)
    im.alpha_composite(lay)
    if stage == 2:
        for (x, y) in ((5, 12), (11, 16), (10, 10)):
            put(im, x, y, k["flower"][1]); put(im, x + 1, y + 1, k["flower"][0])
    if stage >= 3:
        for ti, ((sx, sy), (kx, ky), fr) in enumerate(TRUSSES):
            tl = new(W, H)
            n = max(abs(kx - sx), abs(ky - sy))
            for t in range(n + 1):
                put(tl, sx + (kx - sx) * t // n, sy + (ky - sy) * t // n, lr[3])
            for fi, (fx, fy, r) in enumerate(fr):
                put(tl, kx + (1 if fx > kx else -1 if fx < kx - 0.5 else 0), ky + 1, lr[3])
                if stage == 3:
                    ramp = GREENF
                else:
                    ramp = k["fruit"]
                    if (ti, fi) == (0, 2):
                        ramp = ORANGE
                    if (ti, fi) == (2, 1):
                        ramp = GREENF
                big = r >= 1.8 and stage == 4
                st = TOM_BIG if big else TOM_SMALL
                fc = {"g": lr[4], "G": lr[3], "h": ramp[3], "r": ramp[2], "m": ramp[1], "d": ramp[0]}
                stamp(tl, st, int(round(fx)) - (2 if big else 1), int(round(fy)) - (2 if big else 1), fc)
            im.alpha_composite(selout(tl, 3))
    return im



# ----------------------------------------------------------------- bushes and berries

def bush(stage, k):
    im = new(W, H)
    ground(im, 6)
    lr = k.get("leaf", G)
    if stage == 0:
        return sprout(im, lr)
    style = k["style"]
    if style == "canes":                           # raspberry: arching canes
        n = [0, 2, 3, 4, 4][stage]
        for (dx, h, lean) in ((-2, 16, -3), (1, 18, 2), (-1, 13, -1), (3, 14, 4))[:n]:
            hh = int(h * [0, 0.5, 0.75, 1, 1][stage])
            for j in range(hh):
                put(im, 8 + dx + round(lean * (j / max(1, hh)) ** 2), BASE - j, WOOD[2] if j < hh * 0.4 else lr[3])
            for j in range(3, hh, 3):
                x = 8 + dx + round(lean * (j / hh) ** 2)
                leaf(im, x, BASE - j, 2.6 if (j // 3) % 2 else 0.5, 3, 2.6, lr)
    else:
        r = [0, 3, 4.5, 5.5, 5.8][stage] * k.get("size", 1.0)
        cy = BASE - r * 0.85
        if False:
            pass
        else:
            for (dx, dy, s) in ((-3, 1, 0.7), (3, 1, 0.7), (0, -2, 0.75), (-1.5, -1, 0.6), (1.5, 0, 0.6)):
                ball(im, 8 + dx * r / 5, cy + dy * r / 5, r * s, r * s * 0.8, lr[1:])
        # leaf texture: small light leaf tips
        rng = random.Random(stage * 7 + len(style))
        for _ in range(int(r * 4)):
            x, y = rng.randrange(W), rng.randrange(BASE)
            if get(im, x, y)[3] and get(im, x - 1, y - 1)[3] == 0 and x > 0 and y > 0:
                put(im, x, y, lr[5])
        if style == "tea" and stage >= 3:          # fresh pale two-leaves-and-a-bud tips to pick
            for x in range(2, 15):
                for y in range(BASE):
                    if get(im, x, y)[3]:
                        if (x * 3 + stage) % 4 == 0 or (stage == 4 and x % 3 == 0):
                            put(im, x, y, hexc("b8e070")); put(im, x, y - 1, hexc("d8f098"))
                        break
        if style == "low":
            stem(im, 8, BASE, 8, BASE - 1, WOOD[2])
    if stage == 2 and k.get("flower"):
        for (x, y) in ((5, BASE - 6), (11, BASE - 5), (8, BASE - 9)):
            flower(im, x, y, k["flower"], hexc("f8e070"))
    im = selout(im)
    if stage >= 3 and k.get("berry"):
        ripe = stage == 4
        c = k["berry"] if ripe else k.get("unripe", R("3a5a26", "5a8a34", "8ab44a", "b8d870", "e0f0b0"))
        spots = k.get("spots", [(4, BASE - 5), (6, BASE - 9), (10, BASE - 8), (12, BASE - 4), (8, BASE - 3), (9, BASE - 11), (3, BASE - 8)])
        for i, (x, y) in enumerate(spots):
            if not ripe and i % 2:
                continue
            lay = new(W, H)
            if k.get("berry_size", 1) >= 2:
                ball(lay, x, y, 1.6, 1.5, c)
            else:
                put(lay, x, y, c[3]); put(lay, x + 1, y, c[2]); put(lay, x, y + 1, c[2]); put(lay, x + 1, y + 1, c[1])
                put(lay, x, y, c[4])
            im.alpha_composite(selout(lay, 2))
    return im


def strawberry(stage, k):
    im = new(W, H)
    ground(im, 6)
    lr = G
    if stage == 0:
        return sprout(im, lr)
    n = [0, 3, 5, 7, 7][stage]
    spots = [(8, BASE - 5, 1.57), (4, BASE - 3, 2.5), (12, BASE - 3, 0.6), (6, BASE - 7, 2.0), (10, BASE - 7, 1.1), (2, BASE - 1, 2.9), (14, BASE - 1, 0.2)]
    for (x, y, a) in spots[:n]:
        stem(im, 8, BASE, x, y + 1, lr[3])
        for da in (-0.7, 0, 0.7):                 # trifoliate leaf
            leaf(im, x, y + 1, a + da, 2.6, 2.4, lr)
    if stage == 2:
        flower(im, 5, BASE - 1, [hexc("e8e4f0"), hexc("ffffff")], hexc("f8d040"))
        flower(im, 11, BASE - 2, [hexc("e8e4f0"), hexc("ffffff")], hexc("f8d040"))
    im = selout(im)
    if stage >= 3:
        ripe = stage == 4
        c = R("5a0e14", "9a1a22", "d42a32", "f05048", "ff8a78") if ripe else R("6a7a3a", "9aaa54", "c4cc7a", "e4e8a8", "f8f8d8")
        for (x, y) in ((4, BASE - 1), (11, BASE - 1), (8, BASE)) if ripe else ((4, BASE - 1), (11, BASE - 1)):
            lay = new(W, H)
            for (dx, dy, i) in ((0, 0, 3), (1, 0, 2), (0, 1, 2), (1, 1, 1), (-1, 0, 3), (0, -1, 4), (0, 2, 1)):
                put(lay, x + dx, y + dy - 1, c[i])
            put(lay, x, y - 2, G[4]); put(lay, x - 1, y - 2, G[3]); put(lay, x + 1, y - 2, G[3])
            put(lay, x, y, hexc("f8e8a0") if ripe else c[4])   # seed fleck
            im.alpha_composite(selout(lay, 3))
    return im


# ----------------------------------------------------------------- ground fruit

def melon(stage, k):
    im = new(W, H)
    ground(im, 7)
    if stage == 0:
        return sprout(im, G)
    for x in range(2, 15):
        put(im, x, BASE - (1 if x in (4, 11) else 0), G[2])
    put(im, 14, BASE - 1, G[3]); put(im, 15, BASE - 2, G[3])
    from crops2 import big_leaf
    for (x, y, r) in [(5, BASE - 4, 3.4), (11, BASE - 5, 3.6), (8, BASE - 8, 3.2)][: min(3, stage + 1)]:
        big_leaf(im, x, y, r)
    if stage == 2:
        flower(im, 9, BASE - 2, [hexc("f0c030"), hexc("f8e060")], hexc("e8a020"))
    if stage >= 3:
        ripe = stage == 4
        lay = new(W, H)
        if k["style"] == "melon":
            rx, ry = (5.0, 3.8) if ripe else (3.4, 2.6)
            c = k["fruit"] if ripe else R("2a4a20", "3e6a2a", "5a8a3a", "7aaa4a", "a0c870")
            cx, cy = 8, BASE - ry + 0.5
            ball(lay, cx, cy, rx, ry, c)
            for y in range(int(cy - ry), int(cy + ry) + 1):   # stripes
                for x in range(int(cx - rx), int(cx + rx) + 1):
                    if lay.getpixel((x, y))[3] and (x + (y // 2)) % 3 == 0:
                        put(lay, x, y, mix(get(lay, x, y), c[0], 0.45))
        else:                                      # squash: a yellow crookneck / butternut
            c = k["fruit"] if ripe else R("4a6a2a", "6a8a34", "8aaa44", "b0c860", "d0e090")
            s = 1.0 if ripe else 0.7
            ball(lay, 9, BASE - 2.5 * s, 3.0 * s, 2.6 * s, c)
            ball(lay, 6, BASE - 2.0 * s, 2.2 * s, 1.6 * s, c)
            put(lay, 11, BASE - int(5 * s), WOOD[2])
        im = selout(im)
        im.alpha_composite(selout(lay, 3))
        return im
    return selout(im)


# ----------------------------------------------------------------- flowers and herbs

def herb(stage, k):
    """Upright leafy plants topped with flowers when ripe (sunflower, rapeseed,
    weld, woad, lavender, chamomile, flax, buckwheat, indigo, madder, hemp,
    alfalfa, clover, saffron)."""
    im = new(W, H)
    ground(im)
    lr = k.get("leaf", G)
    style = k["style"]
    if stage == 0:
        return sprout(im, lr, "grass" if style in ("lavender", "saffron", "flax") else "pair")
    ripe = stage == 4
    tall = k.get("tall", 1.0)
    h = int([0, 6, 11, 16, 18][stage] * tall)
    fc = k.get("petal")
    cc = k.get("centre", hexc("f8e070"))
    if style == "sunflower":
        stem(im, 8, BASE, 8, BASE - h, lr[3], lr[2])
        for j in range(3, h - 2, 3):
            leaf(im, 8 if (j // 3) % 2 else 9, BASE - j, 2.7 if (j // 3) % 2 else 0.45, 4.5, 3.4, lr)
        im = selout(im)
        if stage >= 3:
            lay = new(W, H)
            y = BASE - h - 1
            r = 3 if ripe else 2
            for a in range(16):                    # ring of petals
                t = a / 16 * math.tau
                put(lay, round(8 + math.cos(t) * (r + 1)), round(y + math.sin(t) * (r + 1)), fc[2] if a % 2 else fc[1])
                put(lay, round(8 + math.cos(t) * r), round(y + math.sin(t) * r), fc[1])
            ball(lay, 8, y, r - 0.6, r - 0.6, R("2a160c", "4a2a14", "6a4020", "8a5a2c"))
            im.alpha_composite(selout(lay, 3))
        return im
    if style == "spikes":                          # lavender / weld / woad tall spires from a mound
        if k.get("basal") == "rosette":            # weld: a flat rosette of long leaves
            for a in (2.95, 0.2, 2.5, 0.65)[: stage + 1]:
                leaf(im, 8, BASE - 1, a, 3 + stage, 2.2, lr)
        else:                                      # lavender: a dense clump of narrow grey leaves
            for (x, a, l) in ((5, 2.2, 4), (11, 0.9, 4), (7, 1.85, 5), (9, 1.3, 5), (8, 1.6, 4), (4, 2.6, 3), (12, 0.5, 3))[: stage + 3]:
                blade(im, x, BASE, a, l + stage * 0.5, droop=0.2, ramp=lr)
        n = [0, 0, 3, 5, 6][stage]
        for i in range(n):
            x = 3 + i * 2 + (1 if i % 2 else 0)
            sh = int((h - 4) * (0.75 + 0.25 * ((i * 7) % 3) / 2))
            stem(im, 8 + (x - 8) // 3, BASE - 2, x, BASE - 3 - sh, lr[3])
            if stage >= 3:
                c = fc if ripe else lr
                for j in range(k.get("spike", 4)):
                    put(im, x, BASE - 3 - sh - j, c[2] if j % 2 else c[1] if not ripe else c[2])
                    if ripe and j % 2 == 0:
                        put(im, x + 1, BASE - 3 - sh - j, c[1])
                put(im, x, BASE - 3 - sh - k.get("spike", 4), c[2] if ripe else lr[4])
        bottom_edge(im)
        return im
    if style in ("daisy", "clusters", "bells", "pea_flowers", "balls", "crocus"):
        rng = random.Random(len(style) * 13 + int(tall * 10))
        sc = k.get("stem", lr[3])
        basal = k.get("basal")
        # basal leaves first (behind the stems)
        if basal == "rosette":
            for a in (2.9, 0.25, 2.3, 0.85)[: stage + 1]:
                leaf(im, 8, BASE - 1, a, 3 + stage * 0.7, 2.4 + stage * 0.3, lr)
        elif basal == "grass":
            for (x, a) in ((7, 1.95), (9, 1.2), (8, 1.6), (6, 2.3), (10, 0.85))[: stage + 2]:
                blade(im, x, BASE, a, 3 + stage * 1.3, droop=0.4, ramp=lr)
        elif basal == "trefoil":
            for (x, y) in ((4, BASE - 2), (12, BASE - 2), (8, BASE - 4), (6, BASE - 6), (10, BASE - 6), (8, BASE - 1))[: stage + 2]:
                for (dx, dy, c) in ((0, 0, 4), (1, 0, 5), (-1, 0, 4), (0, -1, 5), (0, 1, 3)):
                    put(im, x + dx, y + dy, lr[c])
                put(im, x, y, lr[6] if len(lr) > 6 else lr[5])
        # thin stems, fanning out, each with tiny alternate leaflets
        n = [0, 2, 3, 5, 5][stage] if style != "crocus" else 0
        xs = [8, 4, 12, 6, 10]
        tops = []
        for i in range(n):
            x = xs[i]
            sh = int(h * (1.0 - 0.12 * (abs(x - 8) / 3)) * (0.9 + 0.1 * ((i * 5) % 3)))
            bx = 8 + (x - 8) // 4
            prev = None
            for j in range(sh + 1):
                t = j / max(1, sh)
                xx = round(bx + (x - bx) * t ** 1.4)
                yy = BASE - j
                put(im, xx, yy, sc)
                if k.get("leaflets", "pair") != "none" and 2 <= j < sh - 1 and j % 3 == 0:
                    side = 1 if (j // 3 + i) % 2 else -1
                    c1, c2 = (lr[5], lr[4]) if side < 0 else (lr[4], lr[3])
                    if k.get("leaflets") == "whorl":   # madder: star of leaves round the stem
                        put(im, xx - 1, yy, c1); put(im, xx + 1, yy, c2); put(im, xx - 2, yy + 1, c1); put(im, xx + 2, yy + 1, c2)
                    else:
                        put(im, xx + side, yy, c1); put(im, xx + 2 * side, yy - 1, c2)
            tops.append((round(x), BASE - sh))
        if style == "crocus":                      # saffron: low crocus cups among grassy leaves
            tops = [(5, BASE - 4), (10, BASE - 5), (8, BASE - 3)][: max(0, stage - 1)]
        # airy plants get no full outline (it would fill the gaps between
        # stems); just a dark line where they meet the soil
        bottom_edge(im)
        if stage >= 3 or (style == "crocus" and stage >= 2):
            for i, (x, y) in enumerate(tops):
                if not ripe and style != "crocus":
                    # buds: a couple of small pixels, no outline
                    put(im, x, y, lr[5]); put(im, x, y - 1, lr[4] if i % 2 else fc[0] if isinstance(fc, list) else lr[4])
                    continue
                lay = new(W, H)
                c = fc
                if style == "daisy":               # chamomile / flax: one open flower per stem
                    if ripe or i == 0:
                        flower(lay, x, y, c, cc)
                    else:
                        put(lay, x, y, lr[5]); put(lay, x, y - 1, lr[4])
                elif style == "clusters":          # rapeseed, buckwheat, woad: a branching head of tiny flowers
                    cl = c if ripe else [lr[3], lr[4], lr[5]]
                    # a loose, roundish head of tiny flowers: lit top-left, shaded bottom-right
                    for (dx, dy) in ((0, 0), (-1, 0), (1, 0), (0, -1), (-1, -1), (1, -1), (0, -2), (-1, 1), (1, 1)):
                        q = 2 if dx + dy < 0 else 1 if dx + dy == 0 else 0
                        put(lay, x + dx, y + dy, cl[q])
                    put(lay, x - 1, y - 2, cl[2]); put(lay, x + 2, y, cl[0])
                elif style == "pea_flowers":       # alfalfa / indigo: short spikes of small pea flowers
                    for j in range(3):
                        put(lay, x, y - j, c[1 + j % 2] if ripe else lr[5]); put(lay, x + 1, y - j + 1, c[0] if ripe else lr[4])
                elif style == "balls":             # clover heads on short stems
                    ball(lay, x, y, 1.6, 1.5, c if ripe else lr)
                elif style == "bells":             # madder: tiny pale yellow stars
                    put(lay, x, y, c[1]); put(lay, x + 1, y + 1, c[0]); put(lay, x - 1, y + 1, c[0])
                elif style == "crocus":            # saffron: violet cup with red threads
                    for (dx, dy, q) in ((0, 0, 1), (-1, 0, 0), (1, 0, 1), (0, -1, 1), (-1, -1, 0), (1, -1, 1), (0, 1, 0)):
                        put(lay, x + dx, y + dy, c[q])
                    if ripe:
                        put(lay, x, y - 2, cc); put(lay, x + 1, y - 2, cc); put(lay, x - 1, y - 2, cc)
                if lay.getbbox():
                    im.alpha_composite(selout(lay, 3))
        if ripe and k.get("show_root"):            # madder: red root pulled up a little
            lay = new(W, H)
            for (x, y) in ((6, BASE), (7, BASE + 1), (9, BASE), (10, BASE + 1), (8, BASE)):
                put(lay, x, y, k["show_root"][1]); put(lay, x, y - 1, k["show_root"][2])
            im.alpha_composite(selout(lay, 3))
        return im
    if style == "hemp":                            # one tall stalk with fan-shaped leaves
        stem(im, 8, BASE, 8, BASE - h, lr[3])
        for n_, j in enumerate(range(3, h - 2, 4)):
            y = BASE - j
            side = -1 if n_ % 2 == 0 else 1
            cx, cy = 8 + side * 3, y - 1
            stem(im, 8, y, cx, cy, lr[3])                  # leaf stalk
            for (a, l) in ((0.15, 3), (0.8, 3), (1.57, 3), (2.35, 3), (3.0, 3)):   # five fingers
                aa = a if side > 0 else math.pi - a
                for q in range(1, l + 1):
                    c = lr[5] if q < l else lr[4]
                    if side > 0:
                        c = lr[4] if q < l else lr[3]
                    pt(im, cx + math.cos(aa) * q, cy - math.sin(aa) * q * 0.8, c)
        if stage >= 3:
            c = R("4a5a22", "6a7a30", "8a9a40", "aabb58") if ripe else lr
            for j in range(4):
                put(im, 8, BASE - h - j, c[2] if j % 2 else c[3]); put(im, 9, BASE - h - j + 1, c[1])
                put(im, 7, BASE - h - j + 2, c[1])
        bottom_edge(im)
        return im
    return selout(im)


def asparagus(stage, k):
    im = new(W, H)
    ground(im, 6)
    lr = R("1e3a20", "2e5a2a", "467a36", "609a44", "82b456", "a8cc78", "d0e4a8")
    if stage == 0:
        return sprout(im, lr, "spear")
    if stage <= 2:                                 # ferny fronds while it builds its crown
        for a in (1.57, 2.2, 0.95)[: stage + 1]:
            for i in range(9 + stage * 2):
                x = 8 + math.cos(a) * i; y = BASE - math.sin(a) * i
                pt(im, x, y, lr[3])
                if i % 2 == 0 and i > 2:
                    pt(im, x - 1, y, lr[5]); pt(im, x + 1, y - 1, lr[4])
        return selout(im)
    # spears pushing up (stage 3 short, 4 full height with tight purple-tinged tips)
    for (x, h) in ((5, 7), (8, 10), (11, 8), (6, 5), (10, 4)):
        hh = h if stage == 4 else h // 2
        for j in range(hh):
            put(im, x, BASE - j, lr[5] if j < hh - 2 else lr[4]); put(im, x + 1, BASE - j, lr[3])
        put(im, x, BASE - hh, hexc("8a6a9a")); put(im, x + 1, BASE - hh, hexc("6a4a7a")); put(im, x, BASE - hh - 1, hexc("a888b0"))
        for j in range(2, hh - 2, 3):
            put(im, x - 1, BASE - j, lr[4])        # little scale leaves
    return selout(im)


def rhubarb(stage, k):
    """Thick red stalks fanning from the crown, each holding up a huge,
    crinkled leaf; the leaves overlap in a low, wide umbrella."""
    im = new(W, H)
    ground(im, 7)
    lr = G
    if stage == 0:
        return sprout(im, lr)
    red = R("4a0e18", "7a1a28", "a82a3a", "cc4458", "e47080")
    s = [0, 0.55, 0.75, 0.95, 1.0][stage]
    stalks = [(2.75, 7), (0.4, 7), (2.1, 8), (1.05, 8), (1.57, 6)][: [0, 3, 4, 5, 5][stage]]
    tips = []
    for (a, ln) in stalks:
        L = ln * s
        tx, ty = 8 + math.cos(a) * L, BASE - math.sin(a) * L * 0.8
        stem(im, 8, BASE, round(tx), round(ty), red[3], red[2] if a > 1.57 else red[1])
        tips.append((tx, ty))
    for (tx, ty) in sorted(tips, key=lambda t: t[1]):     # back leaves first
        rx, ry = 4.2 * s + 0.6, 2.4 * s + 0.4
        ball(im, tx, ty - ry * 0.6, rx, ry, lr[1:])
        # crinkles: a few dark veins fanning from the stalk end
        for d in (-1, 0, 1):
            for q in range(1, int(rx)):
                put(im, round(tx + d * q * 0.8), round(ty - ry * 0.6 + q * 0.25 * (1 if d else 0) - (q * 0.3 if not d else 0)), lr[2])
    return selout(im)


# ----------------------------------------------------------------- the crop table

P = lambda *h: R(*h)
CROP_DEFS = {
    # grains
    "barley": (grain, {"style": "barley", "head_ripe": P("6a4a18", "9a7230", "c49a4a", "dcb866", "ecd086", "f8e8b0")}),
    "oats": (grain, {"style": "oats", "head_ripe": P("6a5a30", "9a8a50", "c4b678", "dcd098", "ece4b8", "f8f4dc"), "sparse": True}),
    "rye": (grain, {"style": "rye", "tall": 1.12, "leaf": BLUEG, "head_ripe": P("4a3a26", "6e5838", "94784a", "b89a64", "d4bc86", "ecdcb0")}),
    "rice": (grain, {"style": "rice", "water": True, "head_ripe": P("6a5a26", "9a8a3a", "c8b456", "e0d07a", "f0e4a4", "fcf6d8")}),
    # roots
    "carrot": (root, {"style": "carrot", "root": P("7a2c0c", "c0501a", "ec7a28", "f8a050", "fcc890")}),
    "parsnip": (root, {"style": "parsnip", "root": P("8a7a5a", "b8a880", "dcd0a8", "f0e8cc", "fcf8ec")}),
    "radish": (root, {"style": "radish", "root": P("6a0e22", "a82036", "e0404e", "f4707a", "fcb0b8")}),
    "beetroot": (root, {"style": "beet", "leaf": DEEP, "vein": hexc("a82a4a"), "root": P("2a0614", "4e0e26", "7a1a3a", "a42e54", "c85a78")}),
    "mangel": (root, {"style": "mangel", "vein": hexc("c06040"), "root": P("5a1e10", "8e3a1e", "c0603a", "dc8a5a", "f0b88a")}),
    "sugar_beet": (root, {"style": "sugar_beet", "root": P("8a7a62", "b8aa8e", "dcd2bc", "eee8dc", "fcfaf4")}),
    "onion": (root, {"style": "onion", "leaf": BLUEG, "root": P("6a3a14", "a0602a", "cc8a44", "e8b06a", "f8d8a0")}),
    "garlic": (root, {"style": "garlic", "leaf": BLUEG, "root": P("8a7e7a", "bcb2ac", "e0d8d4", "f4f0ee", "ffffff")}),
    "leek": (root, {"style": "leek", "leaf": BLUEG}),
    # leafy
    "cabbage": (cabbage, {"leaf": BLUEG}),
    "kale": (kale, {}),
    # vines
    "peas": (vine, {"style": "stake", "hang": "pod", "pod": P("2e5a1e", "4a8a2e", "72b040", "9cd05a", "c4e682", "e4f4b0", "f8fce0"), "flower": [hexc("e8e0f0"), hexc("ffffff")]}),
    "green_beans": (pole_bean, {"style": "stake", "hang": "pod", "long": True, "pod": P("24481a", "3a7428", "5c9a36", "80bc48", "a6d668", "cae894", "eaf6cc"), "flower": [hexc("f0d8e8"), hexc("fff0f8")]}),
    "field_peas": (vine, {"style": "low", "hang": "pod", "pod": P("4a4a1e", "6e6a2a", "94903a", "b4b056", "d0cc78", "e8e4a4", "f8f4d0"), "flower": [hexc("c8a0d8"), hexc("e8d0f0")]}),
    "tomato": (tomato_plant, {"style": "stake", "hang": "fruit", "fruit": P("5a0e0a", "a01e14", "d83a24", "f06844", "fca08a"), "flower": [hexc("f0d040"), hexc("f8e870")]}),
    "cucumber": (vine, {"style": "stake", "hang": "cuke", "leaf_shape": "broad", "fruit": P("1e3e18", "34662a", "56903a", "7cb44e", "a8d46e"), "flower": [hexc("f0c830"), hexc("f8e060")]}),
    "hops": (vine, {"style": "tall", "hang": "cone", "leaf_shape": "broad", "fruit": P("5a6a2a", "8aa040", "b4cc68", "d4e494", "eef4c8")}),
    "grapes": (vine, {"style": "trellis", "hang": "bunch", "leaf_shape": "broad", "fruit": P("1e0e26", "3a1a48", "5a2e6e", "7e4a94", "a678b8", "d0b0e0")}),
    # bushes
    "blueberry": (bush, {"style": "bush", "leaf": DEEP, "berry": P("141a3a", "26326a", "3a4e98", "6a7ec4", "b0c0ec"), "flower": [hexc("f0e8f0"), hexc("ffffff")]}),
    "raspberry": (bush, {"style": "canes", "berry": P("4a0a1a", "8a1a30", "c4304a", "e65a6e", "f8a0b0"), "berry_size": 2,
                          "spots": [(5, BASE - 8), (10, BASE - 11), (11, BASE - 6), (4, BASE - 13), (7, BASE - 15)]}),
    "lingonberry": (bush, {"style": "low", "size": 0.75, "leaf": DEEP, "berry": P("4a0a10", "8a1420", "c42430", "ea4a50", "fa9a98")}),
    "tea": (bush, {"style": "tea", "leaf": DEEP}),
    "strawberry": (strawberry, {}),
    # ground fruit
    "melon": (melon, {"style": "melon", "fruit": P("2a4a1e", "4a7a2e", "7aa848", "a8cc6a", "d4eca0")}),
    "squash": (melon, {"style": "squash", "fruit": P("7a4a0e", "b8781a", "e4a42e", "f4c454", "fce090")}),
    # flowers and herbs
    "sunflower": (herb, {"style": "sunflower", "tall": 1.15, "petal": [hexc("c8860e"), hexc("f4b820"), hexc("fcd84a")]}),
    "rapeseed": (herb, {"style": "clusters", "tall": 1.1, "basal": "rosette", "leaf": BLUEG, "petal": [hexc("e0b820"), hexc("f4d430"), hexc("fcec6a")]}),
    "buckwheat": (herb, {"style": "clusters", "tall": 0.85, "stem": hexc("a8443a"), "leaf": G, "petal": [hexc("e8c8d0"), hexc("f8e8ec"), hexc("ffffff")]}),
    "woad": (herb, {"style": "clusters", "tall": 0.8, "basal": "rosette", "leaf": BLUEG, "petal": [hexc("d8b020"), hexc("f0d03a"), hexc("fce878")]}),
    "indigo": (herb, {"style": "pea_flowers", "tall": 0.8, "leaf": DEEP, "petal": [hexc("b0587a"), hexc("d07a9a"), hexc("eaa8c0")]}),
    "weld": (herb, {"style": "spikes", "spike": 6, "basal": "rosette", "petal": [hexc("a8a830"), hexc("d0cc48"), hexc("ece878")]}),
    "lavender": (herb, {"style": "spikes", "leaf": BLUEG, "spike": 4, "petal": [hexc("5a3e8a"), hexc("8a6ac0"), hexc("b8a0e0")]}),
    "chamomile": (herb, {"style": "daisy", "tall": 0.75, "basal": "grass", "leaflets": "none", "petal": [hexc("e8e8e0"), hexc("ffffff")], "centre": hexc("f8d030")}),
    "flax": (herb, {"style": "daisy", "leaflets": "pair", "petal": [hexc("6a80d0"), hexc("98b0f0")], "centre": hexc("e8e0a0")}),
    "saffron": (herb, {"style": "crocus", "basal": "grass", "petal": [hexc("8a5ab8"), hexc("b88ae0")], "centre": hexc("e83a1a")}),
    "clover": (herb, {"style": "balls", "tall": 0.45, "basal": "trefoil", "leaflets": "none", "petal": P("6a1e3e", "a43a64", "d0608a", "ec90b0", "f8c4d8")}),
    "alfalfa": (herb, {"style": "pea_flowers", "tall": 0.8, "basal": "trefoil", "petal": [hexc("5a3a8a"), hexc("7a58b0"), hexc("a888d8")]}),
    "madder": (herb, {"style": "bells", "tall": 0.7, "leaflets": "whorl", "petal": [hexc("c8b030"), hexc("f0dc5a")], "show_root": P("4a0e0e", "8a1e18", "b8362a")}),
    "hemp": (herb, {"style": "hemp", "tall": 1.15}),
    "asparagus": (asparagus, {}),
    "rhubarb": (rhubarb, {}),
}


def strip_for(kind):
    fn, k = CROP_DEFS[kind]
    return strip([fn(s, k) for s in range(5)])


if __name__ == "__main__":
    import sys
    from PIL import Image
    ids = sys.argv[1:] or list(CROP_DEFS)
    rows = [strip_for(k) for k in ids]
    cols = 2 if len(ids) > 12 else 1
    per = (len(rows) + cols - 1) // cols
    cw = 5 * (W + 5) + 8
    c = Image.new("RGBA", (cw * cols, per * (H + 4) + 4), (92, 62, 40, 255))
    for n, r in enumerate(rows):
        col, j = divmod(n, per)
        for i in range(5):
            c.alpha_composite(r.crop((i * W, 0, (i + 1) * W, H)), (col * cw + 4 + i * (W + 5), 2 + j * (H + 4)))
    c.resize((c.width * 4, c.height * 4), Image.NEAREST).save("/tmp/crops3.png")
    print("wrote /tmp/crops3.png", c.size)
