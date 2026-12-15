"""Item icons (16 x 16), furniture, stations, props and buildings."""
from pix import *
import random

W_ = hexc("8a5a34"); WD = hexc("5e3a22"); WL = hexc("b07a48")
METAL = hexc("a8acb4"); METAL_D = hexc("6e7280")

def finish(im, hi=0.2, lo=0.25):
    shade(im, hi=hi, lo=lo)
    outline(im)
    return im

# ------------------------------------------------------------------ icon families

def tool_icon(kind):
    im = new(16, 16)
    if kind == "sword":
        line(im, 4, 12, 13, 3, hexc("dfe4ee")); line(im, 5, 12, 13, 4, hexc("aab0c0"))
        line(im, 2, 9, 6, 13, hexc("c89a40")); line(im, 1, 14, 3, 12, hexc("6a4428")); px(im, 1, 15, hexc("c89a40"))
        return finish(im, 0.1, 0.1)
    line(im, 3, 14, 11, 6, WL); line(im, 4, 14, 12, 6, W_)
    if kind == "hoe":
        rect(im, 9, 2, 6, 3, METAL); rect(im, 13, 5, 2, 2, METAL_D)
    elif kind == "pickaxe":
        line(im, 6, 3, 14, 7, METAL); line(im, 7, 2, 14, 6, METAL); px(im, 5, 4, METAL_D); px(im, 14, 8, METAL_D)
    elif kind == "can":
        im = new(16, 16)
        rect(im, 3, 6, 8, 8, hexc("7a9cb0")); rect(im, 3, 6, 8, 2, hexc("a0c0d0"))
        line(im, 11, 9, 14, 5, hexc("7a9cb0")); rect(im, 5, 3, 4, 1, hexc("5a7a8e")); px(im, 4, 4, hexc("5a7a8e")); px(im, 9, 4, hexc("5a7a8e"))
    return finish(im)

def seed_icon(col):
    im = new(16, 16)
    rect(im, 3, 2, 10, 13, hexc("d8b27a")); rect(im, 3, 2, 10, 3, hexc("b08a58"))
    rect(im, 4, 3, 8, 1, hexc("8a6a40"))
    ellipse(im, 8, 10, 3, 3, col); px(im, 7, 9, light(col, 0.4))
    return finish(im, 0.1)

def bundle_icon(col, stalk):
    im = new(16, 16)
    for x in (5, 8, 11):
        line(im, x, 14, 8, 6, stalk)
        rect(im, x - 1, 1, 3, 6, col); px(im, x, 0, light(col, 0.3))
    rect(im, 6, 9, 5, 2, hexc("b04030"))
    return finish(im)

def blob_icon(col, n=1, r=5):
    im = new(16, 16)
    pts = [(8, 9)] if n == 1 else [(5, 10), (11, 10), (8, 5)]
    for (x, y) in pts:
        ellipse(im, x, y, r, r - 0.6, col)
        px(im, x - 2, y - 2, light(col, 0.45))
    return finish(im)

def lump_icon(col, fleck):
    im = new(16, 16)
    poly(im, [(2, 12), (4, 5), (9, 2), (14, 6), (13, 13)], col)
    for (x, y) in [(6, 8), (10, 6), (9, 11)]:
        px(im, x, y, fleck); px(im, x + 1, y, fleck)
    return finish(im)

def bar_icon(col):
    im = new(16, 16)
    poly(im, [(2, 12), (4, 7), (14, 7), (14, 12)], col)
    poly(im, [(4, 7), (6, 5), (14, 5), (14, 7)], light(col, 0.35))
    return finish(im, 0.1)

def bottle_icon(col):
    im = new(16, 16)
    rect(im, 4, 5, 8, 10, col); rect(im, 6, 2, 4, 3, col); rect(im, 6, 1, 4, 1, hexc("8a6a40"))
    rect(im, 5, 8, 6, 3, hexc("5a86b8"))
    return finish(im)

