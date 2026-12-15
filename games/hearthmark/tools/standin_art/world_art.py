"""Ground tiles, trees, rocks, crops, animals, monsters, props and buildings."""
from pix import *
import random

PAL = {
    "grass": hexc("6fa046"), "grass_d": hexc("4f7f36"), "grass_l": hexc("93c05a"),
    "path": hexc("c9a978"), "path_d": hexc("a9875a"),
    "cobble": hexc("9c958a"), "water": hexc("3f7fb0"), "water_l": hexc("7fb6d8"),
    "wood": hexc("8a5a34"), "wood_d": hexc("5e3a22"), "wood_l": hexc("b07a48"),
    "soil": hexc("5c3b24"), "soil_wet": hexc("38251a"),
    "stone": hexc("8d8a86"), "stone_d": hexc("5f5c5c"), "leaf": hexc("3f7a3a"),
}

def variants(fn, n, seed):
    return strip([fn(random.Random(seed * 100 + i), i) for i in range(n)])

# ------------------------------------------------------------------ tiles (16 x 16)

def t_grass(rng, i, base=None):
    base = base or PAL["grass"]
    im = new(16, 16)
    noise_fill(im, 0, 0, 16, 16, base, rng, 0.07)
    for _ in range(3 + i % 3):
        x, y = rng.randrange(1, 15), rng.randrange(2, 15)
        px(im, x, y, dark(base, 0.3)); px(im, x - 1, y - 1, dark(base, 0.2)); px(im, x + 1, y - 1, dark(base, 0.2))
    if i == 7:
        x, y = rng.randrange(3, 13), rng.randrange(3, 13)
        col = rng.choice([hexc("f4e27a"), hexc("f2a2b8"), hexc("eef0ff")])
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            px(im, x + dx, y + dy, col)
        px(im, x, y, hexc("e8a040"))
    return im

def t_yard(rng, i):
    return t_grass(rng, i, hexc("7ba24c"))

def t_pen(rng, i):
    im = t_grass(rng, i, hexc("86a452"))
    for _ in range(3):
        x, y = rng.randrange(1, 14), rng.randrange(1, 14)
        px(im, x, y, hexc("a8945c")); px(im, x + 1, y, hexc("a8945c"))
    return im

def t_path(rng, i):
    im = new(16, 16)
    noise_fill(im, 0, 0, 16, 16, PAL["path"], rng, 0.06)
    for _ in range(3):
        x, y = rng.randrange(1, 14), rng.randrange(1, 14)
        px(im, x, y, PAL["path_d"]); px(im, x + 1, y, light(PAL["path"], 0.2))
    return im

def t_quarry(rng, i):
    im = new(16, 16)
    noise_fill(im, 0, 0, 16, 16, hexc("a39b8c"), rng, 0.08)
    for _ in range(5):
        x, y = rng.randrange(0, 15), rng.randrange(0, 15)
        px(im, x, y, hexc("6f6a62")); px(im, x, y - 1, hexc("c8c2b4"))
    return im

def t_cobble(rng, i):
    im = new(16, 16)
    rect(im, 0, 0, 16, 16, hexc("847d72"))
    stones = [(0, 0, 7, 5), (8, 0, 8, 6), (0, 6, 5, 5), (6, 7, 6, 4), (13, 7, 3, 5), (0, 12, 8, 4), (9, 12, 7, 4)]
    if i == 1:
        stones = [(0, 0, 5, 6), (6, 0, 10, 5), (0, 7, 8, 4), (9, 6, 7, 6), (0, 12, 6, 4), (7, 13, 9, 3)]
    for (x, y, w, h) in stones:
        c = mix(hexc("a69e90"), hexc("bab2a2"), rng.random())
        rect(im, x, y, w - 1, h - 1, c)
        rect(im, x, y, w - 1, 1, light(c, 0.15))
        px(im, x, y, hexc("847d72")); px(im, x + w - 2, y + h - 2, dark(c, 0.15))
    return im

