extends Node2D
## ---------------------------------------------------------------------------
## The Old Town: the first Hearthmark, buried under the well. It is a row of
## twelve buried streets (Data.STREETS). Each street runs left to right: you
## climb in at the left, dig through rubble, fight Hollows and rust-moths, and
## leave by the far end. Some far ends are blocked (Data.GATES) until a trade
## opens them with goods. Each street has an old lantern; relight it with coal
## and the well can take you straight there.
##
## The street runs on each player's own machine (monsters are local); loot and
## progress go through game.do(...), so it works in co-op.
## It lives in an unused corner of the map (RECT).
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const Art = preload("res://scripts/art.gd")
const T := 32
const RECT := Rect2i(200, 26, 22, 18)   # where streets are built, in map tiles
const MAX_FLOOR := 12                    # streets (kept as "floor" in code for short)
const MAX_HP := 100
const STREET_TOP := 30                   # first walkable row
const STREET_BOTTOM := 39                # last walkable row

## A monster. kind: "hollow" (slow, tough) or "moth" (fast, fragile).
class Monster extends Node2D:
	var kind := "hollow"
	var hp := 30
	var speed := 40.0
	var damage := 8
	var cooldown := 0.0
	var hurt := 0.0
	var stun := 0.0
	var anim := 0.0

	func _process(delta: float) -> void:
		anim += delta
		hurt = maxf(0.0, hurt - delta)
		stun = maxf(0.0, stun - delta)
		queue_redraw()

	func _draw() -> void:
		var flash := Color(1, 0.6, 0.6) if hurt > 0 else (Color(0.7, 0.8, 1.0) if stun > 0 else Color.WHITE)
		var t: Texture2D = Art.tex(kind)
		if t:
			Art.shadow(self, Vector2.ZERO, 12 if kind == "hollow" else 7)
			var lift := 0.0 if kind == "hollow" else -10.0 - sin(anim * 3.0) * 3.0
			lift = roundf(lift / 2.0) * 2.0   # whole art pixels
			Art.draw2x(self, t, Vector2(0, lift), 16, 0 if stun > 0 else int(anim * (5.0 if kind == "hollow" else 10.0)) % Art.frames(t, 16), 0, 0, false, flash)
			return
		if kind == "hollow":
			Art.shadow(self, Vector2.ZERO, 12)
			draw_rect(Rect2(-11, -30, 22, 30), Art.OUTLINE)
			draw_rect(Rect2(-10, -29, 20, 28), Color(0.28, 0.27, 0.33) * flash)
		else:
			Art.shadow(self, Vector2.ZERO, 6)
			draw_circle(Vector2(0, -18), 6, Color(0.85, 0.45, 0.2) * flash)

var game                 # main.gd
var active := false
var floor_n := 0         # the street number, 1-12
var hp := MAX_HP
var invulnerable := 0.0
var walls := {}          # Vector2i -> true
var rocks := {}          # Vector2i -> "ore" | "coal" | "stone" | "strayheart" | "coldstar"
var rock_hits := {}      # Vector2i -> damage so far (see Data.ROCK_HP)
var hidden_ore := {}     # Vector2i -> true for plain-looking rubble with ore inside
var ladder_up := Vector2i.ZERO
var ladder_down := Vector2i.ZERO   # the far end: stair, gate or sealed door
var lantern := Vector2i.ZERO
var shopfront := Vector2i(-1, -1)
var flare_left := 0.0
var monsters: Array = []
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	rng.randomize()
	z_index = 0

# ============================================================ streets

func enter(n: int) -> void:
	active = true
	floor_n = n
	build_floor()
	visible = true
	queue_redraw()

func leave() -> void:
	active = false
	visible = false
	flare_left = 0.0
	for m in monsters:
		m.queue_free()
	monsters.clear()

func inner() -> Rect2i:
	return Rect2i(RECT.position.x + 1, STREET_TOP, RECT.size.x - 2, STREET_BOTTOM - STREET_TOP + 1)

func street_name() -> String:
	return Data.STREETS[clampi(floor_n - 1, 0, Data.STREETS.size() - 1)]

## What blocks the far end: "" (open stair), "gate" or "sealed".
func far_end() -> String:
	if floor_n >= MAX_FLOOR:
		return "sealed"
	if Data.GATES.has(floor_n) and not game.gs.s["gates"].has(floor_n):
		return "gate"
	return ""

