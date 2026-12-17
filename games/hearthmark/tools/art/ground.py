"""Ground textures, second pass: big seamless sheets instead of 16 px tiles.

A ground sheet is N x N map tiles (128 x 128 px = 8 x 8 tiles). The game
draws tile (x, y) from the sheet's square (x mod 8, y mod 8), so patches of
light and shade, tufts and pebbles flow across tile borders and the 16 px
grid disappears. Every sheet wraps at its edges (left meets right, top meets
bottom), so the repeat every 8 tiles doesn't show a seam.
"""
from pal import hexc, mix, new, put, get
import math, random

S = 128

def P(*h):
    return [hexc(c) for c in h]

GRASS = P("1f3a2a", "2c5232", "3a6b38", "4c853e", "61a046", "7db955", "a2d06a", "c6e488")
GRASS_AUT = P("3a2a22", "5a3e28", "7a5a2e", "967636", "b08e40", "c8a650", "dcc070", "ecd898")
GRASS_PEN = P("273e28", "37572f", "4a7136", "5f8a3c", "779f46", "93b656", "b4cc70", "d2e092")
SNOW = P("5e6e90", "7a8cae", "9aaccc", "b8c8e0", "d0dcec", "e4ecf6", "f4f8fc", "ffffff")
DIRTP = P("3a2a26", "54392e", "6e4c36", "86603e", "9c7448", "b28a58", "c6a06c", "d8b888")
STONEP = P("34303a", "4a4650", "625e68", "7c7882", "98949a", "b4b0b4", "d0ccce")
LEAVES = [hexc("c8502a"), hexc("e08a30"), hexc("a83a2a"), hexc("f0b040")]

def noise(seed, cells):
    """Smooth wrapping value noise on an S x S grid with `cells` lattice cells."""
    rng = random.Random(seed)
    g = [[rng.random() for _ in range(cells)] for _ in range(cells)]
    out = [[0.0] * S for _ in range(S)]
    for y in range(S):
        fy = y * cells / S
        y0 = int(fy) % cells
        y1 = (y0 + 1) % cells
        ty = fy - int(fy)
        ty = ty * ty * (3 - 2 * ty)
        for x in range(S):
            fx = x * cells / S
            x0 = int(fx) % cells
            x1 = (x0 + 1) % cells
            tx = fx - int(fx)
            tx = tx * tx * (3 - 2 * tx)
            a = g[y0][x0] + (g[y0][x1] - g[y0][x0]) * tx
            b = g[y1][x0] + (g[y1][x1] - g[y1][x0]) * tx
            out[y][x] = a + (b - a) * ty
    return out

def fbm(seed, octaves=((4, 0.6), (8, 0.3), (16, 0.1))):
    layers = [noise(seed + i * 101, c) for i, (c, _) in enumerate(octaves)]
    return [[sum(l[y][x] * w for l, (_, w) in zip(layers, octaves)) for x in range(S)] for y in range(S)]

def wput(im, x, y, c):
    put(im, x % S, y % S, c)

def wget(im, x, y):
    return get(im, x % S, y % S)

def scatter(rng, n, min_d):
    """Points spread out evenly-ish (wrapping distance)."""
    pts = []
    tries = 0
    while len(pts) < n and tries < n * 60:
        tries += 1
        p = (rng.randrange(S), rng.randrange(S))
        ok = True
        for q in pts:
            dx = min(abs(p[0] - q[0]), S - abs(p[0] - q[0]))
            dy = min(abs(p[1] - q[1]), S - abs(p[1] - q[1]))
            if dx * dx + dy * dy < min_d * min_d:
                ok = False
                break
        if ok:
            pts.append(p)
    return pts

# ------------------------------------------------------------------ grass

