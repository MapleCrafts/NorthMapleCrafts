extends Node2D
## The map of Kettle Crossing: ground, solid tiles, buildings and props.
## Placeholder art is drawn in code. Tiles are 32 px.

enum G { GRASS, PATH, COBBLE, WATER, BRIDGE, YARD, FIELD, FLOOR, WALL, VOID, DARK }

const T := 32
const W := 132
const H := 80
const OUT_W := 110          # the outdoor map is x 0..109
const INTERIOR := Rect2i(114, 8, 16, 13)  # store interior incl. walls

var ground := PackedByteArray()
var solid := PackedByteArray()
var buildings := []   # {rect: Rect2i, wall: Color, roof: Color, door: Vector2i, name: String}
var trees := []       # Vector2i
var fences := []      # Vector2i
var props := []       # {type: String, tile: Vector2i}
var interact := {}    # Vector2i -> {type, ...}
var zones := []       # {rect: Rect2i, name}
var cows := []        # Vector2

var store_door_out := Vector2i(45, 26)
var store_door_in := Vector2i(121, 20)
var shelf_tiles := [Vector2i(117, 17), Vector2i(120, 17), Vector2i(124, 17), Vector2i(127, 17)]
var bed_tile := Vector2i(127, 10)

func idx(t: Vector2i) -> int:
	return t.y * W + t.x

func in_bounds(t: Vector2i) -> bool:
	return t.x >= 0 and t.y >= 0 and t.x < W and t.y < H

func get_g(t: Vector2i) -> int:
	if not in_bounds(t):
		return G.VOID
	return ground[idx(t)]

func set_g(t: Vector2i, g: int) -> void:
	if in_bounds(t):
		ground[idx(t)] = g

func is_solid(t: Vector2i) -> bool:
	if not in_bounds(t):
		return true
	return solid[idx(t)] == 1

func set_solid(t: Vector2i, s: bool = true) -> void:
	if in_bounds(t):
		solid[idx(t)] = 1 if s else 0

func fill(r: Rect2i, g: int) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			set_g(Vector2i(x, y), g)

func is_tillable(t: Vector2i) -> bool:
	return get_g(t) == G.YARD and not is_solid(t)

func zone_name(t: Vector2i) -> String:
	for z in zones:
		if z.rect.has_point(t):
			return z.name
	return "Kettle Crossing"

func _ready() -> void:
	build()

