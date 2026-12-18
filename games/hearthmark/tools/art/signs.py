"""Hanging name signs for every building (Dec 17, after Alex: "these signs still look ugly").

Each sign is two images, both at 16-px-art scale (the game draws them 2x):
  sign_<slug>.png      the iron bracket, two chains and the painted board, blank
  signtext_<slug>.png  just the lettering, same size, so the game can fade the
                       name in as you walk up to the door
The board hangs from a short iron rail along the top of the image; the game
hangs it by the top centre, from the eave above the door. Lettering is a hand-drawn 5 x 7 capitals font (GLYPHS), so every
pixel of every letter is square.

Preview: python3 signs.py -> /tmp/signs_x4.png
"""
import os
from PIL import Image
from pal import hexc, new, mix


IRON = [hexc(h) for h in ("141218", "24202a", "3a3440", "56505c")]
WOOD = [hexc(h) for h in ("1e1214", "3a2220", "5a3628", "744630", "8e5a3a", "a8704a", "c48c5c")]
PAINT = {   # board colour per building: [shadow, base, light], and the letter colour
    "default": ([hexc("2a3a2c"), hexc("3c5440"), hexc("527058")], hexc("f4e6c0")),
}
BOARDS = {
    "The Lantern": ("4a1e18", "6e2c22", "8e3e2e", "f8dc88"),
    "Varga Tailoring": ("3a1630", "56224a", "703066", "f4dcc8"),
    "Strand Smithy": ("1e2026", "2e323a", "424852", "e8c070"),
    "Whitlock Barn": ("4a1614", "6a2420", "88342a", "f4e6c0"),
    "Ostby House": ("2a3a1e", "3e5428", "566e36", "f4e6c0"),
    "Marlow Apothecary": ("16121c", "241c2c", "362a42", "c8a8e8"),
    "Gilt & Company": ("141a24", "1e2836", "2c3a4e", "e8c060"),
    "Keeper's Lodge": ("26282a", "3a3e40", "50565a", "e8e0c8"),
    "Pryor Surgery": ("1a2a3a", "264058", "345878", "f0f0f0"),
    "Schoolhouse": ("1a2a44", "263c60", "345080", "f4e6c0"),
    "Reeve's House": ("3a1a16", "582820", "74362a", "f4e6c0"),
    "Reeve Lumber Yard": ("3a2416", "56361e", "704a28", "f4e6c0"),
    "Post Station": ("4a1414", "6c1e1e", "8a2a26", "f8f0d8"),
    "Watch House": ("1c1c20", "2a2a30", "3a3a42", "e8c070"),
    "Green Boarding House": ("24361e", "34502a", "466a36", "f4e6c0"),
    "Halloway Boathouse": ("1a2c3a", "264256", "325a72", "f4e6c0"),
    "Ashby Cottage": ("2a301a", "3e4a26", "546434", "f0e0a8"),
    "Tolliver Cottage": ("3a2a14", "56401e", "70562a", "f4e6c0"),
    "Hollyhock Cottage": ("4a1e2a", "6a2c3c", "883c50", "f8e8e8"),
    "Rook Cottage": ("22222a", "34343e", "484854", "e8d8b8"),
}

# A 5 x 7 capitals font, drawn by hand (signs are painted in capitals).
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "'": ["#", "#", ".", ".", ".", ".", "."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}

def text_image(label):
    label = label.upper()
    w = sum(len(GLYPHS[ch][0]) + 1 for ch in label) - 1
    im = Image.new("L", (w, 7), 0)
    x = 0
    for ch in label:
        g = GLYPHS[ch]
        for y, row in enumerate(g):
            for dx, c in enumerate(row):
                if c == "#":
                    im.putpixel((x + dx, y), 255)
        x += len(g[0]) + 1
    return im

