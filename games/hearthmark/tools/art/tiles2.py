"""
Water, river banks, the Kettle Crossing bridge and the quarry floor (12-18).

Same rules as ground2.py:
  * one pixel grid, no soft gradients: every tone is a palette colour
  * light comes from the top-left
  * big shapes first (deep and shallow water, worn and fresh rock), then a
    few deliberate marks (ripples, cracks, rubble), never pixel noise

Sheets:
  tile_water   128 x 128 seamless; tile (x, y) shows square (x mod 8, y mod 8)
  edge_water   17 pieces of 16 x 16, drawn on a water tile beside land.
               0-15 the same layout as edge_grass (sides, outer corners,
               inner corners, second takes of the sides); 16 = the shadow a
               bridge casts on the water just below it.
  tile_bridge  4 variants of 16 x 16 deck planks (the game mixes them)
  edge_bridge  4 pieces of 16 x 16 drawn on a bridge tile: top rail, bottom
               rail (with the side beam), left end, right end
  tile_quarry  128 x 128 seamless cut-rock floor (also tinted for the cliffs)

Preview: python3 tiles2.py  -> /tmp/tiles2.png
"""
import math
import random
from PIL import Image
from pal import hexc, mix, new, put, get
from ground import noise, fbm, wput, wget, scatter, P
from ground2 import GRASS, DIRT, tuft_sprite

S = 128

# river water: deep blue-teal shadows up to pale foam (hue shifts toward cyan as it lightens)
WATER = P("173253", "1d4468", "235880", "2a6c96", "3484aa", "4c9ebe", "7cc0d4", "c2e8ee")


# ------------------------------------------------------------------ water

def noise2(seed, cx, cy):
    """Wrapping value noise with cx cells across and cy cells down, so the
    field can be stretched along the current and still tile seamlessly."""
    rng = random.Random(seed)
    g = [[rng.random() for _ in range(cx)] for _ in range(cy)]
    out = [[0.0] * S for _ in range(S)]
    for y in range(S):
        fy = y * cy / S
        y0 = int(fy) % cy; y1 = (y0 + 1) % cy
        ty = fy - int(fy); ty = ty * ty * (3 - 2 * ty)
        for x in range(S):
            fx = x * cx / S
            x0 = int(fx) % cx; x1 = (x0 + 1) % cx
            tx = fx - int(fx); tx = tx * tx * (3 - 2 * tx)
            a = g[y0][x0] + (g[y0][x1] - g[y0][x0]) * tx
            b = g[y1][x0] + (g[y1][x1] - g[y1][x0]) * tx
            out[y][x] = a + (b - a) * ty
    return out

def water_sheet(seed=41):
    """Three close water tones in long soft bands that run with the current
    (sideways), then ripples: thin pale dashes along the current, a darker
    pixel row under the longer ones, and a few glints."""
    a = noise2(seed, 2, 6)
    b = noise2(seed + 7, 4, 12)
    c = noise2(seed + 13, 8, 24)
    tones = [WATER[2], mix(WATER[2], WATER[3], 0.6), WATER[3]]
    im = new(S, S)
    for y in range(S):
        for x in range(S):
            v = a[y][x] * 0.55 + b[y][x] * 0.3 + c[y][x] * 0.15
            put(im, x, y, tones[0 if v < 0.45 else 1 if v < 0.57 else 2])
    rng = random.Random(seed)
    for (x, y) in scatter(rng, 85, 8):
        under = wget(im, x, y)
        n = rng.choice((2, 3, 3, 4, 5, 6))
        lit = WATER[4] if under != tones[2] else WATER[5]
        for i in range(n):
            wput(im, x + i, y, lit)
        if n >= 5:
            for i in range(1, n - 1):
                wput(im, x + i, y + 1, WATER[1] if under == tones[0] else WATER[2])
        if n >= 4 and rng.random() < 0.4:
            wput(im, x + 1, y, WATER[6])
    return im


