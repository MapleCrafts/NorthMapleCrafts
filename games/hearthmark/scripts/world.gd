extends Node2D
## ---------------------------------------------------------------------------
## World: the map of Kettle Crossing and the store interior.
##
## The map is a grid of 32 px tiles. `ground` says what each tile looks like,
## `solid` says whether you can walk on it, and `interact` maps a tile to the
## thing you can use there (a shelf, a door, a sign...).
##
## The outdoor valley is x 0-199 (Dec 17 redesign: a valley ringed by ridges,
## see the plan doc). The store interior sits off to the right of
## the map (x 204-219) and the player is moved there through the front door.
##
## Closed roads at the map edges are where future areas will join on.
## ---------------------------------------------------------------------------

const Art = preload("res://scripts/art.gd")
const Data = preload("res://scripts/data.gd")
const Actors = preload("res://scripts/actors.gd")

enum G { GRASS, PATH, COBBLE, WATER, BRIDGE, YARD, FIELD, FLOOR, WALL, VOID, PEN, QUARRY, CLIFF }

const T := 32
const W := 222
const H := 140
const OUT_W := 200
const INTERIOR := Rect2i(204, 8, 16, 13)    # the store, walls included
const PEN := Rect2(43.6, 25.0, 11.8, 12.0)    # where your animals wander in Whitlock pasture (tiles)

var ground := PackedByteArray()
var solid := PackedByteArray()
var buildings := []   # {rect: Rect2i, wall, roof, door: Vector2i, name}
var trees := []       # Vector2i
var fences := []      # Vector2i
var props := []       # {type, tile}
var interact := {}    # Vector2i -> {type: String, ...}
var zones := []       # {rect: Rect2i, name}
const WILD_COWS := [Vector2(45.5, 27.5), Vector2(49.5, 30.5), Vector2(47.5, 35.5), Vector2(52, 26.5)]  # Cal's herd, until you own the ranch
const TROUGH_TILE := Vector2i(52, 25)

