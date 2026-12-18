"""
The Old Town under the valley, second take (12-18): street floor, the
fallen-masonry heaps, buried house fronts, the gate and the sealed door, and
its two creatures (the Hollow and the rust-moth). Hand-placed pixel maps for
the creatures so every frame is the same design (no drift between frames).

Light comes from the top-left, as everywhere else.
Preview: python3 delve2.py -> /tmp/delve2.png
"""
import math
import random
from PIL import Image
from pal import hexc, mix, new, put, get, selout
from ground import P

# ------------------------------------------------------------------ the Hollow
# A Hollow is the dust-shade of someone who lived down here: a hooded shape
# of grey-violet dust, no face, two cold eye-lights, a ragged hem that drifts.
SHADE = {"o": hexc("0c0a12"), "1": hexc("1c1826"), "2": hexc("2c2638"), "3": hexc("3e364c"),
         "4": hexc("544a62"), "5": hexc("6e6480"), "6": hexc("8a80a0"),
         "e": hexc("3cc8b4"), "E": hexc("c8fff2")}

HOLLOW_BODY = [
    "................",
    "......oooo......",
    "....oo5665oo....",
    "...o56666543o...",
    "..o5664444432o..",
    "..o5641111123o..",
    "..o541E11E123o..",
    "..o541e11e123o..",
    "..o5441111223o..",
    "..o5544112233o..",
    ".o455442222332o.",
    ".o455443323332o.",
    "o45544332333322o",
    "o45544332333322o",
    "o45544332333332o",
    "o45544332333332o",
    "o45544332333322o",
    "o4554433233332 o",
]
# four hems (rows 18-19) so the bottom drifts while the body stays put
HEMS = [
    [".o4o54o32o33o2o.", "..o..o..o..o.o.."],
    ["o45o4o332o3o32o.", ".o..o..oo..o..o."],
    [".o54o43o32o33o2o", "..o..o..o..o..o."],
    ["o4o544o3o332o2o.", ".o.o..o.o...o..."],
]


def hollow_frame(k):
    rows = HOLLOW_BODY + HEMS[k]
    im = new(16, 20)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch not in ". ":
                put(im, x, y, SHADE[ch])
    # the dangling arms sway a pixel with the hem
    return im


def hollow():
    out = new(16 * 4, 20)
    for k in range(4):
        out.alpha_composite(hollow_frame(k), (k * 16, 0))
    return out


# ------------------------------------------------------------------ the rust-moth
RUST = {"o": hexc("1a0c08"), "1": hexc("4e2414"), "2": hexc("7a3a1c"), "3": hexc("a4522a"),
        "4": hexc("c8703a"), "5": hexc("e8a060"), "b": hexc("2a2630"), "B": hexc("4a4654"),
        "s": hexc("f0d8a0")}
MOTH_OPEN = [
    "................",
    "....o......o....",
    ".....o....o.....",
    "oooo..o..o..oooo",
    "o544o.oBBo.o443o",
    "o4s43ooBbo o3s3o",
    "o44332oBbo23322o",
    ".o3322oBbo2221o.",
    ".o3221oBbo1221o.",
    "..o21oobboo12o..",
    "..o42o.bb.o23o..",
    "..o32o.bb.o21o..",
    "...oo..oo..oo...",
    "................",
    "................",
    "................",
]
MOTH_UP = [
    "................",
    "....o......o....",
    ".....o....o.....",
    "......o..o......",
    "...ooooBBoooo...",
    "..o5443Bb3332o..",
    "..o4s32Bb2s21o..",
    "...o432Bb221o...",
    "....o32Bb21o....",
    ".....ooBboo.....",
    ".......bb.......",
    ".......bb.......",
    ".......oo.......",
    "................",
    "................",
    "................",
]


def moth_frame(rows):
    im = new(16, 16)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch not in ". ":
                put(im, x, y, RUST[ch])
    return im


def moth():
    out = new(32, 16)
    out.alpha_composite(moth_frame(MOTH_OPEN), (0, 0))
    out.alpha_composite(moth_frame(MOTH_UP), (16, 0))
    return out


# ------------------------------------------------------------------ the buried street

from ground import fbm, noise, wput, wget, scatter, S

STONE_D = P("141018", "1e1a24", "2a2532", "37313f", "453e4e", "554c5e", "6a6074")
DUST = P("2e2934", "3a3442", "47404f")