def water_edge(seed=58, pal=GRASS, snow=False):
    """Banks drawn on a water tile where land touches it. The land part is
    grass (the same middle green as edge_grass). Under land that is ABOVE the
    water you see the earth bank face; along the other sides a pale band of
    shallow water and a line of foam."""
    rng = random.Random(seed)
    base = mix(pal[3], pal[4], 0.6) if not snow else pal[5]
    lip = pal[5] if not snow else pal[7]
    dark_edge = pal[2] if not snow else pal[3]
    BANK = [DIRT[2], DIRT[1], mix(DIRT[0], WATER[0], 0.5)]

    def profile(n, lo, hi):
        d, out = rng.randint(lo, hi), []
        for _ in range(n):
            d = max(lo, min(hi, d + rng.choice((-1, 0, 0, 0, 1))))
            out.append(d)
        return out

    def paint(land):
        """land(x, y) -> True where this 16 x 16 piece is land. Colours the
        land as grass and the water beside it as bank / shallows / foam."""
        im = new(16, 16)
        L = lambda x, y: 0 <= x < 16 and 0 <= y < 16 and land(x, y)
        for y in range(16):
            for x in range(16):
                if L(x, y):
                    c = base
                    if 0 <= y + 1 < 16 and not L(x, y + 1):
                        c = lip                       # sunlit grass lip over the bank
                    elif (0 <= x + 1 < 16 and not L(x + 1, y)) or (0 <= x - 1 < 16 and not L(x - 1, y)):
                        c = dark_edge
                    put(im, x, y, c)
                    continue
                # water: how far below land is this pixel (bank face)?
                k = next((k for k in (1, 2, 3) if L(x, y - k)), 0)
                if k:
                    put(im, x, y, BANK[k - 1])
                    continue
                if L(x, y - 4):
                    put(im, x, y, WATER[1])           # dark water in the bank's shadow
                    continue
                # distance to land sideways / from below: foam then shallows
                below = L(x, y + 1) or L(x, y + 2)
                beside = any(L(x + a * d, y) for a in (1, -1) for d in (1, 2))
                if below:
                    # the shore under the water catches the light: shallows, a broken foam line
                    if L(x, y + 1):
                        put(im, x, y, WATER[6] if (x * 5 + y) % 4 else WATER[5])
                    else:
                        put(im, x, y, WATER[5] if (x * 3 + y) % 5 else WATER[4])
                elif beside:
                    # side banks: a darker wet edge, then shallow water
                    if any(L(x + a, y) for a in (1, -1)):
                        put(im, x, y, DIRT[1])
                    else:
                        put(im, x, y, WATER[4])
        return im

    def side(kind):
        p = profile(16, 2, 4)
        if kind == "top":
            return paint(lambda x, y: y < p[x])
        if kind == "bottom":
            return paint(lambda x, y: y >= 16 - p[x] + 1)
        if kind == "left":
            return paint(lambda x, y: x < p[y] - 1)
        return paint(lambda x, y: x >= 16 - p[y] + 1)

    def corner(r, outer):
        # top-left variants; the others are flips. Bank faces stay correct
        # because paint() is re-run on the flipped land mask.
        if outer:
            m = lambda x, y: (x < r and y < r and math.hypot(x + 0.5 - r, y + 0.5 - r) > r - 0.5) or x < 2 or y < 2
        else:
            m = lambda x, y: math.hypot(x + 0.5, y + 0.5) < r
        return m

    def flipped(m, fx, fy):
        return lambda x, y: m(15 - x if fx else x, 15 - y if fy else y)

    pieces = [side("top"), side("bottom"), side("left"), side("right")]
    o = corner(7, True)
    i = corner(4, False)
    pieces += [paint(flipped(o, fx, fy)) for fx, fy in ((0, 0), (1, 0), (0, 1), (1, 1))]
    pieces += [paint(flipped(i, fx, fy)) for fx, fy in ((0, 0), (1, 0), (0, 1), (1, 1))]
    pieces += [side("top"), side("bottom"), side("left"), side("right")]
    # 16: the bridge's shadow on the water below it (3 px of dark, ragged)
    sh = new(16, 16)
    p = profile(16, 2, 4)
    for x in range(16):
        for y in range(p[x]):
            put(sh, x, y, WATER[0] if y < p[x] - 1 else WATER[1])
    pieces.append(sh)
    out = new(16 * len(pieces), 16)
    for n, pc in enumerate(pieces):
        out.alpha_composite(pc, (n * 16, 0))
    return out


# ------------------------------------------------------------------ bridge

WOOD = P("2a1a12", "4a2e1c", "6a4228", "8a5a34", "a87444", "c69258", "dcae72")
IRON = P("1c1c24", "34343e", "50505a")


