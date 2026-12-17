extends Node2D
## ---------------------------------------------------------------------------
## World: the map of Kettle Crossing and the store interior.
##
## The map is a grid of 32 px tiles. `ground` says what each tile looks like,
## `solid` says whether you can walk on it, and `interact` maps a tile to the
## thing you can use there (a shelf, a door, a sign...).
##
## The outdoor town is x 0-109. The store interior sits off to the right of
## the map (x 114-129) and the player is moved there through the front door.
##
## Closed roads at the map edges are where future areas will join on.
## ---------------------------------------------------------------------------

const Art = preload("res://scripts/art.gd")
const Data = preload("res://scripts/data.gd")
const Actors = preload("res://scripts/actors.gd")

enum G { GRASS, PATH, COBBLE, WATER, BRIDGE, YARD, FIELD, FLOOR, WALL, VOID, PEN, QUARRY }

const T := 32
const W := 132
const H := 80
const OUT_W := 110
const INTERIOR := Rect2i(114, 8, 16, 13)    # the store, walls included
const PEN := Rect2(19.6, 10.0, 9.8, 11.0)    # where your animals wander in Whitlock pasture (tiles)

var ground := PackedByteArray()
var solid := PackedByteArray()
var buildings := []   # {rect: Rect2i, wall, roof, door: Vector2i, name}
var trees := []       # Vector2i
var fences := []      # Vector2i
var props := []       # {type, tile}
var interact := {}    # Vector2i -> {type: String, ...}
var zones := []       # {rect: Rect2i, name}
const WILD_COWS := [Vector2(21.5, 12.5), Vector2(25.5, 15.5), Vector2(23.5, 20.5), Vector2(27, 11.5)]  # Cal's herd, until you own the ranch
const TROUGH_TILE := Vector2i(28, 9)

var store_door_in := Vector2i(121, 20)
var shelf_tiles := [Vector2i(116, 17), Vector2i(118, 17), Vector2i(120, 17), Vector2i(123, 17), Vector2i(125, 17), Vector2i(127, 17)]
var bed_tile := Vector2i(127, 10)

# ------------------------------------------------------------------ queries

func idx(t: Vector2i) -> int:
	return t.y * W + t.x

func in_bounds(t: Vector2i) -> bool:
	return t.x >= 0 and t.y >= 0 and t.x < W and t.y < H

func get_g(t: Vector2i) -> int:
	return ground[idx(t)] if in_bounds(t) else G.VOID

func set_g(t: Vector2i, g: int) -> void:
	if in_bounds(t):
		ground[idx(t)] = g

func is_solid(t: Vector2i) -> bool:
	return solid[idx(t)] == 1 if in_bounds(t) else true

func set_solid(t: Vector2i, on: bool = true) -> void:
	if in_bounds(t):
		solid[idx(t)] = 1 if on else 0

func fill(r: Rect2i, g: int) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			set_g(Vector2i(x, y), g)

func is_tillable(t: Vector2i) -> bool:
	return get_g(t) == G.FIELD and not is_solid(t)

func zone_name(t: Vector2i) -> String:
	for z in zones:
		if z["rect"].has_point(t):
			return z["name"]
	return "Kettle Crossing"

# ------------------------------------------------------------------ building the map

func _ready() -> void:
	build()