var store_door_in := Vector2i(211, 20)
var shelf_tiles := [Vector2i(206, 17), Vector2i(208, 17), Vector2i(210, 17), Vector2i(213, 17), Vector2i(215, 17), Vector2i(217, 17)]
var bed_tile := Vector2i(217, 10)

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
		{"rect": Rect2i(70, 44, 30, 18), "name": "Crossing Square"},
		{"rect": Rect2i(50, 36, 20, 16), "name": "Lantern Corner"},
		{"rect": Rect2i(74, 18, 44, 26), "name": "Hollyhock Lane"},
		{"rect": Rect2i(96, 4, 40, 14), "name": "Chapel Meadow"},
		{"rect": Rect2i(76, 62, 24, 18), "name": "Mill Green"},
		{"rect": Rect2i(100, 76, 14, 10), "name": "The old mill"},
		{"rect": Rect2i(100, 44, 42, 12), "name": "Main Street"},
		{"rect": QUARRY_RECT.grow(2), "name": "The Old Quarry"},
		{"rect": Rect2i(148, 30, 30, 30), "name": "Smithy Row"},
		{"rect": Rect2i(176, 44, 24, 24), "name": "East Road"},
		{"rect": Rect2i(22, 18, 40, 30), "name": "Whitlock Uplands"},
		{"rect": Rect2i(6, 56, 40, 40), "name": "Ostby Fields"},
		{"rect": Rect2i(50, 82, 40, 10), "name": "Riverside"},
		{"rect": TENTS.grow(3), "name": "Woodsend camp"},
		{"rect": Rect2i(40, 94, 130, 46), "name": "Eastwood"},
		{"rect": INTERIOR, "name": "Your shop"},
	]

	# --- The valley's shape. Everything outside the outline is ridge and cliff.
	var outline := smooth_loop([Vector2(15, 59), Vector2(20, 41), Vector2(31, 21), Vector2(45, 15), Vector2(59, 19), Vector2(70, 31),
		Vector2(78, 25), Vector2(88, 15), Vector2(103, 6), Vector2(123, 5), Vector2(135, 11), Vector2(140, 21), Vector2(151, 19),
		Vector2(160, 30), Vector2(170, 41), Vector2(183, 48), Vector2(200, 50), Vector2(200, 62), Vector2(184, 65), Vector2(169, 70),
		Vector2(156, 78), Vector2(154, 92), Vector2(162, 108), Vector2(155, 124), Vector2(132, 132), Vector2(106, 131), Vector2(85, 122),
		Vector2(75, 110), Vector2(65, 105), Vector2(48, 110), Vector2(28, 110), Vector2(11, 100), Vector2(5, 82), Vector2(10, 70)])
	for y in H:
		for x in OUT_W:
			if not Geometry2D.is_point_in_polygon(Vector2(x + 0.5, y + 0.5), outline):
				set_g(Vector2i(x, y), G.CLIFF)
				set_solid(Vector2i(x, y))

	# --- The Mill River: down from the Frost tarn in the north, round the bend
	# below town, and out west to Reed Lake.
	paint_line([Vector2(144, -3), Vector2(142, 19), Vector2(146, 37), Vector2(144, 56), Vector2(137, 75), Vector2(122, 87),
		Vector2(100, 91), Vector2(80, 90), Vector2(62, 95), Vector2(41, 99), Vector2(19, 105), Vector2(-3, 112)], 2.6, G.WATER, [G.GRASS, G.CLIFF])
	# Mill Green's duck pond and the mill race
	paint_line([Vector2(85, 70), Vector2(91, 70)], 2.2, G.WATER)
	paint_line([Vector2(118, 84), Vector2(112, 82), Vector2(106, 83), Vector2(103, 86)], 0.9, G.WATER)

	# --- Lawns and yards
	paint_line([Vector2(80, 68), Vector2(96, 72)], 7.0, G.YARD, [G.GRASS])          # Mill Green
	paint_line([Vector2(100, 9), Vector2(126, 11)], 4.0, G.YARD, [G.GRASS])         # Chapel Meadow

	# --- Roads. Cobbles in town, packed dirt out to the farms, gravel up the ridge.
	fill(Rect2i(72, 46, 26, 14), G.COBBLE)                                             # Crossing Square
	paint_line([Vector2(98, 53), Vector2(150, 53)], 1.3, G.COBBLE)                      # Main Street to the stone bridge
	paint_line([Vector2(148, 53), Vector2(170, 53), Vector2(186, 55), Vector2(199, 56)], 1.2, G.PATH)   # the East Road
	paint_line([Vector2(72, 55), Vector2(56, 58), Vector2(42, 60), Vector2(28, 61), Vector2(17, 62), Vector2(7, 78), Vector2(0, 81)], 1.0, G.PATH)  # Orchard Road, on to the Greywood
	paint_line([Vector2(44, 39), Vector2(44, 50), Vector2(43, 60)], 0.8, G.PATH)       # ranch lane
	paint_line([Vector2(57, 33), Vector2(60, 24), Vector2(63, 17), Vector2(66, 4), Vector2(67, -2)], 1.0, G.PATH, [G.GRASS, G.CLIFF])  # the Ridge Road to Frostcap
	paint_line([Vector2(56, 34), Vector2(44, 40)], 0.8, G.PATH)
	paint_line([Vector2(80, 46), Vector2(78, 37), Vector2(84, 31), Vector2(96, 28), Vector2(108, 31), Vector2(112, 40), Vector2(106, 47), Vector2(98, 50)], 0.9, G.PATH)  # Hollyhock Lane
	paint_line([Vector2(66, 48), Vector2(72, 49)], 0.9, G.PATH)                       # Lantern to the square
	paint_line([Vector2(85, 60), Vector2(88, 64), Vector2(86, 76), Vector2(80, 86)], 0.8, G.PATH)   # down past Mill Green to Riverside
	paint_line([Vector2(92, 72), Vector2(104, 80)], 0.7, G.PATH)                      # to the old mill
	paint_line([Vector2(160, 54), Vector2(162, 58)], 0.8, G.PATH)                     # spur to the quarry
	paint_line([Vector2(76, 96), Vector2(92, 104), Vector2(106, 108), Vector2(116, 120), Vector2(118, 140)], 0.9, G.PATH, [G.GRASS, G.CLIFF])  # Eastwood track to the coast road
	fill(QUARRY_RECT, G.QUARRY)
	# the stone bridge (the only crossing on foot) and the ferry jetties
	for y in range(52, 55):
		for x in range(136, 152):
			if get_g(Vector2i(x, y)) == G.WATER:
				set_g(Vector2i(x, y), G.BRIDGE)
	# passes out of the valley are open ground through the cliffs
	for y in H:
		for x in OUT_W:
			var t := Vector2i(x, y)
			if get_g(t) == G.WATER or get_g(t) == G.CLIFF:
				set_solid(t)
			elif get_g(t) == G.PATH:
				set_solid(t, false)

	# --- Each trade's workplace sits on its own property. You can only use a
	# workplace once you own that property (your own trade, or a buy-out).
	add_prop("forge", Vector2i(155, 49), true, {"type": "station", "station": "forge"})
	add_prop("anvil", Vector2i(157, 49), true, {"type": "station", "station": "forge"})
	add_prop("bench", Vector2i(117, 50), true, {"type": "station", "station": "bench"})
	add_prop("stove", Vector2i(68, 46), true, {"type": "station", "station": "stove"})
	add_prop("stove", Vector2i(69, 46), true, {"type": "station", "station": "stove"})

	add_prop("sign", Vector2i(100, 38), true, {"type": "sign", "text": "Town plots. Empty for now: this is where new town buildings will go (town building comes in a later build)."})

	# --- Buildings
	add_building(Rect2i(30, 32, 10, 8), Color(0.62, 0.26, 0.2), Color(0.38, 0.32, 0.3), Vector2i(35, 39), "Whitlock Barn")
	add_building(Rect2i(14, 64, 7, 7), Color(0.74, 0.64, 0.48), Color(0.42, 0.36, 0.26), Vector2i(17, 70), "Ostby House")
	add_building(Rect2i(150, 40, 8, 7), Color(0.45, 0.44, 0.46), Color(0.28, 0.28, 0.32), Vector2i(153, 46), "Strand Smithy")
	add_building(Rect2i(108, 44, 8, 7), Color(0.74, 0.58, 0.62), Color(0.48, 0.26, 0.42), Vector2i(111, 50), "Varga Tailoring")
	add_building(Rect2i(56, 39, 11, 8), Color(0.68, 0.52, 0.32), Color(0.52, 0.3, 0.16), Vector2i(61, 46), "The Lantern")
	add_building(Rect2i(80, 22, 7, 6), Color(0.78, 0.74, 0.66), Color(0.3, 0.36, 0.48), Vector2i(83, 27), "Schoolhouse")
	add_building(Rect2i(100, 23, 7, 6), Color(0.7, 0.64, 0.52), Color(0.42, 0.32, 0.26), Vector2i(103, 28), "Reeve's House")
	for b in buildings:   # a short path from every door to the nearest road
		var d: Vector2i = b["door"] + Vector2i(0, 1)
		for i in 8:
			if get_g(d) in [G.PATH, G.COBBLE]:
				break
			set_g(d, G.PATH)
			set_solid(d, false)
			d.y += 1

	# --- Whitlock pasture
	for x in range(42, 57):
		add_fence(Vector2i(x, 24))
		add_fence(Vector2i(x, 38))
	for y in range(25, 38):
		add_fence(Vector2i(42, y))
		add_fence(Vector2i(56, y))
	fill(Rect2i(43, 25, 13, 13), G.PEN)
	for x in [44, 45]:   # gate onto the ranch lane
		solid[idx(Vector2i(x, 38))] = 0
		fences.erase(Vector2i(x, 38))
	add_prop("trough", TROUGH_TILE, true, {"type": "trough"})
	add_prop("trough", TROUGH_TILE + Vector2i(1, 0), true, {"type": "trough"})
	add_prop("rack", Vector2i(48, 36), true, {"type": "station", "station": "rack"})

	# --- Ostby fields (Maren's crops), away from town on the Orchard Road
	fill(Rect2i(24, 64, 14, 12), G.FIELD)
	for x in range(23, 39):
		add_fence(Vector2i(x, 63))
		add_fence(Vector2i(x, 76))
	for y in range(64, 76):
		if y != 70:   # gate from the Ostby house path
			add_fence(Vector2i(23, y))
		add_fence(Vector2i(38, y))
	paint_line([Vector2(18, 71), Vector2(23, 70)], 0.6, G.PATH)

	# --- Town props
	add_prop("pact_stone", Vector2i(85, 52), true, {"type": "pact_stone"})
	add_prop("board", Vector2i(76, 47), true, {"type": "board"})
	add_prop("well", Vector2i(166, 48), true, {"type": "old_well"})
	add_prop("wagon", Vector2i(182, 51), true, {})
	add_prop("wagon2", Vector2i(183, 51), true, {})
	for l in [Vector2i(73, 47), Vector2i(96, 47), Vector2i(73, 58), Vector2i(96, 58), Vector2i(110, 51), Vector2i(128, 51), Vector2i(134, 55), Vector2i(156, 52)]:
		add_prop("lamp", l, true, {})
	add_prop("sign", Vector2i(102, 82), true, {"type": "sign", "text": "The old mill. Burned out long ago; Mill Green is named after it. The river still runs past its race. One day the wheel could turn again."})
	add_prop("sign", Vector2i(74, 87), true, {"type": "sign", "text": "Ferry landing. Wren takes you across to the Eastwood (the ferry comes in a later build)."})
	add_prop("sign", Vector2i(160, 57), true, {"type": "sign", "text": "The Old Quarry. Iron ore and coal, free to anyone with a pickaxe. New rocks surface every night."})
	# the ruin of the old mill: broken walls round its floor
	fill(Rect2i(103, 78, 6, 4), G.QUARRY)
	for x in range(102, 110):
		if x != 105:
			add_fence(Vector2i(x, 77))
	for y in range(78, 82):
		add_fence(Vector2i(102, y))
	# closed roads at the passes, where the region's other areas will join on
	add_prop("barricade", Vector2i(66, 2), true, {"type": "sign", "text": "The Ridge Road, up to Frostcap. Snowed shut for now (future area)."})
	add_prop("barricade", Vector2i(1, 81), true, {"type": "sign", "text": "The Orchard Road runs on into the Greywood, the hunting forest. Closed for now (future area)."})
	add_prop("barricade", Vector2i(118, 138), true, {"type": "sign", "text": "The coast road, down to Saltmere and the sea. Washed out for now (future area)."})
	add_prop("barricade", Vector2i(198, 56), true, {"type": "sign", "text": "The East Road: the rail halt, the airfield, Mirror Lake and the Silverrun. Closed for now (future area)."})

	# --- Trees: a wooded rim along the ridges, the Eastwood, and copses here and there
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for y in H:
		for x in OUT_W:
			var t := Vector2i(x, y)
			if get_g(t) != G.GRASS or is_solid(t):
				continue
			var near_cliff := false
			for d in [Vector2i(2, 0), Vector2i(-2, 0), Vector2i(0, 2), Vector2i(0, -2), Vector2i(1, 1), Vector2i(-1, -1)]:
				if get_g(t + d) == G.CLIFF:
					near_cliff = true
			if near_cliff and rng.randf() < 0.55:
				add_tree(t)
	scatter(Rect2i(40, 96, 120, 40), 0.3, rng)      # the Eastwood, across the river
	scatter(Rect2i(120, 60, 22, 22), 0.12, rng)     # riverbank copse
	scatter(Rect2i(8, 78, 30, 20), 0.18, rng)       # orchard and hedges past the fields
	scatter(Rect2i(126, 14, 16, 26), 0.14, rng)     # north woods by the river
	scatter(Rect2i(160, 60, 22, 8), 0.15, rng)
	# keep clearings: the tent village, the meadow, the green
	for t in trees.duplicate():
		if TENTS.has_point(t) or Rect2i(98, 6, 30, 8).has_point(t) or Rect2i(78, 62, 20, 14).has_point(t):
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
	for x in range(206, 210):
		add_shop_prop("counter", Vector2i(x, 14), true, {})
	for i in shelf_tiles.size():
		add_shop_prop("shelf", shelf_tiles[i], true, {"type": "shelf", "index": i})
	add_prop("bed", bed_tile, true, {"type": "bed"})
	add_prop("bed_foot", bed_tile + Vector2i(0, 1), true, {"type": "bed"})
	add_shop_prop("desk", Vector2i(209, 9), true, {"type": "note"})
	add_shop_prop("rug", Vector2i(211, 12), false, {})
	add_shop_prop("register", Vector2i(207, 13), false, {})

