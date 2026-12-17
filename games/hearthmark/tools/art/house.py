"""Hand-tuned building kit (second pass): roofs, walls, windows, doors, porches.

Every building image is its footprint (tiles x 16 px) plus SIDE px on the left
and right (for roof overhang) and TOP px above (for chimneys and ridges). The
footprint's bottom row is the image's bottom row; art.gd lines the image up
by its bottom centre, so any size works.

Light comes from the upper left. Each material has its own hand-picked ramp
(darkest first) rather than a computed one, so colours stay clean.
"""
from pal import hexc, mix, new, put, get, selout
import random

SIDE, TOP = 6, 26

def P(*hexes):
    return [hexc(h) for h in hexes]

# ---------------------------------------------------------------- palettes
SHINGLE_BROWN = P("2a1618", "45201e", "642e24", "84402c", "a25836", "be7444", "d69458", "e8b478")
SHINGLE_SLATE = P("16182a", "222640", "303656", "40486c", "545e84", "6c789c", "8a96b4", "aab4cc")
SHINGLE_PLUM = P("24142a", "3a1c3a", "52264e", "6c3262", "864478", "a05a8c", "ba78a2", "d49ab8")
SHINGLE_RED = P("2c1214", "4a1a1a", "6c2420", "8e3226", "ac4430", "c65c3c", "dc7c50", "eca06a")
SHINGLE_BLUE = P("141c2c", "1c2a44", "263c5e", "324e78", "426690", "5a80a8", "7a9cc0", "a0bcd6")
SHINGLE_MOSS = P("1e2a1c", "2c3e22", "3c5428", "526c30", "6c863a", "8aa04a")

CREAM = P("4e4048", "6e5c5c", "94806e", "baa284", "d6c09c", "e8d6b2", "f6e8c8", "fff6e0")
WHITE = P("3e3c4a", "5e5a68", "8a8494", "b2acb2", "d4ccc8", "e8e2da", "f6f2ea", "fffdf6")
STONE_W = P("24222e", "34323e", "4a4854", "62606c", "7c7a84", "96949c", "b0aeb4", "cac8cc")
FIELDSTONE = P("2a2630", "3c3640", "544c54", "6e6468", "887c7c", "a29690", "bcb0a6", "d4cabc")
BRICK = P("2a1416", "441c1c", "622622", "803226", "9c402c", "b45438", "c86c48", "d88a62")
MORTAR = P("5a5054", "7a7070", "9a8e88", "b8aca0", "d0c4b6")
PLASTER_P = P("4e3c4a", "6e5662", "94787e", "b89a9a", "d4b8b4", "e6d0ca", "f4e4dc", "fff4ee")
PLASTER_Y = P("4e4036", "6e5a44", "947a56", "b89a68", "d4b87e", "e6cc96", "f2deb0", "fcecc8")
TIMBER = P("1c1014", "2c1a18", "40241e", "563226", "6c4230", "84563c")
BARNRED = P("2a1012", "461818", "642020", "822a24", "9e382a", "b64c34", "c86444", "d88058")
WOODW = P("221416", "38221e", "543226", "70442e", "8c5836", "a66e42", "be8852", "d4a466")
GREEN_SH = P("14221e", "1e3226", "2a4630", "385e38", "4a7642", "62904e", "80aa62")
GLASS = P("161c30", "1e2a46", "2a3c5e", "3a5478", "52708e", "7898b0", "a8c4d4", "d8ecf0")
GLASS_LIT = P("6a3818", "9a5420", "c87a2c", "e8a040", "f8c460", "fcdc88", "fff0b8", "fffae0")
BRASS = P("3a2416", "6a4420", "9a6a2a", "c89a3a", "e8c05a", "f8e08a", "fff4c0")
IRON = P("16141e", "24222e", "363442", "4c4a5a", "686678", "8a889a", "b0aec0")
LEAFS = P("142a20", "1c3e28", "28562e", "3a7034", "50893c", "6ea44a", "92c05e", "b8d878")
DIRT = P("2e2224", "463430", "62483a", "7e5e48", "987658", "b08e6a")
SHADOW = (24, 18, 38, 255)

def dim(c, t):
    return mix(c, SHADOW, t)

