extends Node2D
## ---------------------------------------------------------------------------
## Delve: the Old Town under the well. Floors are made fresh each time you go
## down: stone rooms with pillars, ore rocks, Hollows and rust-moths, and a
## ladder to the next floor. Every 5th floor holds an old shopfront (lore).
##
## The delve runs on each player's own machine (monsters are local), and loot
## goes into the shared pack through game.do("loot", ...), so it works in co-op.
## It lives in an unused corner of the map (RECT) that's otherwise empty.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const Art = preload("res://scripts/art.gd")
const T := 32
const RECT := Rect2i(110, 26, 22, 18)   # where floors are built, in map tiles
const MAX_FLOOR := 15
const MAX_HP := 100

## A monster. kind: "hollow" (slow, tough) or "moth" (fast, fragile).
class Monster extends Node2D:
	var kind := "hollow"
	var hp := 30
	var speed := 40.0
	var damage := 8
	var cooldown := 0.0
	var hurt := 0.0
	var anim := 0.0

	func _process(delta: float) -> void:
		anim += delta
		hurt = maxf(0.0, hurt - delta)
		queue_redraw()

	func _draw() -> void:
		var flash := Color(1, 0.6, 0.6) if hurt > 0 else Color.WHITE
		var t: Texture2D = Art.tex(kind)
		if t:
			Art.shadow(self, Vector2.ZERO, 12 if kind == "hollow" else 7)
			var fw := 16
			var lift := 0.0 if kind == "hollow" else -10.0 - sin(anim * 3.0) * 3.0
			Art.draw2x(self, t, Vector2(0, lift), fw, int(anim * (3.0 if kind == "hollow" else 10.0)) % 2, 0, 0, false, flash)
			return
		if kind == "hollow":
			Art.shadow(self, Vector2.ZERO, 12)
			var bob := sin(anim * 4.0) * 1.5
			draw_rect(Rect2(-11, -30 + bob, 22, 30), Art.OUTLINE)
			draw_rect(Rect2(-10, -29 + bob, 20, 28), Color(0.28, 0.27, 0.33) * flash)
			draw_rect(Rect2(-7, -22 + bob, 4, 3), Color(0.6, 0.95, 0.85))
			draw_rect(Rect2(3, -22 + bob, 4, 3), Color(0.6, 0.95, 0.85))
		else:
			var flap := absf(sin(anim * 14.0)) * 8.0
			Art.shadow(self, Vector2.ZERO, 6)
			draw_colored_polygon(PackedVector2Array([Vector2(0, -18), Vector2(-6 - flap, -26), Vector2(-4, -12)]), Color(0.85, 0.45, 0.2) * flash)
			draw_colored_polygon(PackedVector2Array([Vector2(0, -18), Vector2(6 + flap, -26), Vector2(4, -12)]), Color(0.85, 0.45, 0.2) * flash)
			draw_circle(Vector2(0, -18), 4, Art.OUTLINE)

var game                 # main.gd
var active := false
var floor_n := 0
var hp := MAX_HP
var invulnerable := 0.0
var walls := {}          # Vector2i -> true
var rocks := {}          # Vector2i -> "ore" | "coal"
var ladder_up := Vector2i.ZERO
var ladder_down := Vector2i.ZERO
var shopfront := Vector2i(-1, -1)
var monsters: Array = []
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	rng.randomize()
	z_index = 0

# ============================================================ floors

func enter(n: int) -> void:
	active = true
	floor_n = n
	build_floor()
	visible = true
	queue_redraw()

func leave() -> void:
	active = false
	visible = false
	for m in monsters:
		m.queue_free()
	monsters.clear()

func inner() -> Rect2i:
	return RECT.grow(-1)