func build() -> void:
	ground.resize(W * H)
	solid.resize(W * H)
	ground.fill(G.GRASS)
	solid.fill(0)
	# Interior area is void outside the room
	fill(Rect2i(OUT_W, 0, W - OUT_W, H), G.VOID)
	for y in H:
		for x in range(OUT_W, W):
			set_solid(Vector2i(x, y))

	# Zones (named areas, shown on screen when you enter them)
	zones = [
		{"rect": Rect2i(33, 4, 25, 23), "name": "Your store and yard"},
		{"rect": Rect2i(36, 28, 28, 16), "name": "Crossing Square"},
		{"rect": Rect2i(2, 6, 30, 28), "name": "Whitlock Ranch"},
		{"rect": Rect2i(2, 36, 30, 20), "name": "Ostby Fields"},
		{"rect": Rect2i(66, 18, 26, 16), "name": "Smithy Row"},
		{"rect": Rect2i(60, 44, 20, 12), "name": "The Lantern"},
		{"rect": Rect2i(88, 30, 22, 12), "name": "Caravan Camp"},
		{"rect": Rect2i(30, 56, 80, 4), "name": "The Mill River"},
		{"rect": Rect2i(30, 59, 80, 21), "name": "Eastwood"},
		{"rect": INTERIOR, "name": "Hearthmark General Store"},
	]

	# Map border: trees all round, with closed roads at the exits
	for x in OUT_W:
		for y in [0, H - 1]:
			add_tree(Vector2i(x, y))
	for y in H:
		for x in [0, OUT_W - 1]:
			add_tree(Vector2i(x, y))

	# Roads
	fill(Rect2i(53, 17, 2, 12), G.PATH)          # yard gate to square
	fill(Rect2i(44, 26, 3, 3), G.PATH)           # store door to square
	fill(Rect2i(36, 29, 28, 14), G.COBBLE)       # Crossing Square
	fill(Rect2i(3, 34, 33, 3), G.PATH)           # west road
	fill(Rect2i(64, 34, 45, 3), G.PATH)          # east road
	fill(Rect2i(59, 1, 3, 28), G.PATH)           # north road
	fill(Rect2i(59, 43, 3, 36), G.PATH)          # south road
	fill(Rect2i(20, 25, 2, 9), G.PATH)           # ranch lane
	fill(Rect2i(14, 37, 2, 5), G.PATH)           # fields lane
	fill(Rect2i(66, 29, 24, 2), G.PATH)          # smithy row street
	fill(Rect2i(66, 31, 2, 3), G.PATH)
	fill(Rect2i(62, 53, 14, 2), G.PATH)          # tavern front
	fill(Rect2i(90, 31, 16, 3), G.PATH)          # caravan camp

	# River with a bridge
	fill(Rect2i(30, 56, 80, 3), G.WATER)
	fill(Rect2i(59, 56, 3, 3), G.BRIDGE)
	for y in range(56, 59):
		for x in range(30, OUT_W):
			if get_g(Vector2i(x, y)) == G.WATER:
				set_solid(Vector2i(x, y))

	# Your yard (tillable) with fence and a gate
	fill(Rect2i(34, 5, 23, 12), G.YARD)
	for x in range(33, 58):
		add_fence(Vector2i(x, 4))
		if x != 53 and x != 54:
			add_fence(Vector2i(x, 17))
	for y in range(5, 17):
		add_fence(Vector2i(33, y))
		add_fence(Vector2i(57, y))

	# Buildings
	add_building(Rect2i(41, 18, 9, 9), Color(0.62, 0.45, 0.3), Color(0.55, 0.2, 0.15), store_door_out, "Hearthmark General Store")
	add_building(Rect2i(7, 11, 10, 8), Color(0.6, 0.25, 0.2), Color(0.35, 0.3, 0.3), Vector2i(12, 18), "Whitlock barn")
	add_building(Rect2i(5, 40, 7, 7), Color(0.7, 0.6, 0.45), Color(0.4, 0.35, 0.25), Vector2i(8, 46), "Ostby farmhouse")
	add_building(Rect2i(70, 22, 8, 7), Color(0.4, 0.4, 0.42), Color(0.25, 0.25, 0.28), Vector2i(73, 28), "Strand Smithy")
	add_building(Rect2i(80, 22, 8, 7), Color(0.7, 0.55, 0.6), Color(0.45, 0.25, 0.4), Vector2i(83, 28), "Varga Tailoring")
	add_building(Rect2i(64, 45, 11, 8), Color(0.65, 0.5, 0.3), Color(0.5, 0.3, 0.15), Vector2i(69, 52), "The Lantern")
	add_building(Rect2i(24, 27, 7, 6), Color(0.75, 0.72, 0.65), Color(0.3, 0.35, 0.45), Vector2i(27, 32), "Schoolhouse")
	add_building(Rect2i(66, 8, 7, 6), Color(0.68, 0.62, 0.5), Color(0.4, 0.3, 0.25), Vector2i(69, 13), "Reeve's house")

	# Ranch pasture with cows
	for x in range(18, 31):
		add_fence(Vector2i(x, 8))
		add_fence(Vector2i(x, 24))
	for y in range(9, 24):
		add_fence(Vector2i(18, y))
		add_fence(Vector2i(30, y))
	cows = [Vector2(21.5, 12.5), Vector2(25.5, 15.5), Vector2(23.5, 20.5), Vector2(28, 11.5), Vector2(27.5, 19)]
	for c in cows:
		set_solid(Vector2i(int(c.x), int(c.y)))

	# Ostby fields (Maren's crops, decorative)
	fill(Rect2i(16, 41, 14, 12), G.FIELD)
	for x in range(15, 31):
		add_fence(Vector2i(x, 40))
		add_fence(Vector2i(x, 53))
	for y in range(41, 53):
		add_fence(Vector2i(15, y))
		add_fence(Vector2i(30, y))

	# Square props
	add_prop("pact_stone", Vector2i(50, 36), true, {"type": "pact_stone"})
	add_prop("board", Vector2i(42, 30), true, {"type": "board"})
	add_prop("well", Vector2i(59, 21), true, {"type": "old_well"})
	add_prop("anvil", Vector2i(76, 31), true, {})
	add_prop("wagon", Vector2i(100, 31), true, {})
	add_prop("wagon2", Vector2i(101, 31), true, {})
	add_prop("barricade", Vector2i(60, 0), true, {"type": "sign", "text": "Highland Trail. The road north is closed for now (future update)."})
	add_prop("barricade", Vector2i(OUT_W - 1, 35), true, {"type": "sign", "text": "Dustreach Caravan Road. Closed until the passes clear (future update)."})
	add_prop("barricade", Vector2i(60, H - 1), true, {"type": "sign", "text": "Lakeshore. A washed-out road (future update)."})
	add_prop("barricade", Vector2i(0, 35), true, {"type": "sign", "text": "The Gilt Road, west to the city (future update)."})
	add_prop("sign", Vector2i(58, 59), true, {"type": "sign", "text": "Eastwood. Foraging and the old quarry are coming in a later build."})

	# Trees: groves around the edges and the Eastwood forest
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	scatter(Rect2i(1, 1, 30, 5), 0.25, rng)
	scatter(Rect2i(74, 1, 35, 17), 0.18, rng)
	scatter(Rect2i(90, 42, 19, 13), 0.2, rng)
	scatter(Rect2i(30, 59, 79, 20), 0.32, rng)
	scatter(Rect2i(1, 55, 28, 24), 0.22, rng)
	scatter(Rect2i(32, 44, 26, 11), 0.08, rng)

	# Store interior
	fill(INTERIOR, G.WALL)
	fill(Rect2i(INTERIOR.position.x + 1, INTERIOR.position.y + 1, INTERIOR.size.x - 2, INTERIOR.size.y - 2), G.FLOOR)
	for y in range(INTERIOR.position.y, INTERIOR.end.y):
		for x in range(INTERIOR.position.x, INTERIOR.end.x):
			var t := Vector2i(x, y)
			set_solid(t, get_g(t) == G.WALL)
	set_g(store_door_in, G.FLOOR)
	set_solid(store_door_in, false)
	set_g(store_door_out, G.PATH)
	set_solid(store_door_out, false)
	for x in range(116, 120):
		add_prop("counter", Vector2i(x, 14), true, {})
	for i in shelf_tiles.size():
		add_prop("shelf", shelf_tiles[i], true, {"type": "shelf", "index": i})
	add_prop("bed", bed_tile, true, {"type": "bed"})
	add_prop("bed_foot", bed_tile + Vector2i(0, 1), true, {"type": "bed"})
	add_prop("bench", Vector2i(115, 10), true, {"type": "bench"})
	add_prop("desk", Vector2i(119, 9), true, {"type": "note"})
	add_prop("hearth", Vector2i(123, 9), true, {"type": "hearth"})
	add_prop("hearth", Vector2i(124, 9), true, {"type": "hearth"})
	add_prop("register", Vector2i(117, 13), false, {})

