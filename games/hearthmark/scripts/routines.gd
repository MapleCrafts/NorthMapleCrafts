extends RefCounted
## ---------------------------------------------------------------------------
## Routines: each villager's own day, and how they walk it.
##
## Everyone starts the day in bed in their own home (town.gd HOME_OF) and
## walks out to wherever their schedule sends them. A schedule is a list of
## [start minute, where]; the last entry whose minute has passed is where they
## want to be. Each villager has a weekday schedule ("day"), a rest day
## ("rest" = weekday 0-6, using "off"), and can have a special day ("5" etc).
##
## "where" can be:
##   bed            - in bed at home (they're out of sight until they get up)
##   home           - pottering at home (at their table)
##   work           - their own work spot (rooms.gd records it: the stove, the forge...)
##   work:<room>:<label>  - a named spot in some room ("work:reeve:ledger")
##   seat:<room>    - a seat in a room: a Lantern table, a school desk
##   route:<name>   - walking a round, stop to stop (ROUTES), 15 minutes a stop
##   <place>        - an outdoor spot (PLACES)
##   "a|b"          - a, or b if it's raining (an indoor fallback)
## Times are game minutes after midnight (480 = 8 AM, 1080 = 6 PM).
##
## Villagers walk anywhere with A* over the whole map (outdoors and rooms):
## to reach a room they walk to its front door, step inside, and carry on.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const Town = preload("res://scripts/town.gd")

const T := 32
const WALK := 58.0          # pixels per second, a bit slower than the player
const STOP_MINUTES := 15    # how long a round stops at each stop

## Outdoor spots, a few tiles each so friends don't stand on each other.
const PLACES := {
	"square": [Vector2i(81, 50), Vector2i(89, 50), Vector2i(81, 55), Vector2i(89, 55), Vector2i(78, 52), Vector2i(92, 52)],
	"stone": [Vector2i(85, 54)],
	"board": [Vector2i(76, 49), Vector2i(77, 49)],
	"lantern_yard": [Vector2i(66, 47), Vector2i(65, 49)],
	"pond": [Vector2i(83, 67), Vector2i(93, 69), Vector2i(88, 73), Vector2i(82, 72)],
	"jetty": [Vector2i(71, 88), Vector2i(73, 88), Vector2i(70, 87)],
	"riverbank": [Vector2i(58, 91), Vector2i(52, 93)],
	"bridge": [Vector2i(140, 52), Vector2i(144, 54)],
	"forge_yard": [Vector2i(156, 48), Vector2i(157, 48)],
	"quarry_bench": [Vector2i(163, 57)],
	"old_well": [Vector2i(166, 49), Vector2i(167, 49)],
	"chapel": [Vector2i(110, 9), Vector2i(116, 9), Vector2i(104, 10)],
	"pasture": [Vector2i(44, 27), Vector2i(49, 30), Vector2i(51, 25)],
	"pasture_fence": [Vector2i(48, 36)],
	"fields": [Vector2i(31, 66), Vector2i(36, 71), Vector2i(39, 67)],
	"camp": [Vector2i(179, 60), Vector2i(182, 60)],
	"east_road": [Vector2i(172, 54), Vector2i(190, 55)],
	"lumber_front": [Vector2i(124, 52)],
	"plots": [Vector2i(98, 38), Vector2i(102, 38)],
	"ashby_door": [Vector2i(128, 115)],
}

