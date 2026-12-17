"""Crafting stations and square landmarks, second pass (round 2).

Each piece is drawn in a 3/4 view: a lit top face, a front face, light from the
upper left, a soft contact shadow baked under it, and selout outlines. They
replace the first-pass versions in props.py (see make_art.py):

  STATION_PROPS   map props: forge, anvil, tanning rack, sewing bench, cook stove,
                  market board, the Pact Stone
  STATION_FURN    tier-2 stations you place: mill, loom, churn, cellar, oven, smelter

Images are bottom-centre aligned on their tile, like every prop.
Preview: python3 stations.py  ->  /tmp/stations_x5.png
"""
from pal import *
from tiles import GREEN, STONE, WOOD
import math
import random

W_ = WOOD
IRON = [hexc(h) for h in ("16141e", "24222e", "363442", "4c4a5a", "686678", "8a889a", "b0aec0")]
BRASS = [hexc(h) for h in ("3a2416", "6a4420", "9a6a2a", "c89a3a", "e8c05a", "f8e08a", "fff4c0")]
FIRE = [hexc(h) for h in ("7a1a14", "c83a1a", "f0701e", "f8a83a", "fcd86a", "fff4c0")]
BRICK = [hexc(h) for h in ("3a1a1a", "5e2a24", "84402e", "a8573a", "c47450", "dc9a72")]
COAL = [hexc(h) for h in ("101016", "1c1a22", "2c2830", "403a40")]
HIDE = [hexc(h) for h in ("4a2e22", "6e4630", "94603e", "b47e52", "cc9c6c", "e4bf90")]
LINEN = [hexc(h) for h in ("6a6070", "9a90a0", "c8c0c4", "e4dcd8", "f4f0ea", "ffffff")]
PAPER = [hexc(h) for h in ("8a7a68", "b8a688", "dccca8", "f0e4c8", "fff8e4")]
ROPE = [hexc(h) for h in ("5a4228", "8a6a40", "b89660", "d8bc88")]
MOSS = [hexc(h) for h in ("2a4a2a", "3e6a34", "5a8a3e", "7aa84a")]
STEEL = [hexc(h) for h in ("2a2c3a", "40445a", "5a6078", "7a8298", "a0a8bc", "d0d8e8")]
CREAMW = [hexc(h) for h in ("6a5a48", "9a8668", "c4b08a", "e0d0ac", "f4ead0")]

def contact_shadow(im, cx, cy, rx, ry=1.6, a=70):
    """A soft dark ellipse on the ground, drawn first so the piece sits on it."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if d < 1.0 and 0 <= x < im.width and 0 <= y < im.height:
                put(im, x, y, (20, 14, 26, int(a * (1 - d * 0.6))))

def slab(im, x, y, w, h, top, r, lit_left=True):
    """A block with a top face `top` rows tall and a front face below.
    r is a ramp (dark -> light) with at least 6 entries."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if yy < y + top:
                c = r[5] if yy == y else r[4]
                if xx == x + w - 1:
                    c = r[3]
            else:
                c = r[3]
                if xx == x and lit_left:
                    c = r[4]
                if xx >= x + w - 1:
                    c = r[2]
                if yy == y + top:
                    c = r[2]
                if yy == y + h - 1:
                    c = r[1]
            put(im, xx, yy, c)

def planks(im, x, y, w, h, r, step=3, vertical=True, seed=1):
    """Wooden boards with grain flecks and dark seams."""
    rnd = random.Random(seed)
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            k = (xx - x) if vertical else (yy - y)
            c = r[3]
            if k % step == 0:
                c = r[1]
            elif k % step == 1:
                c = r[4]
            if rnd.random() < 0.08 and k % step != 0:
                c = r[2]
            put(im, xx, yy, c)

def leg(im, x, y0, y1, r):
    for yy in range(y0, y1):
        put(im, x, yy, r[3]); put(im, x + 1, yy, r[1])

def done(im):
    return selout(im)