func build() -> void:
	ground.resize(W * H)
	solid.resize(W * H)
	ground.fill(G.GRASS)
	solid.fill(0)
	fill(Rect2i(OUT_W, 0, W - OUT_W, H), G.VOID)
	for y in H:
		for x in range(OUT_W, W):
			set_solid(Vector2i(x, y))

	zones = [
		{"rect": Rect2i(33, 4, 25, 23), "name": "Town plots"},
		{"rect": Rect2i(36, 28, 28, 16), "name": "Crossing Square"},
		{"rect": Rect2i(2, 6, 30, 28), "name": "Whitlock Ranch"},
		{"rect": Rect2i(2, 36, 30, 20), "name": "Ostby Fields"},
		{"rect": Rect2i(66, 18, 26, 16), "name": "Smithy Row"},
		{"rect": Rect2i(60, 44, 20, 12), "name": "The Lantern"},
		{"rect": Rect2i(88, 30, 22, 12), "name": "Caravan Camp"},
		{"rect": Rect2i(30, 56, 80, 3), "name": "The Mill River"},
		{"rect": TENTS, "name": "Riverside Tents"},
		{"rect": Rect2i(62, 60, 17, 12), "name": "The Old Quarry"},
		{"rect": Rect2i(30, 59, 80, 21), "name": "Eastwood"},
		{"rect": INTERIOR, "name": "Your shop"},
	]

	# Border of trees, with closed roads where future areas will join
	for x in OUT_W:
		add_tree(Vector2i(x, 0))
		add_tree(Vector2i(x, H - 1))
	for y in H:
		add_tree(Vector2i(0, y))
		add_tree(Vector2i(OUT_W - 1, y))

	# Roads
	fill(Rect2i(7, 47, 8, 1), G.PATH)            # Ostby House door to the fields lane
	fill(Rect2i(36, 29, 28, 14), G.COBBLE)       # Crossing Square
	fill(Rect2i(1, 34, 35, 3), G.PATH)           # west road (the Gilt Road)
	fill(Rect2i(64, 34, 45, 3), G.PATH)          # east road (to the caravan road)
	fill(Rect2i(59, 1, 3, 28), G.PATH)           # north road (the Highland Trail)
	fill(Rect2i(59, 43, 3, 36), G.PATH)          # south road (to the Lakeshore)
	fill(Rect2i(20, 25, 2, 9), G.PATH)           # ranch lane
	fill(Rect2i(13, 37, 2, 10), G.PATH)          # fields lane, from the road down to the Ostby path
	fill(Rect2i(27, 33, 1, 1), G.PATH)           # Schoolhouse door to the west road
	fill(Rect2i(62, 14, 8, 1), G.PATH)           # Reeve's House door to the north road
	fill(Rect2i(66, 29, 24, 2), G.PATH)          # Smithy Row
	fill(Rect2i(66, 31, 2, 3), G.PATH)
	fill(Rect2i(62, 53, 14, 2), G.PATH)          # in front of the Lantern
	fill(Rect2i(90, 31, 16, 3), G.PATH)          # caravan camp
	fill(Rect2i(62, 65, 2, 2), G.PATH)           # spur to the quarry
	fill(QUARRY_RECT, G.QUARRY)

	# River and bridge
	fill(Rect2i(30, 56, 80, 3), G.WATER)
	fill(Rect2i(59, 56, 3, 3), G.BRIDGE)
	for y in range(56, 59):
		for x in range(30, OUT_W):
			if get_g(Vector2i(x, y)) == G.WATER:
				set_solid(Vector2i(x, y))

	# Each trade's workplace sits on its own property. You can only use a
	# workplace once you own that property (your own trade, or a buy-out).
	# Smithy: forge and anvil
	add_prop("forge", Vector2i(75, 31), true, {"type": "station", "station": "forge"})
	add_prop("anvil", Vector2i(77, 31), true, {"type": "station", "station": "forge"})
	# Varga Tailoring: an outdoor cutting bench
	add_prop("bench", Vector2i(86, 31), true, {"type": "station", "station": "bench"})
	# The Lantern: the kitchen stoves out back
	add_prop("stove", Vector2i(74, 53), true, {"type": "station", "station": "stove"})
	add_prop("stove", Vector2i(75, 53), true, {"type": "station", "station": "stove"})

	# Town plots where the old store stood: room for town building later
	add_prop("sign", Vector2i(45, 26), true, {"type": "sign", "text": "Town plots. Empty for now: this is where new town buildings will go (town building comes in a later build)."})

	# Buildings
	add_building(Rect2i(7, 11, 10, 8), Color(0.62, 0.26, 0.2), Color(0.38, 0.32, 0.3), Vector2i(12, 18), "Whitlock Barn")
	add_building(Rect2i(5, 40, 7, 7), Color(0.74, 0.64, 0.48), Color(0.42, 0.36, 0.26), Vector2i(8, 46), "Ostby House")
	add_building(Rect2i(70, 22, 8, 7), Color(0.45, 0.44, 0.46), Color(0.28, 0.28, 0.32), Vector2i(73, 28), "Strand Smithy")
	add_building(Rect2i(80, 22, 8, 7), Color(0.74, 0.58, 0.62), Color(0.48, 0.26, 0.42), Vector2i(83, 28), "Varga Tailoring")
	add_building(Rect2i(64, 45, 11, 8), Color(0.68, 0.52, 0.32), Color(0.52, 0.3, 0.16), Vector2i(69, 52), "The Lantern")
	add_building(Rect2i(24, 27, 7, 6), Color(0.78, 0.74, 0.66), Color(0.3, 0.36, 0.48), Vector2i(27, 32), "Schoolhouse")
	add_building(Rect2i(66, 8, 7, 6), Color(0.7, 0.64, 0.52), Color(0.42, 0.32, 0.26), Vector2i(69, 13), "Reeve's House")

	# Whitlock pasture
	for x in range(18, 31):
		add_fence(Vector2i(x, 8))
		add_fence(Vector2i(x, 24))
	for y in range(9, 24):
		add_fence(Vector2i(18, y))
		add_fence(Vector2i(30, y))
	fill(Rect2i(19, 9, 11, 15), G.PEN)
	for x in [20, 21]:   # gate onto the ranch lane
		solid[idx(Vector2i(x, 24))] = 0
		fences.erase(Vector2i(x, 24))
	add_prop("trough", TROUGH_TILE, true, {"type": "trough"})
	add_prop("trough", TROUGH_TILE + Vector2i(1, 0), true, {"type": "trough"})
	add_prop("rack", Vector2i(25, 22), true, {"type": "station", "station": "rack"})

	# Ostby fields (Maren's crops)
	fill(Rect2i(16, 41, 14, 12), G.FIELD)
	for x in range(15, 31):
		add_fence(Vector2i(x, 40))
		add_fence(Vector2i(x, 53))
	for y in range(41, 53):
		if y != 47:   # gate from the Ostby house path
			add_fence(Vector2i(15, y))
		add_fence(Vector2i(30, y))

	# Town props
	add_prop("pact_stone", Vector2i(50, 36), true, {"type": "pact_stone"})
	add_prop("board", Vector2i(42, 30), true, {"type": "board"})
	add_prop("well", Vector2i(59, 21), true, {"type": "old_well"})
	add_prop("wagon", Vector2i(100, 31), true, {})
	add_prop("wagon2", Vector2i(101, 31), true, {})
	add_prop("lamp", Vector2i(38, 30), true, {})
	add_prop("lamp", Vector2i(62, 30), true, {})
	add_prop("lamp", Vector2i(38, 41), true, {})
	add_prop("lamp", Vector2i(62, 41), true, {})
	add_prop("barricade", Vector2i(60, 0), true, {"type": "sign", "text": "The Highland Trail. Closed for now (future area)."})
	add_prop("barricade", Vector2i(OUT_W - 1, 35), true, {"type": "sign", "text": "The Dustreach caravan road. Closed until the passes clear (future area)."})
	add_prop("barricade", Vector2i(60, H - 1), true, {"type": "sign", "text": "The Lakeshore. The road is washed out (future area)."})
	add_prop("barricade", Vector2i(0, 35), true, {"type": "sign", "text": "The Gilt Road, west to the city (future area)."})
	add_prop("sign", Vector2i(62, 64), true, {"type": "sign", "text": "The Old Quarry. Iron ore and coal, free to anyone with a pickaxe. New rocks surface every night."})

	# Trees
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	scatter(Rect2i(1, 1, 30, 5), 0.25, rng)
	scatter(Rect2i(74, 1, 35, 17), 0.18, rng)
	scatter(Rect2i(90, 42, 19, 13), 0.2, rng)
	scatter(Rect2i(30, 59, 79, 20), 0.3, rng)
	scatter(Rect2i(1, 55, 28, 24), 0.22, rng)
	scatter(Rect2i(32, 44, 26, 11), 0.08, rng)
	# Leave a clearing by the river for the tent village (co-op)
	for t in trees.duplicate():
		if TENTS.has_point(t):
			trees.erase(t)
			set_solid(t, false)

	# Store interior
	fill(INTERIOR, G.WALL)
	fill(INTERIOR.grow(-1), G.FLOOR)
	for y in range(INTERIOR.position.y, INTERIOR.end.y):
		for x in range(INTERIOR.position.x, INTERIOR.end.x):
			var t := Vector2i(x, y)
			set_solid(t, get_g(t) == G.WALL)
	set_g(store_door_in, G.FLOOR)
	set_solid(store_door_in, false)
	# Every home shares this room. The counter, shelves, register and desk only
	# exist in your shop (your starting property); other homes start empty
	# apart from the bed, ready for your own furniture and stations.
	for x in range(116, 120):
		add_shop_prop("counter", Vector2i(x, 14), true, {})
	for i in shelf_tiles.size():
		add_shop_prop("shelf", shelf_tiles[i], true, {"type": "shelf", "index": i})
	add_prop("bed", bed_tile, true, {"type": "bed"})
	add_prop("bed_foot", bed_tile + Vector2i(0, 1), true, {"type": "bed"})
	add_shop_prop("desk", Vector2i(119, 9), true, {"type": "note"})
	add_shop_prop("rug", Vector2i(121, 12), false, {})
	add_shop_prop("register", Vector2i(117, 13), false, {})