func build_floor() -> void:
	for m in monsters:
		m.queue_free()
	monsters.clear()
	for attempt in 30:
		walls.clear()
		rocks.clear()
		for y in range(RECT.position.y, RECT.end.y):
			for x in range(RECT.position.x, RECT.end.x):
				var t := Vector2i(x, y)
				if not inner().has_point(t) or rng.randf() < 0.12:
					walls[t] = true
		ladder_up = inner().position + Vector2i(1, 1)
		ladder_down = inner().end - Vector2i(2 + rng.randi_range(0, 6), 2 + rng.randi_range(0, 4))
		for t in [ladder_up, ladder_down, ladder_up + Vector2i(0, 1), ladder_up + Vector2i(1, 0)]:
			walls.erase(t)
		if reachable(ladder_up).has(ladder_down):
			break
	var open := reachable(ladder_up).keys()
	open.erase(ladder_up)
	open.erase(ladder_down)
	open.shuffle()
	shopfront = Vector2i(-1, -1)
	if floor_n % 5 == 0 and open.size() > 0:
		shopfront = open.pop_back()
	for i in mini(10 + floor_n, open.size() / 3):
		var rt: Vector2i = open.pop_back()
		if rt.distance_to(ladder_up) < 2.5 or rt.distance_to(ladder_down) < 1.5:
			continue   # keep the ladders clear
		rocks[rt] = "coal" if rng.randf() < 0.3 else "ore"
	for i in mini(2 + floor_n / 2, 10):
		if open.is_empty():
			break
		var t: Vector2i = open.pop_back()
		if t.distance_to(ladder_up) < 5:
			continue
		spawn_monster(t, "moth" if rng.randf() < 0.35 else "hollow")

## Every floor tile you can walk to from `from`.
func reachable(from: Vector2i) -> Dictionary:
	var seen := {from: true}
	var todo := [from]
	while not todo.is_empty():
		var t: Vector2i = todo.pop_back()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = t + d
			if inner().has_point(n) and not walls.has(n) and not seen.has(n):
				seen[n] = true
				todo.append(n)
	return seen

func spawn_monster(t: Vector2i, kind: String) -> void:
	var m := Monster.new()
	m.kind = kind
	var tough := 1.0 + floor_n * 0.12
	if kind == "hollow":
		m.hp = int(30 * tough)
		m.speed = 42.0
		m.damage = int(8 * tough)
	else:
		m.hp = int(14 * tough)
		m.speed = 78.0
		m.damage = int(5 * tough)
	m.position = Vector2(t) * T + Vector2(16, 26)
	m.z_index = 1
	add_child(m)
	monsters.append(m)

func blocks(t: Vector2i) -> bool:
	return walls.has(t) or rocks.has(t) or not RECT.has_point(t)

# ============================================================ every frame

func _process(delta: float) -> void:
	if not active or game.menu.is_open():
		return
	invulnerable = maxf(0.0, invulnerable - delta)
	var pp: Vector2 = game.player.position
	for m in monsters:
		m.cooldown = maxf(0.0, m.cooldown - delta)
		var to: Vector2 = pp - m.position
		if to.length() < 22:
			if m.cooldown <= 0 and invulnerable <= 0:
				hurt_player(m.damage, to.normalized())
				m.cooldown = 1.0
		elif to.length() < 7 * T:
			var step: Vector2 = to.normalized() * m.speed * delta
			var next: Vector2 = m.position + step
			if not blocks(Vector2i(floor(next.x / T), floor((next.y - 4) / T))) or m.kind == "moth":
				m.position = next

func hurt_player(n: int, dir: Vector2) -> void:
	hp -= n
	invulnerable = 0.6
	var push: Vector2 = game.player.position + dir * 18
	if not game.blocked(push):
		game.player.position = push
	if hp <= 0:
		game.delve_defeat()

## Swing the sword in front of the player.
func attack(power: int) -> void:
	var spot: Vector2 = game.player.position + Vector2(game.player.facing) * 26 + Vector2(0, -8)
	for m in monsters.duplicate():
		if m.position.distance_to(spot) < 34:
			m.hp -= power
			m.hurt = 0.2
			m.position += Vector2(game.player.facing) * 20
			if m.hp <= 0:
				monsters.erase(m)
				m.queue_free()
				var drop := "old_coin" if rng.randf() < 0.15 + floor_n * 0.01 else "hollow_dust"
				game.do("loot", {"item": drop, "n": 1, "xp": 8})
				game.toast("The %s crumbles. You found %s." % ["Hollow" if m.kind == "hollow" else "rust-moth", Data.ITEMS[drop]["name"].to_lower()])

