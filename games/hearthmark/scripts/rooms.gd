extends RefCounted
## ---------------------------------------------------------------------------
## Rooms: what's inside each building (see town.gd for the buildings).
##
## furnish() is called once per room by world.build_rooms(). It places the
## furniture and the built-in work stations, and records the spots villagers
## use there (routines.gd reads them):
##   room["bed"]    - the tile you sleep beside, if the room is a property
##   room["beds"]   - villager id -> the tile they sleep on
##   room["work"]   - villager id -> [tile, facing] where they work
##   room["seats"]  - tiles visitors sit or stand at (tables, the bar)
## All positions in a layout are relative to the room's top-left wall tile.
## Row 1 is the back wall's foot; the way out is in the middle of the bottom wall.
##
## Counters: stand in front of one and press A / E to deal with whoever is
## working behind it (main.gd handles the "counter" interaction).
## ---------------------------------------------------------------------------

const Town = preload("res://scripts/town.gd")

const UP := Vector2i(0, -1)
const DOWN := Vector2i(0, 1)

static func furnish(world, id: String, r: Rect2i, door_in: Vector2i) -> void:
	var o := r.position
	var room: Dictionary = world.rooms[id]
	room["beds"] = {}
	room["work"] = {}
	room["seats"] = []
	room["taken"] = {}
	var put := func(type: String, at: Vector2i, blocks := true, data := {}) -> void:
		if room["taken"].has(at):   # first come, first placed: a room's own pieces win over the common home layout
			return
		room["taken"][at] = type
		world.add_prop(type, o + at, blocks, data)
	var bed := func(at: Vector2i, who: String, data := {}) -> void:
		if room["taken"].has(at) or room["taken"].has(at + DOWN):
			return
		put.call("bed", at, true, data)
		put.call("bed_foot", at + DOWN, true, data)
		if who != "":
			room["beds"][who] = o + at
	var work := func(who: String, at: Vector2i, facing := UP) -> void:
		room["work"][who] = [o + at, facing]
	var counter := func(x0: int, x1: int, y: int) -> void:
		for x in range(x0, x1 + 1):
			var piece := "counter_l" if x == x0 else ("counter_r" if x == x1 else "counter")
			if x0 == x1:
				piece = "counter"
			put.call(piece, Vector2i(x, y), true, {"type": "counter", "room": id})
	var table := func(at: Vector2i, chairs := true) -> void:
		put.call("f_table", at)
		if chairs:
			put.call("f_chair", at + Vector2i(-1, 0))
			put.call("f_chair", at + Vector2i(1, 0))
		room["seats"].append(o + at + DOWN)
	var w: int = r.size.x
	var mine := {"type": "bed", "room": id}   # the bed you sleep in once the room is yours
	match id:
		# ---------------------------------------------------- the trade properties
		"cook":   # The Lantern: kitchen on the left, bar in the middle, rooms upstairs (the beds on the right)
			put.call("stove", Vector2i(2, 2), true, {"type": "station", "station": "stove"})
			put.call("stove", Vector2i(3, 2), true, {"type": "station", "station": "stove"})
			put.call("f_oven", Vector2i(5, 2), true, {"type": "station", "station": "oven"})
			put.call("f_cellar", Vector2i(7, 1), true, {})
			work.call("hob", Vector2i(2, 3))
			counter.call(12, 16, 6)
			work.call("sela", Vector2i(14, 5), DOWN)
			for x in [12, 14, 16]:
				room["seats"].append(o + Vector2i(x, 7))
			table.call(Vector2i(11, 3))
			table.call(Vector2i(15, 3))
			table.call(Vector2i(20, 12))
			bed.call(Vector2i(17, 2), "sela")
			bed.call(Vector2i(19, 2), "teo")
			bed.call(Vector2i(21, 2), "lucan")
			bed.call(Vector2i(23, 2), "hob", mine)
			work.call("bram", Vector2i(22, 8), DOWN)   # the fiddler's corner
			room["bed"] = o + Vector2i(22, 3)
			put.call("f_bookshelf", Vector2i(9, 1))
			put.call("f_lamp", Vector2i(24, 7))
			put.call("f_plant", Vector2i(1, 12))
			put.call("rug", Vector2i(13, 11), false)
		"tailor":
			put.call("bench", Vector2i(2, 2), true, {"type": "station", "station": "bench"})
			work.call("ines", Vector2i(2, 3))
			work.call("teo", Vector2i(4, 3))
			put.call("f_table", Vector2i(4, 2))
			property_home(put, bed, room, o, w, "ines", mine)
		"smith":
			put.call("forge", Vector2i(2, 2), true, {"type": "station", "station": "forge"})
			put.call("anvil", Vector2i(4, 2), true, {"type": "station", "station": "forge"})
			work.call("greta", Vector2i(4, 3))
			work.call("ansel", Vector2i(2, 3))
			put.call("f_chest", Vector2i(6, 1))
			property_home(put, bed, room, o, w, "greta", mine)
		"rancher":
			put.call("rack", Vector2i(2, 2), true, {"type": "station", "station": "rack"})
			work.call("cal", Vector2i(2, 3))
			work.call("junie", Vector2i(6, 3))   # the cheese press corner
			put.call("f_chest", Vector2i(4, 1))
			put.call("f_chest", Vector2i(5, 1))
			property_home(put, bed, room, o, w, "cal", mine)
		"farmer":
			put.call("f_chest", Vector2i(2, 1))
			put.call("f_chest", Vector2i(3, 1))
			put.call("f_table", Vector2i(4, 3))
			work.call("maren", Vector2i(4, 4))
			property_home(put, bed, room, o, w, "maren", mine)
		# ---------------------------------------------------- shops and work rooms
		"apothecary":
			for x in range(2, 9):
				put.call("shelf", Vector2i(x, 1), true, {})
			counter.call(3, 8, 5)
			work.call("dessa", Vector2i(6, 4), DOWN)
			put.call("f_plant", Vector2i(10, 1))
			bed.call(Vector2i(13, 2), "dessa")
			put.call("f_lamp", Vector2i(11, 1))
			put.call("f_chair", Vector2i(12, 6))
			put.call("rug", Vector2i(7, 8), false)
		"office":
			put.call("desk", Vector2i(6, 3), true, {"type": "counter", "room": id})
			work.call("lucan", Vector2i(6, 2), DOWN)
			put.call("f_bookshelf", Vector2i(2, 1))
			put.call("f_bookshelf", Vector2i(3, 1))
			put.call("f_painting", Vector2i(9, 1), false)
			put.call("f_chest", Vector2i(11, 1))
			put.call("f_chair", Vector2i(6, 5))
			put.call("f_plant", Vector2i(1, 8))
		"post":
			for x in range(2, 9):
				put.call("shelf", Vector2i(x, 1), true, {})
			counter.call(3, 8, 5)
			work.call("lyle", Vector2i(5, 4), DOWN)
			bed.call(Vector2i(13, 2), "lyle")
			put.call("f_chest", Vector2i(11, 1))
			put.call("f_lamp", Vector2i(14, 7))
		"lumber":
			put.call("bench", Vector2i(2, 2), true, {})
			put.call("bench", Vector2i(3, 2), true, {})
			put.call("f_table", Vector2i(6, 2))
			counter.call(6, 9, 7)
			work.call("otto", Vector2i(7, 6), DOWN)
			put.call("f_chest", Vector2i(8, 1))
			put.call("f_chest", Vector2i(9, 1))
			bed.call(Vector2i(17, 2), "ansel")
			put.call("f_lamp", Vector2i(15, 1))
			put.call("rug", Vector2i(16, 6), false)
		"surgery":
			put.call("desk", Vector2i(4, 3), true, {"type": "counter", "room": id})
			work.call("pryor", Vector2i(4, 2), DOWN)
			put.call("f_bookshelf", Vector2i(2, 1))
			bed.call(Vector2i(7, 2), "")   # the patients' cot
			put.call("f_plant", Vector2i(9, 1))
			bed.call(Vector2i(15, 2), "pryor")
			bed.call(Vector2i(17, 2), "pip")
			table.call(Vector2i(15, 7))
			put.call("rug", Vector2i(10, 8), false)
		"school":
			put.call("desk", Vector2i(9, 3), true, {"type": "counter", "room": id})
			work.call("nell", Vector2i(9, 2), DOWN)
			for y in [5, 7]:
				for x in [5, 8, 11, 14]:
					put.call("desk", Vector2i(x, y), true, {})
					room["seats"].append(o + Vector2i(x, y + 1))
			put.call("f_bookshelf", Vector2i(2, 1))
			put.call("f_bookshelf", Vector2i(3, 1))
			put.call("f_painting", Vector2i(13, 1), false)
			bed.call(Vector2i(17, 2), "nell")
		"lodge":
			put.call("f_painting", Vector2i(4, 0), false)
			home(put, bed, table, room, o, w, ["thorne"])
		"reeve":
			put.call("desk", Vector2i(3, 2), true, {"type": "counter", "room": id})
			work.call("ledger", Vector2i(3, 3))
			home(put, bed, table, room, o, w, ["otto", "tamsin"])
		"boarding":
			for x in [12, 14, 16]:
				bed.call(Vector2i(x, 1), "")
			home(put, bed, table, room, o, w, [])
			put.call("rug", Vector2i(10, 8), false)
		"ashby":
			for x in [3, 4, 8]:
				put.call("f_plant", Vector2i(x, 1))
			home(put, bed, table, room, o, w, ["ashby"])
		"watch":
			home(put, bed, table, room, o, w, ["joss"])
		"boathouse":
			put.call("f_chest", Vector2i(3, 1))
			home(put, bed, table, room, o, w, ["wren", "moss"])
		"bram":
			put.call("f_painting", Vector2i(4, 0), false)
			home(put, bed, table, room, o, w, ["bram"])
		"junie":
			put.call("f_flowerbox", Vector2i(4, 1))
			home(put, bed, table, room, o, w, ["junie"])
		"rook":
			put.call("f_bookshelf", Vector2i(4, 1))
			home(put, bed, table, room, o, w, ["tobin", "corin"])
	if not room.has("bed"):
		room["bed"] = door_in + UP * 2
	dress(world, id, r, door_in)

