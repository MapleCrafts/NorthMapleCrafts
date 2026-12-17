"""Hearthmark people: paper-doll sprites built from hand-placed pixel parts.

A sheet is 4 x 4 frames of 20 x 36 px. Rows: facing down, left, right, up.
Columns: stand, step, stand, other step. Feet stand on row 34 (row 35 is the
outline), centred between columns 9 and 10.

Every body is made of parts (head, torso, arms, hips, legs, feet). Each part
is a little pixel template whose letters say WHICH material and WHICH shade:

    skin   J K k j     (darkest .. lightest)
    top    Y T t y     (shirt, bodice or dress top)
    sleeve A a b       (defaults to the top's colour)
    bottom Q P p q     (trousers or skirt)
    shoes  F f g
    face   e eye, w eye shine, m mouth, r blush, n nose shadow

Hair, hats, aprons and skirts are overlays drawn on top with their own
letters (G H h i I = darkest .. lightest of that overlay's colour).
The outline is added last by pal.selout(), tinted by whatever it touches.
"""
from pal import *

W, H = 20, 36
FOOT = 34          # the row feet stand on (row 35 is the outline)

def T(x0, y0, rows):
    """A template: top-left corner plus rows of letters ('.' = empty)."""
    return (x0, y0, rows)

# ------------------------------------------------------------------ facing down
# Adult head: 10 wide, 9 tall, rows 7-15. Shared by men and women.
HEAD_F = T(5, 7, [
    ".jjjjjjjj.",
    "jkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kLekkkkeLK",
    "kkvkkkkvkK",
    "krkkknkkrK",
    ".kkkmmkkK.",
    "..KkkkKK..",
])
HEAD_F_BACK = T(5, 7, [
    ".jjjjjjjj.",
    "jkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    ".kkkkkkkK.",
    "..KKKKKK..",
])
NECK_F = T(8, 16, ["KKKK"])

# woman: soft shoulders, a fuller bust, a narrow waist and rounder hips
TORSO_W = T(6, 17, [
    "tttttttt",
    "tyyttyyT",
    "ttttttTT",
    "TTttTTTT",
    ".tttttT.",
    ".tttttT.",
])
TORSO_W_BACK = T(6, 17, [
    "tttttttt",
    "ttttttTT",
    "ttttttTT",
    "ttttttTT",
    ".tttttT.",
    ".tttttT.",
])
HIPS_W = T(5, 23, [
    ".pppppppP.",
    "ppppppppPP",
    "qpppppppPP",
    "pppppppPPP",
])
ARM_L = T(4, 17, [".a", "aa", "aa", "aa", "aa", "Aa", "Aa", "kk", "kK"])
ARM_R = T(14, 17, ["A.", "AA", "AA", "AA", "AA", "AA", "AA", "kK", "KK"])
LEG_W_L = ["pppP", "pppP", "pppP", ".ppP", ".ppP", ".ppP", ".ppP", ".ffF"]
LEG_W_R = ["pppP", "pppP", "ppP.", "ppP.", "ppP.", "ppP.", "ppP.", "fff."]

# man: straight, broader through the chest
TORSO_M = T(5, 17, [
    "tttttttttt",
    "tyttttttyT",
    "tttttttttT",
    "tttttttttT",
    "tttttttttT",
    "tttttttttT",
    "TtttttttTT",
    "TTTTTTTTTT",
])
TORSO_M_BACK = TORSO_M
HIPS_M = T(6, 25, [
    "ppppppPP",
    "ppppPppP",
])
ARM_L_M = T(3, 17, [".a", "aa", "aa", "aa", "aa", "aa", "Aa", "Aa", "kk", "kK"])
ARM_R_M = T(15, 17, ["A.", "AA", "AA", "AA", "AA", "AA", "AA", "AA", "kK", "KK"])
LEG_M_L = ["pppP", "pppP", "pppP", "pppP", "pppP", "pppP", "pppP", "fffF"]
LEG_M_R = ["pppP", "pppP", "pppP", "pppP", "pppP", "pppP", "pppP", "fffF"]

