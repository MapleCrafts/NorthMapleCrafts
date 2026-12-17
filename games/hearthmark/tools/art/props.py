"""Props that stand on the map or in the shop, and the furniture/stations
you can place. Bottom-centre of each image sits on the bottom of its tile."""
from pal import *
from tiles import GREEN, DIRT, STONE, WOOD, WATER
from nature import LEAF, clump_canopy
import random

W_ = WOOD
IRON = [hexc(h) for h in ("16141e", "24222e", "363442", "4c4a5a", "686678", "8a889a", "b0aec0")]
BRASS = [hexc(h) for h in ("3a2416", "6a4420", "9a6a2a", "c89a3a", "e8c05a", "f8e08a", "fff4c0")]
FIRE = [hexc(h) for h in ("7a1a14", "c83a1a", "f0701e", "f8a83a", "fcd86a", "fff4c0")]
CLOTH_W = [hexc(h) for h in ("6a6070", "9a90a0", "c8c0c4", "e4dcd8", "f4f0ea", "ffffff")]
RED = [hexc(h) for h in ("3a1220", "6a1e28", "9a2e30", "c04a3a", "d8704a", "f0a070")]

def box(im, x, y, w, h, top, ramp, sh=None):
    """A crate-like block: top face (rows y .. y+top-1) lighter, front face below.
    ramp indexes: top 4/5, front 3, right edge 2, bottom row 1."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if yy < y + top:
                c = ramp[5] if yy == y else ramp[4]
            else:
                c = ramp[3]
                if xx == x + w - 1:
                    c = ramp[2]
                if yy == y + h - 1:
                    c = ramp[1]
                if yy == y + top:
                    c = ramp[2]
            put(im, xx, yy, c)

def planks_v(im, x, y, w, h, ramp, step=3):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            c = ramp[3] if (xx - x) % step else ramp[2]
            if (xx - x) % step == 1:
                c = ramp[4]
            put(im, xx, yy, c)

def done(im, **kw):
    return selout(im, **kw)

P = {}

# ------------------------------------------------------------------ town props
def pact_stone():
    im = new(16, 32)
    def f(x, y, nx, ny):
        v = -nx * 0.9 + 0.2 - (y / 32) * 0.4
        return STONE[max(1, min(6, int(round(3 + v * 2.5))))]
    # tall rounded menhir
    for y in range(3, 30):
        t = (y - 3) / 27
        hw = 4.5 + t * 1.8 - (1.8 if y < 6 else 0) + (0.8 if y < 5 else 0) * 0
        if y == 3: hw = 2.5
        if y == 4: hw = 3.8
        for x in range(int(8 - hw), int(8 + hw) + 1):
            nx = (x + 0.5 - 8) / max(hw, 1)
            put(im, x, y, f(x, y, nx, 0))
    # carved rune ring, faintly glowing
    for (x, y) in ((6, 9), (9, 9), (7, 12), (8, 15), (6, 18), (9, 18), (7, 21), (8, 21), (7, 8), (8, 8)):
        put(im, x, y, BRASS[4])
    for (x, y) in ((6, 10), (9, 10), (7, 13), (8, 16), (6, 19), (9, 19)):
        put(im, x, y, BRASS[2])
    # moss and grass at the foot
    for x in range(2, 14):
        put(im, x, 30, GREEN[3] if x % 3 else GREEN[4])
        if x % 2:
            put(im, x, 29, GREEN[4])
    put(im, 4, 26, GREEN[3]); put(im, 4, 27, GREEN[4]); put(im, 11, 25, GREEN[3])
    return done(im)

def board():
    im = new(16, 20)
    for y in range(6, 19):
        put(im, 2, y, W_[3]); put(im, 3, y, W_[2]); put(im, 12, y, W_[3]); put(im, 13, y, W_[2])
    # little roof
    for x in range(0, 16):
        put(im, x, 1, W_[2]); put(im, x, 0, W_[4] if 1 <= x <= 14 else (0, 0, 0, 0))
    for x in range(1, 15):
        put(im, x, 2, W_[1])
    box(im, 1, 3, 14, 10, 0, W_)
    planks_v(im, 2, 4, 12, 8, W_, 4)
    # notices
    for (x, y, w, h, col) in ((3, 5, 4, 5, CLOTH_W), (8, 4, 5, 4, CLOTH_W), (9, 9, 4, 3, [hexc("c8a060")] * 6)):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                put(im, xx, yy, col[4] if yy > y else col[5])
        put(im, x + w // 2, y, RED[3])
        for yy in range(y + 2, y + h, 2):
            for xx in range(x + 1, x + w - 1):
                put(im, xx, yy, col[2])
    return done(im)

def well():
    im = new(16, 22)
    # roof
    for x in range(1, 15):
        put(im, x, 1, RED[4] if x < 8 else RED[3]); put(im, x, 2, RED[3] if x < 8 else RED[2]); put(im, x, 3, RED[1])
    for x in range(3, 13):
        put(im, x, 0, RED[5])
    # posts and crank
    for y in range(4, 12):
        put(im, 2, y, W_[3]); put(im, 13, y, W_[2])
    for x in range(2, 14):
        put(im, x, 6, W_[4] if x != 8 else W_[2])
    put(im, 8, 7, W_[1]); put(im, 8, 8, W_[1])
    # bucket on the rope
    for x in range(7, 10):
        put(im, x, 9, W_[4]); put(im, x, 10, W_[3])
    # stone ring
    for y in range(12, 21):
        for x in range(1, 15):
            row = (y - 12) // 3
            off = 2 if row % 2 else 0
            c = STONE[4] if y < 14 else STONE[3]
            if (y - 12) % 3 == 0:
                c = STONE[2]
            elif (x + off) % 4 == 0:
                c = STONE[2]
            if x == 14 or x == 1:
                c = STONE[2] if x == 14 else STONE[3]
            put(im, x, y, c)
    for x in range(3, 13):
        put(im, x, 12, IRON[0]); put(im, x, 13, WATER[1] if 5 < x < 10 else IRON[1])
    return done(im)

def anvil():
    im = new(16, 16)
    for x in range(1, 15):
        put(im, x, 5, IRON[5] if x < 12 else IRON[4]); put(im, x, 6, IRON[4]); put(im, x, 7, IRON[3])
    put(im, 0, 6, IRON[4]); put(im, 0, 5, IRON[5])   # horn
    for x in range(1, 4):
        put(im, x - 1, 6, IRON[4])
    for y in range(8, 11):
        for x in range(5, 11):
            put(im, x, y, IRON[3] if x < 9 else IRON[2])
    # stump
    for y in range(11, 15):
        for x in range(3, 13):
            put(im, x, y, W_[3] if x % 3 else W_[2])
    for x in range(3, 13):
        put(im, x, 11, W_[5])
    return done(im)

def forge():
    im = new(16, 26)
    # chimney
    for y in range(0, 8):
        for x in range(5, 11):
            c = STONE[3] if (x + (y // 2) * 2) % 4 else STONE[2]
            if y % 2 == 0: c = STONE[2]
            put(im, x, y, c)
    for x in range(4, 12):
        put(im, x, 0, STONE[4])
    # body
    for y in range(8, 25):
        for x in range(1, 15):
            row = (y - 8) // 3
            off = 2 if row % 2 else 0
            c = STONE[3]
            if (y - 8) % 3 == 0 or (x + off) % 5 == 0:
                c = STONE[2]
            if x == 14:
                c = STONE[1]
            put(im, x, y, c)
    for x in range(1, 15):
        put(im, x, 8, STONE[5]); put(im, x, 9, STONE[4])
    # glowing mouth
    for y in range(13, 21):
        for x in range(4, 12):
            d = abs(x - 7.5) / 4 + abs(y - 18) / 6
            put(im, x, y, FIRE[max(0, min(5, int(5 - d * 4)))])
    for x in range(4, 12):
        put(im, x, 12, IRON[1])
    for (x, y) in ((6, 19), (9, 19), (7, 20), (8, 18)):
        put(im, x, y, FIRE[5])
    for x in range(4, 12):
        put(im, x, 21, IRON[2])
    return done(im)

def rack():
    im = new(16, 20)
    for y in range(1, 20):
        put(im, 1, y, W_[3]); put(im, 2, y, W_[2]); put(im, 13, y, W_[3]); put(im, 14, y, W_[2])
    for x in range(1, 15):
        put(im, x, 2, W_[4]); put(im, x, 3, W_[2])
    # stretched hide with lacing
    hide = [hexc(h) for h in ("5a3a2a", "8a5a3a", "b07a52", "c8986a", "dcb488", "ecd0a8")]
    for y in range(4, 17):
        for x in range(4, 12):
            e = (y in (4, 16) and x in (4, 11))
            if e:
                continue
            c = hide[3] if (x + y) % 5 else hide[2]
            if x == 4 or y == 4:
                c = hide[4]
            if x == 11 or y == 16:
                c = hide[1]
            put(im, x, y, c)
    for y in range(5, 16, 3):
        put(im, 3, y, hide[5]); put(im, 12, y, hide[5])
    return done(im)

def trough():
    im = new(16, 16)
    box(im, 1, 6, 14, 8, 3, W_)
    for x in range(2, 14):
        put(im, x, 7, hexc("e0c060")); put(im, x, 8, hexc("c8a040") if x % 2 else hexc("f0d880"))
    for (x, y) in ((2, 14), (13, 14)):
        put(im, x, y, W_[1])
    return done(im)

def wagon(cover, trim, wheel=W_):
    im = new(32, 28)
    cr = ramp(cover, 2, 3)
    tr = ramp(trim, 2, 2)
    # canvas hood: rounded top with rib lines
    for y in range(2, 16):
        for x in range(3, 27):
            t = (y - 2) / 14
            # rounded top corners
            if y < 5 and (x < 3 + (5 - y) * 2 or x > 26 - (5 - y) * 2):
                continue
            c = cr[3] if y > 4 else cr[4]
            if y == 2:
                c = cr[5]
            if x in (9, 15, 21):
                c = cr[1]
            if x in (10, 16, 22):
                c = cr[4]
            if y > 12:
                c = cr[2]
            put(im, x, y, c)
    # painted trim band and a round window at the back
    for x in range(3, 27):
        put(im, x, 13, tr[3]); put(im, x, 14, tr[2])
    ellipse(im, 6, 8, 2, 2, BRASS[4])
    put(im, 6, 8, IRON[1])
    # bed and wheels
    for y in range(15, 20):
        for x in range(1, 30):
            c = wheel[3] if y > 15 else wheel[4]
            if y == 19:
                c = wheel[1]
            put(im, x, y, c)
    for wx in (7, 23):
        ellipse(im, wx, 22.5, 4.5, 4.5, wheel[2])
        ellipse(im, wx, 22.5, 3.2, 3.2, wheel[4])
        ellipse(im, wx, 22.5, 2.2, 2.2, (0, 0, 0, 0))
        put(im, wx, 22, wheel[1]); put(im, wx - 1, 22, wheel[3]); put(im, wx + 1, 22, wheel[3])
        put(im, wx, 21, wheel[3]); put(im, wx, 23, wheel[3])
        for i in range(-3, 4):
            put(im, wx + i, 22, wheel[2] if abs(i) > 1 else wheel[1])
    # shaft
    for x in range(28, 32):
        put(im, x, 18, wheel[2])
    return done(im)

def lamp(lit=True):
    """A Victorian-style street lamp: stepped base, fluted post with a collar,
    a four-paned lantern with a domed cap and a finial. 16 x 40, foot at the bottom."""
    im = new(16, 40)
    I = [hexc(h) for h in ("101018", "1a1a26", "262636", "343448", "48485e", "626278", "8a8aa0")]
    G = [hexc(h) for h in ("8a4a18", "c87a2c", "eaa848", "f8cc6a", "fce49a", "fff4cc", "fffbe8")] if lit else \
        [hexc(h) for h in ("1a2236", "24324e", "30425e", "3e5674", "5a7490", "7a96ae", "a0b8cc")]
    def px(x, y, c):
        put(im, x, y, c)
    # base: two steps
    for x in range(4, 12):
        px(x, 38, I[1]); px(x, 37, I[3] if x < 8 else I[2])
    for x in range(5, 11):
        px(x, 36, I[4] if x < 8 else I[2]); px(x, 35, I[3] if x < 8 else I[2])
    for x in range(6, 10):
        px(x, 34, I[5] if x < 8 else I[3])
    # post: 3 px, lit left edge, a fluting line
    for y in range(16, 34):
        px(7, y, I[5]); px(8, y, I[3]); px(9, y, I[1])
    # collar rings
    for (y, w) in ((27, 1), (17, 1)):
        for x in range(6, 11):
            px(x, y, I[5] if x < 8 else I[2])
    # scroll brackets under the lantern
    for (x, y) in ((4, 15), (5, 16), (11, 15), (10, 16), (4, 14), (11, 14)):
        px(x, y, I[4] if x < 8 else I[2])
    # lantern: tapered sides, two panes showing, bright core
    for y in range(5, 14):
        k = y - 5
        x0, x1 = 3 + (1 if k > 6 else 0), 12 - (1 if k > 6 else 0)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or x == 8 or y in (5, 13):
                c = I[4] if x < 8 else I[2]
            else:
                c = G[3]
                if lit and 6 <= x <= 7 and 7 <= y <= 11:
                    c = G[6] if y in (8, 9, 10) else G[5]
                elif lit and x in (9, 10):
                    c = G[2]
                elif not lit and (x + y) % 5 == 0:
                    c = G[5]
            px(x, y, c)
    for x in range(5, 11):
        px(x, 14, I[3])
    # domed cap and finial
    for x in range(2, 14):
        px(x, 4, I[4] if x < 8 else I[2])
    for x in range(4, 12):
        px(x, 3, I[5] if x < 8 else I[3])
    for x in range(6, 10):
        px(x, 2, I[5] if x < 8 else I[3])
    px(7, 1, I[6]); px(8, 1, I[3]); px(7, 0, I[5])
    im = done(im)
    if lit:
        # a soft warm halo (semi-transparent) around the lantern, added after the outline
        halo = new(16, 40)
        for y in range(0, 22):
            for x in range(16):
                d = ((x - 7.5) ** 2 + ((y - 9) * 1.2) ** 2) ** 0.5
                if 6 < d < 9 and get(im, x, y)[3] == 0:
                    put(halo, x, y, (255, 200, 110, int(70 * (1 - (d - 6) / 3))))
        halo.alpha_composite(im)
        im = halo
    return im

def sign():
    im = new(16, 16)
    for y in range(4, 15):
        put(im, 7, y, W_[3]); put(im, 8, y, W_[2])
    # two arrow boards
    for x in range(1, 13):
        put(im, x, 3, W_[5]); put(im, x, 4, W_[4]); put(im, x, 5, W_[3])
    put(im, 13, 4, W_[4]); put(im, 0, 4, W_[3])
    for x in range(4, 15):
        put(im, x, 8, W_[5]); put(im, x, 9, W_[4]); put(im, x, 10, W_[3])
    put(im, 15, 9, W_[4]); put(im, 3, 9, W_[3])
    for x in (3, 5, 7, 9):
        put(im, x, 4, W_[1])
    for x in (6, 8, 10, 12):
        put(im, x, 9, W_[1])
    for x in range(6, 10):
        put(im, x, 15, GREEN[3])
    return done(im)

def barricade():
    im = new(16, 16)
    for y in range(4, 15):
        put(im, 2, y, W_[3]); put(im, 13, y, W_[2])
    for y in range(5, 10):
        for x in range(0, 16):
            band = ((x + y) // 3) % 2
            c = RED[3] if band else CLOTH_W[4]
            if y == 5:
                c = RED[4] if band else CLOTH_W[5]
            if y == 9:
                c = RED[1] if band else CLOTH_W[2]
            put(im, x, y, c)
    for x in (1, 2, 3, 12, 13, 14):
        put(im, x, 15, W_[1])
    return done(im)

def counter():
    im = new(16, 16)
    box(im, 0, 2, 16, 14, 4, W_)
    for x in range(0, 16):
        put(im, x, 2, W_[6] if x % 5 else W_[5])
    # panel front
    for y in range(8, 14):
        put(im, 1, y, W_[2]); put(im, 8, y, W_[2])
    for x in range(1, 16):
        put(im, x, 8, W_[2])
    return selout(im, sides=(1, 1, 0, 0))

def register():
    im = new(16, 16)
    # brass till on the counter
    for y in range(4, 12):
        for x in range(3, 13):
            c = BRASS[4]
            if y == 4:
                c = BRASS[5]
            if x == 12 or y == 11:
                c = BRASS[2]
            put(im, x, y, c)
    for x in range(4, 12):
        put(im, x, 5, IRON[1]); put(im, x, 6, hexc("a8e0a0") if 5 <= x <= 9 else IRON[1])
    for (x, y) in ((4, 8), (6, 8), (8, 8), (10, 8), (5, 10), (7, 10), (9, 10)):
        put(im, x, y, CLOTH_W[4]); put(im, x, y + 1, BRASS[2]) if y == 8 else None
    for x in range(2, 14):
        put(im, x, 12, BRASS[3]); put(im, x, 13, BRASS[1])
    return done(im)

def shelf():
    im = new(16, 26)
    for y in range(0, 26):
        for x in range(0, 16):
            c = W_[2] if 1 < x < 14 else W_[3]
            if x == 0 or x == 15:
                c = W_[4] if x == 0 else W_[2]
            put(im, x, y, c)
    # back panel
    for y in range(1, 25):
        for x in range(1, 15):
            put(im, x, y, W_[1] if (x % 4) else hexc("2a1a18"))
    # three shelf boards
    for sy in (8, 16, 24):
        for x in range(0, 16):
            put(im, x, sy, W_[5]); put(im, x, sy + 1 if sy < 25 else sy, W_[3])
    for x in range(0, 16):
        put(im, x, 0, W_[5])
    return done(im)

def bed(foot=False):
    im = new(16, 16)
    sheet = [hexc(h) for h in ("3a2040", "5a3060", "7a4a7a", "9a5a8a", "c07aa0", "e0a8c0")]
    if not foot:
        # headboard
        for y in range(0, 5):
            for x in range(0, 16):
                put(im, x, y, W_[4] if y == 0 else (W_[3] if x % 5 else W_[2]))
        for y in range(5, 16):
            put(im, 0, y, W_[3]); put(im, 15, y, W_[2])
        # pillow
        for y in range(5, 10):
            for x in range(2, 14):
                c = CLOTH_W[4] if y > 5 else CLOTH_W[5]
                if y == 9 or x == 13:
                    c = CLOTH_W[2]
                put(im, x, y, c)
        for y in range(10, 16):
            for x in range(1, 15):
                put(im, x, y, sheet[4] if y == 10 else sheet[3])
        for x in range(1, 15):
            put(im, x, 11, CLOTH_W[4])
        return selout(im, sides=(1, 0, 1, 1))
    for y in range(0, 13):
        for x in range(1, 15):
            c = sheet[3]
            if x in (1, 14):
                c = sheet[2]
            if (x + y) % 6 == 0 and 1 < x < 14:
                c = sheet[4]   # quilt pattern
            if y % 6 == 3 and 1 < x < 14:
                c = sheet[2]
            put(im, x, y, c)
    for x in range(0, 16):
        put(im, x, 13, W_[4]); put(im, x, 14, W_[3]); put(im, x, 15, W_[1])
    for y in range(0, 13):
        put(im, 0, y, W_[3]); put(im, 15, y, W_[2])
    return selout(im, sides=(0, 1, 1, 1))

def bench():
    im = new(16, 18)
    box(im, 0, 3, 16, 13, 5, W_)
    for (x, y) in ((1, 16), (14, 16), (1, 17), (14, 17)):
        put(im, x, y, W_[1])
    # fabric, pins and scissors on top
    for y in range(3, 7):
        for x in range(2, 8):
            put(im, x, y, hexc("7aa0d8") if y > 3 else hexc("a8c8f0"))
    put(im, 9, 4, IRON[5]); put(im, 10, 5, IRON[5]); put(im, 11, 4, IRON[4]); put(im, 9, 6, RED[3]); put(im, 11, 6, RED[3])
    put(im, 12, 3, hexc("e0e0e8")); put(im, 13, 4, hexc("e0e0e8"))
    ellipse(im, 13, 5, 1.6, 1.2, RED[4])
    # spool
    put(im, 6, 1, W_[4]); put(im, 6, 2, hexc("e8d040")); put(im, 6, 3, W_[3])
    return done(im)

def desk():
    im = new(16, 16)
    box(im, 0, 4, 16, 10, 4, W_)
    for (x, y) in ((1, 14), (14, 14), (1, 15), (14, 15)):
        put(im, x, y, W_[1])
    for y in range(5, 8):
        for x in range(4, 10):
            put(im, x, y, CLOTH_W[5] if y == 5 else CLOTH_W[4])
    put(im, 11, 2, IRON[2]); put(im, 11, 3, IRON[3]); put(im, 12, 1, CLOTH_W[5]); put(im, 12, 4, IRON[1])   # ink and quill
    for y in range(10, 13):
        put(im, 7, y, W_[2]); put(im, 8, y, BRASS[4] if y == 11 else W_[2])
    return done(im)

def stove():
    im = new(16, 18)
    for y in range(3, 17):
        for x in range(0, 16):
            c = IRON[3]
            if y < 6:
                c = IRON[5] if y == 3 else IRON[4]
            if x == 15:
                c = IRON[2]
            if y == 16:
                c = IRON[1]
            put(im, x, y, c)
    # oven door with fire glow
    for y in range(8, 14):
        for x in range(3, 13):
            put(im, x, y, FIRE[2] if 4 < x < 11 and 9 < y < 13 else IRON[2])
    for x in range(5, 11):
        put(im, x, 11, FIRE[4]); put(im, x, 12, FIRE[3])
    # a pot on top with steam
    for y in range(0, 4):
        for x in range(2, 8):
            put(im, x, y, IRON[4] if y == 0 else IRON[2])
    put(im, 3, 0, IRON[5])
    for x in range(10, 14):
        put(im, x, 2, BRASS[3]); put(im, x, 3, BRASS[2])
    return done(im)

def rug():
    im = new(32, 20)
    rr = RED
    for y in range(0, 20):
        for x in range(0, 32):
            c = rr[3]
            if y in (0, 19) or x in (0, 31):
                c = rr[1]
            elif y in (2, 17) or x in (2, 29):
                c = BRASS[4]
            elif 5 <= y <= 14 and 7 <= x <= 24:
                # central medallion
                d = abs(x - 15.5) / 9 + abs(y - 9.5) / 5
                c = rr[4] if d < 0.6 else (BRASS[3] if d < 0.8 else rr[2])
                if d < 0.25:
                    c = BRASS[5]
            elif (x + y) % 4 == 0:
                c = rr[2]
            put(im, x, y, c)
    for x in range(0, 32, 2):
        put(im, x, 0, CLOTH_W[3]); put(im, x, 19, CLOTH_W[3])
    return im

def tent():
    im = new(32, 28)
    can = [hexc(h) for h in ("4a3a30", "6a5442", "8a7258", "a89070", "c8ae8a", "e0caa4")]
    for y in range(2, 26):
        t = (y - 2) / 24
        hw = 1 + t * 14
        for x in range(int(16 - hw), int(16 + hw) + 1):
            side = (x - 16) / max(hw, 1)
            c = can[4] if side < 0 else can[2]
            if abs(side) < 0.08:
                c = can[1]
            if y % 6 == 0:
                c = can[3] if side < 0 else can[1]
            put(im, x, y, c)
    # open flap
    for y in range(14, 26):
        t = (y - 14) / 12
        for x in range(int(16 - t * 5), 17):
            put(im, x, y, hexc("1a1418"))
    for y in range(14, 26):
        put(im, int(16 - (y - 14) / 12 * 5) - 1, y, can[5])
    # patch
    for y in range(18, 22):
        for x in range(22, 26):
            put(im, x, y, hexc("7a5a8a") if (x + y) % 2 else hexc("6a4a7a"))
    put(im, 16, 0, W_[3]); put(im, 16, 1, W_[3])
    for x in range(1, 31):
        put(im, x, 26, can[0])
    return done(im)

def ladder():
    im = new(16, 16)
    for y in range(8, 16):
        for x in range(2, 14):
            put(im, x, y, hexc("08060c"))
    for x in range(1, 15):
        put(im, x, 8, STONE[3]); put(im, x, 7, STONE[4])
    for y in range(0, 15):
        put(im, 4, y, W_[4]); put(im, 5, y, W_[2]); put(im, 10, y, W_[4]); put(im, 11, y, W_[2])
    for y in (2, 6, 10, 14):
        for x in range(5, 11):
            put(im, x, y, W_[5])
    return done(im)

def shopfront():
    im = new(32, 34)
    st = [hexc(h) for h in ("14121e", "241f30", "36304a", "4a4260", "605878", "7a7092", "958ca8")]
    for y in range(4, 33):
        for x in range(1, 31):
            row = (y - 4) // 3
            off = 3 if row % 2 else 0
            c = st[3]
            if (y - 4) % 3 == 0 or (x + off) % 6 == 0:
                c = st[2]
            put(im, x, y, c)
    # arched doorway
    for y in range(14, 33):
        for x in range(11, 21):
            if y < 17 and abs(x - 15.5) > 3.5 + (y - 14):
                continue
            put(im, x, y, hexc("06050a"))
    # faded sign board and a broken window with old glass
    for x in range(4, 28):
        put(im, x, 6, BRASS[2]); put(im, x, 7, W_[3]); put(im, x, 8, W_[3]); put(im, x, 9, W_[1])
    for x in range(7, 25, 3):
        put(im, x, 8, BRASS[4])
    for y in range(18, 25):
        for x in range(3, 9):
            c = hexc("3a5a7a") if (x + y) % 4 else hexc("7ab0c8")
            put(im, x, y, c)
    for y in range(18, 25):
        put(im, 6, y, st[1])
    # rubble at the foot
    for (x, y) in ((24, 31), (26, 30), (27, 31), (22, 32), (29, 31)):
        put(im, x, y, st[5]); put(im, x + 1, y, st[4])
    # cracked eave
    for x in range(0, 32):
        put(im, x, 3, st[5] if x % 7 else (0, 0, 0, 0)); put(im, x, 2, st[4] if 2 < x < 29 and x % 9 else (0, 0, 0, 0))
    return done(im)

PROPS = {
    "pact_stone": (pact_stone, "the Pact Stone"), "board": (board, "market board"), "well": (well, "the old well"),
    "anvil": (anvil, "anvil"), "forge": (forge, "forge"), "rack": (rack, "tanning rack"), "trough": (trough, "feed trough"),
    "wagon": (lambda: wagon("e8dcc0", "c04a3a"), "Saffi's caravan"), "wagon2": (lambda: wagon("4a6a9a", "e0b040"), "second caravan wagon"),
    "lamp": (lamp, "street lamp"), "sign": (sign, "signpost"), "barricade": (barricade, "road barricade"),
    "counter": (counter, "shop counter"), "register": (register, "cash register"), "shelf": (shelf, "shop shelf"),
    "bed": (bed, "bed (head end)"), "bed_foot": (lambda: bed(True), "bed (foot end)"), "bench": (bench, "sewing bench"),
    "desk": (desk, "desk"), "stove": (stove, "cook stove"), "rug": (rug, "shop rug"), "tent": (tent, "riverside tent"),
    "ladder": (ladder, "Old Town ladder"), "shopfront": (shopfront, "Old Town shopfront"),
}

# ------------------------------------------------------------------ furniture and stations you place
def f_chair(c):
    im = new(16, 24)
    r = ramp(c, 2, 3)
    for y in range(2, 14):
        put(im, 4, y, r[4]); put(im, 11, y, r[2])
    for x in range(4, 12):
        put(im, x, 2, r[5]); put(im, x, 3, r[3]); put(im, x, 7, r[4]); put(im, x, 8, r[2])
    box(im, 3, 13, 10, 4, 2, r)
    for y in range(17, 23):
        put(im, 4, y, r[3]); put(im, 11, y, r[2])
    return done(im)

def f_table(c):
    im = new(16, 20)
    r = ramp(c, 2, 3)
    box(im, 0, 6, 16, 6, 4, r)
    for y in range(12, 19):
        put(im, 1, y, r[3]); put(im, 2, y, r[2]); put(im, 13, y, r[3]); put(im, 14, y, r[2])
    # a cloth runner and a cup
    for x in range(5, 11):
        put(im, x, 6, CLOTH_W[5]); put(im, x, 7, CLOTH_W[4]); put(im, x, 8, CLOTH_W[3])
    put(im, 7, 4, CLOTH_W[4]); put(im, 8, 4, CLOTH_W[3]); put(im, 7, 5, CLOTH_W[3]); put(im, 8, 5, CLOTH_W[2])
    return done(im)

def f_plant(c):
    im = new(16, 24)
    pot = [hexc(h) for h in ("5a2a1e", "8a3e26", "b05a32", "c8784a", "e09a68", "f0c090")]
    for y in range(16, 23):
        w = 5 if y < 18 else 4
        for x in range(8 - w, 8 + w):
            put(im, x, y, pot[4] if x < 6 else (pot[3] if x < 10 else pot[2]))
    for x in range(2, 14):
        put(im, x, 16, pot[5]); put(im, x, 17, pot[1])
    clump_canopy(im, [(8, 9, 5), (5, 12, 3.5), (11, 12, 3.5), (8, 5, 3.2)], LEAF, random.Random(3))
    return done(im)

def f_bookshelf(c):
    im = new(16, 32)
    r = ramp(c, 2, 3)
    for y in range(0, 31):
        for x in range(0, 16):
            put(im, x, y, r[2] if 0 < x < 15 else (r[4] if x == 0 else r[1]))
    rng = random.Random(4)
    for sy in (2, 11, 20):
        x = 1
        while x < 15:
            w = rng.choice([1, 2, 2])
            h = rng.choice([6, 7, 7, 8])
            bc = ramp(rng.choice(["a83a3a", "3a6a9a", "4a8a4a", "c8a040", "7a4a8a", "d8d0c0"]), 2, 2)
            for yy in range(sy + 8 - h, sy + 8):
                for xx in range(x, min(15, x + w)):
                    put(im, xx, yy, bc[3] if xx == x else bc[2])
            put(im, x, sy + 8 - h + 2, bc[4])
            x += w
        for x in range(0, 16):
            put(im, x, sy + 8, r[4])
    for x in range(0, 16):
        put(im, x, 0, r[5]); put(im, x, 30, r[1])
    return done(im)

def f_rug(c):
    im = new(16, 16)
    r = ramp(c, 2, 3)
    for y in range(2, 14):
        for x in range(1, 15):
            col = r[3]
            if y in (2, 13) or x in (1, 14):
                col = r[1]
            elif y in (4, 11) or x in (3, 12):
                col = r[5]
            elif abs(x - 7.5) + abs(y - 7.5) < 3:
                col = r[4]
            put(im, x, y, col)
    return im

def f_painting(c):
    im = new(16, 16)
    for y in range(1, 13):
        for x in range(1, 15):
            put(im, x, y, BRASS[4] if (x in (1, 14) or y in (1, 12)) else BRASS[2])
    # a little landscape: sky, hills, a tree
    for y in range(3, 11):
        for x in range(3, 13):
            col = hexc("8ac0e0") if y < 6 else (GREEN[4] if y < 8 else GREEN[3])
            if y == 6 and 4 < x < 10:
                col = GREEN[5]
            put(im, x, y, col)
    put(im, 10, 4, hexc("f8e8a0"))
    put(im, 5, 6, GREEN[2]); put(im, 5, 5, GREEN[3]); put(im, 5, 7, W_[2])
    return done(im)

def f_lamp(c):
    im = new(16, 32)
    r = ramp(c, 2, 3)
    for y in range(12, 30):
        put(im, 7, y, BRASS[3]); put(im, 8, y, BRASS[2])
    for x in range(4, 12):
        put(im, x, 30, BRASS[3]); put(im, x, 31, BRASS[1])
    # shade
    for y in range(3, 12):
        hw = 2 + (y - 3) * 0.55
        for x in range(int(8 - hw), int(8 + hw) + 1):
            put(im, x, y, r[4] if x < 8 else r[3])
    for x in range(3, 13):
        put(im, x, 11, r[1])
    put(im, 7, 12, BRASS[6]); put(im, 8, 12, BRASS[5])
    return done(im)

def f_flowerbox(c):
    im = new(16, 24)
    r = ramp(c, 2, 3)
    box(im, 1, 15, 14, 8, 2, W_)
    clump_canopy(im, [(5, 12, 3.5), (11, 12, 3.5), (8, 10, 3.5)], LEAF, random.Random(9))
    for (x, y) in ((4, 9), (8, 7), (12, 10), (6, 12), (10, 11)):
        put(im, x, y, r[4]); put(im, x + 1, y, r[3]); put(im, x, y - 1, r[5]); put(im, x + 1, y + 1, r[2])
    return done(im)

def f_chest(c):
    im = new(16, 16)
    box(im, 1, 3, 14, 12, 4, W_)
    for x in range(1, 15):
        put(im, x, 3, W_[5])
    for y in range(3, 15):
        put(im, 3, y, IRON[3]); put(im, 12, y, IRON[2])
    for x in range(1, 15):
        put(im, x, 7, IRON[2])
    put(im, 7, 7, BRASS[4]); put(im, 8, 7, BRASS[3]); put(im, 7, 8, BRASS[3]); put(im, 8, 8, BRASS[2])
    return done(im)

def f_station(kind, c):
    im = new(16, 26)
    r = ramp(c, 2, 3)
    if kind == "mill":
        # hand mill: stone wheel on a wooden frame, sack beside
        box(im, 1, 12, 14, 12, 3, W_)
        ellipse(im, 8, 9, 6, 4, None, lambda x, y, nx, ny: STONE[4] if ny < -0.2 else (STONE[3] if nx < 0.3 else STONE[2]))
        ellipse(im, 8, 8.5, 1.5, 1, IRON[1])
        for y in range(1, 9):
            put(im, 13, y, W_[3])
        put(im, 12, 1, W_[4]); put(im, 14, 1, W_[2])
        for y in range(17, 23):
            for x in range(9, 15):
                put(im, x, y, CLOTH_W[4] if x < 12 else CLOTH_W[3])
    elif kind == "loom":
        for y in range(2, 25):
            put(im, 1, y, W_[4]); put(im, 2, y, W_[3]); put(im, 13, y, W_[3]); put(im, 14, y, W_[2])
        for x in range(1, 15):
            put(im, x, 2, W_[5]); put(im, x, 3, W_[3]); put(im, x, 20, W_[4]); put(im, x, 21, W_[2])
        for y in range(4, 20):
            for x in range(3, 13):
                put(im, x, y, r[4] if x % 2 else r[3])
        for y in range(12, 20):
            for x in range(3, 13):
                put(im, x, y, r[3] if (x + y) % 2 else r[2])
        for x in range(3, 13):
            put(im, x, 12, W_[5])
    elif kind == "churn":
        for y in range(8, 25):
            hw = 4 if y > 10 else 3
            for x in range(8 - hw, 8 + hw):
                c2 = W_[4] if x < 7 else (W_[3] if x < 10 else W_[2])
                if y in (11, 18, 23):
                    c2 = IRON[3]
                put(im, x, y, c2)
        for x in range(5, 11):
            put(im, x, 8, W_[5])
        for y in range(0, 8):
            put(im, 8, y, W_[4])
        for x in range(6, 11):
            put(im, x, 1, W_[3])
    elif kind == "cellar":
        box(im, 1, 8, 14, 16, 3, W_)
        for y in range(11, 24):
            for x in range(2, 14):
                put(im, x, y, hexc("2a1c18") if (x % 4 == 1) else W_[2])
        for (x, y) in ((4, 13), (8, 13), (12, 13), (4, 18), (8, 18), (12, 18)):
            ellipse(im, x, y + 1, 1.6, 1.6, hexc("f0d070"))
            put(im, x - 1, y, hexc("fff0b0"))
    elif kind in ("oven", "smelter"):
        for y in range(4, 25):
            hw = 7 if y > 9 else 7 - (9 - y)
            for x in range(8 - hw, 8 + hw):
                row = (y - 4) // 3
                off = 2 if row % 2 else 0
                col = STONE[3] if kind == "smelter" else hexc("c87a5a")
                if (y - 4) % 3 == 0 or (x + off) % 4 == 0:
                    col = STONE[2] if kind == "smelter" else hexc("9a5a42")
                put(im, x, y, col)
        for y in range(14, 22):
            for x in range(4, 12):
                d = abs(x - 7.5) / 4 + abs(y - 19) / 5
                put(im, x, y, FIRE[max(0, min(5, int(5 - d * 4)))])
        if kind == "smelter":
            for y in range(0, 6):
                put(im, 10, y, IRON[3]); put(im, 11, y, IRON[2])
            for x in range(3, 13):
                put(im, x, 22, IRON[2])
            put(im, 7, 23, hexc("f8a040")); put(im, 8, 23, hexc("f86020"))
    return done(im)

FURNITURE = {
    "chair": f_chair, "table": f_table, "plant": f_plant, "bookshelf": f_bookshelf, "rug": f_rug,
    "painting": f_painting, "lamp": f_lamp, "flowerbox": f_flowerbox, "chest": f_chest,
    "mill": lambda c: f_station("mill", c), "loom": lambda c: f_station("loom", c), "churn": lambda c: f_station("churn", c),
    "cellar": lambda c: f_station("cellar", c), "oven": lambda c: f_station("oven", c), "smelter": lambda c: f_station("smelter", c),
}