def sign(label):
    cols = BOARDS.get(label)
    if cols:
        board = [hexc(c) for c in cols[:3]]
        ink = hexc(cols[3])
    else:
        board, ink = PAINT["default"]
    txt = text_image(label)
    tw, th = txt.size
    bw = tw + 12
    bh = th + 10
    top = 7                         # board's top edge (bracket and chains above it)
    W, H = bw + 4, top + bh + 1
    im = new(W, H)
    letters = new(W, H)
    p = lambda x, y, c: im.putpixel((x, y), c) if 0 <= x < W and 0 <= y < H else None
    # the bracket: an iron arm from the wall at the left, with a scroll under it
    for x in range(0, W - 1):
        p(x, 1, IRON[2]); p(x, 2, IRON[1])
    p(W - 2, 1, IRON[3]); p(W - 2, 2, IRON[2]); p(W - 2, 3, IRON[1])
    for y in range(0, 7):
        p(0, y, IRON[1]); p(1, y, IRON[2])
    for (x, y) in ((2, 4), (3, 5), (4, 5), (5, 5), (6, 4), (6, 3), (5, 3)):
        p(x, y, IRON[2])
    # two chains down to the board's corners
    for cx in (5, W - 6):
        for y in range(3, top):
            p(cx, y, IRON[3] if y % 2 else IRON[1])
            if y % 2 == 0:
                p(cx - 1, y, IRON[2]); p(cx + 1, y, IRON[2])
    # the board: outline, painted face with a bevel, a fine inset border
    x0, y0 = 2, top
    x1, y1 = x0 + bw - 1, y0 + bh - 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            corner = (x in (x0, x1)) and (y in (y0, y1))
            if corner:
                continue
            edge = x in (x0, x1) or y in (y0, y1)
            if edge:
                c = WOOD[0]
            elif y == y0 + 1 or x == x0 + 1:
                c = board[2]
            elif y == y1 - 1 or x == x1 - 1:
                c = board[0]
            else:
                c = board[1]
                # faint wood grain under the paint
                if (x * 7 + y * 13) % 23 == 0:
                    c = board[0]
            p(x, y, c)
    for x in range(x0 + 3, x1 - 2):
        p(x, y0 + 2, ink[:3] + (90,)); p(x, y1 - 2, ink[:3] + (90,))
    for y in range(y0 + 3, y1 - 2):
        p(x0 + 2, y, ink[:3] + (90,)); p(x1 - 2, y, ink[:3] + (90,))
    # little bolt heads where the chains meet the board
    for cx in (5, W - 6):
        p(cx, y0, IRON[3]); p(cx, y0 + 1, IRON[2])
    # the lettering (separate image), with a one-pixel dark drop shadow
    tx = x0 + (bw - tw) // 2
    ty = y0 + (bh - th) // 2 - 1
    for y in range(th):
        for x in range(tw):
            if txt.getpixel((x, y)):
                sx, sy = tx + x + 1, ty + y + 1
                if letters.getpixel((sx, sy))[3] == 0:
                    letters.putpixel((sx, sy), board[0])
    for y in range(th):
        for x in range(tw):
            if txt.getpixel((x, y)):
                letters.putpixel((tx + x, ty + y), ink)
    return im, letters

def all_signs(names):
    out = {}
    for n in names:
        im, letters = sign(n)
        out[n] = (im, letters)
    return out

