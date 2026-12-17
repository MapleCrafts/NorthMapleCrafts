extends RefCounted
## ---------------------------------------------------------------------------
## Actors: things that move and are drawn on their own: people and animals.
## Use as  const Actors = preload("res://scripts/actors.gd")  then
## Actors.Person.new(), Actors.Customer.new(), Actors.Animal.new().
## ---------------------------------------------------------------------------

const Art = preload("res://scripts/art.gd")

## The player, a villager or a customer. Position = the feet.
class Person extends Node2D:
	var look := {"body": Color(0.25, 0.4, 0.65), "hat": Color(0.5, 0.35, 0.2), "hair": Color(0.35, 0.22, 0.12), "sprite": ""}
	var facing := Vector2i(0, 1)
	var moving := false
	var walk := 0.0
	var title := ""
	var bubble := false   # "!" over villagers you haven't talked to today
	var wants := false    # a gold "?" when they've asked for something on the market board
	var swing := 0.0      # seconds left on a sword swing (drawn as an arc)
	var tool_id := ""     # the tool being swung (hoe, can, pickaxe...)
	var tool_t := 0.0     # seconds left on that swing
	var is_player := false
	var chatting := false # a villager talking with a neighbour: a small "..." bubble
	## Where the local player stands; name tags only show within NAME_RANGE of it.
	static var focus := Vector2(-99999, -99999)
	const NAME_RANGE := 110.0

	func _process(delta: float) -> void:
		walk += delta * (11.0 if moving else 0.0)
		swing = maxf(0.0, swing - delta)
		tool_t = maxf(0.0, tool_t - delta)
		queue_redraw()

	# ---------------------------------------------------------------- tool swings
	# A swing has four beats: wind-up (arms raised, the body stretches), a very
	# fast strike (a motion smear), the impact (the head stays in the ground, the
	# body squashes) and the recovery. The body uses the work-pose columns of its
	# sheet (6 raise, 7 strike); the tool is drawn from art/held_<tool>.png,
	# turned about the hands. main.gd lands the hit at IMPACT of the swing.
	const SWING_TIME := {"hoe": 0.46, "pickaxe": 0.46, "can": 0.7, "sword": 0.3}
	const IMPACT := 0.55        # share of the swing when the head lands
	## hand positions on the 20 x 36 frame, left-facing for side views (see people.py HANDS)
	const HANDS := {"down": [Vector2(9.5, 4), Vector2(9.5, 25)], "up": [Vector2(9.5, 4), Vector2(9.5, 22)], "left": [Vector2(12.5, 5), Vector2(4, 24)]}
	const GRIP := {"hoe": Vector2(6, 19), "pickaxe": Vector2(6, 19), "sword": Vector2(4, 20), "can": Vector2(4.5, 1)}
	var tool_len := 0.46

	func start_tool(id: String) -> void:
		tool_id = id
		tool_len = SWING_TIME.get(id, 0.46)
		tool_t = tool_len

	static func swing_time(id: String) -> float:
		return SWING_TIME.get(id, 0.46)

	func _view() -> String:
		if facing.x != 0:
			return "left"
		return "up" if facing.y < 0 else "down"

	## The hands' spot on the drawn body for pose 0 (raise) or 1 (strike).
	func _hand(i: int) -> Vector2:
		var h: Vector2 = HANDS[_view()][i]
		var p := Vector2(2 * h.x - 20, 2 * h.y - 69)
		if facing.x > 0:
			p.x = -p.x
		return p

	## Where the swing is: returns [pose column, tool angle (0 = pointing up,
	## clockwise in degrees, for a left-facing view), hand blend 0..1, body squash].
	func _beat(k: float) -> Array:
		var up := 35.0
		var down := -125.0
		if tool_id == "sword":
			up = 60.0
			down = -100.0
		if k < 0.42:
			var e := 1.0 - pow(1.0 - k / 0.42, 3)
			return [6, lerpf(-20.0, up, e), 0.0, 1.0 + 0.04 * e]
		if k < IMPACT:
			var e := pow((k - 0.42) / (IMPACT - 0.42), 2)
			return [7 if e > 0.35 else 6, lerpf(up, down, e), e, 1.0]
		if k < 0.76:
			var e := (k - IMPACT) / (0.76 - IMPACT)
			return [7, down + sin(e * 20.0) * 3.0 * (1.0 - e), 1.0, 0.93 + 0.07 * e]
		var e := (k - 0.76) / 0.24
		return [7 if e < 0.6 else -1, lerpf(down, down + 40.0, e), 1.0, 1.0]

	func _draw() -> void:
		var k := 1.0 - tool_t / tool_len if tool_t > 0 and tool_id != "" else -1.0
		if k < 0:
			Art.person(self, look, facing, walk, moving)
		elif tool_id == "can":
			_draw_pour(k)
		else:
			_draw_swing(k)
		if swing > 0:
			var mid := Vector2(facing).angle()
			var ks := 1.0 - swing / 0.25
			draw_arc(Vector2(0, -16), 30, mid - 1.0 + ks * 0.6, mid + 1.0 - (1.0 - ks) * 0.6, 10, Color(1, 1, 1, 0.85 * swing / 0.25), 4)
		if title != "" and (is_player or position.distance_to(focus) < NAME_RANGE):
			Art.name_tag(self, title, -78)
		if chatting and not (bubble or wants):
			var dots := int(Time.get_ticks_msec() / 350) % 4
			draw_rect(Rect2(-9, -70, 18, 10), Color(1, 1, 1, 0.9))
			draw_rect(Rect2(-3, -60, 3, 3), Color(1, 1, 1, 0.9))
			for d in dots:
				draw_rect(Rect2(-6 + d * 5, -66, 2, 2), Color(0.25, 0.2, 0.2))
		if bubble or wants:
			var bob := sin(walk * 0.0 + Time.get_ticks_msec() / 300.0) * 1.5
			draw_circle(Vector2(0, -92 + bob), 8, Art.OUTLINE)
			draw_circle(Vector2(0, -92 + bob), 7, Color(1, 0.82, 0.3) if wants else Color(1, 0.95, 0.75))
			draw_string(ThemeDB.fallback_font, Vector2(-3.5 if wants else -2.5, -87 + bob), "?" if wants else "!", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.5, 0.2, 0.1))

	func _draw_swing(k: float) -> void:
		var b: Array = _beat(k)
		var pose: int = b[0]
		var view := _view()
		var hand := _hand(0).lerp(_hand(1), b[2])
		var ang: float = b[1]
		var behind: bool = (view == "down" and b[2] < 0.5) or (view == "up" and b[2] >= 0.5)
		if behind:
			_tool_at(hand, ang, 1.0)
		# the body stretches on the wind-up and squashes on impact (feet stay put)
		var sq: float = b[3]
		draw_set_transform(Vector2.ZERO, 0, Vector2(1.0 / sqrt(sq), sq))
		Art.person(self, look, facing, walk, false, pose)
		draw_set_transform(Vector2.ZERO)
		if not behind and pose >= 0:
			# motion smear: two fading copies trailing the strike
			if k >= 0.42 and k < IMPACT + 0.04:
				var prev: Array = _beat(maxf(0.0, k - 0.05))
				var prev2: Array = _beat(maxf(0.0, k - 0.1))
				_tool_at(hand, prev2[1], 0.18)
				_tool_at(hand, prev[1], 0.36)
			_tool_at(hand, ang, 1.0)
		elif behind and pose < 0:
			pass

	## Draws the held tool with its grip on `at`, turned by `ang` degrees
	## (a left-facing angle: mirrored for right, foreshortened up and down).
	func _tool_at(at: Vector2, ang: float, alpha: float) -> void:
		var t: Texture2D = Art.tex("held_" + tool_id)
		if t == null:
			draw_set_transform(at, deg_to_rad(ang), Vector2(0.75, 0.75))
			Art.icon(self, tool_id, Vector2.ZERO)
			draw_set_transform(Vector2.ZERO)
			return
		var view := _view()
		var rot := deg_to_rad(ang)
		var sc := Vector2(2, 2)
		if view == "left":
			if facing.x > 0:
				rot = -rot
		else:
			# seen from the front or back the swing is toward or away from us:
			# keep the tool upright or upside down and shorten it instead
			var c := cos(rot)
			rot = deg_to_rad(8.0 if view == "down" else -8.0)
			if view == "down" and c < 0:
				rot = PI - rot
			if view == "up" and c < 0:
				rot = 0.0
			sc = Vector2(2, 2 * maxf(0.45, absf(c)))
		var g: Vector2 = GRIP.get(tool_id, Vector2(t.get_width() / 2.0, t.get_height() - 2))
		draw_set_transform(at, rot, sc)
		draw_texture(t, -g, Color(1, 1, 1, alpha))
		draw_set_transform(Vector2.ZERO)

	## The watering can: lift, tip it forward while water pours, set it back.
	func _draw_pour(k: float) -> void:
		var view := _view()
		var tip := 0.0
		if k < 0.2:
			tip = 0.0
		elif k < 0.8:
			tip = minf(1.0, (k - 0.2) / 0.15)
		else:
			tip = 1.0 - (k - 0.8) / 0.2
		var hand := _hand(1) + Vector2(0, -4)
		var behind := view == "up"
		if behind:
			_can_at(hand, tip, k)
		Art.person(self, look, facing, walk, false, 7)
		if not behind:
			_can_at(hand, tip, k)

	func _can_at(at: Vector2, tip: float, k: float) -> void:
		var t: Texture2D = Art.tex("held_can")
		var dir := -1.0 if facing.x < 0 else 1.0
		var sc := Vector2(2 * dir, 2) if facing.x != 0 else Vector2(2, 2)
		var rot := tip * 0.55 * dir
		var spout := at + Vector2(dir * 26, 4 + tip * 10)
		if facing.x == 0:
			rot = 0.0
			spout = at + Vector2(14, 6 + tip * 8) * Vector2(1, -1 if facing.y < 0 else 1)
		if t:
			draw_set_transform(at, rot, sc)
			draw_texture(t, -Vector2(4.5, 1))
			draw_set_transform(Vector2.ZERO)
		if tip > 0.6 and k < 0.85:
			# a stream of drops falling from the spout to the soil
			var ground := Vector2(spout.x, 6.0 if facing.y >= 0 else -20.0)
			for i in 7:
				var f := fmod(k * 9.0 + i / 7.0, 1.0)
				var p := spout.lerp(ground, f)
				draw_rect(Rect2(p + Vector2(dir * f * 3.0, 0), Vector2(2, 3)), Color(0.55, 0.8, 1.0, 0.85))


