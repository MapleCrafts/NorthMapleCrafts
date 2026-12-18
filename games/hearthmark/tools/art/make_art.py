"""Makes all of Hearthmark's pixel art.

    python3 tools/art/make_art.py

Writes every PNG into art/ (the game's real art; it wins over art/stand-in/)
and rewrites art/art_list.json. Art is drawn at 16 px per map tile and shown
at 2x. To change a piece, edit the module that draws it:

    people.py, hair_lib.py, wear_lib.py, cast.py   characters
    tiles.py      ground tiles and grass edges
    nature.py     trees, bushes, rocks, fences, crops
    creatures.py  animals and Old Town monsters
    props.py      town and shop props, furniture and stations
    stations.py   second-pass stations and square landmarks (override props.py)
    icons.py      item icons
    buildings.py  the buildings
    ui.py         panels and frames for menus and the HUD

To hand-edit a picture instead, copy it into art/custom/ with the same name;
files there are copied over the generated ones last.
"""
import json, os, re, sys, shutil
sys.path.insert(0, os.path.dirname(__file__))
from pal import *
import animals2
import people, cast, tiles, nature, creatures, props, icons, icons32, buildings, buildings2, ui, stations, cottages, signs, interiors

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "art")
LIST = []

def slug(name):
    """Same as Art.slug in the game: lower case, spaces to _, only a-z 0-9 _."""
    return "".join(c for c in name.lower().replace(" ", "_") if c.isalnum() or c == "_")

import tidy   # merges near-identical colours and caps each piece's palette (no dithering)

def save(name, im, group, what, spec):
    im = tidy.tidy(name, im)
    im.save(os.path.join(OUT, name + ".png"))   # PIL writes no text/metadata chunks
    LIST[:] = [e for e in LIST if e["file"] != name + ".png"]    # a later pass replaces an earlier one
    LIST.append({"file": name + ".png", "group": group, "what": what, "size": "%d x %d" % im.size, "spec": spec})

# item names from data.gd
data = open(os.path.join(ROOT, "scripts", "data.gd")).read()
ITEMS = re.findall(r'^\t"(\w+)": \{"name": "([^"]+)", "kind": "(\w+)"[^\n]*?"color": Color\(([\d., ]+)\)', data, re.M)
def col_of(s):
    r, g, b = [float(v) for v in s.split(",")[:3]]
    return (int(r * 255), int(g * 255), int(b * 255), 255)

# ---------------------------------------------------------------- people
SPEC = "sheet of 4 x 4 frames, each 20 x 36. Rows: facing down, left, right, up. Columns: stand, step, stand, other step. Feet on row 34 of each frame."
for name, what, look in cast.CAST:
    save(name, people.sheet(look), "People", what, SPEC)

# ---------------------------------------------------------------- ground
for name, (im, what, n) in tiles.all_tiles().items():
    save(name, im, "Ground tiles", what, "16 x 16 tile" + (", %d variants side by side (the game mixes them)" % n if n > 1 else ""))
# second pass: big seamless ground sheets (ground.py) replace the 16 px grass, path and field tiles
import ground
for name, (im, what) in ground.all_ground().items():
    save(name, im, "Ground tiles", what, "128 x 128 seamless; tile (x, y) uses square (x mod 8, y mod 8)")
save("tile_soil", strip([ground.soil_tile(0), ground.soil_tile(1)]), "Ground tiles", "tilled soil: dry, then watered", "2 frames of 16 x 16")
# third pass (12-18): ground2.py redraws grass, yard, pen, path and square, and the grass edges get round corners
import ground2
for name, (im, what) in ground2.all_ground().items():
    save(name, im, "Ground tiles", what, "128 x 128 seamless; tile (x, y) uses square (x mod 8, y mod 8)")
EDGE_SPEC = "16 pieces of 16 x 16: top, bottom, left, right edge; outer corners TL, TR, BL, BR; inner corners TL, TR, BL, BR; second takes of top, bottom, left, right"
save("edge_grass", ground2.grass_edge(), "Ground tiles", "grass spilling over a path's edge", EDGE_SPEC)
save("edge_grass_autumn", ground2.grass_edge(ground.GRASS_AUT), "Ground tiles", "the same in autumn", EDGE_SPEC)
save("edge_grass_winter", ground2.grass_edge(ground.SNOW, snow=True), "Ground tiles", "the same in winter (snow)", EDGE_SPEC)
# fourth pass (12-18): tiles2.py redraws water, river banks, the bridge and the quarry floor
import tiles2
for name, (im, what) in tiles2.all_tiles2().items():
    save(name, im, "Ground tiles", what, "128 x 128 seamless; tile (x, y) uses square (x mod 8, y mod 8)")