def bridge_deck(seed):
    """Deck planks running across the way you walk (north-south), 4 px wide
    with dark gaps, grain lines, nail heads and a worn lighter track down
    the middle where carts roll."""
    rng = random.Random(seed)
    im = new(16, 16)
    for x in range(16):
        plank = x // 4
        tone = [WOOD[4], WOOD[3], WOOD[4], WOOD[3]][(plank + seed) % 4]
        for y in range(16):
            c = tone
            if x % 4 == 3:
                c = WOOD[1]                            # the gap between planks
            elif x % 4 == 0:
                c = mix(tone, WOOD[5], 0.5)            # lit left edge of the plank
            put(im, x, y, c)
    # grain: short darker streaks along each plank
    for _ in range(5):
        px = rng.randrange(4) * 4 + rng.choice((1, 2))
        y0 = rng.randrange(16)
        for y in range(y0, y0 + rng.choice((3, 4, 5))):
            put(im, px, y % 16, mix(get(im, px, y % 16), WOOD[2], 0.6))
    # nail heads where planks cross the beams (rows 3 and 12)
    for k in range(4):
        if (k + seed) % 2 == 0:
            put(im, k * 4 + 1, 3, IRON[1])
    # worn track (cart wheels): a lighter pixel here and there in rows 5-10
    for _ in range(4):
        x, y = rng.randrange(16), rng.randrange(5, 11)
        if x % 4 != 3:
            put(im, x, y, WOOD[5])
    return im


def bridge_edges():
    """0 top rail, 1 bottom rail + side beam, 2 left end, 3 right end."""
    top = new(16, 16)
    # the far rail, seen over the deck: posts, a beam on them, its shadow on the planks
    for x in range(16):
        put(top, x, 1, WOOD[5]); put(top, x, 2, WOOD[4]); put(top, x, 3, WOOD[2])
        put(top, x, 4, (30, 18, 12, 110)); put(top, x, 5, (30, 18, 12, 60))
    for px in (2, 10):
        for y in range(0, 8):
            put(top, px, y, WOOD[5] if y < 1 else WOOD[3])
            put(top, px + 1, y, WOOD[3] if y < 1 else WOOD[2])
        put(top, px, 8, (30, 18, 12, 110)); put(top, px + 1, 8, (30, 18, 12, 110))
    bot = new(16, 16)
    # the low rail along the front: posts, a beam, then the side of the bridge
    for px in (2, 10):
        for y in range(7, 12):
            put(bot, px, y, WOOD[5] if y == 7 else WOOD[3])
            put(bot, px + 1, y, WOOD[3] if y == 7 else WOOD[2])
    for x in range(16):
        put(bot, x, 8, WOOD[5]); put(bot, x, 9, WOOD[3])
        put(bot, x, 12, WOOD[2]); put(bot, x, 13, WOOD[2]); put(bot, x, 14, WOOD[1]); put(bot, x, 15, WOOD[0])
    for x in (1, 7, 13):
        put(bot, x, 13, IRON[2])                      # bolt heads on the side beam
    left = new(16, 16)
    for y in range(16):
        put(left, 0, y, WOOD[1]); put(left, 1, y, WOOD[2])   # the end beam, flush with the bank
    right = left.transpose(Image.FLIP_LEFT_RIGHT)
    out = new(64, 16)
    for n, pc in enumerate((top, bot, left, right)):
        out.alpha_composite(pc, (n * 16, 0))
    return out


def bridge_tiles():
    out = new(64, 16)
    for n in range(4):
        out.alpha_composite(bridge_deck(n), (n * 16, 0))
    return out


# ------------------------------------------------------------------ quarry

ROCK = P("2c2826", "433c38", "5c534c", "766b62", "8e8278", "a69a8e", "bcb2a6", "d2c8bc")


