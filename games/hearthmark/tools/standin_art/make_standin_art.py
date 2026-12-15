"""Makes Hearthmark's stand-in pixel art and the art list.

    python3 tools/standin_art/make_standin_art.py

Writes PNGs to art/stand-in/ and the full list of art pieces to
art/art_list.json (the ART_LIST.md checklist is made from it). Real art goes
in art/ with the same file name and always wins over the stand-in.

Art is drawn at 16 px per map tile and shown at 2x in the game.
"""
import json, os, re, sys, random
sys.path.insert(0, os.path.dirname(__file__))
from pix import *
from chars import character
import world_art as wa
import items_art as ia
import props_art as pa

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "art", "stand-in")
os.makedirs(OUT, exist_ok=True)
LIST = []

def save(name, im, group, what, spec):
    im.save(os.path.join(OUT, name + ".png"))
    LIST.append({"file": name + ".png", "group": group, "what": what, "size": "%d x %d" % im.size, "spec": spec})

# ------------------------------------------------------------------ read item names from data.gd
data = open(os.path.join(ROOT, "scripts", "data.gd")).read()
ITEMS = re.findall(r'^\t"(\w+)": \{"name": "([^"]+)", "kind": "(\w+)"[^\n]*?"color": Color\(([\d., ]+)\)', data, re.M)

def col_of(s):
    r, g, b = [float(v) for v in s.split(",")[:3]]
    return (int(r * 255), int(g * 255), int(b * 255), 255)

# ------------------------------------------------------------------ people
SK = [hexc("f4d2b0"), hexc("e8b890"), hexc("c68a5e"), hexc("9a6440"), hexc("6e4630")]
PEOPLE = {
    # the player, one look per starting trade
    "player_tailor": ("You, as the Tailor", dict(skin=SK[1], hair=hexc("5a3424"), shirt=hexc("8a4a8c"), pants=hexc("3a3040"), hat="beret", hat_col=hexc("40303e"))),
    "player_cook": ("You, as the Cook", dict(skin=SK[2], hair=hexc("2a1a14"), shirt=hexc("e8e4dc"), pants=hexc("504840"), hat="chef", hat_col=hexc("f4f4f0"), apron=hexc("d8d0c0"))),
    "player_smith": ("You, as the Smith", dict(skin=SK[0], hair=hexc("2a2220"), shirt=hexc("5a5a66"), pants=hexc("2e2e36"), apron=hexc("6a4a30"), hat="goggles", hat_col=hexc("333333"))),
    "player_rancher": ("You, as the Rancher", dict(skin=SK[3], hair=hexc("3a2418"), shirt=hexc("9a5a36"), pants=hexc("3a4a6a"), hat="brim", hat_col=hexc("6a4a2a"))),
    "player_farmer": ("You, as the Farmer", dict(skin=SK[1], hair=hexc("7a4a2a"), shirt=hexc("5a8f3c"), pants=hexc("4a5470"), hat="brim", hat_col=hexc("d8bf72"))),
    # villagers
    "npc_maren": ("Maren Ostby, farmer", dict(skin=SK[0], hair=hexc("8a5a30"), shirt=hexc("739a4c"), pants=hexc("6a5a40"), hair_style="long", hat="scarf", hat_col=hexc("d8c070"))),
    "npc_cal": ("Cal Whitlock, rancher", dict(skin=SK[2], hair=hexc("6a6460"), shirt=hexc("8a5a40"), pants=hexc("3a4458"), hair_style="beard", hat="brim", hat_col=hexc("4a3420"))),
    "npc_ines": ("Ines Varga, tailor", dict(skin=SK[1], hair=hexc("2a2020"), shirt=hexc("8c4a80"), pants=hexc("2a2230"), hair_style="bun")),
    "npc_hob": ("Hob Pennant, cook", dict(skin=SK[0], hair=hexc("9a4a24"), shirt=hexc("dcdcd0"), pants=hexc("5a4a3a"), hair_style="beard", hat="chef", hat_col=hexc("f4f4f0"), apron=hexc("e8e0d0"))),
    "npc_greta": ("Greta Strand, smith", dict(skin=SK[1], hair=hexc("d8c080"), shirt=hexc("5a5a66"), pants=hexc("2e2e36"), hair_style="bun", apron=hexc("6a4a30"))),
    "npc_saffi": ("Saffi Dune, caravan trader", dict(skin=SK[3], hair=hexc("2a1a14"), shirt=hexc("cc8c34"), pants=hexc("6a3428"), hair_style="long", hat="scarf", hat_col=hexc("9a3426"))),
    "npc_nell": ("Nell Quill, town record-keeper", dict(skin=SK[4], hair=hexc("1a1210"), shirt=hexc("4a6a9a"), pants=hexc("3a3430"), hair_style="long")),
    "npc_otto": ("Otto Reeve, carpenter", dict(skin=SK[2], hair=hexc("a0a0a0"), shirt=hexc("8a7a4c"), pants=hexc("4a3e30"), hair_style="beard", hat="cap", hat_col=hexc("5a4a32"))),
    # shoppers
    "customer_1": ("Shopper 1", dict(skin=SK[0], hair=hexc("c89048"), shirt=hexc("4a8aa0"), pants=hexc("3a3a4a"))),
    "customer_2": ("Shopper 2", dict(skin=SK[3], hair=hexc("1a1210"), shirt=hexc("c05a5a"), pants=hexc("4a3a30"), hair_style="long")),
    "customer_3": ("Shopper 3", dict(skin=SK[2], hair=hexc("4a2a1a"), shirt=hexc("6a9a5a"), pants=hexc("504a40"), hat="cap", hat_col=hexc("3a4a6a"))),
    "customer_4": ("Shopper 4", dict(skin=SK[4], hair=hexc("2a1a14"), shirt=hexc("d8b050"), pants=hexc("3a3a3a"), hair_style="bun")),
}
CHAR_SPEC = "sheet of 4 x 4 frames, each 16 x 24. Rows: facing down, left, right, up. Columns: stand, step, stand, other step. Feet on the bottom row."
for name, (what, look) in PEOPLE.items():
    save(name, character(look), "People", what, CHAR_SPEC)

