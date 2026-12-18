"""
Room floors and walls, second take (12-18).

Why: the first floors were 16 px tiles with 4 variants, so planks came out
short and even and read like brick, and the barn straw was pixel noise. The
walls were one fence-like tile used on every side.

Floors are now 64 x 64 seamless sheets (the map shows square (x mod 4, y mod 4)):
  tile_floor     honey-oak boards: long planks, joints at random, grain lines
  floor_oak      the same boards in dark walnut
  floor_flags    irregular flagstones with mortar, lit top-left rims
  floor_kitchen  terracotta quarry tiles with grout, a few chipped corners
  floor_straw    straw strewn on packed earth, drawn as strands (no noise)

edge_wall is 9 pieces of 16 x 16 for the ring of wall tiles round a room:
  0 back wall (floor below it): wall cap, plaster, chair rail, wainscot, skirting
  1 left wall, 2 right wall, 3 front wall: a lit wall cap, dark beyond it
  4-7 inside corners TL, TR, BL, BR (floor only diagonal)
  8 the soft shadow the back wall throws on the floor row under it
Preview: python3 floors2.py -> /tmp/floors2.png
"""
import math
import random
from PIL import Image
from pal import hexc, mix, new, put, get
from ground import P

N = 64

HONEY = P("3a2416", "5a3820", "7a4e2c", "94643a", "ac7a48", "c49258", "d8ac70")
WALNUT = P("1e140e", "2e1e14", "42291a", "573622", "6a432a", "7e5434", "946842")


def wp(im, x, y, c):
    put(im, x % N, y % N, c)


def wg(im, x, y):
    return get(im, x % N, y % N)


