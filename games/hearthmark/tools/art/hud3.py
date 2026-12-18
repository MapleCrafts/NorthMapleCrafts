"""
HUD skin, third take (12-18 morning). Alex: "The hud doesn't look good still."

The Dec 17 HUD was smooth vector cards (rounded, see-through, thin gold
line) over a pixel-art world: two art styles on one screen. This skin draws
every box as pixel art, lit from the top left like the world, at 2 screen
pixels per art pixel for every HUD piece (frames and icons alike, one grid
across the whole HUD).

  ui9_panel      16 x 16, 9-slice margin 6: an oak frame with brass corner
                 pins round a dark walnut board (clock, goals, roster)
  ui9_pill       8 x 8, margin 3: a slimmer frame for one-line boxes
                 (prompts, toasts, the area name, the item tag)
  ui9_slot       12 x 12, margin 3: an item slot sunk into the board
  ui9_slot_sel   12 x 12, margin 3: the selected slot, framed in brass
  ui_coin, ui_sun, ui_moon, ui_cloud, ui_rain, ui_snow, ui_season_0..3,
  ui_check_off, ui_check_on: small pixel icons for the clock card and goals

Edges and centres are a single colour along their length, so stretching a
9-slice never smears a pattern. Preview: python3 hud3.py -> /tmp/hud3.png
"""
from pal import hexc, new, put
from ground import P

OUT = hexc("1a0f0a")
OAK = P("2a180e", "462a17", "66401f", "86582b", "a6743a", "c49450")
WAL = P("1e130d", "2a1b12", "352318", "40291d")
BRASS = P("4a3410", "7a5a1c", "b08a34", "dcb85a", "f6e08e")
CREAM = hexc("f4ead2")


def nine_frame(n, frame, corner_pin=True, shadow=True):
    """A square of n x n: dark outline, an oak frame `frame` px wide, a dark
    inner line, walnut board inside with a 1 px shadow under the top rail."""
    im = new(n, n)
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x, n - 1 - y)
            if d == 0:
                c = OUT
            elif d <= frame:
                top_left = (y <= frame and y <= n - 1 - x) or (x <= frame and x <= n - 1 - y)
                c = OAK[4] if top_left else OAK[2]
                if d == 1 and top_left:
                    c = OAK[5]                      # the lit outer edge of the frame
                if d == frame:
                    c = OAK[3] if top_left else OAK[1]
            elif d == frame + 1:
                c = OUT
            else:
                c = WAL[2]
                if y == frame + 2 and shadow:
                    c = WAL[1]                      # shadow under the top rail
            put(im, x, y, c)
    # round the outer corners by one pixel
    for (x, y) in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)):
        put(im, x, y, (0, 0, 0, 0))
    for (x, y) in ((1, 1), (n - 2, 1), (1, n - 2), (n - 2, n - 2)):
        put(im, x, y, OUT)
    if corner_pin:
        for (x, y) in ((2, 2), (n - 3, 2), (2, n - 3), (n - 3, n - 3)):
            put(im, x, y, BRASS[3])
        put(im, 2, 2, BRASS[4])
    return im


def slot(sel=False):
    n = 12
    im = new(n, n)
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x, n - 1 - y)
            if sel:
                if d == 0:
                    c = BRASS[1]
                elif d == 1:
                    c = BRASS[4] if (y <= 1 or x <= 1) and not (y >= n - 2 or x >= n - 2) else BRASS[2]
                elif d == 2:
                    c = BRASS[1]
                else:
                    c = WAL[3]
            else:
                if d == 0:
                    c = OAK[3] if (y == n - 1 or x == n - 1) else OUT      # lit rim below, dark lip above
                elif d == 1 and (y == 1 or x == 1):
                    c = WAL[0]                                        # the slot's shadowed inner wall
                else:
                    c = WAL[1]
            put(im, x, y, c)
    for (x, y) in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)):
        put(im, x, y, (0, 0, 0, 0))
    return im


def icon(rows, cols):
    h, w = len(rows), len(rows[0])
    im = new(w, h)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in cols:
                put(im, x, y, cols[ch])
    return im


COIN = ["..ooo..",
        ".oyyho.",
        "oyyhyyo",
        "oyhyydo",
        "oyyyddo",
        ".oddmo.",
        "..ooo.."]
SUN = ["....s....",
       ".s.....s.",
       "...ooo...",
       "..oyyyo..",
       "s.oyhyo.s",
       "..oyyyo..",
       "...ooo...",
       ".s.....s.",
       "....s...."]
MOON = ["...oooo..",
        "..ohhyo..",
        ".ohyo....",
        ".ohyo....",
        ".ohyo....",
        ".ohyyo...",
        "..ohyyoo.",
        "...oooo..",
        "........."]