def bowl_icon(col):
    im = new(16, 16)
    ellipse(im, 8, 7, 6, 2.5, col)
    poly(im, [(1, 7), (15, 7), (12, 13), (4, 13)], hexc("b88a5a"))
    rect(im, 5, 13, 6, 1, hexc("8a6040"))
    px(im, 6, 6, light(col, 0.4)); px(im, 10, 7, dark(col, 0.2))
    return finish(im)

def loaf_icon(col):
    im = new(16, 16)
    ellipse(im, 8, 9, 7, 4.5, col)
    for x in (5, 8, 11):
        line(im, x, 7, x + 1, 9, light(col, 0.35))
    return finish(im)

def wedge_icon(col):
    im = new(16, 16)
    poly(im, [(2, 13), (14, 13), (14, 6), (2, 10)], col)
    poly(im, [(2, 10), (14, 6), (11, 4)], light(col, 0.25))
    for (x, y) in [(6, 11), (10, 10), (12, 12)]:
        px(im, x, y, dark(col, 0.3))
    return finish(im)

def wheel_icon(col):
    im = new(16, 16)
    ellipse(im, 8, 10, 7, 4, dark(col, 0.15)); ellipse(im, 8, 7, 7, 4, col)
    rect(im, 1, 7, 14, 3, dark(col, 0.15))
    ellipse(im, 8, 7, 7, 4, col)
    return finish(im)

def pie_icon(col, crust=hexc("d8a868")):
    im = new(16, 16)
    poly(im, [(1, 9), (15, 9), (13, 13), (3, 13)], hexc("c0c0cc"))
    ellipse(im, 8, 8, 7, 3.5, crust)
    for x in (4, 8, 12):
        px(im, x, 8, col); px(im, x - 1, 7, dark(crust, 0.2))
    return finish(im)

def cake_icon(col):
    im = new(16, 16)
    rect(im, 3, 7, 10, 7, col); rect(im, 3, 7, 10, 2, hexc("fff4d8"))
    rect(im, 3, 10, 10, 1, hexc("fff4d8"))
    px(im, 8, 5, hexc("d83a3a")); px(im, 8, 6, hexc("4a8a3c"))
    return finish(im)

def sack_icon(col):
    im = new(16, 16)
    poly(im, [(3, 14), (2, 8), (5, 4), (11, 4), (14, 8), (13, 14)], col)
    rect(im, 6, 2, 4, 2, col); rect(im, 5, 4, 6, 1, hexc("8a6a40"))
    return finish(im)

def block_icon(col):
    im = new(16, 16)
    poly(im, [(2, 12), (2, 7), (6, 4), (14, 4), (14, 9), (10, 12)], col)
    poly(im, [(2, 7), (6, 4), (14, 4), (10, 7)], light(col, 0.3))
    rect(im, 1, 12, 14, 2, hexc("dcdcdc"))
    return finish(im, 0.1)

def bolt_icon(col):
    im = new(16, 16)
    rect(im, 2, 5, 12, 8, col)
    for y in (7, 10):
        rect(im, 2, y, 12, 1, dark(col, 0.2))
    ellipse(im, 3, 9, 2, 4, light(col, 0.2))
    return finish(im)

def shirt_icon(col, long=False, coat=False):
    im = new(16, 16)
    poly(im, [(4, 3), (6, 2), (10, 2), (12, 3), (15, 7), (13, 9), (12, 7), (12, 14), (4, 14), (4, 7), (3, 9), (1, 7)], col)
    if coat:
        line(im, 8, 3, 8, 14, dark(col, 0.35))
        px(im, 9, 6, hexc("e0c060")); px(im, 9, 9, hexc("e0c060")); px(im, 9, 12, hexc("e0c060"))
    rect(im, 7, 2, 2, 2, dark(col, 0.3))
    return finish(im)

def dress_icon(col):
    im = new(16, 16)
    poly(im, [(5, 2), (11, 2), (10, 7), (14, 15), (2, 15), (6, 7)], col)
    rect(im, 5, 7, 6, 1, hexc("e0c060"))
    return finish(im)