## A shopper who walks to a shelf, decides, and leaves.
class Customer extends Person:
	var target := Vector2.ZERO
	var phase := 0      # 0 walking to the shelf, 1 browsing, 2 leaving
	var shelf := 0
	var wait := 0.0

## One of your animals, wandering in the pen. `data` is its entry in the save.
class Animal extends Node2D:
	const T := 32
	var data: Dictionary
	var pen: Rect2
	var target := Vector2.ZERO
	var pause := 0.0
	var walk := 0.0
	var left := false
	var moving := false

	func _ready() -> void:
		target = position

	func _process(delta: float) -> void:
		if pause > 0:
			pause -= delta
			moving = false
		else:
			var to := target - position
			if to.length() < 2:
				pause = randf_range(1.5, 5.0)
				target = Vector2(randf_range(pen.position.x, pen.end.x), randf_range(pen.position.y, pen.end.y)) * T
			else:
				moving = true
				left = to.x < 0
				position += to.normalized() * 22.0 * delta
		walk += delta * (8.0 if moving else 0.0)
		queue_redraw()

	func _draw() -> void:
		Art.animal(self, data["kind"], left, walk)
		if position.distance_to(Person.focus) < Person.NAME_RANGE:
			Art.name_tag(self, data["name"], Art.animal_top(data["kind"]))
		var ready: Array = data["ready"]
		if ready.size() > 0:
			draw_circle(Vector2(0, -58), 13, Art.OUTLINE)
			draw_circle(Vector2(0, -58), 12, Color(1, 0.97, 0.85))
			draw_set_transform(Vector2(0, -58), 0, Vector2(0.6, 0.6))
			Art.icon(self, ready[0], Vector2.ZERO)
			draw_set_transform(Vector2.ZERO)
		elif not data["petted"]:
			draw_circle(Vector2(0, -52), 6, Color(1, 0.6, 0.65, 0.85))