save("edge_water", tiles2.water_edge(), "Ground tiles", "river banks drawn on a water tile beside land",
     "17 pieces of 16 x 16: the edge_grass layout (sides, outer corners, inner corners, second takes), then 16 = a bridge's shadow on the water")
save("edge_water_autumn", tiles2.water_edge(pal=ground.GRASS_AUT), "Ground tiles", "river banks in autumn", "same layout as edge_water")
save("edge_water_winter", tiles2.water_edge(pal=ground.SNOW, snow=True), "Ground tiles", "river banks in winter (snow)", "same layout as edge_water")
save("edge_cliff", tiles2.cliff_edges(), "Ground tiles", "the ridges' edges", "5 pieces of 16 x 16: rock face (2 takes) where the valley is below, brink where it is above, left side, right side")
save("tile_bridge", tiles2.bridge_tiles(), "Ground tiles", "bridge deck planks", "4 variants of 16 x 16 side by side (the game mixes them)")
save("edge_bridge", tiles2.bridge_edges(), "Ground tiles", "bridge rails and ends", "4 pieces of 16 x 16: top rail, bottom rail with side beam, left end, right end")

# ---------------------------------------------------------------- nature
save("tree", nature.tree_strip("summer"), "Nature", "trees: oak, pine, apple", "each 32 x 48, trunk base at the bottom centre")
save("tree_autumn", nature.tree_strip("autumn"), "Nature", "trees in autumn", "each 32 x 48, same layout as tree.png")
save("tree_winter", nature.tree_strip("winter"), "Nature", "trees in winter", "each 32 x 48, same layout as tree.png")
save("bush", nature.bush2(), "Nature", "berry bush", "16 x 16")
# rocks v2 (Dec 18): faceted boulders with the ore set into the stone
for k, w in (("ore", "iron ore rock"), ("coal", "coal rock"), ("stone", "plain rock"),
             ("strayheart", "Strayheart ore rock (deep Old Town)"), ("coldstar", "Coldstar shard rock (deep Old Town)")):
    save("rock_" + k, nature.rock2(k), "Nature", w, "16 x 16")
save("fence", nature.fence(), "Nature", "fence: running across, then a post", "2 pieces side by side, each 16 x 16")
import crops2   # crops v2 (Dec 18): 5 stages, 16 x 26, taller plants
for c in crops2.CROPS:
    save("crop_" + c, crops2.strip_for(c), "Crops", c + " growing", "5 growth stages side by side, each 16 x 26 (sprout, young, growing, mature, ripe); base at the bottom centre")
import crops3   # the 45 crops added Dec 18, same format
for c in crops3.CROP_DEFS:
    save("crop_" + c, crops3.strip_for(c), "Crops", c.replace("_", " ") + " growing", "5 growth stages side by side, each 16 x 26 (sprout, young, growing, mature, ripe); base at the bottom centre")

