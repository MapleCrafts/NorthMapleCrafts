"""Ground tiles (16 x 16, several variants per strip) and the grass edge pieces.

Variants of one tile share the same quiet base so any two sit side by side
without a seam; the detail (blades, pebbles, flowers) stays a pixel inside
the edges.
"""
from pal import *
import random

# master ramps (darkest -> lightest), shared by everything outdoors
GREEN = [hexc(h) for h in ("1e3b2e", "2a5435", "3a7139", "4f8b3d", "6ea547", "97c25a", "c4dc7a")]
AUTUMN = [hexc(h) for h in ("3e2a26", "5e3d2a", "7f5a30", "a07a38", "bf9a48", "d8bb62", "ecd68a")]
SNOW = [hexc(h) for h in ("6a7a9a", "8a9cba", "a8bad2", "c4d4e6", "dce6f0", "eef4f8", "ffffff")]
DIRT = [hexc(h) for h in ("3a2a2a", "5a3e30", "7a5638", "96704a", "b08a5c", "c8a674", "dcc392")]
STONE = [hexc(h) for h in ("2a2a36", "3e3e4c", "56566a", "706f82", "8c8a9a", "aaa6b2", "c8c4cc")]
WOOD = [hexc(h) for h in ("2e1c1c", "4a2c24", "6a402c", "8a5636", "a8703e", "c48c50", "dcac6c")]
WATER = [hexc(h) for h in ("1a2a4a", "1e3e66", "245a84", "2e76a0", "4a94b8", "78b8d0", "b8e0ec")]

def base(ramp, idx, rng, speck=0.12, lo=-1, hi=1):
    im = new(16, 16)
    for y in range(16):
        for x in range(16):
            c = ramp[idx]
            r = rng.random()
            if r < speck / 2:
                c = ramp[idx + lo]
            elif r < speck:
                c = ramp[idx + hi]
            put(im, x, y, c)
    return im

def blade(im, x, y, ramp, i, tall=2):
    """A little grass tuft: a 'v' of blades, light tip, dark base."""
    put(im, x, y, ramp[i + 1])
    put(im, x + 2, y, ramp[i + 1])
    put(im, x + 1, y + 1, ramp[i])
    put(im, x, y + 1, ramp[i])
    put(im, x + 2, y + 1, ramp[i])
    put(im, x + 1, y + 2, ramp[i - 1])
    if tall > 2:
        put(im, x + 1, y - 1, ramp[i + 2])

def grass_tile(v, ramp=GREEN, flowers=True, season="summer"):
    rng = random.Random(100 + v * 31 + len(season))
    im = base(ramp, 3, rng, 0.03)
    # soft patches: a darker and a lighter blob, low contrast
    for tone, n in ((2, 1), (4, 2)):
        for _ in range(n):
            cx, cy = rng.randint(3, 12), rng.randint(3, 12)
            for yy in range(-1, 2):
                for xx in range(-2, 3):
                    if abs(xx) + abs(yy) < 3 and rng.random() < 0.8:
                        put(im, cx + xx, cy + yy, ramp[tone])
    # tufts: light tips, dark roots
    n = [1, 2, 1, 0, 2, 1, 1, 2][v % 8]
    for _ in range(n):
        x, y = rng.randint(1, 10), rng.randint(3, 12)
        put(im, x, y, ramp[5]); put(im, x + 2, y - 1, ramp[5]); put(im, x + 4, y, ramp[4])
        put(im, x, y + 1, ramp[4]); put(im, x + 2, y, ramp[4]); put(im, x + 4, y + 1, ramp[3])
        put(im, x + 1, y + 2, ramp[2]); put(im, x + 2, y + 1, ramp[3]); put(im, x + 3, y + 2, ramp[2])
        put(im, x + 2, y + 2, ramp[1])
    if season == "winter":
        return im
    if flowers and v == 7 and False:
        pass
    if flowers and v == 7:
        cols = [hexc("f4f0e8"), hexc("f2d45a"), hexc("e88aa8"), hexc("a8b8f0")]
        for _ in range(2 if v == 7 else 1):
            fx, fy = rng.randint(2, 12), rng.randint(2, 12)
            c = cols[(v + fx) % 4]
            put(im, fx, fy, c); put(im, fx + 2, fy, c); put(im, fx + 1, fy - 1, c); put(im, fx + 1, fy + 1, c)
            put(im, fx + 1, fy, hexc("f8e060") if c != cols[1] else hexc("c86a30"))
            put(im, fx + 1, fy + 2, ramp[1])
    if season == "autumn" and v >= 3:
        # fallen leaves
        lc = [hexc("c8502a"), hexc("e08a30"), hexc("a83a2a")]
        for _ in range(3):
            lx, ly = rng.randint(1, 13), rng.randint(1, 13)
            c = lc[rng.randint(0, 2)]
            put(im, lx, ly, c); put(im, lx + 1, ly, shift(c, -1)); put(im, lx, ly + 1, shift(c, 1))
    return im

