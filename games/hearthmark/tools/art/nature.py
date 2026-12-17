"""Trees, bushes, rocks, fences and crops."""
from pal import *
from tiles import GREEN, AUTUMN, SNOW, DIRT, STONE, WOOD
import random, math

LEAF = [hexc(h) for h in ("173024", "214a2e", "2e6634", "3f8238", "5c9e40", "84bc52", "b2d66e")]
LEAF_AUT = [hexc(h) for h in ("3a1a1e", "6a2626", "a03a26", "c85a2a", "e08a34", "f0b44a", "f8d878")]
LEAF_PINE = [hexc(h) for h in ("12261e", "1a3a2a", "24503a", "2e6a42", "3e8448", "5aa056", "86c070")]
BARK = [hexc(h) for h in ("2a1a1a", "3e2620", "5a3828", "765034", "906a44", "a8845a")]

def clump_canopy(im, clumps, ramp, rng, light=(-0.55, -0.75)):
    """clumps: [(cx, cy, r)], back to front. Each clump is a leafy ball lit
    from the top-left; a front clump casts a soft shade on the ones behind,
    and the canopy darkens toward the bottom."""
    lx, ly = light
    lz = 0.6
    owner = {}
    tone = {}
    n = len(clumps)
    allys = [c[1] - c[2] for c in clumps] + [c[1] + c[2] for c in clumps]
    y0, y1 = min(allys), max(allys)
    for ci, (cx, cy, r) in enumerate(clumps):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                nx = (x + 0.5 - cx) / r
                ny = (y + 0.5 - cy) / r
                d = nx * nx + ny * ny
                if d > 1.0:
                    continue
                # leafy, bumpy rim
                if d > 0.72 and ((x * 7 + y * 13) % 6 == 0):
                    continue
                nz = math.sqrt(max(0.0, 1 - d))
                lit = -(nx * lx + ny * ly) * 0.7 + nz * lz   # about -0.5 .. 1.2
                vert = (y - y0) / max(1, y1 - y0)
                v = lit - vert * 0.55
                # contact shade on clumps that sit behind a front one
                owner[(x, y)] = ci
                tone[(x, y)] = v
    for (x, y), v in tone.items():
        ci = owner[(x, y)]
        # if a later (front) clump is just below-right, darken: reads as overlap
        for dx, dy in ((1, 1), (0, 1), (1, 0)):
            o = owner.get((x - dx, y - dy))
            if o is not None and o > ci:
                v -= 0.45
                break
        # leaf texture: little 2-px highlights and pits, sparse
        k = (x * 5 + y * 11 + (x // 3) * 3) % 13
        if k == 0:
            v += 0.35
        elif k == 6:
            v -= 0.3
        idx = int(round(1 + (v + 0.4) / 1.5 * 5))
        idx = max(1, min(len(ramp) - 1, idx))
        put(im, x, y, ramp[idx])

def trunk(im, x, y_top, y_bot, w=3):
    for y in range(y_top, y_bot + 1):
        for i in range(w):
            c = BARK[3] if i == 0 else (BARK[2] if i < w - 1 else BARK[1])
            if (y * 3 + i) % 7 == 0:
                c = BARK[1]
            put(im, x + i, y, c)
    # root flare
    put(im, x - 1, y_bot, BARK[2]); put(im, x + w, y_bot, BARK[1])
    put(im, x - 1, y_bot - 1, BARK[3])

def oak(season="summer", seed=0):
    im = new(32, 48)
    rng = random.Random(seed)
    trunk(im, 14, 26, 45, 4)
    put(im, 13, 44, BARK[2]); put(im, 18, 44, BARK[1])
    if season == "winter":
        bare_branches(im, 16, 28, rng)
        snow_caps(im)
        return selout(im)
    ramp = LEAF if season != "autumn" else LEAF_AUT
    clumps = [(16, 13, 10), (22, 11, 6.5), (9, 13, 6.5), (24, 21, 7), (8, 21, 7), (14, 8, 6.5), (16, 23, 8), (12, 17, 6)]
    clump_canopy(im, clumps, ramp, rng)
    return selout(im)

def pine(season="summer", seed=1):
    im = new(32, 48)
    trunk(im, 15, 36, 45, 3)
    ramp = LEAF_PINE
    tiers = [(16, 3, 4, 10), (16, 9, 7, 16), (16, 16, 10, 24), (16, 24, 13, 33), (16, 31, 14, 39)]
    for (cx, ytop, half, ybot) in tiers:
        for y in range(ytop, ybot):
            t = (y - ytop) / max(1, ybot - ytop)
            hw = 1 + half * t
            for x in range(int(cx - hw), int(cx + hw) + 1):
                if x < 0 or x > 31:
                    continue
                side = (x - cx) / max(hw, 1)
                v = -side * 0.8 - t * 0.6 + 0.5
                if y == ybot - 1 and (x % 3 == 0):
                    continue  # ragged bottom of each tier
                k = (x * 5 + y * 3) % 7
                if k == 0:
                    v -= 0.4
                idx = max(1, min(6, 1 + int(round((v + 1.0) / 2.2 * 5))))
                c = ramp[idx]
                if season == "winter" and (y - ytop) < 2 + (abs(x - cx) < hw * 0.5):
                    c = SNOW[5]
                if season == "winter" and y == ybot - 2 and x % 3 == 0:
                    c = SNOW[4]
                put(im, x, y, c)
    return selout(im)

def fruit_tree(season="summer", seed=2):
    im = new(32, 48)
    rng = random.Random(seed)
    trunk(im, 15, 28, 45, 3)
    put(im, 14, 33, BARK[3]); put(im, 13, 32, BARK[3])   # a side branch
    if season == "winter":
        bare_branches(im, 16, 30, rng)
        snow_caps(im)
        return selout(im)
    ramp = LEAF if season != "autumn" else LEAF_AUT
    clumps = [(16, 16, 10), (22, 13, 6), (10, 13, 6), (23, 23, 6.5), (9, 23, 6.5), (16, 9, 7), (16, 24, 7)]
    clump_canopy(im, clumps, [mix(c, hexc("6a9a3a"), 0.15) for c in ramp], rng)
    if season == "summer":
        for (x, y) in ((10, 17), (20, 12), (23, 22), (14, 24), (17, 15), (8, 23)):
            put(im, x, y, hexc("d83a3a")); put(im, x + 1, y, hexc("a8242e")); put(im, x, y - 1, hexc("f87a6a"))
    return selout(im)

def bare_branches(im, cx, cy, rng):
    def br(x, y, ang, ln, w):
        for i in range(int(ln)):
            px_, py_ = x + math.cos(ang) * i, y - math.sin(ang) * i
            put(im, round(px_), round(py_), BARK[2] if w > 1 else BARK[3])
            if w > 1:
                put(im, round(px_) + 1, round(py_), BARK[1])
        if ln > 4:
            ex, ey = x + math.cos(ang) * ln, y - math.sin(ang) * ln
            br(ex, ey, ang + 0.45, ln * 0.6, 1)
            br(ex, ey, ang - 0.5, ln * 0.55, 1)
    br(cx, cy, math.pi / 2, 10, 2)
    br(cx, cy - 4, math.pi * 0.78, 10, 1)
    br(cx + 1, cy - 6, math.pi * 0.22, 10, 1)
    br(cx, cy - 9, math.pi * 0.6, 8, 1)

def snow_caps(im):
    w, h = im.size
    src = im.copy()
    for y in range(1, h):
        for x in range(w):
            if src.getpixel((x, y))[3] and not src.getpixel((x, y - 1))[3] and y < 36:
                put(im, x, y - 1, SNOW[5])

TREES = [oak, pine, fruit_tree]

def tree_strip(season):
    return strip([fn(season) for fn in TREES])

def bush(season="summer"):
    im = new(16, 16)
    rng = random.Random(5)
    ramp = LEAF if season != "autumn" else LEAF_AUT
    clump_canopy(im, [(8, 9, 6), (4, 11, 3.5), (12, 11, 3.5), (8, 6, 4)], ramp, rng)
    for (x, y) in ((5, 8), (10, 6), (11, 11)):
        put(im, x, y, hexc("e8506a")); put(im, x, y - 1, hexc("f8a0b0"))
    return selout(im)

def rock(kind):
    im = new(16, 16)
    sr = STONE
    if kind == "coal":
        sr = [mix(c, hexc("2a2630"), 0.35) for c in STONE]
    def f(x, y, nx, ny):
        lit = -(nx * -0.6 + ny * -0.8)
        v = lit * 0.8 + 0.3 - max(0, ny) * 0.4
        # facets: flat planes broken by a ridge
        if nx + ny * 0.3 > 0.25:
            v -= 0.35
        idx = max(1, min(6, 1 + int(round((v + 1) / 2.2 * 5))))
        return sr[idx]
    ellipse(im, 8, 9.5, 6.6, 5.8, None, f)
    ellipse(im, 5, 10.5, 3.2, 3.2, None, lambda x, y, nx, ny: sr[4] if ny < 0 and nx < 0.2 else sr[3])
    # cracks
    put(im, 9, 7, sr[1]); put(im, 10, 8, sr[1]); put(im, 10, 9, sr[2])
    if kind == "ore":
        for (x, y) in ((6, 8), (11, 11), (8, 12), (4, 11)):
            put(im, x, y, hexc("d8783a")); put(im, x + 1, y, hexc("a84a2a")); put(im, x, y - 1, hexc("f8b070"))
    elif kind == "coal":
        for (x, y) in ((6, 9), (10, 11), (8, 6)):
            put(im, x, y, hexc("141018")); put(im, x + 1, y, hexc("201a24")); put(im, x + 1, y + 1, hexc("141018"))
            put(im, x, y - 1, hexc("7a8090"))
    else:
        put(im, 4, 13, GREEN[3]); put(im, 5, 14, GREEN[2]); put(im, 12, 14, GREEN[3])   # moss at the foot
    return selout(im)

def fence():
    """Two frames: a run (rails left-right, a post in the middle) and an upright
    piece for fences running up-down. Weathered wood, lit from the upper left,
    with soft shadows on the ground."""
    F = [hexc(h) for h in ("24161a", "3e2620", "5c3a2a", "7a5036", "966842", "b08254", "c89e6c", "dcba8a")]
    SH = (20, 26, 16, 90)
    run = new(16, 16)
    post = new(16, 16)
    def shade(im, x, y):
        c = get(im, x, y)
        if c[3] == 0:
            put(im, x, y, SH)
    def draw_post(im, x0, top=2, bot=15):
        for y in range(top, bot):
            put(im, x0, y, F[6]); put(im, x0 + 1, y, F[5]); put(im, x0 + 2, y, F[4]); put(im, x0 + 3, y, F[2])
        # grain and a knot
        put(im, x0 + 1, top + 4, F[4]); put(im, x0 + 2, top + 8, F[3]); put(im, x0 + 1, top + 9, F[3])
        # flat cut top, lit
        put(im, x0, top - 1, F[7]); put(im, x0 + 1, top - 1, F[7]); put(im, x0 + 2, top - 1, F[6]); put(im, x0 + 3, top - 1, F[4])
        # foot sits in the grass
        put(im, x0, bot - 1, F[3]); put(im, x0 + 3, bot - 1, F[1])
        for y in range(top + 1, bot):
            shade(im, x0 + 4, y)
        shade(im, x0 + 4, bot); shade(im, x0 + 5, bot - 1)
    # rails: a plank 2 px tall, lit top edge, a nail where it meets the post
    for (ry) in (5, 10):
        for x in range(16):
            put(run, x, ry, F[6] if (x + ry) % 7 else F[5])
            put(run, x, ry + 1, F[4] if (x * 3 + ry) % 5 else F[3])
            put(run, x, ry + 2, F[2])
            shade(run, x, ry + 4)
    draw_post(run, 6)
    for ry in (5, 10):
        put(run, 7, ry + 1, F[1]); put(run, 8, ry + 1, F[1])
    # upright: the two rails seen end-on stack into one bar running up and down
    for y in range(16):
        put(post, 7, y, F[6]); put(post, 8, y, F[3])
        shade(post, 9, y)
    draw_post(post, 6, 5, 13)
    return strip([selout(run, sides=(1, 1, 0, 0)), selout(post, sides=(1, 1, 1, 1))])

# ------------------------------------------------------------------ crops (4 stages, 16 x 16, base at the bottom)
def mound(im):
    for x in range(4, 12):
        put(im, x, 14, DIRT[3]); put(im, x, 15, DIRT[2])
    put(im, 3, 15, DIRT[2]); put(im, 12, 15, DIRT[2])
    for x in range(5, 11):
        put(im, x, 13, DIRT[4])

def sprout(im, h=3):
    put(im, 8, 13, GREEN[3]); put(im, 8, 12, GREEN[4])
    put(im, 7, 11, GREEN[5]); put(im, 9, 11, GREEN[4]); put(im, 6, 10, GREEN[5]); put(im, 10, 10, GREEN[4])

def leafy(im, cx, cy, r, ramp=LEAF):
    clump_canopy(im, [(cx, cy, r)], ramp, random.Random(cx * 7 + cy))

def crop(kind):
    frames = []
    for st in range(4):
        im = new(16, 16)
        mound(im)
        if st == 0:
            sprout(im)
        elif kind == "wheat":
            h = [0, 6, 10, 12][st]
            ripe = st == 3
            stalk = GREEN[4] if not ripe else hexc("c8a040")
            for i, x in enumerate((4, 6, 8, 10, 12)):
                hh = h - (i % 2)
                for y in range(14 - hh, 14):
                    put(im, x, y, stalk if y > 14 - hh + 2 else (hexc("e8c860") if ripe else GREEN[5]))
                if st >= 2:
                    # ears of grain
                    top = 14 - hh
                    ear = hexc("f0d070") if ripe else GREEN[5]
                    put(im, x - 1, top + 1, ear); put(im, x + 1, top + 2, shift(ear, -1)); put(im, x, top - 1, shift(ear, 1))
        elif kind == "corn":
            h = [0, 7, 12, 14][st]
            for y in range(14 - h, 14):
                put(im, 7, y, GREEN[3]); put(im, 8, y, GREEN[4])
            for k in range(st + 1):
                y = 13 - k * 3
                put(im, 6 - (k % 2), y, GREEN[5]); put(im, 5 - (k % 2), y - 1, GREEN[4])
                put(im, 9 + (k % 2), y - 1, GREEN[5]); put(im, 10 + (k % 2), y - 2, GREEN[4])
            if st == 3:
                for y in range(5, 10):
                    put(im, 9, y, hexc("f0d050")); put(im, 10, y, hexc("d0a830"))
                put(im, 9, 4, hexc("e8b070")); put(im, 10, 10, GREEN[3])
                put(im, 8, 0, hexc("e8c870")); put(im, 7, 1, hexc("c8a050"))
        elif kind == "pumpkin":
            if st == 1:
                leafy(im, 8, 11, 3)
            else:
                leafy(im, 6, 10, 3.5)
                leafy(im, 11, 10, 3)
                if st >= 2:
                    pr = [hexc(h) for h in ("6a2a1a", "a04a1a", "d8702a", "f09a3a", "f8c060")] if st == 3 else [hexc(h) for h in ("2e4a24", "3e6a2e", "5a8a3a", "7aa84a", "a0c860")]
                    r = 4 if st == 3 else 2.5
                    ellipse(im, 8, 13 - r * 0.6, r + 1, r * 0.85, None,
                            lambda x, y, nx, ny: pr[max(0, min(4, int(2.5 - nx * 1.2 - ny * 1.4)))] if (x % 3) else pr[max(0, min(4, int(1.8 - nx - ny)))])
                    put(im, 8, int(13 - r * 0.6 - r * 0.85) - 1, GREEN[2]); put(im, 9, int(13 - r * 0.6 - r * 0.85) - 2, GREEN[3])
        elif kind == "potato":
            n = [0, 1, 2, 3][st]
            leafy(im, 8, 11 - n, 2.5 + n * 0.8)
            if st == 3:
                for (x, y) in ((6, 7), (10, 6), (8, 5)):
                    put(im, x, y, hexc("f4f0f8")); put(im, x + 1, y, hexc("c8b8e8")); put(im, x, y + 1, hexc("f8e070"))
        elif kind == "cotton":
            h = [0, 6, 9, 11][st]
            for y in range(14 - h, 14):
                put(im, 8, y, hexc("6a4a2e") if st == 3 else GREEN[3])
            put(im, 6, 14 - h + 3, GREEN[4]); put(im, 10, 14 - h + 4, GREEN[4]); put(im, 5, 14 - h + 2, GREEN[5])
            if st >= 2:
                leafy(im, 8, 14 - h + 3, 3)
            if st == 3:
                for (x, y) in ((6, 4), (10, 5), (8, 2), (5, 8), (11, 9)):
                    ellipse(im, x, y, 1.7, 1.5, hexc("f8f6f0"))
                    put(im, x, y + 1, hexc("c8c0d0")); put(im, x - 1, y - 1, hexc("ffffff"))
        frames.append(selout(im))
    return strip(frames)