## Rounds: walked stop to stop, STOP_MINUTES at each.
const ROUTES := {
	"lamps": [Vector2i(67, 51), Vector2i(71, 46), Vector2i(99, 47), Vector2i(98, 61), Vector2i(71, 61), Vector2i(83, 38),
		Vector2i(87, 25), Vector2i(106, 52), Vector2i(128, 52), Vector2i(134, 56), Vector2i(156, 52), Vector2i(172, 52)],
	"watch": [Vector2i(85, 56), Vector2i(104, 53), Vector2i(130, 53), Vector2i(150, 54), Vector2i(176, 54), Vector2i(196, 55),
		Vector2i(176, 54), Vector2i(150, 54), Vector2i(104, 53), Vector2i(85, 35), Vector2i(62, 50), Vector2i(85, 56)],
	"post": [Vector2i(177, 53), Vector2i(153, 48), Vector2i(111, 52), Vector2i(77, 49), Vector2i(101, 33), Vector2i(103, 21), Vector2i(62, 48), Vector2i(177, 53)],
	"reeve": [Vector2i(100, 39), Vector2i(104, 76), Vector2i(140, 53), Vector2i(85, 56)],
	"doctor": [Vector2i(91, 33), Vector2i(102, 68), Vector2i(66, 85), Vector2i(85, 56)],
	"lucan": [Vector2i(111, 52), Vector2i(153, 48), Vector2i(62, 48), Vector2i(76, 46)],
	"questions": [Vector2i(77, 49), Vector2i(124, 52), Vector2i(88, 73), Vector2i(85, 56), Vector2i(72, 87)],
	"eastwood": [Vector2i(118, 108), Vector2i(128, 100), Vector2i(116, 118), Vector2i(104, 112), Vector2i(116, 126), Vector2i(128, 115)],
	"herb_run": [Vector2i(148, 60), Vector2i(130, 98), Vector2i(128, 115), Vector2i(130, 98), Vector2i(148, 60)],
}

## Where each villager works (the room whose work spot they use).
const WORK := {
	"maren": "farmer", "cal": "rancher", "junie": "rancher", "ines": "tailor", "teo": "tailor", "hob": "cook",
	"sela": "cook", "greta": "smith", "ansel": "smith", "otto": "lumber", "nell": "school", "lucan": "office",
	"dessa": "apothecary", "pryor": "surgery", "bram": "cook", "lyle": "post",
}

