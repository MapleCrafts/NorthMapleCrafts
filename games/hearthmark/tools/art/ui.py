"""Interface pieces: panels, slots and buttons.

These are drawn at 16-px-art scale and then saved already doubled (2x), so
the game can draw them 1:1 as 9-slice boxes and every pixel stays square.
Margins for 9-slicing are given in the spec (in screen pixels).
"""
from pal import *
from PIL import Image
import title

WOOD = [hexc(h) for h in ("1e1214", "3a2220", "5a3628", "7a4c32", "9a6640", "b88250", "d8a868")]
BRASS = [hexc(h) for h in ("3a2416", "6a4420", "9a6a2a", "c89a3a", "e8c05a", "f8e08a")]
FILL = hexc("221a1c")
FILL2 = hexc("2c2224")

def x2(im):
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)

def frame(w, h, fill=FILL, fill2=FILL2, rivets=True, alpha=235):
    """A dark wooden frame with a bevel and brass corner studs."""
    im = new(w, h)
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            if edge == 0:
                c = WOOD[0]
            elif edge == 1:
                c = WOOD[5] if (x < w // 2 and y < h // 2 and (x == 1 or y == 1)) or (x == 1 or y == 1) else WOOD[3]
                if x == w - 2 or y == h - 2:
                    c = WOOD[2]
            elif edge == 2:
                c = WOOD[4] if (x == 2 or y == 2) else WOOD[3]
                if x == w - 3 or y == h - 3:
                    c = WOOD[2]
            elif edge == 3:
                c = WOOD[1]
            else:
                c = fill if (x + y) % 2 or True else fill2
                c = (c[0], c[1], c[2], alpha)
                if edge == 4:
                    c = (fill2[0], fill2[1], fill2[2], alpha)
            put(im, x, y, c)
    # corner rounding
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        put(im, x, y, (0, 0, 0, 0))
    if rivets:
        for (x, y) in ((2, 2), (w - 4, 2), (2, h - 4), (w - 4, h - 4)):
            put(im, x, y, BRASS[5]); put(im, x + 1, y, BRASS[3]); put(im, x, y + 1, BRASS[3]); put(im, x + 1, y + 1, BRASS[1])
    return im

def slot(selected=False):
    im = new(24, 24)
    for y in range(24):
        for x in range(24):
            edge = min(x, y, 23 - x, 23 - y)
            c = (0, 0, 0, 0)
            if edge == 0:
                c = WOOD[1]
            elif edge == 1:
                c = WOOD[0] if (x == 1 or y == 1) else WOOD[3]
            else:
                c = hexc("3a2c28") if (x + y) % 2 else hexc("3e302a")
                if edge == 2 and (x == 2 or y == 2):
                    c = hexc("2a201e")
            put(im, x, y, c)
    if selected:
        for y in range(24):
            for x in range(24):
                edge = min(x, y, 23 - x, 23 - y)
                if edge == 0:
                    put(im, x, y, BRASS[1])
                elif edge == 1:
                    put(im, x, y, BRASS[5] if (x == 1 or y == 1) else BRASS[3])
        for (x, y) in ((0, 0), (23, 0), (0, 23), (23, 23)):
            put(im, x, y, BRASS[4])
    return im

def button(state):
    """state: normal, hover (focused), pressed, disabled."""
    w, h = 24, 12
    im = new(w, h)
    base = {"normal": WOOD[3], "hover": WOOD[4], "pressed": WOOD[2], "disabled": hexc("4a4044")}[state]
    hi = {"normal": WOOD[5], "hover": WOOD[6], "pressed": WOOD[3], "disabled": hexc("5a5054")}[state]
    lo = {"normal": WOOD[1], "hover": WOOD[2], "pressed": WOOD[1], "disabled": hexc("2a2428")}[state]
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            c = base
            if edge == 0:
                c = WOOD[0] if state != "hover" else BRASS[3]
            elif y == 1 or x == 1:
                c = hi if state != "pressed" else lo
            elif y == h - 2 or x == w - 2:
                c = lo if state != "pressed" else hi
            put(im, x, y, c)
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        put(im, x, y, (0, 0, 0, 0))
    return im

def sign():
    """A painted shop-sign plank: warm wood, a dark rim, iron nails in the corners."""
    w, h = 24, 12
    im = new(w, h)
    pl = [hexc(c) for c in ("2a1812", "4a2c1e", "6e4428", "8e5a32", "a8703e", "c08a4e", "d8a866")]
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            if edge == 0:
                c = pl[0]
            elif edge == 1:
                c = pl[5] if (y == 1 or x == 1) else pl[2]
            else:
                c = pl[4]
                if y == 5:
                    c = pl[3]           # the joint between the two boards
                elif y == 6:
                    c = pl[5]
                elif (x * 3 + y * 7) % 11 == 0:
                    c = pl[3]           # grain
            put(im, x, y, c)
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        put(im, x, y, (0, 0, 0, 0))
    for (x, y) in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
        put(im, x, y, hexc("4c4a5a"))
    return im

IRONU = [hexc(h) for h in ("14121c", "201e2a", "2e2c3a", "403e4e", "585668", "767488", "9a98aa")]
BR = [hexc(h) for h in ("3a2214", "6a4020", "9a6628", "c89238", "e6b850", "f6d880", "fff0c0")]

def grit_lantern():
    """The grit lantern's body, 20 x 32. The glass is left see-through: the HUD
    draws the glow and flame first and this over the top."""
    im = new(20, 32)
    # handle ring
    for (x, y) in ((8, 0), (9, 0), (10, 0), (11, 0), (7, 1), (12, 1), (7, 2), (12, 2), (8, 3), (11, 3)):
        put(im, x, y, BR[4] if x < 10 else BR[2])
    # cap: a little dome with a vent band
    for x in range(6, 14):
        put(im, x, 4, IRONU[5] if x < 10 else IRONU[3])
    for x in range(4, 16):
        put(im, x, 5, IRONU[4] if x < 10 else IRONU[2])
        put(im, x, 6, BR[4] if x < 10 else BR[2])
    for x in range(3, 17):
        put(im, x, 7, IRONU[3] if x < 10 else IRONU[1])
    # glass chamber frame: corner posts and a middle cross-wire
    for y in range(8, 25):
        put(im, 3, y, IRONU[5]); put(im, 4, y, IRONU[3])
        put(im, 15, y, IRONU[2]); put(im, 16, y, IRONU[1])
    # glass glints (semi-transparent)
    for y in range(9, 23):
        if y < 15:
            put(im, 6, y, (255, 255, 255, 60))
        if 12 < y < 18:
            put(im, 13, y, (255, 255, 255, 40))
    # base: brass band and the fuel well
    for x in range(3, 17):
        put(im, x, 25, IRONU[4] if x < 10 else IRONU[2])
        put(im, x, 26, BR[5] if x < 10 else BR[3])
        put(im, x, 27, BR[3] if x < 10 else BR[1])
    for x in range(4, 16):
        put(im, x, 28, IRONU[3] if x < 10 else IRONU[1])
        put(im, x, 29, IRONU[2])
    for x in range(5, 15):
        put(im, x, 30, IRONU[1])
    # burner cup inside the glass
    for x in range(8, 12):
        put(im, x, 24, BR[3] if x < 10 else BR[2])
        put(im, x, 23, BR[2])
    return selout(im)

# ---- the grit gauge: a brass lantern on top of a glass oil tube. The HUD draws
# the flame behind the lantern glass and the oil level inside the tube, then this
# frame over both. Layout (pixels): lantern glass x 8-17 y 8-21; tube inside
# x 10-15 y 30-75 (GAUGE_TUBE in hud.gd); foot y 78-87.
def grit_gauge():
    W_, H_ = 26, 88
    im = new(W_, H_)
    L = lambda x, lo, hi, mid=13: hi if x < mid else lo     # lit on the left
    # handle ring
    for (x, y) in ((11, 0), (12, 0), (13, 0), (14, 0), (10, 1), (15, 1), (10, 2), (15, 2), (11, 3), (14, 3)):
        put(im, x, y, BR[4] if x < 13 else BR[2])
    # cap: stepped dome, vent band of little holes
    for x in range(10, 16):
        put(im, x, 4, BR[5] if x < 13 else BR[3])
    for x in range(8, 18):
        put(im, x, 5, BR[4] if x < 13 else BR[2])
    for x in range(6, 20):
        c = IRONU[4] if x < 13 else IRONU[2]
        if x % 2 == 1 and 8 <= x <= 17:
            c = IRONU[0]
        put(im, x, 6, c)
    for x in range(5, 21):
        put(im, x, 7, BR[3] if x < 13 else BR[1])
    # glass chamber: posts, a top and bottom rail, slightly bowed glass glints
    for y in range(8, 22):
        put(im, 5, y, IRONU[5]); put(im, 6, y, IRONU[3]); put(im, 7, y, IRONU[1])
        put(im, 18, y, IRONU[3]); put(im, 19, y, IRONU[2]); put(im, 20, y, IRONU[1])
    for y in range(9, 16):
        put(im, 9, y, (255, 255, 255, 70))
    for y in range(11, 14):
        put(im, 16, y, (255, 255, 255, 45))
    # a thin guard wire across the glass
    for x in range(8, 18):
        put(im, x, 15, (40, 36, 52, 150))
    # burner and base
    for x in range(11, 15):
        put(im, x, 20, BR[3] if x < 13 else BR[2])
        put(im, x, 21, BR[2])
    for x in range(5, 21):
        put(im, x, 22, BR[5] if x < 13 else BR[3])
        put(im, x, 23, BR[3] if x < 13 else BR[1])
    for x in range(7, 19):
        put(im, x, 24, IRONU[3] if x < 13 else IRONU[1])
    # neck into the tube (a little valve wheel on the side)
    for y in range(25, 29):
        for x in range(10, 16):
            put(im, x, y, BR[4] if x < 12 else BR[3] if x < 14 else BR[1])
    for (x, y) in ((17, 25), (18, 26), (17, 27), (16, 26)):
        put(im, x, y, IRONU[4])
    put(im, 17, 26, BR[3])
    # the tube: brass rails either side of the glass, clamps every 11 rows
    top, bot = 29, 76
    for y in range(top, bot + 1):
        put(im, 7, y, IRONU[3]); put(im, 8, y, IRONU[5]); put(im, 9, y, IRONU[2])
        put(im, 16, y, IRONU[3]); put(im, 17, y, IRONU[2]); put(im, 18, y, IRONU[1])
    for x in range(7, 19):
        put(im, x, top, BR[5] if x < 13 else BR[3])
    for cy in (41, 53, 65):
        for x in list(range(6, 10)) + list(range(16, 20)):
            put(im, x, cy, BR[5] if x < 13 else BR[3])
            put(im, x, cy + 1, BR[2] if x < 13 else BR[1])
        put(im, 6, cy, BR[6]); put(im, 19, cy + 1, BR[0])
    # tick marks on the right rail: quarter, half, three quarters
    for ty in (41, 53, 65):
        pass
    for ty in (35, 47, 58, 70):
        put(im, 19, ty, BR[4]); put(im, 20, ty, BR[2])
    # glass glint down the left of the tube (drawn over the oil too)
    for y in range(top + 2, bot - 1):
        put(im, 10, y, (255, 255, 255, 55))
    # foot: a stepped brass base with rivets
    for x in range(5, 21):
        put(im, x, 77, BR[5] if x < 13 else BR[3])
        put(im, x, 78, BR[3] if x < 13 else BR[2])
    for x in range(3, 23):
        put(im, x, 79, IRONU[4] if x < 13 else IRONU[2])
        put(im, x, 80, IRONU[3] if x < 13 else IRONU[1])
        put(im, x, 81, IRONU[2] if x < 13 else IRONU[1])
    for x in (5, 9, 16, 20):
        put(im, x, 80, BR[4])
    for x in range(2, 24):
        put(im, x, 82, IRONU[1])
    return selout(im)

def grit_flames():
    """6 sizes (rows, smallest first) x 4 flicker frames (columns), each 12 x 16.
    The flame's base sits on the bottom row, centred between columns 5 and 6."""
    F = [hexc(h) for h in ("8a1e10", "d24a14", "f27a20", "fab040", "fcd870", "fff2b8", "ffffff")]
    rows = []
    for size in range(6):
        h = 4.5 + size * 2.0
        w = 2.0 + size * 0.55
        row = []
        for fr in range(4):
            im = new(12, 16)
            sway = (0, 1, 0, -1)[fr] * (0.4 + size * 0.15)
            hh = h + (0, 0.8, 0, -0.8)[(fr + 1) % 4]
            for y in range(16):
                t = (15.5 - y) / hh
                if t > 1 or t < 0:
                    continue
                half = w * (1 - t) ** 0.85 * min(1.0, 0.45 + t * 3.0)
                cx = 6.0 + sway * t * t
                for x in range(12):
                    d = abs(x + 0.5 - cx) / max(half, 0.35)
                    if d > 1.0:
                        continue
                    k = max(d, t * 0.9)
                    c = F[6] if k < 0.3 else F[5] if k < 0.5 else F[4] if k < 0.68 else F[3] if k < 0.84 else F[2]
                    if d > 0.8 and t > 0.5:
                        c = F[1]
                    put(im, x, y, c)
            put(im, 5, 15, hexc("7a9ae0")); put(im, 6, 15, hexc("5a7ad0"))
            row.append(im)
        rows.append(row)
    return grid(rows)

def all_ui():
    import portraits
    return {**portraits.all_portraits(), **{
        "ui_panel": (x2(frame(24, 24)), "panel / dialog box frame", "48 x 48, 9-slice with 12 px margins"),
        "ui_panel_light": (x2(frame(24, 24, hexc("e8d8b8"), hexc("dccaa6"), True, 250)), "parchment panel", "48 x 48, 9-slice with 12 px margins"),
        "ui_slot": (x2(slot()), "hotbar / inventory slot", "48 x 48"),
        "ui_slot_selected": (x2(slot(True)), "selected slot", "48 x 48"),
        "ui_grit_lantern": (grit_lantern(), "grit lantern body (HUD)", "20 x 32, drawn 3x, glass see-through"),
        "ui_title_bg": (title.title_bg(), "title screen backdrop: the town at dusk", "320 x 180, drawn 4x to fill the screen"),
        "ui_logo": (title.logo(), "Hearthmark logo", "drawn 3x at the top of the title screen"),
        "ui_grit_gauge": (grit_gauge(), "grit gauge frame (HUD)", "26 x 88, drawn 3x; lantern glass and oil tube see-through"),
        "ui_grit_flame": (grit_flames(), "grit lantern flame", "6 sizes (rows) x 4 flicker frames, 12 x 16 each"),
        "ui_sign": (x2(sign()), "building name sign", "48 x 24, 9-slice with 8 px margins"),
        "ui_button": (x2(button("normal")), "button", "48 x 24, 9-slice with 6 px margins"),
        "ui_button_hover": (x2(button("hover")), "button (focused)", "48 x 24, 9-slice with 6 px margins"),
        "ui_button_pressed": (x2(button("pressed")), "button (pressed)", "48 x 24, 9-slice with 6 px margins"),
        "ui_button_disabled": (x2(button("disabled")), "button (greyed out)", "48 x 24, 9-slice with 6 px margins"),
    }}
