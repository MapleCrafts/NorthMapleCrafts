extends Node2D
## ---------------------------------------------------------------------------
## Ambient life: small moving things that make the town feel alive. Nothing
## here changes the game. main.gd makes two of these:
##   layer = "ground": grass blades that sway in the wind (under everyone)
##   layer = "air":    butterflies, birds overhead, falling leaves, chimney and
##                     forge smoke, fireflies on summer nights (over everyone)
## Only what is on screen is drawn, so it stays cheap.
## ---------------------------------------------------------------------------

const T := 32

var game              # main.gd
var layer := "ground"
var time := 0.0
var wind := 0.0       # 0 calm .. 1 gusty, drifts slowly
var butterflies := [] # {p, v, c, flap}
var birds := []       # {p, v, n}  a small flock crossing the sky
var leaves := []      # {p, v, life, c, spin}
var smoke := []       # {p, life, size}
var flies := []       # fireflies {p, phase}
var bird_timer := 6.0

func _process(delta: float) -> void:
	time += delta
	wind = 0.5 + 0.35 * sin(time * 0.21) + 0.15 * sin(time * 0.73)
	if layer == "air":
		update_air(delta)
	queue_redraw()

## The part of the world on screen, in world pixels.
func view() -> Rect2:
	var inv := get_viewport().get_canvas_transform().affine_inverse()
	var r := Rect2(inv * Vector2.ZERO, inv.basis_xform(get_viewport_rect().size))
	return r.grow(48)

func outdoors() -> bool:
	return game != null and not game.in_title and not game.gs.s.is_empty() and not game.indoors() and not game.in_delve()

func minutes() -> int:
	return int(game.gs.s["minutes"])

func season() -> int:
	return int(game.gs.s["season"])

func raining() -> bool:
	return bool(game.gs.s["rain"])

func daytime() -> bool:
	return minutes() >= 400 and minutes() < 1110

# ------------------------------------------------------------------ the air layer