def snow_tile(v):
    rng = random.Random(900 + v * 17)
    im = base(SNOW, 4, rng, 0.1)
    # sparkle and soft drifts
    for _ in range(3):
        cx, cy = rng.randint(2, 12), rng.randint(2, 12)
        for i in range(rng.randint(3, 6)):
            put(im, cx + i, cy, SNOW[3])
        for i in range(rng.randint(2, 4)):
            put(im, cx + i + 1, cy - 1, SNOW[5])
    if v >= 4:
        # a grass blade poking through
        bx, by = rng.randint(2, 12), rng.randint(3, 12)
        put(im, bx, by, GREEN[2]); put(im, bx + 1, by - 1, GREEN[3]); put(im, bx + 2, by, GREEN[2])
    put(im, rng.randint(2, 13), rng.randint(2, 13), SNOW[6])
    return im

def path_tile(v):
    rng = random.Random(300 + v * 13)
    im = base(DIRT, 4, rng, 0.22)
    # pebbles: 2x1 or 2x2 stones with a highlight
    for _ in range(rng.randint(2, 4)):
        x, y = rng.randint(1, 12), rng.randint(1, 13)
        put(im, x, y, STONE[4]); put(im, x + 1, y, STONE[3]); put(im, x, y + 1, DIRT[2]); put(im, x + 1, y + 1, DIRT[2])
    # wheel-rut dark streaks
    for _ in range(2):
        x, y = rng.randint(1, 10), rng.randint(1, 14)
        for i in range(rng.randint(2, 4)):
            put(im, x + i, y, DIRT[3])
    if v == 3:
        put(im, 6, 6, DIRT[6]); put(im, 7, 6, DIRT[5])
    return im

def cobble_tile(v):
    """Rounded paving stones in a running bond: rows 8 px tall, 1 px mortar."""
    rng = random.Random(500 + v)
    im = new(16, 16)
    st = [mix(c, DIRT[i], 0.28) for i, c in enumerate(STONE)]
    rect(im, 0, 0, 16, 16, st[1])
    for ry, off in ((0, 0), (8, 4)):
        x = -off
        while x < 16:
            w = rng.choice([8, 8, 7, 9])
            tone = rng.choice([3, 4, 4, 4, 5])
            for yy in range(0, 7):
                for xx in range(0, w - 1):
                    if (yy in (0, 6)) and (xx in (0, w - 2)):
                        continue   # rounded corners
                    c = st[tone]
                    if yy == 0 or xx == 0:
                        c = st[min(6, tone + 1)]
                    if yy == 6 or xx == w - 2:
                        c = st[tone - 1]
                    if yy == 6 and xx == w - 2:
                        c = st[tone - 2]
                    put(im, (x + xx) % 16, ry + yy, c)
            if rng.random() < 0.15:
                put(im, (x + w - 1) % 16, ry + 7, GREEN[3])
            x += w
    return im