func build_floor() -> void:
	for m in monsters:
		m.queue_free()
	monsters.clear()
	var mid := (STREET_TOP + STREET_BOTTOM) / 2
	ladder_up = Vector2i(RECT.position.x + 1, mid)
	ladder_down = Vector2i(RECT.end.x - 2, mid)
	lantern = Vector2i(RECT.position.x + 3, STREET_TOP)
	for attempt in 30:
		walls.clear()
		rocks.clear()
		rock_hits.clear()
		hidden_ore.clear()
		for y in range(RECT.position.y, RECT.end.y):
			for x in range(RECT.position.x, RECT.end.x):
				var t := Vector2i(x, y)
				if not inner().has_point(t):
					walls[t] = true      # house fronts above, cellar walls below
				elif rng.randf() < 0.08 and absi(x - ladder_up.x) > 2 and absi(x - ladder_down.x) > 1:
					walls[t] = true      # fallen masonry
		walls.erase(lantern)
		if reachable(ladder_up).has(ladder_down):
			break
	var open := reachable(ladder_up).keys()
	for t in [ladder_up, ladder_down, lantern, lantern + Vector2i(0, 1)]:
		open.erase(t)
	open.shuffle()
	shopfront = Vector2i(-1, -1)
	if screens_has_shopfront():
		shopfront = Vector2i(RECT.position.x + 10 + rng.randi_range(0, 4), RECT.position.y + 3)
	# rubble: plenty of it, some with ore or coal showing, some hiding ore
	for i in mini(26 + floor_n * 2, open.size() / 2):
		var rt: Vector2i = open.pop_back()
		if rt.distance_to(ladder_up) < 2.5 or rt.distance_to(ladder_down) < 1.5:
			continue
		var r := rng.randf()
		rocks[rt] = "ore" if r < 0.18 else ("coal" if r < 0.32 else "stone")
		# the deep ores: Strayheart from street 6, Coldstar (rarer) from street 9
		if floor_n >= 6 and rng.randf() < 0.025 + (floor_n - 6) * 0.006:
			rocks[rt] = "strayheart"
		if floor_n >= 9 and rng.randf() < 0.008 + (floor_n - 9) * 0.004:
			rocks[rt] = "coldstar"
		if rocks[rt] == "stone" and rng.randf() < 0.15 + floor_n * 0.01:
			hidden_ore[rt] = true
	for i in mini(2 + floor_n / 2, 9):
		if open.is_empty():
			break
		var t: Vector2i = open.pop_back()
		if t.distance_to(ladder_up) < 6:
			continue
		spawn_monster(t, "moth" if rng.randf() < 0.35 else "hollow")

## Streets with an old shopfront to read (Screens.SHOPFRONTS).
func screens_has_shopfront() -> bool:
	return floor_n in [3, 5, 7, 9, 12]

## Every floor tile you can walk to from `from`, ignoring rubble (it can be dug).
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
	var tough := 1.0 + floor_n * 0.15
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
	return walls.has(t) or rocks.has(t) or not RECT.has_point(t) or t == lantern or t == shopfront

# ============================================================ every frame

func _process(delta: float) -> void:
	if not active or game.ui_busy():
		return
	invulnerable = maxf(0.0, invulnerable - delta)
	if flare_left > 0:
		flare_left = maxf(0.0, flare_left - delta)
		queue_redraw()
	var pp: Vector2 = game.player.position
	for m in monsters:
		m.cooldown = maxf(0.0, m.cooldown - delta)
		if m.stun > 0:
			continue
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
	game.sfx.play("hurt")
	game.add_shake(0.5)
	game.fx.burst(game.player.position + Vector2(0, -20), [Color(1, 0.4, 0.35), Color(1, 0.8, 0.7)], 6, 70.0)
	var push: Vector2 = game.player.position + dir * 18
	if not game.blocked(push):
		game.player.position = push
	if hp <= 0:
		game.delve_defeat()

## Swing the sword in front of the player.
func attack(power: int) -> void:
	var spot: Vector2 = game.player.position + Vector2(game.player.facing) * 26 + Vector2(0, -8)
	game.sfx.play("swish")
	for m in monsters.duplicate():
		if m.position.distance_to(spot) < 34:
			game.sfx.play("hit")
			game.add_shake(0.25)
			game.fx.burst(m.position + Vector2(0, -12), [Color(0.75, 0.7, 0.9), Color(0.4, 0.35, 0.55)], 7, 90.0)
			m.hp -= power
			m.hurt = 0.2
			m.position += Vector2(game.player.facing) * 20
			if m.hp <= 0:
				monsters.erase(m)
				game.sfx.play("monster_die")
				game.fx.burst(m.position + Vector2(0, -12), [Color(0.5, 0.45, 0.6), Color(0.85, 0.8, 0.95), Color(0.3, 0.25, 0.35)], 16, 130.0)
				m.queue_free()
				var drop := "old_coin" if rng.randf() < 0.15 + floor_n * 0.01 else "hollow_dust"
				game.do("loot", {"item": drop, "n": 1, "xp": 8})
				game.toast("The %s crumbles. You found %s." % ["Hollow" if m.kind == "hollow" else "rust-moth", Data.ITEMS[drop]["name"].to_lower()])

