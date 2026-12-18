"""
Props, second take (12-18): the shop fittings and a few town props that were
still first drafts. Same rules as the rest of the art: one pixel grid, light
from the top-left, a small ramp per material, selout() outline.

  prop_shelf      a two-tier display stand; the stocked good (mini_<id>, 16 px)
                  stands on the top tier (overlay.gd)
  prop_counter_l / prop_counter / prop_counter_r
                  the shop counter in three pieces so a run of tiles reads as
                  one long counter with closed ends
  prop_register   a brass cash register
  prop_trough / prop_trough_r   the two halves of the ranch water trough
  prop_well       the old stone well with its roof, crank and bucket
  prop_barricade  a timber road barrier with faded red and white boards

Preview: python3 props2.py -> /tmp/props2.png
"""
import math
from PIL import Image
from pal import hexc, mix, new, put, get, selout
from props import IRON, BRASS, RED, W_
from tiles import STONE, WATER

WD = [hexc(h) for h in ("2a1a12", "4a2e1c", "6a4228", "8a5a34", "a87444", "c69258", "dcae72")]


def done(im):
    return selout(im)


# ------------------------------------------------------------------ shop

def shelf():
    """16 x 16: a display table with a cloth skirt. Its top is at rows 4-7;
    the stocked good (mini_<id>) stands on it (overlay.gd puts the good's
    foot on row 4)."""
    im = new(16, 16)
    # table top: lit far edge, top face, front edge
    for x in range(1, 15):
        put(im, x, 4, WD[6]); put(im, x, 5, WD[5]); put(im, x, 6, WD[5]); put(im, x, 7, WD[3])
    # cloth skirt hanging in folds (cream with a red band)
    CL = [hexc("b8a888"), hexc("d8ccb0"), hexc("ece4d0")]
    for y in range(8, 14):
        for x in range(1, 15):
            c = CL[2] if x % 4 in (1, 2) else CL[1]
            if x % 4 == 0:
                c = CL[0]
            if y == 11:
                c = RED[3] if x % 4 else RED[2]
            put(im, x, y, c)
    for x in range(2, 14, 3):
        put(im, x, 13, (0, 0, 0, 0) if x % 2 else CL[0])
    # feet showing under the cloth
    for x in (2, 13):
        put(im, x, 14, WD[1]); put(im, x, 15, WD[1])
    return done(im)


def counter_piece(left, right):
    """16 x 18: thick counter top (lit), panelled front. Ends get a rounded
    corner and a darker side so a run of pieces reads as one counter."""
    im = new(16, 18)
    for x in range(16):
        put(im, x, 2, WD[6]); put(im, x, 3, WD[5]); put(im, x, 4, WD[5]); put(im, x, 5, WD[3])
    for y in range(6, 17):
        for x in range(16):
            c = WD[3]
            if x % 8 in (1, 6) or y in (7, 15):
                c = WD[2]                      # panel mouldings
            elif x % 8 == 2 and 8 <= y <= 14:
                c = WD[4]                      # lit inner edge of the panel
            put(im, x, y, c)
    for x in range(16):
        put(im, x, 17, WD[1])                  # kick plate
    if left:
        put(im, 0, 2, (0, 0, 0, 0))
        for y in range(5, 18):
            put(im, 0, y, WD[4])
    if right:
        put(im, 15, 2, (0, 0, 0, 0))
        for y in range(5, 18):
            put(im, 15, y, WD[1])
    o = selout(im)
    # keep the joins between pieces open: no outline down the inner sides
    if not left:
        for y in range(18):
            if get(o, 0, y) == get(o, 0, 0) and get(im, 0, y)[3] == 0:
                pass
    return o


