extends Node2D
## ---------------------------------------------------------------------------
## Overlay: map things that change during play and are redrawn every frame:
## tilled soil and crops, quarry rocks, goods on your shelves, and the
## highlight on the tile you're facing.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const Art = preload("res://scripts/art.gd")
const T := 32

var game   # main.gd

func _process(_delta: float) -> void:
	queue_redraw()

func _draw() -> void:
	if game == null or game.gs.s.is_empty():
		return
	var s: Dictionary = game.gs.s
	for k in s["tilled"]:
		draw_soil(game.gs.unkey(k), s["tilled"][k])
	if game.tent_village():
		for t in Data.TENT_VILLAGE:
			draw_tent(Vector2(t) * T)
	# furniture and stations you've placed: outdoors always, indoors for the home you're in
	for home in s["placed"]:
		if home != "out" and home != game.current_home:
			continue
		for k in s["placed"][home]:
			var id: String = s["placed"][home][k]
			var p := Vector2(game.gs.unkey(k)) * T
			Art.furniture(self, id, p)
			var sk: String = home + "|" + k
			if s["stations"].has(sk) and s["stations"][sk]["done"].size() > 0:
				draw_circle(p + Vector2(16, -6), 7, Art.OUTLINE)
				draw_circle(p + Vector2(16, -6), 6, Color(0.6, 1, 0.6))
	var hits: Dictionary = s.get("rock_hits", {})
	for k in s["rocks"]:
		var kind: String = s["rocks"][k]
		Art.rock(self, Vector2(game.gs.unkey(k)) * T, kind, float(hits.get(k, 0)) / Data.ROCK_HP.get(kind, 4), game.jolt_of(k))
	var shelves: Array = s["shelves"]
	for i in shelves.size():
		var sh: Dictionary = shelves[i]
		if sh["id"] != "":
			var sp: Vector2 = Vector2(game.world.shelf_tiles[i]) * T
			draw_set_transform(sp + Vector2(16, 0), 0, Vector2(0.75, 0.75))
			Art.icon(self, sh["id"], Vector2.ZERO)
			draw_set_transform(Vector2.ZERO)
			draw_string(ThemeDB.fallback_font, sp + Vector2(5, 30), "x%d" % int(sh["n"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
	if not game.gs.owns("rancher"):   # Cal's herd, until the ranch is yours
		for c in game.world.WILD_COWS:
			draw_set_transform(c * T + Vector2(0, 14))
			Art.animal(self, "cow", int(c.x) % 2 == 0, 0.0)
			draw_set_transform(Vector2.ZERO)
	if s.get("trough", 0) > 0:
		draw_string(ThemeDB.fallback_font, Vector2(game.world.TROUGH_TILE) * T + Vector2(10, 4), "%d" % int(s["trough"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
	if not game.ui_busy() and not game.in_title:
		var tt: Vector2i = game.target_tile()
		var r := Rect2(Vector2(tt) * T, Vector2(T, T))
		draw_rect(r, Color(1, 1, 1, 0.12))
		draw_rect(r, Color(1, 1, 1, 0.75), false, 2.0)

func draw_soil(t: Vector2i, c: Dictionary) -> void:
	var p := Vector2(t) * T
	var st: Texture2D = Art.tex("tile_soil")
	if st:
		draw_texture_rect_region(st, Rect2(p, Vector2(T, T)), Rect2(16 if c["w"] and Art.frames(st, 16) > 1 else 0, 0, 16, 16))
		if c["crop"] == "":
			return
		var ct: Texture2D = Art.tex("crop_" + c["crop"])
		if ct:
			var need: int = game.gs.crop_days(c["crop"])
			var age: int = c["age"]
			var n: int = Art.frames(ct, 16)
			var stage: int = n - 1 if age >= need else mini(n - 2, int(float(age) / need * (n - 1)))
			Art.draw2x(self, ct, p + Vector2(16, 30), 16, stage)
			return
	var soil := Color(0.32, 0.21, 0.13) if c["w"] else Color(0.5, 0.36, 0.22)
	draw_rect(Rect2(p.x + 1, p.y + 1, 30, 30), soil)
	for i in 3:
		draw_line(p + Vector2(4, 8 + i * 8), p + Vector2(28, 8 + i * 8), soil.darkened(0.25), 2)
	var crop: String = c["crop"]
	if crop == "":
		return
	var info: Dictionary = Data.CROPS[crop]
	var need: int = game.gs.crop_days(crop)
	var age: int = c["age"]
	var stage := clampf(float(age) / need, 0.0, 1.0)
	var stem := Color(0.32, 0.66, 0.26)
	var h := 6.0 + stage * 18.0
	draw_line(p + Vector2(16, 28), p + Vector2(16, 28 - h), stem, 3)
	draw_line(p + Vector2(16, 26 - h * 0.5), p + Vector2(9, 22 - h * 0.6), stem, 2)
	draw_line(p + Vector2(16, 24 - h * 0.4), p + Vector2(23, 20 - h * 0.6), stem, 2)
	if stage > 0.3:
		draw_circle(p + Vector2(9, 22 - h * 0.6), 3, stem.lightened(0.2))
		draw_circle(p + Vector2(23, 20 - h * 0.6), 3, stem.lightened(0.2))
	if age >= need:
		var col: Color = info["color"]
		for o in [Vector2(16, 28 - h), Vector2(9, 22 - h * 0.6), Vector2(23, 20 - h * 0.6)]:
			draw_circle(p + o, 5, Art.OUTLINE)
			draw_circle(p + o, 4, col)

## A patched canvas tent, drawn behind a villager standing at its door.
func draw_tent(p: Vector2) -> void:
	if Art.prop(self, "tent", p + Vector2(16, 10)):
		return
	var cloth := Color(0.72, 0.66, 0.52)
	var base := p + Vector2(16, 8)
	var pts := PackedVector2Array([base + Vector2(-34, 0), base + Vector2(0, -44), base + Vector2(34, 0)])
	draw_colored_polygon(pts, Art.OUTLINE)
	draw_colored_polygon(PackedVector2Array([pts[0] + Vector2(3, -1), pts[1] + Vector2(0, 4), pts[2] + Vector2(-3, -1)]), cloth)
	draw_colored_polygon(PackedVector2Array([base + Vector2(-9, -1), base + Vector2(0, -26), base + Vector2(9, -1)]), Color(0.25, 0.18, 0.12))
	draw_rect(Rect2(base + Vector2(-26, -12), Vector2(9, 7)), cloth.darkened(0.25))
	draw_line(base + Vector2(0, -44), base + Vector2(0, -52), Art.OUTLINE, 2)