const QUARRY_RECT := Rect2i(64, 62, 13, 8)
const TENTS := Rect2i(89, 44, 15, 10)   # clearing for the co-op tent village

func add_tree(t: Vector2i) -> void:
	trees.append(t)
	set_solid(t)

func add_fence(t: Vector2i) -> void:
	fences.append(t)
	set_solid(t)

var shop_only := {}   # Vector2i -> true for props that exist only in the shop
var season := 0       # main.gd sets this; grass and trees change with it
var show_shop := true # main.gd sets this to whether you're standing in your shop

func add_shop_prop(type: String, t: Vector2i, blocks: bool, data: Dictionary) -> void:
	shop_only[t] = true
	add_prop(type, t, blocks, data)

## Like is_solid, but shop furniture isn't there when you're in another home.
func blocks_at(t: Vector2i, in_shop: bool) -> bool:
	if not in_shop and shop_only.has(t):
		return false
	return is_solid(t)

## The interaction at t, if it exists in the home you're standing in.
func interact_at(t: Vector2i, in_shop: bool) -> Dictionary:
	if not interact.has(t) or (not in_shop and shop_only.has(t)):
		return {}
	return interact[t]

func add_prop(type: String, t: Vector2i, blocks: bool, data: Dictionary) -> void:
	props.append({"type": type, "tile": t})
	if blocks:
		set_solid(t)
	if not data.is_empty():
		interact[t] = data