def tuft(im, x, y, pal, i, kind):
    """A small clump of blades whose base is at (x, y). i = the shade of the ground under it."""
    tip = pal[min(len(pal) - 1, i + 2)]
    mid = pal[min(len(pal) - 1, i + 1)]
    sh = pal[max(0, i - 1)]
    if kind == 3:      # a tall clump
        for (dx, h) in ((-2, 2), (-1, 4), (0, 5), (1, 3), (2, 4), (3, 2)):
            for j in range(1, h + 1):
                wput(im, x + dx, y - j, tip if j == h else mid if j > 1 else pal[i])
        for dx in range(-2, 4):
            wput(im, x + dx, y, sh)
        return
    if kind == 0:      # a 'v' of three blades
        wput(im, x - 2, y - 2, tip); wput(im, x - 1, y - 1, mid)
        wput(im, x, y - 3, tip); wput(im, x, y - 2, mid); wput(im, x, y - 1, mid)
        wput(im, x + 2, y - 2, tip); wput(im, x + 1, y - 1, mid)
        wput(im, x - 1, y, sh); wput(im, x, y, sh); wput(im, x + 1, y, sh)
    elif kind == 1:    # two blades leaning right
        wput(im, x, y - 2, tip); wput(im, x, y - 1, mid)
        wput(im, x + 2, y - 3, tip); wput(im, x + 1, y - 2, mid); wput(im, x + 1, y - 1, mid)
        wput(im, x, y, sh); wput(im, x + 1, y, sh)
    else:              # a short wide tuft
        for dx in (-2, 0, 2):
            wput(im, x + dx, y - 1, tip)
        for dx in (-1, 1):
            wput(im, x + dx, y - 1, mid); wput(im, x + dx, y - 2, tip if dx < 0 else mid)
        for dx in range(-2, 3):
            wput(im, x + dx, y, sh)

def flower(im, x, y, petal, centre, stem):
    wput(im, x, y + 1, stem); wput(im, x, y + 2, stem)
    wput(im, x - 1, y, petal); wput(im, x + 1, y, petal); wput(im, x, y - 1, petal); wput(im, x, y + 0, centre)
    wput(im, x + 1, y + 1, mix(petal, (40, 30, 60, 255), 0.3))