# ------------------------------------------------------------------ child (shorter, no curves)
HEAD_C = T(5, 13, [
    ".jjjjjjjj.",
    "jkkkkkkkkK",
    "kkkkkkkkkK",
    "kkekkkkekK",
    "kkvkkkkvkK",
    "krkkkkkkrK",
    "kkkkmkkkkK",
    ".kkkkkkkK.",
    "..KKKKKK..",
])
HEAD_C_BACK = T(5, 13, [
    ".jjjjjjjj.",
    "jkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    ".kkkkkkkK.",
    "..KKKKKK..",
])
TORSO_C = T(6, 22, [
    "tttttttt",
    "ytttttTT",
    "tttttttT",
    "tttttttT",
    "TtttttTT",
])
HIPS_C = T(6, 27, ["pppppppP", "ppppPppP"])
ARM_L_C = T(4, 22, [".a", "aa", "aa", "Aa", "kk", "kK"])
ARM_R_C = T(14, 22, ["A.", "AA", "AA", "AA", "kK", "KK"])
LEG_C_L = ["pppP", "pppP", ".ppP", ".ppP", ".ffF"]
LEG_C_R = ["pppP", "pppP", "ppP.", "ppP.", "fff."]

# ------------------------------------------------------------------ facing left (the right is a mirror)
HEAD_S = T(5, 7, [
    ".jjjjjjj..",
    "jkkkkkkkK.",
    "kkkkkkkkkK",
    "kkkkkkkkkK",
    "kekLkkkkkK",
    "kvkkkkkkkK",
    "nrkkkkkkkK",
    "kmkkkkkKK.",
    ".kkkkKK...",
])
NECK_S = T(8, 16, ["KKK"])
TORSO_W_S = T(5, 17, [
    "..tttttt",
    ".ytttttT",
    "yyttttTT",
    "yttttTT.",
    ".TtttTT.",
    "..tttT..",
])
HIPS_W_S = T(6, 23, [
    ".ppppPP.",
    "ppppppPP",
    "pppppppP",
    "ppppppPP",
])
TORSO_M_S = T(5, 17, [
    "..tttttt",
    ".ytttttT",
    ".ttttttT",
    ".ttttttT",
    ".ttttttT",
    ".ttttttT",
    ".TttttTT",
    ".TTTTTTT",
])
HIPS_M_S = T(6, 25, ["pppppP", "ppppPP"])
ARM_S = T(8, 17, ["aa", "aa", "aA", "aA", "aA", "aA", "AA", "kk", "kK"])
ARM_S_M = T(8, 17, ["aa", "aa", "aA", "aA", "aA", "aA", "AA", "AA", "kk", "kK"])
ARM_S_BACK = T(11, 18, ["A", "A", "A", "A", "A", "A"])

HEAD_C_S = T(5, 13, [
    ".jjjjjjj..",
    "jkkkkkkkK.",
    "kkkkkkkkkK",
    "kekkkkkkkK",
    "kvkkkkkkkK",
    "nrkkkkkkkK",
    "kmkkkkkkK.",
    ".kkkkkKK..",
    "..KKKK....",
])
TORSO_C_S = T(7, 22, ["tttttt", "yttttT", "tttttT", "tttttT", "TttttT"])
HIPS_C_S = T(7, 27, ["pppppP", "ppppPP"])
ARM_C_S = T(8, 22, ["aa", "aA", "aA", "AA", "kk", "kK"])

# ------------------------------------------------------------------ materials

SKIN_TONES = {
    "porcelain": "f6dcc4", "fair": "f0c8a4", "warm": "e2aa7e", "olive": "c99466", "tan": "b07a52",
    "brown": "8e5a3c", "deep": "6a3e2a",
}

def skin_ramp(name):
    b = hexc(SKIN_TONES.get(name, name))
    # skin shadows go warm-red, not purple
    dk1 = mix(shift(b, -1), (190, 70, 70, 255), 0.18)
    dk2 = mix(shift(b, -2), (150, 50, 60, 255), 0.18)
    return [dk2, dk1, b, mix(b, (255, 244, 230, 255), 0.35), mix(b, (255, 250, 240, 255), 0.6)]

def mat(c):
    """A 5-shade ramp for a cloth or hair colour (index 2 = base)."""
    return ramp(c, 2, 2)

