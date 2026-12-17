"""The town's buildings, seen from the front and a little above.

Each image is the footprint (tiles x 16 px) plus 2 px each side and 8 px on
top, so roofs can overhang and chimneys can poke up. The footprint starts at
(2, 8). The door sits on the bottom row of the footprint, at the door tile.
The roof covers the top 55% of the footprint (the game puts the name plank
there).
"""
from pal import *
from tiles import STONE, WOOD, GREEN
from props import BRASS, IRON, FIRE, CLOTH_W
from nature import LEAF, clump_canopy
import random

def R(h, d=2, l=3):
    return ramp(h, d, l)

class B:
    def __init__(s, tiles_w, tiles_h, door_tile_x):
        s.w, s.h = tiles_w * 16, tiles_h * 16
        s.im = new(s.w + 4, s.h + 8)
        s.ox, s.oy = 2, 8
        s.roof_h = int(round(s.h * 0.55))
        s.door_x = s.ox + door_tile_x * 16
        s.base_y = s.oy + s.h          # first row below the footprint

    def p(s, x, y, c):
        put(s.im, s.ox + x, s.oy + y, c)

    # ---------------------------------------------------------------- walls
    def wall(s, style, col, trim=None):
        s.wallcol = col
        r = R(col)
        t = R(trim) if trim else None
        top, bot = s.roof_h - 2, s.h
        for y in range(top, bot):
            for x in range(0, s.w):
                c = r[3]
                if style == "clapboard":
                    k = (y - top) % 4
                    c = r[4] if k == 0 else (r[2] if k == 3 else r[3])
                elif style == "stone":
                    row = (y - top) // 5
                    off = 4 if row % 2 else 0
                    k = (y - top) % 5
                    rng = (x + off) // 8 * 7 + row * 13
                    c = r[3] if rng % 3 else r[4]
                    if rng % 5 == 0:
                        c = r[2]
                    if k == 0:
                        c = r[1]
                    elif k == 1:
                        c = r[5] if (x + off) % 8 != 0 else r[1]
                    if (x + off) % 8 == 0:
                        c = r[1]
                elif style == "plaster":
                    c = r[4] if (x * 7 + y * 3) % 11 else r[3]
                elif style == "brick":
                    row = (y - top) // 3
                    off = 3 if row % 2 else 0
                    c = r[3] if ((x + off) // 6 + row) % 3 else r[2]
                    if (y - top) % 3 == 0 or (x + off) % 6 == 0:
                        c = r[1]
                elif style == "planks":
                    c = r[3] if x % 5 else r[1]
                    if x % 5 == 1:
                        c = r[4]
                s.p(x, y, c)
        if style == "plaster" and t:
            # timber frame: posts, a mid rail and braces
            for y in range(top, bot):
                for x in (0, 1, s.w - 2, s.w - 1) + tuple(range(s.w // 3, s.w // 3 + 2)) + tuple(range(2 * s.w // 3, 2 * s.w // 3 + 2)):
                    s.p(x, y, t[2] if x % 2 else t[3])
            mid = top + (bot - top) // 2 - 2
            for x in range(0, s.w):
                s.p(x, mid, t[3]); s.p(x, mid + 1, t[1])
        # ambient occlusion: a touch darker low on the wall
        for y in range(top, bot):
            f = (y - top) / max(1, bot - top)
            if f > 0.8:
                for x in range(0, s.w):
                    c = get(s.im, s.ox + x, s.oy + y)
                    s.p(x, y, mix(c, (40, 30, 50, 255), 0.1))
        # corner boards
        tr = R(s.trim if hasattr(s, "trim") else "6a4a30")
        for y in range(top, bot):
            s.p(0, y, tr[4]); s.p(1, y, tr[3]); s.p(s.w - 2, y, tr[2]); s.p(s.w - 1, y, tr[1])
        # stone foundation
        for y in range(bot - 4, bot):
            for x in range(0, s.w):
                k = (x + (y % 2) * 3) % 6
                c = STONE[3] if y < bot - 1 else STONE[1]
                if k == 0:
                    c = STONE[2]
                if y == bot - 4:
                    c = STONE[5]
                s.p(x, y, c)

    # ---------------------------------------------------------------- roofs
    def roof(s, col, style="shingle"):
        r = R(col, 3, 3)
        rh = s.roof_h
        for y in range(-2, rh):
            for x in range(-2, s.w + 2):
                yy = y + 2
                if style == "slate":
                    row, k = yy // 4, yy % 4
                    off = 3 if row % 2 else 0
                    c = r[3] if ((x + off) // 6 + row) % 3 else r[2]
                    if k == 0:
                        c = r[4]
                    if k == 3:
                        c = r[1]
                    if (x + off) % 6 == 0 and k != 0:
                        c = r[1]
                elif style == "thatch":
                    k = (x * 3 + yy * 7) % 5
                    c = r[3] if k else r[2]
                    if yy % 5 == 4:
                        c = r[1]
                    if yy % 5 == 0 and x % 3 == 0:
                        c = r[5]
                else:   # wood shingles
                    row, k = yy // 3, yy % 3
                    off = 2 if row % 2 else 0
                    sh = (x + off) // 4
                    c = r[3] if (sh * 5 + row * 3) % 4 else r[4]
                    if k == 2:
                        c = r[1]
                    if (x + off) % 4 == 0 and k != 2:
                        c = r[2]
                    if k == 0 and (x + off) % 4 == 1:
                        c = r[5]
                # nearer the ridge catches more light; toward the eave it darkens
                f = yy / max(1, rh + 2)
                i = r.index(c)
                if f < 0.18 and i < 6:
                    c = r[i + 1]
                elif f > 0.75 and i > 1:
                    c = r[i - 1]
                s.p(x, y, c)
        # barge boards down both ends of the roof
        tr = R(s.trim if hasattr(s, "trim") else "6a4a30")
        for y in range(-2, rh):
            s.p(-2, y, tr[4]); s.p(-1, y, tr[3])
            s.p(s.w, y, tr[2]); s.p(s.w + 1, y, tr[1])
        # ridge cap and eave fascia
        for x in range(-2, s.w + 2):
            s.p(x, -2, r[6]); s.p(x, -1, r[4])
            s.p(x, rh - 3, tr[4]); s.p(x, rh - 2, tr[3]); s.p(x, rh - 1, tr[1])
        # shadow cast on the wall under the eave
        for x in range(0, s.w):
            for y in (rh, rh + 1):
                c = get(s.im, s.ox + x, s.oy + y)
                if c[3]:
                    s.p(x, y, mix(c, (30, 20, 40, 255), 0.45 if y == rh else 0.22))

    def chimney(s, x, col="8a5a4a", h=12):
        r = R(col)
        h = max(h, 18)
        for y in range(-8, -8 + h):
            for xx in range(x, x + 8):
                c = r[3] if ((xx - x) + (y // 3) * 4) % 8 else r[2]
                if y % 3 == 0:
                    c = r[2]
                if xx == x:
                    c = r[4]
                if xx == x + 7:
                    c = r[1]
                s.p(xx, y, c)
        for xx in range(x - 1, x + 9):
            s.p(xx, -8, r[5]); s.p(xx, -7, r[2])
        for xx in range(x + 1, x + 7):
            s.p(xx, -8, IRON[1])
        # its shadow on the roof
        for y in range(-8 + h, -8 + h + 2):
            for xx in range(x, x + 9):
                c = get(s.im, s.ox + xx, s.oy + y)
                if c[3]:
                    s.p(xx, y, mix(c, (20, 14, 30, 255), 0.35))

    def dormer(s, x, col, lit=False):
        """A small gabled window sitting on the roof."""
        r = R(col, 3, 3)
        y0 = s.roof_h // 2 - 8
        for y in range(y0, y0 + 14):
            hw = min(8, 2 + (y - y0))
            for xx in range(x + 8 - hw, x + 8 + hw):
                c = r[4] if xx < x + 8 else r[2]
                if y >= y0 + 6:
                    c = R(s.wallcol)[4] if s.wallcol else CLOTH_W[4]
                s.p(xx, y, c)
        for xx in range(x, x + 16):
            s.p(xx, y0 + 6, r[1])
        for y in range(y0 + 8, y0 + 13):
            for xx in range(x + 4, x + 12):
                g = hexc("f8d070") if lit else hexc("2e4a6a")
                if (xx - x) + (y - y0) in (13, 14) and not lit:
                    g = hexc("6a9ac0")
                if xx == x + 8:
                    g = CLOTH_W[3]
                s.p(xx, y, g)
        for xx in range(x + 1, x + 15):
            s.p(xx, y0 + 14, r[0])

    # ---------------------------------------------------------------- openings
    def window(s, x, y, frame="e8e0d0", shutters=None, box=None, lit=False, w=12, h=12):
        fr = R(frame)
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                c = fr[4]
                inner = x + 1 < xx < x + w - 2 and y + 1 < yy < y + h - 2
                if inner:
                    # glass: dark with a diagonal glint
                    g = hexc("2e4a6a") if not lit else hexc("f8d070")
                    gl = hexc("6a9ac0") if not lit else hexc("fff0b0")
                    c = gl if (xx - x) + (yy - y) in (5, 6, 11) else g
                    if xx == x + w // 2 or yy == y + h // 2:
                        c = fr[3]
                if xx == x + w - 1 or yy == y + h - 1:
                    c = fr[2]
                s.p(xx, yy, c)
        if shutters:
            sr = R(shutters)
            for yy in range(y, y + h):
                for xx in (x - 4, x - 3, x - 2, x + w + 1, x + w + 2, x + w + 3):
                    c = sr[3] if (yy - y) % 3 else sr[2]
                    if xx in (x - 4, x + w + 1):
                        c = sr[4]
                    s.p(xx, yy, c)
        if box:
            for xx in range(x - 1, x + w + 1):
                s.p(xx, y + h, WOOD[4]); s.p(xx, y + h + 1, WOOD[2])
            rng = random.Random(x * 3 + y)
            for xx in range(x, x + w):
                if rng.random() < 0.8:
                    s.p(xx, y + h - 1, LEAF[4] if xx % 2 else LEAF[3])
                if xx % 3 == 1:
                    s.p(xx, y + h - 2, hexc(box))
                    s.p(xx, y + h - 1, shift(hexc(box), -1))

    def door(s, col="7a4a2a", wide=False, arch=False):
        r = R(col)
        w = 14 if not wide else 28
        x0 = s.door_x - s.ox + (1 if not wide else -6)
        h = 20
        y0 = s.h - 4 - h
        for y in range(y0 - 2, s.h - 3):
            for x in range(x0 - 2, x0 + w + 2):
                s.p(x, y, WOOD[2] if x in (x0 - 2, x0 + w + 1) or y == y0 - 2 else WOOD[3])
        for y in range(y0, s.h - 3):
            for x in range(x0, x0 + w):
                if arch and y < y0 + 3 and (x - x0 < 3 - (y - y0) or x0 + w - 1 - x < 3 - (y - y0)):
                    continue
                c = r[3] if (x - x0) % 4 else r[2]
                if (x - x0) % 4 == 1:
                    c = r[4]
                if y in (y0 + 5, y0 + 13):
                    c = r[1]
                s.p(x, y, c)
        kx = x0 + w - 3 if not wide else x0 + w // 2 + 1
        s.p(kx, y0 + 10, BRASS[5]); s.p(kx, y0 + 11, BRASS[2])
        if wide:
            for y in range(y0, s.h - 3):
                s.p(x0 + w // 2, y, r[1])
        # stone step
        for x in range(x0 - 3, x0 + w + 3):
            s.p(x, s.h - 3, STONE[5]); s.p(x, s.h - 2, STONE[3]); s.p(x, s.h - 1, STONE[2])

    def shrub(s, x, w=14):
        im = new(w + 2, 12)
        clump_canopy(im, [(w * 0.3, 7, 4.5), (w * 0.7, 7, 4.5), (w * 0.5, 5, 4)], LEAF, random.Random(x))
        im = selout(im)
        s.im.alpha_composite(im, (s.ox + x, s.oy + s.h - 12))

    def lantern(s, x, y):
        s.p(x, y, IRON[2]); s.p(x + 1, y, IRON[2])
        for yy in range(y + 1, y + 5):
            s.p(x, yy, BRASS[5]); s.p(x + 1, yy, BRASS[4])
        s.p(x, y + 5, IRON[2]); s.p(x + 1, y + 5, IRON[1])

    def done(s):
        return selout(s.im)

# ------------------------------------------------------------------ the seven buildings
def whitlock_barn():
    b = B(10, 8, 5)
    b.trim = "e8e0d0"
    b.wall("planks", "a8402e")
    b.roof("4a4650", "slate")
    # hay loft door and white trim
    lx = b.w // 2 - 8
    for y in range(b.roof_h + 2, b.roof_h + 14):
        for x in range(lx, lx + 16):
            c = hexc("3a2418") if (x - lx) % 4 else hexc("2a1810")
            b.p(x, y, c)
    for x in range(lx - 1, lx + 17):
        b.p(x, b.roof_h + 1, CLOTH_W[4]); b.p(x, b.roof_h + 14, CLOTH_W[3])
    for y in range(b.roof_h + 1, b.roof_h + 15):
        b.p(lx - 1, y, CLOTH_W[4]); b.p(lx + 16, y, CLOTH_W[3])
    for i in range(12):
        b.p(lx + 2 + i, b.roof_h + 2 + i, hexc("c8a050")) if i < 12 else None   # hay peeking out
    # big doors with the white X
    b.door("b8462e", wide=True)
    x0 = b.door_x - b.ox - 6
    y0 = b.h - 24
    for i in range(20):
        for xx in (x0 + int(i * 13 / 19), x0 + 13 - int(i * 13 / 19), x0 + 14 + int(i * 13 / 19), x0 + 27 - int(i * 13 / 19)):
            b.p(xx, y0 + i, CLOTH_W[4])
    for x in range(x0, x0 + 28):
        b.p(x, y0, CLOTH_W[5]); b.p(x, y0 + 19, CLOTH_W[3])
    b.window(10, b.roof_h + 8, "e8e0d0", box=None)
    b.window(b.w - 22, b.roof_h + 8, "e8e0d0")
    b.lantern(x0 - 6, b.roof_h + 6)
    return b.done()

def ostby_house():
    b = B(7, 7, 3)
    b.trim = "f4ece0"
    b.wall("clapboard", "e8d4a8")
    b.roof("8a5a36")
    b.dormer(b.w // 2 - 8, "8a5a36")
    b.chimney(b.w - 24, "9a5a48")
    b.shrub(-1, 12)
    b.window(10, b.roof_h + 6, "f4ece0", shutters="5a8a4a", box="f0d040")
    b.window(b.w - 22, b.roof_h + 6, "f4ece0", shutters="5a8a4a", box="e86a8a")
    b.door("6a8a4a")
    return b.done()

def strand_smithy():
    b = B(8, 7, 3)
    b.trim = "4a3a30"
    b.wall("stone", "7a7a88")
    b.roof("3e3e4c", "slate")
    b.chimney(b.w - 26, "6a6a78", 14)
    b.chimney(8, "6a6a78", 10)
    b.window(b.w - 24, b.roof_h + 6, "4a4a58", lit=True)
    b.door("4a3a30", arch=True)
    # a horseshoe over the door and a hanging sign bracket
    hx = b.door_x - b.ox + 6
    for (x, y) in ((0, 0), (1, -1), (2, -1), (3, 0), (0, 1), (3, 1)):
        b.p(hx + x, b.h - 29 + y, IRON[5])
    return b.done()

def varga_tailoring():
    b = B(8, 7, 3)
    b.trim = "5a3a3a"
    b.wall("plaster", "ecd2d6", "5a3a3a")
    b.roof("7a3a6a")
    b.dormer(18, "7a3a6a", lit=True)
    b.chimney(b.w - 22, "8a5a5a")
    # big display window with a dress on a form
    wx, wy = b.w - 40, b.roof_h + 5
    b.window(wx, wy, "f4e8e0", w=28, h=18)
    for y in range(wy + 4, wy + 16):
        hw = 2 if y < wy + 9 else 2 + (y - wy - 9) // 2
        for x in range(wx + 14 - hw, wx + 14 + hw):
            b.p(x, y, hexc("c04a6a") if x < wx + 14 else hexc("a03a58"))
    b.p(wx + 13, wy + 3, hexc("e8c8a8")); b.p(wx + 14, wy + 3, hexc("c8a888"))
    # striped awning over the display
    for y in range(wy - 4, wy):
        for x in range(wx - 2, wx + 30):
            c = hexc("f4ece0") if (x // 3) % 2 else hexc("8a3a7a")
            if y == wy - 1:
                c = shift(c, -1)
            b.p(x, y, c)
    for x in range(wx - 2, wx + 30, 3):
        b.p(x, wy, hexc("8a3a7a"))
    b.door("5a2a4a")
    return b.done()

def the_lantern():
    b = B(11, 8, 5)
    b.trim = "5a3a24"
    b.wall("plaster", "e8d0a0", "5a3a24")
    b.roof("9a4a2a")
    b.dormer(36, "9a4a2a", lit=True)
    b.dormer(b.w - 60, "9a4a2a", lit=True)
    b.chimney(14, "8a5040", 12)
    b.chimney(b.w - 26, "8a5040", 14)
    for wx in (8, 34, b.w - 52, b.w - 24):
        b.window(wx, b.roof_h + 7, "f4ece0", lit=True, box="e8a040" if wx in (8, b.w - 24) else None)
    b.door("6a3a1e")
    # the big hanging lantern by the door
    lx = b.door_x - b.ox + 18
    for x in range(lx, lx + 6):
        b.p(x, b.roof_h + 3, IRON[2])
    for y in range(b.roof_h + 4, b.roof_h + 12):
        for x in range(lx + 2, lx + 7):
            c = BRASS[5] if 2 < y - b.roof_h < 11 else IRON[2]
            if x in (lx + 2, lx + 6):
                c = IRON[2]
            b.p(x, y, c)
    b.p(lx + 4, b.roof_h + 7, BRASS[6])
    # barrels by the wall
    for bx in (b.w - 10,):
        for y in range(b.h - 12, b.h - 3):
            for x in range(bx, bx + 8):
                c = WOOD[4] if x < bx + 3 else (WOOD[3] if x < bx + 6 else WOOD[2])
                if y in (b.h - 10, b.h - 5):
                    c = IRON[3]
                b.p(x, y, c)
    return b.done()

def schoolhouse():
    b = B(7, 6, 3)
    b.trim = "3e5a8a"
    b.wall("clapboard", "f0ece4")
    b.roof("3e5a8a")
    # bell tower on the ridge
    cx = b.w // 2 - 5
    for y in range(-8, 4):
        for x in range(cx, cx + 10):
            c = hexc("f4f0e8") if x < cx + 7 else hexc("c8c0b8")
            if -5 <= y <= 1 and cx + 2 <= x <= cx + 7:
                c = hexc("2a2030")
            b.p(x, y, c)
    for x in range(cx - 1, cx + 11):
        b.p(x, -8, hexc("3e5a8a")); b.p(x, -7, hexc("2e4470"))
    b.p(cx + 4, -2, BRASS[5]); b.p(cx + 5, -2, BRASS[4]); b.p(cx + 4, -1, BRASS[3]); b.p(cx + 5, -1, BRASS[3])
    b.window(9, b.roof_h + 5, "e8e0d0", shutters="3e5a8a")
    b.window(b.w - 21, b.roof_h + 5, "e8e0d0", shutters="3e5a8a")
    b.door("a83a2e")
    return b.done()

def reeves_house():
    b = B(7, 6, 3)
    b.trim = "e8dcc8"
    b.wall("brick", "b06a4a")
    b.roof("5a4434")
    b.shrub(b.w - 14, 12)
    b.chimney(10, "8a4a3a")
    b.window(9, b.roof_h + 5, "f4ece0", box="f08a50")
    b.window(b.w - 21, b.roof_h + 5, "f4ece0", box="f0d050")
    b.door("3a4a6a")
    return b.done()

BUILDINGS = {
    "building_whitlock_barn": (whitlock_barn, "Whitlock Barn", (10, 8)),
    "building_ostby_house": (ostby_house, "Ostby House", (7, 7)),
    "building_strand_smithy": (strand_smithy, "Strand Smithy", (8, 7)),
    "building_varga_tailoring": (varga_tailoring, "Varga Tailoring", (8, 7)),
    "building_the_lantern": (the_lantern, "The Lantern", (11, 8)),
    "building_schoolhouse": (schoolhouse, "Schoolhouse", (7, 6)),
    "building_reeves_house": (reeves_house, "Reeve's House", (7, 6)),
}