func add_building(r: Rect2i, wall: Color, roof: Color, door: Vector2i, bname: String) -> void:
	buildings.append({"rect": r, "wall": wall, "roof": roof, "door": door, "name": bname})
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			set_solid(Vector2i(x, y))
	interact[door] = {"type": "door", "name": bname}
	for trade in Data.PROPERTIES:
		if Data.PROPERTIES[trade]["door"] == door:
			interact[door] = {"type": "property", "trade": trade}

## Places trees at random in a rectangle, only on open grass.
func scatter(r: Rect2i, density: float, rng: RandomNumberGenerator) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var t := Vector2i(x, y)
			if rng.randf() > density or is_solid(t):
				continue
			var ok := true
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var n := t + Vector2i(dx, dy)
					if get_g(n) != G.GRASS or (is_solid(n) and not trees.has(n)):
						ok = false
			if ok:
				add_tree(t)

# ------------------------------------------------------------------ drawing

static func hash2(x: int, y: int) -> int:
	return absi((x * 73856093) ^ (y * 19349663)) % 1000

## A well-scrambled hash, so tile variants don't line up in rows.
static func mix_hash(x: int, y: int) -> int:
	var h: int = (x * 374761393 + y * 668265263) & 0x7fffffff
	h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff
	return (h ^ (h >> 16)) & 0x7fffffff

func ground_color(g: int, x: int, y: int) -> Color:
	var v := (hash2(x, y) % 7) * 0.006
	match g:
		G.GRASS: return Color(0.43 + v, 0.6 + v, 0.29)
		G.PATH: return Color(0.74 + v, 0.62 + v, 0.44 + v)
		G.COBBLE: return Color(0.6 + v, 0.57 + v, 0.52 + v)
		G.WATER: return Color(0.24, 0.48 + v, 0.68 + v)
		G.BRIDGE: return Color(0.56, 0.39, 0.23)
		G.YARD: return Color(0.48 + v, 0.6 + v, 0.31)
		G.PEN: return Color(0.5 + v, 0.6 + v, 0.33)
		G.FIELD: return Color(0.5, 0.36, 0.22)
		G.FLOOR: return Color(0.64 + v, 0.47 + v, 0.31)
		G.WALL: return Color(0.36, 0.26, 0.19)
		G.QUARRY: return Color(0.6 + v, 0.56 + v, 0.5)
	return Color(0.06, 0.05, 0.07)

func _draw() -> void:
	var font := ThemeDB.fallback_font
	for y in H:
		for x in W:
			draw_tile(ground[y * W + x], x, y)
	for f in fences:
		draw_fence(Vector2(f) * T, (fences.has(f + Vector2i(0, 1)) or fences.has(f - Vector2i(0, 1))) and not fences.has(f + Vector2i(1, 0)) and not fences.has(f - Vector2i(1, 0)))
	var dm := Vector2(store_door_in) * T
	draw_rect(Rect2(dm.x + 2, dm.y + 4, 28, 24), Color(0.55, 0.25, 0.2))
	label(self, font, dm + Vector2(16, 46), "Exit", 13)
	for p in props:
		if p["type"] in FLAT_PROPS and (show_shop or not shop_only.has(p["tile"])):
			draw_prop(self, p["type"], Vector2(p["tile"]) * T, font)
	for n in standing:
		if n.kind == "prop":
			n.visible = show_shop or not shop_only.has(n.item["tile"])

# ------------------------------------------------------------------ depth

## Props that lie flat on the ground. Everything else stands up, so people
## can walk in front of it or behind it.
const FLAT_PROPS := ["rug"]

var standing := []   # Standing nodes, made by make_standing()

## One tall thing on the map (a tree, building or prop), drawn on its own node
## whose position is its foot. main.gd puts these and every person in one
## y-sorted layer, so whoever is further down the screen is drawn in front.
class Standing extends Node2D:
	var world
	var kind := ""
	var item
	var reveal := 0.0   # buildings: how far the hanging name sign has opened

	## How close (px) the player must be to a building's door for its sign to open.
	const SIGN_RANGE := 150.0

	func _draw() -> void:
		world.draw_standing(self, kind, item, -position)

	## Buildings only: open the name sign as the player comes near the door.
	func _process(delta: float) -> void:
		if kind != "building":
			set_process(false)
			return
		var door := Vector2(item["door"]) * 32 + Vector2(16, 16)
		var want := 1.0 if door.distance_to(Actors.Person.focus) < SIGN_RANGE else 0.0
		if reveal != want:
			reveal = move_toward(reveal, want, delta * 3.0)
			queue_redraw()

