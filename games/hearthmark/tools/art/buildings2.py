"""The town's buildings, second pass, one hand-composed function each.

See house.py for the kit and the image layout (footprint + SIDE px each side
+ TOP px above; the footprint's bottom row is the image's bottom row).
"""
from house import *

def ostby_house():
    """Maren's farmhouse: cream clapboard, warm brown shingles, a front porch gable."""
    cv = Canvas(7, 7)
    W, Hh = cv.w, cv.h
    eave = 60
    wall_top, wall_bot = eave + 1, Hh - 5
    # walls first (the roof overhangs them)
    clapboard(cv, 0, wall_top, W, wall_bot, CREAM, seed=3)
    corner_boards(cv, 0, W, wall_top, wall_bot, WHITE)
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=4)
    wall_ao(cv, 3, W - 3, wall_top, wall_bot)
    # main roof
    side_gable_roof(cv, -5, W + 5, -4, eave, SHINGLE_BROWN, seed=11, moss=0)
    eave_shadow(cv, 0, W, eave + 3)
    stone_chimney(cv, 84, -22, 2, 11, seed=5)
    # porch gable over the door
    cx, half = 56, 23
    def gable_wall(x, y):
        # fish-scale shingles in the gable, painted cream
        row, k = y // 4, y % 4
        sx = (x + (row % 2) * 2) % 4
        c = CREAM[5]
        if k == 3 and sx in (0, 3):
            c = CREAM[3]
        elif k == 2 and sx in (0, 3):
            c = CREAM[4]
        elif k == 3:
            c = CREAM[4]
        elif k == 0:
            c = CREAM[6]
        cv.p(x, y, c)
    eave_of = front_gable(cv, cx, half, 34, 60, 6, SHINGLE_BROWN, CREAM, WHITE, seed=12, wall_fn=gable_wall, fill_to=66)
    # round attic vent in the gable
    for y in range(44, 53):
        for x in range(cx - 5, cx + 5):
            dx, dy = x + 0.5 - cx, y + 0.5 - 48.5
            d = dx * dx + dy * dy
            if d <= 20:
                cv.p(x, y, WHITE[2] if d > 12 else (GLASS[2] if dx + dy > 0 else GLASS[4]))
                if d <= 12 and (x == cx - 1 or y == 48):
                    cv.p(x, y, WHITE[4])
            elif d <= 26:
                cv.p(x, y, WHITE[6] if dx + dy < 0 else WHITE[3])
    # porch beam
    for x in range(cx - half + 1, cx + half - 1):
        cv.p(x, 64, WHITE[6]); cv.p(x, 65, WHITE[5]); cv.p(x, 66, WHITE[3]); cv.p(x, 67, WHITE[2])
    # porch: deep shade behind the posts
    px0, px1 = cx - half + 3, cx + half - 3
    for y in range(68, wall_bot):
        for x in range(px0, px1):
            c = cv.g(x, y)
            cv.p(x, y, dim(c, 0.42 if y < 72 else 0.3))
    # porch floor boards
    for y in range(wall_bot - 4, wall_bot):
        for x in range(px0 - 2, px1 + 2):
            k = (x + (y - wall_bot) * 7) % 9
            c = WOODW[5] if y == wall_bot - 4 else (WOODW[4] if k else WOODW[3])
            if y == wall_bot - 1:
                c = WOODW[2]
            cv.p(x, y, c)
    # the door, in the porch
    door(cv, cx - 7, 76, 14, Hh - 5 - 4 - 76, P("1e2a20", "2a3e2c", "3a5a3a", "4e7448", "62905a", "80ac70", "a0c88a"), WHITE)
    # posts with little capitals
    for x0 in (cx - half + 2, cx + half - 6):
        for y in range(66, wall_bot):
            cv.p(x0, y, WHITE[6]); cv.p(x0 + 1, y, WHITE[5]); cv.p(x0 + 2, y, WHITE[4]); cv.p(x0 + 3, y, WHITE[2])
        for x in range(x0 - 1, x0 + 5):
            cv.p(x, 68, WHITE[6] if x < x0 + 3 else WHITE[3])
            cv.p(x, wall_bot - 5, WHITE[5] if x < x0 + 3 else WHITE[2])
        for y in range(68, wall_bot - 4):
            cv.darken(x0 + 4, y, 0.25)
    # porch railing between posts and door
    for (rx0, rx1) in ((cx - half + 6, cx - 9), (cx + 10, cx + half - 6)):
        for x in range(rx0, rx1):
            cv.p(x, 90, WHITE[6]); cv.p(x, 91, WHITE[3])
            if (x - rx0) % 3 == 1:
                for y in range(92, wall_bot - 4):
                    cv.p(x, y, WHITE[4])
                    cv.darken(x + 1, y, 0.2)
    # steps down from the porch
    step(cv, cx - 10, Hh - 5, 20)
    step(cv, cx - 12, Hh - 3, 24)
    for x in range(cx - 12, cx + 12):
        cv.p(x, Hh - 1, FIELDSTONE[2])
    # windows with green shutters and flower boxes
    pink = (("c8506a", "e47890", "f8a8b8"), ("d8a030", "f0c850", "fce890"), ("8a60c0", "a888e0", "d0b8f4"))
    curt = P("6a2a2a", "8e3a36", "b05248", "c8705e", "dc9a84", "ecc0a8")
    window(cv, 13, 70, 14, 18, WHITE, curtains=curt, shutters=GREEN_SH, box=pink)
    window(cv, W - 27, 70, 14, 18, WHITE, curtains=curt, shutters=GREEN_SH, box=pink)
    # wall lantern by the door
    sconce(cv, cx + 9, 74, lit=True)
    # ivy up the left corner, a shrub and a pot by the steps, a rain barrel on the right
    bush(cv, -4, Hh, 14, 10, seed=3, flowers=("e8d040", "f8e870", "fff8c0"))
    planter(cv, cx + 14, Hh - 1, flowers=("c8506a", "e47890", "f8a8b8"))
    barrel(cv, W - 13, Hh - 1)
    return cv.done()

def barrel(cv, x, yb, w=9, h=11):
    for yy in range(yb - h, yb):
        k = yy - (yb - h)
        bulge = 0 if k in (0, h - 1) else 1 if k in (1, h - 2) else 1
        for xx in range(x - (bulge - 1), x + w + (bulge - 1)):
            t = (xx - x) / w
            i = 5 if t < 0.25 else 4 if t < 0.55 else 3 if t < 0.8 else 2
            if k in (2, h - 3):
                c = IRON[4] if t < 0.5 else IRON[2]
            else:
                c = WOODW[i]
            cv.p(xx, yy, c)
    for xx in range(x + 1, x + w - 1):
        cv.p(xx, yb - h, WOODW[2])           # dark water in the top
        cv.p(xx, yb - h - 1, WOODW[6] if xx < x + 4 else WOODW[4])
    for xx in range(x + 2, x + w - 2):
        cv.p(xx, yb - h, GLASS[3] if xx % 3 else GLASS[5])