## What each room's floor is made of (interiors.py draws them). Rooms not
## listed keep plain pine boards. [art, x0, y0, x1, y1] inside the room.
const FLOORS := {
	"cook": [["floor_oak", 10, 1, 24, 14], ["floor_kitchen", 1, 1, 9, 14]],
	"smith": [["floor_flags", 1, 1, 13, 13], ["floor_oak", 14, 1, 20, 13]],
	"rancher": [["floor_straw", 1, 1, 11, 13], ["floor_oak", 12, 1, 20, 13]],
	"farmer": [["floor_oak", 1, 1, 20, 13]],
	"apothecary": [["floor_flags", 1, 1, 14, 10]],
	"office": [["floor_oak", 1, 1, 12, 9]], "surgery": [["floor_oak", 1, 1, 18, 11]],
	"lodge": [["floor_oak", 1, 1, 12, 9]], "rook": [["floor_oak", 1, 1, 14, 9]], "bram": [["floor_oak", 1, 1, 12, 9]],
	"watch": [["floor_flags", 1, 1, 12, 9]], "boathouse": [["floor_oak", 1, 1, 14, 9]], "lumber": [["floor_straw", 1, 1, 9, 11]],
	"reeve": [["floor_oak", 1, 1, 16, 10]], "post": [["floor_flags", 1, 1, 9, 9]],
}

