extends SceneTree
## Saves a small overview picture of the outdoor map (4 px per tile) to check
## a layout change:  godot --headless --path . --script res://tools/map_preview.gd -- /tmp/map.png
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "/tmp/map.png"
	var w = load("res://scripts/world.gd").new()
	w.build()
	var S := 4
	var img := Image.create(w.OUT_W * S, w.H * S, false, Image.FORMAT_RGB8)
	var cols := {w.G.GRASS: Color(0.45, 0.62, 0.3), w.G.PATH: Color(0.75, 0.62, 0.44), w.G.COBBLE: Color(0.62, 0.6, 0.56),
		w.G.WATER: Color(0.3, 0.55, 0.78), w.G.BRIDGE: Color(0.55, 0.38, 0.22), w.G.YARD: Color(0.55, 0.72, 0.38),
		w.G.FIELD: Color(0.5, 0.36, 0.22), w.G.PEN: Color(0.6, 0.66, 0.36), w.G.QUARRY: Color(0.66, 0.62, 0.56), w.G.CLIFF: Color(0.33, 0.3, 0.28)}
	for y in w.H:
		for x in w.OUT_W:
			img.fill_rect(Rect2i(x * S, y * S, S, S), cols.get(w.get_g(Vector2i(x, y)), Color.BLACK))
	for t in w.trees:
		if t.x < w.OUT_W:
			img.fill_rect(Rect2i(t.x * S + 1, t.y * S + 1, S - 2, S - 2), Color(0.15, 0.35, 0.15))
	for f in w.fences:
		img.fill_rect(Rect2i(f.x * S, f.y * S, S, S), Color(0.4, 0.25, 0.12))
	for b in w.buildings:
		var r: Rect2i = b["rect"]
		img.fill_rect(Rect2i(r.position * S, r.size * S), Color(0.75, 0.3, 0.25))
		img.fill_rect(Rect2i(b["door"] * S, Vector2i(S, S)), Color.YELLOW)
	for p in w.props:
		if p["tile"].x < w.OUT_W:
			img.fill_rect(Rect2i(p["tile"] * S, Vector2i(S, S)), Color.WHITE)
	img.save_png(out)
	print("saved ", out)
	w.free()
	quit()
