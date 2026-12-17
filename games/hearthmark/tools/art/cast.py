"""Who wears what. One entry per sprite sheet: (file name, description, look).

make_look(body, skin, top, sleeve=None, bottom, shoes, eyes, overlays, hair, beard,
          style, pattern, lips, liner, legwear)
  body: 'w' woman (slim/average), 'wc' curvy woman, 'm' man, 'mb' broad man, 'c' child
  style: sleeves (long/elbow/short/none), neck (crew/v/deep_v/scoop/square/off),
         top_pattern (plaid/stripes/ringer, second colour in `pattern`),
         bottom (pants/jeans/shorts), boots (0-5 rows of leg)
  overlays: (piece name from wear_lib, colour[, trim colour]), or a procedural
         piece: ("~skirt", colour, {length: mini/short/knee/midi/long, flare, pleats, trim}),
         ("~jacket", colour, {length}), ("~hoodie", colour), ("~corset", colour, {lace}),
         ("~choker", colour, {charm})
  hair: (style from hair_lib, colour); beard: (kind, colour)
The town wears today's clothes: jeans, tees, hoodies, flannel, jackets.
"""
from people import make_look as L

DENIM = "3e5a8a"
DENIM_DARK = "2a3654"
DENIM_LIGHT = "6a8ab8"
BLACK = "26222c"

