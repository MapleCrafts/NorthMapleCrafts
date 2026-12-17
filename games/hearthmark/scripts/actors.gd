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

	func _draw() -> void:
		Art.person(self, look, facing, walk, moving)
		if swing > 0:
			var mid := Vector2(facing).angle()
			var k := 1.0 - swing / 0.25
			draw_arc(Vector2(0, -16), 30, mid - 1.0 + k * 0.6, mid + 1.0 - (1.0 - k) * 0.6, 10, Color(1, 1, 1, 0.85 * swing / 0.25), 4)
		if tool_t > 0 and tool_id != "":
			var k := 1.0 - tool_t / 0.22
			var side := Vector2(facing)
			var flip := -1.0 if facing.x < 0 else 1.0
			var ang := (-1.3 + k * 1.9) * flip
			draw_set_transform(Vector2(0, -20) + side * (10 + 8 * k), ang, Vector2(0.75, 0.75))
			Art.icon(self, tool_id, Vector2.ZERO)
			draw_set_transform(Vector2.ZERO)
		if title != "" and (is_player or position.distance_to(focus) < NAME_RANGE):
			Art.name_tag(self, title, -78)
		if chatting and not (bubble or wants):
			var dots := int(Time.get_ticks_msec() / 350) % 4
			draw_rect(Rect2(-9, -70, 18, 10), Color(1, 1, 1, 0.9))
			draw_rect(Rect2(-3, -60, 3, 3), Color(1, 1, 1, 0.9))
			for k in dots:
				draw_rect(Rect2(-6 + k * 5, -66, 2, 2), Color(0.25, 0.2, 0.2))
		if bubble or wants:
			var bob := sin(walk * 0.0 + Time.get_ticks_msec() / 300.0) * 1.5
			draw_circle(Vector2(0, -92 + bob), 8, Art.OUTLINE)
			draw_circle(Vector2(0, -92 + bob), 7, Color(1, 0.82, 0.3) if wants else Color(1, 0.95, 0.75))
			draw_string(ThemeDB.fallback_font, Vector2(-3.5 if wants else -2.5, -87 + bob), "?" if wants else "!", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.5, 0.2, 0.1))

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
			Art.name_tag(self, data["name"], -38)
		var ready: Array = data["ready"]
		if ready.size() > 0:
			draw_circle(Vector2(0, -58), 13, Art.OUTLINE)
			draw_circle(Vector2(0, -58), 12, Color(1, 0.97, 0.85))
			draw_set_transform(Vector2(0, -58), 0, Vector2(0.6, 0.6))
			Art.icon(self, ready[0], Vector2.ZERO)
			draw_set_transform(Vector2.ZERO)
		elif not data["petted"]:
			draw_circle(Vector2(0, -52), 6, Color(1, 0.6, 0.65, 0.85))