KEYS = {
    # letter: (material, shade index 0..4)
    "J": ("skin", 0), "K": ("skin", 1), "k": ("skin", 2), "j": ("skin", 3),
    "Y": ("top", 0), "T": ("top", 1), "t": ("top", 2), "y": ("top", 3),
    "A": ("sleeve", 1), "a": ("sleeve", 2), "b": ("sleeve", 3),
    "Q": ("bottom", 0), "P": ("bottom", 1), "p": ("bottom", 2), "q": ("bottom", 3),
    "F": ("shoes", 1), "f": ("shoes", 2), "g": ("shoes", 3),
}

def colour_of(ch, mats):
    if ch in KEYS:
        m, i = KEYS[ch]
        return mats[m][i]
    if ch == "e":
        return mats["eyes"]
    if ch == "v":
        return mix(mats["eyes"], (200, 220, 255, 255), 0.35)
    if ch == "w":
        return mix(mats["eyes"], (250, 250, 255, 255), 0.75)
    if ch == "L":
        # lash for women, plain skin shadow for everyone else
        return mix(mats["eyes"], mats["skin"][1], 0.45) if mats.get("lashes") else mats["skin"][2]
    if ch == "m":
        return mix(mats["skin"][1], (190, 80, 90, 255), 0.35)
    if ch == "r":
        return mix(mats["skin"][2], (240, 120, 130, 255), 0.35)
    if ch == "n":
        return mats["skin"][1]
    return None

def stamp(im, tpl, mats, dx=0, dy=0, flipx=False):
    x0, y0, rows = tpl
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            c = colour_of(ch, mats)
            if c is None:
                continue
            x = x0 + i + dx
            put(im, (W - 1 - x) if flipx else x, y0 + j + dy, c)

def stamp_rows(im, x0, y0, rows, mats, flipx=False):
    stamp(im, (x0, y0, rows), mats, 0, 0, flipx)

# ------------------------------------------------------------------ overlays (hair, hats, clothes)
# Overlay letters: G H h i I = shade 0..4 of the overlay's colour. 'o' = forced dark line.
OV = {"G": 0, "H": 1, "h": 2, "i": 3, "I": 4}

def overlay(im, tpl, ramp5, dx=0, dy=0, flipx=False, second=None, folds=False):
    """second: optional ramp for the letters V v u (shade 1, 2, 3) - a trim or ribbon."""
    if tpl is None:
        return
    x0, y0, rows = tpl
    mask = {(i, j) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch not in ". x"}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            c = None
            if ch == "#":
                t = 2
                if (i, j - 1) not in mask or (i - 1, j) not in mask:
                    t = 3
                if (i + 1, j) not in mask or (i, j + 1) not in mask:
                    t = 1
                if folds and t == 2 and j > 3 and (i + (j > 8)) % 4 == 2:
                    t = 1
                c = ramp5[t]
            elif ch in OV:
                c = ramp5[OV[ch]]
            elif ch in "Vvu" and second:
                c = second[{"V": 1, "v": 2, "u": 3}[ch]]
            elif ch == "o":
                c = mix(ramp5[0], (25, 18, 30, 255), 0.5)
            elif ch == "x":
                # erase (for cut-outs)
                x = x0 + i + dx
                put(im, (W - 1 - x) if flipx else x, y0 + j + dy, (0, 0, 0, 0))
                continue
            if c is None:
                continue
            x = x0 + i + dx
            put(im, (W - 1 - x) if flipx else x, y0 + j + dy, c)

import hair_lib as HL
import wear_lib as WL

# ------------------------------------------------------------------ frames

def side_leg(im, mats, hip_x, hip_y, foot_x, near, width_top=3):
    """A leg seen from the side: a slanted column from the hip to the foot, then the foot (pointing left)."""
    pal = mats["bottom"]
    sh = mats["shoes"]
    rows = FOOT - hip_y
    for j in range(rows):
        t = j / max(rows - 1, 1)
        x = round(hip_x + (foot_x - hip_x) * t)
        w = width_top if j < rows // 2 else 2
        for i in range(w):
            c = pal[2] if (near and i < w - 1) else pal[1]
            put(im, x + i, hip_y + j, c)
    cols = [sh[3], sh[2], sh[2], sh[1]] if near else [sh[1], sh[1], sh[1], sh[0]]
    for i, c in enumerate(cols):
        put(im, foot_x - 1 + i, FOOT, c)