def register():
    """16 x 16: a brass cash register with a row of keys and a little
    'sale' flag in its window. Sits on the counter (the tile above it)."""
    im = new(16, 16)
    B = BRASS
    # body: wider at the base, a sloped key bank, a tall back with the window
    for y in range(4, 15):
        for x in range(2, 14):
            if y < 9 and (x < 4 or x > 11):
                continue
            c = B[3] if x < 9 else B[2]
            if x == 2 or (y < 9 and x == 4):
                c = B[5]
            put(im, x, y, c)
    for x in range(4, 12):
        put(im, x, 4, B[5])
    # the window with the sale flags
    for x in range(5, 11):
        put(im, x, 5, hexc("2a2018")); put(im, x, 6, hexc("2a2018"))
    put(im, 6, 5, hexc("f4ecd8")); put(im, 7, 5, hexc("f4ecd8")); put(im, 9, 6, hexc("f4ecd8"))
    # keys
    for y in (10, 12):
        for x in range(3, 13, 2):
            put(im, x, y, hexc("f4ecd8")); put(im, x, y + 1, B[1])
    # cash drawer
    for x in range(2, 14):
        put(im, x, 14, B[1])
    put(im, 8, 14, B[5])
    # crank on the side
    put(im, 14, 9, IRON[4]); put(im, 15, 9, IRON[3]); put(im, 15, 8, IRON[5])
    return done(im)


# ------------------------------------------------------------------ ranch

def trough(right):
    """16 x 16 half of a two-tile plank trough on short legs; the water
    shows inside. left half has the end board on its left, right on its right."""
    im = new(16, 16)
    for y in range(6, 13):
        for x in range(16):
            put(im, x, y, WD[3] if y > 7 else WD[4])
    for x in range(16):
        put(im, x, 6, WD[5]); put(im, x, 12, WD[1])
        put(im, x, 9, WD[2])                                   # plank seam
    # water: rows 7-8, inset from the ends
    for x in range(16):
        if (not right and x < 2) or (right and x > 13):
            continue
        put(im, x, 7, WATER[3] if (x % 5) else WATER[4]); put(im, x, 8, WATER[2])
    # end board and legs
    ex = 0 if not right else 15
    for y in range(5, 13):
        put(im, ex, y, WD[4] if not right else WD[2])
    for lx in ((1, 2) if not right else (13, 14)):
        put(im, lx, 13, WD[1]); put(im, lx, 14, WD[1])
    # iron band
    bx = 5 if not right else 10
    for y in range(6, 13):
        put(im, bx, y, IRON[3])
    put(im, bx, 6, IRON[5])
    return done(im)


# ------------------------------------------------------------------ town