def street_floor(seed=71):
    """The old street under the dust: rounded setts in staggered rows (dark
    violet-grey, lit top rim, dark under-rim), half buried in drifts of
    settled dust, with a few cracks and loose chips."""
    rng = random.Random(seed)
    im = new(S, S)
    for y in range(S):
        for x in range(S):
            put(im, x, y, STONE_D[1])                       # the gaps between setts
    # rounded cobbles: jittered points on a wrapping 16 x 16 grid; each pixel
    # belongs to its nearest point; pixels close to the border between two
    # cobbles are the gap, so every cobble comes out as a rounded lump
    C = 8
    n = S // C
    pts = [[(gx * C + rng.uniform(1.5, 6.5), gy * C + rng.uniform(1.5, 6.5)) for gx in range(n)] for gy in range(n)]
    tone = [[rng.choice((STONE_D[3], STONE_D[3], STONE_D[4], mix(STONE_D[3], STONE_D[4], 0.5))) for _ in range(n)] for _ in range(n)]
    gap = [[True] * S for _ in range(S)]
    own = [[None] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            cx, cy = x // C, y // C
            ds = []
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    gx, gy = (cx + dx) % n, (cy + dy) % n
                    px, py = pts[gy][gx]
                    px += (cx + dx - gx) * C if False else 0
                    ddx = (x - px + S / 2) % S - S / 2
                    ddy = (y - py + S / 2) % S - S / 2
                    ds.append((ddx * ddx + ddy * ddy, gx, gy))
            ds.sort()
            d0, d1 = math.sqrt(ds[0][0]), math.sqrt(ds[1][0])
            if d1 - d0 > 1.6:
                gap[y][x] = False
                own[y][x] = (ds[0][1], ds[0][2])
    for y in range(S):
        for x in range(S):
            if gap[y][x]:
                continue
            gx, gy = own[y][x]
            c = tone[gy][gx]
            if gap[(y - 1) % S][x] or gap[y][(x - 1) % S]:
                c = mix(c, STONE_D[6], 0.5)                     # lit top-left rim
            elif gap[(y + 1) % S][x] or gap[y][(x + 1) % S]:
                c = STONE_D[2]                                  # shaded bottom-right
            put(im, x, y, c)
    # drifts of dust: flat soft-edged patches that cover the stones
    f = fbm(seed + 1, ((3, 0.6), (6, 0.3), (12, 0.1)))
    fine = noise(seed + 2, 32)
    for y in range(S):
        for x in range(S):
            v = f[y][x] + (fine[y][x] - 0.5) * 0.08
            if v > 0.6:
                put(im, x, y, DUST[1] if v < 0.67 else DUST[2])
    # cracks and chips
    for (x, y) in scatter(rng, 6, 40):
        for k in range(rng.randint(5, 10)):
            wput(im, x, y, STONE_D[0])
            x += 1
            y += rng.choice((0, 0, 1, -1))
    for (x, y) in scatter(rng, 18, 20):
        wput(im, x, y, STONE_D[5]); wput(im, x, y + 1, STONE_D[1])
    return im


BRICK = P("140e10", "22181a", "322226", "443034", "583e40", "6e5050")
ROCKW = P("0a080c", "141018", "1e1a24", "2a2532", "37313f")


def wall_pieces(seed=74):
    """64 x 16, four pieces for the street's walls:
    0 masonry of the buried houses (rows above the street)
    1 the same masonry where it meets the street: plinth and a shadow
    2 cellar rock below the street: a lit lip on top, rough rock under it
    3 deep rock (everywhere else)"""
    rng = random.Random(seed)
    out = new(64, 16)

    def masonry(im, foot):
        for y in range(16):
            for x in range(16):
                row = y // 4
                off = 4 if row % 2 else 0
                bx = (x + off) % 8
                c = BRICK[3] if (x + off) // 8 % 2 == row % 2 else BRICK[2]
                if y % 4 == 3 or bx == 7:
                    c = BRICK[1]                            # mortar
                elif y % 4 == 0:
                    c = mix(c, BRICK[5], 0.35)               # lit top of each block
                put(im, x, y, c)
        for _ in range(3):
            put(im, rng.randrange(16), rng.randrange(16), BRICK[1])
        if foot:
            for x in range(16):
                put(im, x, 12, BRICK[4]); put(im, x, 13, BRICK[3]); put(im, x, 14, BRICK[1]); put(im, x, 15, BRICK[0])

    def rock(im, lip):
        f = noise(seed + 9, 8)
        for y in range(16):
            for x in range(16):
                v = f[(y * 5) % S][(x * 5) % S]
                c = ROCKW[2] if v < 0.5 else ROCKW[3]
                put(im, x, y, c)
        for _ in range(4):
            x, y = rng.randrange(14), rng.randrange(4, 15)
            put(im, x, y, ROCKW[4]); put(im, x + 1, y, ROCKW[3]); put(im, x, y + 1, ROCKW[1])
        if lip:
            for x in range(16):
                put(im, x, 0, ROCKW[4]); put(im, x, 1, ROCKW[3])

    pcs = [new(16, 16) for _ in range(4)]
    masonry(pcs[0], False); masonry(pcs[1], True); rock(pcs[2], True); rock(pcs[3], False)
    for y in range(16):
        for x in range(16):
            put(pcs[3], x, y, mix(get(pcs[3], x, y), ROCKW[0], 0.5))
    for i, pc in enumerate(pcs):
        out.alpha_composite(pc, (i * 16, 0))
    return out


def rubble(seed):
    """A heap of fallen masonry filling a tile: broken blocks with lit tops,
    a snapped beam, dust at the foot. 16 x 16, 3 variants."""
    rng = random.Random(seed)
    im = new(16, 16)
    # dust skirt
    for x in range(1, 15):
        for y in range(12 + (1 if x in (1, 14) else 0), 15):
            put(im, x, y, DUST[1] if y < 14 else DUST[0])
    blocks = [(1, 9, 6, 5), (7, 9, 7, 5), (3, 4, 6, 6), (9, 4, 5, 5), (5, 1, 5, 4)]
    rng.shuffle(blocks)
    if seed % 3 == 1:
        # a snapped beam leaning across the heap
        for k in range(12):
            x, y = 2 + k, 4 + k // 3
            put(im, x, y, hexc("6a4a34")); put(im, x, y + 1, hexc("3e2a1e"))
    for (x0, y0, w, h) in sorted(blocks, key=lambda b: b[1]):
        w += rng.randint(-1, 0); h += rng.randint(-1, 0)
        tone = rng.choice((STONE_D[4], STONE_D[5], mix(STONE_D[4], BRICK[4], 0.5)))
        for j in range(h):
            for i in range(w):
                if (i, j) in ((0, 0), (w - 1, 0)) and rng.random() < 0.7:
                    continue
                c = tone
                if j == 0:
                    c = mix(tone, STONE_D[6], 0.7)
                elif i == 0:
                    c = mix(tone, STONE_D[6], 0.3)
                elif j == h - 1 or i == w - 1:
                    c = STONE_D[2]
                put(im, x0 + i, y0 + j, c)
    # chips on the dust
    for _ in range(4):
        x, y = rng.randint(1, 14), rng.randint(12, 14)
        put(im, x, y, BRICK[4])
    return selout(im, dark=hexc("0c0a12"))


def rubble_strip():
    out = new(48, 16)
    for k in range(3):
        out.alpha_composite(rubble(k), (k * 16, 0))
    return out


def facade(kind):
    """A buried house front, 48 x 40: the street's ground floor showing
    above the rubble. kind 0 = a shop with a bay window, 1 = a house door and
    a window, 2 = an arched passage. The bottom 4 rows are rubble."""
    im = new(48, 40)
    wall = BRICK[3]
    for y in range(4, 40):
        for x in range(0, 48):
            row = y // 4
            off = 4 if row % 2 else 0
            c = wall if ((x + off) // 8 + row) % 3 else BRICK[2]
            if y % 4 == 3 or (x + off) % 8 == 7:
                c = BRICK[1]
            put(im, x, y, c)
    # cornice along the top
    for x in range(0, 48):
        put(im, x, 2, BRICK[5]); put(im, x, 3, BRICK[4]); put(im, x, 4, BRICK[1])
    for x in range(1, 47):
        put(im, x, 1, BRICK[4])

    def opening(x0, y0, w, h, arch=False, glass=False, door=False):
        for j in range(h):
            for i in range(w):
                if arch and j < 3:
                    r = w / 2
                    if math.hypot(i + 0.5 - r, (3 - j) * 1.4) > r:
                        continue
                put(im, x0 + i, y0 + j, hexc("0a080c"))
        # stone surround: lit left/top, dark right
        for j in range(-1, h):
            put(im, x0 - 1, y0 + j, BRICK[5]); put(im, x0 + w, y0 + j, BRICK[2])
        if not arch:
            for i in range(-1, w + 1):
                put(im, x0 + i, y0 - 1, BRICK[5])
        if glass:
            # broken panes: a few dull shards still catching light
            for (i, j) in ((1, 1), (2, 1), (1, 2), (w - 2, 3)):
                put(im, x0 + i, y0 + j, hexc("3a4a5a"))
            for i in range(w):
                put(im, x0 + i, y0 + h // 2, hexc("2e2024"))     # glazing bar
            for j in range(h):
                put(im, x0 + w // 2, y0 + j, hexc("2e2024"))
        if door:
            for j in range(h):
                for i in range(w):
                    c = hexc("3e2a1e") if (i % 3) else hexc("2a1c14")
                    put(im, x0 + i, y0 + j, c)
            put(im, x0 + w - 2, y0 + h // 2, hexc("8a7040"))       # handle
            for i in range(w):
                put(im, x0 + i, y0, hexc("4e3626"))
    if kind == 0:
        opening(5, 12, 24, 14, glass=True)
        # a faded shop board over the window
        for x in range(5, 29):
            put(im, x, 7, hexc("4a3a2e")); put(im, x, 8, hexc("5e4a38")); put(im, x, 9, hexc("3a2c22"))
        opening(34, 12, 8, 20, door=True)
    elif kind == 1:
        opening(8, 14, 8, 18, door=True)
        opening(26, 12, 12, 10, glass=True)
    else:
        opening(14, 10, 20, 26, arch=True)
    # rubble drift banked against the foot
    rng = random.Random(kind)
    for x in range(48):
        top = 34 + int(2 * math.sin(x * 0.4 + kind)) + rng.choice((0, 0, 1))
        for y in range(top, 40):
            put(im, x, y, DUST[2] if y == top else DUST[1] if y < 38 else DUST[0])
    return im


def shopfront():
    """32 x 34: the old shopfront you can read on some streets. Same masonry
    as the house fronts, but its door is whole, its window still glows, and a
    painted board hangs over it, so it stands out as the one to look at."""
    im = new(32, 34)
    for y in range(3, 34):
        for x in range(32):
            row = y // 4
            off = 4 if row % 2 else 0
            c = BRICK[3] if ((x + off) // 8 + row) % 3 else BRICK[2]
            if y % 4 == 3 or (x + off) % 8 == 7:
                c = BRICK[1]
            put(im, x, y, c)
    for x in range(32):
        put(im, x, 1, BRICK[4]); put(im, x, 2, BRICK[5]); put(im, x, 3, BRICK[1])
    # painted board
    for y in range(5, 10):
        for x in range(4, 28):
            c = hexc("6a4a30") if y not in (5, 9) else hexc("3e2a1e")
            put(im, x, y, c)
    for x in range(7, 25, 3):
        put(im, x, 7, hexc("e0c070")); put(im, x + 1, 7, hexc("c8a050"))     # faded gilt lettering
    # window, still lit from inside
    GL = P("6a3a1a", "c87a2c", "f0b050", "fcd880")
    for y in range(12, 22):
        for x in range(4, 16):
            c = GL[2] if (x + y) % 5 else GL[3]
            if x in (4, 15) or y in (12, 21):
                c = BRICK[5] if (x == 4 or y == 12) else BRICK[1]
            elif x == 10 or y == 17:
                c = GL[0]                                       # glazing bars
            put(im, x, y, c)
    # the door, whole, with a brass handle
    for y in range(13, 32):
        for x in range(19, 28):
            c = hexc("4e3626") if (x - 19) % 3 else hexc("3a281c")
            if y == 13:
                c = hexc("6a4a30")
            put(im, x, y, c)
    put(im, 26, 23, hexc("e0c070"))
    # rubble drifted only at the corners: someone keeps this one clear
    for x in list(range(0, 4)) + list(range(29, 32)):
        for y in range(31, 34):
            put(im, x, y, DUST[1] if y < 33 else DUST[0])
    return selout(im, dark=hexc("0c0a12"))


def facades():
    out = new(48 * 3, 40)
    for k in range(3):
        out.alpha_composite(facade(k), (k * 48, 0))
    return out


def gate():
    """The blocked way on: an arch stuffed with timbers, nailed and chained.
    32 x 48, foot at the bottom."""
    im = new(32, 48)
    for y in range(4, 48):
        for x in range(0, 32):
            row = y // 4
            off = 4 if row % 2 else 0
            c = BRICK[3] if ((x + off) // 8 + row) % 2 else BRICK[2]
            if y % 4 == 3 or (x + off) % 8 == 7:
                c = BRICK[1]
            put(im, x, y, c)
    for y in range(12, 48):
        for x in range(5, 27):
            if y < 18 and math.hypot(x + 0.5 - 16, (18 - y) * 1.3) > 11:
                continue
            put(im, x, y, hexc("0a080c"))
    W = P("2a1c14", "4a3222", "6a4a30", "8a6440", "a87c50")
    for k, (y0, slope) in enumerate(((16, 0.25), (24, -0.2), (31, 0.15), (38, -0.1))):
        for x in range(3, 29):
            y = int(y0 + (x - 16) * slope)
            put(im, x, y, W[3]); put(im, x, y + 1, W[2]); put(im, x, y + 2, W[2]); put(im, x, y + 3, W[1])
            if x in (6, 25):
                put(im, x, y + 1, hexc("1a1a22"))              # nail heads
    # a chain hanging across
    for x in range(4, 28, 2):
        y = 28 + int(3 * math.sin((x - 4) / 24 * math.pi))
        put(im, x, y, hexc("6a6a78")); put(im, x + 1, y, hexc("3a3a46"))
    return selout(im, dark=hexc("0c0a12"))


def sealed_door():
    """The sealed door at the end of the last street: a stone arch, a door of
    dark iron with six sockets; five hold brass stones, one waits (the game
    pulses its light). 40 x 56, foot at the bottom."""
    im = new(40, 56)
    S2 = P("1e1a24", "2a2532", "37313f", "4a4254", "5e5468", "7a708a")
    for y in range(0, 56):
        for x in range(0, 40):
            r = math.hypot(x + 0.5 - 20, max(0, 20 - y) * 1.0)
            if y < 20 and r > 20:
                continue
            c = S2[3] if ((x // 6) + (y // 5)) % 2 else S2[2]
            if y % 5 == 4 or (x + (3 if (y // 5) % 2 else 0)) % 6 == 5:
                c = S2[1]
            put(im, x, y, c)
    # the door
    IRONP = P("101016", "1c1c26", "2a2a36", "3a3a4a", "50505e")
    for y in range(10, 56):
        for x in range(6, 34):
            if y < 22 and math.hypot(x + 0.5 - 20, (22 - y) * 1.15) > 14:
                continue
            c = IRONP[2] if x < 20 else IRONP[1]
            if x in (6, 33) or y in (30, 44):
                c = IRONP[3]                                   # bands
            put(im, x, y, c)
    for (x, y) in ((8, 31), (31, 31), (8, 45), (31, 45)):
        put(im, x, y, IRONP[4])                                # rivets
    # six sockets in two columns
    BR = P("5a3a14", "a87428", "e0b050", "fff0b0")
    for i in range(6):
        sx, sy = 14 + (i % 2) * 12, 22 + (i // 2) * 9
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            put(im, sx + dx, sy + dy, IRONP[0])
        put(im, sx - 1, sy, IRONP[3]); put(im, sx, sy - 1, IRONP[3])
        if i != 5:
            put(im, sx, sy, BR[3]); put(im, sx + 1, sy, BR[2]); put(im, sx, sy + 1, BR[2]); put(im, sx + 1, sy + 1, BR[1])
    return selout(im, dark=hexc("0c0a12"))


if __name__ == "__main__":
    h = hollow(); m = moth()
    out = Image.new("RGBA", (h.width + m.width + 12, 24), (40, 36, 48, 255))
    out.alpha_composite(h, (2, 2)); out.alpha_composite(m, (h.width + 8, 6))
    out.resize((out.width * 8, out.height * 8), Image.NEAREST).save("/tmp/delve2.png")
    big = Image.new("RGBA", (420, 200), (10, 8, 12, 255))
    big.paste(street_floor(), (0, 0)); big.alpha_composite(wall_pieces(), (132, 0)); big.alpha_composite(rubble_strip(), (132, 20))
    big.alpha_composite(facades(), (132, 40)); big.alpha_composite(gate(), (132, 90)); big.alpha_composite(sealed_door(), (170, 90))
    big.resize((big.width * 3, big.height * 3), Image.NEAREST).save("/tmp/delve2b.png")
    print("wrote /tmp/delve2.png")