def strand_smithy():
    """Greta's smithy: fieldstone walls, slate roof, a big brick forge chimney,
    arched iron-strapped doors and an open lean-to bay with the hearth glowing."""
    cv = Canvas(8, 7)
    W, Hh = cv.w, cv.h
    eave = 56
    wall_top, wall_bot = eave + 1, Hh - 3
    stones(cv, 0, wall_top, W, wall_bot, STONE_W, MORTAR, seed=21, hmin=4, hmax=6, wmin=6, wmax=11)
    # quoins: big dressed corner stones, alternating long and short
    for (x0, lit) in ((0, True), (W - 9, False)):
        y = wall_top
        k = 0
        while y < wall_bot:
            ln = 9 if k % 2 == 0 else 6
            xa = x0 if lit else x0 + (9 - ln)
            for yy in range(y, min(y + 6, wall_bot)):
                for xx in range(xa, xa + ln):
                    i = 5
                    if yy == y or xx == xa:
                        i = 6
                    if yy == y + 5 or xx == xa + ln - 1:
                        i = 3
                    if not lit:
                        i -= 1
                    cv.p(xx, yy, FIELDSTONE[i])
            y += 6
            k += 1
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=22)
    wall_ao(cv, 3, W - 3, wall_top, wall_bot)
    # main roof
    side_gable_roof(cv, -5, W + 5, -2, eave, SHINGLE_SLATE, seed=23, moss=0, fascia=TIMBER + [hexc("9a7050"), hexc("b08a66")], wmin=8, wmax=8, course=5)
    eave_shadow(cv, 0, W, eave + 3)
    # lean-to over the open bay on the right
    bx0, bx1 = 78, W + 4
    shed_eave = 70
    pixels = [(x, y) for x in range(bx0, bx1) for y in range(eave + 2, shed_eave)]
    shingle_fill(cv, pixels, lambda x: shed_eave, SHINGLE_SLATE, seed=24, course=4, light_of=lambda x, y: -1 if x > bx1 - 4 else 0)
    for x in range(bx0, bx1):
        cv.p(x, shed_eave, TIMBER[5]); cv.p(x, shed_eave + 1, TIMBER[3]); cv.p(x, shed_eave + 2, TIMBER[1])
    for y in range(eave + 2, shed_eave + 3):
        cv.p(bx0, y, TIMBER[5]); cv.p(bx0 + 1, y, TIMBER[3])
    # the bay: dark inside, the hearth glowing at the back
    for y in range(shed_eave + 3, wall_bot):
        for x in range(bx0 + 2, W):
            f = (y - shed_eave - 3) / (wall_bot - shed_eave - 3)
            cv.p(x, y, mix(hexc("1c1620"), hexc("3a2626"), f * 0.6))
    hx0, hx1, hy = 94, 116, 84
    for y in range(hy, wall_bot):
        for x in range(hx0, hx1):
            # brick hearth
            row = (y - hy) // 3
            c = BRICK[4] if ((x + (row % 2) * 2) // 4 + row) % 3 else BRICK[3]
            if (y - hy) % 3 == 2 or (x + (row % 2) * 2) % 4 == 3:
                c = BRICK[1]
            cv.p(x, y, dim(c, 0.25))
    for y in range(hy + 4, hy + 11):
        for x in range(hx0 + 4, hx1 - 4):
            d = abs(x - (hx0 + hx1) / 2) / 7 + (hy + 10 - y) / 9
            c = hexc("fff0a0") if d < 0.45 else hexc("ffb040") if d < 0.75 else hexc("e05a1e") if d < 1.05 else hexc("7a2414")
            cv.p(x, y, c)
    # hood over the hearth
    for y in range(shed_eave + 4, hy):
        k = y - (shed_eave + 4)
        for x in range(hx0 - 2 + k // 3, hx1 + 2 - k // 3):
            cv.p(x, y, IRON[3] if x < (hx0 + hx1) // 2 else IRON[2])
    # warm light spilling onto the bay floor and posts
    for y in range(hy + 11, wall_bot):
        for x in range(bx0 + 2, W):
            d = abs(x - (hx0 + hx1) / 2)
            if d < 20:
                cv.lighten(x, y, 0.18 * (1 - d / 20), hexc("ff9a40"))
    # tools hanging on the back wall: tongs and hammers
    for (tx, kind) in ((84, "tongs"), (88, "hammer"), (122, "hammer")):
        for y in range(shed_eave + 6, shed_eave + 16):
            cv.p(tx, y, WOODW[4] if kind == "hammer" else IRON[4])
        if kind == "hammer":
            for x in range(tx - 2, tx + 3):
                cv.p(x, shed_eave + 6, IRON[5]); cv.p(x, shed_eave + 7, IRON[3])
        else:
            cv.p(tx + 1, shed_eave + 15, IRON[4]); cv.p(tx + 1, shed_eave + 16, IRON[3])
    # posts
    for px in (bx0 + 1, W - 3):
        for y in range(shed_eave + 3, wall_bot):
            cv.p(px, y, TIMBER[5]); cv.p(px + 1, y, TIMBER[4]); cv.p(px + 2, y, TIMBER[2])
    # an anvil out front in the bay
    ax, ay = 100, wall_bot - 1
    for (dy, x0, x1, i) in ((0, 2, 10, 2), (-1, 3, 9, 3), (-2, 4, 8, 3), (-3, 4, 8, 4), (-4, 0, 12, 5), (-5, 1, 12, 6)):
        for x in range(ax + x0, ax + x1):
            cv.p(x, ay + dy, IRON[i] if x < ax + 9 else IRON[i - 1])
    # the arched double doors
    dx0, dx1, dy0 = 42, 70, 70
    cx = (dx0 + dx1) // 2
    r = (dx1 - dx0) // 2
    # voussoirs round the arch
    for y in range(dy0 - 5, dy0 + r):
        for x in range(dx0 - 4, dx1 + 4):
            ddx, ddy = x + 0.5 - cx, y + 0.5 - (dy0 + r)
            d = (ddx * ddx + ddy * ddy) ** 0.5
            if r <= d < r + 4 and ddy < 0:
                import math
                ang = math.atan2(ddy, ddx)
                k = int((ang + math.pi) / (math.pi / 9))
                c = FIELDSTONE[5] if k % 2 else FIELDSTONE[4]
                if d >= r + 3:
                    c = FIELDSTONE[3]
                if abs((ang + math.pi) / (math.pi / 9) - round((ang + math.pi) / (math.pi / 9))) < 0.12:
                    c = MORTAR[1]
                cv.p(x, y, c)
    # keystone
    for y in range(dy0 - 5, dy0):
        for x in range(cx - 2, cx + 2):
            cv.p(x, y, FIELDSTONE[6] if x < cx else FIELDSTONE[4])
    door_pal = P("1e1214", "2e1c18", "44281e", "5c3826", "74482e", "8c5a38", "a87048")
    for y in range(dy0, wall_bot):
        for x in range(dx0, dx1):
            ddx, ddy = x + 0.5 - cx, y + 0.5 - (dy0 + r)
            if ddy < 0 and ddx * ddx + ddy * ddy > r * r:
                continue
            k = (x - dx0) % 4
            i = 4 if k == 1 else 3 if k in (2, 3) else 2
            if x == cx or x == cx - 1:
                i = 1
            cv.p(x, y, door_pal[i])
    # iron straps and studs
    for sy in (dy0 + 12, wall_bot - 7):
        for x in range(dx0, dx1):
            if x in (cx, cx - 1):
                continue
            cv.p(x, sy, IRON[4]); cv.p(x, sy + 1, IRON[2])
            if (x - dx0) % 4 == 2:
                cv.p(x, sy, IRON[6])
    for (rx, ry) in ((cx - 4, dy0 + 20), (cx + 3, dy0 + 20)):
        cv.p(rx, ry, IRON[5]); cv.p(rx - 1, ry + 1, IRON[4]); cv.p(rx + 1, ry + 1, IRON[2]); cv.p(rx, ry + 2, IRON[2])
    step(cv, dx0 - 2, wall_bot, dx1 - dx0 + 4)
    # a window glowing with forge light, small leaded panes and an iron grille
    window(cv, 13, 68, 16, 16, P("1c1416", "2a1e1c", "3e2c26", "54392e", "6c4a38", "866048", "a07858", "c09878"), panes=(3, 3), lit=True)
    for x in (17, 22):
        for y in range(69, 84):
            cv.p(x, y, IRON[2])
    # brick chimney with embers at the top
    brick_chimney(cv, 18, -24, 4, 12, seed=25)
    for x in range(21, 27):
        cv.p(x, -24, hexc("f0702a") if x % 2 else hexc("ffb040"))
    # hanging sign: an anvil silhouette on an iron bracket
    sx, sy = 74, 64
    for x in range(sx, sx + 12):
        cv.p(x, sy, IRON[4]); cv.p(x, sy + 1, IRON[2])
    cv.p(sx + 3, sy + 2, IRON[3]); cv.p(sx + 10, sy + 2, IRON[3])
    for y in range(sy + 3, sy + 12):
        for x in range(sx + 1, sx + 13):
            cv.p(x, y, WOODW[5] if y == sy + 3 or x == sx + 1 else WOODW[4] if y < sy + 11 and x < sx + 12 else WOODW[2])
    for (dy, x0, x1) in ((5, 3, 11), (6, 4, 10), (7, 6, 9), (8, 5, 10)):
        for x in range(sx + x0, sx + x1):
            cv.p(x, sy + dy, IRON[1])
    cv.p(sx + 2, sy + 5, IRON[1])
    # a quench barrel and a coal heap by the left wall
    barrel(cv, 32, Hh - 1)
    # a roof vent and a skylight to break up the big slope
    for y in range(20, 30):
        for x in range(96, 106):
            cv.p(x, y, GLASS[5] if (x - 96) + (y - 20) in (3, 4, 9) else GLASS[2] if y > 22 else GLASS[4])
    for x in range(95, 107):
        cv.p(x, 19, TIMBER[5]); cv.p(x, 30, TIMBER[3]); cv.darken(x, 31, 0.4)
    for y in range(19, 31):
        cv.p(95, y, TIMBER[5]); cv.p(106, y, TIMBER[2])
    for x in range(100, 102):
        cv.p(x, 20, TIMBER[4])
    return cv.done()

def dormer(cv, cx, y_bot, half, roofpal, wallpal, trim, seed=0, lit=False, round_top=False):
    """A little gabled window sitting out of the roof slope; y_bot = where it meets the roof."""
    def wall(x, y):
        cv.p(x, y, wallpal[5] if (x * 7 + y * 3) % 13 else wallpal[4])
    front_gable(cv, cx, half, y_bot - 20, y_bot - 11, y_bot - 30, roofpal, wallpal, trim, seed=seed, wall_fn=wall, fill_to=y_bot)
    # cheeks: the dormer's side walls are in shadow
    for y in range(y_bot - 11, y_bot):
        for x in (cx - half + 2, cx + half - 3):
            cv.p(x, y, trim[3] if x < cx else trim[2])
    ww = half * 2 - 10
    window(cv, cx - ww // 2, y_bot - 12, ww, 10, trim, panes=(2, 1), lit=lit, header=False)
    # sill shadow on the roof below
    for x in range(cx - half, cx + half + 1):
        cv.darken(x, y_bot, 0.45); cv.darken(x, y_bot + 1, 0.25)
    for y in range(y_bot - 11, y_bot + 2):
        cv.darken(cx + half, y, 0.3); cv.darken(cx + half + 1, y, 0.15)

def varga_tailoring():
    """Ines's tailoring shop: rose plaster in a dark timber frame, plum shingles,
    a bay display window with a gown on a form, and a scalloped striped awning."""
    cv = Canvas(8, 7)
    W, Hh = cv.w, cv.h
    eave = 56
    wall_top, wall_bot = eave + 1, Hh - 4
    plaster(cv, 0, wall_top, W, wall_bot, PLASTER_P, seed=31)
    # timber frame: sill, mid rail, posts, diagonal braces
    for x in (0, 40, 72, W - 3):
        timber_v(cv, x, wall_top, wall_bot, TIMBER)
    timber_h(cv, 0, W, wall_top + 1, TIMBER)
    timber_d(cv, 3, wall_bot - 2, 14, wall_top + 4, TIMBER)
    timber_d(cv, W - 6, wall_bot - 2, W - 17, wall_top + 4, TIMBER)
    timber_d(cv, 43, wall_top + 4, 50, wall_top + 12, TIMBER)
    timber_d(cv, 69, wall_top + 4, 62, wall_top + 12, TIMBER)
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=32)
    wall_ao(cv, 3, W - 3, wall_top, wall_bot)
    side_gable_roof(cv, -5, W + 5, -2, eave, SHINGLE_PLUM, seed=33, moss=0, fascia=TIMBER + [hexc("9a7050"), hexc("b08a66")], wmin=5, wmax=6, course=4)
    eave_shadow(cv, 0, W, eave + 3)
    dormer(cv, 34, 40, 11, SHINGLE_PLUM, PLASTER_P, WHITE, seed=34, lit=True)
    dormer(cv, 94, 40, 11, SHINGLE_PLUM, PLASTER_P, WHITE, seed=35, lit=False)
    brick_chimney(cv, 108, -20, 6, 9, seed=36)
    # the door with a glass top
    door(cv, 49, 74, 14, wall_bot - 74, P("1a0e18", "2e1428", "4a1e3e", "642a54", "7e3a6a", "9a4e84", "b46aa0"), WHITE, transom=True, panels=False, glass_top=True)
    step(cv, 46, wall_bot, 20)
    # bay display window on the right
    bx, by, bw, bh = 78, 70, 40, 30
    for y in range(by, by + bh):
        for x in range(bx, bx + bw):
            e = min(x - bx, bx + bw - 1 - x, y - by, by + bh - 1 - y)
            if e <= 1:
                c = WHITE[5] if (x - bx < 2 or y - by < 2) else WHITE[2]
            else:
                gy = (y - by) / bh
                c = GLASS[4] if gy < 0.2 else GLASS[3] if gy < 0.6 else GLASS[2]
                if (x - bx) + (y - by) in (10, 11, 24):
                    c = GLASS[6]
            cv.p(x, y, c)
    # the gown on its form, and folded bolts of cloth on a shelf
    fx = bx + 14
    gown = P("3a0e1e", "5e1830", "86243e", "aa3450", "c84c64", "e07080", "f0a0a8")
    for y in range(by + 4, by + bh - 3):
        k = y - (by + 4)
        if k < 2:
            hw = 1
        elif k < 9:
            hw = 3 if k in (3, 4, 5) else 2
        else:
            hw = 2 + (k - 9) // 2
        for x in range(fx - hw, fx + hw + 1):
            i = 4 if x < fx else 3
            if x == fx - hw:
                i = 5
            if x == fx + hw:
                i = 2
            if k >= 9 and (x - fx) % 3 == 0:
                i -= 1
            cv.p(x, y, gown[i])
    cv.p(fx, by + 3, WOODW[4]); cv.p(fx, by + 2, WOODW[5])
    for y in range(by + bh - 3, by + bh - 2):
        for x in range(fx - 3, fx + 4):
            cv.p(x, y, WOODW[3])
    for (i, col) in enumerate(("3e6a9a", "e8c050", "5a9a5a", "f4ece0")):
        cp = P(col)
        x0 = bx + 25 + (i % 2) * 6
        y0 = by + 12 + (i // 2) * 6
        for y in range(y0, y0 + 4):
            for x in range(x0, x0 + 5):
                cv.p(x, y, mix(cp[0], (255, 255, 255, 255), 0.25) if y == y0 else cp[0] if x < x0 + 4 else mix(cp[0], SHADOW, 0.35))
    for x in range(bx + 23, bx + bw - 3):
        cv.p(x, by + 22, WOODW[5]); cv.p(x, by + 23, WOODW[2])
    for x in range(bx - 2, bx + bw + 2):
        cv.p(x, by + bh, WHITE[6]); cv.p(x, by + bh + 1, WHITE[3]); cv.darken(x, by + bh + 2, 0.35)
    # scalloped striped awning
    ay = by - 9
    for y in range(ay, ay + 8):
        for x in range(bx - 3, bx + bw + 3):
            stripe = ((x - bx + 3) // 4) % 2
            c = hexc("f4ece4") if stripe else hexc("8a2e6e")
            if y == ay:
                c = hexc("5a1c48")
            elif y > ay + 4:
                c = mix(c, SHADOW, 0.18)
            cv.p(x, y, c)
    for x in range(bx - 3, bx + bw + 3):
        k = (x - bx + 3) % 4
        if k in (1, 2):
            stripe = ((x - bx + 3) // 4) % 2
            cv.p(x, ay + 8, mix(hexc("f4ece4") if stripe else hexc("8a2e6e"), SHADOW, 0.25))
        for j in range(2):
            cv.darken(x, ay + 9 + j + (1 if k in (1, 2) else 0), 0.35 - j * 0.15)
    # left: a tall window with lace curtains
    window(cv, 12, 68, 16, 20, WHITE, curtains=P("8a8090", "a89cac", "c8bcc8", "e0d8e0", "f0ecf0", "ffffff"), panes=(2, 3), box=(("c8506a", "e47890", "f8a8b8"), ("f0f0f0", "ffffff", "ffffff")))
    # hanging sign: a pair of shears over a spool
    sx, sy = 63, 62
    for x in range(sx, sx + 12):
        cv.p(x, sy, IRON[4]); cv.p(x, sy + 1, IRON[2])
    for y in range(sy + 3, sy + 13):
        for x in range(sx + 2, sx + 13):
            cv.p(x, y, hexc("f4ece0") if y == sy + 3 or x == sx + 2 else hexc("e0d4c4") if y < sy + 12 and x < sx + 12 else hexc("9a8a7a"))
    cv.p(sx + 4, sy + 2, IRON[3]); cv.p(sx + 11, sy + 2, IRON[3])
    for (dx, dy) in ((4, 5), (5, 6), (6, 7), (8, 7), (9, 6), (10, 5), (7, 8), (6, 9), (8, 9), (5, 10), (9, 10)):
        cv.p(sx + dx, sy + dy, hexc("6a2a5a"))
    # topiaries in pots either side of the door
    planter(cv, 37, Hh - 1, leaves=LEAFS)
    planter(cv, 66, Hh - 1, leaves=LEAFS)
    return cv.done()

def hanging_lantern(cv, x, y, arm=8):
    """An iron arm from the wall with a big lit lantern hanging from it."""
    for xx in range(x, x + arm):
        cv.p(xx, y, IRON[4]); cv.p(xx, y + 1, IRON[2])
    for j in range(4):
        cv.p(x + j, y + 2 + j, IRON[3])
    lx = x + arm - 4
    cv.p(lx + 2, y + 2, IRON[3])
    for xx in range(lx, lx + 6):
        cv.p(xx, y + 3, IRON[5] if xx < lx + 3 else IRON[3])
    for yy in range(y + 4, y + 11):
        cv.p(lx, yy, IRON[3]); cv.p(lx + 5, yy, IRON[1])
        for xx in range(lx + 1, lx + 5):
            cv.p(xx, yy, GLASS_LIT[7] if (y + 6 <= yy <= y + 8 and lx + 2 <= xx <= lx + 3) else GLASS_LIT[5])
    for xx in range(lx, lx + 6):
        cv.p(xx, y + 11, IRON[2])
    cv.p(lx + 2, y + 12, IRON[1]); cv.p(lx + 3, y + 12, IRON[1])
    # glow on the wall around it
    for yy in range(y - 4, y + 18):
        for xx in range(lx - 10, lx + 16):
            d = ((xx - lx - 2.5) ** 2 + (yy - y - 7) ** 2) ** 0.5
            if 4 < d < 13:
                cv.lighten(xx, yy, 0.16 * (1 - d / 13), hexc("ffc060"))

def bench(cv, x, yb, w=18):
    for xx in range(x, x + w):
        cv.p(xx, yb - 6, WOODW[6]); cv.p(xx, yb - 5, WOODW[4]); cv.p(xx, yb - 4, WOODW[2])
    for lx in (x + 1, x + w - 3):
        for yy in range(yb - 4, yb):
            cv.p(lx, yy, WOODW[3]); cv.p(lx + 1, yy, WOODW[1])
    # back rest against the wall
    for xx in range(x, x + w):
        cv.p(xx, yb - 11, WOODW[5]); cv.p(xx, yb - 10, WOODW[3])
    for lx in (x + 1, x + w - 3):
        for yy in range(yb - 10, yb - 6):
            cv.p(lx, yy, WOODW[3])

def the_lantern():
    """The inn: two storeys. Stone below, a jettied timber-framed upper floor,
    red tile roof with a big front gable, warm windows, the great lantern by the door."""
    cv = Canvas(11, 8)
    W, Hh = cv.w, cv.h
    eave = 36
    up_top, jetty, wall_bot = eave + 1, 78, Hh - 4
    # upper floor: plaster and timber
    plaster(cv, 0, up_top, W, jetty, PLASTER_Y, seed=41)
    posts = (0, 30, 60, 113, 143, W - 3)
    for x in posts:
        timber_v(cv, x, up_top, jetty, TIMBER)
    timber_h(cv, 0, W, up_top + 1, TIMBER)
    timber_h(cv, 0, W, up_top + 22, TIMBER)
    for (a, b) in ((3, 30), (33, 60), (116, 143), (146, W - 3)):
        timber_d(cv, a, jetty - 1, (a + b) // 2 - 1, up_top + 25, TIMBER)
        timber_d(cv, b - 3, jetty - 1, (a + b) // 2 - 1, up_top + 25, TIMBER)
    # jetty beam and the shadow it throws on the stone below
    for x in range(-2, W + 2):
        cv.p(x, jetty, TIMBER[5]); cv.p(x, jetty + 1, TIMBER[4]); cv.p(x, jetty + 2, TIMBER[3]); cv.p(x, jetty + 3, TIMBER[1])
        if x % 10 == 4:
            for j in range(4):
                cv.p(x, jetty + j, TIMBER[0])
    # ground floor: stone
    stones(cv, 0, jetty + 4, W, wall_bot, FIELDSTONE, MORTAR, seed=42, hmin=4, hmax=6, wmin=6, wmax=11)
    eave_shadow(cv, 0, W, jetty + 4, 5)
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=43)
    wall_ao(cv, 3, W - 3, jetty + 4, wall_bot)
    # roof with a front gable over the door
    side_gable_roof(cv, -5, W + 5, -6, eave, SHINGLE_RED, seed=44, moss=0, fascia=TIMBER + [hexc("9a7050"), hexc("b08a66")], wmin=6, wmax=7, course=5)
    eave_shadow(cv, 0, W, eave + 3)
    cx, half = 88, 27
    def gable_wall(x, y):
        c = PLASTER_Y[5] if (x * 7 + y * 3) % 13 else PLASTER_Y[4]
        if x in (cx - 1, cx) or x in (cx - 14, cx + 13):
            c = TIMBER[3]
        cv.p(x, y, c)
    front_gable(cv, cx, half, 6, 38, -10, SHINGLE_RED, PLASTER_Y, TIMBER + [hexc("9a7050"), hexc("b08a66")], seed=45, wall_fn=gable_wall, fill_to=up_top + 1)
    # round window in the gable
    for y in range(17, 31):
        for x in range(cx - 7, cx + 7):
            dx, dy = x + 0.5 - cx, y + 0.5 - 24
            d = dx * dx + dy * dy
            if d <= 30:
                c = GLASS_LIT[5] if d > 9 else GLASS_LIT[6]
                if abs(dx) < 0.6 or abs(dy) < 0.6:
                    c = TIMBER[3]
                cv.p(x, y, c)
            elif d <= 46:
                cv.p(x, y, TIMBER[4] if dx + dy < 0 else TIMBER[2])
    brick_chimney(cv, 16, -26, -2, 10, seed=46)
    brick_chimney(cv, W - 28, -26, -2, 10, seed=47)
    # upper windows (lit)
    curt = P("4a1a14", "6a2a1e", "8e3e28", "b05838", "c87a50", "e0a070")
    for x in (9, 39, 122, 152):
        window(cv, x, up_top + 6, 14, 13, TIMBER + [hexc("9a7050"), hexc("b08a66")], curtains=curt, panes=(2, 2), lit=True, header=False)
    # ground floor: big arched double door
    dx0, dx1 = cx - 12, cx + 12
    r = 12
    dy0 = jetty + 12
    door_pal = P("1e1214", "2e1c18", "44281e", "5c3826", "74482e", "8c5a38", "a87048")
    for y in range(dy0 - 4, wall_bot):
        for x in range(dx0 - 3, dx1 + 3):
            ddx, ddy = x + 0.5 - cx, y + 0.5 - (dy0 + r)
            d = (ddx * ddx + ddy * ddy) ** 0.5
            if ddy < 0 and d >= r + 3:
                continue
            if ddy < 0 and d >= r:
                cv.p(x, y, FIELDSTONE[6] if ddx < 0 else FIELDSTONE[4])
            elif ddy >= 0 and (x < dx0 or x >= dx1):
                cv.p(x, y, FIELDSTONE[6] if x < cx else FIELDSTONE[3])
            else:
                k = (x - dx0) % 4
                i = 4 if k == 1 else 3 if k in (2, 3) else 2
                if x in (cx, cx - 1):
                    i = 1
                cv.p(x, y, door_pal[i])
    for x in range(dx0, dx1):
        if x not in (cx, cx - 1):
            cv.p(x, dy0 + 18, IRON[4]); cv.p(x, dy0 + 19, IRON[2])
    # little lit window in each door leaf
    for x0 in (cx - 8, cx + 3):
        for y in range(dy0 + 6, dy0 + 11):
            for x in range(x0, x0 + 5):
                cv.p(x, y, GLASS_LIT[5] if (x + y) % 5 else GLASS_LIT[7])
    cv.p(cx - 3, dy0 + 15, BRASS[5]); cv.p(cx + 2, dy0 + 15, BRASS[5])
    step(cv, dx0 - 3, wall_bot, dx1 - dx0 + 6)
    # ground floor windows: wide and warm
    for x in (16, 46, 112, 142):
        window(cv, x, jetty + 12, 18, 16, TIMBER + [hexc("9a7050"), hexc("b08a66")], curtains=curt, panes=(3, 2), lit=True, box=(("e8a040", "f8c860", "fce898"), ("d04a3a", "e87060", "f8a090")) if x in (16, 142) else None)
    hanging_lantern(cv, dx1 + 3, jetty + 8, 10)
    # barrels stacked on the left, a bench on the right
    barrel(cv, 2, Hh - 1)
    barrel(cv, 11, Hh - 1)
    barrel(cv, 6, Hh - 12)
    bench(cv, 112, Hh - 2, 20)
    # two mugs on the bench
    for mx in (116, 126):
        for y in range(Hh - 11, Hh - 8):
            cv.p(mx, y, WOODW[5]); cv.p(mx + 1, y, WOODW[4]); cv.p(mx + 2, y, WOODW[3])
        cv.p(mx, Hh - 12, hexc("f4ece0")); cv.p(mx + 1, Hh - 12, hexc("e8dcc8"))
    return cv.done()

def reeves_house():
    """Otto's house (the reeve): a neat red-brick Georgian box, hipped roof,
    a pedimented doorway with a fanlight, black shutters, chimneys at both ends."""
    cv = Canvas(7, 6)
    W, Hh = cv.w, cv.h
    eave = 40
    wall_top, wall_bot = eave + 1, Hh - 4
    bricks(cv, 0, wall_top, W, wall_bot, BRICK, MORTAR, seed=51)
    # white quoins at the corners
    for (x0, lit) in ((0, True), (W - 6, False)):
        for k, y in enumerate(range(wall_top, wall_bot, 4)):
            ln = 6 if k % 2 == 0 else 4
            xa = x0 if lit else x0 + 6 - ln
            for yy in range(y, min(y + 3, wall_bot)):
                for xx in range(xa, xa + ln):
                    cv.p(xx, yy, WHITE[6 if lit else 4] if yy == y else WHITE[5 if lit else 3])
    # a white band at the floor line
    for x in range(0, W):
        cv.p(x, wall_top + 1, WHITE[6]); cv.p(x, wall_top + 2, WHITE[4]); cv.darken(x, wall_top + 3, 0.3)
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=52)
    wall_ao(cv, 3, W - 3, wall_top, wall_bot)
    brick_chimney(cv, 4, -20, 6, 10, seed=53)
    brick_chimney(cv, W - 14, -20, 6, 10, seed=54)
    hip_roof(cv, -5, W + 5, 0, eave, SHINGLE_SLATE[:1] + P("2a2026", "3a2a2e", "4e3836", "644840", "7c5a4c", "947060", "aa8874"), seed=55, inset=18)
    # redraw the chimney fronts over the roof edge so they sit on top
    eave_shadow(cv, 0, W, eave + 3)
    # the doorway: columns, a pediment and a fanlight
    cx = 56
    door(cv, cx - 7, 68, 14, wall_bot - 68, P("141a26", "1e283a", "2a3a54", "384e6e", "4a6488", "6280a2", "84a0bc"), WHITE, transom=False)
    for y in range(58, 68):
        for x in range(cx - 8, cx + 8):
            dx, dy = x + 0.5 - cx, y + 0.5 - 68
            d = (dx * dx + dy * dy) ** 0.5
            if d < 6.5:
                c = GLASS[5] if int((dx / max(d, 0.1)) * 3) % 2 else GLASS[3]
                cv.p(x, y, c)
            elif d < 8.5:
                cv.p(x, y, WHITE[6] if dx < 0 else WHITE[4])
    for x0 in (cx - 12, cx + 9):
        for y in range(58, wall_bot):
            cv.p(x0, y, WHITE[6]); cv.p(x0 + 1, y, WHITE[5]); cv.p(x0 + 2, y, WHITE[3])
        cv.darken(x0 + 3, y, 0.25)
    # pediment
    for y in range(48, 58):
        k = y - 48
        for x in range(cx - 4 - k * 3 // 2, cx + 4 + k * 3 // 2):
            if x < cx - 14 or x >= cx + 14:
                continue
            edge = x <= cx - 3 - k * 3 // 2 or x >= cx + 3 + k * 3 // 2 - 1
            cv.p(x, y, WHITE[6] if edge and x < cx else WHITE[4] if edge else WHITE[5])
    for x in range(cx - 14, cx + 14):
        cv.p(x, 57, WHITE[6]); cv.p(x, 58, WHITE[3]); cv.darken(x, 59, 0.35)
    step(cv, cx - 12, wall_bot, 24)
    shut = P("121418", "1c2026", "262c34", "343c46", "465060", "5c6878")
    for x in (16, 82):
        window(cv, x, 52, 14, 20, WHITE, panes=(2, 3), shutters=shut, box=(("e05a3a", "f08060", "f8b090"), ("f0e0a0", "fff0c0", "ffffff")), curtains=P("6a5a3a", "8a7a50", "aa9a68", "c8b884", "e0d4a4", "f0e8c8"))
    # clipped box hedges along the front
    for (x, w) in ((2, 20), (W - 22, 20)):
        bush(cv, x, Hh, w, 7, seed=x, leaves=LEAFS)
    return cv.done()

def schoolhouse():
    """The schoolhouse: white clapboard, blue roof, a gabled entry with the bell tower on top."""
    cv = Canvas(7, 6)
    W, Hh = cv.w, cv.h
    eave = 42
    wall_top, wall_bot = eave + 1, Hh - 4
    clapboard(cv, 0, wall_top, W, wall_bot, WHITE, seed=61)
    corner_boards(cv, 0, W, wall_top, wall_bot, P("1a2234", "263450", "324668", "40587e", "506c94", "6a86aa", "88a4c4"))
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=62)
    wall_ao(cv, 3, W - 3, wall_top, wall_bot)
    side_gable_roof(cv, -5, W + 5, 4, eave, SHINGLE_BLUE, seed=63, moss=0, wmin=6, wmax=6, course=4)
    eave_shadow(cv, 0, W, eave + 3)
    cx, half = 56, 19
    def gw(x, y):
        k = y % 4
        cv.p(x, y, WHITE[6] if k == 1 else WHITE[4] if k == 0 else WHITE[5])
    front_gable(cv, cx, half, 22, 44, 4, SHINGLE_BLUE, WHITE, WHITE, seed=64, wall_fn=gw, fill_to=wall_top + 2)
    # belfry on the gable: posts, the bell, a little pyramid roof
    bx0, bx1, by0, by1 = cx - 7, cx + 7, -12, 6
    for y in range(by0, by1):
        for x in range(bx0, bx1):
            if y > by1 - 5:
                c = WHITE[5] if x < bx1 - 2 else WHITE[3]
            elif x in (bx0, bx0 + 1):
                c = WHITE[6]
            elif x in (bx1 - 2, bx1 - 1):
                c = WHITE[3]
            else:
                c = hexc("1a1622")
            cv.p(x, y, c)
    for y in range(by0 + 3, by0 + 10):
        k = y - (by0 + 3)
        hw = 1 + k // 2
        for x in range(cx - hw, cx + hw):
            cv.p(x, y, BRASS[5] if x < cx - hw + 2 else BRASS[3] if x < cx else BRASS[2])
    cv.p(cx - 1, by0 + 10, BRASS[1]); cv.p(cx, by0 + 10, BRASS[1])
    for y in range(by0 - 12, by0):
        k = y - (by0 - 12)
        hw = k * 9 // 12 + 1
        for x in range(cx - hw, cx + hw):
            cv.p(x, y, SHINGLE_BLUE[5] if x < cx else SHINGLE_BLUE[3])
    for x in range(bx0 - 2, bx1 + 2):
        cv.p(x, by0, WHITE[6]); cv.p(x, by0 + 1, WHITE[3])
    cv.p(cx - 1, by0 - 13, BRASS[5]); cv.p(cx - 1, by0 - 14, BRASS[4])
    for y in range(by1, by1 + 2):
        for x in range(bx0, bx1 + 2):
            cv.darken(x, y, 0.35)
    # the round clock-like vent in the gable
    for y in range(26, 36):
        for x in range(cx - 5, cx + 5):
            dx, dy = x + 0.5 - cx, y + 0.5 - 31
            d = dx * dx + dy * dy
            if d <= 14:
                cv.p(x, y, hexc("f8f4e8"))
            elif d <= 24:
                cv.p(x, y, SHINGLE_BLUE[4] if dx + dy < 0 else SHINGLE_BLUE[2])
    cv.p(cx - 1, 29, IRON[1]); cv.p(cx - 1, 30, IRON[1]); cv.p(cx, 31, IRON[1]); cv.p(cx + 1, 31, IRON[1])
    # double doors, painted red
    red = P("2a0e10", "461416", "661e1c", "882a24", "a83a2e", "c45040", "da6c58")
    door(cv, cx - 10, 62, 20, wall_bot - 62, red, WHITE, transom=True)
    for y in range(67, wall_bot):
        cv.p(cx, y, red[1])
    step(cv, cx - 13, wall_bot, 26)
    # tall classroom windows
    for x in (8, 26, 75, 93):
        window(cv, x, 52, 11, 22, WHITE, panes=(2, 4), header=True)
    # a slate chalkboard by the door with a doodle, and a ball on the grass
    for y in range(Hh - 18, Hh - 6):
        for x in range(cx + 15, cx + 26):
            e = min(x - cx - 15, cx + 25 - x, y - (Hh - 18), Hh - 7 - y)
            cv.p(x, y, WOODW[5] if e == 0 else hexc("2a3a34"))
    for (dx, dy) in ((2, 3), (3, 3), (4, 4), (6, 5), (7, 5), (3, 7), (4, 7), (5, 7), (6, 7)):
        cv.p(cx + 15 + dx, Hh - 18 + dy, hexc("e8f0e8"))
    for (lx, ly) in ((cx + 16, Hh - 6), (cx + 24, Hh - 6)):
        for j in range(4):
            cv.p(lx, ly + j - 2, WOODW[3])
    return cv.done()

def whitlock_barn():
    """Cal's barn, gable end on: red board-and-batten under a gambrel tin roof,
    a hay loft door, big white-X doors, a rooster weathervane."""
    cv = Canvas(10, 8, top=42)
    W, Hh = cv.w, cv.h
    cx = W // 2
    wall_top, wall_bot = 58, Hh - 3
    k1x, k1y, ay = 16, 34, 14
    def front(x):
        """y of the gambrel's front edge above x (extended past the walls)."""
        if x < k1x:
            return wall_top + (k1y - wall_top) * (x) / k1x
        if x < cx:
            return k1y + (ay - k1y) * (x - k1x) / (cx - k1x)
        return front(W - 1 - x)
    D = 36
    tin = P("161a24", "202836", "2c3848", "3c4a5c", "506072", "68788a", "8696a6", "a8b6c2")
    # roof: ribs run parallel to the front edge; four planes lit differently
    for side in (0, 1):
        xs = range(-4, cx) if side == 0 else range(cx, W + 4)
        for x in xs:
            yf = int(round(front(x))) - 2
            for y in range(yf - D, yf):
                d = yf - 1 - y
                k = d % 4
                plane = 1 if (k1x <= x < W - k1x) else 0     # 1 = upper slope
                lightness = (1 if side == 0 else -1) + (1 if plane else 0) - (0 if side == 0 else 1)
                i = 4 + lightness
                if k == 3:
                    i -= 1
                elif k == 0:
                    i += 1
                if y < yf - D + 2:
                    i -= 1
                if (x * 13 + d * 7) % 23 == 0:
                    i -= 1           # a little rust and wear
                cv.p(x, y, tin[max(0, min(7, i))])
    # ridge and knee creases running back
    for y in range(ay - 2 - D, ay - 1):
        cv.p(cx - 1, y, tin[7]); cv.p(cx, y, tin[2])
    for (kx, c) in ((k1x, tin[6]), (W - k1x, tin[1])):
        for y in range(int(front(kx)) - 2 - D, int(front(kx)) - 2):
            cv.p(kx, y, c)
    # the barn face
    board_batten(cv, 0, ay, W, wall_bot, BARNRED, seed=71)
    for x in range(-4, W + 4):
        yf = int(round(front(x)))
        for y in range(ay - 4, yf):
            if 0 <= x < W and cv.g(x, y)[:3] != (0, 0, 0):
                pass
        # clear the face above the outline (roof shows there), then white trim along it
        for y in range(ay - 1, yf - 2):
            if 0 <= x < W and y >= ay:
                pass
    # repaint roof over the face above the outline (board_batten filled the whole box)
    for x in range(0, W):
        yf = int(round(front(x)))
        for y in range(ay, yf):
            d = yf - 3 - y
            if d < 0:
                continue
            k = d % 4
            side = 0 if x < cx else 1
            plane = 1 if (k1x <= x < W - k1x) else 0
            i = 4 + (1 if side == 0 else -2) + (1 if plane else 0)
            i += -1 if k == 3 else (1 if k == 0 else 0)
            cv.p(x, y, tin[max(0, min(7, i))])
    for x in range(-3, W + 3):
        yf = int(round(front(x)))
        for j, c in enumerate((WHITE[6], WHITE[5], WHITE[3])):
            cv.p(x, yf - 2 + j, c if x < cx else (WHITE[5], WHITE[4], WHITE[2])[j])
        cv.darken(x, yf + 1, 0.4); cv.darken(x, yf + 2, 0.2)
    for x in (0, 1, 2, W - 3, W - 2, W - 1):
        for y in range(int(front(x)) + 1, wall_bot):
            cv.p(x, y, WHITE[6] if x < 3 else WHITE[3])
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=72)
    # hay loft door with hay spilling out, a pulley beam above
    lx0, lx1, ly0, ly1 = cx - 11, cx + 11, 26, 46
    for y in range(ly0 - 3, ly1 + 3):
        for x in range(lx0 - 3, lx1 + 3):
            cv.p(x, y, WHITE[6] if (x < lx0 - 1 or y < ly0 - 1) else WHITE[3])
    for y in range(ly0, ly1):
        for x in range(lx0, lx1):
            cv.p(x, y, hexc("1e1418") if y < ly0 + 8 else hexc("2a1e1a"))
    hay = P("5a3a14", "8a5e1e", "b0822c", "d0a840", "e8c860", "f4e090")
    import random as _r
    hr = _r.Random(7)
    for y in range(ly0 + 6, ly1 + 2):
        for x in range(lx0, lx1):
            top = ly0 + 6 + int(3 * abs(((x - cx) / 11.0)) ** 2) + hr.randint(0, 1)
            if y >= top:
                cv.p(x, y, hay[hr.choice((2, 3, 3, 4, 4, 5))])
    for x in range(lx0 - 4, lx1 + 4):
        if hr.random() < 0.5:
            cv.p(x, ly1 + 2, hay[3])
    for y in range(ly0 - 8, ly0 - 4):
        for x in range(cx - 2, cx + 2):
            cv.p(x, y, TIMBER[4] if x < cx else TIMBER[2])
    for x in range(cx - 1, cx + 1):
        cv.p(x, ly0 - 4, IRON[4]); cv.p(x, ly0 - 3, IRON[3])
    # the big doors with white X bracing
    dx0, dx1, dy0 = cx - 24, cx + 24, 76
    for y in range(dy0 - 3, wall_bot):
        for x in range(dx0 - 3, dx1 + 3):
            if dx0 <= x < dx1 and y >= dy0:
                continue
            cv.p(x, y, WHITE[6] if (x < dx0 or y < dy0) else WHITE[3])
    for (a, b) in ((dx0, cx), (cx, dx1)):
        board_batten(cv, a, dy0, b, wall_bot, BARNRED, seed=a)
        for y in range(dy0, wall_bot):
            cv.p(a, y, WHITE[6]); cv.p(a + 1, y, WHITE[4]); cv.p(b - 2, y, WHITE[4]); cv.p(b - 1, y, WHITE[2])
        for x in range(a, b):
            cv.p(x, dy0, WHITE[6]); cv.p(x, dy0 + 1, WHITE[4]); cv.p(x, wall_bot - 2, WHITE[5]); cv.p(x, wall_bot - 1, WHITE[2])
        h = wall_bot - dy0 - 4
        for i in range(h):
            t = i / (h - 1)
            for xx in (a + 2 + round(t * (b - a - 6)), b - 4 - round(t * (b - a - 6))):
                cv.p(xx, dy0 + 2 + i, WHITE[5]); cv.p(xx + 1, dy0 + 2 + i, WHITE[3])
    # the door track and rollers
    for x in range(dx0 - 6, dx1 + 6):
        cv.p(x, dy0 - 5, IRON[4]); cv.p(x, dy0 - 4, IRON[2])
    for rx in (dx0 + 4, cx - 6, cx + 4, dx1 - 6):
        cv.p(rx, dy0 - 3, IRON[5]); cv.p(rx + 1, dy0 - 3, IRON[3])
    # little windows either side
    for x in (14, W - 28):
        window(cv, x, 68, 14, 12, WHITE, panes=(2, 2), header=True)
    hanging_lantern(cv, dx1 + 4, 70, 8)
    # rooster weathervane on the peak
    vx, vy = cx - 1, ay - 2 - D
    for y in range(vy - 10, vy):
        cv.p(vx, y, IRON[3])
    for x in range(vx - 3, vx + 4):
        cv.p(x, vy - 4, IRON[3])
    cv.p(vx - 4, vy - 4, IRON[4]); cv.p(vx + 4, vy - 4, IRON[2])
    rooster = ["..##....", ".####...", "..###..#", "..######", "...####.", "....#..."]
    for j, row in enumerate(rooster):
        for i, ch in enumerate(row):
            if ch == "#":
                cv.p(vx - 3 + i, vy - 16 + j, IRON[2] if j > 2 else IRON[4])
    # hay bales and a pitchfork by the doors
    for (bx, by) in ((4, Hh - 1), (17, Hh - 1), (10, Hh - 9)):
        for y in range(by - 8, by):
            for x in range(bx, bx + 13):
                i = 4 if (y - by) % 3 else 3
                if x == bx or y == by - 8:
                    i = 5
                if x == bx + 12 or y == by - 1:
                    i = 2
                if x in (bx + 4, bx + 8):
                    i = 1
                cv.p(x, y, hay[i])
    for y in range(Hh - 26, Hh - 2):
        cv.p(W - 18, y, WOODW[4])
    for x in (W - 20, W - 18, W - 16):
        for y in range(Hh - 30, Hh - 26):
            cv.p(x, y, IRON[5])
    for x in range(W - 20, W - 15):
        cv.p(x, Hh - 26, IRON[4])
    return cv.done()

BUILDINGS2 = {
    "building_ostby_house": ostby_house,
    "building_strand_smithy": strand_smithy,
    "building_varga_tailoring": varga_tailoring,
    "building_the_lantern": the_lantern,
    "building_reeves_house": reeves_house,
    "building_schoolhouse": schoolhouse,
    "building_whitlock_barn": whitlock_barn,
}

if __name__ == "__main__":
    import sys
    from PIL import Image
    names = sys.argv[1:] or list(BUILDINGS2)
    for n in names:
        im = BUILDINGS2[n]()
        bg = Image.new("RGBA", (im.width + 24, im.height + 16), (78, 128, 60, 255))
        bg.alpha_composite(im, (12, 8))
        bg.resize((bg.width * 5, bg.height * 5), Image.NEAREST).save(f"/tmp/{n}_x5.png")
        print(n, im.size)