const SCHEDULES := {
	"maren": {"rest": 6,   # up before the sun, out in the fields, early to bed
		"day": [[360, "fields"], [690, "home"], [750, "fields"], [1050, "work"], [1110, "home"], [1250, "bed"]],
		"off": [[420, "fields"], [600, "board"], [660, "seat:cook"], [780, "home"], [1250, "bed"]]},
	"pip": {"rest": 4,     # works the fields, writes songs by the pond, listens to Bram
		"day": [[400, "home"], [440, "fields"], [720, "seat:cook"], [780, "fields"], [1020, "pond|seat:cook"], [1110, "seat:cook"], [1320, "bed"]],
		"off": [[540, "home"], [600, "pond|home"], [780, "square"], [960, "riverbank|seat:cook"], [1110, "seat:cook"], [1380, "bed"]]},
	"cal": {"rest": 5,     # out with the herd, a long lunch and a longer evening at the Lantern
		"day": [[420, "pasture"], [720, "seat:cook"], [810, "pasture"], [960, "work"], [1080, "seat:cook"], [1330, "bed"]],
		"off": [[480, "home"], [600, "pasture"], [720, "seat:cook"], [1330, "bed"]]},
	"junie": {"rest": 2,   # herd at dawn, cheese in the afternoon, a walk before bed
		"day": [[360, "home"], [400, "pasture"], [690, "pasture_fence"], [750, "work"], [960, "pasture"], [1080, "home"], [1140, "square|home"], [1260, "bed"]],
		"off": [[480, "home"], [600, "board"], [660, "pond|home"], [840, "seat:apothecary"], [960, "home"], [1260, "bed"]]},
	"ines": {"rest": 6,    # stitches all day; tea at the Lantern at three
		"day": [[420, "home"], [480, "work"], [900, "seat:cook"], [940, "work"], [1080, "home"], [1290, "bed"]],
		"off": [[480, "home"], [600, "chapel|home"], [720, "seat:cook"], [800, "home"], [1290, "bed"]]},
	"teo": {"rest": 3,     # breakfast at the inn, sketches dresses by the pond at lunch
		"day": [[450, "seat:cook"], [500, "work"], [720, "pond|seat:cook"], [780, "work"], [1050, "square"], [1140, "seat:cook"], [1320, "bed"]],
		"off": [[540, "seat:cook"], [600, "square"], [720, "pond|seat:cook"], [900, "chapel"], [1080, "seat:cook"], [1350, "bed"]]},
	"hob": {"rest": 1,     # the kitchen from six; a pipe in the yard mid-afternoon; fishing on his day off
		"day": [[360, "work"], [900, "lantern_yard"], [930, "work"], [1380, "bed"]],
		"off": [[480, "jetty"], [720, "seat:cook"], [780, "jetty"], [1080, "seat:cook"], [1320, "bed"]]},
	"sela": {"rest": 4,    # the bar, a look at the board for news, gossip at the stone
		"day": [[420, "work"], [600, "board"], [640, "work"], [840, "stone"], [900, "work"], [1440, "bed"]],
		"off": [[540, "square"], [720, "seat:cook"], [780, "pond|seat:apothecary"], [1080, "seat:cook"], [1380, "bed"]]},
	"greta": {"rest": 6,   # at the forge by seven; a pipe in the forge yard; watches the river after work
		"day": [[420, "work"], [630, "forge_yard"], [660, "work"], [720, "seat:cook"], [780, "work"], [1050, "bridge"], [1110, "seat:cook"], [1260, "bed"]],
		"off": [[480, "home"], [600, "quarry_bench"], [720, "seat:cook"], [840, "bridge"], [960, "home"], [1260, "bed"]]},
	"ansel": {"rest": 6,   # works the bellows; eats alone by the river, watching the birds
		"day": [[420, "work"], [720, "riverbank|home"], [780, "work"], [1050, "riverbank|home"], [1140, "home"], [1290, "bed"]],
		"off": [[480, "riverbank|home"], [720, "home"], [780, "jetty"], [1080, "home"], [1290, "bed"]]},
	"otto": {"rest": 6,    # the lumber yard; a walk round the town as reeve; the ledger at night
		"day": [[420, "work"], [690, "route:reeve"], [780, "work"], [1020, "seat:cook"], [1080, "work:reeve:ledger"], [1230, "bed"]],
		"off": [[480, "home"], [540, "chapel"], [720, "seat:cook"], [800, "work:reeve:ledger"], [1230, "bed"]]},
	"tamsin": {"rest": 6, # school on weekdays, then off asking everyone questions; helps at the yard on 5
		"day": [[420, "home"], [460, "seat:school"], [840, "route:questions"], [1020, "home"], [1200, "bed"]],
		"5": [[420, "home"], [480, "lumber_front"], [720, "home"], [780, "pond|home"], [1020, "home"], [1200, "bed"]],
		"off": [[480, "home"], [600, "route:questions"], [720, "home"], [780, "chapel|home"], [1020, "home"], [1200, "bed"]]},
	"tobin": {"rest": -1,  # sits by the old quarry telling stories; chess with the Doc at the Lantern
		"day": [[480, "home"], [540, "quarry_bench|seat:cook"], [720, "seat:cook"], [800, "quarry_bench|seat:cook"], [960, "home"], [1080, "seat:cook"], [1260, "bed"]]},
	"corin": {"rest": 6,   # surveys the old well, works in the archive at the school
		"day": [[420, "home"], [480, "old_well"], [720, "home"], [780, "seat:school"], [1020, "square"], [1110, "home"], [1320, "bed"]],
		"off": [[480, "home"], [600, "board"], [720, "seat:cook"], [800, "home"], [1320, "bed"]]},
	"wren": {"rest": 1,    # the ferry landing, lunch at home with Moss
		"day": [[390, "home"], [420, "jetty"], [720, "home"], [760, "jetty"], [1080, "home"], [1150, "seat:cook"], [1290, "bed"]],
		"off": [[480, "home"], [600, "square"], [720, "home"], [840, "pond|home"], [1080, "home"], [1290, "bed"]]},
	"moss": {"rest": 6,    # school, then frogs at the pond and the jetty
		"day": [[420, "home"], [460, "seat:school"], [840, "pond|home"], [960, "jetty|home"], [1080, "home"], [1200, "bed"]],
		"off": [[480, "pond|home"], [720, "home"], [780, "jetty|home"], [960, "pond|home"], [1080, "home"], [1200, "bed"]]},
	"nell": {"rest": 6,    # teaching, then the archive; a walk in the chapel meadow before supper
		"day": [[420, "home"], [450, "work"], [960, "board"], [1000, "chapel|home"], [1080, "seat:cook"], [1260, "bed"]],
		"off": [[480, "home"], [600, "chapel|home"], [720, "seat:cook"], [800, "work"], [1260, "bed"]]},
	"saffi": {"rest": -1,  # trades from her cart in the square all day; meets the wagons on the East Road before supper
		"day": [[420, "camp"], [540, "square"], [720, "seat:cook"], [780, "square"], [1000, "east_road"], [1080, "square|seat:cook"], [1200, "camp"], [1320, "bed"]]},
	"lucan": {"rest": 6,   # the office; an afternoon round of everyone's shops, taking notes
		"day": [[450, "seat:cook"], [540, "work"], [720, "seat:cook"], [780, "work"], [960, "route:lucan"], [1080, "square|seat:cook"], [1140, "seat:cook"], [1380, "bed"]],
		"off": [[540, "seat:cook"], [660, "square"], [780, "route:lucan"], [1080, "seat:cook"], [1380, "bed"]]},
	"dessa": {"rest": 3,   # the apothecary; a night walk on the bridge; herbs from Granny Ashby on her day off
		"day": [[480, "home"], [540, "work"], [720, "chapel|home"], [780, "work"], [1080, "square|seat:cook"], [1140, "bridge|seat:cook"], [1320, "seat:cook"], [1440, "bed"]],
		"off": [[480, "home"], [540, "route:herb_run"], [840, "ashby_door"], [960, "route:herb_run"], [1080, "home"], [1320, "seat:cook"], [1440, "bed"]]},
	"pryor": {"rest": 6,   # surgery in the morning, house calls after lunch, chess at the Lantern
		"day": [[420, "home"], [480, "work"], [720, "home"], [780, "route:doctor"], [960, "work"], [1080, "seat:cook"], [1260, "bed"]],
		"off": [[480, "home"], [600, "chapel|home"], [720, "home"], [1080, "seat:cook"], [1260, "bed"]]},
	"ashby": {"rest": -1,  # gathers in the Eastwood; brings herbs to the square on market day (2)
		"day": [[420, "home"], [480, "route:eastwood"], [720, "home"], [780, "route:eastwood"], [960, "home"], [1200, "bed"]],
		"2": [[420, "home"], [480, "route:herb_run"], [600, "square|seat:apothecary"], [900, "route:herb_run"], [1020, "home"], [1200, "bed"]]},
	"bram": {"rest": 0,    # sleeps late, practises by the pond, lights the lamps at dusk, fiddles at the Lantern
		"day": [[540, "home"], [600, "pond|home"], [720, "seat:cook"], [780, "home"], [1040, "route:lamps"], [1130, "work"], [1470, "bed"]],
		"off": [[600, "home"], [720, "seat:cook"], [840, "pond|home"], [1040, "route:lamps"], [1130, "seat:cook"], [1440, "bed"]]},
	"thorne": {"rest": -1, # the dawn and dusk rites at the Pact Stone
		"day": [[390, "stone"], [450, "home"], [600, "stone"], [720, "home"], [840, "chapel|home"], [1020, "stone"], [1110, "home"], [1260, "bed"]]},
	"lyle": {"rest": 6,    # the post counter; a delivery round at ten
		"day": [[450, "work"], [600, "route:post"], [720, "seat:cook"], [780, "work"], [1020, "board"], [1050, "home"], [1230, "bed"]],
		"off": [[540, "home"], [660, "square"], [720, "seat:cook"], [800, "home"], [1230, "bed"]]},
	"joss": {"rest": -1,   # the night watch: sleeps all day, breakfast at supper time, walks the town all night
		"day": [[360, "bed"], [960, "home"], [1020, "seat:cook"], [1080, "route:watch"]]},
}

