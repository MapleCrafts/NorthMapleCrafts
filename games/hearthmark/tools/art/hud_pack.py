"""
Pack screen pieces (12-18 afternoon), in the same honey-wood and paper skin
as hud3.py, drawn at 4 screen pixels per art pixel like the rest of the HUD.

  ui9_tab, ui9_tab_sel   10 x 10, 9-slice margin 3: the page tabs above the
                         pack (Pack, Skills). The bottom rows hide under the
                         panel's frame.
  ui9_button, ui9_button_hot  8 x 8, margin 3: a raised wooden button
  ui_seg_off/on          3 x 5: one level on a skill bar
  ui_seg_off_u/on_u      3 x 7: a level that unlocks a building (brass cap)
  ui_portrait_bg         40 x 46: sky, hills and a fence behind your portrait
  ui_skill_<id>          9 x 9: an icon for each of the 15 trade skills

Preview: python3 hud_pack.py -> /tmp/hud_pack.png
"""
from pal import hexc, new, put
from hud3 import OUT, OAK, WAL, BRASS, icon

INK = OUT


def tab(sel=False):
    n = 10
    im = new(n, n)
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x)
            if d == 0:
                c = OUT
            elif d == 1:
                lit = y == 1 or x == 1
                if sel:
                    c = BRASS[4] if lit and x < n - 2 else BRASS[2]
                else:
                    c = OAK[4] if lit and x < n - 2 else OAK[2]
            else:
                c = WAL[3] if sel else WAL[1]
            put(im, x, y, c)
    put(im, 0, 0, (0, 0, 0, 0)); put(im, n - 1, 0, (0, 0, 0, 0))
    return im


def button(hot=False):
    n = 8
    im = new(n, n)
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x, n - 1 - y)
            if d == 0:
                c = OUT
            elif y == n - 2:
                c = OAK[1]                       # the button's lower lip, in shadow
            elif d == 1:
                c = (OAK[5] if hot else OAK[4]) if (y == 1 or x == 1) else OAK[2]
            else:
                c = OAK[4] if hot else OAK[3]
            put(im, x, y, c)
    for (x, y) in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)):
        put(im, x, y, (0, 0, 0, 0))
    return im


GREEN = [hexc("2e5a1c"), hexc("4a8a2a"), hexc("78b83a"), hexc("b4e060")]


def seg(on, unlock):
    """One level on a skill bar: a flat little block, lit along the top. A
    level that unlocks a building is 2 px taller with a brass cap."""
    h = 7 if unlock else 5
    im = new(3, h)
    for y in range(h):
        for x in range(3):
            if unlock and y < 2:
                c = BRASS[3] if y == 0 else BRASS[1]
            elif on:
                c = GREEN[3] if y == h - 5 else GREEN[1] if y == h - 1 else GREEN[2]
            else:
                c = WAL[0] if y < h - 1 else OAK[2]
            put(im, x, y, c)
    return im