class Canvas:
    def __init__(s, tw, th, top=TOP, side=SIDE):
        s.w, s.h = tw * 16, th * 16
        s.ox, s.oy = side, top
        s.im = new(s.w + 2 * side, s.h + top)
        s.rng = random.Random(tw * 131 + th * 17)

    # footprint coordinates: (0, 0) is the footprint's top-left
    def p(s, x, y, c):
        if c is not None:
            put(s.im, s.ox + x, s.oy + y, c)

    def g(s, x, y):
        return get(s.im, s.ox + x, s.oy + y)

    def rect(s, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                s.p(xx, yy, c)

    def darken(s, x, y, t):
        c = s.g(x, y)
        if c[3]:
            s.p(x, y, dim(c, t))

    def lighten(s, x, y, t, to=(255, 240, 200, 255)):
        c = s.g(x, y)
        if c[3]:
            s.p(x, y, mix(c, to, t))

    def done(s, outline=True):
        return selout(s.im) if outline else s.im

# ---------------------------------------------------------------- walls

def clapboard(cv, x0, y0, x1, y1, pal, board=4, seed=0):
    """Horizontal lapped boards. Each board's top row sits in the shadow of the one above."""
    rng = random.Random(seed)
    joints = {}
    for row in range((y1 - y0) // board + 2):
        xs, x = [], x0 + rng.randint(4, 30)
        while x < x1:
            xs.append(x)
            x += rng.randint(26, 46)
        joints[row] = set(xs)
    for y in range(y0, y1):
        row, k = (y - y0) // board, (y - y0) % board
        for x in range(x0, x1):
            i = 4
            if k == 0:
                i = 3
            elif k == 1:
                i = 5
            if x in joints[row] and k > 0:
                i = 3
            # a little grain
            if k > 1 and rng.random() < 0.05:
                i -= 1
            cv.p(x, y, pal[i])

def board_batten(cv, x0, y0, x1, y1, pal, seed=0):
    """Vertical barn boards (5 px) with raised battens over the joints."""
    rng = random.Random(seed)
    tone = [rng.choice((0, 0, 0, -1, 1)) for _ in range((x1 - x0) // 5 + 2)]
    for x in range(x0, x1):
        b, k = (x - x0) // 5, (x - x0) % 5
        for y in range(y0, y1):
            i = 4 + tone[b]
            if k == 0:
                i = 6          # batten, lit on its left
            elif k == 1:
                i = 2          # its shadow
            elif rng.random() < 0.04:
                i -= 1
            cv.p(x, y, pal[max(0, min(len(pal) - 1, i))])

def stones(cv, x0, y0, x1, y1, pal, mortar, seed=0, hmin=4, hmax=6, wmin=5, wmax=10):
    """Irregular coursed stone: rounded blocks of mixed size, lit top-left, mortar between."""
    rng = random.Random(seed)
    y = y0
    while y < y1:
        h = rng.randint(hmin, hmax)
        x = x0 - rng.randint(0, wmax // 2)
        while x < x1:
            w = rng.randint(wmin, wmax)
            tone = rng.choice((0, 0, 0, 1, -1, -1))
            for yy in range(y, min(y + h, y1)):
                for xx in range(max(x, x0), min(x + w, x1)):
                    dx, dy = xx - x, yy - y
                    if dy == h - 1 or dx == w - 1:
                        c = mortar[1]
                    else:
                        # rounded corners show mortar
                        corner = (dx == 0 and dy == 0) or (dx == w - 2 and dy == 0) or (dx == 0 and dy == h - 2) or (dx == w - 2 and dy == h - 2)
                        i = 4 + tone
                        if dy == 0 or dx == 0:
                            i += 1
                        if dy == h - 2 or dx == w - 2:
                            i -= 1
                        if dy == 1 and dx == 1:
                            i += 1
                        c = mortar[2] if corner else pal[max(0, min(len(pal) - 1, i))]
                        if not corner and rng.random() < 0.06:
                            c = pal[max(0, i - 1)]
                    cv.p(xx, yy, c)
            x += w
        y += h

def bricks(cv, x0, y0, x1, y1, pal, mortar, seed=0, bw=7, bh=3):
    rng = random.Random(seed)
    for y in range(y0, y1):
        row, k = (y - y0) // bh, (y - y0) % bh
        off = (bw // 2) if row % 2 else 0
        for x in range(x0, x1):
            b = (x - x0 + off) // bw
            kx = (x - x0 + off) % bw
            r2 = random.Random(row * 997 + b * 31 + seed)
            tone = r2.choice((0, 0, 0, 0, 1, -1, -1, -2))
            if k == bh - 1 or kx == bw - 1:
                c = mortar[3] if k == bh - 1 else mortar[2]
            else:
                i = 4 + tone
                if k == 0:
                    i += 1
                c = pal[max(0, min(len(pal) - 1, i))]
                if rng.random() < 0.05:
                    c = pal[max(0, i - 1)]
            cv.p(x, y, c)

def plaster(cv, x0, y0, x1, y1, pal, seed=0):
    rng = random.Random(seed)
    for y in range(y0, y1):
        for x in range(x0, x1):
            i = 5
            r = rng.random()
            if r < 0.08:
                i = 4
            elif r < 0.11:
                i = 6
            cv.p(x, y, pal[i])

def timber_v(cv, x, y0, y1, pal, w=3):
    for y in range(y0, y1):
        for i in range(w):
            cv.p(x + i, y, pal[4] if i == 0 else (pal[2] if i == w - 1 else pal[3]))

def timber_h(cv, x0, x1, y, pal, h=3):
    for x in range(x0, x1):
        for j in range(h):
            cv.p(x, y + j, pal[4] if j == 0 else (pal[1] if j == h - 1 else pal[3]))

def timber_d(cv, xa, ya, xb, yb, pal):
    n = max(abs(xb - xa), abs(yb - ya))
    for i in range(n + 1):
        x = round(xa + (xb - xa) * i / n)
        y = round(ya + (yb - ya) * i / n)
        cv.p(x, y, pal[4]); cv.p(x + 1, y, pal[3]); cv.p(x + 2, y, pal[2])

def foundation(cv, x0, x1, y0, y1, seed=0):
    stones(cv, x0, y0, x1, y1, FIELDSTONE, MORTAR, seed, 3, 4, 4, 8)
    for x in range(x0, x1):
        cv.p(x, y0, FIELDSTONE[6])
        cv.p(x, y1 - 1, dim(cv.g(x, y1 - 1), 0.35))

def wall_ao(cv, x0, x1, y0, y1, corners=True):
    """Darken the bottom of a wall and its two ends a touch (it sits in the ground)."""
    for y in range(y0, y1):
        f = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x1):
            t = 0
            if f > 0.82:
                t = 0.1
            if corners and x in (x1 - 1, x1 - 2):
                t += 0.18
            if t:
                cv.darken(x, y, t)

def eave_shadow(cv, x0, x1, y, depth=4):
    for j in range(depth):
        for x in range(x0, x1):
            cv.darken(x, y + j, (0.55, 0.38, 0.22, 0.1, 0.05)[min(j, 4)])

def corner_boards(cv, x0, x1, y0, y1, pal):
    for y in range(y0, y1):
        cv.p(x0, y, pal[6]); cv.p(x0 + 1, y, pal[5]); cv.p(x0 + 2, y, pal[4])
        cv.p(x1 - 3, y, pal[4]); cv.p(x1 - 2, y, pal[3]); cv.p(x1 - 1, y, pal[2])

# ---------------------------------------------------------------- roofs

def shingle_fill(cv, pixels, eave_of, pal, seed=0, course=5, base=4, light_of=None, moss=0.0, wmin=4, wmax=7, soft=False):
    """Shingles over a set of footprint pixels.
    eave_of(x) = the y of the eave edge below x (courses run parallel to it).
    light_of(x, y) -> shade offset (e.g. +1 near the ridge, -1 on a far plane)."""
    rng = random.Random(seed)
    bounds = {}
    tones = {}
    def course_bounds(c):
        if c not in bounds:
            r = random.Random(seed * 7919 + c)
            xs, x = set(), -40 + (r.randint(0, wmax) if wmin != wmax else (c % 2) * (wmin // 2))
            while x < cv.w + 40:
                xs.add(x)
                x += r.randint(wmin, wmax)
            bounds[c] = xs
        return bounds[c]
    moss_spots = []
    if moss and pixels:
        mr = random.Random(seed + 5)
        ys = [p[1] for p in pixels]
        lo, hi = min(ys), max(ys)
        for _ in range(int(moss * 12)):
            # mostly low on the roof, where water sits
            my = hi - abs(mr.gauss(0, (hi - lo) * 0.22))
            moss_spots.append((mr.randint(0, cv.w), my, mr.uniform(3, 7), mr.uniform(1.5, 3)))
    for (x, y) in pixels:
        d = eave_of(x) - 1 - y
        if d < 0:
            continue
        c, k = d // course, d % course       # k = 0 is the course's bottom row
        bs = course_bounds(c)
        # which shingle: the last boundary at or before x
        sx = x
        while sx not in bs and sx > -60:
            sx -= 1
        key = (c, sx)
        if key not in tones:
            tones[key] = rng.choice((0, 0, 0, 0, 0, 1, -1, -1))
        i = base + tones[key]
        edge = x in bs
        if soft:
            # small roofs at an angle: just a gentle line between courses
            i = base - 1 if k == course - 1 else base + (1 if k == 0 and tones[key] > 0 else 0)
        elif k == course - 1:
            i = base - 2 if (edge or tones[key] < 0) else base - 1   # shadow under the course above
        elif k == 0:
            # the lit bottom lip, on the lighter shingles only
            i = base + 1 if tones[key] >= 0 else base
            if edge:
                i = base - 1
        elif edge:
            i = base - 2 if k < course - 2 else base - 1
        elif k == course - 2:
            i -= 1
        if light_of:
            i += light_of(x, y)
        i = max(0, min(len(pal) - 1, i))
        col = pal[i]
        for (mx, my, rx, ry) in moss_spots:
            dd = ((x - mx) / rx) ** 2 + ((y - my) / ry) ** 2
            if dd < 1.0 and rng.random() < 1.15 - dd:
                col = mix(col, SHINGLE_MOSS[max(1, min(5, i))], 0.55 if dd > 0.5 else 0.8)
        cv.p(x, y, col)

def side_gable_roof(cv, x0, x1, ridge_y, eave_y, pal, seed=0, back=4, moss=0.3, fascia=None, wmin=4, wmax=7, course=5):
    """A roof whose ridge runs left-right: one big front slope, a sliver of the back slope above."""
    pixels = [(x, y) for y in range(ridge_y, eave_y) for x in range(x0, x1)]
    span = eave_y - ridge_y
    def light(x, y):
        f = (y - ridge_y) / span
        o = 0
        if f < 0.22:
            o += 1
        if f > 0.8:
            o -= 1
        if x < x0 + 3:
            o += 1
        if x > x1 - 4:
            o -= 1
        return o
    shingle_fill(cv, pixels, lambda x: eave_y, pal, seed, light_of=light, moss=moss, wmin=wmin, wmax=wmax, course=course)
    # back slope: darker, short courses
    for y in range(ridge_y - back, ridge_y):
        for x in range(x0 + 1, x1 - 1):
            i = 2 if (x + (y % 2) * 3) % 6 else 1
            cv.p(x, y, pal[i])
    # ridge cap: rounded tiles
    for x in range(x0, x1):
        k = (x - x0) % 6
        cv.p(x, ridge_y - 1, pal[6] if k in (1, 2, 3) else pal[5])
        cv.p(x, ridge_y, pal[4] if k != 5 else pal[2])
        cv.p(x, ridge_y + 1, pal[2] if k in (0, 5) else pal[3])
    # verge boards down the two ends
    tr = fascia or WHITE
    for y in range(ridge_y - back, eave_y):
        cv.p(x0, y, tr[5]); cv.p(x0 + 1, y, tr[4])
        cv.p(x1 - 2, y, tr[3]); cv.p(x1 - 1, y, tr[2])
    # fascia along the eave
    for x in range(x0, x1):
        cv.p(x, eave_y, tr[6]); cv.p(x, eave_y + 1, tr[4]); cv.p(x, eave_y + 2, tr[2])

def front_gable(cv, cx, half, apex_y, eave_y, top_y, pal, wallpal, trim, seed=0, wall_fn=None, fill_to=None):
    """A gable facing you: two roof planes meeting at a ridge down the middle (x = cx),
    a ^-shaped eave whose peak is at apex_y and ends at eave_y, and the triangle of
    wall under it. top_y = where the planes meet the main roof."""
    slope = (eave_y - apex_y) / half
    def eave_of(x):
        return int(round(apex_y + abs(x + 0.5 - cx) * slope))
    vslope = (eave_y - 2 - top_y) / half
    def valley_of(x):
        return int(round(top_y + abs(x + 0.5 - cx) * vslope))
    left = [(x, y) for x in range(cx - half, cx) for y in range(valley_of(x), eave_of(x))]
    right = [(x, y) for x in range(cx, cx + half) for y in range(valley_of(x), eave_of(x))]
    shingle_fill(cv, left, eave_of, pal, seed, course=4, light_of=lambda x, y: 1, wmin=60, wmax=80, soft=True)
    shingle_fill(cv, right, eave_of, pal, seed + 1, course=4, light_of=lambda x, y: -1, wmin=60, wmax=80, soft=True)
    # valleys where it meets the main roof (a dark flashing line, light just below)
    for x in range(cx - half, cx + half):
        v = valley_of(x)
        if v < eave_of(x):
            cv.p(x, v, pal[1])
            cv.darken(x, v - 1, 0.25)
    # ridge down the middle
    for y in range(top_y, apex_y + 1):
        cv.p(cx - 1, y, pal[6]); cv.p(cx, y, pal[3])
    # the wall triangle under the ^
    fill_to = fill_to or eave_y + 3
    for x in range(cx - half + 2, cx + half - 2):
        for y in range(eave_of(x) + 2, fill_to):
            if wall_fn:
                wall_fn(x, y)
            else:
                cv.p(x, y, wallpal[5])
    # barge boards along the ^, three px thick: lit top, then shadow
    for x in range(cx - half, cx + half):
        e = eave_of(x)
        lft = x < cx
        cv.p(x, e, trim[6] if lft else trim[5])
        cv.p(x, e + 1, trim[4] if lft else trim[3])
        cv.p(x, e + 2, trim[2])
        if fill_to > e + 3:
            cv.darken(x, e + 3, 0.4)
            cv.darken(x, e + 4, 0.18)
    return eave_of

# ---------------------------------------------------------------- windows and doors

def shutter(cv, x, y, w, h, pal):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            k = (yy - y)
            if xx == x or xx == x + w - 1 or yy == y or yy == y + h - 1:
                c = pal[5] if (xx == x or yy == y) else pal[2]
            else:
                c = pal[4] if k % 2 else pal[2]     # louvres
            cv.p(xx, yy, c)

def window(cv, x, y, w=12, h=16, frame=WHITE, glass=GLASS, curtains=None, shutters=None, box=None, panes=(2, 2), lit=False, header=True):
    g = GLASS_LIT if lit else glass
    # header trim
    if header:
        for xx in range(x - 2, x + w + 2):
            cv.p(xx, y - 3, frame[6]); cv.p(xx, y - 2, frame[4]); cv.p(xx, y - 1, frame[2])
    # frame
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            edge_l = xx in (x, x + 1)
            edge_r = xx in (x + w - 1, x + w - 2)
            edge_t = yy == y
            edge_b = yy == y + h - 1
            if edge_l or edge_t:
                c = frame[5] if (xx == x or edge_t) else frame[3]
            elif edge_r or edge_b:
                c = frame[3] if xx == x + w - 2 else frame[2]
            else:
                # glass: brighter sky reflection at the top, diagonal glints
                gy = (yy - y - 1) / max(1, h - 3)
                i = 2 if gy > 0.55 else 3
                if gy < 0.2:
                    i = 4
                if lit:
                    i = 4 if gy < 0.5 else 3
                dd = (xx - x) + (yy - y)
                if dd in (6, 7) or dd == 12:
                    i = min(7, i + 2)
                c = g[i]
            cv.p(xx, yy, c)
    ix0, ix1, iy0, iy1 = x + 2, x + w - 2, y + 1, y + h - 1
    # curtains, gathered at the sides
    if curtains:
        cp = curtains
        for yy in range(iy0, iy1):
            depth = 3 if yy - iy0 < (iy1 - iy0) * 0.55 else 2
            for j in range(depth):
                cv.p(ix0 + j, yy, cp[4] if j == 0 else cp[3] if j == 1 else cp[2])
                cv.p(ix1 - 1 - j, yy, cp[3] if j == 0 else cp[2] if j == 1 else cp[1])
        tie = iy0 + int((iy1 - iy0) * 0.55)
        cv.p(ix0, tie, cp[5]); cv.p(ix0 + 1, tie, cp[5]); cv.p(ix1 - 1, tie, cp[4]); cv.p(ix1 - 2, tie, cp[4])
        for xx in range(ix0, ix1):
            cv.p(xx, iy0, cp[2])           # rod / valance
    # mullions
    nx, ny = panes
    for i in range(1, nx):
        mx = x + round(w * i / nx) - (1 if w % 2 == 0 else 0)
        for yy in range(iy0, iy1):
            cv.p(mx, yy, frame[4])
    for j in range(1, ny):
        my = y + round(h * j / ny)
        for xx in range(ix0, ix1):
            cv.p(xx, my, frame[4])
        for xx in range(ix0, ix1):
            cv.darken(xx, my + 1, 0.2)
    # sill
    for xx in range(x - 2, x + w + 2):
        cv.p(xx, y + h, frame[6]); cv.p(xx, y + h + 1, frame[3])
        cv.darken(xx, y + h + 2, 0.35)
    if shutters:
        shutter(cv, x - 6, y, 5, h, shutters)
        shutter(cv, x + w + 1, y, 5, h, shutters)
        for yy in range(y, y + h):
            cv.darken(x + w + 6, yy, 0.25)
    if box:
        flower_box(cv, x - 1, y + h + 1, w + 2, box)

def flower_box(cv, x, y, w, colours):
    rng = random.Random(x * 7 + y)
    for xx in range(x, x + w):
        cv.p(xx, y + 1, WOODW[5]); cv.p(xx, y + 2, WOODW[4]); cv.p(xx, y + 3, WOODW[2])
        cv.darken(xx, y + 4, 0.35)
    cv.p(x, y + 2, WOODW[6]); cv.p(x + w - 1, y + 2, WOODW[3])
    # leaves spilling over the top and trailing down the front
    for xx in range(x, x + w):
        h = rng.choice((1, 2, 2, 3))
        for j in range(h):
            cv.p(xx, y - j, LEAFS[4 if (xx + j) % 3 else 5] if j < h - 1 else LEAFS[6])
        if rng.random() < 0.25:
            cv.p(xx, y + 3, LEAFS[3]); cv.p(xx, y + 4, LEAFS[2])
    for xx in range(x + 1, x + w - 1, 2):
        col = rng.choice(colours)
        fp = P(*col) if isinstance(col, tuple) else col
        yy = y - rng.choice((1, 2))
        cv.p(xx, yy, fp[1]); cv.p(xx, yy - 1, fp[2])
        if rng.random() < 0.5:
            cv.p(xx + 1, yy, fp[0])

def door(cv, x, y, w, h, pal, frame=WHITE, transom=True, panels=True, glass_top=False, knob_right=True, arch=False):
    """A recessed panel door with a trim frame and a step below."""
    # frame
    for yy in range(y - 3, y + h):
        for xx in range(x - 3, x + w + 3):
            if x <= xx < x + w and yy >= y:
                continue
            lt = xx < x or yy < y
            c = frame[5] if (xx == x - 3 or yy == y - 3) else frame[4] if lt else frame[2]
            if xx >= x + w:
                c = frame[3] if xx == x + w else frame[2]
            cv.p(xx, yy, c)
    ty = y
    if transom:
        for xx in range(x, x + w):
            for yy in range(y, y + 4):
                i = 4 if (xx - x + yy - y) % 5 else 6
                cv.p(xx, yy, GLASS[i] if yy > y else frame[3])
            cv.p(xx, y + 4, frame[4])
        for xx in range(x + 2, x + w - 1, 3):
            for yy in range(y + 1, y + 4):
                cv.p(xx, yy, frame[4])
        ty = y + 5
    for yy in range(ty, y + h):
        for xx in range(x, x + w):
            if arch and yy < ty + 3:
                d = min(xx - x, x + w - 1 - xx)
                if d < 3 - (yy - ty):
                    cv.p(xx, yy, frame[4])
                    continue
            i = 4
            if xx == x:
                i = 2             # the recess shadow on the left edge... light comes from the left
            if yy == ty:
                i = 2
            if xx == x + w - 1:
                i = 3
            cv.p(xx, yy, pal[i])
    if panels:
        ph = (y + h - ty - 4) // 2
        for (py0, py1) in ((ty + 2, ty + 2 + ph - 1), (ty + 3 + ph, y + h - 2)):
            for (px0, px1) in ((x + 2, x + w // 2 - 1), (x + w // 2 + 1, x + w - 2)):
                for yy in range(py0, py1):
                    for xx in range(px0, px1):
                        i = 3
                        if yy == py0 or xx == px0:
                            i = 2
                        if yy == py1 - 1 or xx == px1 - 1:
                            i = 5
                        cv.p(xx, yy, pal[i])
    if glass_top:
        gy0, gy1 = ty + 2, ty + 2 + (y + h - ty) // 3
        for yy in range(gy0, gy1):
            for xx in range(x + 2, x + w - 2):
                cv.p(xx, yy, GLASS[3] if (xx + yy) % 7 else GLASS[6])
    kx = x + w - 3 if knob_right else x + 2
    ky = ty + (y + h - ty) // 2 + 1
    cv.p(kx, ky, BRASS[5]); cv.p(kx, ky + 1, BRASS[2]); cv.p(kx - 1 if knob_right else kx + 1, ky, BRASS[3])

def step(cv, x, y, w, pal=FIELDSTONE):
    for xx in range(x, x + w):
        cv.p(xx, y, pal[6]); cv.p(xx, y + 1, pal[4]); cv.p(xx, y + 2, pal[2])
    cv.p(x, y + 1, pal[5]); cv.p(x + w - 1, y + 1, pal[2])

def stone_chimney(cv, x, y_top, y_bot, w=10, pal=FIELDSTONE, seed=0):
    stones(cv, x, y_top + 3, x + w, y_bot, pal, MORTAR, seed, 3, 4, 4, 7)
    # lit left edge, shaded right
    for yy in range(y_top + 3, y_bot):
        cv.lighten(x, yy, 0.25)
        cv.darken(x + w - 1, yy, 0.3)
        cv.darken(x + w - 2, yy, 0.15)
    # cap and flue
    for xx in range(x - 1, x + w + 1):
        cv.p(xx, y_top + 1, pal[6]); cv.p(xx, y_top + 2, pal[3])
    for xx in range(x + 2, x + w - 2):
        cv.p(xx, y_top, IRON[1]); cv.p(xx, y_top + 1, IRON[0] if xx not in (x + 2, x + w - 3) else pal[5])
    # shadow it throws down-right on the roof
    for yy in range(y_bot, y_bot + 3):
        for xx in range(x + 1, x + w + 2):
            cv.darken(xx, yy, 0.38 - 0.1 * (yy - y_bot))
    for yy in range(y_top + 4, y_bot):
        cv.darken(x + w, yy, 0.35); cv.darken(x + w + 1, yy, 0.18)

def brick_chimney(cv, x, y_top, y_bot, w=8, seed=0):
    bricks(cv, x, y_top + 3, x + w, y_bot, BRICK, MORTAR, seed, 4, 2)
    for yy in range(y_top + 3, y_bot):
        cv.lighten(x, yy, 0.2)
        cv.darken(x + w - 1, yy, 0.3)
    for xx in range(x - 1, x + w + 1):
        cv.p(xx, y_top + 1, FIELDSTONE[6]); cv.p(xx, y_top + 2, FIELDSTONE[3])
    for xx in range(x + 1, x + w - 1):
        cv.p(xx, y_top, IRON[1])
    for yy in range(y_bot, y_bot + 3):
        for xx in range(x + 1, x + w + 2):
            cv.darken(xx, yy, 0.38 - 0.1 * (yy - y_bot))
    for yy in range(y_top + 4, y_bot):
        cv.darken(x + w, yy, 0.35); cv.darken(x + w + 1, yy, 0.18)

def sconce(cv, x, y, lit=True):
    """A small wall lantern: bracket, cap, glass, base."""
    cv.p(x - 1, y, IRON[3]); cv.p(x, y, IRON[4]); cv.p(x + 1, y + 1, IRON[2])
    for xx in range(x + 1, x + 6):
        cv.p(xx, y + 1, IRON[4] if xx < x + 4 else IRON[2])
    for yy in range(y + 2, y + 7):
        cv.p(x + 1, yy, IRON[3]); cv.p(x + 5, yy, IRON[1])
        for xx in range(x + 2, x + 5):
            cv.p(xx, yy, (GLASS_LIT[6] if yy in (y + 3, y + 4) else GLASS_LIT[4]) if lit else GLASS[3])
    for xx in range(x + 1, x + 6):
        cv.p(xx, y + 7, IRON[2])
    cv.p(x + 3, y + 8, IRON[1])

def planter(cv, x, y, pot="b8643c", leaves=LEAFS, flowers=None, w=7):
    """A clay pot with a round shrub, base at y."""
    pp = P("3a1c18", "5e2c22", "844030", "a85a3e", "c87a52", "e09a6c")
    for yy in range(y - 5, y):
        k = yy - (y - 5)
        inset = 1 if k >= 3 else 0
        for xx in range(x + inset, x + w - inset):
            i = 3
            if xx == x + inset:
                i = 4
            if xx >= x + w - inset - 2:
                i = 2
            if k == 0:
                i = 5
            cv.p(xx, yy, pp[i])
    rng = random.Random(x + y)
    cx, cy, r = x + w / 2 - 0.5, y - 9, w / 2 + 0.5
    for yy in range(int(cy - r - 1), y - 4):
        for xx in range(x - 1, x + w + 1):
            dx, dy = (xx - cx) / r, (yy - cy) / (r * 1.0)
            if dx * dx + dy * dy <= 1.05:
                i = 4
                if dx + dy < -0.6:
                    i = 6
                elif dx + dy < -0.1:
                    i = 5
                elif dx + dy > 0.7:
                    i = 2
                elif dx + dy > 0.3:
                    i = 3
                if rng.random() < 0.15:
                    i = max(1, i - 1)
                cv.p(xx, yy, leaves[i])
    if flowers:
        fp = P(*flowers)
        for _ in range(4):
            fx = x + rng.randint(0, w - 1)
            fy = int(cy) + rng.randint(-2, 2)
            cv.p(fx, fy, fp[2]); cv.p(fx, fy - 1, fp[1] if rng.random() < 0.5 else fp[2])

def ivy(cv, x, y_bot, height, seed=0, spread=6):
    """A climbing vine: a wandering stem with clumps of three-pixel leaves."""
    rng = random.Random(seed)
    for stem in range(2):
        sx = x + 1 + stem * 3
        for yy in range(y_bot - 1, y_bot - height + stem * 8, -1):
            sx += rng.choice((0, 0, 0, 1, -1))
            sx = max(x, min(x + spread, sx))
            cv.p(sx, yy, LEAFS[1])
            if rng.random() < 0.45:
                lx = sx + rng.choice((-1, 1))
                light = rng.random() < 0.5
                cv.p(lx, yy, LEAFS[5 if light else 4]); cv.p(lx + (1 if lx > sx else -1), yy, LEAFS[4 if light else 3])
                cv.p(lx, yy - 1, LEAFS[6 if light else 5]); cv.p(lx, yy + 1, LEAFS[2])

def bush(cv, x, y_bot, w, h, seed=0, leaves=LEAFS, flowers=None):
    rng = random.Random(seed)
    lobes = [(x + w * t, y_bot - h * 0.5 - rng.uniform(-1, 1.5), w * 0.32 + rng.uniform(0, 1.2)) for t in (0.22, 0.5, 0.78)]
    for yy in range(y_bot - h - 2, y_bot):
        for xx in range(x - 2, x + w + 2):
            best = None
            for (cx, cy, r) in lobes:
                dx, dy = (xx - cx) / r, (yy - cy) / (r * 0.95)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    s = dx * 0.7 + dy * 0.8
                    if best is None or s < best:
                        best = s
            if best is None:
                continue
            i = 4
            if best < -0.55:
                i = 6
            elif best < -0.1:
                i = 5
            elif best > 0.6:
                i = 2
            elif best > 0.25:
                i = 3
            if rng.random() < 0.12:
                i = max(1, i - 1)
            if yy >= y_bot - 1:
                i = min(i, 2)
            cv.p(xx, yy, leaves[i])
    if flowers:
        fp = P(*flowers)
        for _ in range(w // 2):
            fx, fy = x + rng.randint(0, w - 1), y_bot - rng.randint(2, h)
            if cv.g(fx, fy)[3]:
                cv.p(fx, fy, fp[2])

def hip_roof(cv, x0, x1, ridge_y, eave_y, pal, seed=0, inset=None, fascia=None, wmin=5, wmax=6, course=4):
    """A hipped roof: a trapezoid front slope and two triangular end slopes."""
    inset = inset if inset is not None else (eave_y - ridge_y) // 2
    span = eave_y - ridge_y
    def lx(y):
        return x0 + inset * (eave_y - y) / span
    def rx(y):
        return x1 - inset * (eave_y - y) / span
    front = [(x, y) for y in range(ridge_y, eave_y) for x in range(x0, x1) if lx(y) <= x < rx(y)]
    left = [(x, y) for y in range(ridge_y, eave_y) for x in range(x0, x1) if x < lx(y)]
    right = [(x, y) for y in range(ridge_y, eave_y) for x in range(x0, x1) if x >= rx(y)]
    shingle_fill(cv, front, lambda x: eave_y, pal, seed, course=course, wmin=wmin, wmax=wmax,
                 light_of=lambda x, y: 1 if y < ridge_y + span * 0.2 else (-1 if y > ridge_y + span * 0.8 else 0))
    shingle_fill(cv, left, lambda x: eave_y, pal, seed + 1, course=course, wmin=wmin, wmax=wmax, light_of=lambda x, y: 1)
    shingle_fill(cv, right, lambda x: eave_y, pal, seed + 2, course=course, wmin=wmin, wmax=wmax, light_of=lambda x, y: -1)
    # hip ridges
    for y in range(ridge_y, eave_y):
        cv.p(int(lx(y)), y, pal[6]); cv.p(int(lx(y)) + 1, y, pal[3])
        cv.p(int(rx(y)) - 1, y, pal[5]); cv.p(int(rx(y)), y, pal[2])
    for x in range(int(lx(ridge_y)), int(rx(ridge_y)) + 1):
        cv.p(x, ridge_y - 1, pal[6]); cv.p(x, ridge_y, pal[5])
    tr = fascia or WHITE
    for x in range(x0, x1):
        cv.p(x, eave_y, tr[6]); cv.p(x, eave_y + 1, tr[4]); cv.p(x, eave_y + 2, tr[2])