def quarry_sheet(seed=63):
    """Cut rock floor: broad worn and fresh patches, a few long cracks
    (dark line, lit lip under it), exposed slabs with a lit top-left edge,
    drill marks and rubble piles."""
    f = fbm(seed, ((3, 0.55), (6, 0.3), (12, 0.15)))
    fine = noise(seed + 3, 32)
    tones = [ROCK[3], mix(ROCK[3], ROCK[4], 0.5), ROCK[4]]
    im = new(S, S)
    for y in range(S):
        for x in range(S):
            v = f[y][x] + (fine[y][x] - 0.5) * 0.05
            put(im, x, y, tones[0 if v < 0.43 else 1 if v < 0.58 else 2])
    rng = random.Random(seed)
    # slabs: irregular flat faces of fresher rock, lit top-left rim,
    # dark bottom-right rim and a shadow under them
    for (x, y) in scatter(rng, 6, 40):
        w, h = rng.randint(7, 15), rng.randint(5, 9)
        cut = [rng.randint(0, 3) for _ in range(4)]   # chamfer each corner differently
        def inside(i, j):
            if not (0 <= i < w and 0 <= j < h):
                return False
            if i + j < cut[0] or (w - 1 - i) + j < cut[1] or i + (h - 1 - j) < cut[2] or (w - 1 - i) + (h - 1 - j) < cut[3]:
                return False
            return True
        for j in range(h + 1):
            for i in range(w + 1):
                if inside(i, j):
                    c = ROCK[5]
                    if not inside(i, j - 1) or not inside(i - 1, j):
                        c = ROCK[6]
                    elif not inside(i, j + 1) or not inside(i + 1, j):
                        c = ROCK[3]
                    wput(im, x + i, y + j, c)
                elif inside(i, j - 1) or inside(i - 1, j - 1):
                    wput(im, x + i, y + j, ROCK[2])   # shadow under the slab
    # cracks: a thin wandering line, sometimes forking
    def crack(x, y, dx, n):
        for k in range(n):
            wput(im, x, y, ROCK[2])
            x += dx
            if rng.random() < 0.4:
                y += rng.choice((-1, 1))
            if rng.random() < 0.08 and n - k > 5:
                crack(x, y, -dx if rng.random() < 0.5 else dx, (n - k) // 2)
    for (x, y) in scatter(rng, 6, 40):
        crack(x, y, rng.choice((-1, 1)), rng.randint(8, 16))
    # rubble: little groups of chips, lit top, shadow below
    for (x, y) in scatter(rng, 16, 22):
        for _ in range(rng.choice((2, 3, 4))):
            cx, cy = x + rng.randint(-3, 3), y + rng.randint(-2, 2)
            w = rng.choice((1, 2, 2, 3))
            for i in range(w):
                wput(im, cx + i, cy, ROCK[6] if i == 0 else ROCK[5])
                wput(im, cx + i, cy + 1, ROCK[2])
    # pale dust in the low spots
    for (x, y) in scatter(rng, 40, 12):
        wput(im, x, y, ROCK[6])
    return im


def all_tiles2():
    return {
        "tile_water": (water_sheet(), "river and pond water (128 x 128 seamless)"),
        "tile_quarry": (quarry_sheet(), "quarry floor, cut rock (128 x 128 seamless)"),
        "tile_cliff": (cliff_top(), "the high moor on the ridges round the valley (128 x 128 seamless)"),
    }


if __name__ == "__main__":
    w = water_sheet()
    q = quarry_sheet()
    e = water_edge()
    out = Image.new("RGBA", (128 * 2 + 10, 128 + 60), (30, 30, 30, 255))
    out.paste(w, (0, 0)); out.paste(q, (138, 0))
    out.alpha_composite(e, (0, 134))
    out.alpha_composite(bridge_tiles(), (0, 156)); out.alpha_composite(bridge_edges(), (70, 156))
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save("/tmp/tiles2.png")
    print("wrote /tmp/tiles2.png")


# ------------------------------------------------------------------ the ridges round the valley (12-18)

MOOR = P("1a2a20", "243a28", "2e4a2e", "3a5a34", "4a6c3c", "5e8046")
HEATHER = P("4a3048", "6a4462", "8a5a7a")
CROCK = P("22242a", "33363e", "464a52", "5c6068", "767a80", "9498a0", "b4b8bc")


def cliff_top(seed=81):
    """The high ground on the ridges: dark moor grass in soft patches, with
    grey rock breaking through, heather clumps and small tufts."""
    f = fbm(seed, ((3, 0.5), (6, 0.3), (12, 0.2)))
    fine = noise(seed + 4, 48)
    im = new(S, S)
    for y in range(S):
        for x in range(S):
            v = f[y][x] + (fine[y][x] - 0.5) * 0.07
            c = MOOR[2] if v < 0.45 else MOOR[3] if v < 0.6 else MOOR[4]
            put(im, x, y, c)
    rng = random.Random(seed)
    # rock breaking through: irregular slabs like the quarry's, in cool grey
    for (x, y) in scatter(rng, 16, 26):
        w, h = rng.randint(7, 16), rng.randint(5, 9)
        cut = [rng.randint(1, 3) for _ in range(4)]
        def inside(i, j):
            if not (0 <= i < w and 0 <= j < h):
                return False
            return not (i + j < cut[0] or (w - 1 - i) + j < cut[1] or i + (h - 1 - j) < cut[2] or (w - 1 - i) + (h - 1 - j) < cut[3])
        for j in range(h + 1):
            for i in range(w + 1):
                if inside(i, j):
                    c = CROCK[4]
                    if not inside(i, j - 1) or not inside(i - 1, j):
                        c = CROCK[5]
                    elif not inside(i, j + 1) or not inside(i + 1, j):
                        c = CROCK[2]
                    wput(im, x + i, y + j, c)
                elif inside(i, j - 1):
                    wput(im, x + i, y + j, MOOR[1])          # shadow on the grass under it
    # heather clumps: a few purple pixels with a dark one under each
    for (x, y) in scatter(rng, 22, 14):
        for _ in range(rng.randint(3, 6)):
            hx, hy = x + rng.randint(-2, 2), y + rng.randint(-1, 1)
            wput(im, hx, hy, HEATHER[2] if rng.random() < 0.5 else HEATHER[1]); wput(im, hx, hy + 1, HEATHER[0])
    # tufts
    for (x, y) in scatter(rng, 60, 9):
        wput(im, x, y, MOOR[5]); wput(im, x + 1, y - 1, MOOR[5]); wput(im, x + 2, y, MOOR[4]); wput(im, x + 1, y, MOOR[1])
    return im


def cliff_edges(seed=83):
    """16 x 16 pieces drawn on a ridge tile at its edge:
    0, 1 the rock face where the valley is below (two takes)
    2 the brink where the valley is above, 3 left side, 4 right side."""
    rng = random.Random(seed)

    def face():
        im = new(16, 16)
        # the rock: irregular facets (nearest-point cells, wrapping sideways
        # so neighbouring faces join), each lit on its top-left edge and
        # shaded bottom-right, darker toward the foot
        pts = [(rng.uniform(0, 16), rng.uniform(2, 16), rng.choice((CROCK[3], CROCK[3], CROCK[4], mix(CROCK[2], CROCK[3], 0.5)))) for _ in range(5)]
        def cell(x, y):
            ds = sorted((min(abs(x - px), 16 - abs(x - px)) ** 2 * 0.5 + (y - py) ** 2, k) for k, (px, py, _) in enumerate(pts))
            return ds[0][1], math.sqrt(ds[1][0]) - math.sqrt(ds[0][0])
        for y in range(3, 16):
            for x in range(16):
                k, gap = cell(x + 0.5, y + 0.5)
                c = pts[k][2]
                if gap < 0.9:
                    c = CROCK[1]                               # crack between facets
                else:
                    ku, _ = cell(x + 0.5, y - 0.5)
                    kl, _ = cell(x - 0.5, y + 0.5)
                    kd, _ = cell(x + 0.5, y + 1.5)
                    kr, _ = cell(x + 1.5, y + 0.5)
                    if ku != k or kl != k:
                        c = CROCK[5]
                    elif kd != k or kr != k:
                        c = CROCK[2]
                if y >= 13:
                    c = mix(c, CROCK[0], 0.3 + (y - 13) * 0.15)   # the foot, in shadow
                put(im, x, y, c)
        # the moor's edge hanging over the top of the face
        prof = []
        d = rng.randint(2, 4)
        for _ in range(16):
            d = max(2, min(5, d + rng.choice((-1, 0, 0, 1))))
            prof.append(d)
        for x in range(16):
            for y in range(prof[x]):
                put(im, x, y, MOOR[3] if y < prof[x] - 1 else MOOR[5])
            put(im, x, prof[x], CROCK[1])                   # its shadow on the rock
        for x in rng.sample(range(16), 4):                  # grass blades over the edge
            put(im, x, prof[x], MOOR[4])
        return im

    brink = new(16, 16)
    for x in range(16):
        put(brink, x, 0, CROCK[1]); put(brink, x, 1, CROCK[5]); put(brink, x, 2, CROCK[4])
    for x in rng.sample(range(16), 5):
        put(brink, x, 3, CROCK[3])
    left = new(16, 16)
    for y in range(16):
        put(left, 0, y, CROCK[1]); put(left, 1, y, CROCK[5]); put(left, 2, y, CROCK[3])
    right = new(16, 16)
    for y in range(16):
        put(right, 15, y, CROCK[0]); put(right, 14, y, CROCK[2]); put(right, 13, y, CROCK[3])
    out = new(16 * 5, 16)
    for n, pc in enumerate((face(), face(), brink, left, right)):
        out.alpha_composite(pc, (n * 16, 0))
    return out