CAST = [
    # ---------------- the player, one look per starting trade
    ("player_tailor", "You, as the Tailor", L("w", "fair", "f0ece4", bottom="skin", shoes="3a2a30", eyes="3a2a50",
        style={"sleeves": "elbow", "neck": "scoop", "top_pattern": "stripes"}, pattern="2e3a6a",
        hair=("bob", "4a2a20"), overlays=[("~skirt", "7a2a3e", {"length": "midi", "flare": 0.3}), ("beret", "c04a5a", "5a2030")])),
    ("player_cook", "You, as the Cook", L("m", "olive", "efeae0", bottom="3a3640", shoes="2a2428",
        style={"sleeves": "elbow"},
        hair=("undercut", "2a1a14"), overlays=[("apron_m", "e8e2d4", "b8a890"), ("headband", "c04a3a", "c04a3a")])),
    ("player_smith", "You, as the Smith", L("mb", "fair", "5c6474", bottom=DENIM_DARK, shoes="2a2228",
        style={"sleeves": "short", "bottom": "jeans", "boots": 2},
        hair=("tousled", "3a2a22"), beard=("stubble", "3a2a22"), overlays=[("apron_m", "6e4a30", "3a2a1e"), ("goggles", "3a3030", "c8a050")])),
    ("player_rancher", "You, as the Rancher", L("wc", "tan", "a83a32", bottom=DENIM, shoes="5a3420", eyes="2a1a10",
        style={"sleeves": "elbow", "neck": "deep_v", "top_pattern": "plaid", "bottom": "jeans", "boots": 3}, pattern="2a1a22",
        hair=("pony", "3a2418"), overlays=[("belt_w", "3a2418", "d8b060"), ("rancher", "7a5432", "3a2418")])),
    ("player_farmer", "You, as the Farmer", L("m", "warm", "e8e0cc", bottom="44507a", shoes="4a3424",
        style={"sleeves": "short"},
        hair=("curtains", "7a4a2a"), overlays=[("overalls", "44507a", "c8a050"), ("cap_back", "4a7a3a", "2e5a2a")])),

    # ---------------- the eight trade villagers
    ("npc_maren", "Maren Ostby, farmer", L("w", "fair", "6f9248", bottom="7a6a50", shoes="4a3424", eyes="3a5030",
        style={"sleeves": "elbow", "boots": 2},
        hair=("bun", "9a5a30"), overlays=[("overalls", "6a7a9a", "c8a050"), ("kerchief", "d8c070", "c09a40")])),
    ("npc_cal", "Cal Whitlock, rancher", L("mb", "warm", "a8443a", bottom=DENIM_DARK, shoes="4a2e1e",
        style={"top_pattern": "plaid", "bottom": "jeans", "boots": 3}, pattern="2a1a1a",
        hair=("short", "6a5a50"), beard=("full", "7a6a60"), overlays=[("belt_m", "2e2018", "c8a050"), ("rancher", "5a3e26", "2e2018")])),
    ("npc_ines", "Ines Varga, tailor", L("w", "olive", "5a2450", bottom="skin", shoes="2a1a24", eyes="2a1a20", lips="8a2a4a",
        style={"sleeves": "long", "neck": "v"},
        hair=("bun", "3a2a30"), overlays=[("~skirt", "5a2450", {"length": "midi", "flare": 0.25}), ("belt_w", "c8a050", "f0d890"), ("glasses", "c8a050")])),
    ("npc_hob", "Hob Pennant, cook", L("mb", "porcelain", "e8e4d8", bottom="3a3a44", shoes="2a2428", eyes="3a3a50",
        style={"sleeves": "elbow"},
        hair=("short", "b05a28"), beard=("full", "b05a28"), overlays=[("apron_m", "f0ece2", "c86a40"), ("chef", "f6f4ee", "d8d2c4")])),
    ("npc_greta", "Greta Strand, smith", L("w", "fair", "3a3a44", bottom="5a5a3a", shoes="2a2228", eyes="3a5070",
        style={"sleeves": "none", "boots": 3},
        hair=("high_pony", "d8b870"), overlays=[("apron_w", "6e4a30", "3a2a1e")])),
    ("npc_saffi", "Saffi Dune, caravan trader", L("wc", "tan", "c8582a", bottom=DENIM, shoes="6a3a22", eyes="2a1a10", lips="a84a3a",
        style={"sleeves": "short", "neck": "plunge", "bottom": "jeans", "boots": 2},
        hair=("long", "2a1a14"), overlays=[("belt_w", "5a3420", "e0b040")])),
    ("npc_nell", "Nell Quill, town record-keeper", L("wc", "deep", "f0e6d0", sleeve="7a8a5a", bottom="skin", shoes="3a2a24", eyes="1a1210",
        style={"neck": "crew"}, legwear=("socks", "e8e0d0"),
        hair=("curly", "1a1210"), overlays=[("~jacket", "7a8a5a", {"length": 24}), ("~skirt", "8a3a3a", {"length": "knee", "flare": 0.22, "pleats": True}), ("round_glasses", "8a6a40")])),
    ("npc_otto", "Otto Reeve, carpenter and reeve", L("m", "warm", "6a5a4a", bottom="4a3e30", shoes="3a2a20",
        style={"top_pattern": "plaid", "boots": 2}, pattern="3a2a20",
        hair=("bald", "c8c4c0"), beard=("full", "d8d4d0"), overlays=[("vest_m", "6a5034"), ("cap", "5a4a32", "3a3020")])),

    # ---------------- the rest of the town (18 more villagers)
    ("npc_pip", "Pip Ostby, Maren's grown son", L("m", "fair", "5a8a4a", bottom=DENIM, shoes="e8e8ec", eyes="3a5030",
        style={"bottom": "jeans"},
        hair=("tousled", "a0582c"), overlays=[("~hoodie", "5a8a4a"), ("cap_back", "2e3a5a", "1e2a44")])),
    ("npc_junie", "Junie Whitlock, Cal's daughter", L("w", "warm", "c84a4a", bottom=DENIM_LIGHT, shoes="6a3a22", eyes="4a3020",
        style={"sleeves": "elbow", "neck": "plunge", "top_pattern": "plaid", "bottom": "shorts", "boots": 4}, pattern="f0e8e0",
        hair=("pony", "8a5a34"), overlays=[("belt_w", "3a2418", "d8b060"), ("bow", "f0e8e0")])),
    ("npc_teo", "Teo Lark, Ines's apprentice", L("m", "olive", "e8dcc0", sleeve="b08a5a", bottom="2e2a34", shoes="5a3a28",
        hair=("man_bun", "1e1418"), overlays=[("~jacket", "b08a5a", {"length": 28}), ("round_glasses", "c8a050")])),
    ("npc_sela", "Sela Pennant, Hob's wife", L("wc", "brown", "e0b040", bottom="skin", shoes="7a4a2a", eyes="1a1210", lips="9a3a3a",
        style={"sleeves": "short", "neck": "deep_v"},
        hair=("bob", "1a1210"), overlays=[("~skirt", "e0b040", {"length": "midi", "flare": 0.3}), ("belt_w", "7a4a2a", "c89a50")])),
    ("npc_ansel", "Ansel Strand, Greta's brother", L("mb", "fair", "a83030", bottom=DENIM, shoes="4a2e1e", eyes="3a5070",
        style={"top_pattern": "plaid", "sleeves": "elbow", "bottom": "jeans", "boots": 2}, pattern="1e1a22",
        hair=("short", "d8b870"), beard=("full", "c8a860"), overlays=[("beanie", "3a4a5a", "2a3444")])),
    ("npc_tamsin", "Tamsin Reeve, Otto's granddaughter", L("c", "warm", "d87090", bottom="4a4a6a", shoes="e8e8ec",
        style={"sleeves": "short"},
        hair=("pigtails", "7a4a28"), overlays=[("~skirt", "4a6a9a", {"length": "short", "flare": 0.35}), ("bow", "f0e070")])),
    ("npc_lucan", "Lucan Gilt, rival company agent", L("m", "porcelain", "f0ece4", sleeve="22202a", bottom="22202a", shoes="141218", eyes="4a3a2a",
        hair=("undercut", "16121a"), overlays=[("~jacket", "22202a", {"length": 25}), ("collar_m", "f0ece4", "8a2030")])),
    ("npc_tobin", "Old Tobin Rook, retired delver", L("m", "tan", "7a6a50", bottom="4a4038", shoes="3a2a20",
        style={"boots": 2},
        hair=("bald", "b8b4b0"), beard=("moustache", "d8d4d0"), overlays=[("coat_m", "5a4a3a", "3a3028"), ("kerchief", "a84030", "6a2a20")])),
    ("npc_corin", "Corin Rook, street mapper", L("m", "tan", "d8ccb0", sleeve="5a6a3a", bottom="4a4a3a", shoes="3a2a20",
        style={"boots": 3},
        hair=("curtains", "4a3020"), overlays=[("~jacket", "5a6a3a", {"length": 25}), ("headphones", "2a2a34", "c04a3a")])),
    ("npc_wren", "Wren Halloway, ferry keeper", L("w", "porcelain", "f0ece4", sleeve="1e1c24", bottom=DENIM_DARK, shoes="1e1c24", eyes="3a6a50", lips="b04a6a",
        style={"bottom": "jeans", "boots": 4},
        hair=("side_shave", "e86aa0"), overlays=[("~jacket", "1e1c24", {"length": 23}), ("earrings", "c0c0c8"), ("~choker", "1e1c24")])),
    ("npc_moss", "Moss Halloway, Wren's brother", L("c", "porcelain", "4a7ab0", bottom="6a5a3a", shoes="e8e8ec",
        style={"sleeves": "short", "bottom": "shorts", "top_pattern": "ringer"}, pattern="f0ece4",
        hair=("boy", "b8502a"))),
    ("npc_ashby", "Granny Ashby, herbalist", L("w", "fair", "7a8a5a", bottom="skin", shoes="3a2a20", eyes="4a5a3a",
        hair=("grey_bun", "d0ccc8"), overlays=[("~skirt", "4e6040", {"length": "long", "flare": 0.2}), ("shawl", "7a4a6a"), ("glasses", "8a8a90")])),
    ("npc_dessa", "Dessa Marlow, apothecary", L("wc", "porcelain", "5a3060", bottom="skin", shoes="16141a", eyes="4a2a5a", lips="5a1e3e", liner="141018",
        style={"neck": "plunge", "boots": 2, "crop": True}, legwear=("fishnet", "141018"), bust=2,
        hair=("bangs", "2e2840"), overlays=[("~corset", "1a161e", {"lace": "8a6aa0"}), ("~skirt", "1a161e", {"length": "mini", "flare": 0.45, "bounce": True, "rise": "low"}), ("~choker", "141018", {"charm": "c0c0d0"})])),
    ("npc_pryor", "Doc Amos Pryor, doctor", L("m", "deep", "8aa8c8", sleeve="f0f0ec", bottom="2a2e40", shoes="1a1418", eyes="1a1210",
        hair=("short", "a8a4a0"), beard=("moustache", "c8c4c0"), overlays=[("~jacket", "f0f0ec", {"length": 28}), ("glasses", "c0c0c8")])),
    ("npc_bram", "Bram Tolliver, fiddler and lamplighter", L("mb", "brown", "e8dcc0", bottom=DENIM_DARK, shoes="3a2a24", eyes="1a1210",
        style={"sleeves": "elbow", "bottom": "jeans"},
        hair=("curly", "1a1210"), beard=("stubble", "1a1210"), overlays=[("vest_m", "7a2a2e"), ("belt_m", "2a1e18", "e0b040")])),
    ("npc_thorne", "Keeper Ilse Thorne, shrine keeper", L("w", "porcelain", "e8e4f0", bottom="c8c4d8", shoes="5a5068", eyes="5a6a9a",
        hair=("long", "e0d8c0"), overlays=[("robe_w", "e8e6f0", "5a6aa8"), ("hood", "5a6aa8", "c8a050")])),
    ("npc_lyle", "Lyle Brandt, postmaster", L("m", "fair", "3e5a8e", bottom="2e3048", shoes="2a2228",
        style={"sleeves": "short"},
        hair=("short", "6a4a2a"), beard=("moustache", "6a4a2a"), overlays=[("belt_m", "2a1e18", "e0c050"), ("collar_m", "3e5a8e", "e0c050"), ("cap", "2e4070", "e0c050")])),
    ("npc_joss", "Joss Harrow, night watchman", L("m", "olive", "4a4a58", sleeve="34384a", bottom="2a2a34", shoes="1a1418",
        style={"boots": 3},
        hair=("buzz", "1a1418"), beard=("stubble", "1a1418"), overlays=[("~jacket", "34384a", {"length": 26}), ("belt_m", "1a1418", "a0a0b0")])),

    # ---------------- shoppers
    ("customer_1", "Shopper 1", L("w", "warm", "4a8aa0", bottom="skin", shoes="e8e8ec",
        style={"sleeves": "short"},
        hair=("long", "c8904a"), overlays=[("~skirt", "e8d8b0", {"length": "knee", "flare": 0.3})])),
    ("customer_2", "Shopper 2", L("m", "brown", "c05a5a", bottom=DENIM, shoes="2a2228",
        style={"sleeves": "short", "bottom": "jeans"},
        hair=("buzz", "1a1210"))),
    ("customer_3", "Shopper 3", L("m", "fair", "6a9a5a", bottom="504a40", shoes="3a2a20",
        hair=("tousled", "4a2a1a"), overlays=[("~hoodie", "6a9a5a"), ("beanie", "c86a3a", "a04a2a")])),
    ("customer_4", "Shopper 4", L("wc", "deep", "d8b050", bottom="2a2a34", shoes="3a2a24",
        style={"sleeves": "elbow", "neck": "v"},
        hair=("space_buns", "2a1a14"), overlays=[("earrings", "e0b040")])),
]
