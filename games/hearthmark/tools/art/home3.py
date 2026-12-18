"""
Cottage interiors, third take (12-18 morning). Alex: "The inside of the home
is ugly."

What was wrong and what this file does about it:
  * The back wall was one short strip, so rooms read as a floor with no wall.
    The back wall is now two tiles tall (wall_upper sits above the old wall
    row): ceiling edge, a timber beam, plaster, a chair rail, wainscot and a
    skirting board. Windows have curtains and sit up on the plaster.
  * The furniture was flat boxes floating mid-room. Every piece here is drawn
    as an object with a lit top, a shaded front and a clear silhouette:
    bed (head + foot) with a patchwork quilt, table with a jug and bread,
    spindle chair, wing armchair, nightstand with a candle, kitchen hutch
    with plates, a wall shelf, a braided rag rug, a framed painting.
  * rooms.gd home() now lays a home out in corners like a real cottage:
    kitchen against the back wall on the left, the hearth in the middle with
    the armchair and rug in front of it, the bed in the back right corner,
    the table and chairs in the front left.

All pieces are lit from the top left, no soft pixels, a small palette each.
Preview: python3 home3.py -> /tmp/home3.png
"""
from pal import hexc, mix, new, put, get, selout
from ground import P

OAK = P("24160e", "3e2616", "5a3820", "76502e", "92683c", "ae844e", "c8a066")
LINEN = P("5e564c", "857c70", "aaa090", "cbc2ae", "e6dfcc", "f8f4e6")
RED_Q = P("3e1614", "6a2620", "963a2e", "b8553e", "d47a5a")
BLUE_Q = P("1a2438", "2a3c58", "40597c", "5f7c9e", "88a4c0")
MUST_Q = P("4a3412", "765618", "a07c2a", "c49e44", "dcc070")
GREEN_U = P("17261c", "24402a", "33583a", "467350", "5e9068")
IRON = P("1c1a1c", "2e2c30", "46444a", "625f66", "85828a")
BRASS = P("4a3410", "7a5a1c", "a8802e", "cca448", "ecd078")
CERAMIC = P("2a3a5a", "4a6490", "c8ccd0", "e4e6e8", "f8f8f6")
WAX = P("a89878", "d8cca8", "f4ecd4")
FLAME = P("c84a14", "f09a2a", "fde488")
GLASS = P("2e4a62", "4a6e8a", "6e94ae", "9cbcd0", "cce0ea")
PLASTER = P("7e6a58", "9a846c", "b49c80", "c8b294", "d8c4a6")
PANEL = P("2e1c12", "46301e", "5e4228", "765434", "8e6844")
CAP = P("140e0a", "241a14", "3a2a1e", "54402e", "6e563e")
VOID = hexc("0e0a08")
OUT = hexc("22140c")