def water_tile(v):
    rng = random.Random(700 + v)
    im = base(WATER, 2, rng, 0.0)
    # slow swells: soft lighter bands that wrap at the tile edge
    for y in range(16):
        for x in range(16):
            k = (y * 16 + (x // 4) * 3 + v * 40) % 64
            if k < 6:
                put(im, x, y, WATER[3])
    # wave crests: little arcs, light on top, darker underneath
    for _ in range(3):
        x, y = rng.randint(1, 10), rng.randint(2, 13)
        put(im, x + 1, y, WATER[5]); put(im, x + 2, y, WATER[5]); put(im, x + 3, y, WATER[4])
        put(im, x, y + 1, WATER[4]); put(im, x + 4, y + 1, WATER[3])
        put(im, x + 1, y + 1, WATER[1]); put(im, x + 2, y + 1, WATER[1])
    if v == 1:
        put(im, rng.randint(3, 12), rng.randint(3, 12), WATER[6])
    return im

def plank_tile(v, ramp=WOOD, horizontal=True, dark_gaps=True):
    rng = random.Random(800 + v)
    im = new(16, 16)
    for band in range(4):
        y0 = band * 4
        tone = 4 if band % 2 == 0 else 3
        seam = (band * 7 + v * 5) % 16
        for y in range(y0, y0 + 4):
            for x in range(16):
                c = ramp[tone]
                if y == y0:
                    c = ramp[tone + 1]
                if y == y0 + 3:
                    c = ramp[2] if dark_gaps else ramp[tone - 1]
                if x == seam and y != y0 + 3:
                    c = ramp[2]
                if rng.random() < 0.05 and y not in (y0, y0 + 3):
                    c = ramp[tone - 1]
                put(im, x, y, c)
        # nail heads at the seam
        put(im, (seam + 1) % 16, y0 + 1, ramp[1])
    return im

def bridge_tile():
    im = new(16, 16)
    # planks running across the river (vertical boards seen from above)
    for b in range(4):
        x0 = b * 4
        tone = 4 if b % 2 else 3
        for y in range(16):
            for x in range(x0, x0 + 4):
                c = WOOD[tone]
                if x == x0:
                    c = WOOD[tone + 1]
                if x == x0 + 3:
                    c = WOOD[1]
                put(im, x, y, c)
        put(im, x0 + 1, 2, WOOD[0]); put(im, x0 + 1, 13, WOOD[0])
    # rails on both edges
    for y in range(16):
        put(im, 0, y, WOOD[1])
        put(im, 15, y, WOOD[1])
    return im

def field_tile(v):
    rng = random.Random(400 + v)
    im = base(DIRT, 3, rng, 0.2)
    # weedy untilled earth with a few green sprigs
    for _ in range(3):
        x, y = rng.randint(1, 12), rng.randint(3, 13)
        put(im, x, y, GREEN[3]); put(im, x + 1, y - 1, GREEN[4]); put(im, x + 2, y, GREEN[3])
    for _ in range(3):
        put(im, rng.randint(0, 15), rng.randint(0, 15), DIRT[5])
    return im

def soil_tile(wet):
    rng = random.Random(410 + wet)
    r = [shift(c, -1) for c in DIRT] if wet else DIRT
    im = base(r, 2 if wet else 3, rng, 0.12)
    # furrows: two raised rows with a light top lip and a dark trench
    for fy in (2, 10):
        for x in range(1, 15):
            put(im, x, fy, r[5 if not wet else 4])
            put(im, x, fy + 1, r[4 if not wet else 3])
            put(im, x, fy + 4, r[1])
            put(im, x, fy + 5, r[1] if x % 3 else r[0])
    if wet:
        for _ in range(4):
            put(im, rng.randint(1, 14), rng.randint(1, 14), mix(r[4], WATER[5], 0.4))
    return im

def quarry_tile(v):
    rng = random.Random(600 + v)
    gravel = [mix(c, DIRT[i], 0.35) for i, c in enumerate(STONE)]
    im = base(gravel, 4, rng, 0.35)
    for _ in range(4 + v):
        x, y = rng.randint(0, 14), rng.randint(0, 14)
        put(im, x, y, gravel[5]); put(im, x + 1, y, gravel[3]); put(im, x, y + 1, gravel[2])
    return im

def floor_tile(v):
    return plank_tile(v + 2, [hexc(h) for h in ("3a2420", "5a3628", "7a4c30", "9a643a", "b47c48", "c89a60", "dcb47a")])

def wall_tile():
    im = new(16, 16)
    w = [hexc(h) for h in ("2a1c22", "3e2a2a", "5a3c32", "6e4c3a", "86604a", "a07a5a", "b89470")]
    # wainscot boards below, plaster above
    for y in range(16):
        for x in range(16):
            if y < 9:
                c = w[4] if (x + y) % 7 else w[3]
                if y == 0:
                    c = w[5]
            else:
                c = w[3] if x % 4 else w[1]
                if y == 9:
                    c = w[5]
                if y == 15:
                    c = w[1]
            put(im, x, y, c)
    return im

def delve_floor(v):
    rng = random.Random(1000 + v)
    r = [hexc(h) for h in ("14121e", "201c2c", "2c283a", "3a3448", "4a4258", "5c546a", "726a80")]
    im = base(r, 3, rng, 0.25)
    # broken flagstones of the buried street
    for y in (0, 8):
        for x in range(16):
            put(im, x, y, r[1])
    for x, y0 in ((5 + v * 3, 0), (11 - v * 2, 8)):
        for y in range(y0, y0 + 8):
            put(im, x % 16, y, r[1])
    for _ in range(3):
        put(im, rng.randint(1, 14), rng.randint(1, 14), r[5])
    if v == 1:
        for i in range(4):
            put(im, 3 + i, 12 - (i % 2), r[0])   # crack
    return im

def delve_wall():
    im = new(16, 16)
    r = [hexc(h) for h in ("0e0c16", "1a1626", "282236", "363046", "463e56", "5a5068", "6e6480")]
    # old brick
    for y in range(16):
        for x in range(16):
            row = y // 4
            off = 4 if row % 2 else 0
            c = r[3]
            if y % 4 == 0:
                c = r[1]
            elif (x + off) % 8 == 0:
                c = r[1]
            elif y % 4 == 1:
                c = r[4]
            put(im, x, y, c)
    for x in range(16):
        put(im, x, 15, r[0])
    return im

def variants(fn, n):
    return strip([fn(i) for i in range(n)])

# ------------------------------------------------------------------ grass edges
def grass_edge(ramp=GREEN, snow=False):
    """4 frames: grass spilling over the TOP edge of a path tile, then bottom, left, right.
    Drawn over the path tile next to a grass tile."""
    rng = random.Random(77 + (5 if snow else 0))
    top = new(16, 16)
    # depth of the overhang per column: a lumpy, natural line with blade tips
    depth = [2, 2, 3, 3, 2, 1, 2, 3, 4, 3, 2, 2, 1, 2, 3, 2]
    for x in range(16):
        d = depth[x]
        for y in range(d):
            c = ramp[3]
            if y == d - 1:
                c = ramp[4] if not snow else ramp[4]
            put(top, x, y, c)
        if not snow:
            # soft shade on the path just under the grass
            put(top, x, d, (20, 30, 20, 70))
    if not snow:
        for x in (3, 8, 13):
            put(top, x, depth[x], ramp[4]); put(top, x, depth[x] + 1, (20, 30, 20, 70))
    bottom = top.transpose(Image.FLIP_TOP_BOTTOM)
    left = top.transpose(Image.TRANSPOSE)
    right = left.transpose(Image.FLIP_LEFT_RIGHT)
    # under-lip shadows should still fall downward: lighten the flipped ones a touch
    return strip([top, bottom, left, right])

def water_edge():
    """Top bank of the river: muddy lip and a pale foam line. One frame."""
    im = new(16, 16)
    for x in range(16):
        h = 3 + (1 if x % 5 in (1, 2) else 0)
        for y in range(h):
            put(im, x, y, DIRT[2] if y < h - 1 else DIRT[1])
        put(im, x, h, mix(WATER[5], WATER[6], 0.5) if x % 3 else WATER[4])
        put(im, x, h + 1, WATER[3] if x % 4 == 0 else (0, 0, 0, 0))
    return im

from PIL import Image

def all_tiles():
    return {
        "tile_grass": (variants(lambda v: grass_tile(v), 8), "grass", 8),
        "tile_grass_autumn": (variants(lambda v: grass_tile(v, [mix(c, AUTUMN[i], 0.55) for i, c in enumerate(GREEN)], False, "autumn"), 8), "grass in autumn (dry, fallen leaves)", 8),
        "tile_grass_winter": (variants(snow_tile, 8), "grass in winter (snow)", 8),
        "tile_yard": (variants(lambda v: grass_tile(v + 1, [shift(c, 0) for c in GREEN], False, "yard"), 2), "yard grass by homes", 2),
        "tile_pen": (variants(lambda v: grass_tile([0, 5][v], [mix(c, AUTUMN[i], 0.15) for i, c in enumerate(GREEN)], False, "pen"), 2), "pasture grass", 2),
        "tile_path": (variants(path_tile, 4), "dirt path", 4),
        "tile_cobble": (variants(cobble_tile, 2), "cobblestone square", 2),
        "tile_water": (variants(water_tile, 2), "river water", 2),
        "tile_bridge": (bridge_tile(), "bridge planks", 1),
        "tile_field": (variants(field_tile, 2), "field earth (untilled)", 2),
        "tile_soil": (strip([soil_tile(0), soil_tile(1)]), "tilled soil: dry, then watered", 2),
        "tile_floor": (variants(floor_tile, 2), "wooden floor indoors", 2),
        "tile_wall": (wall_tile(), "indoor wall", 1),
        "tile_quarry": (variants(quarry_tile, 3), "quarry gravel", 3),
        "tile_delve_floor": (variants(delve_floor, 2), "Old Town floor", 2),
        "tile_delve_wall": (delve_wall(), "Old Town wall", 1),
    }