func update_air(delta: float) -> void:
	if not outdoors():
		return
	var v := view()
	var gust := 18.0 + wind * 30.0
	# butterflies: spring and summer days, not in rain
	var want := 7 if daytime() and season() < 2 and not raining() else 0
	while butterflies.size() < want:
		var cols := [Color(1, 0.95, 0.7), Color(1, 0.75, 0.35), Color(0.75, 0.85, 1.0), Color(1, 1, 1)]
		butterflies.append({"p": v.position + Vector2(randf() * v.size.x, randf() * v.size.y), "v": Vector2.ZERO,
			"c": cols[randi() % cols.size()], "flap": randf() * TAU, "aim": Vector2.ZERO, "t": 0.0})
	while butterflies.size() > want:
		butterflies.pop_back()
	for b in butterflies:
		b["t"] -= delta
		if b["t"] <= 0 or not v.has_point(b["p"]):
			b["aim"] = b["p"] + Vector2(randf_range(-120, 120), randf_range(-80, 80))
			if not v.has_point(b["p"]):
				b["p"] = v.position + Vector2(randf() * v.size.x, randf() * v.size.y)
			b["t"] = randf_range(1.5, 4.0)
		var to: Vector2 = b["aim"] - b["p"]
		b["v"] = b["v"].lerp(to.normalized() * 34.0 + Vector2(0, sin(time * 6.0 + b["flap"]) * 22.0), delta * 2.0)
		b["p"] += b["v"] * delta
		b["flap"] += delta * 14.0
	# a flock crosses the sky now and then
	bird_timer -= delta
	if bird_timer <= 0 and daytime() and not raining():
		bird_timer = randf_range(14, 30)
		var from_left := randf() < 0.5
		var start := Vector2(v.position.x - 40 if from_left else v.end.x + 40, v.position.y + randf_range(0.1, 0.5) * v.size.y)
		birds.append({"p": start, "v": Vector2(70 if from_left else -70, randf_range(-12, 6)), "n": randi_range(3, 6)})
	for f in birds:
		f["p"] += f["v"] * delta
	birds = birds.filter(func(f): return v.grow(200).has_point(f["p"]))
	# leaves: autumn always, a few in summer wind
	var leaf_rate := 3.0 if season() == 2 else (0.5 if season() == 1 else 0.0)
	if randf() < leaf_rate * delta * (0.5 + wind):
		var trees: Array = game.world.trees
		var near := trees.filter(func(t): return v.has_point(Vector2(t) * T))
		if near.size() > 0:
			var t: Vector2i = near[randi() % near.size()]
			var cols := [Color(0.85, 0.45, 0.15), Color(0.9, 0.7, 0.2), Color(0.7, 0.3, 0.12)] if season() == 2 else [Color(0.4, 0.6, 0.25)]
			leaves.append({"p": Vector2(t) * T + Vector2(randf_range(-14, 46), randf_range(-60, -20)), "v": Vector2(gust * 0.4, 18),
				"life": randf_range(4, 7), "c": cols[randi() % cols.size()], "spin": randf() * TAU})
	for l in leaves:
		l["life"] -= delta
		l["spin"] += delta * 3.0
		l["p"] += Vector2(gust * 0.5 + sin(l["spin"]) * 16.0, 16.0 + cos(l["spin"] * 1.3) * 8.0) * delta
	leaves = leaves.filter(func(l): return l["life"] > 0)
	# smoke from chimneys and the forge, thicker in the morning and evening
	var puff_rate := 1.6 if (minutes() < 600 or minutes() > 1020) else 0.7
	for src in smoke_sources():
		if v.has_point(src) and randf() < puff_rate * delta:
			smoke.append({"p": src + Vector2(randf_range(-2, 2), 0), "life": 3.5, "size": randf_range(3, 5)})
	for s in smoke:
		s["life"] -= delta
		s["p"] += Vector2(gust * 0.35 + sin(time + s["size"]) * 3.0, -14.0) * delta
		s["size"] += delta * 2.2
	smoke = smoke.filter(func(s): return s["life"] > 0)
	# fireflies on warm nights
	var want_flies := 14 if season() < 2 and minutes() >= 1170 and not raining() else 0
	while flies.size() < want_flies:
		flies.append({"p": v.position + Vector2(randf() * v.size.x, randf() * v.size.y), "phase": randf() * TAU})
	while flies.size() > want_flies:
		flies.pop_back()
	for f in flies:
		f["phase"] += delta
		f["p"] += Vector2(sin(f["phase"] * 0.7) * 10.0, cos(f["phase"] * 0.9) * 8.0) * delta
		if not v.has_point(f["p"]):
			f["p"] = v.position + Vector2(randf() * v.size.x, randf() * v.size.y)

var _sources := []
## Where smoke rises: the forge, and above each building's roof (right of centre).
func smoke_sources() -> Array:
	if _sources.is_empty() and game != null:
		for p in game.world.props:
			if p["type"] == "forge":
				_sources.append(Vector2(p["tile"]) * T + Vector2(22, -26))
		for b in game.world.buildings:
			var r: Rect2i = b["rect"]
			if r.position.x >= game.world.OUT_W or "Barn" in b["name"]:
				continue
			var top := chimney_top(b)
			if top != Vector2.ZERO:
				_sources.append(top)
	return _sources

## The top of a building's chimney: the highest opaque pixels of its picture
## (the art guide puts the chimney 8 px above the roof).
func chimney_top(b: Dictionary) -> Vector2:
	var Art = load("res://scripts/art.gd")
	var t: Texture2D = Art.tex("building_" + Art.slug(b["name"]))
	if t == null:
		return Vector2.ZERO
	var img := t.get_image()
	if img == null:
		return Vector2.ZERO
	if img.is_compressed():
		img.decompress()
	var r: Rect2i = b["rect"]
	var w := img.get_width()
	var h := img.get_height()
	for y in mini(h, 40):
		var xs := []
		for x in w:
			if img.get_pixel(x, y).a > 0.5:
				xs.append(x)
		if xs.size() > 0:
			var cx: float = (xs[0] + xs[-1]) / 2.0
			var foot := Vector2(r.position.x + r.size.x / 2.0, r.end.y) * T
			return foot + Vector2((cx - w / 2.0) * 2.0, -(h - y) * 2.0 + 2.0)
	return Vector2.ZERO