## Makes a Standing node for every tree, building and tall prop, under `layer`.
func make_standing(layer: Node2D) -> void:
	var add := func(kind: String, item, foot: Vector2) -> void:
		var n := Standing.new()
		n.world = self
		n.kind = kind
		n.item = item
		n.position = foot
		layer.add_child(n)
		standing.append(n)
	for b in buildings:
		var r: Rect2i = b["rect"]
		add.call("building", b, Vector2(r.position.x + r.size.x / 2.0, r.end.y) * T - Vector2(0, 2))
	for p in props:
		if not p["type"] in FLAT_PROPS:
			add.call("prop", p, Vector2(p["tile"]) * T + Vector2(16, 28))
	for t in trees:
		add.call("tree", t, Vector2(t) * T + Vector2(16, 28))

## Draws one standing thing, shifted by `off` (minus the node's position, so
## the drawing stays local to the node and Godot can cull it properly).
## Hides the outdoor trees, buildings and props while you're indoors or below
## (they would otherwise peek in at the edges of the screen).
## Repaints the ground and trees for a new season.
func set_season(n: int) -> void:
	if n == season:
		return
	season = n
	queue_redraw()
	for st in standing:
		if st.kind == "tree":
			st.queue_redraw()

func show_outdoors(on: bool) -> void:
	for n in standing:
		if not INTERIOR.has_point(Vector2i(n.position / T)):
			n.visible = on

func draw_standing(ci: CanvasItem, kind: String, item, off: Vector2) -> void:
	match kind:
		"building":
			var r: Rect2i = item["rect"]
			Art.building(ci, Rect2(Vector2(r.position) * T + off, Vector2(r.size) * T), item["wall"], item["roof"], Vector2(item["door"]) * T + off, item["name"], ci.reveal)
		"prop":
			draw_prop(ci, item["type"], Vector2(item["tile"]) * T + off, ThemeDB.fallback_font)
		"tree":
			Art.tree(ci, Vector2(item) * T + off, hash2(item.x, item.y), season)

## Art file for each kind of ground (art/tile_<name>.png).
const TILE_ART := {G.GRASS: "tile_grass", G.PATH: "tile_path", G.COBBLE: "tile_cobble", G.WATER: "tile_water", G.BRIDGE: "tile_bridge",
	G.YARD: "tile_yard", G.FIELD: "tile_field", G.FLOOR: "tile_floor", G.WALL: "tile_wall", G.PEN: "tile_pen", G.QUARRY: "tile_quarry"}
const GREEN := [G.GRASS, G.YARD, G.PEN]

func draw_tile(g: int, x: int, y: int) -> void:
	var p := Vector2(x, y) * T
	var t: Texture2D = null
	if season >= 2 and g in GREEN:   # autumn and winter grass
		t = Art.tex(["tile_grass_autumn", "tile_grass_winter"][season - 2])
	if t == null:
		t = Art.tex(TILE_ART.get(g, ""))
	if t:
		if t.get_height() > 16:
			# a big seamless ground sheet: each tile shows its own square of it
			var mw := t.get_width() / 16
			var mh := t.get_height() / 16
			draw_texture_rect_region(t, Rect2(p, Vector2(T, T)), Rect2(posmod(x, mw) * 16, posmod(y, mh) * 16, 16, 16))
		else:
			var n: int = Art.frames(t, 16)
			draw_texture_rect_region(t, Rect2(p, Vector2(T, T)), Rect2((mix_hash(x, y) % n) * 16, 0, 16, 16))
		draw_edges(g, x, y, p)
		return
	var c := ground_color(g, x, y)
	draw_rect(Rect2(p, Vector2(T, T)), c)
	var h := hash2(x, y)
	match g:
		G.GRASS, G.YARD, G.PEN:
			if h % 5 == 0:
				var q := p + Vector2(6 + h % 18, 8 + (h / 7) % 16)
				draw_line(q, q + Vector2(-2, -5), c.darkened(0.2), 1.5)
				draw_line(q, q + Vector2(2, -6), c.darkened(0.2), 1.5)
			if g == G.GRASS and h % 37 == 0:
				draw_circle(p + Vector2(10 + h % 12, 12 + h % 9), 2.2, [Color(0.95, 0.9, 0.5), Color(0.95, 0.6, 0.7), Color(0.85, 0.85, 1.0)][h % 3])
		G.PATH, G.QUARRY:
			if h % 4 == 0:
				draw_circle(p + Vector2(6 + h % 20, 6 + (h / 5) % 20), 2, c.darkened(0.18))
			if h % 9 == 0:
				draw_circle(p + Vector2(4 + (h / 3) % 22, 4 + (h / 11) % 22), 1.5, c.lightened(0.15))
		G.COBBLE:
			for i in 4:
				var sx := p.x + (i % 2) * 16 + ((y % 2) * 8)
				var sy := p.y + (i / 2) * 16
				draw_rect(Rect2(sx + 1, sy + 1, 14, 14), c.lightened(0.04 * ((h + i) % 3)))
				draw_rect(Rect2(sx + 1, sy + 13, 14, 2), c.darkened(0.15))
		G.WATER:
			if (x + y) % 3 == 0:
				draw_line(p + Vector2(6, 12 + h % 10), p + Vector2(18, 12 + h % 10), Color(0.55, 0.75, 0.9, 0.6), 2)
			if get_g(Vector2i(x, y - 1)) != G.WATER and get_g(Vector2i(x, y - 1)) != G.BRIDGE:
				draw_rect(Rect2(p, Vector2(T, 4)), Color(0.35, 0.3, 0.2))
		G.BRIDGE:
			for i in 4:
				draw_line(p + Vector2(0, i * 8 + 7), p + Vector2(T, i * 8 + 7), Color(0.4, 0.27, 0.15), 1.5)
			draw_rect(Rect2(p.x, p.y, 3, T), Color(0.35, 0.22, 0.12))
		G.FIELD:
			if x % 2 == 0:
				draw_rect(Rect2(p.x + 6, p.y + 4, 20, 24), Color(0.5, 0.68, 0.3))
				draw_circle(p + Vector2(16, 10), 5, Color(0.6, 0.76, 0.35))
		G.FLOOR:
			draw_line(p + Vector2(0, T - 1), p + Vector2(T, T - 1), c.darkened(0.15), 1)
			draw_line(p + Vector2((y % 2) * 16, 0), p + Vector2((y % 2) * 16, T), c.darkened(0.12), 1)
		G.WALL:
			draw_rect(Rect2(p.x, p.y + T - 6, T, 6), c.lightened(0.12))