def hat_icon(col):
    im = new(16, 16)
    ellipse(im, 8, 11, 7, 2.5, dark(col, 0.1)); rect(im, 4, 5, 8, 6, col); rect(im, 4, 9, 8, 1, hexc("b04030"))
    return finish(im)

def boots_icon(col):
    im = new(16, 16)
    rect(im, 3, 3, 4, 9, col); rect(im, 3, 11, 6, 3, col)
    rect(im, 9, 4, 4, 8, dark(col, 0.1)); rect(im, 9, 11, 6, 3, dark(col, 0.1))
    return finish(im)

def gloves_icon(col):
    im = new(16, 16)
    rect(im, 3, 6, 6, 7, col)
    for i in range(4):
        rect(im, 3 + i * 1 + (i > 1), 2 + (i % 2), 1, 4, col)
    rect(im, 9, 8, 2, 3, col)
    rect(im, 3, 13, 6, 2, dark(col, 0.2))
    return finish(im)

def hide_icon(col):
    im = new(16, 16)
    poly(im, [(3, 2), (8, 4), (13, 2), (14, 8), (13, 14), (8, 12), (3, 14), (2, 8)], col)
    return finish(im)

def roll_icon(col):
    im = new(16, 16)
    rect(im, 2, 5, 12, 7, col); ellipse(im, 13, 8.5, 2, 3.5, dark(col, 0.2)); ellipse(im, 13, 8.5, 1, 1.5, dark(col, 0.4))
    return finish(im)

def needles_icon():
    im = new(16, 16)
    for x in (5, 8, 11):
        line(im, x, 2, x, 13, METAL)
        px(im, x, 3, (0, 0, 0, 0))
    rect(im, 3, 9, 10, 2, hexc("c84a4a"))
    return finish(im, 0.1, 0.1)

def horseshoe_icon():
    im = new(16, 16)
    ellipse(im, 8, 8, 6, 6, METAL); ellipse(im, 8, 8, 3, 3, (0, 0, 0, 0))
    rect(im, 5, 9, 6, 6, (0, 0, 0, 0))
    for (x, y) in [(3, 7), (13, 7), (4, 4), (12, 4)]:
        px(im, x, y, METAL_D)
    return finish(im)

def pot_icon():
    im = new(16, 16)
    ellipse(im, 8, 10, 6, 4, hexc("4a4a54")); rect(im, 2, 6, 12, 4, hexc("4a4a54"))
    ellipse(im, 8, 6, 6, 1.5, hexc("6a6a76"))
    rect(im, 0, 7, 2, 1, hexc("4a4a54")); rect(im, 14, 7, 2, 1, hexc("4a4a54"))
    return finish(im)

def knife_icon():
    im = new(16, 16)
    poly(im, [(3, 12), (12, 3), (13, 4), (6, 12)], hexc("d8dce6"))
    line(im, 2, 13, 4, 11, hexc("6a4428")); line(im, 1, 14, 3, 12, hexc("6a4428"))
    return finish(im, 0.1, 0.1)

def lantern_icon():
    im = new(16, 16)
    rect(im, 4, 4, 8, 10, METAL_D); rect(im, 5, 5, 6, 8, hexc("ffd878")); rect(im, 7, 7, 2, 4, hexc("fff4c0"))
    rect(im, 6, 1, 4, 1, METAL_D); px(im, 5, 2, METAL_D); px(im, 10, 2, METAL_D); rect(im, 4, 14, 8, 1, METAL_D)
    return finish(im, 0.05, 0.1)

def vial_icon(col):
    im = new(16, 16)
    ellipse(im, 8, 10, 4.5, 4.5, hexc("d8e8f0")); ellipse(im, 8, 11, 3.5, 3, col)
    rect(im, 7, 2, 2, 5, hexc("d8e8f0")); rect(im, 6, 1, 4, 2, hexc("8a6a40"))
    return finish(im, 0.1)

def coin_icon(col):
    im = new(16, 16)
    ellipse(im, 8, 8, 6, 6, col); ellipse(im, 8, 8, 3.5, 3.5, dark(col, 0.2)); ellipse(im, 8, 8, 2, 2, col)
    return finish(im)

