"""The town's smaller buildings: cottages, shops and lodges (Dec 17).

One builder, cottage(), makes them all from the house.py kit; each building
picks its walls, roof, colours, door and a few touches. The door is drawn on
the same tile column as the door tile in scripts/town.gd (door_tx tiles in
from the footprint's left edge), so the path meets it.

Preview:  python3 cottages.py [building_name ...]  -> /tmp/<name>_x5.png
"""
from house import *
from buildings2 import barrel

def walls(cv, kind, x0, y0, x1, y1, pal, seed):
    if kind == "clap":
        clapboard(cv, x0, y0, x1, y1, pal, seed=seed)
        corner_boards(cv, x0, x1, y0, y1, WHITE)
    elif kind == "stone":
        stones(cv, x0, y0, x1, y1, pal, MORTAR, seed=seed)
    elif kind == "brick":
        bricks(cv, x0, y0, x1, y1, pal, MORTAR, seed=seed)
    elif kind == "board":
        board_batten(cv, x0, y0, x1, y1, pal, seed=seed)
    elif kind == "timber":
        plaster(cv, x0, y0, x1, y1, pal, seed=seed)
        for x in range(x0, x1 - 2, 22):
            timber_v(cv, x, y0, y1, TIMBER)
        timber_v(cv, x1 - 3, y0, y1, TIMBER)
        timber_h(cv, x0, x1, y0, TIMBER)
        timber_h(cv, x0, x1, (y0 + y1) // 2, TIMBER)

def cottage(tw, th, door_tx, wall="clap", wall_pal=CREAM, roof="gable", roof_pal=SHINGLE_BROWN, trim=WHITE,
            door_pal=None, seed=1, chimney="stone", shop=False, curtains=None, shutters=None, box=None,
            lit=False, extras=(), moss=0.2, sign=None):
    cv = Canvas(tw, th)
    W, Hh = cv.w, cv.h
    eave = int(Hh * 0.44)
    wall_top, wall_bot = eave + 1, Hh - 4
    walls(cv, wall, 0, wall_top, W, wall_bot, wall_pal, seed)
    foundation(cv, -1, W + 1, wall_bot, Hh, seed=seed + 1)
    wall_ao(cv, 3, W - 3, wall_top, wall_bot)
    # chimney behind the roof, then the roof
    if chimney == "stone":
        stone_chimney(cv, W - 22, -20, 4, 10, seed=seed + 2)
    elif chimney == "brick":
        brick_chimney(cv, W - 20, -20, 4, 8, seed=seed + 2)
    if roof == "hip":
        hip_roof(cv, -5, W + 5, 2, eave, roof_pal, seed=seed + 3, inset=min(18, W // 4))
    else:
        side_gable_roof(cv, -5, W + 5, 2, eave, roof_pal, seed=seed + 3, moss=moss)
    eave_shadow(cv, 0, W, eave + 3)
    # the door, on its tile
    cx = door_tx * 16 + 8
    dpal = door_pal or P("1e1a24", "2c2632", "3e3644", "524858", "685c70", "82758a", "a090a8")
    dtop = wall_bot - 26
    door(cv, cx - 7, dtop, 14, wall_bot - dtop, dpal, trim)
    step(cv, cx - 10, wall_bot, 20)
    # windows either side of the door
    if shop:
        # a broad shop window with small panes, on the wider side of the door
        left = cx - 12 > W - (cx + 12)
        ww = min(34, (cx - 14) if left else (W - cx - 14))
        wx = (cx - 12 - ww) if left else (cx + 12)
        window(cv, wx, wall_top + 8, ww, 22, trim, panes=(max(2, ww // 8), 2), lit=lit, header=True,
               box=box, curtains=curtains)
    spots = []
    for x in range(6, W - 18, 1):
        if abs((x + 7) - cx) > 18 and all(abs(x - s) > 22 for s in spots):
            if shop and ((x < cx and cx - 12 > W - (cx + 12)) or (x > cx and not (cx - 12 > W - (cx + 12)))):
                continue
            spots.append(x)
    for x in spots[:2]:
        window(cv, x, wall_top + 9, 14, 17, trim, curtains=curtains, shutters=shutters, box=box, lit=lit)
    sconce(cv, cx + 10, dtop + 2, lit=True)
    for e in extras:
        kind = e[0]
        if kind == "bush":
            bush(cv, e[1], Hh, e[2], 9, seed=seed + e[1], flowers=e[3] if len(e) > 3 else None)
        elif kind == "planter":
            planter(cv, e[1], Hh - 1, flowers=e[2] if len(e) > 2 else None)
        elif kind == "barrel":
            barrel(cv, e[1], Hh - 1)
        elif kind == "ivy":
            ivy(cv, e[1], wall_bot, e[2], seed=seed)
        elif kind == "logs":
            for i in range(3):
                for x in range(e[1], e[1] + 22):
                    for y in range(Hh - 5 - i * 4, Hh - 1 - i * 4):
                        k = (x - e[1]) % 7
                        c = WOODW[5] if k == 0 else WOODW[3] if y % 4 == 0 else WOODW[4]
                        if (x - e[1]) % 22 in (0, 21):
                            c = WOODW[6]
                        cv.p(x + (i % 2) * 3, y, c)
        elif kind == "net":
            for y in range(wall_top + 6, wall_bot - 4):
                for x in range(e[1], e[1] + 16):
                    if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                        cv.p(x, y, P("8a7a58")[0])
    return cv.done()

FLOWERS_PINK = (("c8506a", "e47890", "f8a8b8"), ("d8a030", "f0c850", "fce890"))
FLOWERS_BLUE = (("4a60c0", "7088e0", "a8b8f4"), ("f0e0a0", "fff0c0", "ffffff"))
FLOWERS_DARK = (("4a1e3e", "6a2a54", "9a4e84"), ("2a1e2e", "3e2c44", "5a4668"))
CURT_WARM = P("6a2a2a", "8e3a36", "b05248", "c8705e", "dc9a84", "ecc0a8")
CURT_GOLD = P("6a5a3a", "8a7a50", "aa9a68", "c8b884", "e0d4a4", "f0e8c8")
CURT_PLUM = P("2a1426", "3e1c38", "54264c", "6c3262", "8a4880", "a866a0")
SH_BLACK = P("121418", "1c2026", "262c34", "343c46", "465060", "5c6878")
SH_BLUE = P("142030", "1c2e44", "283e5c", "345076", "466890", "6082aa")
SH_RED = P("2a1012", "461818", "642020", "822a24", "9e3830", "b85040")
ROOF_GREEN = P("1a2418", "263620", "344a28", "445e30", "56743a", "6c8a48", "86a25a")
STONE_DARK = P("1c1a22", "28262e", "36343e", "46444e", "585660", "6c6a74", "84828c")
PLASTER_W = P("4a4a50", "6a6a70", "8e8e92", "b0b0b2", "cacac8", "dcdcd8", "ececea")
PLASTER_G = P("3a4638", "52604e", "6c7c66", "88987e", "a4b498", "bccab0", "d4dec8")
CLAP_BLUE = P("2a3440", "3a4856", "4e5e6e", "647686", "7c8e9e", "96a8b6", "b4c4d0")
CLAP_RED = P("2e1416", "4a1e1e", "6a2a26", "88382e", "a44a3a", "bc5e4a", "d4806a")

COTTAGES = {
    # Dessa's apothecary on the square: dark stone, plum roof, a bottle-lined shop window
    "building_marlow_apothecary": lambda: cottage(6, 6, 2, "stone", STONE_DARK, "gable", SHINGLE_PLUM, trim=WHITE, seed=71,
        chimney="brick", shop=True, curtains=CURT_PLUM, lit=True, extras=(("planter", 2, FLOWERS_DARK[0]),)),
    # Lucan's office: smart white plaster, slate hip roof, black shutters
    "building_gilt_company": lambda: cottage(5, 6, 2, "timber", PLASTER_W, "hip", SHINGLE_SLATE, trim=WHITE, seed=73,
        chimney=None, shutters=SH_BLACK, curtains=CURT_GOLD, extras=(("planter", 64, FLOWERS_BLUE[1]),)),
    # Ilse Thorne's lodge by the stone: grey fieldstone and a moss roof
    "building_keepers_lodge": lambda: cottage(5, 5, 2, "stone", FIELDSTONE, "gable", ROOF_GREEN, trim=WHITE, seed=75,
        moss=0.6, extras=(("ivy", 2, 26), ("bush", 58, 18))),
    # Bram's little cottage on Hollyhock Lane: honey clapboard
    "building_tolliver_cottage": lambda: cottage(5, 6, 2, "clap", PLASTER_Y, "gable", SHINGLE_BROWN, seed=77,
        curtains=CURT_WARM, shutters=GREEN_SH, box=FLOWERS_PINK, extras=(("bush", 62, 18),)),
    # Junie's cottage: white clapboard, red roof, hollyhocks
    "building_hollyhock_cottage": lambda: cottage(5, 6, 2, "clap", WHITE, "gable", SHINGLE_RED, seed=79,
        curtains=CURT_WARM, box=FLOWERS_PINK, extras=(("bush", -3, 16, ("c8506a", "e47890", "f8a8b8")), ("bush", 64, 16, ("d06080", "f090a8", "f8c8d4")))),
    # the Rooks: stone below, slate above, a miner's lamp by the door
    "building_rook_cottage": lambda: cottage(6, 6, 2, "stone", FIELDSTONE, "gable", SHINGLE_SLATE, seed=81,
        curtains=CURT_GOLD, shutters=SH_BLUE, extras=(("barrel", 78,), ("bush", -4, 14))),
    # Doc Pryor's surgery: clean white plaster, blue roof, a brass plate
    "building_pryor_surgery": lambda: cottage(8, 7, 3, "clap", PLASTER_W, "hip", SHINGLE_BLUE, seed=83, chimney="brick",
        shutters=SH_BLUE, curtains=CURT_GOLD, box=FLOWERS_BLUE, extras=(("bush", 2, 20), ("bush", 104, 20))),
    # Otto's lumber yard on Main Street: a board-and-batten shed with logs stacked out front
    "building_reeve_lumber_yard": lambda: cottage(8, 6, 3, "board", WOODW, "gable", SHINGLE_BROWN, seed=85, chimney=None,
        shop=True, curtains=CURT_GOLD, extras=(("logs", 92), ("barrel", 4,))),
    # the post station: red clapboard, slate roof
    "building_post_station": lambda: cottage(6, 6, 3, "clap", CLAP_RED, "gable", SHINGLE_SLATE, seed=87, chimney="brick",
        shop=True, curtains=CURT_GOLD, extras=(("planter", 4, FLOWERS_BLUE[1]),)),
    # Joss's watch house at the east gate: dark stone, a lamp always lit
    "building_watch_house": lambda: cottage(5, 5, 2, "stone", STONE_DARK, "hip", SHINGLE_SLATE, seed=89, chimney=None,
        lit=True, shutters=SH_BLACK),
    # the boarding house on Mill Green: sage plaster, timber frame, two chimneys' worth of lodgers
    "building_green_boarding_house": lambda: cottage(7, 6, 3, "timber", PLASTER_G, "gable", SHINGLE_SLATE, seed=91,
        curtains=CURT_WARM, box=FLOWERS_PINK, extras=(("bush", -3, 16),)),
    # the Halloways' boathouse by the ferry: blue clapboard, nets drying on the wall
    "building_halloway_boathouse": lambda: cottage(6, 5, 3, "clap", CLAP_BLUE, "gable", SHINGLE_BROWN, seed=93,
        curtains=CURT_WARM, extras=(("net", 4), ("barrel", 80,))),
    # Granny Ashby's cottage in the Eastwood: wattle and timber, a moss roof, herbs everywhere
    "building_ashby_cottage": lambda: cottage(6, 5, 3, "timber", PLASTER_Y, "gable", ROOF_GREEN, seed=95, moss=0.8,
        curtains=CURT_GOLD, box=FLOWERS_PINK, extras=(("planter", 2, FLOWERS_PINK[1]), ("planter", 14, FLOWERS_BLUE[0]), ("bush", 78, 18), ("ivy", 90, 30))),
}

WHAT = {
    "building_marlow_apothecary": ("Dessa's apothecary on the square", (6, 6)),
    "building_gilt_company": ("Lucan's trading office on the square", (5, 6)),
    "building_keepers_lodge": ("Ilse Thorne's lodge by the Pact Stone", (5, 5)),
    "building_tolliver_cottage": ("Bram's cottage, Hollyhock Lane", (5, 6)),
    "building_hollyhock_cottage": ("Junie's cottage, Hollyhock Lane", (5, 6)),
    "building_rook_cottage": ("Tobin and Corin's cottage, Hollyhock Lane", (6, 6)),
    "building_pryor_surgery": ("Doc Pryor's surgery and house", (8, 7)),
    "building_reeve_lumber_yard": ("Otto's lumber yard, Main Street", (8, 6)),
    "building_post_station": ("Lyle's post station, East Road", (6, 6)),
    "building_watch_house": ("Joss's watch house at the east gate", (5, 5)),
    "building_green_boarding_house": ("The boarding house on Mill Green", (7, 6)),
    "building_halloway_boathouse": ("Wren and Moss's boathouse by the ferry", (6, 5)),
    "building_ashby_cottage": ("Granny Ashby's cottage in the Eastwood", (6, 5)),
}

if __name__ == "__main__":
    import sys
    from PIL import Image
    names = sys.argv[1:] or list(COTTAGES)
    for n in names:
        im = COTTAGES[n]()
        bg = Image.new("RGBA", (im.width + 24, im.height + 16), (78, 128, 60, 255))
        bg.alpha_composite(im, (12, 8))
        bg.resize((bg.width * 4, bg.height * 4), Image.NEAREST).save(f"/tmp/{n}_x4.png")
        print(n, im.size)