## Bought-out villagers, with no work to go to (they lodge at the boarding house).
const IDLE := [[480, "home"], [540, "square|seat:cook"], [720, "seat:cook"], [780, "pond|home"], [1020, "board"], [1080, "seat:cook"], [1260, "bed"]]

## The schedule list `id` follows today.
static func todays_list(id: String, weekday: int, idle: bool) -> Array:
	var plan: Dictionary = SCHEDULES.get(id, {})
	if idle or plan.is_empty():
		return IDLE
	if plan.has(str(weekday)):
		return plan[str(weekday)]
	if int(plan.get("rest", -1)) == weekday and plan.has("off"):
		return plan["off"]
	return plan["day"]

## The entry `id` is following now: [start minute, where]. Before their first
## entry of the day they're still in bed.
static func entry_now(id: String, minutes: int, weekday: int, rain: bool, idle: bool) -> Array:
	var out := [0, "bed"]
	for e in todays_list(id, weekday, idle):
		if minutes >= int(e[0]):
			out = [int(e[0]), e[1]]
	var where: String = out[1]
	if "|" in where:
		var two := where.split("|")
		out[1] = two[1] if rain else two[0]
	return out

## Turns a "where" into a goal: {room ("" = outdoors), tile, face, hide}.
## `home` is the room they sleep in ("" for Saffi's wagon), `work` their work room.
static func resolve(world, id: String, where: String, home: String, work: String, minutes: int, start: int) -> Dictionary:
	var h := absi(hash(id))
	var g := {"room": "", "tile": Vector2i(85, 56), "face": Vector2i(0, 1), "hide": false}
	if where == "bed" or where == "home":
		if home == "" or not world.rooms.has(home):   # Saffi: her wagon
			g["tile"] = Vector2i(180, 59)
			g["hide"] = where == "bed"
			return g
		var rm: Dictionary = world.rooms[home]
		g["room"] = home
		if where == "bed":
			if rm["beds"].has(id):
				g["tile"] = rm["beds"][id] + Vector2i(0, 2)
			else:
				g["tile"] = rm["bed"]
			g["hide"] = true
		else:
			var seats: Array = rm["seats"]
			g["tile"] = seats[h % seats.size()] if seats.size() > 0 else rm["door_in"] + Vector2i(0, -2)
			g["face"] = Vector2i(0, -1)
		return g
	if where == "work" or where.begins_with("work:"):
		var room: String = work
		var label: String = id
		if where.begins_with("work:"):
			var bits := where.split(":")
			room = bits[1]
			label = bits[2]
		if room == "" or not world.rooms.has(room) or not world.rooms[room]["work"].has(label):
			return resolve(world, id, "home", home, work, minutes, start)
		var spot: Array = world.rooms[room]["work"][label]
		g["room"] = room
		g["tile"] = spot[0]
		g["face"] = spot[1]
		return g
	if where.begins_with("seat:"):
		var room: String = where.substr(5)
		var seats: Array = world.rooms[room]["seats"]
		g["room"] = room
		g["tile"] = seats[h % seats.size()]
		g["face"] = Vector2i(0, -1)
		return g
	if where.begins_with("route:"):
		var stops: Array = ROUTES[where.substr(6)]
		var i: int = maxi(0, minutes - start) / STOP_MINUTES
		g["tile"] = stops[i % stops.size()]
		return g
	var spots: Array = PLACES.get(where, PLACES["square"])
	g["tile"] = spots[h % spots.size()]
	return g