# ------------------------------------------------------------------ ground tiles
TILE_WHAT = {"grass": "grass", "yard": "yard grass by homes", "pen": "pasture grass", "path": "dirt path", "cobble": "cobblestone square",
             "water": "river water", "bridge": "bridge planks", "field": "field earth (untilled)", "floor": "wooden floor indoors", "wall": "indoor wall",
             "quarry": "quarry gravel", "grass_autumn": "grass in autumn (dry, fallen leaves)", "grass_winter": "grass in winter (snow)", "soil": "tilled soil: dry, then watered", "delve_floor": "Old Town floor", "delve_wall": "Old Town wall"}
for name, (fn, n) in wa.TILES.items():
    save("tile_" + name, wa.variants(fn, n, sum(map(ord, name))), "Ground tiles", TILE_WHAT[name],
         "16 x 16 tile" + (", %d variants side by side (the game mixes them)" % n if n > 1 else ""))

# ------------------------------------------------------------------ nature
save("tree", strip([wa.tree(random.Random(7 + i), i) for i in range(3)]), "Nature", "trees (3 kinds side by side)", "each 32 x 48, trunk base at the bottom centre")
save("tree_autumn", strip([wa.tree(random.Random(7 + i), i, "autumn") for i in range(3)]), "Nature", "trees in autumn (same 3 kinds)", "each 32 x 48, same layout as tree.png")
save("tree_winter", strip([wa.tree(random.Random(7 + i), i, "winter") for i in range(3)]), "Nature", "trees in winter (bare, snow)", "each 32 x 48, same layout as tree.png")
save("bush", wa.bush(random.Random(3), 0), "Nature", "bush", "16 x 16")
for k in ("ore", "coal", "stone"):
    save("rock_" + k, wa.rock(k), "Nature", {"ore": "iron ore rock", "coal": "coal rock", "stone": "plain rock"}[k], "16 x 16")
save("fence", wa.fence(), "Nature", "fence: running across, then running up and down", "2 pieces side by side, each 16 x 16")
for c in wa.CROP_COL:
    save("crop_" + c, wa.crop(c), "Crops", c + " growing", "4 growth stages side by side, each 16 x 16 (sprout to ripe)")

# ------------------------------------------------------------------ animals and monsters
save("cow", strip([wa.cow_frame(0), wa.cow_frame(1)]), "Animals", "cow walking", "2 frames side by side, each 24 x 16, facing right (the game flips it)")
save("sheep", strip([wa.sheep_frame(0), wa.sheep_frame(1)]), "Animals", "sheep walking", "2 frames side by side, each 24 x 16, facing right")
save("hollow", strip([wa.hollow_frame(0), wa.hollow_frame(1)]), "Old Town monsters", "Hollow", "2 frames side by side, each 16 x 20")
save("moth", strip([wa.moth_frame(0), wa.moth_frame(1)]), "Old Town monsters", "rust-moth", "2 frames side by side, each 16 x 16")

# ------------------------------------------------------------------ furniture and stations (placed in the world)
for iid, nm, kind, col in ITEMS:
    if kind in ("furniture", "station"):
        save("furniture_" + iid, ia.furniture_for(iid, col_of(col)), "Furniture and stations", nm + " (placed)", "16 wide, up to 32 tall, bottom aligned")

# ------------------------------------------------------------------ item icons
for iid, nm, kind, col in ITEMS:
    im = ia.icon_for(iid, kind, col_of(col))
    if im is None:
        im = ia.shrink_to_icon(ia.furniture_for(iid, col_of(col)))
    save("item_" + iid, im, "Item icons", nm, "16 x 16 icon")

# ------------------------------------------------------------------ props and buildings
PROP_WHAT = {"pact_stone": "the Pact Stone", "board": "market board", "well": "the old well", "anvil": "anvil", "forge": "forge",
             "rack": "tanning rack", "trough": "feed trough", "wagon": "Saffi's caravan", "wagon2": "second caravan wagon", "lamp": "street lamp",
             "sign": "signpost", "barricade": "road barricade", "counter": "shop counter", "register": "cash register", "shelf": "shop shelf",
             "bed": "bed (head end)", "bed_foot": "bed (foot end)", "bench": "sewing bench", "desk": "desk", "stove": "cook stove",
             "rug": "shop rug", "tent": "riverside tent", "ladder": "Old Town ladder", "shopfront": "Old Town shopfront"}
for k in pa.PROPS:
    im = pa.prop(k)
    save("prop_" + k, im, "Props", PROP_WHAT[k], "%d x %d, bottom aligned on its tile" % im.size)
for r, wall, roof, door, name, style in pa.BUILDINGS:
    im = pa.building(r, wall, roof, door, style)
    save("building_" + pa.slug(name), im, "Buildings", name,
         "%d x %d: the footprint (%d x %d tiles) plus 2 px each side for the roof and 8 px on top for the chimney. Door at the same place." % (im.width, im.height, r[2], r[3]))

json.dump(LIST, open(os.path.join(ROOT, "art", "art_list.json"), "w"), indent=1)
print("wrote %d pieces to %s" % (len(LIST), OUT))