def t_water(rng, i):
    im = new(16, 16)
    noise_fill(im, 0, 0, 16, 16, PAL["water"], rng, 0.05)
    for _ in range(2):
        x, y = rng.randrange(1, 10), rng.randrange(2, 14)
        for k in range(4):
            px(im, x + k, y, PAL["water_l"])
    return im

def t_bridge(rng, i):
    im = new(16, 16)
    for y in range(0, 16, 4):
        c = mix(PAL["wood"], PAL["wood_l"], rng.random() * 0.4)
        rect(im, 0, y, 16, 3, c)
        rect(im, 0, y + 3, 16, 1, PAL["wood_d"])
        px(im, 2, y + 1, PAL["wood_d"]); px(im, 13, y + 1, PAL["wood_d"])
    return im

def t_field(rng, i):
    im = new(16, 16)
    noise_fill(im, 0, 0, 16, 16, hexc("8a6440"), rng, 0.06)
    for y in (3, 8, 13):
        for x in range(16):
            px(im, x, y, hexc("6a4a2e")); px(im, x, y - 1, hexc("a07a50"))
    if i % 2 == 0:
        x = rng.randrange(3, 12)
        px(im, x, 6, hexc("6fa046")); px(im, x + 1, 5, hexc("8fc05a"))
    return im

def t_grass_autumn(rng, i):
    im = t_grass(rng, i % 7, hexc("9a9a4a"))
    for _ in range(2 + i % 2):   # fallen leaves
        x, y = rng.randrange(1, 15), rng.randrange(1, 15)
        px(im, x, y, rng.choice([hexc("d06a30"), hexc("e0a83a"), hexc("b04a2a")]))
    return im

def t_grass_winter(rng, i):
    im = new(16, 16)
    noise_fill(im, 0, 0, 16, 16, hexc("e6edf4"), rng, 0.03)
    for _ in range(2 + i % 3):   # grass poking through the snow
        x, y = rng.randrange(1, 15), rng.randrange(2, 15)
        px(im, x, y, hexc("7f9a6a")); px(im, x - 1, y - 1, hexc("9ab088"))
    for _ in range(3):
        px(im, rng.randrange(16), rng.randrange(16), hexc("c8d4e2"))
    return im