def body_frame(look, view, step):
    """view: 'down', 'up' or 'left'. step: 0 stand, 1 step, 2 stand, 3 other step."""
    im = new(W, H)
    mats = look["mats"]
    kind = look["body"]          # 'w' woman, 'm' man, 'c' child
    child = kind == "c"
    swing = 0 if step in (0, 2) else (1 if step == 1 else -1)
    hy = -1 if swing else 0      # the upper body rises a pixel mid-step
    ov = look.get("overlays", [])

    def ovl(layer):
        for o in ov:
            if o["layer"] == layer:
                tpl = o["piece"].get(view)
                if tpl is not None:
                    oy = hy + (6 if child and layer in ("hat", "top") else 0)
                    overlay(im, tpl, o["ramp"], 0, oy, False, o.get("trim"), o["piece"].get("folds", False))

    if view in ("down", "up"):
        back = view == "up"
        if child:
            ly, lx, rx, L, R = 29, 6, 10, LEG_C_L, LEG_C_R
            al, ar, tor, hips, head = ARM_L_C, ARM_R_C, TORSO_C, HIPS_C, (HEAD_C_BACK if back else HEAD_C)
        elif kind == "w":
            ly, lx, rx, L, R = 27, 6, 10, LEG_W_L, LEG_W_R
            al, ar, tor, hips, head = ARM_L, ARM_R, (TORSO_W_BACK if back else TORSO_W), HIPS_W, (HEAD_F_BACK if back else HEAD_F)
        else:
            ly, lx, rx, L, R = 27, 6, 10, LEG_M_L, LEG_M_R
            al, ar, tor, hips, head = ARM_L_M, ARM_R_M, TORSO_M, HIPS_M, (HEAD_F_BACK if back else HEAD_F)
        draw_hair(im, look, view, "back", hy, child)
        ovl("under")
        # mid-step one foot lifts a pixel; the planted leg stretches to meet the raised hips
        for x, rows, lifted in ((lx, L, swing == 1), (rx, R, swing == -1)):
            if swing == 0:
                stamp_rows(im, x, ly, rows, mats)
            elif lifted:
                stamp_rows(im, x, ly - 1, rows, mats)
            else:
                stamp_rows(im, x, ly - 1, [rows[0]] + rows, mats)
        ovl("legs")
        stamp(im, hips, mats, 0, hy)
        ovl("hips")
        stamp(im, tor, mats, 0, hy)
        ovl("torso")
        s = -swing if back else swing
        stamp(im, al, mats, 0, hy + max(0, s))
        stamp(im, ar, mats, 0, hy + max(0, -s))
        ovl("arms")
        if not child:
            stamp(im, NECK_F, mats, 0, hy)
        stamp(im, head, mats, 0, hy)
        draw_beard(im, look, view, hy)
        draw_hair(im, look, view, "front", hy, child)
        ovl("hair")
        ovl("hat")
        ovl("top")
    else:
        if child:
            tor, hips, arm, head, hip_y, armback = TORSO_C_S, HIPS_C_S, ARM_C_S, HEAD_C_S, 29, T(11, 23, ["A", "A", "A"])
        elif kind == "w":
            tor, hips, arm, head, hip_y, armback = TORSO_W_S, HIPS_W_S, ARM_S, HEAD_S, 27, ARM_S_BACK
        else:
            tor, hips, arm, head, hip_y, armback = TORSO_M_S, HIPS_M_S, ARM_S_M, HEAD_S, 27, ARM_S_BACK
        draw_hair(im, look, view, "back", hy, child)
        ovl("under")
        # far leg then near leg; mid-step they scissor apart
        far_foot = 9 + 2 * swing
        near_foot = 8 - 2 * swing
        side_leg(im, mats, 9, hip_y + hy, far_foot, False)
        side_leg(im, mats, 8, hip_y + hy, near_foot, True)
        ovl("legs")
        stamp(im, armback, mats, 2 * swing, hy)
        stamp(im, hips, mats, 0, hy)
        ovl("hips")
        stamp(im, tor, mats, 0, hy)
        ovl("torso")
        stamp(im, arm, mats, -swing, hy)
        ovl("arms")
        if not child:
            stamp(im, NECK_S, mats, 0, hy)
        stamp(im, head, mats, 0, hy)
        draw_beard(im, look, view, hy)
        draw_hair(im, look, view, "front", hy, child)
        ovl("hair")
        ovl("hat")
        ovl("top")
    return im