def boards(pal, seed):
    """Planks 4 px tall running left-right. Each row is cut into planks of
    random length (20-52 px) so the joints never line up into a brick
    pattern; each plank gets its own tone, a lit top row and a dark gap
    under it, a grain line or two and now and then a knot."""
    rng = random.Random(seed)
    im = new(N, N)
    tones = [pal[3], mix(pal[3], pal[4], 0.5), pal[4]]
    for row in range(N // 4):
        y0 = row * 4
        x = rng.randrange(N)
        start = x
        while True:
            ln = rng.randint(20, 52)
            if (x + ln) - start >= N:
                ln = start + N - x
            tone = rng.choice(tones)
            for i in range(ln):
                wp(im, x + i, y0, mix(tone, pal[5], 0.45))
                wp(im, x + i, y0 + 1, tone)
                wp(im, x + i, y0 + 2, tone)
                wp(im, x + i, y0 + 3, pal[1])
            # the joint at the plank's left end: dark, with the next plank's lit end
            wp(im, x, y0, pal[2]); wp(im, x, y0 + 1, pal[1]); wp(im, x, y0 + 2, pal[1])
            wp(im, x + 1, y0 + 1, mix(tone, pal[5], 0.3))
            # grain: a long thin streak a shade darker
            for _ in range(rng.choice((1, 1, 2))):
                if ln > 12:
                    gx = x + rng.randint(3, ln - 10)
                    gy = y0 + rng.choice((1, 2))
                    for i in range(rng.randint(5, 9)):
                        wp(im, gx + i, gy, mix(tone, pal[2], 0.45))
            # a knot sometimes
            if ln > 16 and rng.random() < 0.18:
                kx = x + rng.randint(5, ln - 6)
                wp(im, kx, y0 + 1, pal[2]); wp(im, kx + 1, y0 + 1, pal[1]); wp(im, kx + 1, y0 + 2, pal[2])
            x += ln
            if x - start >= N:
                break
    return im


def flagstones(seed=5):
    """Irregular flags: jittered points on a wrapping 4 x 4 grid, each pixel
    belongs to its nearest point (so stones are random polygons), with 1 px
    mortar where two stones meet and lit / shaded rims."""
    rng = random.Random(seed)
    tones = P("6e6862", "7a736c", "86807a", "736e6e", "807a70")
    pts = []
    for gy in range(4):
        for gx in range(4):
            pts.append((gx * 16 + rng.randint(3, 13), gy * 16 + rng.randint(3, 13), rng.choice(tones)))
    owner = [[0] * N for _ in range(N)]
    edge = [[False] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            ds = []
            for i, (px, py, _) in enumerate(pts):
                dx = min(abs(x - px), N - abs(x - px))
                dy = min(abs(y - py), N - abs(y - py))
                ds.append((dx * dx + dy * dy, i))
            ds.sort()
            owner[y][x] = ds[0][1]
            edge[y][x] = math.sqrt(ds[1][0]) - math.sqrt(ds[0][0]) < 1.1
    MORTAR = hexc("3e3934")
    im = new(N, N)
    for y in range(N):
        for x in range(N):
            if edge[y][x]:
                put(im, x, y, MORTAR)
                continue
            c = pts[owner[y][x]][2]
            up = edge[(y - 1) % N][x] or edge[y][(x - 1) % N]
            down = edge[(y + 1) % N][x] or edge[y][(x + 1) % N]
            if up:
                c = mix(c, hexc("b4aca2"), 0.45)
            elif down:
                c = mix(c, hexc("3e3934"), 0.35)
            put(im, x, y, c)
    # a few worn spots and hairline cracks
    for _ in range(6):
        x, y = rng.randrange(N), rng.randrange(N)
        if not edge[y][x]:
            wp(im, x, y, mix(wg(im, x, y), hexc("a29a90"), 0.4)); wp(im, x + 1, y, mix(wg(im, x + 1, y), hexc("a29a90"), 0.4))
    for _ in range(3):
        x, y = rng.randrange(N), rng.randrange(N)
        for k in range(rng.randint(3, 6)):
            if not edge[y % N][x % N]:
                wp(im, x, y, mix(wg(im, x, y), MORTAR, 0.6))
            x += 1
            y += rng.choice((0, 0, 1, -1))
    return im


def terracotta(seed=8):
    """8 x 8 quarry tiles laid square, 1 px grout. Three close clay tones
    picked per tile (never a checkerboard), a lit top-left rim, darker
    bottom-right, and a couple of chipped corners."""
    rng = random.Random(seed)
    CL = P("6e3a2a", "8a4a34", "a25a3e", "b06648", "bc7252", "cc8a66")
    GROUT = hexc("5e4a3e")
    im = new(N, N)
    for ty in range(N // 8):
        for tx in range(N // 8):
            base = rng.choice((CL[2], CL[3], CL[3], mix(CL[3], CL[4], 0.5)))
            for j in range(8):
                for i in range(8):
                    x, y = tx * 8 + i, ty * 8 + j
                    if i == 7 or j == 7:
                        c = GROUT
                    elif i == 0 or j == 0:
                        c = mix(base, CL[5], 0.4)
                    elif i == 6 or j == 6:
                        c = mix(base, CL[1], 0.45)
                    else:
                        c = base
                    put(im, x, y, c)
            if rng.random() < 0.12:
                # a chipped corner shows the grout bed
                cx, cy = tx * 8 + rng.choice((0, 5)), ty * 8 + rng.choice((0, 5))
                put(im, cx, cy, GROUT); put(im, cx + 1, cy, mix(GROUT, base, 0.5))
            if rng.random() < 0.25:
                # a darker scorch or stain spot
                sx, sy = tx * 8 + rng.randint(2, 4), ty * 8 + rng.randint(2, 4)
                put(im, sx, sy, mix(base, CL[1], 0.3)); put(im, sx + 1, sy, mix(base, CL[1], 0.3))
    return im


def straw(seed=12):
    """Packed earth with straw strewn over it, thick in drifts. Each strand is
    a short straight line (lit) with a darker pixel beside it, so it reads as
    a stalk lying on the ground, not as specks."""
    from ground import fbm, S as GS
    rng = random.Random(seed)
    EARTH = P("4a3624", "5e4630", "6e553a")
    ST = P("7a5e22", "a8862e", "cca844", "e2c460", "f0dc8c")
    f = fbm(seed, ((2, 0.6), (4, 0.4)))
    im = new(N, N)
    for y in range(N):
        for x in range(N):
            v = f[(y * 2) % GS][(x * 2) % GS]
            put(im, x, y, EARTH[1] if v < 0.5 else EARTH[2])
    # strands, denser where the field is high (drifts)
    dirs = [(1, 0), (1, 1), (1, -1), (2, 1), (2, -1), (1, 2)]
    for _ in range(300):
        x, y = rng.randrange(N), rng.randrange(N)
        v = f[(y * 2) % GS][(x * 2) % GS]
        if rng.random() > v * v * 1.6:
            continue
        dx, dy = rng.choice(dirs)
        ln = rng.randint(3, 6)
        lit = rng.choice((ST[2], ST[2], ST[3]))
        for k in range(ln):
            px = x + round(k * dx / max(abs(dx), abs(dy)))
            py = y + round(k * dy / max(abs(dx), abs(dy)))
            wp(im, px, py + 1, ST[0])      # its shadow first
        for k in range(ln):
            px = x + round(k * dx / max(abs(dx), abs(dy)))
            py = y + round(k * dy / max(abs(dx), abs(dy)))
            wp(im, px, py, lit if k else ST[1])
    return im


# ------------------------------------------------------------------ walls

PLASTER = P("8a7462", "a48c74", "bca486", "cfb99a")
PANEL = P("3a2416", "52341f", "6a442a", "82563a", "9a6a48")
CAP = P("1a120e", "2e2018", "4a3426", "6a4c36", "8a6646")
VOID = hexc("0e0a08")


def wall_edges():
    out = new(16 * 9, 16)

    def piece(i):
        im = new(16, 16)
        return im

    # 0 back wall: cap (top of the wall seen from above), then its face
    back = new(16, 16)
    for x in range(16):
        put(back, x, 0, CAP[1]); put(back, x, 1, CAP[3]); put(back, x, 2, CAP[2])
        for y in range(3, 9):
            put(back, x, y, PLASTER[2] if y > 3 else PLASTER[1])
        put(back, x, 9, PANEL[4])                          # chair rail
        for y in range(10, 14):
            put(back, x, y, PANEL[3] if x % 8 not in (0, 7) else PANEL[2])   # wainscot boards
        put(back, x, 14, PANEL[1]); put(back, x, 15, PANEL[0])  # skirting
    for x in (3, 11):
        put(back, x, 5, PLASTER[3])                        # a few lighter dabs in the plaster
    put(back, 7, 7, PLASTER[1])

    def side(left):
        im = new(16, 16)
        for y in range(16):
            for x in range(16):
                d = (15 - x) if left else x               # distance from the room side
                if d >= 6:
                    c = VOID
                elif d == 0:
                    c = CAP[0]                             # shadow edge into the room
                elif d == 1:
                    c = CAP[4] if left else CAP[3]
                else:
                    c = CAP[2] if (y + d) % 5 else CAP[1]
                put(im, x, y, c)
        return im

    left = side(True)
    right = side(False)
    front = new(16, 16)
    for x in range(16):
        for y in range(16):
            d = y                                         # distance from the room (above)
            c = VOID if d >= 6 else CAP[4] if d == 0 else CAP[3] if d == 1 else CAP[2]
            put(front, x, y, c)

    def corner(fx, fy):
        # a wall tile with floor only on a diagonal: just the cap's corner
        im = new(16, 16)
        for y in range(16):
            for x in range(16):
                put(im, x, y, VOID)
        for y in range(16):
            for x in range(16):
                cx = 15 - x if fx else x
                cy = 15 - y if fy else y
                d = max(cx, cy)
                if d < 6:
                    put(im, x, y, CAP[3] if d == 1 else CAP[2] if d > 1 else CAP[0])
        return im

    shadow = new(16, 16)
    for x in range(16):
        put(shadow, x, 0, (20, 12, 8, 120)); put(shadow, x, 1, (20, 12, 8, 60))
    # corners: TL = floor at bottom-right of this wall tile, etc.
    pieces = [back, left, right, front, corner(True, True), corner(False, True), corner(True, False), corner(False, False), shadow]
    for i, p in enumerate(pieces):
        out.alpha_composite(p, (i * 16, 0))
    return out


def all_floors():
    return {
        "tile_floor": (boards(HONEY, 2), "plank floor, honey oak (64 x 64 seamless)"),
        "floor_oak": (boards(WALNUT, 4), "plank floor, dark walnut (64 x 64 seamless)"),
        "floor_flags": (flagstones(), "flagstone floor (64 x 64 seamless)"),
        "floor_kitchen": (terracotta(), "terracotta tile floor (64 x 64 seamless)"),
        "floor_straw": (straw(), "straw on packed earth (64 x 64 seamless)"),
    }


if __name__ == "__main__":
    f = all_floors()
    names = list(f)
    out = Image.new("RGBA", (len(names) * 70, 64 + 24), (30, 30, 30, 255))
    for i, n in enumerate(names):
        out.paste(f[n][0], (i * 70, 0))
    out.alpha_composite(wall_edges(), (0, 70))
    out.resize((out.width * 4, out.height * 4), Image.NEAREST).save("/tmp/floors2.png")
    print("wrote /tmp/floors2.png")
