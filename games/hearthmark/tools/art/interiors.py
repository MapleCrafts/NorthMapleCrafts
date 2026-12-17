"""Inside the buildings: floors and the furniture that makes a room read as
a smithy, a kitchen, a barn or a tailor's shop (Dec 17).

Floors are 16 x 16 tiles with 4 variants side by side (64 x 16), so the map
picks one per tile. Furniture is saved as furniture_<id>.png and placed in
rooms.gd as "f_<id>"; each image's bottom centre sits on the bottom of its tile.
"""
from pal import *
from tiles import STONE, WOOD
from props import box, done, IRON, BRASS, FIRE, CLOTH_W, RED
import random

W_ = WOOD
CLAY = [hexc(h) for h in ("5a3a30", "7a4c3a", "946048", "a6705a", "b88268", "cc9c80")]
STRAW = [hexc(h) for h in ("5a4418", "8a6a24", "b89236", "d8b450", "ecd27a", "f8eab0")]
OAK = [hexc(h) for h in ("3a281c", "4e3624", "5e4430", "6c5038", "785a3e", "866648")]
GLASS = [hexc(h) for h in ("2a3a5a", "3e5a82", "5a82aa", "8ab4d4", "c4e0f0", "f0faff")]

# ------------------------------------------------------------------ floors
def floor_flags():
    """Big worn flagstones, one or two to a tile, with thin dark joints (smithy, apothecary)."""
    im = new(64, 16)
    FL = [hexc(h) for h in ("3e3a40", "57525a", "6a646a", "78726f", "86807a", "948e86")]
    for v in range(4):
        rng = random.Random(40 + v)
        ox = v * 16
        split = [None, 9, None, 6][v]
        stones = [(0, 0, 16, 16)] if split is None else [(0, 0, split, 16), (split, 0, 16 - split, 16)]
        for (x0, y0, w, h) in stones:
            base = rng.choice([2, 3, 3, 4])
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    c = FL[base]
                    if x == x0 + w - 1 or y == y0 + h - 1:
                        c = FL[0]
                    elif y == y0 or x == x0:
                        c = FL[min(5, base + 1)]
                    elif rng.random() < 0.07:
                        c = FL[base - 1]
                    put(im, ox + x, y, c)
    return im

def floor_kitchen():
    """Warm terracotta squares (the Lantern's kitchen, the bakery end)."""
    im = new(64, 16)
    for v in range(4):
        rng = random.Random(60 + v)
        ox = v * 16
        for ty in range(2):
            for tx in range(2):
                tone = 3 if (tx + ty) % 2 == 0 else 2
                for y in range(8):
                    for x in range(8):
                        c = CLAY[tone]
                        if y == 0 or x == 0:
                            c = CLAY[tone + 1]
                        if y == 7 or x == 7:
                            c = CLAY[1]
                        if rng.random() < 0.05:
                            c = CLAY[tone - 1]
                        put(im, ox + tx * 8 + x, ty * 8 + y, c)
    return im

def floor_oak():
    """Dark oak boards (homes, the office, the surgery)."""
    im = new(64, 16)
    for v in range(4):
        rng = random.Random(80 + v)
        ox = v * 16
        for y in range(16):
            for x in range(16):
                board = y // 4
                c = OAK[3] if board % 2 else OAK[4]
                if y % 4 == 3:
                    c = OAK[1]
                elif y % 4 == 0:
                    c = OAK[5] if board % 2 == 0 else OAK[4]
                put(im, ox + x, y, c)
        # board ends, staggered
        for board in range(4):
            ex = (rng.randrange(16) + board * 5) % 16
            for y in range(board * 4, board * 4 + 3):
                put(im, ox + ex, y, OAK[1])
        for _ in range(3):   # grain
            gx, gy = rng.randrange(16), rng.randrange(16)
            if gy % 4 not in (0, 3):
                put(im, ox + gx, gy, OAK[2]); put(im, ox + (gx + 1) % 16, gy, OAK[2])
    return im

