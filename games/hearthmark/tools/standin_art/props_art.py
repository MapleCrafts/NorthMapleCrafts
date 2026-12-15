"""Props (things placed on the map) and buildings."""
from pix import *
from items_art import finish, W_, WD, WL, METAL, METAL_D
import random

def prop(kind):
    if kind == "pact_stone":
        im = new(16, 32)
        poly(im, [(3, 31), (2, 8), (5, 2), (11, 2), (14, 8), (13, 31)], hexc("8e8c96"))
        rect(im, 4, 4, 2, 26, hexc("a8a6b0"))
        for i in range(6):
            x, y = 6 + (i % 2) * 4, 8 + (i // 2) * 7
            c = hexc("e0c060") if i != 5 else hexc("6a6870")
            rect(im, x, y, 2, 2, c)
        for x in range(2, 14, 3):
            px(im, x, 31, hexc("5a8a3a")); px(im, x + 1, 30, hexc("6fa046"))
        return finish(im, 0.1)
    if kind == "board":
        im = new(16, 20)
        rect(im, 7, 12, 2, 8, WD)
        rect(im, 0, 1, 16, 12, W_); rect(im, 1, 2, 14, 10, hexc("6a4428"))
        rect(im, 2, 3, 5, 6, hexc("f4ecd8")); rect(im, 9, 4, 5, 4, hexc("f4ecd8")); rect(im, 8, 9, 4, 2, hexc("f0d070"))
        px(im, 4, 3, hexc("c84a4a")); px(im, 11, 4, hexc("3a6aa0"))
        return finish(im, 0.1)
    if kind == "well":
        im = new(16, 20)
        ellipse(im, 8, 13, 8, 5, hexc("8a8690")); ellipse(im, 8, 12, 6, 3.4, hexc("15131a"))
        for x in range(1, 16, 3):
            px(im, x, 15, hexc("6a6670")); px(im, x + 1, 17, hexc("6a6670"))
        line(im, 2, 10, 14, 14, W_); line(im, 2, 14, 14, 10, W_)
        rect(im, 1, 2, 2, 11, WD); rect(im, 13, 2, 2, 11, WD); rect(im, 0, 1, 16, 2, hexc("7a4a2e"))
        return finish(im, 0.1)
    if kind == "anvil":
        im = new(16, 16)
        poly(im, [(1, 5), (15, 5), (14, 8), (11, 9), (5, 9), (2, 8)], hexc("4a4a54"))
        rect(im, 6, 9, 4, 4, hexc("3a3a44")); rect(im, 3, 13, 10, 3, hexc("5a3a26"))
        return finish(im)
    if kind == "forge":
        im = new(16, 24)
        rect(im, 0, 6, 16, 18, hexc("7a6a64"))
        for y in range(7, 24, 3):
            for x in range((y // 3 % 2) * 2, 16, 4):
                rect(im, x, y, 3, 2, hexc("8e7e76"))
        rect(im, 3, 12, 10, 8, hexc("2a1a14")); rect(im, 4, 15, 8, 5, hexc("f07a24")); rect(im, 6, 16, 4, 3, hexc("ffd070"))
        rect(im, 5, 0, 6, 6, hexc("5a4e4a"))
        return finish(im, 0.1)
    if kind == "rack":
        im = new(16, 20)
        rect(im, 1, 1, 2, 19, WD); rect(im, 13, 1, 2, 19, WD); rect(im, 1, 1, 14, 2, W_)
        poly(im, [(4, 4), (12, 4), (13, 10), (11, 16), (5, 16), (3, 10)], hexc("c8986a"))
        return finish(im)
    if kind == "trough":
        im = new(16, 16)
        poly(im, [(0, 6), (16, 6), (15, 14), (1, 14)], W_); rect(im, 1, 7, 14, 3, hexc("5a3a22"))
        rect(im, 2, 14, 2, 2, WD); rect(im, 12, 14, 2, 2, WD)
        return finish(im)
    if kind in ("wagon", "wagon2"):
        im = new(32, 28)
        cloth = hexc("efe4cc") if kind == "wagon" else hexc("d8a86a")
        rect(im, 1, 14, 30, 7, W_)
        ellipse(im, 16, 12, 15, 10, cloth); rect(im, 1, 12, 30, 3, cloth)
        for x in (8, 16, 24):
            line(im, x, 3, x, 14, dark(cloth, 0.15))
        rect(im, 1, 14, 30, 7, W_); rect(im, 1, 14, 30, 1, WL)
        for wx in (6, 25):
            ellipse(im, wx, 23, 4.5, 4.5, WD); ellipse(im, wx, 23, 2, 2, W_)
        return finish(im, 0.12)
    if kind == "lamp":
        im = new(16, 32)
        rect(im, 7, 8, 2, 23, hexc("2e2a30")); rect(im, 5, 30, 6, 2, hexc("2e2a30"))
        rect(im, 4, 2, 8, 7, hexc("2e2a30")); rect(im, 5, 3, 6, 5, hexc("ffd878")); rect(im, 7, 4, 2, 3, hexc("fff4c0"))
        rect(im, 3, 1, 10, 1, hexc("2e2a30"))
        return finish(im, 0.05, 0.1)
    if kind in ("sign", "barricade"):
        im = new(16, 16)
        rect(im, 7, 8, 2, 8, WD)
        if kind == "sign":
            rect(im, 1, 2, 14, 7, hexc("c89a62")); rect(im, 3, 4, 10, 1, hexc("8a6440")); rect(im, 3, 6, 7, 1, hexc("8a6440"))
        else:
            rect(im, 0, 3, 16, 6, hexc("d84a3a"))
            for x in (1, 6, 11):
                line(im, x, 8, x + 4, 3, hexc("f4ecd8"))
            rect(im, 1, 8, 2, 8, WD); rect(im, 13, 8, 2, 8, WD)
        return finish(im)
    if kind == "counter":
        im = new(16, 16)
        rect(im, 0, 1, 16, 15, hexc("7a5030")); rect(im, 0, 1, 16, 4, hexc("a47248"))
        rect(im, 0, 8, 16, 1, hexc("5e3a22"))
        return im
    if kind == "register":
        im = new(16, 16)
        rect(im, 3, 6, 10, 7, hexc("c8a040")); rect(im, 4, 7, 8, 2, hexc("2a3a2a")); px(im, 5, 7, hexc("7af07a"))
        for x in range(4, 12, 2):
            px(im, x, 10, hexc("f4ecd8"))
        return finish(im, 0.1)
    if kind == "shelf":
        im = new(16, 24)
        rect(im, 0, 0, 16, 24, hexc("6a4428")); rect(im, 1, 1, 14, 22, hexc("4a2e1a"))
        for y in (8, 15, 22):
            rect(im, 1, y, 14, 2, hexc("8a5a34"))
        return finish(im, 0.08)
    if kind in ("bed", "bed_foot"):
        im = new(16, 16)
        rect(im, 0, 0, 16, 16, hexc("7a4a30"))
        if kind == "bed":
            rect(im, 1, 0, 14, 2, hexc("5e3a22")); rect(im, 2, 3, 12, 6, hexc("f4f0e4")); rect(im, 1, 10, 14, 6, hexc("b04848"))
        else:
            rect(im, 1, 0, 14, 13, hexc("b04848")); rect(im, 1, 3, 14, 1, hexc("d87a6a")); rect(im, 1, 13, 14, 3, hexc("5e3a22"))
        return finish(im, 0.08)
    if kind == "bench":
        im = new(16, 18)
        rect(im, 0, 5, 16, 6, hexc("9a7048")); rect(im, 0, 5, 16, 1, hexc("b88a5a"))
        rect(im, 1, 11, 2, 7, WD); rect(im, 13, 11, 2, 7, WD)
        rect(im, 3, 1, 4, 5, hexc("e8e8f0")); rect(im, 4, 0, 2, 1, METAL_D)
        rect(im, 9, 3, 5, 3, hexc("c84a4a")); px(im, 11, 2, hexc("f0d070"))
        return finish(im)
    if kind == "desk":
        im = new(16, 16)
        rect(im, 0, 4, 16, 8, hexc("7a5030")); rect(im, 0, 4, 16, 2, hexc("a47248"))
        rect(im, 1, 12, 2, 4, WD); rect(im, 13, 12, 2, 4, WD)
        rect(im, 5, 2, 6, 4, hexc("f4ecd8")); line(im, 6, 3, 9, 3, hexc("8a8a9a"))
        return finish(im, 0.1)
    if kind == "stove":
        im = new(16, 16)
        rect(im, 0, 1, 16, 15, hexc("4e4a50")); rect(im, 0, 1, 16, 2, hexc("6e6a72"))
        rect(im, 3, 7, 10, 7, hexc("2a1a14")); rect(im, 4, 9, 8, 4, hexc("f08a30")); rect(im, 6, 10, 4, 2, hexc("ffe080"))
        ellipse(im, 4, 2, 2, 1, hexc("2a2a2e")); ellipse(im, 12, 2, 2, 1, hexc("2a2a2e"))
        return finish(im, 0.08)
    if kind == "rug":
        im = new(32, 20)
        rect(im, 0, 0, 32, 20, hexc("a04238")); rect(im, 2, 2, 28, 16, hexc("c87a48")); rect(im, 3, 3, 26, 14, hexc("a04238"))
        for x in range(6, 28, 6):
            ellipse(im, x, 10, 2, 2, hexc("e0b450"))
        return im
    if kind == "tent":
        im = new(32, 28)
        poly(im, [(1, 27), (16, 2), (31, 27)], hexc("b8a888"))
        poly(im, [(11, 27), (16, 14), (21, 27)], hexc("3a2a20"))
        rect(im, 4, 20, 5, 4, hexc("8a7a5a")); rect(im, 22, 17, 4, 4, hexc("9a7a8a"))
        line(im, 16, 0, 16, 3, WD)
        return finish(im, 0.15)
    if kind == "ladder":
        im = new(16, 16)
        rect(im, 3, 0, 2, 16, hexc("a07040")); rect(im, 11, 0, 2, 16, hexc("a07040"))
        for y in range(2, 16, 4):
            rect(im, 3, y, 10, 2, hexc("c08a50"))
        return finish(im, 0.1)
    if kind == "shopfront":
        im = new(32, 32)
        rect(im, 1, 4, 30, 28, hexc("6a5440")); rect(im, 0, 2, 32, 4, hexc("4a3a2e"))
        rect(im, 10, 14, 12, 18, hexc("1e1612")); rect(im, 3, 12, 6, 8, hexc("2a3640")); rect(im, 23, 12, 6, 8, hexc("2a3640"))
        rect(im, 8, 7, 16, 4, hexc("8a6a40")); ellipse(im, 16, 9, 2, 1.5, hexc("f0c060"))
        return finish(im, 0.1)
    raise KeyError(kind)

PROPS = ["pact_stone", "board", "well", "anvil", "forge", "rack", "trough", "wagon", "wagon2", "lamp", "sign", "barricade",
         "counter", "register", "shelf", "bed", "bed_foot", "bench", "desk", "stove", "rug", "tent", "ladder", "shopfront"]

# ------------------------------------------------------------------ buildings
# (map tiles x, y, w, h, wall, roof, door tile, name) must match world.gd

BUILDINGS = [
    ((7, 11, 10, 8), "9e4232", "605250", (12, 18), "Whitlock Barn", "barn"),
    ((5, 40, 7, 7), "bca37a", "6a5a42", (8, 46), "Ostby House", "plank"),
    ((70, 22, 8, 7), "73707a", "484852", (73, 28), "Strand Smithy", "stone"),
    ((80, 22, 8, 7), "bc949e", "7a426a", (83, 28), "Varga Tailoring", "plaster"),
    ((64, 45, 11, 8), "ad8452", "844c28", (69, 52), "The Lantern", "timber"),
    ((24, 27, 7, 6), "c8bca8", "4c5c7a", (27, 32), "Schoolhouse", "plank"),
    ((66, 8, 7, 6), "b2a484", "6a5242", (69, 13), "Reeve's House", "timber"),
]

def slug(name):
    return "".join(ch for ch in name.lower().replace(" ", "_") if ch.isalnum() or ch == "_")

def building(r, wall_hex, roof_hex, door, style):
    x0, y0, w, h = r
    W, H = w * 16, h * 16
    im = new(W + 4, H + 8)
    ox, oy = 2, 8
    wall, roof = hexc(wall_hex), hexc(roof_hex)
    rng = random.Random(x0 * 31 + y0)
    roof_h = int(H * 0.55)
    # walls
    rect(im, ox, oy + roof_h - 4, W, H - roof_h + 4, wall)
    if style in ("plank", "barn"):
        for y in range(oy + roof_h, oy + H, 4):
            rect(im, ox, y, W, 1, dark(wall, 0.18))
        if style == "barn":
            for x in range(ox, ox + W, 16):
                rect(im, x, oy + roof_h, 1, H - roof_h, light(wall, 0.2))
    elif style == "stone":
        for row, y in enumerate(range(oy + roof_h, oy + H, 4)):
            for x in range(ox - (row % 2) * 3, ox + W, 6):
                rect(im, max(x, ox), y, 5, 3, mix(wall, hexc("9a96a0"), rng.random() * 0.5))
    elif style == "timber":
        for x in range(ox, ox + W, 12):
            rect(im, x, oy + roof_h, 2, H - roof_h, hexc("5a3a24"))
        rect(im, ox, oy + roof_h + 10, W, 2, hexc("5a3a24"))
    else:  # plaster
        for _ in range(W):
            px(im, ox + rng.randrange(W), oy + roof_h + rng.randrange(H - roof_h), light(wall, 0.1))
    rect(im, ox, oy + H - 3, W, 3, hexc("6a645c"))  # stone footing
    # roof: shingle rows getting darker toward the eave
    for y in range(roof_h):
        t = y / max(roof_h - 1, 1)
        rc = mix(light(roof, 0.12), dark(roof, 0.12), t)
        rect(im, 0, oy + y, W + 4, 1, rc)
        if y % 4 == 3:
            rect(im, 0, oy + y, W + 4, 1, dark(roof, 0.3))
            off = 0 if (y // 4) % 2 else 4
            for x in range(off, W + 4, 8):
                px(im, x, oy + y - 1, dark(roof, 0.2)); px(im, x, oy + y - 2, dark(roof, 0.2))
    rect(im, 0, oy, W + 4, 3, dark(roof, 0.35)); rect(im, 0, oy + 1, W + 4, 1, light(roof, 0.25))   # ridge cap
    rect(im, 0, oy, 2, roof_h, dark(roof, 0.3)); rect(im, W + 2, oy, 2, roof_h, dark(roof, 0.3))      # barge boards
    rect(im, 0, oy + roof_h - 2, W + 4, 2, dark(roof, 0.45))                                           # eave
    rect(im, ox, oy + roof_h, W, 3, dark(wall, 0.4))
    # chimney
    cx = W - 14
    rect(im, cx, 0, 6, oy + 6, hexc("8a5a48")); rect(im, cx - 1, 0, 8, 2, hexc("6a443a"))
    # windows (both sides of the door)
    dx = (door[0] - x0) * 16 + ox
    wy = oy + roof_h + 6
    if wy + 9 < oy + H - 14:
        n_win = max(2, (W - 16) // 28)
        spots = [ox + 6 + round(i * (W - 24) / (n_win - 1)) for i in range(n_win)]
        for wx in spots:
            if wx + 11 > dx - 3 and wx < dx + 19:
                continue
            rect(im, wx - 1, wy - 1, 12, 10, hexc("3a2a22"))
            rect(im, wx, wy, 10, 8, hexc("f6d880")); rect(im, wx, wy, 10, 2, hexc("fff0b8"))
            rect(im, wx + 5, wy, 1, 8, hexc("3a2a22")); rect(im, wx, wy + 4, 10, 1, hexc("3a2a22"))
            rect(im, wx - 1, wy + 9, 12, 2, hexc("8a5a34"))
            for fx in range(wx, wx + 10, 3):
                px(im, fx, wy + 8, rng.choice([hexc("e85a5a"), hexc("f0d050"), hexc("e8a0d0")]))
    # door
    dy = (door[1] - y0) * 16 + oy
    rect(im, dx + 1, dy - 4, 14, 20, hexc("3a2a22"))
    rect(im, dx + 2, dy - 3, 12, 19, hexc("6a4026")); rect(im, dx + 7, dy - 3, 1, 19, hexc("4a2c18"))
    rect(im, dx + 2, dy - 3, 12, 1, hexc("8a5a34")); px(im, dx + 11, dy + 6, hexc("f0c860"))
    rect(im, dx - 1, dy + 15, 18, 1, hexc("8a8478"))
    rect(im, dx - 1, dy - 7, 18, 3, dark(roof, 0.1)); rect(im, dx - 1, dy - 7, 18, 1, light(roof, 0.2))   # little porch roof
    px(im, dx - 2, dy + 12, hexc("4a8a3c")); px(im, dx + 17, dy + 12, hexc("4a8a3c"))
    outline(im)
    return im