## Tiles a villager may not walk into (the player, other villagers). main.gd fills it.
static var taken := {}

## A walking grid of the whole map, outdoors and every room. Rebuild when the map changes.
static func make_grid(world) -> AStarGrid2D:
	var g := AStarGrid2D.new()
	g.region = Rect2i(0, 0, world.W, world.H)
	g.cell_size = Vector2(1, 1)
	g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	g.update()
	for y in world.H:
		for x in world.W:
			if world.is_solid(Vector2i(x, y)):
				g.set_point_solid(Vector2i(x, y))
	return g

## The nearest walkable tile to `t` (a spot can land on a chair or a fence).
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

## Where to put a villager straight away (a new day, or a loaded game):
## right at their goal, already in the room and out of sight if asleep.
static func place_at(who, grid: AStarGrid2D, goal: Dictionary) -> void:
	who.position = centre(free_near(grid, goal["tile"]))
	who.facing = goal["face"]
	who.visible = not goal["hide"]
	who.moving = false
	who.set_meta("leg", {})

## Moves one villager a frame's worth toward `goal` (see resolve()). They walk
## to a room's front door, step through it, and walk on inside, and the same
## way out. When they arrive they face the way the spot faces (the stove, the
## counter, the table) and stay; asleep, they're out of sight.
static func step(who, world, grid: AStarGrid2D, goal: Dictionary, delta: float) -> void:
	var here := tile_of(who.position)
	if not grid.is_in_boundsv(here):
		return
	var here_room: String = world.room_at(here)
	# this leg's target: the goal itself, or a door on the way to it
	var target: Vector2i = goal["tile"]
	var through := ""   # "out" or a room id: step through that door on arrival
	if here_room != goal["room"]:
		if here_room != "":
			target = world.rooms[here_room]["door_in"]
			through = "out"
		else:
			target = world.rooms[goal["room"]]["door"] + Vector2i(0, 1)
			through = goal["room"]
	else:
		target = free_near(grid, target)
	var leg: Dictionary = who.get_meta("leg", {})
	if leg.get("target", Vector2i(-9, -9)) != target:
		leg = {"target": target, "path": grid.get_id_path(here, target).slice(1), "wait": 0.0}
		who.set_meta("leg", leg)
	var path: Array = leg["path"]
	if path.is_empty():
		who.moving = false
		if here != target:
			leg["wait"] = float(leg.get("wait", 0.0)) + delta
			if leg["wait"] > 2.0:   # no way through right now: try again
				who.set_meta("leg", {})
			return
		match through:
			"out":
				who.position = centre(world.rooms[here_room]["door"] + Vector2i(0, 1))
				who.facing = Vector2i(0, 1)
				who.set_meta("leg", {})
			"":
				who.facing = goal["face"]
				who.visible = not goal["hide"]
			_:
				who.position = centre(world.rooms[through]["door_in"] + Vector2i(0, -1))
				who.facing = Vector2i(0, -1)
				who.set_meta("leg", {})
		return
	var next: Vector2i = path[0]
	if taken.has(next) and taken[next] != who and leg.get("squeeze", Vector2i(-9, -9)) != next:
		who.moving = false   # someone is in the way: wait a moment, then go round or squeeze past
		leg["wait"] = float(leg.get("wait", 0.0)) + delta
		if leg["wait"] > 1.2:
			leg["wait"] = 0.0
			if taken[next] is Node2D and taken[next].get("is_player"):
				grid.set_point_solid(next, true)
				leg["path"] = grid.get_id_path(here, target).slice(1)
				grid.set_point_solid(next, false)
			else:
				leg["squeeze"] = next   # another villager: squeeze past them
		return
	leg["wait"] = 0.0
	var to: Vector2 = centre(next) - who.position
	var d := WALK * delta
	who.moving = true
	who.visible = true
	if absf(to.x) > absf(to.y):
		who.facing = Vector2i(int(signf(to.x)), 0)
	else:
		who.facing = Vector2i(0, int(signf(to.y)))
	if to.length() <= d:
		who.position = centre(next)
		path.pop_front()
	else:
		who.position += to.normalized() * d