CLOUD = ["....ooo....",
         "..ooehho...",
         ".oehhhhhoo.",
         "oehhhhhhheo",
         "oeeeeeeeeeo",
         ".ooooooooo."]
SNOW = ["...b...",
        ".b.b.b.",
        "..bbb..",
        "bbbwbbb",
        "..bbb..",
        ".b.b.b.",
        "...b..."]
CHECK_OFF = ["ooooooo",
             "odddddo",
             "od...do",
             "od...do",
             "od...do",
             "odddddo",
             "ooooooo"]
CHECK_ON = ["ooooooo",
            "oggggko",
            "ogggkgo",
            "okgkggo",
            "ogkgggo",
            "ogggggo",
            "ooooooo"]
SEASON = [
    ["..p.p..", ".ppppp.", "pppypp.", ".ppppp.", "..p.p..", "...g...", "..gg..."],   # spring blossom
    ["...y...", ".y.y.y.", "..yyy..", "yyyhyyy", "..yyy..", ".y.y.y.", "...y..."],   # summer sun
    ["....oo.", "..oaao.", ".oaaao.", "oaaaao.", "oaaao..", ".oao...", "o......"],   # autumn leaf
    ["...b...", ".b.b.b.", "..bbb..", "bbbwbbb", "..bbb..", ".b.b.b.", "...b..."],   # winter flake
]


def all_hud():
    y = {"o": hexc("6a3e0c"), "y": hexc("f0b832"), "h": hexc("fde88a"), "d": hexc("c08218"), "m": hexc("a06a10")}
    sun = {"o": hexc("c8781a"), "y": hexc("f8c43a"), "h": hexc("fff0a8"), "s": hexc("f0a030")}
    moon = {"o": hexc("8a8264"), "h": hexc("fbf4d8"), "y": hexc("e4dab0")}
    cloud = {"o": hexc("5a6478"), "e": hexc("c2cad8"), "h": hexc("eef1f6")}
    snow = {"b": hexc("dce8f4"), "w": hexc("ffffff")}
    chk = {"o": OUT, "d": OAK[2], "g": hexc("6cc04a"), "k": hexc("eaf6d0")}
    seas = {"p": hexc("f0a0c0"), "y": hexc("f8c43a"), "h": hexc("fff0a8"), "g": hexc("5aa040"),
            "o": hexc("6a2a10"), "a": hexc("e0702a"), "b": hexc("cfe2f4"), "w": hexc("ffffff")}
    rain = new(11, 10)
    rain.alpha_composite(icon(CLOUD, cloud), (0, 0))
    for (x, yy) in ((2, 7), (5, 8), (8, 7)):
        put(rain, x, yy, hexc("7ab4f0")); put(rain, x, yy + 1, hexc("4a84d0"))
    snowc = new(11, 10)
    snowc.alpha_composite(icon(CLOUD, cloud), (0, 0))
    for (x, yy) in ((2, 7), (5, 8), (8, 7)):
        put(snowc, x, yy, hexc("ffffff")); put(snowc, x, yy + 1, hexc("c4d6ea"))
    out = {
        "ui9_panel": (nine_frame(16, 3), "HUD box: oak frame, brass pins, walnut board", "16 x 16, 9-slice margin 6, drawn 2x"),
        "ui9_pill": (nine_frame(8, 1, corner_pin=False, shadow=False), "HUD one-line box", "8 x 8, 9-slice margin 3, drawn 2x"),
        "ui9_slot": (slot(), "item slot sunk into the board", "12 x 12, 9-slice margin 3, drawn 2x"),
        "ui9_slot_sel": (slot(True), "selected item slot, brass frame", "12 x 12, 9-slice margin 3, drawn 2x"),
        "ui_coin": (icon(COIN, y), "coin", "7 x 7, drawn 2x"),
        "ui_sun": (icon(SUN, sun), "weather: sun", "9 x 9"),
        "ui_moon": (icon(MOON, moon), "weather: clear night", "9 x 9"),
        "ui_rain": (rain, "weather: rain", "11 x 10"),
        "ui_snow": (snowc, "weather: snow", "11 x 10"),
        "ui_check_off": (icon(CHECK_OFF, chk), "goal box, not done", "7 x 7"),
        "ui_check_on": (icon(CHECK_ON, chk), "goal box, done", "7 x 7"),
    }
    for i, rows in enumerate(SEASON):
        out["ui_season_%d" % i] = (icon(rows, seas), "season mark", "7 x 7")
    return out


if __name__ == "__main__":
    from PIL import Image
    a = all_hud()
    c = Image.new("RGBA", (200, 24), (90, 140, 70, 255))
    x = 2
    for k, (im, _, _) in a.items():
        c.alpha_composite(im, (x, 2))
        x += im.width + 2
    c.resize((c.width * 5, c.height * 5), Image.NEAREST).save("/tmp/hud3.png")