def floor_straw():
    """Packed earth with loose straw (the barn)."""
    im = new(64, 16)
    for v in range(4):
        rng = random.Random(100 + v)
        ox = v * 16
        for y in range(16):
            for x in range(16):
                put(im, ox + x, y, hexc("8a6a4a") if rng.random() < 0.7 else hexc("7a5c40"))
        for _ in range(9):
            x, y = rng.randrange(15), rng.randrange(16)
            dx = rng.choice([1, -1])
            put(im, ox + x, y, STRAW[4]); put(im, ox + min(15, max(0, x + dx)), y, STRAW[3])
            if rng.random() < 0.5:
                put(im, ox + min(15, max(0, x + 2 * dx)), (y + 1) % 16, STRAW[2])
    return im

FLOORS = {"floor_flags": (floor_flags, "flagstone floor (smithy, kitchen)"),
          "floor_kitchen": (floor_kitchen, "terracotta kitchen tiles"),
          "floor_oak": (floor_oak, "dark oak floorboards (homes, office)"),
          "floor_straw": (floor_straw, "barn floor: packed earth and straw")}

# ------------------------------------------------------------------ furniture
def window():
    """A window set in the back wall, with a sill. Hung on the wall row."""
    im = new(16, 18)
    rect(im, 2, 1, 12, 13, W_[2])
    for y in range(2, 13):
        for x in range(3, 13):
            c = GLASS[3] if (x + y) % 9 > 2 else GLASS[4]
            if y > 8:
                c = GLASS[2]
            put(im, x, y, c)
    for y in range(2, 13):
        put(im, 7, y, W_[3]); put(im, 8, y, W_[2])
    for x in range(3, 13):
        put(im, x, 7, W_[3])
    put(im, 4, 3, GLASS[5]); put(im, 5, 3, GLASS[5]); put(im, 4, 4, GLASS[5])
    box(im, 1, 13, 14, 3, 1, W_)
    return done(im)