# ============================================================ forge
def forge():
    """A stone forge with a brick hood, glowing firepot and a bellows."""
    im = new(22, 32)
    contact_shadow(im, 11, 30.5, 11)
    # chimney stack
    for y in range(0, 11):
        for x in range(8, 14):
            row = y // 2
            c = BRICK[3] if (x + (row % 2) * 2) % 4 else BRICK[1]
            if y % 2 == 1:
                c = BRICK[2] if x < 13 else BRICK[1]
            if x == 8:
                c = BRICK[4] if y % 2 == 0 else BRICK[3]
            if x == 13:
                c = BRICK[1]
            put(im, x, y, c)
    for x in range(7, 15):
        put(im, x, 0, IRON[4] if x < 11 else IRON[2])
        put(im, x, 1, IRON[2])
    # hood: a sloped brick cowl over the hearth
    for y in range(10, 16):
        half = 4 + (y - 10) * 1.2
        for x in range(int(11 - half), int(11 + half) + 1):
            c = BRICK[3] if (x + y) % 4 else BRICK[2]
            if x <= 11 - half + 1:
                c = BRICK[4]
            if x >= 11 + half - 1:
                c = BRICK[1]
            put(im, x, y, c)
    for x in range(3, 20):
        put(im, x, 16, IRON[3] if x < 11 else IRON[2])      # iron lintel
    # stone hearth body
    rnd = random.Random(4)
    for y in range(17, 30):
        for x in range(2, 20):
            row = (y - 17) // 3
            off = 3 if row % 2 else 0
            c = STONE[3]
            if (y - 17) % 3 == 2 or (x + off) % 6 == 0:
                c = STONE[1]
            elif (y - 17) % 3 == 0:
                c = STONE[4]
            if x == 2:
                c = STONE[5] if (y - 17) % 3 != 2 else STONE[2]
            if x == 19:
                c = STONE[1]
            if rnd.random() < 0.06 and c == STONE[3]:
                c = STONE[2]
            put(im, x, y, c)
    # top face of the hearth: the coal bed under the hood
    for x in range(2, 20):
        put(im, x, 17, STONE[5])
    # firepot mouth: an arch with layered heat
    for y in range(20, 28):
        for x in range(6, 16):
            if y == 20 and x in (6, 15):
                continue
            d = math.hypot((x + 0.5 - 11) / 5.0, (y + 0.5 - 27) / 7.0)
            if d > 1.0:
                continue
            k = int((1 - d) * 6)
            put(im, x, y, FIRE[max(0, min(5, k))])
    for x in range(6, 16):
        put(im, x, 27, COAL[2] if x % 2 else COAL[1])
    for (x, y) in ((8, 26), (10, 26), (13, 26), (11, 25), (9, 25)):
        put(im, x, y, FIRE[5])
    # arch stones
    for (x, y) in ((5, 21), (5, 22), (6, 20), (7, 19), (8, 19), (9, 18), (10, 18), (11, 18), (12, 18), (13, 19), (14, 19), (15, 20), (16, 21), (16, 22)):
        put(im, x, y, STONE[5] if x < 11 else STONE[2])
    # bellows on the right side, leaning on the hearth
    bl = [hexc(h) for h in ("3a2218", "5e3a26", "84563a", "a8744c", "c89464")]
    for y in range(22, 29):
        w = 3 if y < 25 else 4
        for x in range(19, 19 + w):
            c = bl[3] if (y % 2) else bl[2]
            if x == 19 + w - 1:
                c = bl[1]
            put(im, x, y, c)
    put(im, 20, 21, W_[4]); put(im, 21, 20, W_[3])
    # tongs hanging on the lintel
    put(im, 4, 17, IRON[5]); put(im, 4, 18, IRON[4]); put(im, 4, 19, IRON[3]); put(im, 3, 19, IRON[3])
    return done(im)

# ============================================================ anvil
def anvil():
    im = new(18, 18)
    contact_shadow(im, 9, 16.5, 8)
    # stump
    for y in range(10, 17):
        for x in range(5, 13):
            c = W_[3] if (x % 3) else W_[2]
            if x == 5:
                c = W_[4]
            if x == 12:
                c = W_[1]
            put(im, x, y, c)
    for x in range(5, 13):
        put(im, x, 10, W_[5]); put(im, x, 16, W_[1])
    for x in range(6, 12):
        put(im, x, 11, W_[4] if x % 2 else W_[5])     # growth rings on top
    # anvil: face, horn to the left, waist, feet
    face = [(4, 5), (5, 5), (6, 5), (7, 5), (8, 5), (9, 5), (10, 5), (11, 5), (12, 5), (13, 5), (14, 5)]
    for x in range(2, 15):
        put(im, x, 4, STEEL[5] if x > 4 else STEEL[4])
    for x in range(1, 15):
        put(im, x, 5, STEEL[3] if x > 3 else STEEL[2])
    put(im, 0, 5, STEEL[2])
    for x in range(4, 15):
        put(im, x, 6, STEEL[2])
    for x in range(6, 12):
        put(im, x, 7, STEEL[2]); put(im, x, 8, STEEL[1])
    for x in range(4, 14):
        put(im, x, 9, STEEL[3] if x < 9 else STEEL[2])
    put(im, 13, 5, STEEL[1]); put(im, 14, 5, STEEL[1])
    # hammer resting on the face
    for x in range(9, 14):
        put(im, x, 3, W_[4])
    put(im, 13, 2, IRON[4]); put(im, 13, 3, IRON[3]); put(im, 14, 2, IRON[3]); put(im, 14, 3, IRON[2])
    return done(im)