func draw_air() -> void:
	for b in butterflies:
		var p: Vector2 = b["p"]
		var w := absf(sin(b["flap"])) * 4.0 + 1.5
		draw_rect(Rect2(p.x - w, p.y - 2, w, 3), b["c"])
		draw_rect(Rect2(p.x + 1, p.y - 2, w, 3), b["c"])
		draw_rect(Rect2(p.x, p.y - 1, 1, 3), Color(0.2, 0.15, 0.1))
	for f in birds:
		for i in f["n"]:
			var off := Vector2(-signf(f["v"].x) * (i * 11 + (i % 2) * 4), (i % 2) * 7 + i * 2)
			var p: Vector2 = f["p"] + off
			var up := sin(time * 9.0 + i) > 0
			var dy := -2.0 if up else 1.0
			draw_line(p + Vector2(-4, dy), p, Color(0.15, 0.13, 0.15, 0.85), 1.5)
			draw_line(p, p + Vector2(4, dy), Color(0.15, 0.13, 0.15, 0.85), 1.5)
	for l in leaves:
		var c: Color = l["c"]
		c.a = clampf(l["life"], 0.0, 1.0)
		var s := 2.0 + absf(sin(l["spin"])) * 2.0
		draw_rect(Rect2(l["p"], Vector2(s, 2)), c)
	for s in smoke:
		var a: float = clampf(s["life"] / 3.5, 0.0, 1.0) * 0.32
		draw_circle(s["p"], s["size"], Color(0.85, 0.85, 0.88, a))
	for f in flies:
		var glow := 0.5 + 0.5 * sin(f["phase"] * 3.0)
		draw_circle(f["p"], 3.0, Color(1, 0.95, 0.4, 0.18 * glow))
		draw_rect(Rect2(f["p"] - Vector2(1, 1), Vector2(2, 2)), Color(1, 1, 0.6, 0.9 * glow))

# ------------------------------------------------------------------ the ground layer

## A few blades of grass on some grass tiles, bending with the wind.
func draw_ground() -> void:
	if season() == 3:
		return   # under snow
	var w = game.world
	var v := view()
	var x0 := maxi(0, int(v.position.x / T))
	var y0 := maxi(0, int(v.position.y / T))
	var x1 := mini(w.OUT_W - 1, int(v.end.x / T))
	var y1 := mini(w.H - 1, int(v.end.y / T))
	var dark: Color = [Color(0.27, 0.45, 0.2), Color(0.3, 0.47, 0.19), Color(0.5, 0.46, 0.2), Color.WHITE][season()]
	var light: Color = [Color(0.48, 0.68, 0.3), Color(0.52, 0.7, 0.28), Color(0.72, 0.62, 0.3), Color.WHITE][season()]
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var h: int = w.hash2(x, y)
			if h % 3 != 0:
				continue
			var t := Vector2i(x, y)
			if not w.get_g(t) in w.GREEN or w.is_solid(t):
				continue
			var base := Vector2(x * T + 4 + h % 22, y * T + 10 + (h / 7) % 18)
			var bend := sin(time * 1.6 + x * 0.45 + y * 0.2) * (1.0 + wind * 2.2) + wind * 1.2
			for k in 3:
				var b := base + Vector2(k * 3 - 3, 0)
				var tall := 5.0 + ((h >> (k + 2)) % 3)
				draw_line(b, b + Vector2(bend * (0.7 + k * 0.2), -tall), dark if k != 1 else light, 2.0)

func _draw() -> void:
	if not outdoors():
		return
	if layer == "air":
		draw_air()
	else:
		draw_ground()
