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

# Take 2 (12-18 11 AM, Alex: "still ugly ... the colors"): light and warm.
# A honey-wood frame round cream paper, dark ink for text, a red-orange
# frame for the selected slot. Names kept so the drawing code is unchanged.
OUT = hexc("4a2210")
OAK = P("6e3414", "8e4a1c", "b0662a", "cc8034", "e49c46", "f6c070")
WAL = P("c89058", "dcaa6c", "f2d29a", "f8e0b0")
BRASS = P("7a1e10", "a8341a", "d65a2a", "f0843c", "ffb860")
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
            put(im, x, y, OAK[0])                   # nail heads
        put(im, 2, 2, OAK[1])
    return im


def pill_frame():
    """6 x 6, 9-slice margin 2: outline, one row of lit / shaded wood, paper."""
    n = 6
    im = new(n, n)
    for y in range(n):
        for x in range(n):
            d = min(x, y, n - 1 - x, n - 1 - y)
            if d == 0:
                c = OUT
            elif d == 1:
                c = OAK[4] if (y == 1 or x == 1) and not (y == n - 2 or x == n - 2) else OAK[2]
            else:
                c = WAL[2]
            put(im, x, y, c)
    for (x, y) in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)):
        put(im, x, y, (0, 0, 0, 0))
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
                    c = OAK[1]                                        # a thin wood rim
                elif d == 1 and (y == 1 or x == 1):
                    c = WAL[0]                                        # the slot's shadowed inner wall
                elif d == 1:
                    c = WAL[3]                                        # light catching the lower lip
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
CHECK_OFF = ["ooooo",
             "od..o",
             "o...o",
             "o...o",
             "ooooo"]
CHECK_ON = ["ooooo",
            "oggko",
            "okkgo",
            "ogkgo",
            "ooooo"]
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
    chk = {"o": OUT, "d": WAL[0], ".": WAL[3], "g": hexc("5aa83a"), "k": hexc("f4ffe0")}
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
        "ui9_pill": (pill_frame(), "HUD one-line box", "6 x 6, 9-slice margin 2, drawn 4x"),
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
    out["ui_clock"] = (clock_plaque(), "the clock: dial window, date and time slots, coin strip", "60 x 38, drawn 4x")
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


def clock_plaque():
    """60 x 36 (drawn 4x): the clock. A round window on the left shows the sky
    (the game draws the sun or moon in it), two paper slots on the right hold
    the date and the time, and a strip along the bottom holds your coins."""
    W, H = 60, 38
    im = new(W, H)
    paper, paper_s, ink_line = WAL[2], WAL[1], WAL[0]

    def frame_box(x0, y0, x1, y1, fill):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = min(x - x0, y - y0, x1 - x, y1 - y)
                if d == 0:
                    c = OUT
                elif d == 1:
                    c = OAK[5] if (y - y0 <= 1 or x - x0 <= 1) and not (y1 - y <= 1 or x1 - x <= 1) else OAK[2]
                elif d == 2:
                    c = OAK[4] if (y - y0 <= 2 or x - x0 <= 2) and not (y1 - y <= 2 or x1 - x <= 2) else OAK[3]
                elif d == 3:
                    c = OUT
                else:
                    c = fill
                put(im, x, y, c)
        for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            put(im, x, y, (0, 0, 0, 0))

    def slot_box(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = paper
                if y == y0 or x == x0:
                    c = ink_line
                elif y == y0 + 1:
                    c = paper_s
                elif y == y1 or x == x1:
                    c = WAL[3]
                put(im, x, y, c)

    frame_box(0, 0, W - 1, 27, OAK[3])
    # wood grain on the board between the slots
    for x in range(4, W - 4, 5):
        put(im, x, 13, OAK[2])
    slot_box(27, 4, 56, 12)          # date
    slot_box(27, 15, 56, 23)         # time
    # the dial: a brass ring round a sky window
    cx, cy, r = 13.5, 13.5, 10.6
    for y in range(28):
        for x in range(27):
            d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5
            if d <= r + 1.2:
                if d > r:
                    c = OUT
                elif d > r - 1.2:
                    c = BRASS[4] if (x + y) < 26 else BRASS[2]
                elif d > r - 2.2:
                    c = BRASS[1]
                else:
                    c = (0, 0, 0, 0)          # the sky: the game paints it behind the frame
                put(im, x, y, c)
    # coin strip hanging under the plaque
    for y in range(27, H):
        for x in range(3, W - 3):
            d = min(x - 3, y - 27, W - 4 - x, H - 1 - y)
            c = OUT if d == 0 else (OAK[4] if d == 1 and y < 30 else OAK[2] if d == 1 else paper)
            if d >= 2 and y == 29:
                c = paper_s
            put(im, x, y, c)
    put(im, 3, H - 1, (0, 0, 0, 0)); put(im, W - 4, H - 1, (0, 0, 0, 0))
    for x in (2, W - 3):
        put(im, x, 27, OUT)
    return im