def wool_icon(col):
    im = new(16, 16)
    for (x, y) in [(5, 10), (11, 10), (8, 6), (8, 11)]:
        ellipse(im, x, y, 3.5, 3.2, col)
    return finish(im, 0.12, 0.2)

def split_wedge_icon():
    im = new(16, 16)
    poly(im, [(3, 3), (13, 3), (9, 14), (7, 14)], METAL)
    rect(im, 3, 3, 10, 2, light(METAL, 0.3)); line(im, 8, 5, 8, 12, METAL_D)
    return finish(im, 0.1)

def flare_icon():
    im = new(16, 16)
    rect(im, 6, 6, 4, 9, hexc("8a5a34")); rect(im, 5, 6, 6, 1, METAL_D)
    ellipse(im, 8, 4, 3.5, 3.5, hexc("ffb040")); ellipse(im, 8, 4, 1.8, 2, hexc("fff0a0"))
    return finish(im, 0.05, 0.1)

def ribbon_icon():
    im = new(16, 16)
    red = hexc("c8443c")
    poly(im, [(8, 6), (2, 3), (2, 9)], red); poly(im, [(8, 6), (14, 3), (14, 9)], red)
    line(im, 8, 7, 5, 14, red); line(im, 8, 7, 11, 14, red); line(im, 8, 7, 6, 14, red); line(im, 8, 7, 10, 14, red)
    ellipse(im, 8, 6, 1.6, 1.6, hexc("f0c850"))
    return finish(im, 0.15, 0.2)

def ring_icon():
    im = new(16, 16)
    gold = hexc("e8c050")
    ellipse(im, 8, 10, 5, 4.5, gold); ellipse(im, 8, 10, 3, 2.6, (0, 0, 0, 0))
    ellipse(im, 8, 4, 2.4, 2.4, hexc("a8e0f0")); px(im, 7, 3, hexc("ffffff"))
    return finish(im, 0.2, 0.2)

def icon_for(iid, kind, col):
    c = col
    table = {
        "hoe": lambda: tool_icon("hoe"), "can": lambda: tool_icon("can"), "pickaxe": lambda: tool_icon("pickaxe"), "sword": lambda: tool_icon("sword"),
        "wheat": lambda: bundle_icon(hexc("e0c060"), hexc("b09040")), "corn": lambda: bundle_icon(hexc("f0d040"), hexc("6fa046")),
        "cotton": lambda: wool_icon(hexc("f8f6f0")), "wool": lambda: wool_icon(hexc("efe8d8")),
        "potato": lambda: blob_icon(hexc("b98a58"), 3, 3.5), "pumpkin": lambda: blob_icon(hexc("e88a2a"), 1, 6.5),
        "milk": lambda: bottle_icon(hexc("f4f4f0")), "rawhide": lambda: hide_icon(hexc("b88a60")), "leather": lambda: roll_icon(hexc("8a5a34")),
        "shirt": lambda: shirt_icon(c), "coat": lambda: shirt_icon(c, coat=True), "tailored_coat": lambda: shirt_icon(c, coat=True),
        "fine_dress": lambda: dress_icon(c), "hat": lambda: hat_icon(c), "boots": lambda: boots_icon(c), "gloves": lambda: gloves_icon(c),
        "bread": lambda: loaf_icon(hexc("c88a48")), "cornbread": lambda: loaf_icon(hexc("e8b848")),
        "porridge": lambda: bowl_icon(hexc("e8dcc0")), "stew": lambda: bowl_icon(hexc("a85a30")), "pumpkin_soup": lambda: bowl_icon(hexc("e88a2a")),
        "cheese": lambda: wedge_icon(hexc("f0c850")), "aged_cheese": lambda: wheel_icon(hexc("d8a838")),
        "potato_pie": lambda: pie_icon(hexc("b98a58")), "butter_cake": lambda: cake_icon(hexc("f0d898")),
        "iron_ore": lambda: lump_icon(hexc("8e7a70"), hexc("d48a5a")), "coal": lambda: lump_icon(hexc("3a3640"), hexc("1a181e")),
        "iron_bar": lambda: bar_icon(hexc("9aa0aa")), "steel_bar": lambda: bar_icon(hexc("c8d0dc")),
        "needles": needles_icon, "horseshoes": horseshoe_icon, "cookpot": pot_icon, "steel_knife": knife_icon, "steel_lantern": lantern_icon,
        "flour": lambda: sack_icon(hexc("efe6d4")), "butter": lambda: block_icon(hexc("f6dc78")),
        "cloth": lambda: bolt_icon(hexc("e8e0cc")), "wool_cloth": lambda: bolt_icon(hexc("a8786a")),
        "hollow_dust": lambda: vial_icon(hexc("6ab0a8")), "wedge": split_wedge_icon, "flare": flare_icon, "old_coin": lambda: coin_icon(hexc("e0b440")),
        "ribbon": ribbon_icon, "pact_ring": ring_icon,
    }
    if iid in table:
        return table[iid]()
    if kind == "seed":
        return seed_icon(c)
    return None   # furniture and stations use their placed sprite, shrunk

