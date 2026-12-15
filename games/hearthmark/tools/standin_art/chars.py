"""Characters: 16 x 24 pixel frames, sheet of 4 columns x 4 rows.

Rows: facing down, left, right, up. Columns: stand, step A, stand, step B.
Feet touch the bottom row of each frame.
"""
from pix import *

# ---- body templates (24 rows, 16 wide). Keys:
# h hair, s skin, e eye, m blush, c shirt, C shirt shadow, a apron, p pants, b boots, k hands(skin)
DOWN = [
    "................",
    "................",
    "................",
    "................",
    "......hhhh......",
    ".....hhhhhh.....",
    "....hhhhhhhh....",
    "....hsssssssh...",
    "....ssssssss....",
    "....sesssses....",
    "....ssssssss....",
    "....smssssms....",
    ".....ssssss.....",
    "......ssss......",
    "....cccccccc....",
    "...cccccccccc...",
    "...cccccccccc...",
    "...cCccccccCc...",
    "...kCCCCCCCCk...",
    "....pppppppp....",
    "....pppppppp....",
    "....ppp..ppp....",
    "....ppp..ppp....",
    "....bbb..bbb....",
]
UP = [
    "................",
    "................",
    "................",
    "................",
    "......hhhh......",
    ".....hhhhhh.....",
    "....hhhhhhhh....",
    "....hhhhhhhh....",
    "....hhhhhhhh....",
    "....hhhhhhhh....",
    "....hhhhhhhh....",
    "....shhhhhhs....",
    ".....hhhhhh.....",
    "......ssss......",
    "....cccccccc....",
    "...cccccccccc...",
    "...cccccccccc...",
    "...cCccccccCc...",
    "...kCCCCCCCCk...",
    "....pppppppp....",
    "....pppppppp....",
    "....ppp..ppp....",
    "....ppp..ppp....",
    "....bbb..bbb....",
]
SIDE = [   # facing right
    "................",
    "................",
    "................",
    "................",
    "......hhhh......",
    ".....hhhhhhh....",
    "....hhhhhhhhh...",
    "....hhhhssssh...",
    "....hhhsssssss..",
    "....hhhsssssess.",
    "....hhhssssssss.",
    "....hhhsssssm...",
    ".....hhssssss...",
    "......ssss......",
    ".....cccccc.....",
    "....cccccccc....",
    "....cccCcccc....",
    "....cccCcccc....",
    "....ccCkCCcc....",
    ".....pppppp.....",
    ".....pppppp.....",
    ".....pp..pp.....",
    ".....pp..pp.....",
    ".....bbb.bbb....",
]

def legs(rows, step, side):
    """Changes the leg rows for a walking step (step = 0 stand, 1 or 2)."""
    r = list(rows)
    if step == 0:
        return r
    if not side:
        if step == 1:
            r[21] = "....ppp..ppp...."
            r[22] = "....bbb..ppp...."
            r[23] = ".........bbb...."
        else:
            r[21] = "....ppp..ppp...."
            r[22] = "....ppp..bbb...."
            r[23] = "....bbb........."
    else:
        if step == 1:
            r[21] = "....pp....pp...."
            r[22] = "...pp......pp..."
            r[23] = "...bb......bbb.."
        else:
            r[21] = ".....pppppp....."
            r[22] = "......pppp......"
            r[23] = "......bbbb......"
    return r

# ---- hair overlays (drawn on top of the body)
def hair_overlay(im, style, d, hc):
    if style == "long":
        if d in ("down", "up"):
            for y in range(10, 16):
                px(im, 3, y, hc); px(im, 12, y, hc)
                px(im, 4, y, hc) if y < 13 else None
                px(im, 11, y, hc) if y < 13 else None
            if d == "up":
                rect(im, 4, 12, 8, 4, hc)
        else:
            rect(im, 4, 10, 3, 6, hc)
    elif style == "bun":
        rect(im, 6, 2, 4, 3, hc)
    elif style == "bald":
        pass
    elif style == "beard" and d != "up":
        if d == "down":
            rect(im, 5, 11, 6, 2, hc); rect(im, 6, 13, 4, 1, hc)
        else:
            rect(im, 9, 11, 4, 2, hc)

