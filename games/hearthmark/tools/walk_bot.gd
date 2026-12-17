extends SceneTree
## Playtest bot: walks each trade from bed to door, to the square and to every shop with the real
## movement code, and reports seconds taken and any spot the player snagged on.
##   godot --headless --path . --script res://tools/walk_bot.gd
const Routines = preload("res://scripts/routines.gd")
const Town = preload("res://scripts/town.gd")
var game
func press(v: Vector2) -> void:
	for a in ["move_left", "move_right", "move_up", "move_down"]:
		Input.action_release(a)
	if v.x < -0.1: Input.action_press("move_left", -v.x)
	if v.x > 0.1: Input.action_press("move_right", v.x)
	if v.y < -0.1: Input.action_press("move_up", -v.y)
	if v.y > 0.1: Input.action_press("move_down", v.y)

## walk to tile `goal`; returns [seconds, stuck_count, ok]
func walk(goal: Vector2i) -> Array:
	var grid: AStarGrid2D = Routines.make_grid(game.world)
	var start: Vector2i = Routines.tile_of(game.player.position)
	var path: Array = grid.get_id_path(start, goal)
	if path.is_empty():
		return [0, 0, false, "no path from %s" % start]
	var t := 0.0
	var stuck := 0
	var i := 1
	var last: Vector2 = game.player.position
	var still := 0.0
	var snags := []
	while i < path.size() and t < 120.0:
		var c: Vector2 = Routines.centre(path[i])
		var d: Vector2 = c - game.player.position
		if d.length() < 6:
			i += 1
			continue
		press(d.normalized())
		await process_frame
		t += 1.0 / 60.0
		if game.player.position.distance_to(last) < 0.2:
			still += 1.0 / 60.0
			if still > 0.6:
				stuck += 1
				snags.append(Routines.tile_of(game.player.position))
				game.player.position = c   # nudge past
				still = 0
		else:
			still = 0
		last = game.player.position
		if game.current_home == "" and game.world.room_at(path[i] if i < path.size() else goal) != "":
			break
	press(Vector2.ZERO)
	return [snappedf(t, 0.1), stuck, i >= path.size(), snags]

func _initialize() -> void:
	Engine.physics_ticks_per_second = 60
	Engine.max_fps = 60
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	for trade in ["tailor", "cook", "smith", "rancher", "farmer"]:
		game.new_game(trade)
		game.screens.close()
		await process_frame
		var room: Dictionary = game.world.rooms[trade]
		var r := await walk(room["door_in"] + Vector2i(0, -1))
		print(trade, " bed->door: ", r)
		game.teleport(room["door"] + Vector2i(0, 1))   # stepping on door_in does this
		game.current_home = ""
		await process_frame
		r = await walk(Vector2i(85, 57))
		print(trade, " door->square: ", r)
		for other in ["cook", "tailor", "smith", "rancher", "farmer", "apothecary"]:
			if other == trade:
				continue
			game.teleport(Vector2i(85, 57))
			await process_frame
			r = await walk(Town.by_id(other)["door"] + Vector2i(0, 1))
			print("   square->", other, ": ", r)
	quit(0)