func add_tree(t: Vector2i) -> void:
	trees.append(t)
	set_solid(t)

func add_fence(t: Vector2i) -> void:
	fences.append(t)
	set_solid(t)

func add_prop(type: String, t: Vector2i, is_solid_prop: bool, data: Dictionary) -> void:
	props.append({"type": type, "tile": t})
	if is_solid_prop:
		set_solid(t)
	if not data.is_empty():
		interact[t] = data

func add_building(r: Rect2i, wall: Color, roof: Color, door: Vector2i, bname: String) -> void:
	buildings.append({"rect": r, "wall": wall, "roof": roof, "door": door, "name": bname})
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			set_solid(Vector2i(x, y))
	if door != store_door_out:
		interact[door] = {"type": "door", "name": bname}

func scatter(r: Rect2i, density: float, rng: RandomNumberGenerator) -> void:
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			var t := Vector2i(x, y)
			if rng.randf() > density:
				continue
			var ok := true
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var n := t + Vector2i(dx, dy)
					if get_g(n) != G.GRASS or (is_solid(n) and not trees.has(n)):
						ok = false
			if ok and not is_solid(t):
				add_tree(t)

# ---------------------------------------------------------------- drawing

func gcolor(g: int, x: int, y: int) -> Color:
	var v := 0.03 if (x * 7 + y * 13) % 5 == 0 else 0.0
	match g:
		G.GRASS: return Color(0.42 + v, 0.6 + v, 0.3)
		G.PATH: return Color(0.72 + v, 0.6 + v, 0.42)
		G.COBBLE: return Color(0.63 + v, 0.6 + v, 0.55 + v) if (x + y) % 2 == 0 else Color(0.6, 0.57, 0.52)
		G.WATER: return Color(0.25, 0.48 + v, 0.68)
		G.BRIDGE: return Color(0.55, 0.38, 0.22) if y % 2 == 0 else Color(0.5, 0.34, 0.2)
		G.YARD: return Color(0.46 + v, 0.58 + v, 0.32)
		G.FIELD: return Color(0.5, 0.36, 0.22) if x % 2 == 0 else Color(0.62, 0.7, 0.3)
		G.FLOOR: return Color(0.62, 0.45, 0.3) if y % 2 == 0 else Color(0.58, 0.42, 0.28)
		G.WALL: return Color(0.35, 0.25, 0.18)
		G.DARK: return Color(0.25, 0.42, 0.22)
	return Color(0.05, 0.05, 0.07)