# ============================================================ tanning rack
def rack():
    im = new(20, 26)
    contact_shadow(im, 10, 24.5, 9)
    # two posts and a crossbar, pegged
    for y in range(2, 25):
        put(im, 2, y, W_[4]); put(im, 3, y, W_[2])
        put(im, 16, y, W_[4]); put(im, 17, y, W_[2])
    for x in range(1, 19):
        put(im, x, 2, W_[5]); put(im, x, 3, W_[3]); put(im, x, 4, W_[1])
    for x in range(2, 18):
        put(im, x, 21, W_[4]); put(im, x, 22, W_[2])
    put(im, 1, 1, W_[4]); put(im, 18, 1, W_[3])
    # hide: an irregular stretched shape, lit from the left, with a lighter flesh side
    shape = {5: (6, 14), 6: (5, 15), 7: (5, 15), 8: (5, 15), 9: (5, 15), 10: (5, 15), 11: (6, 14), 12: (6, 14),
             13: (5, 15), 14: (5, 15), 15: (5, 15), 16: (5, 15), 17: (6, 14), 18: (7, 13)}
    for y, (a, b) in shape.items():
        for x in range(a, b + 1):
            t = (x - a) / max(1, b - a)
            c = HIDE[4] if t < 0.25 else HIDE[3] if t < 0.7 else HIDE[2]
            if (x * 3 + y * 5) % 11 == 0:
                c = HIDE[5]
            if x == b or y == 18:
                c = HIDE[1]
            put(im, x, y, c)
    # lacing from hide to frame
    for y in (6, 9, 12, 15):
        put(im, 4, y, ROPE[3]); put(im, 16 - 1, y, ROPE[2])
    for x in (7, 10, 13):
        put(im, x, 4 + 1, ROPE[3]); put(im, x, 19, ROPE[2]); put(im, x, 20, ROPE[1])
    # a scraper leaning on the post
    put(im, 19, 14, W_[4]); put(im, 19, 15, W_[3]); put(im, 19, 16, W_[3]); put(im, 18, 13, STEEL[4]); put(im, 19, 13, STEEL[3])
    return done(im)

# ============================================================ sewing bench
def bench():
    im = new(22, 22)
    contact_shadow(im, 11, 20.5, 10)
    # table top (3 rows of top face) and an apron
    top = [hexc(h) for h in ("3a2418", "5a3824", "7c5032", "9c6a42", "b8865a", "d2a474")]
    slab(im, 1, 7, 20, 6, 3, top)
    for x in range(1, 21):
        if x % 5 == 0:
            put(im, x, 8, top[3])      # board seams on the top
    # legs with a stretcher
    for x0 in (2, 18):
        leg(im, x0, 13, 21, top)
    for x in range(3, 19):
        put(im, x, 18, top[2])
    # on top: a folded length of cloth, two spools, scissors and a pincushion
    cloth = [hexc(h) for h in ("2a3a6a", "3a5290", "4a6ab0", "6a8ccc", "9ab4e4")]
    for y in range(4, 9):
        for x in range(3, 10):
            c = cloth[3] if y == 4 else cloth[2]
            if x == 9:
                c = cloth[1]
            if y == 8:
                c = cloth[1]
            put(im, x, y, c)
    for x in range(3, 10):
        put(im, x, 6, cloth[4] if x < 6 else cloth[3])     # fold highlight
    for (sx, col) in ((12, ("8a2a2a", "c04040", "e07060")), (15, ("8a7a2a", "c8b040", "ecd878"))):
        r = [hexc(h) for h in col]
        put(im, sx, 4, W_[5]); put(im, sx + 1, 4, W_[4])
        put(im, sx, 5, r[2]); put(im, sx + 1, 5, r[1])
        put(im, sx, 6, r[2]); put(im, sx + 1, 6, r[1])
        put(im, sx, 7, W_[4]); put(im, sx + 1, 7, W_[3])
    # pincushion
    put(im, 18, 6, hexc("c04a60")); put(im, 19, 6, hexc("8a2a40")); put(im, 18, 5, hexc("e07080")); put(im, 19, 5, LINEN[5])
    # scissors (open, steel)
    put(im, 11, 9, STEEL[5]); put(im, 12, 10, STEEL[4]); put(im, 13, 9, STEEL[4]); put(im, 13, 11, BRASS[4]); put(im, 11, 11, BRASS[4])
    # tape measure trailing over the edge
    for (x, y) in ((16, 9), (17, 10), (17, 11), (17, 12), (16, 13), (16, 14)):
        put(im, x, y, hexc("e8d060"))
    return done(im)