def grass_sheet(pal=GRASS, seed=1, flowers=True, leaves=False, tufts=150):
    im = new(S, S)
    f = fbm(seed)
    fine = noise(seed + 7, 32)
    rng = random.Random(seed)
    # three clean tones from the noise, with a soft one-pixel rim between them
    lo, hi = 0.42, 0.58
    shade = [[0] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            v = f[y][x] + (fine[y][x] - 0.5) * 0.08
            i = 3 if v < lo else 4 if v < hi else 5
            shade[y][x] = i
    tone = {3: mix(pal[4], pal[3], 0.55), 4: pal[4], 5: mix(pal[4], pal[5], 0.5)}
    for y in range(S):
        for x in range(S):
            put(im, x, y, tone[shade[y][x]])
    # sparse speckle in the base tone, so it isn't flat
    for _ in range(int(S * S * 0.04)):
        x, y = rng.randrange(S), rng.randrange(S)
        i = shade[y][x]
        put(im, x, y, mix(tone[i], pal[3], 0.6) if rng.random() < 0.6 else mix(tone[i], pal[5], 0.6))
    # tufts, more of them in the darker (lusher) patches
    for (x, y) in scatter(rng, tufts, 6):
        i = shade[y][x]
        if i == 5 and rng.random() < 0.5:
            continue
        tuft(im, x, y, pal, 3, rng.choice((0, 1, 2, 3, 3)))
    if flowers:
        # a few little clusters of flowers, never alone
        kinds = [(hexc("f6f2ea"), hexc("f2d45a")), (hexc("f4d24a"), hexc("d08a2a")), (hexc("f0a8c0"), hexc("f8e070"))]
        for (x, y) in scatter(rng, 3, 50):
            petal, centre = kinds[rng.randrange(len(kinds))]
            for _ in range(rng.randint(4, 6)):
                flower(im, x + rng.randint(-6, 6), y + rng.randint(-4, 4), petal, centre, pal[2])
        # clover patches
        for (x, y) in scatter(rng, 4, 40):
            for _ in range(5):
                cx, cy = x + rng.randint(-4, 4), y + rng.randint(-3, 3)
                wput(im, cx, cy, pal[6]); wput(im, cx + 1, cy, pal[5]); wput(im, cx, cy + 1, pal[5]); wput(im, cx + 1, cy + 1, pal[3])
    if leaves:
        for (x, y) in scatter(rng, 40, 10):
            c = LEAVES[rng.randrange(len(LEAVES))]
            wput(im, x, y, c); wput(im, x + 1, y, mix(c, (40, 20, 20, 255), 0.3)); wput(im, x, y + 1, mix(c, (255, 230, 180, 255), 0.25))
    return im

def snow_sheet(seed=5):
    im = new(S, S)
    f = fbm(seed)
    rng = random.Random(seed)
    for y in range(S):
        for x in range(S):
            v = f[y][x]
            i = 4 if v < 0.45 else 5 if v < 0.6 else 6
            if f[(y - 1) % S][x] < f[y][x] - 0.015 and i > 4:
                i = 6
            put(im, x, y, SNOW[i])
    # drift lines: soft blue shadow on the lower side of each mound
    for y in range(S):
        for x in range(S):
            if f[y][x] > 0.6 and f[(y + 1) % S][x] <= 0.6:
                put(im, x, (y + 1) % S, SNOW[3])
            if f[y][x] > 0.45 and f[(y + 1) % S][x] <= 0.45:
                put(im, x, (y + 1) % S, SNOW[3])
    for (x, y) in scatter(rng, 30, 12):
        wput(im, x, y, SNOW[7])
    # grass poking through
    for (x, y) in scatter(rng, 14, 18):
        wput(im, x, y, GRASS[3]); wput(im, x + 1, y - 1, GRASS[4]); wput(im, x + 2, y, GRASS[3]); wput(im, x + 1, y + 1, SNOW[3])
    return im

# ------------------------------------------------------------------ dirt

def pebble(im, x, y, big, pal=None, ground=DIRTP):
    pal = pal or [mix(c, ground[4], 0.35) for c in STONEP]
    if big:
        for (dx, dy, i) in ((0, 0, 5), (1, 0, 4), (2, 0, 4), (0, 1, 4), (1, 1, 3), (2, 1, 2), (1, -1, 5)):
            wput(im, x + dx, y + dy, pal[i])
        for dx in range(0, 3):
            wput(im, x + dx, y + 2, ground[1])
    else:
        wput(im, x, y, pal[5]); wput(im, x + 1, y, pal[3]); wput(im, x, y + 1, ground[2]); wput(im, x + 1, y + 1, ground[1])

def dirt_sheet(seed=3, pal=DIRTP, pebbles=26, ruts=True):
    im = new(S, S)
    f = fbm(seed, ((4, 0.55), (8, 0.3), (32, 0.15)))
    rng = random.Random(seed)
    tone = {3: mix(pal[4], pal[3], 0.45), 4: pal[4], 5: mix(pal[4], pal[5], 0.45)}
    for y in range(S):
        for x in range(S):
            v = f[y][x]
            i = 3 if v < 0.42 else 4 if v < 0.62 else 5
            put(im, x, y, tone[i])
    # fine grit: a sprinkle of lighter and darker grains
    for _ in range(int(S * S * 0.07)):
        x, y = rng.randrange(S), rng.randrange(S)
        c = get(im, x, y)
        put(im, x, y, mix(c, pal[6], 0.5) if rng.random() < 0.45 else mix(c, pal[1], 0.4))
    # packed-down tracks: soft darker streaks that run along the path
    if ruts:
        for (x, y) in scatter(rng, 10, 24):
            ln = rng.randint(6, 14)
            for i in range(ln):
                c = wget(im, x + i, y)
                wput(im, x + i, y, mix(c, pal[2], 0.45))
                if rng.random() < 0.4:
                    wput(im, x + i, y + 1, mix(wget(im, x + i, y + 1), pal[6], 0.3))
    for (x, y) in scatter(rng, pebbles, 9):
        pebble(im, x, y, rng.random() < 0.3, ground=pal)
    # little cracks
    for (x, y) in scatter(rng, 4, 40):
        for i in range(rng.randint(4, 7)):
            wput(im, x + i, y + (i // 2) * (1 if rng.random() < 0.5 else 0), pal[2])
    return im

# ------------------------------------------------------------------ fields (per tile, 16 x 16)

def _old_field_tile(v):
    """Untilled farm earth: dark, rich, with clods. Seamless with itself."""
    rng = random.Random(40 + v)
    pal = P("2a1c1a", "3e2a24", "54382c", "6a4834", "805a3e", "96704e", "ac8862")
    im = new(16, 16)
    for y in range(16):
        for x in range(16):
            r = rng.random()
            put(im, x, y, pal[3] if r < 0.7 else pal[2] if r < 0.85 else pal[4])
    for _ in range(4):
        x, y = rng.randint(0, 14), rng.randint(0, 14)
        put(im, x, y, pal[5]); put(im, x + 1, y, pal[4]); put(im, x, y + 1, pal[2]); put(im, x + 1, y + 1, pal[1])
    if v == 1:
        put(im, 5, 9, GRASS[3]); put(im, 6, 8, GRASS[4]); put(im, 7, 9, GRASS[3])
    return im

def soil_tile(wet):
    """Tilled soil: three ridged furrows, lit on top, shadowed below. Wet = darker and glossier."""
    pal = P("22140f", "34201a", "4a2e22", "60402c", "785238", "8e6646", "a47c58") if not wet else P("160c0a", "221410", "2e1c16", "3e281e", "4e3426", "604030", "7a5642")
    rng = random.Random(9 + wet)
    im = new(16, 16)
    for y in range(16):
        k = y % 5
        for x in range(16):
            i = (5, 4, 3, 2, 1)[k]
            if k in (1, 2) and rng.random() < 0.25:
                i += rng.choice((-1, 1))
            put(im, x, y, pal[i])
    # little clods along the ridges
    for _ in range(6):
        x, y = rng.randint(0, 15), rng.choice((0, 5, 10))
        put(im, x, y, pal[6]); put(im, x, y + 1, pal[4])
    if wet:
        for _ in range(5):
            x, y = rng.randint(0, 15), rng.choice((1, 6, 11))
            put(im, x, y, hexc("8a7a7a"))
    # soft frame so a tilled patch reads as dug into the ground
    for i in range(16):
        put(im, i, 15, mix(get(im, i, 15), (20, 10, 10, 255), 0.25))
    return im

def grass_edge(pal=GRASS, seed=77, snow=False):
    """Four 16 x 16 overlays drawn on a path/field tile beside grass: the grass
    reaching over its top, bottom, left and right edges."""
    from PIL import Image
    rng = random.Random(seed)
    base = pal[4]
    def edge(depths, shadow):
        im = new(16, 16)
        for x in range(16):
            d = depths[x]
            for y in range(d):
                put(im, x, y, base if y < d - 1 else (pal[5] if not snow else pal[6]))
            if shadow and not snow:
                put(im, x, d, (30, 20, 20, 90))
                put(im, x, d + 1, (30, 20, 20, 40))
        return im
    # top: a lumpy lip with blade tips hanging over, shadow on the dirt below it
    dt = [2, 3, 3, 2, 2, 4, 5, 3, 2, 2, 3, 4, 3, 2, 3, 3]
    top = edge(dt, True)
    for x in (1, 6, 11):
        put(top, x, dt[x], pal[5]); put(top, x, dt[x] + 1, pal[4])
    # bottom: blades poking up into the path, no shadow
    db = [1, 2, 4, 2, 1, 1, 3, 2, 1, 2, 4, 3, 1, 1, 2, 3]
    bot = edge(db, False).transpose(Image.FLIP_TOP_BOTTOM)
    for x in (2, 10):
        put(bot, x, 15 - db[x], pal[6]); put(bot, x, 15 - db[x] - 1, pal[5])
    # sides: like the top but turned; a softer shadow
    ds = [2, 3, 2, 2, 4, 3, 2, 1, 2, 3, 3, 2, 4, 3, 2, 2]
    left = edge(ds, False).transpose(Image.TRANSPOSE)
    for y in range(16):
        put(left, ds[y], y, (30, 20, 20, 60))
    right = left.transpose(Image.FLIP_LEFT_RIGHT)
    out = new(64, 16)
    for i, f in enumerate((top, bot, left, right)):
        out.alpha_composite(f, (i * 16, 0))
    return out

# ------------------------------------------------------------------ the town square

FLAG = P("2e2a30", "46404a", "5e5660", "786e74", "928684", "aa9e96", "c2b6a8", "d8ccbc")
FLAG_WARM = P("33282a", "4c3c38", "665046", "806654", "9a7e66", "b2967a", "c8ae90", "dcc6a8")

def flagstones(seed=12, n=62, pal_a=FLAG, pal_b=FLAG_WARM, moss=True):
    """Irregular paving: each stone a Voronoi cell, bevelled (lit top-left,
    shaded bottom-right), mixed warm and cool greys, dark joints, moss in a few."""
    rng = random.Random(seed)
    # jittered grid so stones are about the same size
    k = int(n ** 0.5)
    pts = []
    for j in range(k):
        for i in range(k):
            pts.append(((i + 0.2 + rng.random() * 0.6) * S / k, (j + 0.2 + rng.random() * 0.6) * S / k))
    owner = [[0] * S for _ in range(S)]
    gap = [[0.0] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            best, second, bi = 1e9, 1e9, 0
            for idx, (px, py) in enumerate(pts):
                dx = abs(x + 0.5 - px); dx = min(dx, S - dx)
                dy = abs(y + 0.5 - py); dy = min(dy, S - dy)
                d = (dx * dx + dy * dy) ** 0.5
                if d < best:
                    second, best, bi = best, d, idx
                elif d < second:
                    second = d
            owner[y][x] = bi
            gap[y][x] = second - best
    tones = []
    for i in range(len(pts)):
        t = rng.uniform(0.35, 0.75)
        blend = [mix(a, b, t) for a, b in zip(pal_a, pal_b)]
        tones.append((blend, rng.choice((4, 4, 4, 5, 5))))
    im = new(S, S)
    joint = P("2a2626")[0]
    for y in range(S):
        for x in range(S):
            o = owner[y][x]
            pal, t = tones[o]
            if gap[y][x] < 1.3:
                c = mix(joint, pal[3], 0.45)
            else:
                i = t
                up = owner[(y - 1) % S][x] != o or gap[(y - 1) % S][x] < 1.3
                lf = owner[y][(x - 1) % S] != o or gap[y][(x - 1) % S] < 1.3
                dn = owner[(y + 1) % S][x] != o or gap[(y + 1) % S][x] < 1.3
                rt = owner[y][(x + 1) % S] != o or gap[y][(x + 1) % S] < 1.3
                if up or lf:
                    i += 1
                if dn or rt:
                    i -= 1
                if dn and not up:
                    i -= 0
                c = pal[max(0, min(7, i))]
                # worn speckle on the stone face
                if rng.random() < 0.05:
                    c = mix(c, pal[i - 1 if i > 0 else 0], 0.6)
            put(im, x, y, c)
    # the darker side of each joint: shadow just below and right of a stone edge
    for y in range(S):
        for x in range(S):
            if gap[y][x] >= 1.3 and (gap[(y - 1) % S][x] < 1.3):
                pass
    # cracks in a few stones
    for _ in range(5):
        o = rng.randrange(len(pts))
        px, py = pts[o]
        x, y = int(px) - 3, int(py)
        for i in range(6):
            if owner[y % S][x % S] == o and gap[y % S][x % S] > 2:
                wput(im, x, y, tones[o][0][2])
            x += 1
            y += rng.choice((-1, 0, 0, 1))
    if moss:
        for _ in range(26):
            x, y = rng.randrange(S), rng.randrange(S)
            if gap[y][x] < 1.3:
                for (dx, dy) in ((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1)):
                    if gap[(y + dy) % S][(x + dx) % S] < 2.0 and rng.random() < 0.8:
                        wput(im, x + dx, y + dy, GRASS[rng.choice((3, 4, 5))])
    return im

# ---- cobbles (round 2b): small rounded setts, each shaded like a low dome
# (lit top-left), in soft warm and cool greys, set in sandy joints.
COB_A = P("3a3438", "4e464a", "625a5c", "776d6c", "8c8280", "a29894", "b8aea6", "ccc2b8")
COB_B = P("3c3430", "52463e", "685a4e", "7e6e5e", "948270", "aa9884", "beac96", "d0c0a8")
JOINT = P("4a3e34", "5c4e40", "6e5e4c")

def cobbles(seed=21, cell=9.0, pal_a=COB_A, pal_b=COB_B, moss=True):
    rng = random.Random(seed)
    k = int(S / cell)
    pts = []
    for j in range(k):
        for i in range(k):
            # rows offset by half a stone, like laid setts
            ox = 0.5 if j % 2 else 0.0
            pts.append((((i + ox + 0.5 + rng.uniform(-0.18, 0.18)) * S / k) % S, (j + 0.5 + rng.uniform(-0.15, 0.15)) * S / k))
    owner = [[0] * S for _ in range(S)]
    gap = [[0.0] * S for _ in range(S)]
    off = [[(0.0, 0.0)] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            best, second, bi, bd = 1e9, 1e9, 0, (0, 0)
            for idx, (px, py) in enumerate(pts):
                dx = x + 0.5 - px
                dx = dx - S if dx > S / 2 else dx + S if dx < -S / 2 else dx
                dy = y + 0.5 - py
                dy = dy - S if dy > S / 2 else dy + S if dy < -S / 2 else dy
                d = (dx * dx + dy * dy) ** 0.5
                if d < best:
                    second, best, bi, bd = best, d, idx, (dx, dy)
                elif d < second:
                    second = d
            owner[y][x] = bi
            gap[y][x] = second - best
            off[y][x] = bd
    tones = []
    for i in range(len(pts)):
        t = rng.uniform(0.15, 0.85)
        tones.append(([mix(a, b, t) for a, b in zip(pal_a, pal_b)], rng.choice((4, 4, 5))))
    im = new(S, S)
    for y in range(S):
        for x in range(S):
            o = owner[y][x]
            pal, base = tones[o]
            g = gap[y][x]
            if g < 1.1:
                c = JOINT[1] if (x * 7 + y * 13) % 5 else JOINT[0]
            else:
                dx, dy = off[y][x]
                r = cell * 0.5
                # dome: lit when the pixel faces up-left, dark toward the joint on the lower right
                facing = -(dx + dy) / (r * 1.6)
                edge = 1.0 - min(1.0, g / 3.0)
                i = base + int(round(facing * 1.3))
                if edge > 0.5 and (dx + dy) > 0:
                    i -= 1
                if g < 1.8 and (dx + dy) > 0:
                    i -= 1
                c = pal[max(1, min(7, i))]
                if rng.random() < 0.04:
                    c = pal[max(1, min(7, i - 1))]
            put(im, x, y, c)
    if moss:
        for _ in range(40):
            x, y = rng.randrange(S), rng.randrange(S)
            if gap[y][x] < 1.1:
                for (dx, dy) in ((0, 0), (1, 0), (0, 1)):
                    if gap[(y + dy) % S][(x + dx) % S] < 1.4 and rng.random() < 0.7:
                        wput(im, x + dx, y + dy, GRASS[rng.choice((3, 4))])
    return im

def all_ground():
    from PIL import Image
    pen = grass_sheet(GRASS_PEN, seed=21, flowers=False, tufts=180)
    return {
        "tile_grass": (grass_sheet(GRASS, seed=1), "grass (128 x 128 seamless sheet, 8 x 8 tiles)"),
        "tile_grass_autumn": (grass_sheet(GRASS_AUT, seed=1, flowers=False, leaves=True), "grass in autumn (seamless sheet)"),
        "tile_grass_winter": (snow_sheet(), "snow (seamless sheet)"),
        "tile_yard": (grass_sheet(GRASS, seed=11, flowers=False, tufts=110), "yard grass (seamless sheet)"),
        "tile_pen": (pen, "pasture grass (seamless sheet)"),
        "tile_path": (dirt_sheet(3), "dirt path (seamless sheet)"),
        "tile_cobble": (cobbles(), "town square cobbles (seamless sheet)"),
        "tile_field": (dirt_sheet(9, P("221614", "342220", "4a3028", "5e3e30", "704c38", "865e46", "9c7458", "b08c6c"), pebbles=8, ruts=False), "farm field earth (seamless sheet)"),
    }
