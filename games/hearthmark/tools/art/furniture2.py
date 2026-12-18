"""
Room furniture, second take (12-18): the four pieces that were still flat
first drafts. Same sizes as interiors.py so nothing moves in the rooms.

  haybale     a bale with straw texture drawn as strands, two twine bands
  sacks       two burlap sacks, tied necks, a fold shadow, a stencilled mark
  clothbolts  a rack of rolled cloth bolts (round ends showing), not flat bands
  anvilstand  a small anvil (horn, face, heel) on a sawn stump with rings
Preview: python3 furniture2.py -> /tmp/furniture2.png
"""
import math
import random
from PIL import Image
from pal import hexc, mix, new, put, get, selout
from props import IRON
from ground import P

STRAW = P("6a4e18", "8e6c22", "b08e30", "cca844", "e2c460", "f0dc8c")
TWINE = P("4a2e1a", "7a5232")
BURLAP = P("4a3a24", "6e5a3a", "8e7850", "ac9668", "c4b080", "dccaa0")
WD = P("2a1a12", "4a2e1c", "6a4228", "8a5a34", "a87444", "c69258", "dcae72")


def haybale():
    """16 x 16: top face rows 4-7 (lit), front face rows 8-14; strands run
    along the bale, so short horizontal strokes in two tones; twine bands."""
    rng = random.Random(4)
    im = new(16, 16)
    for y in range(4, 15):
        for x in range(16):
            if y < 8:
                c = STRAW[4] if y > 4 else STRAW[5]
            else:
                c = STRAW[3] if x < 13 else STRAW[2]
                if y == 14:
                    c = STRAW[1]
            put(im, x, y, c)
    # strands: short strokes, lit on the top face, darker on the front
    for _ in range(26):
        x, y = rng.randrange(14), rng.randrange(4, 14)
        n = rng.choice((2, 3, 3, 4))
        c = STRAW[5] if y < 8 else rng.choice((STRAW[2], STRAW[4]))
        for i in range(n):
            if x + i < 16:
                put(im, x + i, y, c)
    # loose ends sticking out of the top and sides
    for (x, y) in ((2, 3), (7, 3), (12, 3), (0, 9), (15, 11)):
        put(im, x, y, STRAW[4])
    # twine bands wrap over the top and down the front
    for bx in (4, 11):
        for y in range(4, 15):
            put(im, bx, y, TWINE[1] if y < 8 else TWINE[0])
    return selout(im)


def sacks():
    """16 x 16: two burlap sacks leaning together, tied at the neck."""
    im = new(16, 16)

    def sack(cx, top, w, h, mark):
        for y in range(top, top + h):
            t = (y - top) / (h - 1)
            half = (w / 2) * (0.55 + 0.45 * math.sin(min(1.0, t * 1.4) * math.pi / 2))
            if t > 0.85:
                half -= (t - 0.85) * 6
            for x in range(int(cx - half), int(cx + half) + 1):
                nx = (x + 0.5 - cx) / max(half, 1)
                c = BURLAP[4] if nx < -0.35 else BURLAP[3] if nx < 0.4 else BURLAP[2]
                if (x + y) % 3 == 0 and nx > -0.35:
                    c = mix(c, BURLAP[1], 0.25)           # coarse weave
                put(im, x, y, c)
        # neck and tie
        put(im, int(cx) - 1, top - 1, BURLAP[3]); put(im, int(cx), top - 1, BURLAP[2])
        put(im, int(cx) - 1, top - 2, BURLAP[4]); put(im, int(cx), top - 2, BURLAP[3]); put(im, int(cx) + 1, top - 2, BURLAP[2])
        put(im, int(cx) - 1, top, TWINE[1]); put(im, int(cx), top, TWINE[1])
        # a fold shadow and a stencilled mark (a wheat ear)
        for y in range(top + 3, top + h - 2):
            put(im, int(cx + w * 0.22), y, BURLAP[1])
        if mark:
            mx, my = int(cx) - 1, top + h // 2
            for (dx, dy) in ((0, 0), (0, 1), (0, 2), (-1, 0), (1, 1), (-1, 2)):
                put(im, mx + dx, my + dy, hexc("8a4a2a"))
    sack(5, 4, 9, 11, True)
    sack(11.5, 6, 8, 9, False)
    return selout(im)