## Things that make a room look lived in or worked in. Each one is only put
## down if its tile is free, so it never sits on a bed, a work spot, the shop's
## shelves or the walk in from the door.
const DRESSING := {
	"cook": [["potrack", 2, 0, false], ["potrack", 4, 0, false], ["bread", 1, 2], ["sink", 8, 3], ["sacks", 1, 6], ["barrel", 1, 7], ["barrel", 1, 8],
		["workbench", 4, 6], ["crate", 8, 8], ["crate", 1, 12], ["barrel", 24, 12], ["dresser", 24, 5]],
	"smith": [["toolrack", 3, 0, false], ["toolrack", 9, 0, false], ["coalbin", 1, 2], ["tub", 6, 3], ["anvilstand", 8, 2], ["crate", 1, 6],
		["barrel", 1, 7], ["crate", 12, 1], ["barrel", 11, 1], ["wardrobe", 19, 1], ["dresser", 15, 1]],
	"rancher": [["haybale", 1, 5], ["haybale", 1, 6], ["haybale", 2, 6], ["barrel", 7, 1], ["sacks", 8, 1], ["crate", 9, 1], ["barrel", 10, 6],
		["wardrobe", 19, 1], ["dresser", 15, 1]],
	"farmer": [["sacks", 1, 4], ["sacks", 1, 5], ["barrel", 6, 1], ["crate", 7, 1], ["hearth", 10, 1], ["sink", 8, 1], ["wardrobe", 19, 1], ["dresser", 15, 1]],
	"tailor": [["clothbolts", 6, 1], ["clothbolts", 7, 1], ["dressform", 9, 2], ["dressform", 11, 2], ["crate", 1, 5], ["wardrobe", 19, 1], ["dresser", 15, 1]],
	"apothecary": [["jars", 1, 2], ["jars", 1, 3], ["sacks", 10, 7], ["barrel", 14, 8], ["crate", 1, 9]],
	"office": [["crate", 12, 8], ["dresser", 1, 3]],
	"surgery": [["jars", 1, 3], ["sink", 10, 1], ["wardrobe", 18, 5]],
	"school": [["crate", 18, 10]],
	"lumber": [["workbench", 2, 5], ["workbench", 3, 5], ["crate", 1, 9], ["barrel", 11, 1], ["sacks", 12, 1]],
	"post": [["crate", 1, 3], ["crate", 1, 4], ["sacks", 1, 8], ["barrel", 9, 1]],
}

## Windows along each room's back wall, skipping spots behind tall furniture.
const TALL := ["f_bookshelf", "f_wardrobe", "f_jars", "f_clothbolts", "f_hearth", "f_bread", "f_lamp"]