def hat_overlay(im, kind, d, tc):
    td = dark(tc, 0.3)
    side = d in ("left", "right")
    if kind == "brim":        # wide farmer / rancher hat
        rect(im, 2, 6, 12, 1, td); rect(im, 3, 5, 10, 1, tc)
        rect(im, 5, 2, 6, 3, tc); rect(im, 5, 4, 6, 1, td)
    elif kind == "cap":       # flat work cap
        rect(im, 4, 4, 8, 3, tc); rect(im, 4, 6, 8, 1, td)
        if d == "down":
            rect(im, 4, 7, 8, 1, td)
        elif side:
            rect(im, 11, 6, 3, 1, td)
    elif kind == "chef":
        rect(im, 4, 0, 8, 6, tc); rect(im, 4, 5, 8, 1, td)
        rect(im, 3, 1, 1, 3, tc); rect(im, 12, 1, 1, 3, tc)
    elif kind == "scarf":     # headscarf
        rect(im, 4, 4, 8, 3, tc); rect(im, 4, 6, 8, 1, td)
        if d == "up":
            rect(im, 6, 7, 4, 3, tc)
    elif kind == "beret":
        rect(im, 3, 4, 10, 2, tc); rect(im, 5, 3, 6, 1, tc); rect(im, 3, 5, 10, 1, td)
    elif kind == "goggles":
        if d == "down":
            rect(im, 4, 7, 8, 1, (60, 50, 50, 255)); px(im, 5, 7, (150, 210, 230, 255)); px(im, 10, 7, (150, 210, 230, 255))
        elif side:
            rect(im, 4, 7, 9, 1, (60, 50, 50, 255)); px(im, 12, 7, (150, 210, 230, 255))
        else:
            rect(im, 4, 7, 8, 1, (60, 50, 50, 255))
    elif kind == "hood":
        rect(im, 3, 4, 10, 9, tc)
        if d == "down":
            rect(im, 5, 7, 6, 6, (0, 0, 0, 0))
        elif side:
            rect(im, 8, 7, 5, 6, (0, 0, 0, 0))

def apron_overlay(im, d, ac):
    if d == "down":
        rect(im, 5, 15, 6, 6, ac); rect(im, 6, 14, 4, 1, ac)
    elif d in ("left", "right"):
        rect(im, 9, 15, 2, 5, ac)

def frame(look, d, step):
    im = new(16, 24)
    base = {"down": DOWN, "up": UP, "left": SIDE, "right": SIDE}[d]
    rows = legs(base, step, d in ("left", "right"))
    sk = look["skin"]
    pal = {
        "h": look["hair"], "s": sk, "k": sk, "e": (40, 28, 36, 255), "m": mix(sk, (230, 120, 120, 255), 0.45),
        "c": look["shirt"], "C": dark(look["shirt"], 0.22), "p": look["pants"], "b": look.get("boots", (70, 46, 34, 255)),
    }
    if look.get("hair_style") == "bald":
        pal["h"] = sk if d != "up" else sk
    bob = 1 if step in (1, 2) else 0
    upper = rows[:19]
    lower = rows[19:]
    # upper body bobs by a pixel while walking
    template(im, upper, pal, 0, bob, flip=(d == "left"))
    template(im, lower, pal, 0, 19, flip=(d == "left"))
    # overlays are drawn facing right, then flipped for left
    ov = new(16, 24)
    hair_overlay(ov, look.get("hair_style", "short"), "right" if d == "left" else d, look["hair"])
    if look.get("apron"):
        apron_overlay(ov, "right" if d == "left" else d, look["apron"])
    if look.get("hat"):
        hat_overlay(ov, look["hat"], "right" if d == "left" else d, look["hat_col"])
    if d == "left":
        ov = ov.transpose(Image.FLIP_LEFT_RIGHT)
    if bob:
        shifted = new(16, 24)
        shifted.paste(ov.crop((0, 0, 16, 19)), (0, 1))
        shifted.paste(ov.crop((0, 19, 16, 24)), (0, 20)) if False else None
        ov = shifted
    im.alpha_composite(ov)
    shade(im, hi=0.18, lo=0.22)
    outline(im)
    return im

def character(look):
    rows = []
    for d in ("down", "left", "right", "up"):
        rows.append([frame(look, d, s) for s in (0, 1, 0, 2)])
    return sheet(rows)