# ============================================================ cook stove
def stove():
    im = new(20, 30)
    contact_shadow(im, 10, 28.5, 10)
    # stovepipe
    for y in range(0, 10):
        put(im, 14, y, IRON[4]); put(im, 15, y, IRON[3]); put(im, 16, y, IRON[1])
    for x in range(13, 18):
        put(im, x, 4, IRON[5] if x < 15 else IRON[2])
    # cast-iron range: top plate (3 rows), body with oven door and firebox
    slab(im, 1, 10, 18, 18, 3, IRON)
    # back rail and two burner rings on the top
    for x in range(1, 19):
        put(im, x, 9, IRON[5] if x < 10 else IRON[3])
    for (cx, cy) in ((5, 11), (12, 11)):
        for dx in range(-2, 3):
            put(im, cx + dx, cy, IRON[2])
        put(im, cx - 2, cy, IRON[3])
    # a pot with a lid on the left burner, a kettle on the right
    pot = [hexc(h) for h in ("2a3240", "3a4658", "526478", "70849a", "98aabe")]
    for y in range(6, 11):
        for x in range(3, 9):
            c = pot[3] if x < 5 else pot[2]
            if x == 8:
                c = pot[1]
            put(im, x, y, c)
    for x in range(2, 10):
        put(im, x, 6, pot[4] if x < 6 else pot[3])
    put(im, 5, 5, pot[4]); put(im, 6, 5, pot[3])
    put(im, 2, 7, pot[2]); put(im, 9, 7, pot[1])           # handles
    cop = [hexc(h) for h in ("5a2a18", "8a4424", "b0602e", "d0844a", "eeb070")]
    for y in range(7, 11):
        for x in range(11, 15):
            put(im, x, y, cop[3] if x < 13 else cop[2])
    for x in range(11, 15):
        put(im, x, 7, cop[4])
    put(im, 15, 8, cop[2]); put(im, 16, 7, cop[1])         # spout
    put(im, 12, 6, cop[3]); put(im, 13, 6, cop[3])        # handle
    # steam
    for (x, y) in ((6, 3), (5, 2), (6, 1), (16, 5), (17, 4)):
        put(im, x, y, (240, 240, 250, 120))
    # oven door with a brass handle and a temperature dial
    for y in range(15, 23):
        for x in range(3, 11):
            c = IRON[2]
            if y == 15 or x == 3:
                c = IRON[4]
            if y == 22 or x == 10:
                c = IRON[1]
            put(im, x, y, c)
    for x in range(5, 9):
        put(im, x, 17, BRASS[4] if x < 7 else BRASS[3])
    put(im, 7, 20, IRON[5])
    # firebox with a glowing grate
    for y in range(15, 23):
        for x in range(12, 17):
            c = IRON[2]
            if y == 15 or x == 12:
                c = IRON[4]
            put(im, x, y, c)
    for y in range(18, 21):
        for x in range(13, 16):
            put(im, x, y, FIRE[3] if (x + y) % 2 else FIRE[2])
    put(im, 14, 19, FIRE[5])
    for x in range(12, 17):
        put(im, x, 18, IRON[1])
    # legs
    for x0 in (2, 16):
        put(im, x0, 28, IRON[3]); put(im, x0 + 1, 28, IRON[1])
    return done(im)