# ------------------------------------------------------------------ furniture and stations (16 wide; 16-32 tall, bottom aligned)

def chair(col):
    im = new(16, 24)
    rect(im, 4, 4, 8, 10, col); rect(im, 5, 5, 6, 1, light(col, 0.3))
    rect(im, 3, 13, 10, 3, dark(col, 0.1)); rect(im, 4, 16, 2, 7, WD); rect(im, 10, 16, 2, 7, WD)
    return finish(im)

def table(col):
    im = new(16, 20)
    rect(im, 0, 4, 16, 7, col); rect(im, 0, 4, 16, 2, light(col, 0.25))
    rect(im, 1, 11, 2, 8, dark(col, 0.3)); rect(im, 13, 11, 2, 8, dark(col, 0.3))
    return finish(im)

def plant(col, box=False):
    im = new(16, 24)
    if box:
        rect(im, 1, 16, 14, 7, hexc("9a6038"))
        for x in (3, 7, 11):
            ellipse(im, x + 1, 13, 3, 3, hexc("4a8a3c")); px(im, x + 1, 11, col); px(im, x, 12, col); px(im, x + 2, 12, col)
    else:
        poly(im, [(4, 16), (12, 16), (11, 23), (5, 23)], hexc("b86a40"))
        for (x, y, r) in [(8, 9, 5), (5, 12, 3.5), (11, 12, 3.5), (8, 5, 3)]:
            ellipse(im, x, y, r, r - 0.5, hexc("4a8a3c"))
    return finish(im)

def bookshelf(col):
    im = new(16, 32)
    rect(im, 0, 2, 16, 30, col)
    rng = random.Random(4)
    for row in range(3):
        y = 4 + row * 9
        rect(im, 2, y, 12, 7, dark(col, 0.5))
        x = 2
        while x < 14:
            w = rng.choice([1, 2])
            bc = rng.choice([hexc("b04030"), hexc("3a6aa0"), hexc("4a8a3c"), hexc("d8a838"), hexc("7a4a8a")])
            rect(im, x, y + rng.randrange(0, 2), w, 7, bc)
            x += w + (1 if rng.random() < 0.2 else 0)
    return finish(im, 0.15)

def rug(col):
    im = new(16, 16)
    rect(im, 0, 2, 16, 12, col)
    rect(im, 2, 4, 12, 8, light(col, 0.25)); rect(im, 3, 5, 10, 6, col)
    px(im, 8, 8, hexc("f0d070"))
    return im

def painting(col):
    im = new(16, 16)
    rect(im, 1, 2, 14, 11, hexc("c89a40")); rect(im, 2, 3, 12, 9, hexc("9cc4e0"))
    poly(im, [(2, 12), (6, 7), (10, 10), (14, 6), (14, 12)], hexc("5a9040"))
    px(im, 11, 4, hexc("fff0a0"))
    return finish(im, 0.1)