def sheet(look):
    rows = []
    for view in ("down", "left", "right", "up"):
        row = []
        for step in range(4):
            v = "left" if view == "right" else view
            f = body_frame(look, v, step)
            if view == "right":
                f = flip(f)
            row.append(selout(f))
        rows.append(row)
    return grid(rows)

def make_look(body="w", skin="fair", top="8a4a8c", sleeve=None, bottom="3a3040", shoes="4a3428", eyes="2a2030", overlays=(), hair=None, beard=None):
    mats = {"skin": skin_ramp(skin), "top": mat(top), "sleeve": mat(sleeve or top), "bottom": mat(bottom), "shoes": mat(shoes), "eyes": hexc(eyes)}
    mats["lashes"] = body == "w"
    if sleeve == "skin":
        mats["sleeve"] = mats["skin"]
    ovs = []
    for o in overlays:
        # ("name", colour[, trim colour])
        pc = WL.P[o[0]]
        ovs.append({"layer": pc["layer"], "piece": pc, "ramp": mat(o[1]), "trim": mat(o[2]) if len(o) > 2 else mat(o[1])})
    look = {"body": body, "mats": mats, "overlays": ovs}
    if hair:
        look["hair"] = (hair[0], mat(hair[1]))
    if beard:
        look["beard"] = (beard[0], mat(beard[1]))
    return look

# ------------------------------------------------------------------ hair

def hair_pixels(tpl, dy=0, flipx=False):
    """-> {(x, y): '#' or '@'} in frame coordinates."""
    out = {}
    if tpl is None:
        return out
    x0, y0, rows = tpl
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in "#@":
                x = x0 + i
                out[((W - 1 - x) if flipx else x, y0 + j + dy)] = ch
    return out

def shade_hair(px, top, view, seed=0):
    """Gives every hair pixel a shade 0..4. top = the head's top row."""
    tone = {}
    for (x, y), ch in px.items():
        t = 2
        up = (x, y - 1) in px
        left = (x - 1, y) in px
        right = (x + 1, y) in px
        down = (x, y + 1) in px
        if not up or not left:
            t = 3
        if not right or not down:
            t = 1
        # sheen: a broken band two rows under the crown
        d = y - top
        if d in (1, 2) and up and t != 1:
            k = (x * 3 + y + seed) % 5
            t = 4 if k in (0, 1) and d == 1 else 3
        # strands lower down
        if d >= 4 and t == 2 and (x * 5 + seed) % 4 == 0:
            t = 1
        if ch == "@":
            t = max(0, t - 1)
        tone[(x, y)] = t
    return tone

def draw_hair(im, look, view, layer, dy, child):
    hs = look.get("hair")
    if not hs:
        return
    style, ramp5 = hs
    tpl = HL.STYLES[style].get(view)
    px = hair_pixels(tpl, dy)
    top = (13 if child else 7) - 2 + dy
    if style in ("bun", "grey_bun"):
        top = 4 + dy
    tone = shade_hair(px, top, view, len(style))
    # shadow where hair meets the face (looks like depth)
    for (x, y), ch in px.items():
        if (ch == "#") != (layer == "front"):
            continue
        t = tone[(x, y)]
        below = get(im, x, y + 1)
        if layer == "front" and below[3] and (x, y + 1) not in px and t > 1 and y > top + 3:
            t = 1
        put(im, x, y, ramp5[t])

def draw_beard(im, look, view, dy):
    b = look.get("beard")
    if not b or view == "up":
        return
    kind, ramp5 = b
    tpl = HL.BEARDS[kind].get(view)
    if tpl is None:
        return
    x0, y0, rows = tpl
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = x0 + i, y0 + j + dy
            if ch == "#":
                t = 2 if j < len(rows) - 2 else 1
                if (x + y) % 3 == 0:
                    t = 3 if j < 2 else 1
                put(im, x, y, ramp5[t])
            elif ch == "s":
                c = get(im, x, y)
                if c[3]:
                    put(im, x, y, mix(c, ramp5[1], 0.35))
