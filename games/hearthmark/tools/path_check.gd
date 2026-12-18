extends SceneTree
## Path network check: starting on the square, walk only dirt path, cobbles and
## bridges. Every building's doorstep must be reached without stepping off,
## and no bit of path may be cut off from the rest (stray tiles are listed).
## Run: godot --headless --path . --script res://tools/path_check.gd
const Town = preload("res://scripts/town.gd")
func _initialize() -> void:
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	var w = game.world
	var G = w.G
	var ok := [G.PATH, G.COBBLE, G.BRIDGE]
	var seen := {}
	var q := [Vector2i(85, 56)]
	seen[q[0]] = true
	while q.size() > 0:
		var t: Vector2i = q.pop_back()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = t + d
			if n.x < 0 or n.y < 0 or n.x >= w.OUT_W or n.y >= w.H or seen.has(n):
				continue
			if w.get_g(n) in ok and not w.is_solid(n):
				seen[n] = true
				q.append(n)
	var bad := 0
	for b in Town.BUILDINGS:
		var step: Vector2i = b["door"] + Vector2i(0, 1)
		if not seen.has(step):
			bad += 1
			print("OFF NETWORK: ", b["name"], " doorstep ", step, " ground ", w.get_g(step))
	# path tiles that aren't connected to the network (stray bits)
	var stray := 0
	for y in w.H:
		for x in w.OUT_W:
			var t := Vector2i(x, y)
			if w.get_g(t) in [G.PATH, G.COBBLE] and not seen.has(t) and not w.is_solid(t):
				stray += 1
				if stray <= 40: printraw("%d,%d " % [x, y])
	print("")
	print("path_check: %d doors off the network, %d network tiles, %d stray path tiles" % [bad, seen.size(), stray])
	quit(0)