func label(font: Font, center: Vector2, text: String, size: int) -> void:
	var wd := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	draw_string(font, Vector2(center.x - wd / 2, center.y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color.WHITE)

func _draw() -> void:
	for y in H:
		for x in W:
			var g: int = ground[y * W + x]
			draw_rect(Rect2(x * T, y * T, T, T), gcolor(g, x, y))
	var font := ThemeDB.fallback_font
	for f in fences:
		var p := Vector2(f) * T
		draw_rect(Rect2(p.x + 4, p.y + 10, 24, 5), Color(0.5, 0.35, 0.2))
		draw_rect(Rect2(p.x + 4, p.y + 20, 24, 5), Color(0.5, 0.35, 0.2))
		draw_rect(Rect2(p.x + 13, p.y + 4, 6, 26), Color(0.42, 0.28, 0.16))
	for b in buildings:
		var r: Rect2i = b.rect
		var px := Rect2(Vector2(r.position) * T, Vector2(r.size) * T)
		var roof_h := px.size.y * 0.55
		draw_rect(Rect2(px.position + Vector2(6, 8), px.size), Color(0, 0, 0, 0.18))
		draw_rect(px, b.wall)
		draw_rect(Rect2(px.position, Vector2(px.size.x, roof_h)), b.roof)
		for i in range(1, 6):
			var yy := px.position.y + roof_h * i / 6.0
			draw_line(Vector2(px.position.x, yy), Vector2(px.end.x, yy), b.roof.darkened(0.2), 2)
		var d: Vector2 = Vector2(b.door) * T
		draw_rect(Rect2(d.x + 4, d.y, 24, 32), Color(0.3, 0.18, 0.1))
		# windows
		var wy := px.position.y + roof_h + 14
		if wy + 20 < d.y:
			draw_rect(Rect2(px.position.x + 18, wy, 22, 18), Color(0.95, 0.85, 0.5))
			draw_rect(Rect2(px.end.x - 40, wy, 22, 18), Color(0.95, 0.85, 0.5))
		var label: String = b.name
		draw_string(font, Vector2(px.position.x, px.position.y + roof_h - 10), label, HORIZONTAL_ALIGNMENT_CENTER, px.size.x, 15, Color(1, 1, 1, 0.9))
	var dm := Vector2(store_door_in) * T
	draw_rect(Rect2(dm.x + 2, dm.y + 4, 28, 24), Color(0.55, 0.25, 0.2))
	draw_string(font, dm + Vector2(-8, 44), "Exit", HORIZONTAL_ALIGNMENT_CENTER, 48, 13, Color.WHITE)
	for p in props:
		draw_prop(p.type, Vector2(p.tile) * T, font)
	for c in cows:
		draw_cow(c * T)
	for t in trees:
		var p := Vector2(t) * T
		draw_rect(Rect2(p.x + 12, p.y + 14, 8, 18), Color(0.4, 0.27, 0.15))
		draw_circle(p + Vector2(16, 8), 17, Color(0.2, 0.42, 0.2))
		draw_circle(p + Vector2(11, 4), 9, Color(0.27, 0.5, 0.25))

func draw_cow(p: Vector2) -> void:
	draw_rect(Rect2(p.x - 16, p.y - 9, 32, 18), Color(0.95, 0.93, 0.9))
	draw_rect(Rect2(p.x - 6, p.y - 9, 10, 8), Color(0.2, 0.15, 0.12))
	draw_rect(Rect2(p.x + 14, p.y - 12, 10, 10), Color(0.9, 0.85, 0.8))
	draw_rect(Rect2(p.x - 14, p.y + 9, 4, 6), Color(0.3, 0.25, 0.2))
	draw_rect(Rect2(p.x + 8, p.y + 9, 4, 6), Color(0.3, 0.25, 0.2))

func draw_prop(type: String, p: Vector2, font: Font) -> void:
	match type:
		"pact_stone":
			draw_rect(Rect2(p.x + 4, p.y - 18, 24, 48), Color(0.5, 0.5, 0.55))
			draw_rect(Rect2(p.x + 8, p.y - 14, 16, 4), Color(0.85, 0.75, 0.4))
			label(font, p + Vector2(16, -24), "The Pact Stone", 13)
		"board":
			draw_rect(Rect2(p.x + 2, p.y + 2, 28, 22), Color(0.5, 0.33, 0.2))
			draw_rect(Rect2(p.x + 5, p.y + 5, 22, 16), Color(0.95, 0.92, 0.8))
			draw_rect(Rect2(p.x + 14, p.y + 24, 4, 8), Color(0.4, 0.27, 0.15))
			label(font, p + Vector2(16, -4), "Market board", 13)
		"well":
			draw_circle(p + Vector2(16, 16), 15, Color(0.45, 0.45, 0.48))
			draw_circle(p + Vector2(16, 16), 9, Color(0.05, 0.05, 0.08))
			draw_line(p + Vector2(6, 6), p + Vector2(26, 26), Color(0.5, 0.35, 0.2), 4)
			draw_line(p + Vector2(26, 6), p + Vector2(6, 26), Color(0.5, 0.35, 0.2), 4)
		"anvil":
			draw_rect(Rect2(p.x + 6, p.y + 10, 20, 8), Color(0.2, 0.2, 0.22))
			draw_rect(Rect2(p.x + 12, p.y + 18, 8, 10), Color(0.25, 0.25, 0.27))
		"wagon":
			draw_rect(Rect2(p.x, p.y - 8, 64, 34), Color(0.85, 0.82, 0.7))
			draw_rect(Rect2(p.x, p.y + 20, 64, 8), Color(0.55, 0.35, 0.2))
			draw_circle(p + Vector2(12, 30), 7, Color(0.3, 0.2, 0.12))
			draw_circle(p + Vector2(52, 30), 7, Color(0.3, 0.2, 0.12))
			label(font, p + Vector2(32, -14), "Saffi's caravan", 13)
		"barricade", "sign":
			draw_rect(Rect2(p.x + 14, p.y + 10, 4, 22), Color(0.4, 0.27, 0.15))
			draw_rect(Rect2(p.x + 2, p.y + 4, 28, 14), Color(0.8, 0.65, 0.4) if type == "sign" else Color(0.85, 0.3, 0.2))
		"counter":
			draw_rect(Rect2(p.x, p.y + 4, 32, 24), Color(0.45, 0.3, 0.18))
			draw_rect(Rect2(p.x, p.y + 4, 32, 6), Color(0.55, 0.38, 0.24))
		"register":
			draw_rect(Rect2(p.x + 8, p.y + 18, 16, 10), Color(0.75, 0.65, 0.3))
		"shelf":
			draw_rect(Rect2(p.x + 1, p.y - 6, 30, 36), Color(0.42, 0.28, 0.16))
			draw_rect(Rect2(p.x + 4, p.y + 8, 24, 3), Color(0.3, 0.2, 0.1))
		"bed", "bed_foot":
			draw_rect(Rect2(p.x + 2, p.y, 28, 32), Color(0.5, 0.3, 0.25))
			if type == "bed":
				draw_rect(Rect2(p.x + 6, p.y + 4, 20, 10), Color(0.95, 0.95, 0.9))
			else:
				draw_rect(Rect2(p.x + 2, p.y, 28, 26), Color(0.6, 0.3, 0.3))
		"bench":
			draw_rect(Rect2(p.x + 2, p.y + 6, 28, 20), Color(0.6, 0.45, 0.3))
			draw_rect(Rect2(p.x + 8, p.y + 2, 6, 10), Color(0.9, 0.9, 0.95))
			draw_string(font, p + Vector2(-8, -4), "Sewing bench", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
		"desk":
			draw_rect(Rect2(p.x + 2, p.y + 8, 28, 18), Color(0.5, 0.35, 0.22))
			draw_rect(Rect2(p.x + 10, p.y + 10, 12, 8), Color(0.95, 0.93, 0.85))
		"hearth":
			draw_rect(Rect2(p.x, p.y, 32, 30), Color(0.45, 0.42, 0.4))
			draw_rect(Rect2(p.x + 6, p.y + 12, 20, 16), Color(0.95, 0.55, 0.2))