def well():
    """24 x 30: the old well. A round wall of fitted stones (lit top-left),
    dark water inside, two posts and a shingle roof, a crank and a bucket on
    its rope."""
    im = new(24, 30)
    ST = STONE
    cx = 12
    # the round wall: an ellipse seen from above-front
    for y in range(16, 29):
        for x in range(1, 23):
            nx = (x + 0.5 - cx) / 11
            top_y = 19 - math.sqrt(max(0, 1 - nx * nx)) * 3
            bot_y = 26 + math.sqrt(max(0, 1 - nx * nx)) * 2
            if top_y <= y <= bot_y and abs(nx) <= 1:
                row = int((y - 16) // 3)
                brick = int((x + (2 if row % 2 else 0)) // 4)
                c = ST[3] if (brick + row) % 3 else ST[4]
                if (x + (2 if row % 2 else 0)) % 4 == 3 or (y - 16) % 3 == 2:
                    c = ST[2]                                   # mortar
                if nx < -0.6:
                    c = mix(c, ST[5], 0.3)
                elif nx > 0.6:
                    c = mix(c, ST[1], 0.35)
                put(im, x, y, c)
    # the rim (top face of the wall) and the dark water inside
    for x in range(2, 22):
        nx = (x + 0.5 - cx) / 10
        if abs(nx) > 1:
            continue
        h = math.sqrt(1 - nx * nx)
        yt = int(round(18 - h * 2.5))
        yb = int(round(18 + h * 2.5))
        for y in range(yt, yb + 1):
            put(im, x, y, ST[5] if y in (yt, yb) else hexc("0e1820"))
        if abs(nx) < 0.5:
            put(im, x, 18, hexc("1e3040"))                      # a dull glint on the water
    # posts
    for px, lit in ((3, True), (20, False)):
        for y in range(5, 19):
            put(im, px, y, WD[4] if lit else WD[2]); put(im, px + 1, y, WD[3] if lit else WD[1])
    # crossbar with the crank
    for x in range(3, 22):
        put(im, x, 9, WD[3]); put(im, x, 10, WD[2])
    put(im, 22, 9, IRON[4]); put(im, 23, 10, IRON[3]); put(im, 23, 11, IRON[5])
    # rope and bucket
    for y in range(11, 14):
        put(im, 12, y, hexc("c8b088"))
    for y in range(14, 17):
        for x in range(10, 15):
            put(im, x, y, WD[3] if x < 13 else WD[2])
    for x in range(10, 15):
        put(im, x, 14, IRON[4])
    # roof: two shingle slopes
    for y in range(0, 7):
        half = 4 + y * 2
        for x in range(cx - half, cx + half):
            if 0 <= x < 24:
                left = x < cx
                c = RED[3] if left else RED[2]
                if (x + y) % 4 == 0:
                    c = RED[2] if left else RED[1]
                if y == 6:
                    c = RED[1]
                put(im, x, y, c)
    for y in range(0, 6):
        put(im, cx - 1, y, RED[4]); put(im, cx, y, RED[3])
    return done(im)


def barricade():
    """16 x 18: a timber road barrier, two splayed legs each side and two
    boards painted in faded red and white stripes."""
    im = new(16, 18)
    for (x0, x1) in ((1, 3), (13, 15)):
        for y in range(6, 18):
            t = (y - 6) / 11
            put(im, int(round(x0 + (0 - 1) * t * 0)), y, WD[3])
        for y in range(6, 18):
            put(im, x0 + 0, y, WD[3]); put(im, x0 + 1, y, WD[2])
    for by in (5, 10):
        for x in range(0, 16):
            stripe = ((x + by) // 3) % 2
            c = hexc("e8e0d0") if stripe else RED[3]
            put(im, x, by, mix(c, hexc("ffffff"), 0.25) if True else c)
            put(im, x, by + 1, c)
            put(im, x, by + 2, mix(c, WD[1], 0.45))
    return done(im)


def all_props2():
    return {
        "prop_shelf": shelf(),
        "prop_counter_l": counter_piece(True, False),
        "prop_counter": counter_piece(False, False),
        "prop_counter_r": counter_piece(False, True),
        "prop_register": register(),
        "prop_trough": trough(False),
        "prop_trough_r": trough(True),
        "prop_well": well(),
        "prop_barricade": barricade(),
    }


if __name__ == "__main__":
    ps = all_props2()
    out = Image.new("RGBA", (len(ps) * 28, 34), (96, 128, 80, 255))
    for i, (n, im) in enumerate(ps.items()):
        out.alpha_composite(im, (i * 28 + 2, 32 - im.height))
    # the counter as a run
    run = Image.new("RGBA", (80, 24), (150, 110, 70, 255))
    for i, n in enumerate(("prop_counter_l", "prop_counter", "prop_counter", "prop_counter_r")):
        run.alpha_composite(ps[n], (8 + i * 16, 4))
    run.alpha_composite(ps["prop_register"], (24, -8))
    big = Image.new("RGBA", (out.width, out.height + 30), (40, 40, 40, 255))
    big.alpha_composite(out, (0, 0)); big.alpha_composite(run, (0, 36 - 2))
    big.resize((big.width * 5, big.height * 5), Image.NEAREST).save("/tmp/props2.png")
    print("wrote /tmp/props2.png")