def rect(im, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(im, x, y, c)


# ------------------------------------------------------------------ walls

def wall_lower():
    """The old wall row: plaster, chair rail, wainscot boards, skirting."""
    im = new(16, 16)
    for x in range(16):
        for y in range(0, 6):
            put(im, x, y, PLASTER[3])
        put(im, x, 6, PANEL[4])                       # chair rail, lit top
        put(im, x, 7, PANEL[1])                       # its shadow
        for y in range(8, 14):
            put(im, x, y, PANEL[3] if x % 4 else PANEL[2])   # tongue-and-groove boards
        put(im, x, 8, PANEL[3] if x % 4 else PANEL[2])
        put(im, x, 14, PANEL[4]); put(im, x, 15, PANEL[0])   # skirting
    for x in (1, 5, 9, 13):
        put(im, x, 8, PANEL[4])                       # light catching each board's top
    return im


def wall_upper():
    """The tile above the old wall row: the top of the wall (seen from above)
    with the dark beyond, a timber beam, then plaster."""
    im = new(16, 16)
    for x in range(16):
        put(im, x, 0, CAP[1]); put(im, x, 1, CAP[3]); put(im, x, 2, CAP[4])
        put(im, x, 3, OAK[2]); put(im, x, 4, OAK[3]); put(im, x, 5, OAK[1])   # beam
        for y in range(6, 16):
            put(im, x, y, PLASTER[3] if y > 6 else PLASTER[2])
    for x in range(16):
        if x % 7 == 2:
            put(im, x, 4, OAK[2])                     # adze marks on the beam
    return im


def side_upper(left):
    """Above a back corner: the side wall's top runs up to meet the ceiling edge."""
    im = new(16, 16)
    for y in range(16):
        for x in range(16):
            d = (15 - x) if left else x
            if d >= 6:
                c = VOID
            elif d == 0:
                c = CAP[0]
            elif d == 1:
                c = CAP[4] if left else CAP[3]
            else:
                c = CAP[2] if (y + d) % 5 else CAP[1]
            put(im, x, y, c)
    for x in range(16):
        d = (15 - x) if left else x
        if d < 6:
            put(im, x, 0, CAP[1]); put(im, x, 1, CAP[3])
    return im


# ------------------------------------------------------------------ bed

def patch(im, x0, y0, x1, y1, ox=0, oy=0):
    """Patchwork quilt: 4 x 4 squares in three colours, stitched, lit top-left."""
    cols = [RED_Q, MUST_Q, BLUE_Q, MUST_Q, RED_Q, BLUE_Q]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            i = ((x - x0 + ox) // 4 + (y - y0 + oy) // 4 * 2) % 6
            r = cols[i]
            lx, ly = (x - x0 + ox) % 4, (y - y0 + oy) % 4
            c = r[2]
            if ly == 0 or lx == 0:
                c = r[3]
            if ly == 3:
                c = r[1]
            put(im, x, y, c)


def bed_head():
    """16 x 22: headboard rising against the wall, pillow, folded sheet, quilt."""
    im = new(16, 22)
    # posts with round knobs
    for x in (0, 15):
        for y in range(1, 22):
            put(im, x, y, OAK[4] if x == 0 else OAK[2])
        put(im, x, 0, OAK[5] if x == 0 else OAK[3])
    put(im, 0, 0, OAK[5]); put(im, 1, 0, OAK[4]); put(im, 14, 0, OAK[3]); put(im, 15, 0, OAK[2])
    # headboard panel with an arched top rail
    for x in range(1, 15):
        top = 2 if 4 <= x <= 11 else 3
        put(im, x, top, OAK[5])
        for y in range(top + 1, 8):
            put(im, x, y, OAK[3] if x % 5 else OAK[2])
        put(im, x, 8, OAK[1])
    put(im, 3, 2, OAK[4]); put(im, 12, 2, OAK[4])
    # pillow: plump, lit top-left
    for y in range(9, 14):
        for x in range(2, 14):
            if (x in (2, 13)) and y in (9, 13):
                continue
            c = LINEN[4]
            if y == 9 or x == 2:
                c = LINEN[5]
            if y == 13 or x == 13:
                c = LINEN[2]
            if y == 12 and 3 < x < 13:
                c = LINEN[3]
            put(im, x, y, c)
    put(im, 7, 11, LINEN[3]); put(im, 8, 11, LINEN[3])          # a dent where a head goes
    # bed frame sides
    for y in range(9, 22):
        put(im, 1, y, OAK[3]); put(im, 14, y, OAK[1])
    # sheet folded over the quilt
    for x in range(2, 14):
        put(im, x, 14, LINEN[5]); put(im, x, 15, LINEN[4]); put(im, x, 16, LINEN[2])
    patch(im, 2, 17, 13, 21)
    return im


def bed_foot():
    """16 x 16: the rest of the quilt, its fold hanging over, a low footboard."""
    im = new(16, 16)
    for y in range(0, 16):
        put(im, 1, y, OAK[3]); put(im, 14, y, OAK[1])
    for x in (0, 15):
        for y in range(0, 16):
            put(im, x, y, OAK[4] if x == 0 else OAK[2])
    patch(im, 2, 0, 13, 9, oy=1)
    # the quilt's edge falling over the end of the mattress
    for x in range(2, 14):
        r = [RED_Q, MUST_Q, BLUE_Q][(x // 4) % 3]
        put(im, x, 10, r[2]); put(im, x, 11, r[1])
    # footboard
    for x in range(0, 16):
        put(im, x, 12, OAK[5]); put(im, x, 13, OAK[4]); put(im, x, 14, OAK[3]); put(im, x, 15, OAK[1])
    put(im, 0, 12, OAK[6]); put(im, 15, 12, OAK[3])
    return im


# ------------------------------------------------------------------ table, chairs

def table():
    """16 x 20: a plank table seen from the front and above, with a jug and bread."""
    im = new(16, 20)
    for y in range(6, 13):
        for x in range(0, 16):
            c = OAK[4]
            if y == 6:
                c = OAK[5]
            elif y in (9,):
                c = OAK[3]                           # joint between the top's two planks
            put(im, x, y, c)
    for x in (4, 11):
        put(im, x, 7, OAK[3])                        # grain
    put(im, 12, 10, OAK[3]); put(im, 13, 10, OAK[3])
    for x in range(0, 16):
        put(im, x, 13, OAK[2]); put(im, x, 14, OAK[1])   # front edge and apron
    put(im, 0, 6, OAK[4]); put(im, 15, 6, OAK[3])
    for y in range(15, 20):
        for (x, c) in ((1, OAK[3]), (2, OAK[2]), (13, OAK[3]), (14, OAK[2])):
            put(im, x, y, c)
    # jug: blue and white ceramic
    for y in range(1, 9):
        w = 2 if y < 3 else 3
        for x in range(4 - (w - 2), 5 + w - 1):
            c = CERAMIC[3] if x <= 4 else CERAMIC[2]
            if y in (5,):
                c = CERAMIC[1]
            put(im, x, y, c)
    put(im, 3, 1, CERAMIC[4]); put(im, 7, 4, CERAMIC[2]); put(im, 7, 5, CERAMIC[2]); put(im, 6, 3, CERAMIC[2])
    put(im, 3, 3, CERAMIC[4])
    # bread on a board
    for x in range(8, 14):
        put(im, x, 9, OAK[5]); put(im, x, 10, OAK[2])
    for y in range(6, 9):
        for x in range(9, 13):
            c = MUST_Q[3] if y == 6 else MUST_Q[2]
            if x == 12 or y == 8:
                c = MUST_Q[1]
            put(im, x, y, c)
    put(im, 9, 6, MUST_Q[4]); put(im, 10, 6, MUST_Q[4])
    put(im, 10, 7, MUST_Q[1]); put(im, 11, 7, MUST_Q[3])          # a scored crust
    return selout(im)


def chair():
    """16 x 24: a spindle-back chair, back to the wall, seat facing you."""
    im = new(16, 24)
    for y in range(1, 23):
        put(im, 3, y, OAK[4]); put(im, 12, y, OAK[2])          # back posts become back legs
    for x in range(3, 13):
        put(im, x, 1, OAK[5]); put(im, x, 2, OAK[3])           # top rail
    for x in (5, 7, 8, 10):
        for y in range(3, 11):
            put(im, x, y, OAK[3] if x < 8 else OAK[2])         # spindles
    for y in range(11, 15):
        for x in range(2, 14):
            c = OAK[4] if y == 11 else OAK[3]
            if y == 14:
                c = OAK[1]
            put(im, x, y, c)
    put(im, 2, 11, OAK[5])
    for y in range(15, 23):
        put(im, 3, y, OAK[3]); put(im, 12, y, OAK[1])
        put(im, 4, y, OAK[2] if y > 17 else OAK[3]); put(im, 11, y, OAK[1] if y > 17 else OAK[2])
    for x in range(4, 12):
        put(im, x, 19, OAK[2])                                  # stretcher
    return selout(im)


def armchair():
    """16 x 22: a wing armchair in green wool, by the fire."""
    im = new(16, 22)
    g = GREEN_U
    # back and wings
    for y in range(1, 12):
        for x in range(2, 14):
            if y == 1 and x in (2, 13):
                continue
            c = g[3]
            if y < 3:
                c = g[4]
            if x in (2, 3) and y > 2:
                c = g[2]
            if x in (12, 13):
                c = g[1]
            put(im, x, y, c)
    for y in range(4, 11):
        put(im, 7, y, g[2]) if y % 3 == 0 else None           # buttons down the back
        put(im, 8, y, g[2]) if y % 3 == 0 else None
    # arms
    for y in range(8, 17):
        for x in (0, 1, 14, 15):
            c = g[4] if x == 0 else g[3] if x == 1 else g[2] if x == 14 else g[1]
            if y == 8:
                c = g[4] if x < 8 else g[3]
            put(im, x, y, c)
    # seat cushion
    for y in range(11, 15):
        for x in range(2, 14):
            c = g[4] if y == 11 else g[3]
            if y == 14:
                c = g[1]
            put(im, x, y, c)
    # skirt and feet
    for y in range(15, 19):
        for x in range(1, 15):
            put(im, x, y, g[2] if x < 12 else g[1])
    for x in range(1, 15):
        put(im, x, 18, g[1])
    for (x, c) in ((2, OAK[3]), (3, OAK[2]), (12, OAK[2]), (13, OAK[1])):
        put(im, x, 19, c); put(im, x, 20, c)
    # a knitted throw over one arm
    for y in range(8, 15):
        put(im, 14, y, MUST_Q[3] if y % 2 else MUST_Q[2]); put(im, 15, y, MUST_Q[1])
    put(im, 13, 9, MUST_Q[3]); put(im, 13, 10, MUST_Q[2])
    return selout(im)


def nightstand():
    """16 x 20: a small cabinet with a drawer, a candle and a book on top."""
    im = new(16, 20)
    for y in range(8, 19):
        for x in range(3, 13):
            c = OAK[3]
            if y == 8:
                c = OAK[5]
            elif x == 3:
                c = OAK[4]
            elif x == 12:
                c = OAK[2]
            put(im, x, y, c)
    for x in range(4, 12):
        put(im, x, 12, OAK[1])                                 # drawer line
        put(im, x, 16, OAK[2])
    put(im, 7, 10, BRASS[4]); put(im, 8, 10, BRASS[2])           # knob
    put(im, 4, 19, OAK[1]); put(im, 11, 19, OAK[1])
    # candle in a brass dish
    for x in range(4, 8):
        put(im, x, 7, BRASS[3] if x < 6 else BRASS[2])
    for y in range(3, 7):
        put(im, 5, y, WAX[2]); put(im, 6, y, WAX[1])
    put(im, 5, 2, FLAME[1]); put(im, 5, 1, FLAME[2]); put(im, 6, 2, FLAME[0])
    # a book lying flat
    for x in range(8, 12):
        put(im, x, 6, BLUE_Q[3]); put(im, x, 7, LINEN[4])
    put(im, 11, 7, BLUE_Q[1])
    return selout(im)


# ------------------------------------------------------------------ kitchen

def hutch():
    """16 x 32: a kitchen dresser. Plates and cups on open shelves above, a
    cupboard below."""
    im = new(16, 32)
    for y in range(0, 31):
        for x in range(0, 16):
            c = OAK[2]
            if x == 0:
                c = OAK[4]
            elif x == 15:
                c = OAK[1]
            put(im, x, y, c)
    for x in range(0, 16):
        put(im, x, 0, OAK[5]); put(im, x, 1, OAK[4])             # crown
    rect(im, 1, 2, 14, 15, OAK[1])                               # the dark back of the shelves
    for sy in (7, 15):
        for x in range(1, 15):
            put(im, x, sy, OAK[4])
    # plates stood up on the top shelf
    for cx in (3, 8, 12):
        for y in range(2, 7):
            for x in range(cx - 2, cx + 2):
                if (x in (cx - 2, cx + 1)) and y in (2, 6):
                    continue
                c = CERAMIC[3]
                if x == cx - 2 or y == 2:
                    c = CERAMIC[4]
                if x == cx + 1 or y == 6:
                    c = CERAMIC[2]
                if (x, y) in ((cx - 1, 4), (cx, 4)):
                    c = CERAMIC[1]
                put(im, x, y, c)
    # cups and a jar on the second shelf
    for cx in (2, 5):
        rect(im, cx, 11, cx + 1, 14, CERAMIC[3]); put(im, cx + 1, 12, CERAMIC[2]); put(im, cx + 1, 14, CERAMIC[2])
        put(im, cx, 11, CERAMIC[4])
    for y in range(9, 15):
        for x in range(9, 13):
            c = MUST_Q[3] if x < 11 else MUST_Q[2]
            if y == 9:
                c = OAK[4]
            put(im, x, y, c)
    put(im, 9, 10, MUST_Q[4])
    # worktop and cupboard
    for x in range(0, 16):
        put(im, x, 16, OAK[6]); put(im, x, 17, OAK[4]); put(im, x, 18, OAK[1])
    for y in range(19, 30):
        for x in range(1, 15):
            c = OAK[3]
            if x in (1, 8):
                c = OAK[4]
            if x in (7, 14):
                c = OAK[1]
            if y in (19, 29):
                c = OAK[2]
            put(im, x, y, c)
    put(im, 6, 24, BRASS[4]); put(im, 9, 24, BRASS[4])
    for x in range(0, 16):
        put(im, x, 30, OAK[1])
    put(im, 1, 31, OAK[1]); put(im, 14, 31, OAK[1])
    return selout(im)


def wall_shelf():
    """16 x 24 (top rows only): a shelf on the plaster with jars and a bunch
    of drying herbs. Hung on the back wall row."""
    im = new(16, 24)
    for x in range(0, 16):
        put(im, x, 8, OAK[5]); put(im, x, 9, OAK[2])
    put(im, 2, 10, OAK[2]); put(im, 13, 10, OAK[2]); put(im, 2, 11, OAK[1]); put(im, 13, 11, OAK[1])   # brackets
    # jars
    for (x0, col) in ((1, MUST_Q), (5, RED_Q)):
        for y in range(3, 8):
            for x in range(x0, x0 + 3):
                c = col[3] if x == x0 else col[2]
                if y == 3:
                    c = LINEN[4]                          # cloth tied over the top
                put(im, x, y, c)
        put(im, x0 + 1, 2, LINEN[3])
    # a crock
    for y in range(4, 8):
        for x in range(9, 13):
            put(im, x, y, CERAMIC[3] if x < 11 else CERAMIC[2])
    put(im, 9, 4, CERAMIC[4]); put(im, 10, 6, CERAMIC[1]); put(im, 11, 6, CERAMIC[1])
    # herbs hanging under the shelf
    for (x, ln) in ((6, 5), (8, 6), (10, 4)):
        put(im, x, 10, BRASS[3])
        for y in range(11, 11 + ln):
            put(im, x + (1 if y > 13 and x == 8 else 0), y, GREEN_U[3] if y % 2 else GREEN_U[2])
    put(im, 5, 13, GREEN_U[3]); put(im, 9, 14, GREEN_U[2]); put(im, 11, 13, GREEN_U[3])
    return selout(im)


# ------------------------------------------------------------------ on the walls and floor

def window():
    """16 x 28, hung on the back wall row: a four-pane window up on the plaster
    with curtains drawn back and a sill (rows 18-27 are left clear)."""
    im = new(16, 28)
    # frame
    rect(im, 2, 2, 13, 16, OAK[3])
    for x in range(2, 14):
        put(im, x, 2, OAK[4])
    # glass: sky, lighter at the top, cross bars
    for y in range(3, 16):
        for x in range(3, 13):
            c = GLASS[3] if y < 7 else GLASS[2] if y < 12 else GLASS[1]
            if x in (7, 8) or y == 9:
                c = OAK[4] if (y == 9 and x not in (7, 8)) or y < 9 else OAK[3]
            put(im, x, y, c)
    for (x, y) in ((4, 4), (5, 4), (4, 5), (10, 10), (11, 11)):
        put(im, x, y, GLASS[4])                               # light on the glass
    # sill
    for x in range(1, 15):
        put(im, x, 17, OAK[5]); put(im, x, 18, OAK[2])
    # curtains tied back
    for (x0, x1, lit) in ((0, 3, True), (12, 15, False)):
        for y in range(0, 17):
            narrow = 7 <= y <= 9                              # tied at the middle
            for x in range(x0, x1 + 1):
                if narrow and ((lit and x == x1) or (not lit and x == x0)):
                    continue
                c = RED_Q[3] if (x - x0) % 2 == 0 else RED_Q[2]
                if not lit:
                    c = RED_Q[2] if (x - x0) % 2 == 0 else RED_Q[1]
                put(im, x, y, c)
        for x in range(x0, x1 + 1):
            put(im, x, 8, MUST_Q[3])                          # the tie
    for x in range(0, 16):
        put(im, x, 0, OAK[2])                                 # curtain rail
    put(im, 0, 0, BRASS[3]); put(im, 15, 0, BRASS[2])
    return im


def painting():
    """16 x 26, hung on the back wall row: a gilt frame round a little valley
    landscape (rows 14-25 left clear)."""
    im = new(16, 26)
    rect(im, 1, 1, 14, 13, BRASS[3])
    for x in range(1, 15):
        put(im, x, 1, BRASS[4]); put(im, x, 13, BRASS[1])
    for y in range(1, 14):
        put(im, 1, y, BRASS[4]); put(im, 14, y, BRASS[1])
    sky = [hexc("9cc4dc"), hexc("bcd8e4")]
    for y in range(3, 12):
        for x in range(3, 13):
            if y < 6:
                c = sky[1] if y == 3 else sky[0]
            elif y < 8:
                c = GREEN_U[3] if x < 9 else GREEN_U[2]           # far hills
            else:
                c = hexc("7aa04a") if y < 10 else hexc("5a8a3a")
            put(im, x, y, c)
    for x in range(4, 9):
        put(im, x, 6, GREEN_U[4])
    put(im, 10, 4, FLAME[2])                                       # the sun
    put(im, 5, 8, OAK[2]); put(im, 5, 7, GREEN_U[2]); put(im, 4, 7, GREEN_U[3]); put(im, 6, 7, GREEN_U[1])   # a tree
    put(im, 9, 9, RED_Q[3]); put(im, 10, 9, RED_Q[2]); put(im, 9, 8, OAK[1]); put(im, 10, 8, OAK[1])   # a cottage
    put(im, 7, 0, BRASS[2]); put(im, 8, 0, BRASS[2])                # the hook
    return im


def rag_rug():
    """32 x 16: an oval braided rag rug, rings of muted colours."""
    im = new(32, 16)
    rings = [RED_Q[2], MUST_Q[2], BLUE_Q[3], RED_Q[3], MUST_Q[3], BLUE_Q[2], RED_Q[2], LINEN[3]]
    for y in range(16):
        for x in range(32):
            nx, ny = (x + 0.5 - 16) / 15.5, (y + 0.5 - 8) / 7.5
            d = (nx * nx + ny * ny) ** 0.5
            if d > 1.0:
                continue
            ring = int((1 - d) * 7.5)
            c = rings[min(ring, 7)]
            if (x + y * 2) % 4 == 0 and d > 0.15:
                c = mix(c, OUT, 0.25)                         # the braid's twist
            if d > 0.9 and ny > 0.2:
                c = mix(c, OUT, 0.35)                         # thickness on the near edge
            put(im, x, y, c)
    return im


def all_home():
    return {
        "prop_bed": (bed_head(), "bed, head end (patchwork quilt)"),
        "prop_bed_foot": (bed_foot(), "bed, foot end"),
        "furniture_table": (table(), "table with a jug and bread"),
        "furniture_chair": (chair(), "spindle-back chair"),
        "furniture_armchair": (armchair(), "wing armchair by the fire"),
        "furniture_nightstand": (nightstand(), "nightstand with a candle"),
        "furniture_hutch": (hutch(), "kitchen dresser with plates"),
        "furniture_shelf": (wall_shelf(), "wall shelf with jars and herbs"),
        "furniture_window": (window(), "window with curtains, back wall"),
        "furniture_painting": (painting(), "framed painting, back wall"),
        "furniture_ragrug": (rag_rug(), "braided rag rug"),
        "furniture_hearth": (hearth(), "stone fireplace built into the back wall, mantel, fire, kettle"),
    }


if __name__ == "__main__":
    from PIL import Image
    pieces = all_home()
    order = ["prop_bed", "prop_bed_foot", "furniture_table", "furniture_chair", "furniture_armchair", "furniture_nightstand",
             "furniture_hutch", "furniture_shelf", "furniture_window", "furniture_painting", "furniture_ragrug"]
    c = Image.new("RGBA", (sum(pieces[k][0].width + 4 for k in order) + 4 + 40, 40), (120, 84, 54, 255))
    x = 4
    for k in order:
        im = pieces[k][0]
        c.alpha_composite(im, (x, 36 - im.height))
        x += im.width + 4
    w = Image.new("RGBA", (16, 32))
    w.alpha_composite(wall_upper(), (0, 0)); w.alpha_composite(wall_lower(), (0, 16))
    c.alpha_composite(w, (x, 4)); c.alpha_composite(w, (x + 16, 4))
    c.resize((c.width * 5, c.height * 5), Image.NEAREST).save("/tmp/home3.png")
    print("wrote /tmp/home3.png")


# ------------------------------------------------------------------ floor

FLOOR_OAK = P("2c1b10", "3f2817", "53361f", "654328", "73502f", "805a35", "8e663d", "a07848")


def wide_boards(seed=7, pal=FLOOR_OAK, plank=7):
    """64 x 64 seamless: wide cottage floorboards, 7 px (half a tile) across.
    Joints are a single mid-dark line, not black, so the floor stays calm
    under the furniture; each board has its own tone, long soft grain
    streaks and now and then a knot or a pair of nail heads at a joint."""
    import random
    N = 64
    rng = random.Random(seed)
    im = new(N, N)
    rows = N // plank + (1 if N % plank else 0)
    heights = [plank] * (N // plank)
    rest = N - sum(heights)
    i = 0
    while rest > 0:
        heights[i % len(heights)] += 1
        rest -= 1
        i += 2
    y0 = 0
    tones = [pal[4], mix(pal[4], pal[5], 0.5), pal[5], mix(pal[4], pal[5], 0.25)]
    for h in heights:
        start = rng.randrange(N)
        x = start
        while x - start < N:
            left = start + N - x
            ln = rng.randint(30, 64)
            if ln > left or left - ln < 24:
                ln = left
            tone = rng.choice(tones)
            for i in range(ln):
                for j in range(h):
                    put(im, (x + i) % N, y0 + j, tone)
                put(im, (x + i) % N, y0 + h - 1, pal[2])                     # the gap under the board
            for j in range(h - 1):
                put(im, x % N, y0 + j, pal[2])                              # end joint
            put(im, (x + 1) % N, y0 + 1, pal[3]); put(im, (x + 1) % N, y0 + h - 3, pal[3])   # nail heads
            for _ in range(rng.choice((1, 2, 2))):                           # grain streaks
                gy = y0 + rng.randint(1, h - 3)
                gx = x + rng.randint(2, max(3, ln - 14))
                for i in range(rng.randint(6, 13)):
                    if gx + i < x + ln:
                        put(im, (gx + i) % N, gy, mix(tone, pal[3], 0.5))
            if rng.random() < 0.25 and ln > 20:                              # a knot
                kx, ky = x + rng.randint(6, ln - 6), y0 + rng.randint(2, h - 3)
                put(im, kx % N, ky, pal[3]); put(im, (kx + 1) % N, ky, pal[2])
                put(im, (kx - 1) % N, ky, mix(tone, pal[3], 0.5)); put(im, (kx + 2) % N, ky, mix(tone, pal[3], 0.5))
            x += ln
        y0 += h
    return im


STONE_H = P("2c2622", "443a32", "5c5046", "75675a", "8e7f70", "a89888", "c0b09e")
FIRE = P("5a1408", "a8320e", "e06a1a", "f8a83a", "fde49a")


def hearth():
    """24 x 40: a stone fireplace built into the back wall. The chimney breast
    runs up the plaster, an oak mantel with a clock and a candle, a sooty
    opening with a log fire and a kettle on the hook, a stone hearth slab."""
    im = new(24, 40)
    # chimney breast: rough stones, lit on the left
    import random
    rng = random.Random(5)
    for y in range(0, 37):
        for x in range(2, 22):
            row = y // 4
            off = 3 if row % 2 else 0
            c = STONE_H[3] if (x + off) // 6 % 2 else STONE_H[4]
            if (x + off) % 6 == 0 or y % 4 == 3:
                c = STONE_H[2]
            if x == 2:
                c = STONE_H[5]
            if x == 21:
                c = STONE_H[1]
            put(im, x, y, c)
    for _ in range(14):
        x, y = rng.randrange(3, 21), rng.randrange(0, 18)
        if get(im, x, y) in (STONE_H[3], STONE_H[4]) and get(im, x, y - 1) == STONE_H[2]:
            put(im, x, y, STONE_H[5])                         # light on a stone's top edge
    # mantel
    for x in range(0, 24):
        put(im, x, 17, OAK[5]); put(im, x, 18, OAK[4]); put(im, x, 19, OAK[2])
    put(im, 0, 19, OAK[1]); put(im, 23, 19, OAK[1])
    # clock and candle on the mantel
    for y in range(11, 17):
        for x in range(4, 9):
            put(im, x, y, OAK[3] if x < 8 else OAK[2])
    for y in range(12, 15):
        for x in range(5, 8):
            put(im, x, y, LINEN[4])
    put(im, 6, 13, OAK[1]); put(im, 6, 12, OAK[1]); put(im, 7, 13, OAK[1])
    put(im, 4, 11, OAK[4]); put(im, 5, 10, OAK[4]); put(im, 6, 10, OAK[4]); put(im, 7, 10, OAK[3])
    for y in range(13, 17):
        put(im, 17, y, WAX[2]); put(im, 18, y, WAX[1])
    put(im, 16, 16, BRASS[3]); put(im, 19, 16, BRASS[2])
    put(im, 17, 12, FLAME[1]); put(im, 17, 11, FLAME[2])
    # the opening: an arch, soot, fire
    for y in range(21, 36):
        for x in range(6, 18):
            if y == 21 and x in (6, 17):
                continue
            put(im, x, y, CAP[1] if y < 30 else CAP[0])
    for x in range(5, 19):
        put(im, x, 20, STONE_H[5] if x < 12 else STONE_H[4])         # lintel stone
    # logs
    for x in range(8, 16):
        put(im, x, 34, OAK[2]); put(im, x, 35, OAK[1])
    put(im, 8, 34, OAK[4]); put(im, 15, 34, OAK[3])
    # flames: hard-edged tongues, brightest at the base
    tongues = [(9, 4), (11, 7), (13, 5), (14, 3)]
    for (fx, hgt) in tongues:
        for k in range(hgt):
            y = 33 - k
            c = FIRE[4] if k < 1 else FIRE[3] if k < hgt * 0.5 else FIRE[2]
            put(im, fx, y, c)
            if k < hgt - 1:
                put(im, fx + 1, y, FIRE[2] if k > 1 else FIRE[3])
    put(im, 10, 33, FIRE[3]); put(im, 12, 33, FIRE[4]); put(im, 13, 33, FIRE[3])
    # kettle on the hook
    for y in range(22, 26):
        put(im, 12, y, IRON[2])
    for y in range(26, 30):
        for x in range(10, 15):
            put(im, x, y, IRON[3] if x < 12 else IRON[2])
    put(im, 10, 26, IRON[4]); put(im, 15, 27, IRON[2]); put(im, 16, 26, IRON[2])
    # hearth slab
    for x in range(0, 24):
        put(im, x, 36, STONE_H[5]); put(im, x, 37, STONE_H[4]); put(im, x, 38, STONE_H[2]); put(im, x, 39, STONE_H[1])
    return im