def lamp(col):
    im = new(16, 32)
    rect(im, 7, 10, 2, 20, hexc("4a3a30")); rect(im, 4, 29, 8, 2, hexc("4a3a30"))
    poly(im, [(3, 11), (13, 11), (11, 3), (5, 3)], col)
    rect(im, 6, 11, 4, 1, hexc("fff0b0"))
    return finish(im)

def station(kind, col):
    im = new(16, 24)
    if kind == "mill":
        rect(im, 2, 12, 12, 11, hexc("8a6a4a"))
        ellipse(im, 8, 10, 6, 3, hexc("b8b2a8")); ellipse(im, 8, 8, 6, 3, hexc("cfc8bc"))
        px(im, 8, 8, hexc("6a6460")); line(im, 8, 8, 13, 4, WD)
    elif kind == "loom":
        rect(im, 1, 4, 2, 19, W_); rect(im, 13, 4, 2, 19, W_)
        rect(im, 1, 4, 14, 2, WL); rect(im, 1, 16, 14, 2, WL)
        for x in range(4, 13, 2):
            line(im, x, 6, x, 15, hexc("f0ead8"))
        rect(im, 3, 11, 10, 4, hexc("c06a6a"))
    elif kind == "churn":
        poly(im, [(4, 22), (5, 8), (11, 8), (12, 22)], hexc("c8985a"))
        for y in (11, 18):
            rect(im, 4, y, 8, 1, hexc("6a6a70"))
        rect(im, 7, 1, 2, 8, WD); rect(im, 4, 7, 8, 2, hexc("a87a48"))
    elif kind == "cellar":
        rect(im, 1, 10, 14, 13, hexc("6a5a4a"))
        rect(im, 3, 12, 10, 11, hexc("2a2220"))
        for y in (14, 18):
            ellipse(im, 6, y, 2, 1.5, hexc("d8a838")); ellipse(im, 10, y, 2, 1.5, hexc("d8a838"))
        poly(im, [(0, 10), (8, 4), (16, 10)], hexc("7a6a5a"))
    elif kind in ("oven", "smelter"):
        body = hexc("b06a4a") if kind == "oven" else hexc("5a5a64")
        rect(im, 1, 8, 14, 15, body)
        ellipse(im, 8, 9, 7, 5, body)
        ellipse(im, 8, 15, 4, 3.5, hexc("2a1a16")); ellipse(im, 8, 16, 3, 2, hexc("ff9a30")); px(im, 8, 16, hexc("ffe080"))
        if kind == "smelter":
            rect(im, 10, 0, 3, 8, hexc("4a4a54"))
        for x in range(2, 14, 3):
            px(im, x, 10, dark(body, 0.2))
    return finish(im)

def chest(col):
    im = new(16, 16)
    rect(im, 1, 5, 14, 10, W_); rect(im, 1, 5, 14, 3, WL)
    rect(im, 1, 8, 14, 1, WD); rect(im, 3, 5, 1, 10, WD); rect(im, 12, 5, 1, 10, WD)
    rect(im, 7, 7, 2, 3, hexc("e0b440"))
    return finish(im, 0.15, 0.2)

def furniture_for(fid, col):
    return {"chest": lambda: chest(col),"chair": lambda: chair(col), "table": lambda: table(col), "plant": lambda: plant(col), "flowerbox": lambda: plant(col, True),
            "bookshelf": lambda: bookshelf(col), "rug": lambda: rug(col), "painting": lambda: painting(col), "lamp": lambda: lamp(col)}.get(fid, lambda: station(fid, col))()

def shrink_to_icon(im):
    """Fits a bigger sprite into a 16 x 16 icon."""
    k = min(16 / im.width, 16 / im.height)
    if k >= 1:
        out = new(16, 16)
        out.paste(im, ((16 - im.width) // 2, (16 - im.height) // 2), im)
        return out
    s = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.NEAREST)
    out = new(16, 16)
    out.paste(s, ((16 - s.width) // 2, (16 - s.height) // 2), s)
    return out