## Break a rock with the pickaxe. Deeper floors give more.
func mine(t: Vector2i) -> bool:
	if not rocks.has(t):
		return false
	var id := "coal" if rocks[t] == "coal" else "iron_ore"
	rocks.erase(t)
	game.do("loot", {"item": id, "n": 1 + floor_n / 4, "xp": 6, "grit": 4})
	queue_redraw()
	return true

func area_name() -> String:
	return "The Old Town, floor %d" % floor_n

# ============================================================ drawing

func _draw() -> void:
	if not active:
		return
	# darkness all around, so the town above never shows at the edges
	draw_rect(Rect2(Vector2(RECT.position - Vector2i(30, 20)) * T, Vector2(RECT.size + Vector2i(60, 40)) * T), Color(0.05, 0.04, 0.06))
	var ft: Texture2D = Art.tex("tile_delve_floor")
	var wt: Texture2D = Art.tex("tile_delve_wall")
	for y in range(RECT.position.y, RECT.end.y):
		for x in range(RECT.position.x, RECT.end.x):
			var t := Vector2i(x, y)
			var p := Vector2(t) * T
			if ft and wt:
				var tt: Texture2D = wt if walls.has(t) else ft
				draw_texture_rect_region(tt, Rect2(p, Vector2(T, T)), Rect2(((x * 7 + y * 13) % Art.frames(tt, 16)) * 16, 0, 16, 16))
				continue
			var v := ((x * 7 + y * 13) % 5) * 0.012
			draw_rect(Rect2(p, Vector2(T, T)), Color(0.24 + v, 0.22 + v, 0.26 + v))
			if walls.has(t):
				draw_rect(Rect2(p, Vector2(T, T)), Color(0.12, 0.1, 0.13))
				draw_rect(Rect2(p.x, p.y, T, 6), Color(0.3, 0.27, 0.3))
			elif (x + y) % 3 == 0:
				draw_rect(Rect2(p.x + 4, p.y + 4, 24, 24), Color(1, 1, 1, 0.02))
	for t in rocks:
		Art.rock(self, Vector2(t) * T, rocks[t])
	draw_ladder(ladder_up, "Up")
	draw_ladder(ladder_down, "Down" if floor_n < MAX_FLOOR else "Sealed")
	if shopfront.x >= 0 and Art.prop(self, "shopfront", Vector2(shopfront) * T + Vector2(16, 32)):
		pass
	elif shopfront.x >= 0:
		var p := Vector2(shopfront) * T
		draw_rect(Rect2(p.x - 8, p.y - 24, 48, 52), Art.OUTLINE)
		draw_rect(Rect2(p.x - 6, p.y - 22, 44, 48), Color(0.4, 0.3, 0.22))
		draw_rect(Rect2(p.x + 6, p.y + 2, 20, 24), Color(0.15, 0.1, 0.08))
		draw_circle(p + Vector2(16, -12), 6, Color(0.95, 0.75, 0.35))

func draw_ladder(t: Vector2i, label: String) -> void:
	var p := Vector2(t) * T
	if Art.prop(self, "ladder", p + Vector2(16, 32)):
		draw_string(ThemeDB.fallback_font, p + Vector2(2, -4), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
		return
	draw_rect(Rect2(p.x + 6, p.y, 4, 32), Color(0.55, 0.38, 0.2))
	draw_rect(Rect2(p.x + 22, p.y, 4, 32), Color(0.55, 0.38, 0.2))
	for i in 4:
		draw_rect(Rect2(p.x + 6, p.y + 4 + i * 8, 20, 3), Color(0.55, 0.38, 0.2))
	draw_string(ThemeDB.fallback_font, p + Vector2(2, -4), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