## Softens the seams where grass meets a path, field or square: little grass
## tufts spill over the edge, and water gets a muddy bank.
func draw_edges(g: int, x: int, y: int, p: Vector2) -> void:
	if g == G.WATER:
		var up := get_g(Vector2i(x, y - 1))
		var bank: Texture2D = Art.tex("edge_water")
		if bank and up != G.WATER and up != G.BRIDGE:
			draw_texture_rect(bank, Rect2(p, Vector2(T, T)), false)
			return
		if up != G.WATER and up != G.BRIDGE:
			draw_rect(Rect2(p, Vector2(T, 6)), Color(0.42, 0.33, 0.22))
			draw_rect(Rect2(p.x, p.y + 6, T, 2), Color(0.3, 0.45, 0.55))
		return
	if g in GREEN or g == G.FLOOR or g == G.WALL or g == G.VOID or g == G.BRIDGE:
		return
	# art/edge_grass.png: 4 pieces (grass over the top, bottom, left, right edge)
	var et: Texture2D = Art.tex(["edge_grass", "edge_grass", "edge_grass_autumn", "edge_grass_winter"][season])
	if et == null:
		et = Art.tex("edge_grass")
	if et:
		var i := 0
		for d in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]:
			if get_g(Vector2i(x, y) + d) in GREEN:
				draw_texture_rect_region(et, Rect2(p, Vector2(T, T)), Rect2(i * 16, 0, 16, 16))
			i += 1
		return
	var h := hash2(x, y)
	var tuft: Color = [Color(0.36, 0.56, 0.24), Color(0.36, 0.56, 0.24), Color(0.55, 0.55, 0.28), Color(0.88, 0.91, 0.95)][season]
	for d in [Vector2i(0, -1), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(1, 0)]:
		if not get_g(Vector2i(x, y) + d) in GREEN:
			continue
		for i in 4:
			var k := (h / (i + 1) + i * 7) % 26 + 2
			var depth := 2 + (h + i) % 3 * 2
			var r: Rect2
			match d:
				Vector2i(0, -1): r = Rect2(p.x + k, p.y, 4, depth)
				Vector2i(0, 1): r = Rect2(p.x + k, p.y + T - depth, 4, depth)
				Vector2i(-1, 0): r = Rect2(p.x, p.y + k, depth, 4)
				_: r = Rect2(p.x + T - depth, p.y + k, depth, 4)
			draw_rect(r, tuft)
		var line_r: Rect2
		match d:
			Vector2i(0, -1): line_r = Rect2(p.x, p.y, T, 2)
			Vector2i(0, 1): line_r = Rect2(p.x, p.y + T - 2, T, 2)
			Vector2i(-1, 0): line_r = Rect2(p.x, p.y, 2, T)
			_: line_r = Rect2(p.x + T - 2, p.y, 2, T)
		draw_rect(line_r, tuft)

func draw_fence(p: Vector2, upright := false) -> void:
	var ft: Texture2D = Art.tex("fence")
	if ft:
		Art.draw2x(self, ft, p + Vector2(16, 32), 16, 1 if upright and Art.frames(ft, 16) > 1 else 0)
		return
	var wood := Color(0.52, 0.36, 0.2)
	draw_rect(Rect2(p.x, p.y + 11, 32, 4), wood.darkened(0.2))
	draw_rect(Rect2(p.x, p.y + 20, 32, 4), wood.darkened(0.2))
	draw_rect(Rect2(p.x + 12, p.y + 4, 8, 26), Art.OUTLINE)
	draw_rect(Rect2(p.x + 13, p.y + 5, 6, 24), wood)
	draw_rect(Rect2(p.x + 13, p.y + 5, 6, 3), wood.lightened(0.2))