def crate():
    im = new(16, 16)
    box(im, 1, 3, 14, 12, 3, W_)
    for y in range(6, 15):
        put(im, 1 + (y - 6) * 13 // 8, y, W_[2])
    for x in range(1, 15):
        put(im, x, 6, W_[4])
    put(im, 2, 7, IRON[4]); put(im, 13, 7, IRON[4]); put(im, 2, 13, IRON[3]); put(im, 13, 13, IRON[3])
    return done(im)

def barrel():
    im = new(16, 20)
    for y in range(3, 19):
        bulge = 1 if 6 < y < 16 else 0
        for x in range(3 - bulge, 13 + bulge):
            c = W_[3] if x < 7 else (W_[2] if x > 10 else W_[4] if x == 7 else W_[3])
            put(im, x, y, c)
    for y in (5, 11, 16):
        for x in range(2, 14):
            put(im, x, y, IRON[3] if x < 9 else IRON[2])
    ellipse(im, 8, 3.5, 5, 1.6, W_[5])
    ellipse(im, 8, 3.5, 3.5, 0.9, W_[4])
    return done(im)

def sacks():
    """Two flour or grain sacks slumped together."""
    im = new(16, 16)
    sack = [hexc(h) for h in ("5a4a34", "8a7650", "b0a074", "ccbe96", "e2d8b8", "f4eedc")]
    for (cx, cy, rx, ry) in ((5, 10, 4.5, 5), (11, 11, 4.2, 4.5)):
        ellipse(im, cx, cy, rx, ry, None, lambda x, y, nx, ny: sack[4] if nx < -0.3 and ny < 0 else (sack[3] if nx < 0.4 else sack[2]))
        put(im, int(cx), int(cy - ry), sack[1]); put(im, int(cx) + 1, int(cy - ry), sack[1])
    for x in range(3, 8):
        put(im, x, 9, sack[2])
    return done(im)

def toolrack():
    """Tongs, hammers and files hung on a board on the wall."""
    im = new(16, 18)
    box(im, 0, 2, 16, 10, 1, W_)
    for x, h in ((2, 9), (5, 7), (8, 10), (11, 8), (14, 6)):
        for y in range(3, 3 + h):
            put(im, x, y, IRON[4] if y < 5 else IRON[3])
    put(im, 4, 4, IRON[5]); put(im, 6, 4, IRON[5]); put(im, 4, 5, IRON[4]); put(im, 6, 5, IRON[4])
    rect(im, 10, 3, 3, 2, IRON[5])
    return done(im)

def coalbin():
    im = new(16, 16)
    box(im, 1, 5, 14, 10, 2, IRON)
    rng = random.Random(7)
    for y in range(2, 7):
        for x in range(2, 14):
            if rng.random() < 0.8 - (6 - y) * 0.12:
                put(im, x, y, hexc("1a1a22") if rng.random() < 0.6 else hexc("3a3a4a"))
    return done(im)

def tub():
    """The quench tub: a half barrel of dark water."""
    im = new(16, 14)
    for y in range(4, 13):
        for x in range(1, 15):
            put(im, x, y, W_[3] if x < 8 else W_[2])
    for x in range(1, 15):
        put(im, x, 8, IRON[3])
    ellipse(im, 8, 4, 7, 2.2, W_[5])
    ellipse(im, 8, 4, 5.5, 1.4, GLASS[1])
    put(im, 6, 4, GLASS[3]); put(im, 7, 4, GLASS[3])
    return done(im)

def workbench():
    im = new(16, 20)
    box(im, 0, 6, 16, 6, 3, W_)
    for y in range(12, 19):
        put(im, 1, y, W_[3]); put(im, 14, y, W_[2])
    for x in range(1, 15):
        put(im, x, 16, W_[2])
    # a plane, a saw, shavings
    rect(im, 3, 4, 4, 2, W_[4]); put(im, 4, 3, IRON[4])
    for x in range(9, 14):
        put(im, x, 5, IRON[5])
    put(im, 13, 4, W_[3])
    put(im, 7, 6, STRAW[4]); put(im, 8, 6, STRAW[5])
    return done(im)

def haybale():
    im = new(16, 16)
    box(im, 0, 4, 16, 11, 4, STRAW)
    rng = random.Random(11)
    for _ in range(18):
        x, y = rng.randrange(16), rng.randrange(4, 15)
        put(im, x, y, STRAW[rng.choice([2, 5])])
    for y in range(4, 15):
        put(im, 5, y, hexc("8a5a2a")); put(im, 11, y, hexc("8a5a2a"))
    return done(im)

def clothbolts():
    """A rack of cloth bolts in many colours (the tailor's)."""
    im = new(16, 28)
    rect(im, 0, 0, 16, 27, W_[2])
    rect(im, 1, 1, 14, 25, W_[1])
    rng = random.Random(5)
    cols = ["c04a4a", "3a6aa8", "e8c050", "5a9a5a", "8a5aa8", "e8e0d0", "d88858", "2a2a3a"]
    for sy in (2, 10, 18):
        for i in range(3):
            c = ramp(cols[(sy + i * 3) % len(cols)], 2, 2)
            for y in range(sy, sy + 7):
                for x in range(1 + i * 5, 5 + i * 5):
                    put(im, x, y, c[3] if y < sy + 2 else (c[2] if x == 4 + i * 5 else c[3]))
            put(im, 2 + i * 5, sy + 1, c[4])
        for x in range(16):
            put(im, x, sy + 7, W_[4])
    return done(im)

def dressform():
    """A tailor's dummy wearing a half-made coat."""
    im = new(16, 30)
    coat = ramp("4a6a8a", 2, 3)
    ellipse(im, 8, 9, 5, 6, None, lambda x, y, nx, ny: coat[4] if nx < -0.3 else (coat[3] if nx < 0.4 else coat[2]))
    for y in range(13, 19):
        hw = 4 - (y - 13) * 0.3
        for x in range(int(8 - hw), int(8 + hw) + 1):
            put(im, x, y, coat[3] if x < 9 else coat[2])
    for y in range(4, 16):
        put(im, 8, y, CLOTH_W[4] if y % 3 else CLOTH_W[2])   # basting stitches
    rect(im, 7, 2, 3, 2, W_[4])
    for y in range(19, 28):
        put(im, 8, y, W_[3])
    for x in range(4, 13):
        put(im, x, 28, W_[2])
    return done(im)

def dresser():
    im = new(16, 22)
    box(im, 0, 4, 16, 17, 3, OAK)
    for dy in (8, 13, 17):
        for x in range(1, 15):
            put(im, x, dy, OAK[1])
        put(im, 7, dy + 2, BRASS[4]); put(im, 8, dy + 2, BRASS[3])
    ellipse(im, 4, 2.5, 1.5, 1.5, hexc("d8d0c0"))   # a jug
    rect(im, 10, 2, 3, 2, hexc("a04a4a"))            # a book
    return done(im)

def wardrobe():
    im = new(16, 32)
    box(im, 0, 1, 16, 30, 2, OAK)
    for y in range(4, 30):
        put(im, 7, y, OAK[1]); put(im, 8, y, OAK[2])
    for y in (5, 17):
        for x in (2, 10):
            rect(im, x, y, 4, 10, OAK[4])
            for yy in range(y, y + 10):
                put(im, x + 3, yy, OAK[2])
    put(im, 6, 16, BRASS[4]); put(im, 9, 16, BRASS[4])
    return done(im)

def jars():
    """A dresser of jars and bottles (apothecary, pantry)."""
    im = new(16, 30)
    rect(im, 0, 0, 16, 29, W_[2])
    rect(im, 1, 1, 14, 27, W_[1])
    rng = random.Random(21)
    for sy in (2, 10, 18):
        x = 1
        while x < 14:
            w = rng.choice([2, 3])
            c = ramp(rng.choice(["5a9a5a", "c86040", "4a7ab0", "d8b04a", "a05aa0", "e8e0d0"]), 2, 2)
            h = rng.choice([4, 5, 6])
            for y in range(sy + 7 - h, sy + 7):
                for xx in range(x, min(15, x + w)):
                    put(im, xx, y, c[3] if xx == x else c[2])
            put(im, x, sy + 7 - h, c[4])
            x += w + 1
        for xx in range(16):
            put(im, xx, sy + 7, W_[4])
    return done(im)

def hearth():
    """A stone fireplace with a kettle on the hook (homes)."""
    im = new(16, 26)
    for y in range(2, 25):
        for x in range(0, 16):
            put(im, x, y, STONE[3] if (x // 4 + y // 3) % 2 else STONE[2])
    rect(im, 0, 0, 16, 3, STONE[4])
    rect(im, 3, 11, 10, 13, hexc("1a1418"))
    ellipse(im, 8, 21, 4, 2.5, None, lambda x, y, nx, ny: FIRE[4] if ny < -0.2 else FIRE[2])
    put(im, 8, 18, FIRE[5]); put(im, 7, 19, FIRE[4])
    ellipse(im, 8, 15, 2.5, 2, IRON[2])
    put(im, 8, 11, IRON[3]); put(im, 8, 12, IRON[3])
    rect(im, 0, 24, 16, 2, STONE[1])
    return done(im)

def sink():
    """A stone sink on a wooden stand with a pump handle (kitchens)."""
    im = new(16, 20)
    box(im, 0, 7, 16, 12, 3, W_)
    rect(im, 2, 7, 12, 3, STONE[4]); rect(im, 3, 8, 10, 1, GLASS[2])
    for y in range(1, 8):
        put(im, 13, y, IRON[3])
    for x in range(10, 14):
        put(im, x, 1, IRON[4])
    put(im, 11, 6, GLASS[4])
    return done(im)

def potrack():
    """Copper pots and ladles hung on the kitchen wall."""
    im = new(16, 16)
    for x in range(16):
        put(im, x, 2, IRON[3])
    COPPER = [hexc(h) for h in ("4a2014", "7a3a1e", "b05a2a", "d8803e", "f0a860", "fcd8a0")]
    for (cx, w, h) in ((3, 4, 6), (9, 5, 7)):
        for y in range(3, 3 + h):
            put(im, cx, y, IRON[4]) if y < 5 else None
        ellipse(im, cx, 3 + h + 2, w / 2 + 0.5, 2.5, None, lambda x, y, nx, ny: COPPER[4] if nx < -0.2 else COPPER[3])
    for y in range(3, 12):
        put(im, 14, y, IRON[5])
    ellipse(im, 14, 12, 1.5, 1.2, IRON[4])
    return done(im)

def bread():
    """A rack of fresh loaves (the Lantern's ovens end)."""
    im = new(16, 26)
    rect(im, 0, 0, 16, 25, W_[2])
    LOAF = [hexc(h) for h in ("5a2a12", "8a4a1e", "b8702e", "d89a4a", "ecc078", "f8e0a8")]
    for sy in (3, 11, 19):
        for x in range(16):
            put(im, x, sy + 4, W_[4])
        for lx in (1, 6, 11):
            ellipse(im, lx + 2, sy + 2, 2.4, 1.8, None, lambda x, y, nx, ny: LOAF[4] if ny < -0.3 else LOAF[3])
            put(im, lx + 1, sy + 1, LOAF[5])
    return done(im)

def anvilstand():
    """A spare anvil on a stump, for Ansel's lighter work."""
    im = new(16, 16)
    box(im, 4, 9, 8, 6, 2, W_)
    rect(im, 2, 5, 12, 3, IRON[4]); rect(im, 0, 5, 3, 2, IRON[3]); rect(im, 5, 8, 6, 1, IRON[2])
    for x in range(2, 14):
        put(im, x, 5, IRON[5])
    return done(im)

FURNITURE = {
    "window": (window, "window in a room's back wall"),
    "crate": (crate, "wooden crate"), "barrel": (barrel, "barrel"), "sacks": (sacks, "grain and flour sacks"),
    "toolrack": (toolrack, "smith's tool rack on the wall"), "coalbin": (coalbin, "coal bin"),
    "tub": (tub, "quench tub"), "workbench": (workbench, "carpenter's workbench"), "haybale": (haybale, "hay bale"),
    "clothbolts": (clothbolts, "rack of cloth bolts"), "dressform": (dressform, "tailor's dummy"),
    "dresser": (dresser, "chest of drawers"), "wardrobe": (wardrobe, "wardrobe"), "jars": (jars, "shelves of jars"),
    "hearth": (hearth, "stone fireplace with kettle"), "sink": (sink, "stone sink with pump"),
    "potrack": (potrack, "copper pots on the wall"), "bread": (bread, "rack of loaves"), "anvilstand": (anvilstand, "small anvil on a stump"),
}

if __name__ == "__main__":
    sheet = new(16 * 10, 34 * 2 + 20)
    for i, (k, (fn, _)) in enumerate(FURNITURE.items()):
        im = fn()
        paste(sheet, im, (i % 10) * 16, (i // 10) * 34 + 34 - im.height)
    for i, (k, (fn, _)) in enumerate(FLOORS.items()):
        paste(sheet, fn(), i * 40, 70)
    big = sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (60, 50, 44, 255)); bg.alpha_composite(big)
    bg.save("/tmp/interiors_x4.png")
    print("saved /tmp/interiors_x4.png")