const QUARRY_RECT := Rect2i(158, 58, 13, 8)
const TENTS := Rect2i(98, 104, 16, 10)   # clearing for the co-op tent village

## A closed outline through the points, smoothed into curves (tile units).
func smooth_loop(pts: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	var n := pts.size()
	for i in n:
		var p0: Vector2 = pts[(i - 1 + n) % n]
		var p1: Vector2 = pts[i]
		var p2: Vector2 = pts[(i + 1) % n]
		var p3: Vector2 = pts[(i + 2) % n]
		for k in 8:
			out.append(catmull(p0, p1, p2, p3, k / 8.0))
	return out

static func catmull(p0: Vector2, p1: Vector2, p2: Vector2, p3: Vector2, t: float) -> Vector2:
	return 0.5 * ((2.0 * p1) + (p2 - p0) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t * t + (3.0 * p1 - p0 - 3.0 * p2 + p3) * t * t * t)

## Paints ground `g` along a smooth line through the points, `r` tiles either
## side of it. Only paints over the kinds of ground in `over`.
func paint_line(pts: Array, r: float, g: int, over := [G.GRASS]) -> void:
	var line := PackedVector2Array()
	var ext: Array = [pts[0]] + pts + [pts[-1]]
	for i in range(1, ext.size() - 2):
		for k in 6:
			line.append(catmull(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], k / 6.0))
	line.append(pts[-1])
	for i in line.size() - 1:
		var a := line[i]
		var b := line[i + 1]
		for y in range(int(minf(a.y, b.y) - r - 1), int(maxf(a.y, b.y) + r + 2)):
			for x in range(int(minf(a.x, b.x) - r - 1), int(maxf(a.x, b.x) + r + 2)):
				var t := Vector2i(x, y)
				if not in_bounds(t) or x >= OUT_W or not get_g(t) in over:
					continue
				var c := Vector2(x + 0.5, y + 0.5)
				if c.distance_to(Geometry2D.get_closest_point_to_segment(c, a, b)) <= r:
					set_g(t, g)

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
	if g == G.CLIFF:
		draw_cliff(x, y, p)
		return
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