static func dress(world, id: String, r: Rect2i, door_in: Vector2i) -> void:
	var o := r.position
	var room: Dictionary = world.rooms[id]
	var floors: Array = FLOORS.get(id, [] if id in ["school", "tailor"] else [["floor_oak", 1, 1, 40, 40]])
	for f in floors:
		for y in range(int(f[2]), int(f[4]) + 1):
			for x in range(int(f[1]), int(f[3]) + 1):
				if r.grow(-1).has_point(o + Vector2i(x, y)):
					world.floor_art[o + Vector2i(x, y)] = f[0]
	# tiles nothing may go on: the way in, beds, work spots, seats, and the shop fittings
	var keep := {}
	for y in range(door_in.y - 3, door_in.y + 1):
		for x in range(door_in.x - 1, door_in.x + 2):
			keep[Vector2i(x, y)] = true
	for t in room["beds"].values():
		keep[t] = true
		keep[t + DOWN] = true
	for v in room["work"].values():
		keep[v[0]] = true
	for t in room["seats"]:
		keep[t] = true
	keep[room["bed"]] = true
	if id in ["cook", "tailor", "smith", "rancher", "farmer"]:
		for x in [3, 5, 7, 14, 16, 18]:
			keep[o + Vector2i(x, 10)] = true
			keep[o + Vector2i(x, 11)] = true
		for x in range(3, 7):
			keep[o + Vector2i(x, 7)] = true
			keep[o + Vector2i(x, 8)] = true
		keep[o + Vector2i(4, 6)] = true
		keep[o + Vector2i(13, 2)] = true
		keep[o + Vector2i(13, 3)] = true
	var used := {}
	for p in world.props:
		used[p["tile"]] = p["type"]
	var w := r.size.x
	var dressing: Array = DRESSING.get(id, [] if room.get("dressed", false) else [["hearth", 5, 1], ["wardrobe", 1, 1], ["dresser", 8, 1], ["crate", 1, 6], ["barrel", w - 2, 9]])
	for d in dressing:
		var t: Vector2i = o + Vector2i(d[1], d[2])
		var on_wall: bool = d.size() > 3 and not d[3]
		if on_wall:
			if not used.has(t):
				world.add_prop("f_" + d[0], t, false, {})
				used[t] = "f_" + d[0]
			continue
		if keep.has(t) or used.has(t) or world.is_solid(t) or not r.grow(-1).has_point(t):
			continue
		world.add_prop("f_" + d[0], t, true, {})
		used[t] = "f_" + d[0]
	var x := 3
	while x < w - 2:
		var t := o + Vector2i(x, 0)
		if not used.has(t) and not (used.get(t + DOWN, "") in TALL):
			world.add_prop("f_window", t, false, {})
		x += 5

## The living end of a trade property (the right side): a bed, a table and a
## lamp. The bed becomes yours once you own the place.
static func property_home(put: Callable, bed: Callable, room: Dictionary, o: Vector2i, w: int, owner: String, mine: Dictionary) -> void:
	bed.call(Vector2i(w - 3, 2), owner, mine)
	room["bed"] = o + Vector2i(w - 4, 3)
	put.call("f_table", Vector2i(w - 6, 3))
	put.call("f_chair", Vector2i(w - 7, 3))
	room["seats"].append(o + Vector2i(w - 6, 4))
	put.call("f_lamp", Vector2i(w - 2, 6))
	put.call("f_plant", Vector2i(1, 12))
	put.call("rug", Vector2i(w / 2, 8), false)

## A plain home: beds along the back right, a table with chairs, a stove and a rug.
static func home(put: Callable, bed: Callable, table: Callable, room: Dictionary, o: Vector2i, w: int, who: Array) -> void:
	# A cottage laid out in corners (Dec 18, Alex: "the inside of the home is
	# ugly"): beds against the back wall on the right with a nightstand, the
	# kitchen dresser and shelf back left, the hearth in the middle of the back
	# wall with the armchair and rag rug in front, the table and chairs front left.
	var x := w - 3
	for v in who:
		bed.call(Vector2i(x, 1), v)
		x -= 2
	if who.is_empty():
		bed.call(Vector2i(w - 3, 1), "")
	put.call("f_nightstand", Vector2i(w - 2, 1))
	put.call("f_hutch", Vector2i(1, 1))
	put.call("f_shelf", Vector2i(2, 0), false)
	put.call("f_barrel", Vector2i(2, 1))
	put.call("f_hearth", Vector2i(6, 1))
	put.call("f_armchair", Vector2i(5, 2))
	put.call("f_ragrug", Vector2i(6, 3), false)
	table.call(Vector2i(3, 6))
	put.call("f_plant", Vector2i(1, 8))
	put.call("f_plant", Vector2i(w - 2, 8))
	put.call("f_wardrobe", Vector2i(w - 2, 4))
	put.call("f_chest", Vector2i(w - 3, 3))
	room["dressed"] = true