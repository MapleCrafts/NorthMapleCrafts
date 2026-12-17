extends SceneTree
## Checks the town layout for the mistakes that are easy to make by hand:
## a door you can't reach, a building you can't walk round, a villager spot
## on a wall, two things on one tile. Prints one line per problem.
##   godot --headless --path . --script res://tools/check_town.gd
const Routines = preload("res://scripts/routines.gd")

func _initialize() -> void:
	var w = load("res://scripts/world.gd").new()
	w.build()
	var grid: AStarGrid2D = Routines.make_grid(w)
	var problems := 0
	var start := Vector2i(85, 56)
	var reach := func(t: Vector2i) -> bool:
		return not grid.is_point_solid(t) and grid.get_id_path(start, t).size() > 0
	# 1. every door can be reached, and its room's way out too
	for id in w.rooms:
		var r: Dictionary = w.rooms[id]
		if not reach.call(r["door"] + Vector2i(0, 1)):
			print("DOOR unreachable: ", r["name"], " at ", r["door"])
			problems += 1
		# everything a villager uses inside must be reachable from the way in
		var spots := []
		for k in r["work"]:
			spots.append(["work " + k, r["work"][k][0]])
		for s in r["seats"]:
			spots.append(["seat", s])
		for k in r["beds"]:
			spots.append(["bed " + k, r["beds"][k] + Vector2i(0, 2)])
		spots.append(["your bed", r["bed"]])
		for sp in spots:
			var t: Vector2i = Routines.free_near(grid, sp[1])
			if grid.get_id_path(r["door_in"], t).size() == 0 or t.distance_to(sp[1]) > 1.5:
				print("ROOM ", id, ": ", sp[0], " at ", sp[1], " can't be reached (nearest free ", t, ")")
				problems += 1
	# 1b. every door has a path in front of it
	for b in w.buildings:
		if not w.get_g(b["door"] + Vector2i(0, 1)) in [w.G.PATH, w.G.COBBLE, w.G.BRIDGE]:
			print("DOOR ", b["name"], ": no path in front of the door")
			problems += 1
	# 2. you can walk all the way round each building (a ring one tile out)
	for b in w.buildings:
		var ring: Rect2i = b["rect"].grow(1)
		var blocked := []
		for x in range(ring.position.x, ring.end.x):
			for y in [ring.position.y, ring.end.y - 1]:
				if w.is_solid(Vector2i(x, y)):
					blocked.append(Vector2i(x, y))
		for y in range(ring.position.y, ring.end.y):
			for x in [ring.position.x, ring.end.x - 1]:
				if w.is_solid(Vector2i(x, y)):
					blocked.append(Vector2i(x, y))
		if blocked.size() > 0:
			print("AROUND ", b["name"], ": blocked at ", blocked.slice(0, 6), " (", blocked.size(), ")")
			problems += 1
	# 3. outdoor spots and rounds land on reachable ground
	for k in Routines.PLACES:
		for t in Routines.PLACES[k]:
			if not reach.call(t):
				print("PLACE ", k, " ", t, " not reachable (ground ", w.get_g(t), ")")
				problems += 1
	for k in Routines.ROUTES:
		for t in Routines.ROUTES[k]:
			if not reach.call(t):
				print("ROUTE ", k, " ", t, " not reachable (ground ", w.get_g(t), ")")
				problems += 1
	# 4. two props on one tile
	var seen := {}
	for p in w.props:
		if seen.has(p["tile"]):
			print("PROPS overlap at ", p["tile"], ": ", seen[p["tile"]], " and ", p["type"])
			problems += 1
		seen[p["tile"]] = p["type"]
	# 5. property land and quarry
	for t in [Vector2i(160, 60), Vector2i(162, 66)]:
		if not reach.call(t):
			print("QUARRY floor ", t, " not reachable")
			problems += 1
	print("check_town: %d problems" % problems)
	w.free()
	quit()
