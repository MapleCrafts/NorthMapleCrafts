"""Hearthmark people: paper-doll sprites built from hand-placed pixel parts.

A sheet is 6 x 4 frames of 20 x 36 px. Rows: facing down, left, right, up.
Columns: stand, step, stand, other step, then two idle (breathing) frames. Feet stand on row 34 (row 35 is the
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

# Women come in two builds. 'w' is slim to average; 'wc' is curvy: a fuller
# bust (highlight row, then an underbust shadow), a narrower waist and rounder hips.
TORSO_W = T(6, 17, [
    "tttttttt",
    "ttyttytT",
    "ttttttTT",
    "TttttTTT",
    ".tttttT.",
    ".tttttT.",
])
TORSO_WC = T(6, 17, [
    "tttttttt",
    "tyyttyyT",
    "yyttyytT",
    "TTttTTTT",
    ".tttttT.",
    ".tttttT.",
])
# fuller bust (look["bust"] = 2): the curve spans three rows, with a centre shadow
TORSO_WC2 = T(6, 17, [
    "tttttttt",
    "tyyttyyt",
    "yyyTtyyT",
    "yytTTytT",
    "TTTttTTT",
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
HIPS_W = T(6, 23, [
    "ppppppPP",
    "pppppppP",
    "qppppppP",
    "ppppppPP",
])
HIPS_WC = T(5, 23, [
    ".pppppppP.",
    "ppppppppPP",
    "qpppppppPP",
    "pppppppPPP",
])
ARM_L = T(4, 17, [".a", "aa", "aa", "aa", "aa", "Aa", "Aa", "kk", "kK"])
ARM_R = T(14, 17, ["A.", "AA", "AA", "AA", "AA", "AA", "AA", "kK", "KK"])
LEG_W_L = ["pppP", "pppP", "pppP", ".ppP", ".ppP", ".ppP", ".ppP", ".ffF"]
LEG_W_R = ["pppP", "pppP", "ppP.", "ppP.", "ppP.", "ppP.", "ppP.", "fff."]
LEG_WS_L = [".ppP", ".ppP", ".ppP", ".ppP", ".ppP", ".ppP", ".ppP", ".ffF"]
LEG_WS_R = ["ppP.", "ppP.", "ppP.", "ppP.", "ppP.", "ppP.", "ppP.", "fff."]

# man: straight, broader through the chest. 'mb' is broad-shouldered.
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
TORSO_MB = T(4, 17, [
    ".tttttttttt.",
    "ttyyttttyytT",
    "tttyttttyttT",
    "tttttttttttT",
    ".tttttttttT.",
    ".tttttttttT.",
    ".TtttttttTT.",
    ".TTTTTTTTTT.",
])
HIPS_M = T(6, 25, [
    "ppppppPP",
    "ppppPppP",
])
ARM_L_M = T(3, 17, [".a", "aa", "aa", "aa", "aa", "aa", "Aa", "Aa", "kk", "kK"])
ARM_R_M = T(15, 17, ["A.", "AA", "AA", "AA", "AA", "AA", "AA", "AA", "kK", "KK"])
ARM_L_MB = T(2, 17, [".a", "aa", "aaa", "aa", "aa", "aa", "Aa", "Aa", "kk", "kK"])
ARM_R_MB = T(16, 17, ["A.", "AA", "AAA", "AA", "AA", "AA", "AA", "AA", "kK", "KK"])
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
    "..ytttTT",
    ".yttttTT",
    "..tttTT.",
    "..TttTT.",
    "..tttT..",
])
TORSO_WC_S = T(5, 17, [
    "..tttttt",
    ".ytttttT",
    "yyttttTT",
    "yttttTT.",
    ".TtttTT.",
    "..tttT..",
])
TORSO_WC2_S = T(4, 17, [
    "...tttttt",
    ".yytttttT",
    "yyyttttTT",
    "yyttttTT.",
    "..TtttT..",
    "...tttT..",
])
HIPS_W_S = T(6, 23, [
    ".pppPP.",
    "ppppPPP",
    "pppppPP",
    "ppppPP.",
])
HIPS_WC_S = T(6, 23, [
    ".ppppPP..",
    "pppppppPP",
    "ppppppppP",
    "pppppppP.",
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
TORSO_MB_S = T(4, 17, [
    "..ttttttt",
    ".ytttttttT",
    ".tttttttT",
    ".tttttttT",
    "..ttttttT",
    "..ttttttT",
    "..TttttTT",
    "..TTTTTTT",
])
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
        if mats.get("liner"):
            return mats["liner"]
        return mix(mats["eyes"], mats["skin"][1], 0.45) if mats.get("lashes") else mats["skin"][2]
    if ch == "m":
        if mats.get("lips"):
            return mats["lips"]
        return mix(mats["skin"][1], (190, 80, 90, 255), 0.35)
    if ch == "r":
        return mix(mats["skin"][2], (240, 120, 130, 255), 0.35)
    if ch == "n":
        return mats["skin"][1]
    return None

MAP = {}    # (x, y) -> (material, shade index, part, i, j): filled while a frame is stamped

def stamp(im, tpl, mats, dx=0, dy=0, flipx=False, part=None):
    x0, y0, rows = tpl
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            c = colour_of(ch, mats)
            if c is None:
                continue
            x = x0 + i + dx
            xx = (W - 1 - x) if flipx else x
            put(im, xx, y0 + j + dy, c)
            if ch in KEYS:
                MAP[(xx, y0 + j + dy)] = (KEYS[ch][0], KEYS[ch][1], part, i, j)
            else:
                MAP.pop((xx, y0 + j + dy), None)

def stamp_rows(im, x0, y0, rows, mats, flipx=False, part=None):
    stamp(im, (x0, y0, rows), mats, 0, 0, flipx, part)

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

def side_leg(im, mats, hip_x, hip_y, foot_x, near, width_top=3, slim=False):
    """A leg seen from the side: a slanted column from the hip to the foot, then the foot (pointing left)."""
    pal = mats["bottom"]
    sh = mats["shoes"]
    rows = FOOT - hip_y
    for j in range(rows):
        t = j / max(rows - 1, 1)
        x = round(hip_x + (foot_x - hip_x) * t)
        w = width_top if j < rows // 2 else 2
        if slim and j >= 2:
            w = 2
        for i in range(w):
            shade = 2 if (near and i < w - 1) else 1
            put(im, x + i, hip_y + j, pal[shade])
            MAP[(x + i, hip_y + j)] = ("bottom", shade, "leg", i, j * 7 // max(rows - 1, 1))
    cols = [sh[3], sh[2], sh[2], sh[1]] if near else [sh[1], sh[1], sh[1], sh[0]]
    for i, c in enumerate(cols):
        put(im, foot_x - 1 + i, FOOT, c)
        MAP[(foot_x - 1 + i, FOOT)] = ("shoes", [3, 2, 2, 1][i] if near else 1, "foot", i, 0)

# ------------------------------------------------------------------ the style pass
# After the body is stamped, MAP says which material and part every pixel is.
# The look's "style" then re-colours them: sleeve length, necklines, patterns,
# jeans details, shorts, boots, tights.

def _skin(mats, shade):
    return mats["skin"][max(0, min(4, shade))]

def style_pass(im, look, view):
    st = look.get("style", {})
    mats = look["mats"]
    kind = look["body"]
    if not st:
        return
    sleeves = st.get("sleeves", "long")
    neck = st.get("neck", "crew")
    top_pat = st.get("top_pattern")
    bottom = st.get("bottom", "pants")
    legwear = st.get("legwear")
    boots = st.get("boots", 0)
    c2 = mats.get("pattern")
    for (x, y), (m, shade, part, i, j) in list(MAP.items()):
        c = None
        if m == "sleeve" and part == "arm":
            if sleeves == "none" or (sleeves == "short" and j >= 3) or (sleeves == "elbow" and j >= 5):
                c = _skin(mats, shade)
        if m in ("top", "sleeve") and c is None and top_pat and c2:
            base = mats[m]
            if top_pat == "plaid":
                a, b = (x % 4 == 0), ((y + 1) % 4 == 0)
                if a and b:
                    c = c2[max(0, shade - 1)]
                elif a or b:
                    c = mix(base[shade], c2[shade], 0.55)
            elif top_pat == "stripes":
                if y % 3 == 0:
                    c = c2[shade]
            elif top_pat == "ringer":
                if part == "arm" and j == 2 and sleeves == "short":
                    c = c2[shade]
        if m == "top" and part == "torso" and view == "down" and neck != "crew":
            r = y - 17 - look.get("_hy", 0)
            d = abs(x - 9.5)
            if neck == "v" and ((r == 0 and d <= 1.5) or (r == 1 and d <= 0.5)):
                c = _skin(mats, 2)
            elif neck == "deep_v" and ((r == 0 and d <= 1.5) or (r in (1, 2) and d <= 0.5)):
                c = _skin(mats, 1 if r == 2 else 2)
            elif neck == "plunge" and ((r == 0 and d <= 2.5) or (r in (1, 2) and d <= 1.5) or (r == 3 and d <= 0.5)):
                # a low neckline: open across the top, a one-pixel cleavage shadow down the middle
                if r == 3 or (r >= 1 and x == 10):
                    c = _skin(mats, 1)
                elif r in (1, 2) and x == 8:
                    c = _skin(mats, 3)
                else:
                    c = _skin(mats, 2)
            elif neck == "scoop" and ((r == 0 and d <= 2.5) or (r == 1 and d <= 1.5)):
                c = _skin(mats, 2)
            elif neck == "square" and r == 0 and d <= 2.5:
                c = _skin(mats, 2)
            elif neck == "off" and r == 0:
                c = _skin(mats, 3 if d < 3 else 2)
        if m == "top" and part == "torso" and view == "left" and neck in ("v", "deep_v", "scoop", "plunge") :
            r = y - 17 - look.get("_hy", 0)
            if r == 0 and x <= 8:
                c = _skin(mats, 2)
        if m == "top" and part == "torso" and st.get("crop") and kind in ("w", "wc"):
            if y - 17 - look.get("_hy", 0) == 5:
                c = _skin(mats, shade)                       # a sliver of midriff above a low-rise waist
        if m == "top" and part == "torso" and sleeves == "none" and view in ("down", "up"):
            # straps: bare shoulders at the outer top corners
            r = y - 17 - look.get("_hy", 0)
            if r == 0 and (x <= 6 or x >= 13) and kind in ("w", "wc"):
                c = _skin(mats, 2)
        if m == "bottom" and part in ("leg", "hips"):
            if bottom == "jeans":
                if part == "leg" and j == 3 and shade >= 2:
                    c = mats["bottom"][3]                     # worn knees
                elif part == "leg" and j == 6:
                    c = mats["bottom"][min(4, shade + 1)]     # rolled cuff
                elif part == "hips" and view == "down" and j >= 1 and x in (9,) :
                    c = mats["bottom"][0]                     # the fly seam
                elif part == "hips" and view == "down" and j == 0 and x in (7, 12):
                    c = mats["bottom"][3]                     # belt loops
            elif bottom == "shorts" and part == "leg":
                if j >= 2:
                    c = _skin(mats, shade)
                elif j == 1:
                    c = mats["bottom"][min(4, shade + 1)]
            if legwear and part == "leg":
                kind_lw, lw = legwear
                if kind_lw == "fishnet":
                    if (x + y) % 2 == 0:
                        c = mix(_skin(mats, shade), lw[0], 0.55)
                    else:
                        c = _skin(mats, shade)
                elif kind_lw == "stripes":
                    c = lw[shade] if y % 2 else mix(lw[shade], (255, 255, 255, 255), 0.6)
                elif kind_lw == "socks" and j >= 5:
                    c = lw[shade]
            if boots and part == "leg" and j >= 7 - boots:
                c = mats["shoes"][max(1, min(3, shade))]
                if j == 7 - boots:
                    c = mats["shoes"][min(4, shade + 1)]       # the boot's top edge
        if c is not None:
            put(im, x, y, c)
    # a darker edge round any neckline opening, so it reads against the skin
    if neck != "crew" and view == "down":
        skin = set(mats["skin"])
        for (x, y), (m, shade, part, i, j) in list(MAP.items()):
            if m == "top" and part == "torso" and get(im, x, y) not in skin:
                if get(im, x - 1, y) in skin or get(im, x + 1, y) in skin or get(im, x, y - 1) in skin:
                    if y - 17 - look.get("_hy", 0) <= 3:
                        put(im, x, y, mats["top"][0])

# ------------------------------------------------------------------ procedural skirts, jackets, hoodies

HIPS_SPAN = {"w": (6, 13), "wc": (5, 14), "m": (6, 13), "mb": (6, 13), "c": (6, 13)}

def draw_skirt(im, look, view, swing, hy, sk):
    """An A-line skirt from the waist (row 22) down to the hem. sk = dict(length, ramp, trim, flare, pleats).
    swing: -1, 0 or 1 - the hem trails a pixel behind the stepping leg."""
    ramp5 = sk["ramp"]
    trim = sk.get("trim")
    kind = look["body"]
    child = kind == "c"
    top = (27 if child else 22) + hy + (1 if sk.get("rise") == "low" else 0)
    hem = {"mini": 26, "short": 27, "knee": 29, "midi": 31, "long": 33}[sk.get("length", "knee")] + (5 if child else 0)
    hem = min(hem, 33)
    flare = sk.get("flare", 0.33)
    kick = 0
    if sk.get("bounce") and swing != 0:
        hem -= 1          # the hem lifts as she steps...
        kick = 1          # ...and flares out a pixel on the side it swings to
    x0, x1 = HIPS_SPAN.get(kind, (6, 13))
    rows = hem - top + 1
    for k in range(rows):
        y = top + k
        t = k / max(1, rows - 1)
        if view in ("down", "up"):
            spread = int(k * flare)
            lo, hi = x0 - spread, x1 + spread
            if k == 0:
                lo, hi = x0 + 1, x1 - 1
            sw = swing if t > 0.55 else 0
            lo += sw; hi += sw
            if kick and k >= rows - 2:
                if swing > 0:
                    hi += 1
                else:
                    lo -= 1
            cx = (lo + hi) / 2
            for x in range(lo, hi + 1):
                sh = 2
                if x == lo:
                    sh = 3
                elif x >= hi - 1:
                    sh = 1
                # folds fan out from the waist
                if k >= 2 and lo < x < hi - 1:
                    rel = (x - cx) / max(1.0, (hi - lo) / 2)
                    for fpos in (-0.55, 0.0, 0.55):
                        if abs(rel - fpos) < 0.5 / max(1.0, (hi - lo) / 2) + 0.06:
                            sh = 1
                        elif abs(rel - (fpos - 0.18)) < 0.07 and k > 3:
                            sh = 3
                if sk.get("pleats") and k >= 1 and (x - lo) % 2 == 1 and lo < x < hi:
                    sh = max(1, sh - 1)
                if k == 0:
                    sh = 1 if not trim else None
                if y == hem:
                    sh = 1
                c = ramp5[sh] if sh is not None else trim[2]
                if view == "up" and sh == 3:
                    c = ramp5[2]
                put(im, x, y, c)
        else:
            # side view (facing left): the back (right) flares out over the hips more than the front
            front = 6 - int(k * flare * 0.5)
            back = (14 if kind == "wc" else 13) + int(k * flare * 0.9)
            if sk.get("rise") == "low":
                # hip-hugging: snug at the top, a gentle flare to the hem
                front = 6 - int(k * flare * 0.4)
                back = 14 + int(k * flare * 0.4)
            sw = swing if t > 0.55 else 0
            front += sw; back += sw
            if kick and k >= rows - 2:
                back += 1
            for x in range(front, back + 1):
                sh = 2
                if x == front:
                    sh = 3
                elif x >= back - 1:
                    sh = 1
                elif k > 2 and (x - front) % 4 == 2:
                    sh = 1
                if k == 0:
                    sh = 1 if not trim else None
                if y == hem:
                    sh = 1
                put(im, x, y, ramp5[sh] if sh is not None else trim[2])

def draw_jacket(im, look, view, hy, jk):
    """An open jacket or cardigan over the top: side panels, lapels, hem at the hips.
    (Its sleeves come from the look's sleeve colour.)"""
    r = jk["ramp"]
    kind = look["body"]
    if kind == "c":
        return
    length = jk.get("length", 25)
    if view == "down":
        if kind in ("m", "mb"):
            lx0, rx1 = (5, 14) if kind == "m" else (5, 14)
        else:
            lx0, rx1 = (6, 13)
        for y in range(17, length + 1):
            yy = y + hy
            wid = 2 if y > 18 else 3
            for x in range(lx0, lx0 + wid):
                put(im, x, yy, r[3] if x == lx0 else r[2])
            for x in range(rx1 - wid + 1, rx1 + 1):
                put(im, x, yy, r[1] if x == rx1 else r[2])
            if kind == "wc" and 21 <= y <= 22:
                put(im, lx0 + wid, yy, r[1]); put(im, rx1 - wid, yy, r[1])
        # lapels: a lighter fold either side of the opening
        put(im, lx0 + 2, 17 + hy, r[4]); put(im, lx0 + 2, 18 + hy, r[3]); put(im, rx1 - 2, 17 + hy, r[3]); put(im, rx1 - 2, 18 + hy, r[2])
        # hem flares over the hips
        put(im, lx0 - 1, length + hy, r[2]); put(im, rx1 + 1, length + hy, r[1])
    elif view == "up":
        x0, x1 = (5, 14) if kind in ("m", "mb") else (6, 13)
        for y in range(17, length + 1):
            for x in range(x0, x1 + 1):
                put(im, x, y + hy, r[1] if x == x1 else r[3] if x == x0 else r[2])
        for x in range(x0, x1 + 1):
            put(im, x, 17 + hy, r[3])
    else:
        for y in range(17, length + 1):
            put(im, 12 if kind not in ("m", "mb") else 12, y + hy, r[1])
            put(im, 11, y + hy, r[2])
            if y < 21 or kind in ("m", "mb"):
                put(im, 7, y + hy, r[3])

def draw_hoodie_bits(im, look, view, hy, hd):
    """Hood bunched round the neck, drawstrings and the front pocket. The hoodie's
    colour is the look's top colour; hd['ramp'] is that ramp."""
    r = hd["ramp"]
    if view == "down":
        for x in range(7, 13):
            put(im, x, 16 + hy, r[1] if x in (7, 12) else r[2])
        put(im, 7, 17 + hy, r[1]); put(im, 12, 17 + hy, r[1])
        put(im, 9, 18 + hy, r[4]); put(im, 9, 19 + hy, r[4]); put(im, 10, 18 + hy, r[4]); put(im, 10, 20 + hy, r[4])
        py = 22 if look["body"] in ("m", "mb") else 21
        for x in range(7, 13):
            put(im, x, py + hy, r[1])
        put(im, 7, py + 1 + hy, r[1]); put(im, 12, py + 1 + hy, r[1])
    elif view == "up":
        for y in range(16, 21):
            for x in range(7, 13):
                put(im, x, y + hy, r[1] if y == 20 or x in (7, 12) else r[3] if y == 16 else r[2])
    else:
        for y in range(16, 20):
            for x in (11, 12, 13):
                put(im, x, y + hy, r[2] if x < 13 else r[1])

def draw_corset(im, look, view, hy, cs):
    """A laced waist cincher from under the bust to the hips (front: lacing down the middle).
    It sits below the bust so the top's shading above it still shows the figure."""
    r = cs["ramp"]
    lace = cs.get("lace") or r
    top = 21 if look["body"] == "wc" else 20
    end = 22 if look.get("style", {}).get("crop") else 23
    if view == "down":
        for y in range(top, end):
            for x in range(7, 13):
                c = r[2]
                if x == 7:
                    c = r[3]
                if x == 12:
                    c = r[1]
                put(im, x, y + hy, c)
        for y in range(top, end):
            put(im, 9 + (y % 2), y + hy, lace[4])
        put(im, 8, top + hy, lace[3])
        put(im, 11, top + hy, lace[3])
    elif view == "up":
        for y in range(top, end):
            for x in range(7, 13):
                put(im, x, y + hy, r[2] if x not in (7, 12) else r[1])
    else:
        for y in range(top, end):
            for x in range(8, 12):
                put(im, x, y + hy, r[2] if x > 8 else r[3])

def draw_choker(im, look, view, hy, ck):
    r = ck["ramp"]
    if look["body"] == "c" or view == "up":
        return
    if view == "down":
        for x in range(8, 12):
            put(im, x, 16 + hy, r[1])
        put(im, 9, 17 + hy, ck["charm"][3] if ck.get("charm") else r[3])
    else:
        for x in range(8, 11):
            put(im, x, 16 + hy, r[1])

PROC = {"skirt": draw_skirt, "jacket": draw_jacket, "hoodie": draw_hoodie_bits, "corset": draw_corset, "choker": draw_choker}

# ------------------------------------------------------------------ frames

# columns of a sheet: 0 stand, 1 step, 2 stand, 3 other step, 4 idle (breathe in), 5 idle (breathe out),
# 6 work pose "raise" (both hands up, ready to swing), 7 work pose "strike" (hands down in front).
# The game draws the held tool at HANDS[view][pose] (frame pixels, left-facing for side views).
COLS = 8
POSES = {6: "raise", 7: "strike"}
HANDS = {
    "down": {"raise": (9.5, 4), "strike": (9.5, 25)},
    "up": {"raise": (9.5, 4), "strike": (9.5, 22)},
    "left": {"raise": (12.5, 5), "strike": (4, 24)},
}

def _line_pts(x0, y0, x1, y1):
    n = int(round(max(abs(x1 - x0), abs(y1 - y0), 1)))
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

def pose_arm(im, look, *pts, thick=2):
    """An arm drawn as a 2-px limb through the points (shoulder, [elbow,] hand), in
    the sleeve colour (skin past the sleeve's end), edged in a dark line where it
    crosses the body so it reads against a same-coloured shirt, with a skin hand."""
    mats = look["mats"]
    sleeves = look.get("style", {}).get("sleeves", "long")
    reach = {"none": 0.0, "short": 0.35, "elbow": 0.6}.get(sleeves, 1.0)
    path = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = _line_pts(x0, y0, x1, y1)
        path += seg if not path else seg[1:]
    n = len(path)
    cells = []
    for i, (x, y) in enumerate(path[:-1]):
        nx, ny = path[min(i + 1, n - 1)]
        horiz = abs(nx - x) > abs(ny - y)
        f = i / max(1, n - 1)
        ramp5 = mats["sleeve"] if f < reach else mats["skin"]
        cells.append((x, y, ramp5[2]))
        if thick > 1:
            cells.append((x, y + 1, ramp5[1]) if horiz else (x + 1, y, ramp5[1]))
    own = {(x, y) for x, y, _ in cells}
    hx, hy = pts[-1]
    own |= {(int(hx - 0.5) + i, int(hy - 0.5) + j) for i in (0, 1) for j in (0, 1)}
    edge = mix(mats["sleeve"][0], (20, 14, 20, 255), 0.45)
    for x, y, _ in cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in own and 0 <= q[0] < W and 0 <= q[1] < H and opaque(im, q[0], q[1]):
                put(im, q[0], q[1], edge)
    for x, y, c in cells:
        put(im, x, y, c)
    pose_hand(im, look, hx, hy)

def pose_hand(im, look, hx, hy):
    sk = look["mats"]["skin"]
    x, y = int(hx - 0.5), int(hy - 0.5)
    put(im, x, y, sk[3]); put(im, x + 1, y, sk[2])
    put(im, x, y + 1, sk[2]); put(im, x + 1, y + 1, sk[1])

def body_frame(look, view, step):
    """view: 'down', 'up' or 'left'. step: a column (see COLS)."""
    im = new(W, H)
    MAP.clear()
    mats = look["mats"]
    kind = look["body"]
    child = kind == "c"
    woman = kind in ("w", "wc")
    walking = step < 4
    pose = POSES.get(step)
    swing = 0 if (not walking or step in (0, 2)) else (1 if step == 1 else -1)
    hy = -1 if swing else 0          # mid-step the upper body rises a pixel
    uy = -1 if step == 5 else 0      # breathing: shoulders and head lift a pixel, the hips stay
    look["_hy"] = hy + uy
    ov = look.get("overlays", [])
    # curvy follow-through: when the body rises, the bust lags a pixel behind
    # (Alex 12-17: keep it subtle - only on one step of each stride and on the breath)
    lag = kind == "wc" and look.get("bounce", True) and (step == 1 or step == 5)

    def ovl(layer, extra=0):
        for o in ov:
            if o.get("proc"):
                if o["layer"] == layer:
                    PROC[o["proc"]](im, look, view, (hy + uy) if layer != "hips" else hy, o)
                continue
            if o["layer"] == layer:
                tpl = o["piece"].get(view)
                if tpl is not None:
                    oy = hy + extra + (6 if child and layer in ("hat", "top") else 0)
                    overlay(im, tpl, o["ramp"], 0, oy, False, o.get("trim"), o["piece"].get("folds", False))

    def skirt_layer():
        for o in ov:
            if o.get("proc") == "skirt":
                draw_skirt(im, look, view, swing, hy, o)

    torso_tpl = None
    if view in ("down", "up"):
        back = view == "up"
        if child:
            ly, lx, rx, L, R = 29, 6, 10, LEG_C_L, LEG_C_R
            al, ar, tor, hips, head = ARM_L_C, ARM_R_C, TORSO_C, HIPS_C, (HEAD_C_BACK if back else HEAD_C)
        elif kind == "wc":
            ly, lx, rx, L, R = 27, 6, 10, LEG_W_L, LEG_W_R
            al, ar, tor, hips, head = ARM_L, ARM_R, (TORSO_W_BACK if back else (TORSO_WC2 if look.get("bust") == 2 else TORSO_WC)), HIPS_WC, (HEAD_F_BACK if back else HEAD_F)
        elif kind == "w":
            ly, lx, rx, L, R = 27, 6, 10, LEG_WS_L, LEG_WS_R
            al, ar, tor, hips, head = ARM_L, ARM_R, (TORSO_W_BACK if back else TORSO_W), HIPS_W, (HEAD_F_BACK if back else HEAD_F)
        elif kind == "mb":
            ly, lx, rx, L, R = 27, 6, 10, LEG_M_L, LEG_M_R
            al, ar, tor, hips, head = ARM_L_MB, ARM_R_MB, TORSO_MB, HIPS_M, (HEAD_F_BACK if back else HEAD_F)
        else:
            ly, lx, rx, L, R = 27, 6, 10, LEG_M_L, LEG_M_R
            al, ar, tor, hips, head = ARM_L_M, ARM_R_M, TORSO_M, HIPS_M, (HEAD_F_BACK if back else HEAD_F)
        draw_hair(im, look, view, "back", hy + uy, child)
        ovl("under")
        # mid-step one foot lifts a pixel; the planted leg stretches to meet the raised hips
        for x, rows, lifted in ((lx, L, swing == 1), (rx, R, swing == -1)):
            if swing == 0:
                stamp_rows(im, x, ly, rows, mats, part="leg")
            elif lifted:
                stamp_rows(im, x, ly - 1, rows, mats, part="leg")
            else:
                stamp_rows(im, x, ly - 1, [rows[0]] + rows, mats, part="leg")
                # the stretched copy shifts row numbers by one: fix the map so row j is still j
                for jj in range(len(rows) + 1):
                    for ii in range(4):
                        k = (x + ii, ly - 1 + jj)
                        if k in MAP:
                            m = MAP[k]
                            MAP[k] = (m[0], m[1], m[2], m[3], max(0, jj - 1))
        ovl("legs")
        stamp(im, hips, mats, 0, hy, part="hips")
        style_pass(im, look, view)
        MAP.clear()
        skirt_layer()
        ovl("hips")
        if uy:
            stamp(im, tor, mats, 0, hy, part="torso")     # fills the gap left when the chest lifts
        stamp(im, tor, mats, 0, hy + uy, part="torso")
        if lag and not back:
            # re-stamp the bust rows a pixel lower: the highlight stretches, the underbust shadow drops
            x0, y0, rows = tor
            stamp(im, (x0, y0 + 2, rows[1:4]), mats, 0, hy + uy, part="torso")
        s = -swing if back else swing
        lsx, rsx = al[0] + 1, ar[0]
        hand = HANDS["up" if back else "down"].get(pose) if pose else None
        if not pose:
            stamp(im, al, mats, 0, hy + uy + max(0, s), part="arm")
            stamp(im, ar, mats, 0, hy + uy + max(0, -s), part="arm")
        style_pass(im, look, view)
        ovl("torso")
        if not pose:
            ovl("arms")
        elif pose == "raise":
            pass   # drawn after the hair (below): the arms are beside and above the head
        elif back:
            # from behind, the hands are hidden in front of the body: only the shoulders show
            pose_arm(im, look, (lsx, 17), (lsx + 1, 21), (lsx + 3, 22))
            pose_arm(im, look, (rsx, 17), (rsx - 1, 21), (rsx - 3, 22))
        else:
            pose_arm(im, look, (lsx, 17), (lsx, 21), (hand[0] - 1, hand[1] - 1))
            pose_arm(im, look, (rsx, 17), (rsx, 21), (hand[0] + 1, hand[1] - 1))
        if not child:
            stamp(im, NECK_F, mats, 0, hy + uy)
        stamp(im, head, mats, 0, hy + uy)
        draw_beard(im, look, view, hy + uy)
        draw_hair(im, look, view, "front", hy + uy, child)
        ovl("hair", uy)
        ovl("hat", uy)
        ovl("top", uy)
        if pose == "raise":
            pose_arm(im, look, (lsx, 17), (lsx - 2, 11), (hand[0] - 1, hand[1]))
            pose_arm(im, look, (rsx, 17), (rsx + 2, 11), (hand[0] + 1, hand[1]))
    else:
        if child:
            tor, hips, arm, head, hip_y, armback = TORSO_C_S, HIPS_C_S, ARM_C_S, HEAD_C_S, 29, T(11, 23, ["A", "A", "A"])
        elif kind == "wc":
            tor, hips, arm, head, hip_y, armback = (TORSO_WC2_S if look.get("bust") == 2 else TORSO_WC_S), HIPS_WC_S, ARM_S, HEAD_S, 27, ARM_S_BACK
        elif kind == "w":
            tor, hips, arm, head, hip_y, armback = TORSO_W_S, HIPS_W_S, ARM_S, HEAD_S, 27, ARM_S_BACK
        elif kind == "mb":
            tor, hips, arm, head, hip_y, armback = TORSO_MB_S, HIPS_M_S, ARM_S_M, HEAD_S, 27, ARM_S_BACK
        else:
            tor, hips, arm, head, hip_y, armback = TORSO_M_S, HIPS_M_S, ARM_S_M, HEAD_S, 27, ARM_S_BACK
        draw_hair(im, look, view, "back", hy + uy, child)
        ovl("under")
        # far leg then near leg; mid-step they scissor apart
        far_foot = 9 + 2 * swing
        near_foot = 8 - 2 * swing
        slim = kind == "w"
        side_leg(im, mats, 9, hip_y + hy, far_foot, False, slim=slim)
        side_leg(im, mats, 8, hip_y + hy, near_foot, True, slim=slim)
        ovl("legs")
        if not pose:
            stamp(im, armback, mats, 2 * swing, hy + uy, part="arm")
        stamp(im, hips, mats, 0, hy, part="hips")
        style_pass(im, look, view)
        MAP.clear()
        skirt_layer()
        ovl("hips")
        if uy:
            stamp(im, tor, mats, 0, hy, part="torso")
        stamp(im, tor, mats, 0, hy + uy, part="torso")
        if lag:
            x0, y0, rows = tor
            stamp(im, (x0, y0 + 2, rows[1:4]), mats, 0, hy + uy, part="torso")
        if not pose:
            stamp(im, arm, mats, -swing, hy + uy, part="arm")
        style_pass(im, look, view)
        ovl("torso")
        hand = HANDS["left"].get(pose) if pose else None
        if not pose:
            ovl("arms")
        elif pose == "raise":
            pass   # drawn after the hair (below)
        else:
            pose_arm(im, look, (arm[0] + 1, 17), (arm[0] - 1, 21), (hand[0], hand[1]))   # forward and down
        if not child:
            stamp(im, NECK_S, mats, 0, hy + uy)
        stamp(im, head, mats, 0, hy + uy)
        draw_beard(im, look, view, hy + uy)
        draw_hair(im, look, view, "front", hy + uy, child)
        ovl("hair", uy)
        ovl("hat", uy)
        ovl("top", uy)
        if pose == "raise":
            pose_arm(im, look, (arm[0] + 1, 17), (arm[0] + 5, 12), (hand[0], hand[1]))   # up and back over the head
    return im

def sheet(look):
    rows = []
    for view in ("down", "left", "right", "up"):
        row = []
        for step in range(COLS):
            v = "left" if view == "right" else view
            f = body_frame(look, v, step)
            if view == "right":
                f = flip(f)
            row.append(selout(f))
        rows.append(row)
    return grid(rows)

def make_look(body="w", skin="fair", top="8a4a8c", sleeve=None, bottom="3a3040", shoes="4a3428", eyes="2a2030",
              overlays=(), hair=None, beard=None, style=None, pattern=None, lips=None, liner=None, legwear=None, bounce=True, bust=1):
    """body: 'w' woman (slim/average), 'wc' curvy woman, 'm' man, 'mb' broad man, 'c' child.
    style: dict(sleeves='long'|'elbow'|'short'|'none', neck='crew'|'v'|'deep_v'|'plunge'|'scoop'|'square'|'off',
                top_pattern='plaid'|'stripes'|'ringer', bottom='pants'|'jeans'|'shorts', boots=0..5)
    pattern: second colour for top_pattern. legwear: ('fishnet'|'stripes'|'socks', colour).
    bottom='skin' means bare legs (for skirts and dresses)."""
    mats = {"skin": skin_ramp(skin), "top": mat(top), "sleeve": mat(sleeve or top), "bottom": mat(bottom) if bottom != "skin" else None,
            "shoes": mat(shoes), "eyes": hexc(eyes)}
    if bottom == "skin":
        mats["bottom"] = mats["skin"]
    mats["lashes"] = body in ("w", "wc")
    if sleeve == "skin":
        mats["sleeve"] = mats["skin"]
    if pattern:
        mats["pattern"] = mat(pattern)
    if lips:
        mats["lips"] = hexc(lips)
    if liner:
        mats["liner"] = hexc(liner)
    st = dict(style or {})
    if legwear:
        st["legwear"] = (legwear[0], mat(legwear[1]))
    ovs = []
    for o in overlays:
        if o[0].startswith("~"):
            # procedural pieces: ("~skirt", colour, {opts}) etc.
            name = o[0][1:]
            opts = dict(o[2]) if len(o) > 2 and isinstance(o[2], dict) else {}
            d = {"proc": name, "ramp": mat(o[1]), "layer": {"skirt": "skirt", "jacket": "torso", "hoodie": "torso", "corset": "torso", "choker": "hair"}[name]}
            for k, v in opts.items():
                d[k] = mat(v) if k in ("trim", "lace", "charm") else v
            ovs.append(d)
            continue
        # ("name", colour[, trim colour])
        pc = WL.P[o[0]]
        ovs.append({"layer": pc["layer"], "piece": pc, "ramp": mat(o[1]), "trim": mat(o[2]) if len(o) > 2 else mat(o[1])})
    look = {"body": body, "mats": mats, "overlays": ovs, "style": st, "bounce": bounce, "bust": bust}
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