# ---------------------------------------------------------------- creatures
# farm animals (animals2.py, Dec 17 "soft" style Alex picked): 6 frames each,
# 4 walking + 2 grazing/pecking, facing right (the game flips it)
for _kind, _fn in animals2.ANIMALS.items():
    _im = animals2.sheet(_fn)
    save(_kind, _im, "Animals", _kind + " walking and grazing", "6 frames side by side, each %d x %d: 4 walk + 2 graze, facing right" % (_im.width // 6, _im.height))
import delve2   # Old Town, second take (12-18)
save("hollow", delve2.hollow(), "Old Town monsters", "Hollow: a hooded dust-shade", "4 frames side by side, each 16 x 20 (the hem drifts)")
save("moth", delve2.moth(), "Old Town monsters", "rust-moth", "2 frames side by side, each 16 x 16 (wings open, wings up)")
save("tile_delve_floor", delve2.street_floor(), "Old Town", "the buried street: cobbles under dust", "128 x 128 seamless; tile (x, y) uses square (x mod 8, y mod 8)")
save("tile_delve_wall", delve2.wall_pieces(), "Old Town", "street walls", "4 pieces of 16 x 16: house masonry, masonry foot, cellar rock lip, deep rock")
save("delve_rubble", delve2.rubble_strip(), "Old Town", "heaps of fallen masonry in the street", "3 variants of 16 x 16")
save("delve_facade", delve2.facades(), "Old Town", "buried house fronts along the street", "3 variants of 48 x 40, foot at the bottom")
save("delve_gate", delve2.gate(), "Old Town", "the blocked way on (needs trade goods)", "32 x 48, foot at the bottom")
save("delve_sealed", delve2.sealed_door(), "Old Town", "the sealed door at the last street", "40 x 56, foot at the bottom")

# ---------------------------------------------------------------- furniture, stations, icons
# second-pass stations and landmarks (stations.py) replace the first versions
props.PROPS.update(stations.STATION_PROPS)
for _k, _fn in stations.STATION_FURN.items():
    props.FURNITURE[_k] = (lambda f: (lambda c: f()))(_fn)
furn = {}
for iid, nm, kind, col in ITEMS:
    if kind in ("furniture", "station") and iid in props.FURNITURE:
        im = props.FURNITURE[iid](col_of(col))
        furn[iid] = im
        save("furniture_" + iid, im, "Furniture and stations", nm + " (placed)", "16 wide, up to 32 tall, bottom aligned")

def shrink(im):
    """Fit a placed sprite into a 32 x 32 icon at 1 png pixel per art pixel,
    the same pixel size as every other icon (never rescaled: a 2x or
    fractional resize would give uneven pixel sizes next to the other icons)."""
    bb = im.getbbox()
    im = im.crop(bb)
    if im.width > 32 or im.height > 32:
        x0 = max(0, (im.width - 32) // 2)
        im = im.crop((x0, max(0, im.height - 32), x0 + min(32, im.width), im.height))
    out = new(32, 32)
    out.alpha_composite(im, ((32 - im.width) // 2, (32 - im.height) // 2))
    return out

from PIL import Image
import icons_crops   # icons + seed packets for the 45 crops added Dec 18
for iid, nm, kind, col in ITEMS:
    if iid in icons_crops.I:
        im = icons_crops.I[iid]
    elif iid in icons32.I:
        im = icons32.I[iid]           # the Dec 17 32 x 32 redraw
    elif iid in icons.I:
        im = icons.I[iid]
    elif iid in furn:
        im = shrink(furn[iid])
    else:
        print("no icon for", iid)
        continue
    save("item_" + iid, im, "Item icons", nm, "32 x 32 icon")
# 16 px "mini" versions of every icon, for goods shown in the world (shelves,
# thought bubbles) at the world's 2x pixel size: one pixel grid everywhere
import minis
for iid, nm, kind, col in ITEMS:
    src = os.path.join(OUT, "item_" + iid + ".png")
    if os.path.exists(src):
        save("mini_" + iid, minis.mini(Image.open(src)), "Item icons", nm + " (small, for the world)", "16 x 16, drawn at 2x")
for k, im in icons32.HELD.items():
    save("held_" + k, im, "Item icons", k + " held in the hand (grip at %s)" % (icons32.HELD_GRIP[k],), "%d x %d, drawn at 2x" % im.size)

# ---------------------------------------------------------------- props and buildings
for k, (fn, what) in props.PROPS.items():
    im = fn()
    save("prop_" + k, im, "Props", what, "%d x %d, bottom aligned on its tile" % im.size)
save("prop_lamp_off", props.lamp(False), "Props", "street lamp, unlit (Old Town)", "16 x 34")
import props2   # second take (12-18): shop fittings, trough halves, the well, the road barrier
for k, im in props2.all_props2().items():
    save(k, im, "Props", k[5:].replace("_", " "), "%d x %d, bottom aligned on its tile" % im.size)
save("prop_shopfront", delve2.shopfront(), "Old Town", "an old shopfront you can read (some streets)", "32 x 34, foot at the bottom")
for name, (fn, what, (tw, th)) in buildings.BUILDINGS.items():
    if name in buildings2.BUILDINGS2:
        # second-pass building (house.py kit): footprint + 6 px each side + 26 px on top
        im = buildings2.BUILDINGS2[name]()
        save(name, im, "Buildings", what, "%d x %d: the footprint (%d x %d tiles) plus 6 px each side and 26 px on top; drawn by its bottom centre" % (im.width, im.height, tw, th))
        continue
    im = fn()
    save(name, im, "Buildings", what, "%d x %d: the footprint (%d x %d tiles) plus 2 px each side and 8 px on top. Door at the same place." % (im.width, im.height, tw, th))

for name, fn in cottages.COTTAGES.items():   # the Dec 17 cottages and shops (cottages.py)
    im = fn()
    what, (tw, th) = cottages.WHAT[name]
    save(name, im, "Buildings", what, "%d x %d: the footprint (%d x %d tiles) plus 6 px each side and 26 px on top; drawn by its bottom centre" % (im.width, im.height, tw, th))

for label in signs.BOARDS:   # hanging emblem signs (signs.py); the name is drawn by the game as you walk up
    im = signs.emblem_sign(label)
    save("sign_" + slug(label), im, "Buildings", "hanging sign: " + label, "%d x %d, drawn 2x, hung by its top-left (the wall plate)" % im.size)

for k, (fn, what) in interiors.FLOORS.items():   # room floors (interiors.py)
    save(k, fn(), "Interiors", what, "64 x 16: four 16 x 16 variants")
import floors2   # second take (12-18): 64 x 64 seamless floors and the room wall set
for k, (im, what) in floors2.all_floors().items():
    save(k, im, "Interiors", what, "64 x 64 seamless; tile (x, y) uses square (x mod 4, y mod 4)")
save("edge_wall", floors2.wall_edges(), "Interiors", "room walls", "9 pieces of 16 x 16: back wall face, left, right, front wall top, inside corners TL TR BL BR, back wall shadow on the floor")
for k, (fn, what) in interiors.FURNITURE.items():
    im = fn()
    save("furniture_" + k, im, "Interiors", what, "%d x %d, bottom aligned on its tile" % im.size)
import furniture2   # second take (12-18) of four furniture pieces, same sizes
for k, fn in furniture2.FURNITURE2.items():
    save("furniture_" + k, fn(), "Interiors", interiors.FURNITURE[k][1], "%d x %d, bottom aligned on its tile" % fn().size)
from PIL import Image
import home3   # third take (12-18 morning): cottage furniture and a two-tile back wall
save("floor_oak", home3.wide_boards(), "Interiors", "wide cottage floorboards (64 x 64 seamless)", "64 x 64 seamless")
for k, (im, what) in home3.all_home().items():
    save(k, im, "Interiors", what, "%d x %d, bottom aligned on its tile" % im.size)
_ew = floors2.wall_edges()
_walls = Image.new("RGBA", (16 * 12, 16))
_walls.alpha_composite(_ew, (0, 0))
_walls.paste(home3.wall_lower(), (0, 0))
_walls.paste(home3.wall_upper(), (16 * 9, 0))
_walls.paste(home3.side_upper(True), (16 * 10, 0))
_walls.paste(home3.side_upper(False), (16 * 11, 0))
save("edge_wall", _walls, "Interiors", "room walls", "12 pieces of 16 x 16: back wall (lower), left, right, front wall top, inside corners TL TR BL BR, back wall shadow, back wall upper (drawn one tile above the back wall), left and right wall tops above the back corners")

# ---------------------------------------------------------------- UI
for name, (im, what, spec) in ui.all_ui().items():
    save(name, im, "Interface", what, spec)
import hud3   # HUD skin, third take (12-18): pixel-art frames and icons
for name, (im, what, spec) in hud3.all_hud().items():
    save(name, im, "Interface", what, spec)
import hud_pack   # pack screen: tabs, buttons, skill bars and icons, portrait backdrop
for name, (im, what, spec) in hud_pack.all_pack().items():
    save(name, im, "Interface", what, spec)

# ---------------------------------------------------------------- hand edits win
custom = os.path.join(OUT, "custom")
if os.path.isdir(custom):
    for f in os.listdir(custom):
        if f.endswith(".png"):
            shutil.copy(os.path.join(custom, f), os.path.join(OUT, f))
            print("custom:", f)

json.dump(LIST, open(os.path.join(OUT, "art_list.json"), "w"), indent=1)
print("wrote %d pieces to %s" % (len(LIST), OUT))
