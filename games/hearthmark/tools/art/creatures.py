"""Animals (facing right, the game flips them) and Old Town monsters."""
from pal import *

def T(rows, key):
    im = new(len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in key:
                put(im, x, y, key[ch])
    return im

COW_KEY = {
    "w": hexc("f4efe6"), "W": hexc("d8cfc4"), "v": hexc("b0a6a8"),
    "b": hexc("3a2a2a"), "B": hexc("241a1e"), "c": hexc("5a4040"),
    "p": hexc("f0a8a0"), "P": hexc("c87a7a"), "h": hexc("e8d8a8"), "H": hexc("b8a478"),
    "e": hexc("1a1218"), "k": hexc("8a7a70"), "K": hexc("5a4c48"),
}
COW = [
    [
        "........................",
        "...................hH...",
        "................bbbwwH..",
        ".c.............bBwwwwb..",
        "..cwwwwwbbbwwwwBbwwewww.",
        "..wwwwwbBBbbwwwwbwwwwppP",
        ".wwwwwwwbbbwwwwwwbwwwpPP",
        ".wwbbwwwwwwwwwwwWWwwwww.",
        ".wbBBbwwwwwwwwwWWW......",
        ".WbbbWWWwwwwwwWWWv......",
        "..WWWWWWWWWWWWWWvv......",
        "..vWWv.pP.vvvvWWv.......",
        "..kKk..pp...kKkkK.......",
        "..kKk.......kK.kK.......",
        "..kKk.......kK.kK.......",
        "..BBB.......BB.BB.......",
    ],
    [
        "........................",
        "...................hH...",
        "................bbbwwH..",
        ".c.............bBwwwwb..",
        ".cwwwwwwbbbwwwwBbwwewww.",
        "..wwwwwbBBbbwwwwbwwwwppP",
        ".wwwwwwwbbbwwwwwwbwwwpPP",
        ".wwbbwwwwwwwwwwwWWwwwww.",
        ".wbBBbwwwwwwwwwWWW......",
        ".WbbbWWWwwwwwwWWWv......",
        "..WWWWWWWWWWWWWWvv......",
        "..vWWv.pP.vvvvWWv.......",
        "...kKk.pp..kKk.kK.......",
        "...kKk.....kK..kK.......",
        "..kK.kK....kK...kK......",
        "..BB..BB...BB...BB......",
    ],
]

SHEEP_KEY = {
    "w": hexc("f6f2ea"), "W": hexc("dcd6cc"), "v": hexc("b8b0b4"), "u": hexc("ffffff"),
    "f": hexc("4a3a3e"), "F": hexc("2e2428"), "e": hexc("f0e8e0"), "p": hexc("d89a98"),
    "k": hexc("4a3a3e"), "K": hexc("2e2428"),
}
SHEEP = [
    [
        "........................",
        "........................",
        "........................",
        ".......uuwuuwu..........",
        ".....uuwwuwwwuwu..ff....",
        "....uwwwwwwwwwwwwfFFf...",
        "...uwwwwwwwwwwwwwfeFff..",
        "...wwwwwwwwwwwwwwwFFFfp.",
        "...wwwwwwwwwwwwwWWfFff..",
        "...WwwwwwwwwwwwWWW.ff...",
        "....WWWWWWWWWWWWWv......",
        ".....vWWvvvvWWWvv.......",
        "......kK....kK.kK.......",
        "......kK....kK.kK.......",
        "......kK....kK.kK.......",
        "......KK....KK.KK.......",
    ],
    [
        "........................",
        "........................",
        "........................",
        ".......uuwuuwu..........",
        ".....uuwwuwwwuwu..ff....",
        "....uwwwwwwwwwwwwfFFf...",
        "...uwwwwwwwwwwwwwfeFff..",
        "...wwwwwwwwwwwwwwwFFFfp.",
        "...wwwwwwwwwwwwwWWfFff..",
        "...WwwwwwwwwwwwWWW.ff...",
        "....WWWWWWWWWWWWWv......",
        ".....vWWvvvvWWWvv.......",
        ".......kK..kK...kK......",
        ".......kK..kK...kK......",
        "......kK....kK.kK.......",
        "......KK....KK.KK.......",
    ],
]

HOLLOW_KEY = {
    "a": hexc("1a1428"), "b": hexc("2a2240"), "c": hexc("3e3460"), "d": hexc("5a4c86"),
    "g": hexc("9cf0d8"), "G": hexc("5ac8b0"), "m": hexc("0a0812"),
}
HOLLOW = [
    [
        "................",
        "................",
        ".....bbbbbb.....",
        "....bcccccdb....",
        "...bccddddccb...",
        "...bcdddddccb...",
        "..bccgGccGgcb...",
        "..bccggcccggb...",
        "..bcccccccccb...",
        "..bccmmmmmccb...",
        "..bcccmmmcccb...",
        "...bcccccccb....",
        "...bbccccccb....",
        "..abbcccccbba...",
        "..ab.bcccb.ba...",
        ".a.b.bbcbb.b.a..",
        "...a..b.b..a....",
        "......a.a.......",
        "................",
        "................",
    ],
    [
        "................",
        ".....bbbbbb.....",
        "....bcccccdb....",
        "...bccddddccb...",
        "...bcdddddccb...",
        "..bccgGccGgcb...",
        "..bccggcccggb...",
        "..bcccccccccb...",
        "..bccmmmmmccb...",
        "..bccmmmmmccb...",
        "...bcccccccb....",
        "...bbccccccb....",
        "..abbcccccbba...",
        ".ab.bbcccbb.ba..",
        ".a..b.bcb.b..a..",
        "...a..b.b..a....",
        "......a.a.......",
        "................",
        "................",
        "................",
    ],
]

MOTH_KEY = {
    "r": hexc("c8602a"), "R": hexc("8a3a22"), "o": hexc("f0a050"), "O": hexc("5a2a1e"),
    "b": hexc("3a2a2a"), "y": hexc("f8e080"),
}
MOTH = [
    [
        "................",
        "................",
        "..RR........RR..",
        ".RrrR......RrrR.",
        ".RroorR..RroorR.",
        ".RryorrbbrroyrR.",
        "..RrrrrbbrrrrR..",
        "...RRrrbbrrRR...",
        "....RrRbbRrR....",
        "...RrrRbbRrrR...",
        "...RRR.bb.RRR...",
        "........O.......",
        "................",
        "................",
        "................",
        "................",
    ],
    [
        "................",
        "................",
        "................",
        "................",
        "................",
        "...RRRRbbRRRR...",
        "..RroyrbbryorR..",
        ".RrrrrrbbrrrrrR.",
        ".RRRrrRbbRrrRRR.",
        "....RRrbbrRR....",
        ".....RRbbRR.....",
        "........O.......",
        "................",
        "................",
        "................",
        "................",
    ],
]

def cow_shade(im):
    w = COW_KEY["w"]
    out = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            c = im.getpixel((x, y))
            if c == w and y <= 4 and x < 16:
                put(out, x, y, hexc("fffaf2"))
    return out

def cow():
    return strip([selout(cow_shade(T(f, COW_KEY))) for f in COW])

def wool(im):
    """Curly fleece: little light bumps with a shadowed underside."""
    w = SHEEP_KEY["w"]
    out = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y)) == w:
                k = (x * 2 + y * 3) % 6
                if k == 0:
                    put(out, x, y, SHEEP_KEY["u"])
                elif k == 3:
                    put(out, x, y, SHEEP_KEY["W"])
                if y >= 9:
                    put(out, x, y, SHEEP_KEY["W"] if k != 0 else w)
    return out

def sheep():
    return strip([selout(wool(T(f, SHEEP_KEY))) for f in SHEEP])

def hollow():
    return strip([selout(T(f, HOLLOW_KEY), dark=hexc("08060e")) for f in HOLLOW])

def moth():
    return strip([selout(T(f, MOTH_KEY)) for f in MOTH])