# ============================================================ market board
def board():
    im = new(24, 30)
    contact_shadow(im, 12, 28.5, 10)
    # a little shingled roof
    sh = [hexc(h) for h in ("2a2030", "3e2e3e", "5a3a46", "7a4a50", "9a6260", "b88070")]
    for y in range(0, 5):
        half = 6 + y * 1.4
        for x in range(int(12 - half), int(12 + half) + 1):
            c = sh[4] if (x + y) % 3 else sh[3]
            if y == 4:
                c = sh[2]
            if x < 12 - half + 2:
                c = sh[5]
            put(im, x, y, c)
    for x in range(2, 23):
        put(im, x, 5, W_[2])
    # posts
    for y in range(5, 29):
        put(im, 3, y, W_[4]); put(im, 4, y, W_[2]); put(im, 19, y, W_[4]); put(im, 20, y, W_[2])
    # cork board in a frame
    cork = [hexc(h) for h in ("6a4224", "8a5a32", "a87444", "c08e58", "d4a874")]
    for y in range(7, 21):
        for x in range(5, 19):
            c = cork[2] if (x * 7 + y * 3) % 5 else cork[3]
            if y == 7 or x == 5:
                c = W_[4]
            if y == 20 or x == 18:
                c = W_[1]
            put(im, x, y, c)
    # notes, pinned at slight angles
    def note(x, y, w, h, col, pin):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                c = col[3]
                if xx == x + w - 1 or yy == y + h - 1:
                    c = col[2]
                if yy > y and (yy - y) % 2 == 0 and x < xx < x + w - 1:
                    c = col[1]     # lines of writing
                put(im, xx, yy, c)
        put(im, x + w // 2, y, pin)
    note(6, 9, 5, 6, PAPER, hexc("d04040"))
    note(12, 8, 5, 5, [hexc(h) for h in ("8a8a4a", "b8b868", "e0e088", "f8f0a8")], hexc("4060c0"))
    note(11, 14, 6, 5, PAPER, hexc("40a050"))
    note(6, 16, 4, 3, [hexc(h) for h in ("8a5a6a", "b8788a", "e0a0b0", "f8c8d0")], hexc("e0b040"))
    # a small shelf with a lantern under the board
    for x in range(5, 19):
        put(im, x, 21, W_[5]); put(im, x, 22, W_[2])
    put(im, 15, 19, IRON[3]); put(im, 15, 20, BRASS[5]); put(im, 16, 20, BRASS[3])
    # grass tufts at the post feet
    for (x, y) in ((2, 28), (5, 28), (18, 28), (21, 28)):
        put(im, x, y, GREEN[4]); put(im, x, y - 1, GREEN[5])
    return done(im)

# ============================================================ the Pact Stone
GLYPH = [hexc(h) for h in ("6a4a1a", "a8782a", "e0b048", "f8dc80", "fff4c8")]

def pact_stone():
    """A tall weathered standing stone on a ring of set stones and flowers.
    Six house marks run down its face; the sixth (Hearthmark's) is scratched out."""
    im = new(24, 42)
    contact_shadow(im, 12, 39.5, 11, 2.2, 80)
    # plinth: a low ring of fitted stones
    for y in range(35, 40):
        half = 10 - (0 if y > 35 else 1)
        for x in range(int(12 - half), int(12 + half) + 1):
            c = STONE[4] if y == 35 else STONE[3]
            if (x + (y // 2) * 3) % 5 == 0 and y > 35:
                c = STONE[1]
            if x <= 12 - half + 1 and y > 35:
                c = STONE[4]
            if x >= 12 + half - 1:
                c = STONE[2]
            if y == 39:
                c = STONE[1]
            put(im, x, y, c)
    # the stone: slightly leaning, tapering to a rounded top, faceted shading
    rnd = random.Random(9)
    lean = 0.06
    for y in range(2, 36):
        t = (y - 2) / 33
        hw = 3.6 + t * 3.2
        if y < 5:
            hw = [1.8, 2.8, 3.3][y - 2]
        cx = 12 + (36 - y) * lean
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        for x in range(x0, x1 + 1):
            u = (x + 0.5 - cx) / hw          # -1 left .. 1 right
            # a ridge a third of the way across: two planes
            light = 0.9 if u < -0.3 else 0.35 if u < 0.45 else -0.4
            light -= t * 0.25
            idx = int(round(3 + light * 2))
            if rnd.random() < 0.07:
                idx -= 1
            c = STONE[max(1, min(6, idx))]
            put(im, x, y, c)
        # crack and lichen
    for (x, y) in ((14, 9), (14, 10), (15, 11), (15, 12), (14, 13)):
        put(im, x, y, STONE[1])
    for (x, y) in ((9, 30), (10, 31), (9, 32), (8, 33), (10, 33), (16, 28), (17, 29), (16, 30), (11, 6), (12, 5)):
        put(im, x, y, MOSS[2 if (x + y) % 2 else 3])
    # six carved house marks in two columns, glowing faintly
    marks = [
        [(0, 0), (1, 1), (2, 0), (1, 2)],                 # wheat (farmers)
        [(0, 0), (0, 1), (1, 2), (2, 1), (2, 0)],         # horn (ranchers)
        [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)],         # needle cross (tailors)
        [(0, 1), (1, 0), (2, 1), (1, 2)],                 # flame ring (cooks)
        [(0, 0), (1, 0), (2, 0), (1, 1), (1, 2)],         # hammer (smiths)
        [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)],         # the hearth (scratched out)
    ]
    for i, m in enumerate(marks):
        col, row = i % 2, i // 2
        bx = 9 + col * 5 + int((36 - (10 + row * 7)) * lean)
        by = 10 + row * 7
        for (dx, dy) in m:
            if i == 5:
                put(im, bx + dx, by + dy, STONE[1])
            else:
                put(im, bx + dx, by + dy, GLYPH[3])
                put(im, bx + dx, by + dy + 1, GLYPH[1]) if (dx, dy + 1) not in m else None
        if i == 5:
            for k in range(4):
                put(im, bx - 1 + k, by + 3 - k, STONE[5])    # the scratches
    # flowers and grass round the foot
    fl = [hexc("f0e8f8"), hexc("f8d860"), hexc("e88aa8")]
    for (x, y, k) in ((3, 37, 0), (5, 38, 1), (19, 37, 2), (21, 38, 0), (2, 39, 1), (22, 39, 2)):
        put(im, x, y - 1, GREEN[4]); put(im, x, y, fl[k])
    for x in (1, 4, 7, 17, 20, 23):
        put(im, x, 39, GREEN[3]); put(im, x, 38, GREEN[4])
    return done(im)

# ============================================================ placeable tier-2 stations (16 x 26)
def mill():
    """A hand quern on a stand: two millstones, a crank and a flour sack."""
    im = new(18, 26)
    contact_shadow(im, 9, 24.5, 8)
    slab(im, 2, 14, 14, 10, 3, W_)
    planks(im, 3, 17, 12, 6, W_, step=4)
    # lower and upper millstone
    for y in range(7, 14):
        for x in range(3, 15):
            d = math.hypot((x + 0.5 - 9) / 6, (y + 0.5 - 10.5) / 3.2)
            if d > 1:
                continue
            c = STONE[5] if y < 10 else STONE[3]
            if d > 0.75:
                c = STONE[2] if y > 10 else STONE[4]
            put(im, x, y, c)
    put(im, 9, 9, STONE[1]); put(im, 8, 9, STONE[2])           # feed hole
    for x in range(3, 15):
        put(im, x, 12, STONE[1] if x % 3 else STONE[2])        # the grinding seam
    # crank handle
    put(im, 13, 8, W_[4]); put(im, 13, 7, W_[4]); put(im, 13, 6, W_[5]); put(im, 14, 6, W_[3])
    # flour spilling into a sack at the side
    for y in range(18, 24):
        for x in range(14, 18):
            put(im, x, y, CREAMW[3] if x < 16 else CREAMW[2])
    for x in range(14, 18):
        put(im, x, 18, CREAMW[4])
    put(im, 15, 17, ROPE[2]); put(im, 16, 17, ROPE[1])
    return done(im)

def loom():
    """An upright frame loom with warp threads and a half-woven red cloth."""
    im = new(18, 28)
    contact_shadow(im, 9, 26.5, 8)
    for y in range(2, 27):
        put(im, 2, y, W_[4]); put(im, 3, y, W_[2]); put(im, 14, y, W_[4]); put(im, 15, y, W_[2])
    for yy in (2, 3, 24, 25):
        for x in range(1, 17):
            put(im, x, yy, W_[5] if yy in (2, 24) else W_[2])
    # warp threads
    for x in range(4, 14):
        for y in range(4, 14):
            put(im, x, y, LINEN[4] if x % 2 else (0, 0, 0, 0))
    # woven cloth below with a pattern
    cl = [hexc(h) for h in ("4a1a24", "7a2a34", "a83e44", "c85a56", "e08a7a")]
    for y in range(14, 24):
        for x in range(4, 14):
            c = cl[3] if (x + y) % 4 else cl[2]
            if y in (17, 21):
                c = hexc("e0c060")
            if x == 13:
                c = cl[1]
            put(im, x, y, c)
    # shuttle and heddle bar
    for x in range(3, 15):
        put(im, x, 13, W_[4])
    put(im, 6, 12, W_[5]); put(im, 7, 12, W_[5]); put(im, 8, 12, BRASS[4])
    return done(im)

def churn():
    """A tall staved butter churn with a dasher, a cup and a butter pat."""
    im = new(16, 26)
    contact_shadow(im, 8, 24.5, 7)
    for y in range(8, 25):
        t = (y - 8) / 16
        hw = 3.4 + t * 1.6
        for x in range(int(8 - hw), int(8 + hw) + 1):
            u = (x + 0.5 - 8) / hw
            c = W_[5] if u < -0.55 else W_[4] if u < 0 else W_[3] if u < 0.6 else W_[2]
            if int((x - 8 + hw) * 1.0) % 3 == 0:
                c = W_[2] if u > -0.5 else W_[3]
            put(im, x, y, c)
    for y in (10, 22):
        t = (y - 8) / 16
        hw = 3.4 + t * 1.6
        for x in range(int(8 - hw), int(8 + hw) + 1):
            put(im, x, y, IRON[4] if x < 8 else IRON[2])
    for x in range(5, 12):
        put(im, x, 8, W_[5]); put(im, x, 9, W_[1])
    # dasher handle
    for y in range(1, 9):
        put(im, 8, y, W_[5]); put(im, 9, y, W_[3])
    for x in range(7, 11):
        put(im, x, 1, W_[4])
    # butter pat on a little board
    put(im, 13, 23, CREAMW[4]); put(im, 14, 23, CREAMW[3]); put(im, 13, 24, W_[3]); put(im, 14, 24, W_[2]); put(im, 15, 24, W_[2])
    put(im, 13, 22, hexc("f8e070")); put(im, 14, 22, hexc("e8c850"))
    return done(im)

def cellar():
    """A cellar hatch in a stone surround, with a cheese wheel and a wine cask."""
    im = new(18, 22)
    contact_shadow(im, 9, 20.5, 9)
    # stone surround (top face) and dark slanting hatch
    for y in range(8, 20):
        for x in range(1, 17):
            c = STONE[4] if y < 10 else STONE[3]
            if (x + (y // 2)) % 5 == 0:
                c = STONE[2]
            if y == 19:
                c = STONE[1]
            put(im, x, y, c)
    for y in range(10, 18):
        for x in range(3, 15):
            c = W_[3] if (x % 3) else W_[1]
            if y == 10:
                c = W_[5]
            put(im, x, y, c)
    for x in range(3, 15):
        put(im, x, 13, IRON[3]); put(im, x, 16, IRON[2])
    put(im, 9, 12, BRASS[4]); put(im, 9, 11, BRASS[3])        # ring pull
    # cask on top-left
    for y in range(1, 9):
        for x in range(2, 9):
            d = abs(x + 0.5 - 5.5) / 3.5
            c = W_[4] if d < 0.4 else W_[3] if x < 6 else W_[2]
            if y in (2, 7):
                c = IRON[3]
            put(im, x, y, c)
    put(im, 5, 5, BRASS[4])
    # cheese wheel
    ch = [hexc(h) for h in ("8a6a1a", "c09a30", "e0c050", "f4e08a")]
    for y in range(4, 9):
        for x in range(10, 16):
            c = ch[2]
            if y == 4:
                c = ch[3]
            if x == 15 or y == 8:
                c = ch[1]
            put(im, x, y, c)
    put(im, 12, 6, ch[1]); put(im, 14, 5, ch[3])
    return done(im)

def oven():
    """A domed brick bread oven with a glowing mouth and a peel."""
    im = new(20, 28)
    contact_shadow(im, 10, 26.5, 10)
    # stone base
    for y in range(19, 26):
        for x in range(1, 19):
            c = STONE[3] if (x + (y // 2) * 2) % 5 else STONE[1]
            if x == 1:
                c = STONE[4]
            if x == 18 or y == 25:
                c = STONE[1]
            put(im, x, y, c)
    for x in range(1, 19):
        put(im, x, 19, STONE[5])
    # brick dome
    for y in range(4, 19):
        for x in range(2, 18):
            d = math.hypot((x + 0.5 - 10) / 8.0, (y + 0.5 - 19) / 15.0)
            if d > 1:
                continue
            row = (y - 4) // 2
            c = BRICK[3] if (x + (row % 2) * 2) % 4 else BRICK[2]
            if (y - 4) % 2 == 1:
                c = BRICK[2]
            nx = (x + 0.5 - 10) / 8.0
            if nx < -0.5:
                c = BRICK[4] if c == BRICK[3] else BRICK[3]
            if nx > 0.55:
                c = BRICK[1]
            put(im, x, y, c)
    # chimney nub
    for y in range(1, 6):
        put(im, 13, y, BRICK[3]); put(im, 14, y, BRICK[1])
    # arched mouth with fire and a loaf
    for y in range(12, 19):
        for x in range(6, 14):
            d = math.hypot((x + 0.5 - 10) / 4.0, (y + 0.5 - 19) / 7.0)
            if d > 1:
                continue
            put(im, x, y, FIRE[max(0, min(5, int((1 - d) * 5) + 1))])
    for x in range(7, 11):
        put(im, x, 18, hexc("c08038"))
    put(im, 8, 17, hexc("e0a050")); put(im, 9, 17, hexc("e0a050"))
    # peel leaning on the side
    for y in range(8, 26):
        put(im, 19, y, W_[4])
    for y in range(4, 9):
        put(im, 18, y, W_[5]); put(im, 19, y, W_[3])
    return done(im)

def smelter():
    """A squat stone bloomery with an iron band, a crucible spout and slag."""
    im = new(18, 28)
    contact_shadow(im, 9, 26.5, 9)
    for y in range(4, 26):
        t = (y - 4) / 21
        hw = 4.5 + t * 3.5
        for x in range(int(9 - hw), int(9 + hw) + 1):
            u = (x + 0.5 - 9) / hw
            row = (y - 4) // 3
            c = STONE[4] if u < -0.4 else STONE[3] if u < 0.45 else STONE[2]
            if (y - 4) % 3 == 2 or (x + (row % 2) * 2) % 5 == 0:
                c = STONE[1] if u > -0.4 else STONE[2]
            put(im, x, y, c)
    for x in range(4, 15):
        put(im, x, 3, STONE[5])
        put(im, x, 4, COAL[2] if 6 < x < 12 else STONE[4])
    for (x, y) in ((8, 3), (10, 3)):
        put(im, x, y, FIRE[4])                       # glow at the throat
    for (x, y) in ((8, 1), (9, 0), (10, 2)):
        put(im, x, y, (220, 200, 200, 110))          # heat shimmer
    for x in range(2, 17):
        put(im, x, 14, IRON[4] if x < 9 else IRON[2]); put(im, x, 15, IRON[1])
    # tap hole with molten iron running into a mould
    for (x, y) in ((9, 20), (10, 20), (9, 21), (10, 21)):
        put(im, x, y, FIRE[3])
    for (x, y) in ((11, 22), (12, 23)):
        put(im, x, y, FIRE[4])
    for x in range(11, 17):
        put(im, x, 24, IRON[2]); put(im, x, 25, IRON[1])
    for x in range(12, 16):
        put(im, x, 24, FIRE[2] if x < 14 else FIRE[1])
    # slag pile
    for (x, y) in ((1, 24), (2, 25), (3, 25), (2, 24), (1, 25)):
        put(im, x, y, COAL[3])
    return done(im)

STATION_PROPS = {
    "forge": (forge, "forge"), "anvil": (anvil, "anvil"), "rack": (rack, "tanning rack"),
    "bench": (bench, "sewing bench"), "stove": (stove, "cook stove"), "board": (board, "market board"),
    "pact_stone": (pact_stone, "the Pact Stone"),
}
STATION_FURN = {"mill": mill, "loom": loom, "churn": churn, "cellar": cellar, "oven": oven, "smelter": smelter}

if __name__ == "__main__":
    from PIL import Image
    ims = [fn() for fn, _ in STATION_PROPS.values()] + [fn() for fn in STATION_FURN.values()]
    H = max(i.height for i in ims)
    Wd = sum(i.width + 3 for i in ims)
    c = Image.new("RGBA", (Wd, H + 2), (96, 140, 80, 255))
    x = 0
    for i in ims:
        c.alpha_composite(i, (x, H + 1 - i.height))
        x += i.width + 3
    c.resize((c.width * 5, c.height * 5), Image.NEAREST).save("/tmp/stations_x5.png")