func label(ci: CanvasItem, font: Font, center: Vector2, text: String, size: int) -> void:
	var wd := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	ci.draw_rect(Rect2(center.x - wd / 2 - 4, center.y - size, wd + 8, size + 5), Color(0, 0, 0, 0.45))
	ci.draw_string(font, Vector2(center.x - wd / 2, center.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color.WHITE)

## Where each prop's art sits: bottom-centre, relative to its tile's top-left.
const PROP_ANCHOR := {"wagon": Vector2(32, 38), "wagon2": Vector2(32, 38), "rug": Vector2(16, 40), "forge": Vector2(16, 32)}
## Props are not labelled on the map (Alex, Dec 17): the prompt line names
## whatever you face. Kept for reference.
const PROP_LABELS := {"pact_stone": ["The Pact Stone", -40], "board": ["Market board", -14], "well": ["The old well", -14],
	"wagon": ["Saffi's caravan", -26], "forge": ["Forge", -22], "rack": ["Tanning rack", -14], "bench": ["Sewing bench", -8]}

func draw_prop(ci: CanvasItem, type: String, p: Vector2, font: Font) -> void:
	if Art.prop(ci, type, p + PROP_ANCHOR.get(type, Vector2(16, 32))):
		return
	var O := Art.OUTLINE
	match type:
		"pact_stone":
			Art.shadow(ci, p + Vector2(16, 30), 16)
			ci.draw_rect(Rect2(p.x + 3, p.y - 20, 26, 50), O)
			ci.draw_rect(Rect2(p.x + 4, p.y - 19, 24, 48), Color(0.55, 0.55, 0.6))
			ci.draw_rect(Rect2(p.x + 4, p.y - 19, 6, 48), Color(0.62, 0.62, 0.67))
			for i in 6:
				var sp := p + Vector2(10 + (i % 2) * 12, -12 + (i / 2) * 13)
				ci.draw_circle(sp, 3.5, Color(0.85, 0.75, 0.4) if i != 5 else Color(0.45, 0.45, 0.5))
		"board":
			ci.draw_rect(Rect2(p.x + 13, p.y + 20, 6, 12), Color(0.4, 0.27, 0.15))
			ci.draw_rect(Rect2(p.x, p.y, 32, 24), O)
			ci.draw_rect(Rect2(p.x + 2, p.y + 2, 28, 20), Color(0.55, 0.37, 0.22))
			ci.draw_rect(Rect2(p.x + 5, p.y + 5, 10, 12), Color(0.95, 0.92, 0.8))
			ci.draw_rect(Rect2(p.x + 17, p.y + 6, 10, 9), Color(0.95, 0.92, 0.8))
		"well":
			Art.shadow(ci, p + Vector2(16, 28), 16)
			ci.draw_circle(p + Vector2(16, 16), 16, O)
			ci.draw_circle(p + Vector2(16, 16), 15, Color(0.5, 0.5, 0.53))
			ci.draw_circle(p + Vector2(16, 16), 9, Color(0.04, 0.04, 0.07))
			ci.draw_line(p + Vector2(4, 8), p + Vector2(28, 24), Color(0.5, 0.35, 0.2), 5)
			ci.draw_line(p + Vector2(28, 8), p + Vector2(4, 24), Color(0.5, 0.35, 0.2), 5)
		"anvil":
			ci.draw_rect(Rect2(p.x + 4, p.y + 10, 24, 9), O)
			ci.draw_rect(Rect2(p.x + 5, p.y + 11, 22, 7), Color(0.3, 0.3, 0.33))
			ci.draw_rect(Rect2(p.x + 11, p.y + 18, 10, 12), Color(0.25, 0.25, 0.28))
		"forge":
			ci.draw_rect(Rect2(p.x - 2, p.y - 6, 36, 38), O)
			ci.draw_rect(Rect2(p.x, p.y - 4, 32, 34), Color(0.5, 0.42, 0.38))
			ci.draw_rect(Rect2(p.x + 6, p.y + 8, 20, 14), Color(0.98, 0.5, 0.15))
			ci.draw_rect(Rect2(p.x + 10, p.y + 12, 12, 6), Color(1.0, 0.85, 0.4))
		"rack":
			ci.draw_rect(Rect2(p.x + 2, p.y, 4, 32), Color(0.4, 0.27, 0.15))
			ci.draw_rect(Rect2(p.x + 26, p.y, 4, 32), Color(0.4, 0.27, 0.15))
			ci.draw_rect(Rect2(p.x + 6, p.y + 4, 20, 20), Color(0.7, 0.5, 0.35))
		"trough":
			ci.draw_rect(Rect2(p.x, p.y + 10, 32, 16), O)
			ci.draw_rect(Rect2(p.x + 1, p.y + 11, 30, 14), Color(0.5, 0.35, 0.2))
			ci.draw_rect(Rect2(p.x + 3, p.y + 13, 26, 6), Color(0.85, 0.75, 0.4))
		"wagon":
			Art.shadow(ci, p + Vector2(32, 34), 36)
			ci.draw_rect(Rect2(p.x - 2, p.y - 18, 68, 42), O)
			ci.draw_rect(Rect2(p.x, p.y - 16, 64, 30), Color(0.9, 0.86, 0.74))
			ci.draw_rect(Rect2(p.x, p.y + 14, 64, 10), Color(0.6, 0.38, 0.22))
			for wx in [12.0, 52.0]:
				ci.draw_circle(p + Vector2(wx, 28), 8, O)
				ci.draw_circle(p + Vector2(wx, 28), 6, Color(0.45, 0.3, 0.18))
		"lamp":
			ci.draw_rect(Rect2(p.x + 14, p.y + 2, 4, 30), O)
			ci.draw_rect(Rect2(p.x + 9, p.y - 4, 14, 12), O)
			ci.draw_rect(Rect2(p.x + 11, p.y - 2, 10, 8), Color(1.0, 0.85, 0.45))
		"barricade", "sign":
			ci.draw_rect(Rect2(p.x + 14, p.y + 10, 4, 22), Color(0.4, 0.27, 0.15))
			ci.draw_rect(Rect2(p.x + 1, p.y + 3, 30, 16), O)
			ci.draw_rect(Rect2(p.x + 2, p.y + 4, 28, 14), Color(0.8, 0.65, 0.4) if type == "sign" else Color(0.85, 0.3, 0.2))
			if type == "barricade":
				for i in 3:
					ci.draw_line(p + Vector2(4 + i * 9, 18), p + Vector2(10 + i * 9, 4), Color(0.95, 0.9, 0.8), 2)
		"counter":
			ci.draw_rect(Rect2(p.x, p.y + 2, 32, 28), O)
			ci.draw_rect(Rect2(p.x, p.y + 4, 32, 24), Color(0.46, 0.31, 0.18))
			ci.draw_rect(Rect2(p.x, p.y + 4, 32, 7), Color(0.6, 0.42, 0.26))
		"register":
			ci.draw_rect(Rect2(p.x + 6, p.y + 16, 20, 12), O)
			ci.draw_rect(Rect2(p.x + 7, p.y + 17, 18, 10), Color(0.8, 0.68, 0.3))
		"shelf":
			ci.draw_rect(Rect2(p.x, p.y - 10, 32, 42), O)
			ci.draw_rect(Rect2(p.x + 2, p.y - 8, 28, 38), Color(0.44, 0.29, 0.17))
			ci.draw_rect(Rect2(p.x + 4, p.y + 8, 24, 3), Color(0.3, 0.2, 0.1))
			ci.draw_rect(Rect2(p.x + 4, p.y + 22, 24, 3), Color(0.3, 0.2, 0.1))
		"bed", "bed_foot":
			ci.draw_rect(Rect2(p.x + 1, p.y - (2 if type == "bed" else 0), 30, 34), O)
			ci.draw_rect(Rect2(p.x + 3, p.y, 26, 32), Color(0.5, 0.3, 0.25))
			if type == "bed":
				ci.draw_rect(Rect2(p.x + 6, p.y + 4, 20, 11), Color(0.96, 0.95, 0.9))
			else:
				ci.draw_rect(Rect2(p.x + 3, p.y, 26, 26), Color(0.65, 0.28, 0.28))
				ci.draw_line(p + Vector2(3, 10), p + Vector2(29, 10), Color(0.8, 0.5, 0.4), 2)
		"bench":
			ci.draw_rect(Rect2(p.x + 1, p.y + 5, 30, 22), O)
			ci.draw_rect(Rect2(p.x + 2, p.y + 6, 28, 20), Color(0.62, 0.46, 0.3))
			ci.draw_rect(Rect2(p.x + 8, p.y + 2, 6, 10), Color(0.9, 0.9, 0.95))
			ci.draw_rect(Rect2(p.x + 18, p.y + 10, 8, 8), Color(0.75, 0.3, 0.3))
		"desk":
			ci.draw_rect(Rect2(p.x + 1, p.y + 7, 30, 20), O)
			ci.draw_rect(Rect2(p.x + 2, p.y + 8, 28, 18), Color(0.5, 0.35, 0.22))
			ci.draw_rect(Rect2(p.x + 10, p.y + 10, 12, 8), Color(0.96, 0.93, 0.85))
		"stove":
			ci.draw_rect(Rect2(p.x, p.y, 32, 30), O)
			ci.draw_rect(Rect2(p.x + 1, p.y + 1, 30, 28), Color(0.42, 0.4, 0.4))
			ci.draw_rect(Rect2(p.x + 6, p.y + 12, 20, 14), Color(0.98, 0.55, 0.2))
			ci.draw_rect(Rect2(p.x + 10, p.y + 16, 12, 6), Color(1.0, 0.85, 0.45))
		"rug":
			ci.draw_rect(Rect2(p.x - 16, p.y, 64, 40), Color(0.6, 0.25, 0.22))
			ci.draw_rect(Rect2(p.x - 12, p.y + 4, 56, 32), Color(0.75, 0.55, 0.3), false, 2)