if __name__ == "__main__":
    ims = []
    for n in BOARDS:
        a, b = sign(n)
        a.alpha_composite(b)
        ims.append(a)
    W = max(i.width for i in ims) + 8
    H = sum(i.height + 4 for i in ims)
    sheet = Image.new("RGBA", (W * 2, (H + 1) // 2 + 20), (78, 128, 60, 255))
    y, col = 4, 0
    for i in ims:
        if y + i.height > sheet.height:
            y, col = 4, 1
        sheet.alpha_composite(i, (4 + col * W, y))
        y += i.height + 4
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save("/tmp/signs_x4.png")
    print(sheet.size)

# ---------------------------------------------------------------------------
# Emblem signs (Dec 17, second pass). A real hanging sign: an iron arm out from
# the wall, a small painted board on two chains, and a picture of the trade on
# it (a lantern, an anvil, a spool...). The building's name is not painted on;
# the game shows it in a small label as you walk up (art.gd hanging_sign).
# Emblems are 12 x 10: "a" = the sign's ink colour, "b" = the accent, "c" = dark.
EMBLEMS = {
    "The Lantern": ("f8c040", ["....cccc....", "...c....c...", "..cccccccc..", "..cabbbbac..", "..cabbbbac..",
                               "..cabaabac..", "..cabbbbac..", "..cccccccc..", "....cccc....", "............"]),
    "Strand Smithy": ("e8702a", ["............", "...b..b.....", "....bb......", "aaaaaaaaaa..", ".aaaaaaaaaaa",
                                 "..aaaaaaaa..", "....aaaa....", "....aaaa....", "..aaaaaaaa..", "............"]),
    "Varga Tailoring": ("d84a6a", [".........a..", "........a...", ".cccccc.a...", ".bbbbbba....", ".bcbcbab....",
                                   ".bbbbba.....", ".bcbcab.....", ".bbbabb.....", ".cccccc.....", "............"]),
    "Whitlock Barn": ("e8e0d0", ["............", ".c........c.", ".ccbbbbbbcc.", "..bbbbbbbb..", "..bcbbbbcb..",
                                 "..bbbbbbbb..", "...bbaabb...", "...baccab...", "....aaaa....", "............"]),
    "Ostby House": ("e8c050", ["....b.b.....", "...b.b.b....", "....bbb.b...", "...b.b.b....", ".....b......",
                               "....cbc.....", ".....b......", "....b.b.....", "...b...b....", "............"]),
    "Marlow Apothecary": ("8ad070", ["........c...", ".......c....", "......c.....", ".aaaaaaaaaa.", ".abbbbbbbba.",
                                     "..abbbbbba..", "..aaaaaaaa..", "....aaaa....", "...aaaaaa...", "............"]),
    "Gilt & Company": ("e8c060", [".......ccc..", "......cddbc.", "......cdabec", "......cbabec", "..cccccbbec.", ".cddddddcc..", ".cbbbbbbc...", ".ceeeeeec...", ".cbbbbbbc...", "..cccccc...."]),
    "Keeper's Lodge": ("e8c060", ["............", "..bbb.......", ".b...b......", ".b...bbbbbbb", ".b...b..b.b.",
                                  "..bbb...b.b.", "............", "............", "............", "............"]),
    "Pryor Surgery": ("78b8e8", ["....aaaa....", "....cccc....", "...abbbba...", "..abbbbbba..", "..abaaaaba..",
                                 "..abaaaaba..", "..abbbbbba..", "..abbbbbba..", "...aaaaaa...", "............"]),
    "Schoolhouse": ("e8c050", ["............", ".aaaa.aaaa..", ".abbacabba..", ".abbacabba..", ".abbacabba..",
                               ".abbacabba..", ".aaaacaaaa..", "......c.....", "............", "............"]),
    "Reeve's House": ("e8c060", ["......b.....", ".bbbbbbbbbb.", ".b...b...b..", "aaa..b..aaa.", ".a...b...a..",
                                 ".....b......", "....bbb.....", "...bbbbb....", "............", "............"]),
    "Reeve Lumber Yard": ("e0b070", ["............", "...aaa......", "..aaaac.....", "..aaacb.....", "...ac.b.....", "......b.....", "..ccccbccc..", ".cdbbbbbbec.", ".cbebbebbec.", "..cccccccc.."]),
    "Post Station": ("f4e6c0", ["............", ".aaaaaaaaaa.", ".ba......ab.", ".a.a....a.a.", ".a..a..a..a.",
                                ".a...aa...a.", ".a........a.", ".aaaaaaaaaa.", "............", "............"]),
    "Watch House": ("e8c070", [".....cc.....", "....bbbb....", "...bbbbbb...", "...bbbbbb...", "...bbbbbb...",
                               "..bbbbbbbb..", ".bbbbbbbbbb.", ".....cc.....", "............", "............"]),
    "Green Boarding House": ("f4e6c0", ["............", "a...........", "a.bb........", "a.bbaaaaaaa.", "aaaaaaaaaaaa",
                                        "a..........a", "a..........a", "............", "............", "............"]),
    "Halloway Boathouse": ("e0e8f0", [".....a......", "....aaa.....", ".....a......", ".....a......", ".a...a...a..",
                                      ".aa..a..aa..", "..aa.a.aa...", "...aaaaa....", "............", "............"]),
    "Ashby Cottage": ("e8a8c0", ["...a..a.....", "....a..a....", "............", ".cccccccc...", ".cdbbbbbecc.", ".cdbbbbbec.c", "..cdbbbec.c.", "...cbbec.c..", ".aaaaaaaaa..", "..cccccccc.."]),
    "Tolliver Cottage": ("e8b060", [".........cc.", "........c...", ".......c....", "..bbb.c.....", ".bbbbc......",
                                    "..bbcb......", ".bbbbbb.....", ".bbbbbb.....", "..bbbb......", "............"]),
    "Hollyhock Cottage": ("f080a8", ["....bbb.....", "...bbabb....", "....bbb.....", "...bbbbb....", "..bbbabbb...",
                                     "...bbbbb....", ".....c......", "....cc......", ".....c......", "............"]),
    "Rook Cottage": ("8888a0", ["............", "...ccc......", "..cbacc.....", "eecbccc.....", "...cccccc...", "...cdbbccc..", "....cbbbccc.", ".....cccc.cc", "......c.c...", ".....cc.cc.."]),
}

def emblem_sign(label):
    cols = BOARDS.get(label)
    board = [hexc(c) for c in cols[:3]] if cols else PAINT["default"][0]
    ink = hexc(cols[3]) if cols else PAINT["default"][1]
    accent_hex, rows = EMBLEMS.get(label, ("f4e6c0", ["............"] * 10))
    accent = hexc(accent_hex)
    dark = hexc("1a1214")
    bw, bh = 18, 15                 # the board
    arm = 23                        # iron arm length from the wall
    W, H = arm + 2, 6 + bh + 1
    im = new(W, H)
    p = lambda x, y, c: im.putpixel((x, y), c) if 0 <= x < W and 0 <= y < H else None
    # wall plate and arm, with a curled brace under it
    for y in range(0, 6):
        p(0, y, IRON[1]); p(1, y, IRON[2])
    for x in range(1, arm + 1):
        p(x, 1, IRON[3] if x % 5 else IRON[2]); p(x, 2, IRON[1])
    p(arm + 1, 1, IRON[2]); p(arm + 1, 2, IRON[1])
    for (x, y) in ((2, 5), (3, 4), (4, 4), (5, 3), (6, 3), (7, 3), (3, 6), (2, 6)):
        p(x, y, IRON[2])
    # board hangs centred under the outer half of the arm
    x0 = arm - bw + 2
    y0 = 6
    for cx in (x0 + 3, x0 + bw - 4):
        for y in range(3, y0):
            p(cx, y, IRON[3] if y % 2 else IRON[1])
    x1, y1 = x0 + bw - 1, y0 + bh - 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            if x in (x0, x1) or y in (y0, y1):
                c = WOOD[0]
            elif y == y0 + 1 or x == x0 + 1:
                c = board[2]
            elif y == y1 - 1 or x == x1 - 1:
                c = board[0]
            else:
                c = board[1]
            p(x, y, c)
    # gilt inset frame
    # (one solid colour, halfway between gilt and board: no see-through pixels)
    gilt = tuple((a * 110 + b * 145) // 255 for a, b in zip(ink[:3], board[1][:3])) + (255,)
    for x in range(x0 + 2, x1 - 1):
        p(x, y0 + 2, gilt); p(x, y1 - 2, gilt)
    for y in range(y0 + 2, y1 - 1):
        p(x0 + 2, y, gilt); p(x1 - 2, y, gilt)
    # the emblem, with a 1 px drop shadow
    ex, ey = x0 + 3, y0 + 3
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                if im.getpixel((ex + x + 1, ey + y + 1))[:3] != ink[:3]:
                    p(ex + x + 1, ey + y + 1, board[0])
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "a":
                p(ex + x, ey + y, ink)
            elif ch == "b":
                p(ex + x, ey + y, accent)
            elif ch == "c":
                p(ex + x, ey + y, dark)
            elif ch == "d":
                p(ex + x, ey + y, mix(accent, hexc("ffffff"), 0.45))   # lit side of the picture
            elif ch == "e":
                p(ex + x, ey + y, mix(accent, dark, 0.4))              # shaded side
    for cx in (x0 + 3, x0 + bw - 4):
        p(cx, y0, IRON[3])
    return im

if __name__ == "__main__" and os.environ.get("EMBLEMS"):
    ims = [emblem_sign(n) for n in BOARDS]
    sheet = Image.new("RGBA", (5 * 30, 4 * 26), (120, 110, 100, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, ((i % 5) * 30 + 2, (i // 5) * 26 + 2))
    sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).save("/tmp/emblems_x5.png")
    print("saved /tmp/emblems_x5.png")
