"""Who wears what. One entry per sprite sheet: (file name, description, look).

make_look(body, skin, top, sleeve=None, bottom, shoes, eyes, overlays, hair, beard)
  body: 'w' grown woman, 'm' grown man, 'c' child
  overlays: (piece name from wear_lib, colour[, trim colour])
  hair: (style from hair_lib, colour); beard: (kind, colour)
"""
from people import make_look as L

CAST = [
    # ---------------- the player, one look per starting trade
    ("player_tailor", "You, as the Tailor", L("w", "fair", "7a3f7e", bottom="3a2d44", shoes="3a2a30", eyes="3a2a50",
        hair=("bob", "4a2a20"), overlays=[("skirt_mid", "3a2d44", "c8a050"), ("collar", "7a3f7e", "f0e6d8"), ("beret", "c04a5a", "5a2030")])),
    ("player_cook", "You, as the Cook", L("m", "olive", "efeae0", bottom="4a4048", shoes="3a2a24",
        hair=("short", "2a1a14"), overlays=[("apron_m", "e8e2d4", "b8a890"), ("chef", "f6f4ee", "d8d2c4")])),
    ("player_smith", "You, as the Smith", L("m", "fair", "5c6474", bottom="2e2e3a", shoes="2a2228",
        hair=("tousled", "3a2a22"), beard=("stubble", "3a2a22"), overlays=[("apron_m", "6e4a30", "3a2a1e"), ("goggles", "3a3030", "c8a050")])),
    ("player_rancher", "You, as the Rancher", L("w", "tan", "a85a3a", bottom="3e4a6e", shoes="4a2e1e", eyes="2a1a10",
        hair=("pony", "3a2418"), overlays=[("vest_w", "6a4a2e"), ("belt_w", "3a2418", "d8b060"), ("rancher", "7a5432", "3a2418")])),
    ("player_farmer", "You, as the Farmer", L("m", "warm", "5e8f40", bottom="44507a", shoes="4a3424",
        hair=("short", "7a4a2a"), overlays=[("overalls", "44507a", "c8a050"), ("straw", "e0c47a", "b04a3a")])),

    # ---------------- the eight trade villagers
    ("npc_maren", "Maren Ostby, farmer", L("w", "fair", "6f9248", bottom="5a6a3a", shoes="4a3424", eyes="3a5030",
        hair=("bun", "9a5a30"), overlays=[("skirt_mid", "6a5a3c", "4a3a28"), ("apron_w", "e8dcc0", "c8b890"), ("kerchief", "d8c070", "c09a40")])),
    ("npc_cal", "Cal Whitlock, rancher", L("m", "warm", "a8443a", bottom="3a4458", shoes="4a2e1e",
        hair=("short", "6a5a50"), beard=("full", "7a6a60"), overlays=[("vest_m", "6a4a2e"), ("belt_m", "2e2018", "c8a050"), ("rancher", "5a3e26", "2e2018")])),
    ("npc_ines", "Ines Varga, tailor", L("w", "olive", "6a2a5a", bottom="2e1e30", shoes="2a1a24", eyes="2a1a20",
        hair=("bun", "1e1418"), overlays=[("skirt_long", "4a1e44", "c8a050"), ("collar", "6a2a5a", "f4ece0"), ("belt_w", "c8a050", "f0d890")])),
    ("npc_hob", "Hob Pennant, cook", L("m", "porcelain", "e8e4d8", bottom="5a4a3a", shoes="3a2a24", eyes="3a3a50",
        hair=("short", "b05a28"), beard=("full", "b05a28"), overlays=[("apron_m", "f0ece2", "c86a40"), ("chef", "f6f4ee", "d8d2c4")])),
    ("npc_greta", "Greta Strand, smith", L("w", "fair", "5a6070", bottom="2e2e36", shoes="2a2228", eyes="3a5070",
        hair=("braid", "d8b870"), overlays=[("apron_w", "6e4a30", "3a2a1e"), ("goggles", "3a3030", "c89040")])),
    ("npc_saffi", "Saffi Dune, caravan trader", L("w", "tan", "d08a30", bottom="8a2e28", shoes="5a3020", eyes="2a1a10",
        hair=("wavy", "2a1a14"), overlays=[("skirt_long", "9a3428", "e0b040"), ("belt_w", "e0b040", "fff0a0"), ("kerchief", "b03428", "e0b040")])),
    ("npc_nell", "Nell Quill, town record-keeper", L("w", "deep", "3e5a8e", bottom="2e3048", shoes="2a2228", eyes="1a1210",
        hair=("curly", "1a1210"), overlays=[("skirt_long", "2e3a5e", "a8b8d8"), ("collar", "3e5a8e", "eef0f4"), ("glasses", "6a5a40")])),
    ("npc_otto", "Otto Reeve, carpenter and reeve", L("m", "warm", "c8a868", bottom="4a3e30", shoes="3a2a20",
        hair=("bald", "c8c4c0"), beard=("full", "d8d4d0"), overlays=[("vest_m", "6a5034"), ("cap", "5a4a32", "3a3020")])),

    # ---------------- the rest of the town (18 more villagers)
    ("npc_pip", "Pip Ostby, Maren's grown son", L("m", "fair", "7aa050", bottom="44507a", shoes="4a3424", eyes="3a5030",
        hair=("tousled", "a0582c"), overlays=[("overalls", "44507a", "c8a050")])),
    ("npc_junie", "Junie Whitlock, Cal's daughter", L("w", "warm", "c84a4a", bottom="3a4a70", shoes="5a3420", eyes="4a3020",
        hair=("pony", "8a5a34"), overlays=[("vest_w", "8a6a44"), ("belt_w", "3a2418", "d8b060"), ("bow", "c84a4a")])),
    ("npc_teo", "Teo Lark, Ines's apprentice", L("m", "olive", "c8a040", bottom="3a3040", shoes="2a2228",
        hair=("tousled", "1e1418"), overlays=[("vest_m", "6a2a5a"), ("collar_m", "c8a040", "f4ece0")])),
    ("npc_sela", "Sela Pennant, Hob's wife", L("w", "brown", "e0b040", bottom="7a4a2a", shoes="4a2a1a", eyes="1a1210",
        hair=("bob", "1a1210"), overlays=[("skirt_long", "c87a30", "7a4a2a"), ("apron_w", "f4f0e4", "d0c4a8")])),
    ("npc_ansel", "Ansel Strand, Greta's brother", L("m", "fair", "4a6a8a", bottom="2e2e36", shoes="2a2228", eyes="3a5070",
        hair=("short", "d8b870"), beard=("stubble", "b89850"), overlays=[("vest_m", "3a3a44"), ("belt_m", "2a2018", "a0a0b0")])),
    ("npc_tamsin", "Tamsin Reeve, Otto's granddaughter", L("c", "warm", "d87090", bottom="5a4a6a", shoes="5a3020",
        hair=("pigtails", "7a4a28"), overlays=[("bow", "f0e070")])),
    ("npc_lucan", "Lucan Gilt, rival company agent", L("m", "porcelain", "e8e4dc", bottom="2a2630", shoes="1a1418", eyes="4a3a2a",
        hair=("short", "16121a"), overlays=[("coat_m", "2e2a36", "c8a050"), ("collar_m", "e8e4dc", "8a2030"), ("tophat", "1e1a22", "8a2030")])),
    ("npc_tobin", "Old Tobin Rook, retired delver", L("m", "tan", "7a6a50", bottom="4a4038", shoes="3a2a20",
        hair=("bald", "b8b4b0"), beard=("moustache", "d8d4d0"), overlays=[("coat_m", "5a4a3a", "3a3028"), ("kerchief", "a84030", "6a2a20")])),
    ("npc_corin", "Corin Rook, street mapper", L("m", "tan", "d8ccb0", bottom="4a4a3a", shoes="3a2a20",
        hair=("curly", "4a3020"), overlays=[("vest_m", "4a6a4a"), ("belt_m", "3a2418", "c8a050"), ("cap", "6a5a3a", "4a3a28")])),
    ("npc_wren", "Wren Halloway, ferry keeper", L("w", "porcelain", "3a8a8a", bottom="5a4a3a", shoes="3a2a20", eyes="3a6a50",
        hair=("wavy", "b8502a"), overlays=[("vest_w", "4a3a2e"), ("belt_w", "2a1e18", "c0c0c8")])),
    ("npc_moss", "Moss Halloway, Wren's brother", L("c", "porcelain", "4a7ab0", bottom="5a4a3a", shoes="3a2a20",
        hair=("boy", "b8502a"))),
    ("npc_ashby", "Granny Ashby, herbalist", L("w", "fair", "7a8a5a", bottom="4a5a3a", shoes="3a2a20", eyes="4a5a3a",
        hair=("bun", "d0ccc8"), overlays=[("skirt_long", "4e6040", "2e3a28"), ("shawl", "7a4a6a")])),
    ("npc_dessa", "Dessa Marlow, apothecary", L("w", "olive", "2e7a6a", bottom="1e3a34", shoes="2a2228", eyes="2a1a14",
        hair=("long", "2a1810"), overlays=[("robe_w", "2e6a5e", "d8c890"), ("collar", "2e7a6a", "f0e8d8")])),
    ("npc_pryor", "Doc Amos Pryor, doctor", L("m", "deep", "e0dcd0", bottom="2a2e40", shoes="1a1418", eyes="1a1210",
        hair=("short", "a8a4a0"), beard=("moustache", "c8c4c0"), overlays=[("coat_m", "2a3450", "b0b8c8"), ("glasses", "c0c0c8")])),
    ("npc_bram", "Bram Tolliver, fiddler and lamplighter", L("m", "brown", "e8dcc0", bottom="3a3040", shoes="2a2228", eyes="1a1210",
        hair=("curly", "1a1210"), overlays=[("vest_m", "a03a2e"), ("belt_m", "2a1e18", "e0b040"), ("cap", "3a3448", "2a2434")])),
    ("npc_thorne", "Keeper Ilse Thorne, shrine keeper", L("w", "porcelain", "e8e4f0", bottom="c8c4d8", shoes="5a5068", eyes="5a6a9a",
        hair=("long", "e0d8c0"), overlays=[("robe_w", "e8e6f0", "5a6aa8"), ("hood", "5a6aa8", "c8a050")])),
    ("npc_lyle", "Lyle Brandt, postmaster", L("m", "fair", "3e5a8e", bottom="2e3048", shoes="2a2228",
        hair=("short", "6a4a2a"), beard=("moustache", "6a4a2a"), overlays=[("belt_m", "2a1e18", "e0c050"), ("collar_m", "3e5a8e", "e0c050"), ("cap", "2e4070", "e0c050")])),
    ("npc_joss", "Joss Harrow, night watchman", L("m", "olive", "4a4a58", bottom="2a2a34", shoes="1a1418",
        hair=("short", "1a1418"), beard=("stubble", "1a1418"), overlays=[("coat_m", "34384a", "8a8a98"), ("belt_m", "1a1418", "a0a0b0")])),

    # ---------------- shoppers
    ("customer_1", "Shopper 1", L("w", "warm", "4a8aa0", bottom="6a5a7a", shoes="3a2a24",
        hair=("long", "c8904a"), overlays=[("skirt_mid", "5a5a8a", "3a3a5a")])),
    ("customer_2", "Shopper 2", L("m", "brown", "c05a5a", bottom="4a3a30", shoes="2a2228",
        hair=("short", "1a1210"), overlays=[("belt_m", "2a1e18", "c8a050")])),
    ("customer_3", "Shopper 3", L("m", "fair", "6a9a5a", bottom="504a40", shoes="3a2a20",
        hair=("tousled", "4a2a1a"), overlays=[("cap", "3a4a6a", "2a3448")])),
    ("customer_4", "Shopper 4", L("w", "deep", "d8b050", bottom="8a3a3a", shoes="3a2a24",
        hair=("bun", "2a1a14"), overlays=[("skirt_long", "8a3a3a", "5a2020"), ("shawl", "4a6a8a")])),
]