## Break a rock with the pickaxe. Deeper streets give more.
## One pickaxe swing at rock t (force: the wedge splits it outright).
func mine(t: Vector2i, force := false) -> bool:
	if not rocks.has(t):
		return false
	var kind: String = rocks[t]
	# each swing chips at it; denser rock takes more swings (Data.ROCK_HP)
	var hp: int = Data.ROCK_HP.get(kind, 3)
	var done: int = hp if force else int(rock_hits.get(t, 0)) + game.pick_power()
	game.jolt("d" + str(t))
	if done < hp:
		rock_hits[t] = done
		game.rock_chip(Vector2(t) * T + Vector2(16, 18), kind, float(done) / hp)
		if done == game.pick_power() and kind in ["strayheart", "coldstar"] and game.pick_power() < 2:
			game.toast("It barely chips. An iron pickaxe would bite deeper.")
		return true
	rock_hits.erase(t)
	rocks.erase(t)
	game.sfx.play("rock_break")
	game.add_shake(0.3)
	game.fx.burst(Vector2(t) * T + Vector2(16, 18), [Color(0.55, 0.5, 0.48), Color(0.4, 0.37, 0.36), Color(0.7, 0.66, 0.6)], 12, 130.0)
	if hidden_ore.has(t):
		hidden_ore.erase(t)
		kind = "ore"
	if kind == "strayheart":
		game.do("loot", {"item": "strayheart_ore", "n": 1, "xp": 25, "grit": 6})
		game.toast("Strayheart Ore! It hums faintly, and it's heavier than it should be.")
	elif kind == "coldstar":
		game.do("loot", {"item": "coldstar_shard", "n": 1, "xp": 60, "grit": 8})
		game.toast("A Coldstar Shard: a sliver of a dead star, cold to the touch.")
	elif kind == "stone":
		game.do("loot", {"item": "coal", "n": 1, "xp": 2, "grit": 3} if rng.randf() < 0.12 else {"item": "", "n": 0, "grit": 3})
	else:
		game.do("loot", {"item": "coal" if kind == "coal" else "iron_ore", "n": 1 + floor_n / 4, "xp": 6, "grit": 4})
	queue_redraw()
	return true

## Splitting wedge: cracks every rock in a line in front of you.
func split_line(from: Vector2i, dir: Vector2i) -> int:
	var n := 0
	var t := from
	for i in 10:
		if walls.has(t) or not inner().has_point(t) or n >= Data.WEDGE_REACH:
			break
		if rocks.has(t):
			mine(t, true)
			n += 1
		t += dir
	return n

## Flare lantern: stuns monsters nearby and shows the ore hidden in rubble.
func flare(at: Vector2) -> void:
	flare_left = Data.FLARE_SECONDS
	game.sfx.play("flare")
	game.fx.sparkle(at + Vector2(0, -20), Color(1, 0.85, 0.5))
	for m in monsters:
		if m.position.distance_to(at) < 6 * T:
			m.stun = Data.FLARE_SECONDS
	for t in hidden_ore.keys():
		if (Vector2(t) * T).distance_to(at) < 7 * T:
			rocks[t] = "ore"
			hidden_ore.erase(t)
	queue_redraw()

func area_name() -> String:
	return "Old Town: %s (%d of %d)" % [street_name(), floor_n, MAX_FLOOR]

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
			if ft and wt and ft.get_height() > 16:
				# delve2.py art: a seamless street sheet, wall pieces by where
				# the wall is, heaps of fallen masonry inside the street
				var mw := ft.get_width() / 16
				var mh := ft.get_height() / 16
				if not walls.has(t) or inner().has_point(t):
					draw_texture_rect_region(ft, Rect2(p, Vector2(T, T)), Rect2(posmod(x, mw) * 16, posmod(y, mh) * 16, 16, 16))
					if walls.has(t):
						var rb: Texture2D = Art.tex("delve_rubble")
						if rb:
							Art.draw2x(self, rb, p + Vector2(16, 32), 16, (x * 7 + y * 13) % Art.frames(rb, 16))
					continue
				var piece := 3
				if y < STREET_TOP:
					piece = 1 if y == STREET_TOP - 1 else 0
				elif y == STREET_BOTTOM + 1:
					piece = 2
				draw_texture_rect_region(wt, Rect2(p, Vector2(T, T)), Rect2(piece * 16, 0, 16, 16))
				continue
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
	# the buried house fronts along the top of the street
	var fronts: Texture2D = Art.tex("delve_facade")
	for x in range(RECT.position.x + 1, RECT.end.x - 1, 3):
		if fronts:
			Art.draw2x(self, fronts, Vector2(x * T + 48, STREET_TOP * T), 48, posmod(x * 5 + floor_n, 3))
			continue
		var wp := Vector2(x, STREET_TOP - 2) * T
		draw_rect(Rect2(wp.x + 6, wp.y + 6, 20, 26), Color(0.1, 0.08, 0.1))
		draw_rect(Rect2(wp.x + 6, wp.y + 6, 20, 3), Color(0.35, 0.3, 0.32))
		draw_line(wp + Vector2(16, 9), wp + Vector2(16, 32), Color(0.3, 0.26, 0.28), 2)
	draw_string(ThemeDB.fallback_font, Vector2(RECT.position.x + 6, STREET_TOP - 2.6) * T, street_name(), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(0.95, 0.85, 0.6))
	for t in rocks:
		Art.rock(self, Vector2(t) * T, rocks[t], float(rock_hits.get(t, 0)) / Data.ROCK_HP.get(rocks[t], 3), game.jolt_of("d" + str(t)))
	draw_ladder(ladder_up, "Up")
	draw_far_end()
	draw_lantern()
	if flare_left > 0:
		var a := clampf(flare_left / Data.FLARE_SECONDS, 0, 1)
		draw_circle(game.player.position + Vector2(0, -16), 6 * T, Color(1, 0.75, 0.35, 0.10 * a))
		draw_circle(game.player.position + Vector2(0, -16), 3 * T, Color(1, 0.85, 0.5, 0.12 * a))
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