## The ridges round the valley: dark rock, with a lit lip and a shadowed face
## where the cliff drops down to the valley floor.
func draw_cliff(x: int, y: int, p: Vector2) -> void:
	var qt: Texture2D = Art.tex("tile_quarry")
	var h := hash2(x, y)
	var shade := 0.5 + (h % 5) * 0.02
	if qt:
		var mw := maxi(1, qt.get_width() / 16)
		var mh := maxi(1, qt.get_height() / 16)
		draw_texture_rect_region(qt, Rect2(p, Vector2(T, T)), Rect2(posmod(x, mw) * 16, posmod(y, mh) * 16, 16, 16), Color(shade, shade * 0.95, shade * 0.9))
	else:
		draw_rect(Rect2(p, Vector2(T, T)), Color(0.32, 0.3, 0.28))
	if h % 6 == 0:
		draw_circle(p + Vector2(8 + h % 16, 10 + (h / 7) % 14), 5 + h % 3, Color(0.42, 0.39, 0.36))
		draw_circle(p + Vector2(7 + h % 16, 8 + (h / 7) % 14), 3, Color(0.52, 0.49, 0.45))
	var below := get_g(Vector2i(x, y + 1))
	if below != G.CLIFF and below != G.VOID and below != G.WATER:
		draw_rect(Rect2(p.x, p.y + 14, T, 18), Color(0.22, 0.19, 0.17, 0.85))
		draw_rect(Rect2(p.x, p.y + 12, T, 3), Color(0.6, 0.56, 0.5))
	var above := get_g(Vector2i(x, y - 1))
	if above != G.CLIFF and above != G.VOID and above != G.WATER:
		draw_rect(Rect2(p.x, p.y, T, 4), Color(0.55, 0.52, 0.47))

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
