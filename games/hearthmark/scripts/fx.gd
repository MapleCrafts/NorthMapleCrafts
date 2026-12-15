extends Node2D
## ---------------------------------------------------------------------------
## FX: small effects that make actions feel solid. Nothing here changes the
## game; main.gd calls these after (or while) an action happens.
##   burst(pos, colors, n, speed)   bits that fly out and fall (dirt, chips, leaves)
##   sparkle(pos, color)            a ring of twinkles (harvest, crafting done)
##   float_text(pos, text, color)   words that drift up and fade ("+2 Wheat")
##   splash(pos)                    water drops
## ---------------------------------------------------------------------------

var bits := []    # {p, v, c, life, max, size, grav}
var texts := []   # {p, text, c, life}

func _process(delta: float) -> void:
	for b in bits:
		b["life"] -= delta
		b["v"].y += b["grav"] * delta
		b["p"] += b["v"] * delta
	bits = bits.filter(func(b): return b["life"] > 0)
	for t in texts:
		t["life"] -= delta
		t["p"].y -= 26.0 * delta
	texts = texts.filter(func(t): return t["life"] > 0)
	if bits.size() > 0 or texts.size() > 0 or _was_busy:
		queue_redraw()
	_was_busy = bits.size() > 0 or texts.size() > 0

var _was_busy := false

func burst(pos: Vector2, colors: Array, n: int = 8, speed: float = 90.0, grav: float = 380.0, size: float = 3.0) -> void:
	for i in n:
		var a := randf_range(PI * 1.05, PI * 1.95)   # mostly upward
		var v := Vector2(cos(a), sin(a)) * randf_range(speed * 0.4, speed)
		var life := randf_range(0.35, 0.6)
		bits.append({"p": pos + Vector2(randf_range(-6, 6), randf_range(-4, 4)), "v": v, "c": colors[i % colors.size()],
			"life": life, "max": life, "size": size * randf_range(0.7, 1.2), "grav": grav})

func splash(pos: Vector2) -> void:
	burst(pos, [Color(0.6, 0.8, 1.0), Color(0.8, 0.92, 1.0)], 10, 80.0, 420.0, 2.5)

func sparkle(pos: Vector2, color: Color = Color(1, 0.95, 0.6)) -> void:
	for i in 10:
		var a := TAU * i / 10.0
		var life := 0.55
		bits.append({"p": pos, "v": Vector2(cos(a), sin(a)) * 60.0, "c": color, "life": life, "max": life, "size": 2.5, "grav": 0.0})

func float_text(pos: Vector2, text: String, color: Color = Color.WHITE) -> void:
	# stack new words above older ones at the same spot
	for t in texts:
		if t["p"].distance_to(pos) < 20:
			pos.y -= 16
	texts.append({"p": pos, "text": text, "c": color, "life": 1.4})
	if texts.size() > 8:
		texts.pop_front()

func _draw() -> void:
	for b in bits:
		var k: float = b["life"] / b["max"]
		var c: Color = b["c"]
		c.a = clampf(k * 1.6, 0.0, 1.0)
		var s: float = b["size"]
		draw_rect(Rect2(b["p"] - Vector2(s, s) / 2.0, Vector2(s, s)), c)
	var font := ThemeDB.fallback_font
	for t in texts:
		var a := clampf(t["life"] / 0.5, 0.0, 1.0)
		var w := font.get_string_size(t["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		var p: Vector2 = t["p"] - Vector2(w / 2.0, 0)
		draw_string_outline(font, p, t["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 4, Color(0.1, 0.07, 0.05, a))
		var c: Color = t["c"]
		c.a = a
		draw_string(font, p, t["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, c)