## The far end of the street: a stair down, a blocked gate, or the sealed door.
func draw_far_end() -> void:
	var p := Vector2(ladder_down) * T
	match far_end():
		"":
			draw_ladder(ladder_down, "Down")
		"gate":
			var gt: Texture2D = Art.tex("delve_gate")
			if gt:
				Art.draw2x(self, gt, p + Vector2(16, 32))
				draw_string(ThemeDB.fallback_font, p + Vector2(-6, -70), "Blocked", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(1, 0.8, 0.6))
				return
			draw_rect(Rect2(p.x - 2, p.y - 20, 36, 52), Art.OUTLINE)
			draw_rect(Rect2(p.x, p.y - 18, 32, 48), Color(0.22, 0.2, 0.24))
			for i in 5:
				draw_rect(Rect2(p.x + 3 + i * 6, p.y - 16, 3, 44), Color(0.5, 0.36, 0.28))
			draw_string(ThemeDB.fallback_font, p + Vector2(-6, -26), "Blocked", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(1, 0.8, 0.6))
		"sealed":
			var sd: Texture2D = Art.tex("delve_sealed")
			if sd:
				var foot := p + Vector2(16, 32)
				Art.draw2x(self, sd, foot)
				# the sixth socket waits: its light pulses in three steps
				var k := int(3.0 * (0.5 + 0.5 * sin(Time.get_ticks_msec() / 300.0)))
				draw_rect(Rect2(foot + Vector2(12, -32), Vector2(4, 4)), [Color("1c3a44"), Color("3cc8b4"), Color("c8fff2")][mini(k, 2)])
				draw_string(ThemeDB.fallback_font, p + Vector2(-6, -86), "Sealed", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
				return
			draw_rect(Rect2(p.x - 6, p.y - 30, 44, 62), Art.OUTLINE)
			draw_rect(Rect2(p.x - 4, p.y - 28, 40, 58), Color(0.08, 0.07, 0.1))
			for i in 6:
				var sp := p + Vector2(6 + (i % 2) * 20, -18 + (i / 2) * 16)
				draw_circle(sp, 3, Color(0.85, 0.7, 0.35) if i != 5 else Color(0.6, 0.9, 1.0, 0.5 + 0.5 * sin(Time.get_ticks_msec() / 300.0)))
			draw_string(ThemeDB.fallback_font, p + Vector2(-6, -36), "Sealed", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)

## The street's old lantern: dark until you relight it with coal.
func draw_lantern() -> void:
	var p := Vector2(lantern) * T
	var lit: bool = game.gs.s["lanterns"].has(floor_n)
	if lit:
		draw_circle(p + Vector2(16, -2), 70, Color(1, 0.8, 0.45, 0.10))
		draw_circle(p + Vector2(16, -2), 34, Color(1, 0.85, 0.5, 0.14))
	var t := Art.tex("prop_lamp")
	if t:
		Art.draw2x(self, t, p + Vector2(16, 32), 0, 0, 0, 0, false, Color.WHITE if lit else Color(0.35, 0.35, 0.45))
	else:
		draw_rect(Rect2(p.x + 14, p.y - 4, 4, 36), Art.OUTLINE)
		draw_rect(Rect2(p.x + 9, p.y - 12, 14, 12), Color(1, 0.85, 0.45) if lit else Color(0.2, 0.2, 0.25))