def clothbolts():
    """16 x 28: a three-shelf rack; each shelf holds three bolts of cloth
    lying end-on, so you see the round rolled ends (a spiral line) in
    different colours."""
    im = new(16, 28)
    for y in range(28):
        for x in range(16):
            put(im, x, y, WD[1] if 1 <= x <= 14 and 1 <= y <= 26 else WD[3])
    for x in range(16):
        put(im, x, 0, WD[5])
    cols = ["c04a4a", "3a6aa8", "e8c050", "5a9a5a", "8a5aa8", "e8e0d0", "d88858", "2e4a6a", "b0485a"]
    k = 0
    for sy in (2, 10, 18):
        for i in range(3):
            base = hexc(cols[k % len(cols)]); k += 1
            lit, mid, dk = mix(base, hexc("ffffff"), 0.35), base, mix(base, hexc("101018"), 0.4)
            cx, cy = 3 + i * 5, sy + 3
            for y in range(sy, sy + 7):
                for x in range(cx - 2, cx + 3):
                    d = math.hypot(x - cx, y - cy)
                    if d > 2.9:
                        continue
                    c = mid
                    if x - cx + y - cy < -2:
                        c = lit
                    elif x - cx + y - cy > 2:
                        c = dk
                    put(im, x, y, c)
            # the rolled spiral: a darker ring and a dark centre
            # the rolled end: an open ring (the last turn of cloth) round a dark core
            for (dx, dy) in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)):
                put(im, cx + dx, cy + dy, dk if (dx, dy) != (-1, -1) else mid)
            put(im, cx, cy, mix(base, hexc("101018"), 0.65))
        # shelf board
        for x in range(16):
            put(im, x, sy + 7, WD[5]); put(im, x, sy + 8, WD[2])
    return selout(im)


def anvilstand():
    """16 x 16: a small anvil (horn to the left, flat face lit, heel to the
    right) on a sawn stump with growth rings on top."""
    im = new(16, 16)
    # stump
    for y in range(9, 16):
        for x in range(4, 12):
            c = WD[4] if x < 6 else WD[3] if x < 10 else WD[2]
            if y == 15:
                c = WD[1]
            put(im, x, y, c)
    for x in range(4, 12):
        put(im, x, 9, WD[5])
    for x in (5, 8, 10):
        for y in range(11, 15):
            put(im, x, y, mix(get(im, x, y), WD[1], 0.35))         # bark furrows
    # anvil: face rows 4-5, waist 6-7, foot 8
    I = IRON
    for x in range(3, 14):
        put(im, x, 4, I[6] if x < 10 else I[5]); put(im, x, 5, I[4])
    for x in range(0, 3):                                           # the horn, tapering
        put(im, x + 0, 5, I[3]) if x > 0 else None
    put(im, 1, 4, I[5]); put(im, 2, 4, I[6]); put(im, 0, 5, I[3]); put(im, 1, 5, I[4]); put(im, 2, 5, I[4])
    put(im, 14, 4, I[5]); put(im, 14, 5, I[3])                      # heel
    for x in range(6, 11):
        put(im, x, 6, I[3]); put(im, x, 7, I[2])
    for x in range(5, 12):
        put(im, x, 8, I[3] if x < 9 else I[2])
    put(im, 12, 4, I[2])                                            # the hardy hole
    return selout(im)


FURNITURE2 = {"haybale": haybale, "sacks": sacks, "clothbolts": clothbolts, "anvilstand": anvilstand}

if __name__ == "__main__":
    out = Image.new("RGBA", (4 * 20, 32), (150, 110, 70, 255))
    for i, fn in enumerate(FURNITURE2.values()):
        im = fn()
        out.alpha_composite(im, (i * 20 + 2, 30 - im.height))
    out.resize((out.width * 6, out.height * 6), Image.NEAREST).save("/tmp/furniture2.png")
    print("wrote /tmp/furniture2.png")
