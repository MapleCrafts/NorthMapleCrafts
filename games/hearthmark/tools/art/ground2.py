"""
Ground, second take (12-18): grass, dirt path and town-square cobbles.

What changed from ground.py and why:
  * Grass is built from hundreds of tiny blade strokes, thicker in the lush
    (darker) patches, instead of the same little tuft stamped on a grid.
    Tone patches blend through a 1-2 px dither, so there are no hard contours.
  * Grass, yard and pen share one base layer (same seed), so where those
    ground types meet on the map there is no visible square seam. They only
    differ in how many blades and flowers sit on top.
  * The dirt path is calmer: soft worn patches, fine grit and small pebble
    clusters with a lit top and a shadow under them.
  * The square is laid in rows of setts (like a real town square) with soft
    mortar joints, instead of a busy crazy-paving of dark-rimmed stones.
  * The grass edge set gains rounded corners (outer + inner) so paths don't
    look like stair steps.

Every sheet is 128 x 128 and tiles seamlessly; the game shows tile (x, y)
as square (x mod 8, y mod 8).

Preview: python3 ground2.py  -> /tmp/ground2.png
"""
import math
import random
from pal import hexc, mix, new, put, get
from ground import noise, fbm, wput, wget, scatter, GRASS_AUT, SNOW, P

# richer grass ramp: blue-green darks up to warm yellow-green lights (hue-shifted, saturated)
GRASS = P("12301e", "1b4826", "27662c", "3a8430", "52a036", "72ba3e", "9ad04a", "c6e46e")

