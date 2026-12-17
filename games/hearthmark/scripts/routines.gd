extends RefCounted
## ---------------------------------------------------------------------------
## Routines: where each villager wants to be at each time of day, and how they
## walk there. main.gd calls Routines.update() every frame with the villager
## nodes; this file decides goals, finds paths and moves the people.
##
## Every villager follows a simple day:
##   6 AM  - at home (their spot in Data.NPCS)
##   8 AM  - out for the day: trade villagers work at their spot, everyone else
##           goes to a "day place" that changes with the day of the week
##   12 PM - lunch at the Lantern (except Hob and Sela, who run it)
##   1 PM  - back to the day place
##   6 PM  - evening: the square or the Lantern, different each night
##   9 PM  - home again
## Once they arrive they potter about a few tiles around the spot.
## Edit DAY_PLACES or EVENING to change where people go.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")

const T := 32
const WALK := 52.0          # pixels per second, a bit slower than the player
const WANDER := 2           # how far (tiles) they potter around a spot

## Named places villagers visit. Each is a list of tiles; people spread over them.
const PLACES := {
	"square": [Vector2i(81, 49), Vector2i(88, 49), Vector2i(83, 56), Vector2i(91, 55), Vector2i(79, 52), Vector2i(93, 48)],
	"board": [Vector2i(76, 49), Vector2i(78, 49)],
	"lantern": [Vector2i(58, 49), Vector2i(62, 49), Vector2i(65, 49), Vector2i(55, 48)],
	"river": [Vector2i(70, 87), Vector2i(76, 86), Vector2i(66, 88), Vector2i(86, 68), Vector2i(92, 73)],
	"east_road": [Vector2i(160, 53), Vector2i(172, 54), Vector2i(180, 55)],
	"plots": [Vector2i(100, 37), Vector2i(106, 36), Vector2i(96, 35)],
}

## Where non-trade villagers spend the day, one entry per weekday (day % 7).
## A villager not listed uses DEFAULT_DAY.
const DAY_PLACES := {
	"nell": ["square", "square", "board", "square", "square", "plots", "river"],
	"lucan": ["east_road", "square", "board", "east_road", "square", "lantern", "square"],
	"corin": ["square", "plots", "east_road", "square", "river", "square", "plots"],
	"tamsin": ["plots", "square", "plots", "river", "square", "plots", "square"],
	"moss": ["river", "square", "river", "plots", "river", "square", "river"],
	"wren": ["river", "river", "river", "square", "river", "river", "lantern"],
	"pip": ["home", "home", "square", "home", "river", "home", "square"],
	"junie": ["home", "home", "home", "square", "home", "home", "river"],
	"teo": ["home", "home", "square", "home", "home", "board", "home"],
	"ansel": ["home", "home", "east_road", "home", "home", "square", "home"],
	"bram": ["square", "lantern", "square", "square", "plots", "square", "lantern"],
	"pryor": ["home", "home", "square", "home", "home", "home", "river"],
	"dessa": ["home", "square", "home", "home", "plots", "home", "square"],
	"lyle": ["home", "board", "home", "home", "board", "home", "square"],
	"joss": ["home", "home", "home", "square", "home", "home", "home"],
	"thorne": ["home", "home", "home", "home", "home", "square", "home"],
	"ashby": ["home", "river", "home", "home", "square", "home", "home"],
	"tobin": ["home", "lantern", "home", "river", "home", "lantern", "home"],
}
const DEFAULT_DAY := ["home", "home", "home", "square", "home", "home", "home"]
## Who never leaves their spot (the caravan stays parked with Saffi).
const STAY := ["saffi"]
## Who keeps the Lantern, so they don't go there "for lunch".
const LANTERN_STAFF := ["hob", "sela"]

## Tiles a villager may not stand on (the player, other villagers). Filled by update().
static var taken := {}

## Where `id` should be at `minutes` on `day`. `home` is their spot for today.
static func goal_place(id: String, home: Vector2i, trade: String, minutes: int, day: int) -> Vector2i:
	if id in STAY:
		return home
	var place := "home"
	var h := absi(hash(id))
	if minutes < 480 or minutes >= 1260:
		place = "home"
	elif minutes >= 720 and minutes < 780 and not id in LANTERN_STAFF:
		place = "lantern" if (h + day) % 3 != 0 else "square"
	elif minutes >= 1080:
		place = "lantern" if (h + day) % 2 == 0 else "square"
	elif trade != "":
		place = "home"   # at work
	else:
		place = DAY_PLACES.get(id, DEFAULT_DAY)[day % 7]
	if place == "home":
		return home
	var spots: Array = PLACES[place]
	return spots[h % spots.size()] + Vector2i(h % 3 - 1, (h / 3) % 3 - 1)

## A walking grid of the outdoor town. Rebuild when the map changes.
static func make_grid(world) -> AStarGrid2D:
	var g := AStarGrid2D.new()
	g.region = Rect2i(0, 0, world.OUT_W, world.H)
	g.cell_size = Vector2(1, 1)
	g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	g.update()
	for y in world.H:
		for x in world.OUT_W:
			if world.is_solid(Vector2i(x, y)):
				g.set_point_solid(Vector2i(x, y))
	return g

## The nearest walkable tile to `t` (spots can land on a fence or a wall).
static func free_near(grid: AStarGrid2D, t: Vector2i) -> Vector2i:
	for r in 4:
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var c := t + Vector2i(dx, dy)
				if grid.is_in_boundsv(c) and not grid.is_point_solid(c):
					return c
	return t

static func tile_of(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / T), floori((p.y - 4) / T))

static func centre(t: Vector2i) -> Vector2:
	return Vector2(t) * T + Vector2(16, 26)

## Moves one villager a frame's worth. `who` is an Actors.Person with the extra
## fields set by main.gd: goal, path, pause, routine.
static func step(who, grid: AStarGrid2D, goal: Vector2i, delta: float) -> void:
	var here := tile_of(who.position)
	if not grid.is_in_boundsv(here):
		return
	if who.get_meta("goal", Vector2i(-1, -1)) != goal:
		who.set_meta("goal", goal)
		who.set_meta("path", grid.get_id_path(here, free_near(grid, goal)).slice(1))
		who.set_meta("pause", 0.0)
	var path: Array = who.get_meta("path", [])
	if path.is_empty():
		who.moving = false
		var pause: float = who.get_meta("pause", 0.0) - delta
		if pause <= 0:
			# potter: a short walk to a nearby tile, then a rest
			var spot := free_near(grid, goal + Vector2i(randi_range(-WANDER, WANDER), randi_range(-WANDER, WANDER)))
			who.set_meta("path", grid.get_id_path(here, spot).slice(1))
			pause = randf_range(4.0, 11.0)
		who.set_meta("pause", pause)
		return
	var next: Vector2i = path[0]
	if taken.has(next) and taken[next] != who:
		who.moving = false   # someone is in the way: wait
		return
	var to: Vector2 = centre(next) - who.position
	var d := WALK * delta
	who.moving = true
	if absf(to.x) > absf(to.y):
		who.facing = Vector2i(int(signf(to.x)), 0)
	else:
		who.facing = Vector2i(0, int(signf(to.y)))
	if to.length() <= d:
		who.position = centre(next)
		path.pop_front()
	else:
		who.position += to.normalized() * d
