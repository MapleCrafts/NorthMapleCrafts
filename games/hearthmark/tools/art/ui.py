"""Interface pieces: panels, slots and buttons.

These are drawn at 16-px-art scale and then saved already doubled (2x), so
the game can draw them 1:1 as 9-slice boxes and every pixel stays square.
Margins for 9-slicing are given in the spec (in screen pixels).
"""
from pal import *
from PIL import Image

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

def all_ui():
    return {
        "ui_panel": (x2(frame(24, 24)), "panel / dialog box frame", "48 x 48, 9-slice with 12 px margins"),
        "ui_panel_light": (x2(frame(24, 24, hexc("e8d8b8"), hexc("dccaa6"), True, 250)), "parchment panel", "48 x 48, 9-slice with 12 px margins"),
        "ui_slot": (x2(slot()), "hotbar / inventory slot", "48 x 48"),
        "ui_slot_selected": (x2(slot(True)), "selected slot", "48 x 48"),
        "ui_sign": (x2(sign()), "building name sign", "48 x 24, 9-slice with 8 px margins"),
        "ui_button": (x2(button("normal")), "button", "48 x 24, 9-slice with 6 px margins"),
        "ui_button_hover": (x2(button("hover")), "button (focused)", "48 x 24, 9-slice with 6 px margins"),
        "ui_button_pressed": (x2(button("pressed")), "button (pressed)", "48 x 24, 9-slice with 6 px margins"),
        "ui_button_disabled": (x2(button("disabled")), "button (greyed out)", "48 x 24, 9-slice with 6 px margins"),
    }