S = 128
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither_tones(f, cuts, band=0.035):
    """Quantise a 0..1 field into len(cuts)+1 tones; near each cut the 4x4
    Bayer pattern mixes the two neighbours, so patch edges are soft."""
    out = [[0] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            v = f[y][x] + (BAYER[y % 4][x % 4] / 15.0 - 0.5) * band * 2
            i = 0
            for c in cuts:
                if v >= c:
                    i += 1
            out[y][x] = i
    return out


# ------------------------------------------------------------------ grass

def grass_base(pal, seed=1):
    """The shared base layer: 4 tones of green in big soft patches, from a
    cool shaded green to a warm sunny one. Patch edges are broken up by fine
    noise (organic, no checkerboard dither)."""
    f = fbm(seed, ((3, 0.5), (6, 0.3), (12, 0.14), (32, 0.06)))
    fine = noise(seed + 9, 64)
    tones = [mix(pal[2], pal[3], 0.55), pal[3], mix(pal[3], pal[4], 0.55), pal[4]]
    im = new(S, S)
    idx = [[0] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            v = f[y][x] + (fine[y][x] - 0.5) * 0.07
            i = 0 if v < 0.40 else 1 if v < 0.50 else 2 if v < 0.60 else 3
            idx[y][x] = i
            put(im, x, y, tones[i])
    return im, idx, tones


def clump(im, x, y, pal, n, lean, lush, rng):
    """A clump of thin blades fanning out from one root, with a dark gap
    between blades: shaded blades on the left, sunlit ones on the right,
    and a bright tip on the tallest. Reads as real grass, not a blob."""
    offs = {2: (-1, 1), 3: (-2, 0, 2), 4: (-3, -1, 1, 3), 5: (-4, -2, 0, 2, 4)}[n]
    hs = [2 + (2 - abs(o) // 2) + (1 if lush else 0) + rng.randint(-1, 0) for o in offs]
    for o, h in zip(offs, hs):
        side = -1 if o < 0 else 1 if o > 0 else 0
        for j in range(h):
            # blades splay outward as they rise
            xx = x + o + (side if j >= h - 2 and o != 0 else 0) + (lean if j == h - 1 else 0)
            if j == 0:
                c = pal[1]
            elif j == h - 1:
                c = pal[6] if side >= 0 else pal[5]
            else:
                c = pal[5] if side > 0 else pal[4] if side == 0 else pal[3]
            wput(im, xx, y - j, c)
        wput(im, x + o, y + 1, mix(wget(im, x + o, y + 1), pal[1], 0.45))      # root shadow


# Hand-drawn tufts. L = sunlit tip, l = tip in shade, M = blade, m = blade in
# shade, D = dark gap / root, '.' = see-through. Lit from the top right.
TUFTS = [
    ["L.....L",
     "M..L..M",
     "mM.M.Mm",
     ".mMmMm.",
     "..DDD.."],
    ["..L..",
     "l.M.L",
     "m.M.M",
     "mMmMm",
     ".DDD."],
    ["....L.",
     ".l..M.",
     ".m.MM.",
     "mm.Mm.",
     "mMmMm.",
     ".DDDD."],
    ["l.L",
     "mLM",
     "DDD"],
    [".L...L.",
     ".M.l.M.",
     "MM.m.MM",
     "mMMmMMm",
     ".DDDDD."],
]


def tuft_sprite(im, x, y, pal, k, flip):
    rows = TUFTS[k]
    w, h = len(rows[0]), len(rows)
    col = {"L": pal[6], "l": pal[5], "M": pal[5], "m": pal[3], "D": pal[2]}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            ii = (w - 1 - i) if flip else i
            if flip and ch in "Ll":
                ch = "l" if ch == "L" else "L"
            wput(im, x + ii - w // 2, y + j - h + 1, col[ch])


def grass_sheet(pal=GRASS, seed=1, density=1.0, flowers=True, leaves=False, blade_seed=None):
    im, idx, tones = grass_base(pal, seed)
    rng = random.Random(blade_seed if blade_seed is not None else seed + 1000)
    # a few lone specks so open ground isn't flat
    for _ in range(int(S * S * 0.012)):
        x, y = rng.randrange(S), rng.randrange(S)
        wput(im, x, y, pal[5] if idx[y][x] >= 2 else pal[2])
    # hand-drawn tufts, in little groups, thickest in the lush (dark) patches;
    # drawn top to bottom so nearer tufts overlap the ones behind
    spots = []
    for (x, y) in scatter(rng, int(110 * density), 9):
        t = idx[y][x]
        if t == 3 and rng.random() < 0.6:
            continue
        n = {0: rng.randint(3, 5), 1: rng.randint(2, 4), 2: rng.randint(1, 2), 3: 1}[t]
        for _ in range(n):
            spots.append((x + rng.randint(-5, 5), y + rng.randint(-3, 3)))
    spots.sort(key=lambda p: p[1])
    for (x, y) in spots:
        tuft_sprite(im, x, y, pal, rng.randrange(len(TUFTS)), rng.random() < 0.5)
    if flowers:
        kinds = [(hexc("f8f4ec"), hexc("f2d45a")), (hexc("f6d040"), hexc("e88a20")), (hexc("f4a8c8"), hexc("fae070")),
                 (hexc("a8b8f8"), hexc("f8f0c0"))]
        for (x, y) in scatter(rng, 6, 40):
            petal, centre = kinds[rng.randrange(len(kinds))]
            for _ in range(rng.randint(3, 6)):
                fx, fy = x + rng.randint(-6, 6), y + rng.randint(-4, 4)
                wput(im, fx, fy + 1, pal[2]); wput(im, fx, fy + 2, pal[2])
                wput(im, fx - 1, fy, petal); wput(im, fx + 1, fy, petal); wput(im, fx, fy - 1, petal)
                wput(im, fx, fy, centre)
                wput(im, fx + 1, fy + 1, mix(petal, pal[1], 0.45))
    if leaves:
        L = [hexc("c8502a"), hexc("e08a30"), hexc("a83a2a"), hexc("f0b040")]
        for (x, y) in scatter(rng, 46, 9):
            c = L[rng.randrange(len(L))]
            wput(im, x, y, c); wput(im, x + 1, y, mix(c, (40, 20, 20, 255), 0.3))
            if rng.random() < 0.5:
                wput(im, x, y + 1, mix(c, (40, 20, 20, 255), 0.5))
    return im


# ------------------------------------------------------------------ dirt path

DIRT = P("3e2a1a", "5e4026", "7e5a32", "9a7440", "b08a4e", "c29e60", "d2b274", "e2c88e")
FIELD = P("1e1410", "2e1e16", "442c1e", "5a3c28", "6e4c32", "84603e", "9a744e", "b08c66")
STONE = P("3e3430", "5a4c42", "76665a", "928070", "ac9a86", "c4b29c", "dacab2")


def pebble(im, x, y, w, h, ground):
    """A small stone sitting in the dirt: lit top, darker base, a dark rim
    underneath and a soft shadow on the dirt below it."""
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1)) and (j in (0, h - 1)) and w > 2 and h > 1:
                continue
            c = STONE[5] if j == 0 else STONE[3] if j == h - 1 else STONE[4]
            wput(im, x + i, y + j, mix(c, ground, 0.2))
    for i in range(w):
        if not (i in (0, w - 1) and w > 2):
            wput(im, x + i, y + h, mix(ground, DIRT[1], 0.55))


def dirt_sheet(seed=3, pal=DIRT, pebbles=34):
    f = fbm(seed, ((3, 0.5), (6, 0.3), (16, 0.2)))
    tones = [mix(pal[3], pal[4], 0.6), mix(pal[3], pal[4], 0.85), pal[4], mix(pal[4], pal[5], 0.35)]
    idx = dither_tones(f, (0.40, 0.52, 0.64), band=0.0)
    im = new(S, S)
    for y in range(S):
        for x in range(S):
            put(im, x, y, tones[idx[y][x]])
    rng = random.Random(seed)
    # fine grit
    for _ in range(int(S * S * 0.025)):
        x, y = rng.randrange(S), rng.randrange(S)
        c = get(im, x, y)
        put(im, x, y, mix(c, pal[6], 0.45) if rng.random() < 0.5 else mix(c, pal[2], 0.4))
    # tiny grains of grit sitting on the surface: a lit pixel with its shadow
    for (x, y) in scatter(rng, 150, 5):
        wput(im, x, y, pal[6]); wput(im, x, y + 1, mix(wget(im, x, y + 1), pal[2], 0.5))
        if rng.random() < 0.3:
            wput(im, x + 1, y, pal[5])
    # small dents / footprints: 2 px darker smudges with a lit lower lip
    for (x, y) in scatter(rng, 16, 18):
        wput(im, x, y, mix(wget(im, x, y), pal[2], 0.35)); wput(im, x + 1, y, mix(wget(im, x + 1, y), pal[2], 0.35))
        wput(im, x, y + 1, mix(wget(im, x, y + 1), pal[6], 0.3))
    # pebbles, often in little groups of 2-3
    for (x, y) in scatter(rng, pebbles // 2, 16):
        for k in range(rng.choice((1, 2, 2, 3))):
            w, h = rng.choice(((2, 2), (3, 2), (3, 2), (4, 3), (2, 1)))
            pebble(im, x + rng.randint(-3, 3), y + rng.randint(-2, 2), w, h, tones[1])
    return im


# ------------------------------------------------------------------ town square setts

SETT = [P("4e4a4c", "625e5e", "78726e", "8c8680", "a09a92", "b6b0a6", "cac4b8"),     # cool grey
        P("54483e", "6a5c50", "807062", "948474", "a89886", "bcac98", "d0c2ac"),     # warm sandstone
        P("4a4842", "5e5c54", "747066", "88847a", "9c988c", "b0ac9e", "c6c2b2")]     # greenish grey
MORTAR = hexc("6a5e50")


COB = P("2e2420", "4a3c32", "6a5848", "88745e", "a48e74", "bea88a", "d6c2a2", "e8d8bc")
COB_GAP = hexc("3e3028")


def cobbles(seed=21, row_h=8, stone_w=11):
    """Rounded cobbles in staggered rows. Each stone is an oval with a lit
    top, a shaded lower third and a dark rim along its bottom, so it reads as
    a rounded stone sitting in the ground (not a flat brick). The gaps are
    dark earth, and they curve round each stone so no straight lines run
    across the square."""
    rng = random.Random(seed)
    im = new(S, S)
    for y in range(S):
        for x in range(S):
            put(im, x, y, COB_GAP)
    wear = fbm(seed + 5, ((3, 0.6), (6, 0.4)))
    rows = S // row_h
    for r in reversed(range(rows)):      # bottom rows first: each stone's dark rim lies over the one below
        cy0 = r * S / (S // row_h)          # rows spread to wrap exactly
        off = (stone_w / 2) * (r % 2)
        n = S // stone_w
        for k in range(n):
            w = S / n
            cx = k * w + off + rng.uniform(-0.8, 0.8)
            cy = cy0 + rng.uniform(-0.5, 0.5)
            rx = w / 2 - 0.3 + rng.uniform(-0.4, 0.3)
            ry = (S / (S // row_h)) / 2 - 0.1 + rng.uniform(-0.3, 0.2)
            v = wear[int(cy) % S][int(cx) % S] + rng.uniform(-0.08, 0.08)
            base = 3 if v < 0.45 else 4 if v < 0.6 else 5
            hue = rng.random()
            if rng.random() < 0.15:
                base = max(3, base - 1)                              # a few darker stones
            for yy in range(int(cy - ry) - 1, int(cy + ry) + 2):
                for xx in range(int(cx - rx) - 1, int(cx + rx) + 2):
                    nx, ny = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
                    d = abs(nx) ** 2.6 + abs(ny) ** 2.6      # a squarish oval: a worn, rounded cobble
                    if d > 1.0:
                        continue
                    # light from the top-left: brighter on the upper part
                    l = -0.25 * nx - 0.85 * ny
                    i = base + (1 if l > 0.3 else 0) - (1 if l < -0.35 else 0)
                    if d > 0.7 and ny > 0.3:
                        i = 1                                       # dark rim under the stone
                    elif d > 0.8 and ny < -0.2:
                        i = base + 2                                # light catching the top edge
                    elif d > 0.85:
                        i = base - 1
                    c = COB[max(0, min(7, i))]
                    if hue < 0.3:
                        c = mix(c, hexc("8a8a86"), 0.25)                 # a few cooler stones
                    wput(im, xx, yy, c)
            if rng.random() < 0.3:                                 # an odd chip or pit
                wput(im, int(cx + rng.uniform(-rx / 2, rx / 2)), int(cy), COB[base - 1])
    for (x, y) in scatter(rng, 18, 20):                    # moss in a few gaps
        if wget(im, x, y) == COB_GAP:
            wput(im, x, y, GRASS[3]); wput(im, x + 1, y, GRASS[4])
    return im


# ------------------------------------------------------------------ street cobbles, third take (12-18 morning)
# Alex: the big rounded cobbles in rows still read as a stone wall. These are
# small, packed, flat-topped and laid without rows.

COB2 = P("2c2420", "463a32", "5e5046", "766658", "8c7c6a", "a2927c", "b8a890", "ccbea4")
COB2_GAP = hexc("54463a")

def cobbles2(seed=21, step=6.4):
    """Small worn cobbles, packed the way a street is laid: a jittered grid of
    stone centres, each pixel belongs to the nearest centre (wrapping, so the
    sheet tiles), and a 1 px earth joint runs where two stones meet. Stones
    are low and flat seen from above: one lit pixel row on the top-left of
    each, one shaded row on the bottom-right, small tone shifts between
    stones, and no rows, so it never reads as a wall."""
    rng = random.Random(seed)
    n = int(S / step)
    st = S / n
    pts = []
    for j in range(n):
        for i in range(n):
            pts.append(((i + 0.5 + rng.uniform(-0.32, 0.32)) * st,
                        (j + 0.5 + rng.uniform(-0.32, 0.32)) * st, rng.random()))
    grid = {}
    for k, (x, y, _) in enumerate(pts):
        grid.setdefault((int(x // st) % n, int(y // st) % n), []).append(k)
    wear = fbm(seed + 5, ((2, 0.6), (5, 0.4)))
    im = new(S, S)
    own = [[-1] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            gx, gy = int(x // st), int(y // st)
            best = []
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    for k in grid.get(((gx + di) % n, (gy + dj) % n), []):
                        px, py, _ = pts[k]
                        dx = (x + 0.5 - px + S / 2) % S - S / 2
                        dy = (y + 0.5 - py + S / 2) % S - S / 2
                        best.append((dx * dx + dy * dy * 1.15, k, dx, dy))
            best.sort()
            d1, k, dx, dy = best[0]
            d2 = best[1][0]
            d3 = math.sqrt(best[2][0])
            edge = math.sqrt(d2) - math.sqrt(d1)
            own[y][x] = k
            if edge < 0.9 or d3 - math.sqrt(d1) < 2.1:
                put(im, x, y, COB2_GAP)
                continue
            v = wear[y][x] * 0.6 + pts[k][2] * 0.4
            base = 3 if v < 0.38 else 4 if v < 0.62 else 5
            r = math.sqrt(d1) / (st * 0.55)
            l = (-dx - dy) / (abs(dx) + abs(dy) + 0.01)
            i = base
            if edge < 1.8 and l > 0.25:
                i = base + 1                 # lit upper-left rim
            elif edge < 1.8 and l < -0.25:
                i = base - 1                 # shaded lower-right rim
            put(im, x, y, COB2[i])
    # a few chipped / sunken stones, and moss in some joints
    for _ in range(40):
        x, y = rng.randrange(S), rng.randrange(S)
        if get(im, x, y) != COB2_GAP:
            put(im, x, y, COB2[2])
    for _ in range(14):
        x, y = rng.randrange(S), rng.randrange(S)
        if get(im, x, y) == COB2_GAP:
            put(im, x, y, hexc("3a6a2c"))
    return im


# ------------------------------------------------------------------ grass edges with rounded corners

def grass_edge(pal=GRASS, seed=77, snow=False):
    """Twelve 16 x 16 overlays drawn on a path/field/square tile beside grass:
       0-3  grass reaching over the top, bottom, left, right edge
       4-7  outer corners (grass on two sides): top-left, top-right, bottom-left, bottom-right
       8-11 inner corners (grass only diagonally): the same four corners, a small round nub.
      12-15 second takes of the four sides (the game alternates them by tile).
    The grass colour matches the middle tones of the grass sheet."""
    from PIL import Image
    rng = random.Random(seed)
    base = mix(pal[3], pal[4], 0.6) if not snow else pal[5]
    lip = pal[5] if not snow else pal[7]
    tip = pal[6] if not snow else pal[7]
    shadow = (40, 26, 20, 70)

    def depth_profile(n, lo, hi):
        d, out = rng.randint(lo, hi), []
        for _ in range(n):
            d = max(lo, min(hi, d + rng.choice((-1, 0, 0, 1))))
            out.append(d)
        return out

    def top_piece():
        im = new(16, 16)
        dp = depth_profile(16, 2, 4)
        for x in range(16):
            for y in range(dp[x]):
                put(im, x, y, base if y < dp[x] - 1 else lip)
            if not snow:
                put(im, x, dp[x], shadow)
        for x in rng.sample(range(16), 4):            # blade tips hanging over
            put(im, x, dp[x], tip if not snow else lip)
        return im

    def bottom_piece(spots):
        b = top_piece().transpose(Image.FLIP_TOP_BOTTOM)
        if not snow:
            # a tuft or two at the grass edge below a path, growing up over the dirt
            for x in spots:
                tuft_sprite(b, x, 16 - 2, pal, rng.choice((1, 3, 0)), rng.random() < 0.5)
        return b

    top = top_piece()
    bot = bottom_piece((4, 12))
    left = top_piece().transpose(Image.TRANSPOSE)
    right = top_piece().transpose(Image.TRANSPOSE).transpose(Image.FLIP_LEFT_RIGHT)

    def corner(r, outer):
        """Grass filling the top-left corner as a quarter circle of radius r
        (outer) or a small round nub (inner); flipped for the other corners."""
        im = new(16, 16)
        for y in range(16):
            for x in range(16):
                if outer:   # the corner square minus a quarter circle centred at (r, r)
                    inside = x < r and y < r and math.hypot(x + 0.5 - r, y + 0.5 - r) > r - 0.5
                else:       # a small quarter-round nub in the corner
                    inside = math.hypot(x + 0.5, y + 0.5) < r
                if inside:
                    put(im, x, y, base)
        # lit rim + a soft shadow just outside it (read from a copy so the
        # shadow doesn't spread across the tile)
        src = im.copy()
        filled = lambda a, b: 0 <= a < 16 and 0 <= b < 16 and get(src, a, b)[3] > 0
        for y in range(16):
            for x in range(16):
                if not filled(x, y):
                    if not snow and (filled(x - 1, y) or filled(x, y - 1)):
                        put(im, x, y, shadow)
                elif any(0 <= a < 16 and 0 <= b < 16 and not filled(a, b) for a, b in [(x + 1, y), (x, y + 1)]):
                    put(im, x, y, lip)
        return im

    tl_o = corner(7, True)
    tl_i = corner(4, False)
    out = new(16 * 16, 16)
    pieces = [top, bot, left, right,
              tl_o, tl_o.transpose(Image.FLIP_LEFT_RIGHT), tl_o.transpose(Image.FLIP_TOP_BOTTOM), tl_o.transpose(Image.ROTATE_180),
              tl_i, tl_i.transpose(Image.FLIP_LEFT_RIGHT), tl_i.transpose(Image.FLIP_TOP_BOTTOM), tl_i.transpose(Image.ROTATE_180)]
    # 12-15: a second take of each side, so a long edge doesn't repeat every tile
    pieces += [top_piece(), bottom_piece((9,)), top_piece().transpose(Image.TRANSPOSE),
               top_piece().transpose(Image.TRANSPOSE).transpose(Image.FLIP_LEFT_RIGHT)]
    for i, f in enumerate(pieces):
        out.alpha_composite(f, (i * 16, 0))
    return out


def all_ground():
    return {
        "tile_grass": (grass_sheet(GRASS, seed=1, density=1.0), "grass (128 x 128 seamless sheet, 8 x 8 tiles)"),
        "tile_yard": (grass_sheet(GRASS, seed=1, density=0.6, flowers=False, blade_seed=11), "yard grass: same base as grass, fewer blades"),
        "tile_pen": (grass_sheet(GRASS, seed=1, density=1.4, flowers=False, blade_seed=21), "pasture grass: same base, longer and thicker"),
        "tile_grass_autumn": (grass_sheet(GRASS_AUT, seed=1, density=1.0, flowers=False, leaves=True), "grass in autumn (seamless sheet)"),
        "tile_path": (dirt_sheet(3), "dirt path (seamless sheet)"),
        "tile_cobble": (cobbles2(), "town square and Main Street cobbles (seamless sheet)"),
        "tile_field": (dirt_sheet(9, FIELD, pebbles=10), "farm field earth, rich and dark (seamless sheet)"),
    }


if __name__ == "__main__":
    from PIL import Image
    g = all_ground()
    names = ["tile_grass", "tile_yard", "tile_pen", "tile_path", "tile_cobble"]
    out = Image.new("RGBA", (len(names) * 138, 128 + 26), (30, 30, 30, 255))
    for i, n in enumerate(names):
        out.paste(g[n][0], (i * 138, 0))
    out.alpha_composite(grass_edge().resize((192, 16)), (0, 134))
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save("/tmp/ground2.png")
    print("wrote /tmp/ground2.png")