def t_floor(rng, i):
    im = new(16, 16)
    for y in range(0, 16, 4):
        c = mix(hexc("b68456"), hexc("c49564"), rng.random() * 0.5)
        rect(im, 0, y, 16, 4, c)
        rect(im, 0, y + 3, 16, 1, hexc("97683f"))
        for _ in range(2):
            px(im, rng.randrange(16), y + 1, dark(c, 0.08))
        if (y // 4 + i) % 3 == 0:
            seam = rng.randrange(2, 14)
            px(im, seam, y, hexc("97683f")); px(im, seam, y + 1, hexc("97683f")); px(im, seam, y + 2, hexc("97683f"))
    return im

def t_wall(rng, i):
    im = new(16, 16)
    rect(im, 0, 0, 16, 16, hexc("6a4a36"))
    for x in range(0, 16, 4):
        rect(im, x, 0, 1, 12, hexc("5a3c2a"))
    rect(im, 0, 12, 16, 4, hexc("8a6448"))
    rect(im, 0, 12, 16, 1, hexc("a47e5a"))
    return im

def t_soil(rng, i):
    im = new(16, 16)
    base = PAL["soil"] if i == 0 else PAL["soil_wet"]
    rect(im, 1, 1, 14, 14, base)
    noise_fill(im, 1, 1, 14, 14, base, rng, 0.08)
    for y in (4, 8, 12):
        rect(im, 2, y, 12, 1, dark(base, 0.3)); rect(im, 2, y - 1, 12, 1, light(base, 0.18))
    for _ in range(4):   # crumbs catch the light, so freshly worked soil reads at a glance
        px(im, rng.randrange(2, 14), rng.randrange(2, 14), light(base, 0.35))
    if i == 1:           # watered: a wet sheen
        for _ in range(3):
            x, y = rng.randrange(3, 12), rng.randrange(3, 13)
            rect(im, x, y, 2, 1, hexc("55606a"))
    outline(im, dark(base, 0.5))
    return im

def t_delve_floor(rng, i):
    im = new(16, 16)
    noise_fill(im, 0, 0, 16, 16, hexc("3f3a48"), rng, 0.08)
    rect(im, 0, 15, 16, 1, hexc("2e2a36")); rect(im, 15, 0, 1, 16, hexc("2e2a36"))
    if i == 1:
        line(im, 3, 4, 8, 9, hexc("2e2a36"))
    return im

def t_delve_wall(rng, i):
    im = new(16, 16)
    rect(im, 0, 0, 16, 16, hexc("1e1a24"))
    for row in range(3):
        off = 4 if row % 2 else 0
        for col in range(-1, 3):
            rect(im, col * 8 + off, row * 4, 7, 3, hexc("3a3444"))
            rect(im, col * 8 + off, row * 4, 7, 1, hexc("4a4456"))
    rect(im, 0, 12, 16, 4, hexc("15121a"))
    return im

TILES = {
    "grass": (t_grass, 8), "yard": (t_yard, 2), "pen": (t_pen, 2), "path": (t_path, 4), "cobble": (t_cobble, 2),
    "water": (t_water, 2), "bridge": (t_bridge, 1), "field": (t_field, 2), "floor": (t_floor, 2), "wall": (t_wall, 1),
    "grass_autumn": (t_grass_autumn, 8), "grass_winter": (t_grass_winter, 8),
    "quarry": (t_quarry, 3), "soil": (t_soil, 2), "delve_floor": (t_delve_floor, 2), "delve_wall": (t_delve_wall, 1),
}

# ------------------------------------------------------------------ nature

SEASON_LEAVES = {
    "": [hexc("3d7a3a"), hexc("4a8a3c"), hexc("3a6e44")],
    "autumn": [hexc("c8642c"), hexc("d89a34"), hexc("a8442c")],
}

def bare_tree(rng, i):
    """Winter: bare branches with snow on top."""
    im = new(32, 48)
    bark, bark_l = hexc("5e3c24"), hexc("7a5034")
    rect(im, 13, 26, 6, 20, bark); rect(im, 13, 26, 2, 20, bark_l)
    px(im, 12, 45, bark); px(im, 19, 45, bark)
    for (x0, y0, x1, y1) in [(16, 27, 7, 12), (16, 25, 25, 10), (16, 26, 16, 6), (10, 18, 5, 14), (21, 16, 27, 15), (16, 14, 12, 8), (16, 12, 21, 6)]:
        line(im, x0, y0, x1 + rng.randint(-1, 1), y1, bark)
    for (x, y) in [(7, 11), (25, 9), (16, 5), (5, 13), (27, 14), (12, 7), (21, 5)]:
        rect(im, x - 1, y - 1, 3, 1, hexc("f4f8fc"))
    shade(im, hi=0.1, lo=0.15)
    outline(im)
    return im

def tree(rng, i, season=""):
    if season == "winter":
        return bare_tree(rng, i)
    im = new(32, 48)
    # trunk
    rect(im, 13, 30, 6, 16, hexc("6a4428")); rect(im, 13, 30, 2, 16, hexc("86583a"))
    px(im, 12, 45, hexc("6a4428")); px(im, 19, 45, hexc("6a4428"))
    leaf = SEASON_LEAVES[season][i % 3]
    blobs = [(16, 16, 12, 11), (9, 24, 8, 7), (23, 24, 8, 7), (16, 27, 10, 6), (11, 13, 6, 6), (21, 12, 7, 6)]
    for (cx, cy, rx, ry) in blobs:
        ellipse(im, cx + rng.uniform(-1, 1), cy + rng.uniform(-1, 1), rx, ry, leaf)
    # inner leaf clusters with light from the top-left
    for _ in range(14):
        cx, cy = rng.uniform(6, 26), rng.uniform(6, 30)
        if get(im, int(cx), int(cy))[3] == 0:
            continue
        ellipse(im, cx, cy, 3, 2.4, light(leaf, 0.18) if cy < 18 else dark(leaf, 0.12))
    for _ in range(6):
        cx, cy = rng.uniform(8, 18), rng.uniform(6, 14)
        if get(im, int(cx), int(cy))[3]:
            ellipse(im, cx, cy, 2, 1.5, light(leaf, 0.35))
    if i == 0 and season == "":
        for _ in range(6):
            x, y = rng.randrange(7, 25), rng.randrange(10, 30)
            if get(im, x, y)[3]:
                px(im, x, y, hexc("d8403a")); px(im, x, y - 1, hexc("f07a5a"))
    shade(im, hi=0.12, lo=0.2)
    outline(im)
    return im

def bush(rng, i):
    im = new(16, 16)
    ellipse(im, 8, 10, 7, 5.5, hexc("4a8a3c"))
    for _ in range(5):
        ellipse(im, rng.uniform(4, 12), rng.uniform(6, 12), 2.5, 2, hexc("5fa04a"))
    shade(im); outline(im)
    return im

def rock(kind):
    im = new(16, 16)
    base = hexc("8e8984") if kind != "coal" else hexc("6e6a6a")
    poly(im, [(2, 13), (3, 7), (7, 3), (12, 4), (14, 9), (13, 14)], base)
    poly(im, [(4, 8), (7, 4), (11, 5), (8, 9)], light(base, 0.25))
    fleck = hexc("d48a5a") if kind == "ore" else hexc("26222a")
    for (x, y) in [(6, 10), (10, 8), (9, 12), (11, 11)]:
        px(im, x, y, fleck); px(im, x + 1, y, light(fleck, 0.3) if kind == "ore" else fleck)
    shade(im, hi=0.1); outline(im)
    return im

def fence():
    return strip([fence_h(), fence_v()])

def fence_v():
    im = new(16, 16)
    rect(im, 6, 0, 4, 16, hexc("9a6a3e")); rect(im, 6, 0, 1, 16, hexc("b88a5a"))
    rect(im, 5, 2, 6, 3, hexc("a8764a")); rect(im, 5, 10, 6, 3, hexc("a8764a"))
    outline(im)
    return im

def fence_h():
    im = new(16, 16)
    rect(im, 0, 5, 16, 2, hexc("9a6a3e")); rect(im, 0, 10, 16, 2, hexc("9a6a3e"))
    rect(im, 0, 7, 16, 1, hexc("6a4428")); rect(im, 0, 12, 16, 1, hexc("6a4428"))
    rect(im, 6, 2, 4, 13, hexc("a8764a")); rect(im, 6, 2, 1, 13, hexc("c08e5e"))
    outline(im)
    return im

# ------------------------------------------------------------------ crops: 4 growth stages, 16 x 16 each

CROP_COL = {"wheat": hexc("e0c060"), "cotton": hexc("f4f2ea"), "potato": hexc("b98a58"), "corn": hexc("f0d040"), "pumpkin": hexc("e88a2a")}

def crop(kind):
    frames = []
    stem, stem_l = hexc("4f8f36"), hexc("74b04a")
    for st in range(4):
        im = new(16, 16)
        h = [3, 6, 10, 12][st]
        if kind in ("wheat", "corn"):
            for x in ((5, 8, 11) if st > 0 else (8,)):
                line(im, x, 15, x, 15 - h, stem)
                px(im, x - 1, 13 - h // 2, stem_l)
            if st == 3:
                for x in (5, 8, 11):
                    if kind == "wheat":
                        rect(im, x - 1, 15 - h - 2, 2, 4, CROP_COL[kind])
                    else:
                        rect(im, x - 1, 15 - h + 2, 2, 4, CROP_COL[kind]); px(im, x - 1, 15 - h + 1, stem_l)
        elif kind == "pumpkin":
            line(im, 2, 14, 14, 14, stem)
            for x in range(3, 14, 3):
                ellipse(im, x, 12 - st, 2, 1.5 + st * 0.3, stem_l)
            if st >= 2:
                c = CROP_COL[kind] if st == 3 else hexc("9ab040")
                ellipse(im, 8, 11, 4 + (st == 3), 3.5, c)
                px(im, 8, 7, stem)
        else:  # cotton, potato: bushy plant
            line(im, 8, 15, 8, 15 - h, stem)
            for k in range(st + 1):
                ellipse(im, 8 + (k % 2 * 2 - 1) * 3, 14 - k * 3, 2.5, 1.6, stem_l)
            if st == 3:
                for (x, y) in [(5, 6), (11, 5), (8, 3)]:
                    if kind == "cotton":
                        ellipse(im, x, y, 2, 2, CROP_COL[kind])
                    else:
                        ellipse(im, x, y + 2, 1.6, 1.6, hexc("e8e0f0"))
        shade(im, hi=0.12, lo=0.15); outline(im)
        frames.append(im)
    return strip(frames)

# ------------------------------------------------------------------ animals: 2 frames, 24 x 16, facing right

def cow_frame(step, spots=True):
    im = new(24, 16)
    white, brown = hexc("f2eee6"), hexc("5a3a2a")
    for (x, dy) in ((5, step), (8, -step), (15, -step), (18, step)):
        rect(im, x, 11, 2, 4 + dy * 0 , hexc("6a5a4a"))
        rect(im, x, 15 - (1 if dy > 0 else 0), 2, 1, hexc("3a2a22"))
    ellipse(im, 11.5, 8, 9, 4.5, white)
    if spots:
        ellipse(im, 8, 7, 3, 2.5, brown); ellipse(im, 14, 9, 2.4, 2, brown)
    rect(im, 18, 3, 5, 5, white); rect(im, 19, 7, 4, 2, hexc("f0b0a8"))
    px(im, 18, 2, hexc("d8cfb0")); px(im, 22, 2, hexc("d8cfb0")); px(im, 21, 4, hexc("2a1a1a"))
    px(im, 2, 6, brown); px(im, 2, 7, brown); px(im, 1, 8, brown)
    shade(im, hi=0.08, lo=0.2); outline(im)
    return im

def sheep_frame(step):
    im = new(24, 16)
    for (x, dy) in ((6, step), (9, -step), (14, -step), (17, step)):
        rect(im, x, 11, 2, 4, hexc("3a3230"))
    wool = hexc("f2efe6")
    for (cx, cy) in [(8, 8), (12, 6), (16, 8), (11, 10), (14, 10), (7, 10)]:
        ellipse(im, cx, cy, 3.5, 3, wool)
    rect(im, 18, 5, 4, 5, hexc("3e3634")); px(im, 21, 6, hexc("e8e0d0"))
    px(im, 17, 5, hexc("3e3634"))
    shade(im, hi=0.06, lo=0.15); outline(im)
    return im

def hollow_frame(k):
    im = new(16, 20)
    body = hexc("4a4856")
    rect(im, 3, 4 + k, 10, 15 - k, body)
    rect(im, 4, 3 + k, 8, 1, body)
    rect(im, 5, 8 + k, 2, 2, hexc("9ef0d8")); rect(im, 9, 8 + k, 2, 2, hexc("9ef0d8"))
    for x in range(3, 13, 3):
        px(im, x, 19, (0, 0, 0, 0))
    rect(im, 5, 13 + k, 6, 1, dark(body, 0.4))
    shade(im); outline(im)
    return im

def moth_frame(k):
    im = new(16, 16)
    wing = hexc("d0703a")
    if k == 0:
        poly(im, [(8, 8), (1, 2), (2, 10)], wing); poly(im, [(8, 8), (15, 2), (14, 10)], wing)
    else:
        poly(im, [(8, 8), (2, 6), (4, 12)], wing); poly(im, [(8, 8), (14, 6), (12, 12)], wing)
    px(im, 4, 6, hexc("f4c27a")); px(im, 12, 6, hexc("f4c27a"))
    rect(im, 7, 5, 2, 7, hexc("3a2a24"))
    shade(im); outline(im)
    return im