def portrait_bg():
    W, H = 40, 46
    im = new(W, H)
    sky = [hexc("8cc8e8"), hexc("a8d8f0"), hexc("c4e6f4")]
    hill_far, hill_near = hexc("8ab070"), hexc("6a9a4a")
    grass = [hexc("4a8a2a"), hexc("5ea232"), hexc("78b83a")]
    for y in range(H):
        for x in range(W):
            c = sky[0] if y < 12 else sky[1] if y < 22 else sky[2]
            put(im, x, y, c)
    # one soft cloud
    for (x0, x1, y) in ((7, 13, 9), (5, 16, 10), (6, 15, 11)):
        for x in range(x0, x1):
            put(im, x, y, hexc("f4faff") if y < 11 else hexc("e0eef6"))
    # far hills, then near hills
    import math
    for x in range(W):
        top = 27 + int(round(2.5 * math.sin(x / 6.5 + 1.0)))
        for y in range(top, H):
            put(im, x, y, hill_far)
        top2 = 32 + int(round(2 * math.sin(x / 5.0 + 3.1)))
        for y in range(top2, H):
            put(im, x, y, hill_near)
    for y in range(37, H):
        for x in range(W):
            put(im, x, y, grass[1] if y > 37 else grass[2])
    for x in range(1, W, 4):
        put(im, x, 39 + (x // 4) % 3, grass[0])
    # a rail fence across the back
    fence, fence_s = hexc("c89058"), hexc("8e4a1c")
    for x in range(W):
        put(im, x, 33, fence); put(im, x, 34, fence_s)
    for x in range(2, W, 9):
        for y in range(31, 38):
            put(im, x, y, fence if y < 37 else fence_s)
            put(im, x + 1, y, fence_s)
    return im


# --- the 15 skill icons, 9 x 9, lit from the top left -----------------------------
SK = {
    "fieldwork": (["....g....",
                   "..lLg....",
                   ".lLLgLL..",
                   "..L.gLLl.",
                   "....g.L..",
                   "....g....",
                   ".ooooooo.",
                   "osdsssdso",
                   ".ooooooo."],
                  {"g": "3a6a1c", "L": "6aaa32", "l": "a8d858", "o": "4a2210", "s": "8a5a2a", "d": "5e3414"}),
    "orchard": (["....b....",
                 "....bLl..",
                 "...b.LL..",
                 ".oo.oo...",
                 "ohrorrro.",
                 "ohrrrrro.",
                 "orrrrrdo.",
                 ".orrrdo..",
                 "..oooo..."],
                {"b": "6e3414", "L": "4a8a2a", "l": "8ac848", "o": "5a1010", "r": "d43a2a", "h": "ffa080", "d": "9a2218"}),
    "milling": (["..o...o..",
                 "...ooo...",
                 "..owwwo..",
                 ".owhwwwo.",
                 ".owwwwso.",
                 ".owwwwso.",
                 ".owwwsso.",
                 ".osssssо.",
                 "..ooooo.."],
                {"o": "6a4a2a", "w": "f2e4c4", "h": "fffaf0", "s": "c8b08a"}),
    "husbandry": (['hh.....hh', '.hoooooh.', 'oowwbbwoo', '.owPwwPo.', '.owwwbbo.', '..opppo..', '..oNpNo..', '...ooo...', '.........'],
        {'h': 'f0e4c0', 'o': '2a1a10', 'w': 'f4f0e8', 'b': '5a3a22', 'P': '1a1008', 'p': 'f0a8a0', 'N': 'a05050'}),
    "dairy": ([".ooooo...",
               ".oggdo...",
               "..ooo....",
               ".ohwwo...",
               "ohwwwgo..",
               "ohwwwgo..",
               "ohrrrgo..",
               "ohwwwgo..",
               ".ooooo..."],
              {"o": "4a4a5a", "w": "dce4ec", "h": "ffffff", "g": "9aa6b4", "d": "6a7482", "r": "4a84d0"}),
    "hides": (['..oo.oo..', '.ohhohwo.', 'ohhwwwwso', '.owwhwwso', 'ohwwwwwso', '.owwwwsso', 'oswwsssso', '.ooo.ooo.', '.........'],
        {'o': '6a5a4a', 'w': 'f0e8d8', 'h': 'ffffff', 's': 'c8baa4'}),
    "sewing": (['owwwwwwwo', 'ooooooooo', '.oRrrrdo.', '.orRrrdo.', '.orrRrdo.', '.orrrRdo.', 'ooooooooo', 'oWWWWWWWo', '.ooooooo.'],
        {'o': '4a2210', 'w': 'e49c46', 'W': 'b0662a', 'r': 'd65a2a', 'R': 'f0a060', 'd': 'a8341a'}),
    "weaving": (["oooooooo.",
                 "obBbBbBo.",
                 "oBbBbBbo.",
                 "obBbBbBo.",
                 "oBbBbBbo.",
                 "obBbBbBo.",
                 "oooooooo.",
                 ".o....o..",
                 "........."],
                {"o": "2a3a5a", "b": "4a6ab0", "B": "8aaae0"}),
    "finery": ([".........",
                "oo.....oo",
                "oRo...oRo",
                "orRoooRro",
                "orroKorro",
                "oroo.oodo",
                "oo.oro.oo",
                "...oro...",
                "...o.o..."],
               {"o": "5a1028", "r": "c83a6a", "R": "f080a8", "d": "8a1a40", "K": "f0b030"}),
    "kitchen": ([".........",
                 "...ooo...",
                 ".oooooooo",
                 "oogggggo.",
                 ".ohgggdo.",
                 ".ohgggdo.",
                 ".oggdddo.",
                 "..ooooo..",
                 "........."],
                {"o": "2a2a32", "g": "6a6a78", "h": "a8a8b8", "d": "4a4a56"}),
    "baking": (['.........', '...oooo..', '.oohhhoo.', 'ohhchcbdo', 'ohbbcbcdo', 'obbbbbddo', '.odddddo.', '..ooooo..', '.........'],
        {'o': '5e2a0a', 'h': 'f0b860', 'b': 'd08a30', 'd': 'a05a18', 'c': 'fff0c0'}),
    "preserving": (["........o",
                    "......ooo",
                    "....oohyo",
                    "..oohyyyo",
                    "oohyyyyyo",
                    "oyyyyyyyo",
                    "oyyoyyody",
                    "oddddddddo"[:9],
                    "ooooooooo"],
                   {"o": "6a4a0a", "h": "fff0a0", "y": "f0c840", "d": "c89a20"}),
    "mining": (["..ooooo..",
                ".ohgggdo.",
                "oho.w.odo",
                "oo..w..oo",
                "....w....",
                "....W....",
                "....w....",
                "....W....",
                "....o...."],
               {"o": "2a2a32", "g": "8a8a9a", "h": "c8c8d8", "d": "5a5a68", "w": "b0662a", "W": "8e4a1c"}),
    "smelting": ([".........",
                  ".........",
                  "...ooooo.",
                  "..ohhhgo.",
                  ".ohggggdo",
                  "ooooooodo",
                  "ogggggddo",
                  "ooooooooo",
                  "........."],
                 {"o": "2a2a32", "g": "8a8a9a", "h": "d8d8e8", "d": "5a5a68"}),
    "forging": (['.........', 'oooooooo.', 'ohhhhhhgo', '.oogggddo', '...oggdo.', '...ogdo..', '..oggddo.', '.oggggddo', '.oooooooo'],
        {'o': '2a2a32', 'g': '8a8a9a', 'h': 'c8c8d8', 'd': '5a5a68'}),
}


BIN = ["...ooo...",
       "ooooooooo",
       "ohhhhhhgo",
       "ooooooooo",
       ".ohgdgdo.",
       ".ohgdgdo.",
       ".ohgdgdo.",
       ".ohgdgdo.",
       ".ogggggo.",
       "..ooooo.."]
BIN_OPEN = ["..ooo....",
            ".ooooooo.",
            "ohhhhhhgo",
            ".ooooooo.",
            "ooooooooo",
            ".ohgdgdo.",
            ".ohgdgdo.",
            ".ohgdgdo.",
            ".ogggggo.",
            "..ooooo.."]
BIN_PAL = {"o": "2a2a32", "h": "c8c8d0", "g": "8a8a96", "d": "5a5a66"}


def skill_icon(k):
    rows, pal = SK[k]
    rows = [r.replace("о", "o").ljust(9, ".")[:9] for r in rows]
    return icon(rows, {ch: hexc(v) for ch, v in pal.items()})


def all_pack():
    out = {
        "ui9_tab": (tab(), "page tab", "10 x 10, 9-slice margin 3, drawn 4x"),
        "ui9_tab_sel": (tab(True), "page tab, open page", "10 x 10, 9-slice margin 3, drawn 4x"),
        "ui9_button": (button(), "wooden button", "8 x 8, 9-slice margin 3, drawn 4x"),
        "ui9_button_hot": (button(True), "wooden button, hovered", "8 x 8, 9-slice margin 3, drawn 4x"),
        "ui_seg_off": (seg(False, False), "skill bar level, not reached", "3 x 5"),
        "ui_seg_on": (seg(True, False), "skill bar level, reached", "3 x 5"),
        "ui_seg_off_u": (seg(False, True), "skill bar level with a building, not reached", "3 x 7"),
        "ui_seg_on_u": (seg(True, True), "skill bar level with a building, reached", "3 x 7"),
        "ui_portrait_bg": (portrait_bg(), "backdrop behind your portrait", "40 x 46, drawn 4x"),
    }
    bp = {ch: hexc(v) for ch, v in BIN_PAL.items()}
    out["ui_bin"] = (icon(BIN, bp), "the bin in the pack", "9 x 10, drawn 4x")
    out["ui_bin_open"] = (icon(BIN_OPEN, bp), "the bin, lid lifted", "9 x 10, drawn 4x")
    for k in SK:
        out["ui_skill_" + k] = (skill_icon(k), "skill icon: " + k, "9 x 9, drawn 4x")
    return out


if __name__ == "__main__":
    from PIL import Image
    a = all_pack()
    c = Image.new("RGBA", (240, 60), (242, 210, 154, 255))
    x, y = 2, 2
    for k, (im, _, _) in a.items():
        if x + im.width > 238:
            x, y = 2, y + 48
        c.alpha_composite(im, (x, y))
        x += im.width + 3
    c.resize((c.width * 5, c.height * 5), Image.NEAREST).save("/tmp/hud_pack.png")
