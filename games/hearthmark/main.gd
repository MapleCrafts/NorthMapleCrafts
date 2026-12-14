extends Node2D
## Hearthmark base game. Single-player for now; all game state lives in `state`
## (a plain Dictionary) so it can be saved, and later synced for co-op.

const D = preload("res://data.gd")
const WorldScript = preload("res://world.gd")
const T := 32
const SAVE_PATH := "user://hearthmark_save.json"
const PLAYER_SPEED := 150.0

# ------------------------------------------------------------------ classes

class Actor extends Node2D:
	var body_color := Color(0.3, 0.45, 0.7)
	var hat_color := Color(0.45, 0.3, 0.2)
	var facing := Vector2i(0, 1)
	var title := ""
	var t := 0.0
	var moving := false
	var bubble := false

	func _process(delta: float) -> void:
		t += delta
		queue_redraw()

	func _draw() -> void:
		var bob := sin(t * 10.0) * 1.5 if moving else sin(t * 2.0) * 0.6
		draw_set_transform(Vector2(0, 2), 0, Vector2(1, 0.4))
		draw_circle(Vector2.ZERO, 11, Color(0, 0, 0, 0.25))
		draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
		draw_rect(Rect2(-8, -20 + bob, 16, 19), body_color)
		draw_rect(Rect2(-8, -4 + bob, 16, 3), body_color.darkened(0.3))
		draw_circle(Vector2(0, -27 + bob), 8, Color(0.95, 0.8, 0.65))
		draw_rect(Rect2(-10, -36 + bob, 20, 5), hat_color)
		draw_rect(Rect2(-6, -41 + bob, 12, 6), hat_color)
		if facing.y >= 0:
			var ex := facing.x * 3
			draw_rect(Rect2(-4 + ex, -28 + bob, 2, 3), Color(0.15, 0.1, 0.1))
			draw_rect(Rect2(2 + ex, -28 + bob, 2, 3), Color(0.15, 0.1, 0.1))
		if title != "":
			var tw := ThemeDB.fallback_font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
			draw_string(ThemeDB.fallback_font, Vector2(-tw / 2, -48), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
		if bubble:
			draw_circle(Vector2(0, -64), 7, Color.WHITE)
			draw_string(ThemeDB.fallback_font, Vector2(-3, -59), "!", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.2, 0.2, 0.2))


class Customer extends Actor:
	var target := Vector2.ZERO
	var phase := 0   # 0 walk to shelf, 1 browse, 2 leave
	var shelf := 0
	var wait := 0.0


class CropLayer extends Node2D:
	var game

	func _process(_delta: float) -> void:
		queue_redraw()

	func _draw() -> void:
		if game == null or game.state.is_empty():
			return
		var tilled: Dictionary = game.state["tilled"]
		for key in tilled:
			var parts: PackedStringArray = key.split(",")
			var p := Vector2(int(parts[0]), int(parts[1])) * T
			var c: Dictionary = tilled[key]
			draw_rect(Rect2(p.x + 2, p.y + 2, 28, 28), Color(0.3, 0.2, 0.12) if c["w"] else Color(0.48, 0.34, 0.2))
			for i in 3:
				draw_line(p + Vector2(5, 8 + i * 8), p + Vector2(27, 8 + i * 8), Color(0, 0, 0, 0.15), 2)
			var crop: String = c["crop"]
			if crop == "":
				continue
			var data: Dictionary = D.CROPS[crop]
			var need: int = game.crop_days(crop)
			var age: int = c["age"]
			var stage := clampf(float(age) / need, 0.0, 1.0)
			var stem := Color(0.3, 0.65, 0.25)
			var h := 6.0 + stage * 18.0
			draw_line(p + Vector2(16, 28), p + Vector2(16, 28 - h), stem, 3)
			draw_line(p + Vector2(16, 26 - h * 0.5), p + Vector2(10, 22 - h * 0.6), stem, 2)
			draw_line(p + Vector2(16, 24 - h * 0.4), p + Vector2(22, 20 - h * 0.6), stem, 2)
			if age >= need:
				draw_circle(p + Vector2(16, 28 - h), 6, data["color"])
				draw_circle(p + Vector2(10, 22 - h * 0.6), 4, data["color"])
				draw_circle(p + Vector2(22, 20 - h * 0.6), 4, data["color"])
		# goods on shelves
		var shelves: Array = game.state["shelves"]
		for i in shelves.size():
			var sh: Dictionary = shelves[i]
			if sh["id"] != "":
				var sp: Vector2 = Vector2(game.world.shelf_tiles[i]) * T
				game.draw_icon(self, sh["id"], sp + Vector2(16, 0))
				draw_string(ThemeDB.fallback_font, sp + Vector2(4, 30), "x%d" % int(sh["n"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.WHITE)
		# target highlight
		if game.menu_open() or game.in_title:
			return
		var tt: Vector2i = game.target_tile()
		draw_rect(Rect2(Vector2(tt) * T, Vector2(T, T)), Color(1, 1, 1, 0.7), false, 2.0)


class Hud extends Control:
	var game

	func _process(_delta: float) -> void:
		queue_redraw()

	func panel(r: Rect2) -> void:
		draw_rect(r, Color(0.12, 0.09, 0.07, 0.82))
		draw_rect(r, Color(0.85, 0.7, 0.45, 0.9), false, 2.0)

	func _draw() -> void:
		if game == null or game.in_title or game.state.is_empty():
			return
		var f := ThemeDB.fallback_font
		var s: Dictionary = game.state
		var vw := size.x
		var vh := size.y
		# Clock
		panel(Rect2(16, 16, 250, 92))
		draw_string(f, Vector2(30, 44), game.date_text(), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color.WHITE)
		draw_string(f, Vector2(30, 70), game.time_text() + ("   Rain" if s["rain"] else "   Clear"), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1, 0.92, 0.7))
		draw_string(f, Vector2(30, 96), "%d coins" % s["coins"], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(1, 0.85, 0.3))
		# Area name
		var area: String = game.area_name
		var aw := f.get_string_size(area, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x + 32
		panel(Rect2(vw / 2 - aw / 2, 16, aw, 34))
		draw_string(f, Vector2(vw / 2 - aw / 2, 40), area, HORIZONTAL_ALIGNMENT_CENTER, aw, 18, Color.WHITE)
		# Energy
		var e: float = float(s["energy"]) / D.MAX_ENERGY
		panel(Rect2(vw - 56, vh - 236, 40, 220))
		draw_rect(Rect2(vw - 48, vh - 228 + 204 * (1.0 - e), 24, 204 * e), Color(0.35, 0.8, 0.35) if e > 0.25 else Color(0.9, 0.35, 0.25))
		draw_string(f, Vector2(vw - 70, vh - 244), "Energy", HORIZONTAL_ALIGNMENT_CENTER, 68, 14, Color.WHITE)
		# Hotbar
		var n: int = D.HOTBAR
		var slot := 50.0
		var bx := vw / 2 - n * slot / 2
		var by := vh - 70
		panel(Rect2(bx - 8, by - 8, n * slot + 16, slot + 16))
		var inv: Array = s["inv"]
		for i in n:
			var r := Rect2(bx + i * slot + 2, by + 2, slot - 4, slot - 4)
			draw_rect(r, Color(0.3, 0.24, 0.18))
			if i == game.selected:
				draw_rect(r.grow(2), Color(1, 0.85, 0.3), false, 3.0)
			var it = inv[i]
			if it != null:
				game.draw_icon(self, it["id"], r.get_center())
				if D.ITEMS[it["id"]]["kind"] != "tool":
					draw_string(f, r.position + Vector2(4, 44), str(it["n"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color.WHITE)
		var sel = inv[game.selected]
		var sel_name: String = game.item_label(sel["id"]) if sel != null else "Empty hands"
		draw_string(f, Vector2(bx, by - 16), sel_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color.WHITE)
		# Prompt
		var prompt: String = game.prompt_text()
		if prompt != "":
			var pw := f.get_string_size(prompt, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 28
			panel(Rect2(vw / 2 - pw / 2, by - 64, pw, 30))
			draw_string(f, Vector2(vw / 2 - pw / 2, by - 43), prompt, HORIZONTAL_ALIGNMENT_CENTER, pw, 16, Color.WHITE)
		# Controls hint
		var hint := "Controller: A act  X tool  LB/RB item  Y skills  Start help     Keys: E act  Space tool  Q/R item  K skills  H help"
		draw_string(f, Vector2(16, vh - 8), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(1, 1, 1, 0.6))
		# Toasts
		var y := 130.0
		for m in game.toasts:
			var a := clampf(m["t"], 0.0, 1.0)
			var tw := f.get_string_size(m["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 24
			draw_rect(Rect2(16, y, tw, 28), Color(0.1, 0.08, 0.06, 0.75 * a))
			draw_string(f, Vector2(28, y + 20), m["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 1, 1, a))
			y += 32
		# Rain
		if s["rain"] and not game.indoors():
			for i in 90:
				var rx := fmod(i * 97.3 + game.anim * 300.0, vw)
				var ry := fmod(i * 53.7 + game.anim * 700.0, vh)
				draw_line(Vector2(rx, ry), Vector2(rx - 4, ry + 14), Color(0.75, 0.85, 1.0, 0.45), 1.5)

# ------------------------------------------------------------------ state

var world
var crops
var player: Actor
var cam: Camera2D
var shade: CanvasModulate
var hud: Hud
var ui: CanvasLayer
var menu: PanelContainer
var menu_box: VBoxContainer
var menu_cooldown := 0.0

var state := {}
var npcs := {}          # id -> Actor
var npc_tiles := {}     # Vector2i -> id
var customers: Array = []
var toasts: Array = []
var selected := 0
var in_title := true
var area_name := ""
var anim := 0.0
var minute_acc := 0.0
var next_customer := 0.0
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	rng.randomize()
	setup_input()
	world = WorldScript.new()
	add_child(world)
	crops = CropLayer.new()
	crops.game = self
	add_child(crops)
	player = Actor.new()
	player.body_color = Color(0.25, 0.4, 0.65)
	player.hat_color = Color(0.5, 0.35, 0.2)
	player.z_index = 2
	add_child(player)
	cam = Camera2D.new()
	cam.zoom = Vector2(1.6, 1.6)
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 8.0
	player.add_child(cam)
	shade = CanvasModulate.new()
	add_child(shade)
	ui = CanvasLayer.new()
	ui.layer = 10
	add_child(ui)
	hud = Hud.new()
	hud.game = self
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(hud)
	build_menu()
	player.position = Vector2(world.store_door_out) * T + Vector2(16, 60)
	show_title()
	setup_debug()

# Test hook: only active on the web build when the page URL has ?debug
var _dbg_cb
func setup_debug() -> void:
	if not OS.has_feature("web"):
		return
	var q = JavaScriptBridge.eval("location.search", true)
	if typeof(q) != TYPE_STRING or not "debug" in q:
		return
	_dbg_cb = JavaScriptBridge.create_callback(_debug_cmd)
	JavaScriptBridge.get_interface("window").hmCmd = _dbg_cb

func _debug_cmd(args: Array) -> void:
	var parts: PackedStringArray = str(args[0]).split(" ")
	match parts[0]:
		"tp": teleport(Vector2i(int(parts[1]), int(parts[2])))
		"face": player.facing = Vector2i(int(parts[1]), int(parts[2]))
		"time": state["minutes"] = int(parts[1])
		"give": add_item(parts[1], int(parts[2]))
		"coins": state["coins"] = int(parts[1])
	var snap := {"tile": [player_tile().x, player_tile().y], "coins": state.get("coins", 0), "energy": state.get("energy", 0), "minutes": state.get("minutes", 0), "inv": state.get("inv", []), "shelves": state.get("shelves", []), "tilled": state.get("tilled", {}).size(), "menu": menu_open()}
	JavaScriptBridge.eval("window.hmState = " + JSON.stringify(snap), true)

func setup_input() -> void:
	var map := {
		"move_left": [KEY_A, KEY_LEFT], "move_right": [KEY_D, KEY_RIGHT],
		"move_up": [KEY_W, KEY_UP], "move_down": [KEY_S, KEY_DOWN],
		"act": [KEY_E], "tool": [KEY_SPACE, KEY_C], "prev": [KEY_Q], "next": [KEY_R],
		"skills": [KEY_K], "help": [KEY_H, KEY_F1], "back": [KEY_ESCAPE],
	}
	var joy := {
		"move_left": JOY_BUTTON_DPAD_LEFT, "move_right": JOY_BUTTON_DPAD_RIGHT,
		"move_up": JOY_BUTTON_DPAD_UP, "move_down": JOY_BUTTON_DPAD_DOWN,
		"act": JOY_BUTTON_A, "tool": JOY_BUTTON_X, "prev": JOY_BUTTON_LEFT_SHOULDER,
		"next": JOY_BUTTON_RIGHT_SHOULDER, "skills": JOY_BUTTON_Y, "help": JOY_BUTTON_START,
		"back": JOY_BUTTON_B,
	}
	for action in map:
		if not InputMap.has_action(action):
			InputMap.add_action(action, 0.3)
		for k in map[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)
		var jb := InputEventJoypadButton.new()
		jb.button_index = joy[action]
		InputMap.action_add_event(action, jb)
	var axes := [["move_left", JOY_AXIS_LEFT_X, -1.0], ["move_right", JOY_AXIS_LEFT_X, 1.0],
		["move_up", JOY_AXIS_LEFT_Y, -1.0], ["move_down", JOY_AXIS_LEFT_Y, 1.0],
		["ui_left", JOY_AXIS_LEFT_X, -1.0], ["ui_right", JOY_AXIS_LEFT_X, 1.0],
		["ui_up", JOY_AXIS_LEFT_Y, -1.0], ["ui_down", JOY_AXIS_LEFT_Y, 1.0]]
	for a in axes:
		var ev := InputEventJoypadMotion.new()
		ev.axis = a[1]
		ev.axis_value = a[2]
		InputMap.action_add_event(a[0], ev)
	for pair in [["ui_up", JOY_BUTTON_DPAD_UP], ["ui_down", JOY_BUTTON_DPAD_DOWN], ["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:
		var jb := InputEventJoypadButton.new()
		jb.button_index = pair[1]
		InputMap.action_add_event(pair[0], jb)

# ------------------------------------------------------------------ new game, save, load

func new_game(trade: String) -> void:
	state = {
		"version": 1,
		"players": [{"name": "You", "trade": trade}],  # co-op: one entry per player
		"start_trade": trade,
		"day": 1, "season": 0, "year": 1,
		"minutes": D.DAY_START,
		"coins": 300,
		"energy": D.MAX_ENERGY,
		"inv": [],
		"tilled": {},
		"shelves": [],
		"market": {},
		"friend": {}, "talked": {}, "bought_from": {},
		"livelihood": {},
		"xp": {"farmer": 0, "tailor": 0},
		"spent_points": 0,
		"perks": [],
		"tools": {"hoe": 1, "can": 1},
		"rain": false,
		"event": "",
		"day_log": {"earned": 0, "sold": 0},
		"town_projects": [],      # reserved: town building
		"unlocked_areas": ["town"],  # reserved: map expansions
	}
	for i in D.HOTBAR:
		state["inv"].append(null)
	for i in world.shelf_tiles.size():
		state["shelves"].append({"id": "", "n": 0, "tier": 1})
	for id in D.ITEMS:
		state["market"][id] = 1.0
	for id in D.NPCS:
		state["friend"][id] = 0
		state["livelihood"][id] = 70
	add_item("hoe", 1)
	add_item("can", 1)
	if trade == "farmer":
		state["xp"]["farmer"] = 200
		add_item("wheat_seeds", 12)
		add_item("cotton_seeds", 9)
	else:
		state["xp"]["tailor"] = 200
		add_item("cotton", 6)
		add_item("leather", 2)
		add_item("cotton_seeds", 4)
	add_item("bread", 3)
	in_title = false
	spawn_npcs()
	start_day(true)
	toast("Welcome to Kettle Crossing. Press H or Start for help.")
	open_menu("Your great-aunt's store",
		"The Hearthmark General Store has been shut for years. Now it's yours.\n\nYou came here as a %s. The town needs every trade: farmers, ranchers, tailors, cooks and smiths. You can make goods yourself, or buy them from the villagers who make them.\n\nStock your shelves inside the store, set your prices, and sell during shop hours (9 AM to 6 PM). Sleep in the bed at the back to end the day." % D.TRADES[trade].to_lower(),
		[["Start", close_menu]])

func save_game() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(state))

func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)

func load_game() -> bool:
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return false
	var data = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY:
		return false
	state = data
	# JSON turns ints into floats; turn them back
	for k in ["day", "season", "year", "minutes", "coins", "energy", "spent_points"]:
		state[k] = int(state[k])
	for it in state["inv"]:
		if it != null:
			it["n"] = int(it["n"])
	for sh in state["shelves"]:
		sh["n"] = int(sh["n"])
		sh["tier"] = int(sh["tier"])
	for key in state["tilled"]:
		state["tilled"][key]["age"] = int(state["tilled"][key]["age"])
	for k in ["hoe", "can"]:
		state["tools"][k] = int(state["tools"][k])
	in_title = false
	spawn_npcs()
	start_day(false)
	return true

# ------------------------------------------------------------------ world population

func spawn_npcs() -> void:
	for id in npcs:
		npcs[id].queue_free()
	npcs.clear()
	npc_tiles.clear()
	for id in D.NPCS:
		var d: Dictionary = D.NPCS[id]
		var tile: Vector2i = d["tile"]
		var a := Actor.new()
		a.body_color = d["body"]
		a.hat_color = d["hat"]
		a.title = d["name"].split(" ")[0]
		if unemployed(id):
			tile = D.UNEMPLOYED[id]["tile"]
			a.body_color = a.body_color.darkened(0.35)
		a.position = Vector2(tile) * T + Vector2(16, 26)
		a.z_index = 1
		add_child(a)
		npcs[id] = a
		npc_tiles[tile] = id

func unemployed(id: String) -> bool:
	return D.NPCS[id]["trade"] == state.get("start_trade", "")

# ------------------------------------------------------------------ days

func start_day(fresh: bool) -> void:
	state["minutes"] = D.DAY_START
	state["energy"] = D.MAX_ENERGY if fresh or state["energy"] > 0 else D.MAX_ENERGY
	state["talked"] = {}
	state["bought_from"] = {}
	state["day_log"] = {"earned": 0, "sold": 0}
	state["rain"] = rng.randf() < 0.2
	if state["rain"]:
		for key in state["tilled"]:
			state["tilled"][key]["w"] = true
	# Market moves
	for id in state["market"]:
		var m: float = state["market"][id]
		m = lerpf(m, 1.0, 0.3) + rng.randf_range(-0.08, 0.08)
		state["market"][id] = clampf(m, 0.5, 1.7)
	state["event"] = ""
	if rng.randf() < 0.2:
		var ev: Dictionary = D.EVENTS[rng.randi_range(0, D.EVENTS.size() - 1)]
		state["event"] = ev["text"]
		for id in ev["items"]:
			state["market"][id] = clampf(state["market"][id] + ev["items"][id], 0.5, 1.7)
		toast(ev["text"])
	for c in customers:
		c.queue_free()
	customers.clear()
	next_customer = D.SHOP_OPEN + rng.randf_range(0, 20)
	teleport(world.bed_tile + Vector2i(-1, 1))
	save_game()

func end_day(passed_out: bool) -> void:
	var log: Dictionary = state["day_log"]
	var lines := []
	lines.append("You earned %d coins today and sold %d goods." % [log["earned"], log["sold"]])
	if passed_out:
		var helper := best_friend()
		var lost := mini(int(state["coins"] * 0.1), 100)
		state["coins"] -= lost
		lines.append("You collapsed at 2 AM. %s carried you home. You lost %d coins on the way." % [helper, lost])
	# Crops grow
	for key in state["tilled"]:
		var c: Dictionary = state["tilled"][key]
		if c["w"] and c["crop"] != "":
			c["age"] = int(c["age"]) + 1
		c["w"] = false
	# Villagers' trades recover slowly (hidden)
	for id in state["livelihood"]:
		state["livelihood"][id] = mini(100, int(state["livelihood"][id]) + 1)
	state["day"] += 1
	if state["day"] > D.SEASON_DAYS:
		state["day"] = 1
		state["season"] += 1
		if state["season"] > 3:
			state["season"] = 0
			state["year"] += 1
		lines.append("A new season begins: %s." % D.SEASONS[state["season"]])
	state["energy"] = D.MAX_ENERGY if not passed_out else 60
	var e: int = state["energy"]
	start_day(false)
	state["energy"] = e
	open_menu("Day's end", "\n".join(lines), [["Good morning", close_menu]])

func best_friend() -> String:
	var best := "Nell"
	var top := -1
	for id in state["friend"]:
		if int(state["friend"][id]) > top:
			top = int(state["friend"][id])
			best = D.NPCS[id]["name"].split(" ")[0]
	return best

# ------------------------------------------------------------------ helpers

func date_text() -> String:
	return "%s %d, Year %d" % [D.SEASONS[state["season"]], state["day"], state["year"]]

func time_text() -> String:
	var m: int = state["minutes"]
	var h := (m / 60) % 24
	var mm := (m % 60) / 10 * 10
	var ap := "AM" if h < 12 else "PM"
	var h12 := h % 12
	if h12 == 0:
		h12 = 12
	return "%d:%02d %s" % [h12, mm, ap]

func toast(text: String) -> void:
	toasts.append({"text": text, "t": 4.0})
	if toasts.size() > 5:
		toasts.pop_front()

func item_label(id: String) -> String:
	var it: Dictionary = D.ITEMS[id]
	if id in state.get("tools", {}) and int(state["tools"][id]) > 1:
		return "Iron " + it["name"]
	return it["name"]

func draw_icon(ci: CanvasItem, id: String, c: Vector2) -> void:
	var it: Dictionary = D.ITEMS[id]
	var col: Color = it["color"]
	match it["kind"]:
		"tool":
			ci.draw_line(c + Vector2(-10, 12), c + Vector2(8, -8), Color(0.5, 0.35, 0.2), 4)
			if id == "hoe":
				ci.draw_rect(Rect2(c + Vector2(2, -14), Vector2(12, 6)), Color(0.6, 0.6, 0.65))
			else:
				ci.draw_rect(Rect2(c + Vector2(-12, -6), Vector2(18, 14)), col)
		"seed":
			ci.draw_rect(Rect2(c + Vector2(-10, -12), Vector2(20, 24)), Color(0.75, 0.6, 0.4))
			ci.draw_circle(c + Vector2(0, 2), 5, col)
		"food":
			ci.draw_circle(c, 13, col)
			ci.draw_circle(c + Vector2(-4, -4), 4, col.lightened(0.3))
		_:
			ci.draw_rect(Rect2(c + Vector2(-13, -13), Vector2(26, 26)), col)
			ci.draw_rect(Rect2(c + Vector2(-13, -13), Vector2(26, 26)), col.darkened(0.4), false, 2.0)

func count(id: String) -> int:
	var n := 0
	for it in state["inv"]:
		if it != null and it["id"] == id:
			n += int(it["n"])
	return n

func add_item(id: String, n: int) -> bool:
	var inv: Array = state["inv"]
	for it in inv:
		if it != null and it["id"] == id:
			it["n"] = int(it["n"]) + n
			return true
	for i in inv.size():
		if inv[i] == null:
			inv[i] = {"id": id, "n": n}
			return true
	toast("Your pack is full.")
	return false

func remove_item(id: String, n: int) -> void:
	var inv: Array = state["inv"]
	for i in inv.size():
		var it = inv[i]
		if it != null and it["id"] == id:
			it["n"] = int(it["n"]) - n
			if it["n"] <= 0:
				inv[i] = null
			return

func market_price(id: String) -> int:
	var base: float = D.ITEMS[id].get("base", 0)
	var season_mod := 1.0
	var s: int = state["season"]
	if s == 1 and id == "hat":
		season_mod = 1.25
	if s >= 2 and (id == "boots" or id == "gloves"):
		season_mod = 1.25
	return maxi(1, int(round(base * float(state["market"][id]) * season_mod)))

func shelf_price(sh: Dictionary) -> int:
	var id: String = sh["id"]
	var p: float = market_price(id) * D.PRICE_TIERS[int(sh["tier"])]
	if has_perk("fine_seams") and D.ITEMS[id].get("trade", "") == "tailor":
		p *= 1.25
	return int(round(p))

func level(path: String) -> int:
	return mini(10, int(state["xp"][path]) / 100)

func skill_points() -> int:
	return level("farmer") + level("tailor") - int(state["spent_points"])

func has_perk(p: String) -> bool:
	return p in state["perks"]

func gain_xp(path: String, n: int) -> void:
	var before := level(path)
	state["xp"][path] = int(state["xp"][path]) + n
	if level(path) > before:
		toast("%s level %d! You have a new skill point (Y or K)." % [D.TRADES[path], level(path)])

func crop_days(crop: String) -> int:
	var d: int = D.CROPS[crop]["days"]
	if has_perk("green_thumb"):
		d -= 1
	return d

func spend(minutes: int, energy: int) -> void:
	state["minutes"] = int(state["minutes"]) + minutes
	state["energy"] = maxi(0, int(state["energy"]) - energy)

func indoors() -> bool:
	var t := player_tile()
	return world.INTERIOR.has_point(t)

func player_tile() -> Vector2i:
	return Vector2i(floor(player.position.x / T), floor((player.position.y - 4) / T))

func target_tile() -> Vector2i:
	return player_tile() + player.facing

func teleport(t: Vector2i) -> void:
	player.position = Vector2(t) * T + Vector2(16, 26)
	cam.reset_smoothing()
	update_camera_limits()

func update_camera_limits() -> void:
	if indoors():
		var r: Rect2i = world.INTERIOR
		var c := (Vector2(r.position) + Vector2(r.size) / 2.0) * T
		cam.limit_left = int(c.x - 400)
		cam.limit_right = int(c.x + 400)
		cam.limit_top = int(c.y - 200)
		cam.limit_bottom = int(c.y + 300)
	else:
		cam.limit_left = 0
		cam.limit_top = 0
		cam.limit_right = world.OUT_W * T
		cam.limit_bottom = world.H * T

## Nudges the player toward the middle of a tile so corners don't snag.
func slide_toward(cur: float, goal: float, amt: float, p: Vector2, is_x: bool) -> float:
	var d := goal - cur
	if absf(d) > 15 or absf(d) < 0.5:
		return cur
	var nv := cur + clampf(d, -amt, amt)
	var test := Vector2(nv, p.y) if is_x else Vector2(p.x, nv)
	return cur if blocked(test) else nv

func blocked(pos: Vector2) -> bool:
	for off in [Vector2(-9, -6), Vector2(9, -6), Vector2(-9, 3), Vector2(9, 3)]:
		var p: Vector2 = pos + off
		var t := Vector2i(floor(p.x / T), floor(p.y / T))
		if world.is_solid(t) or npc_tiles.has(t):
			return true
	return false

# ------------------------------------------------------------------ main loop

func _process(delta: float) -> void:
	anim += delta
	menu_cooldown = maxf(0.0, menu_cooldown - delta)
	for m in toasts:
		m["t"] -= delta
	toasts = toasts.filter(func(m): return m["t"] > 0)
	if in_title or state.is_empty():
		return
	area_name = world.zone_name(player_tile())
	update_light()
	if menu_open():
		player.moving = false
		return
	# Movement
	var v := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	player.moving = v.length() > 0.1
	if player.moving:
		if absf(v.x) > absf(v.y):
			player.facing = Vector2i(signi(int(sign(v.x))), 0)
		else:
			player.facing = Vector2i(0, int(sign(v.y)))
		var speed := PLAYER_SPEED * (0.55 if int(state["energy"]) <= 0 else 1.0)
		var step := v.normalized() * speed * delta if v.length() > 1.0 else v * speed * delta
		var p := player.position
		if not blocked(p + Vector2(step.x, 0)):
			p.x += step.x
		if not blocked(p + Vector2(0, step.y)):
			p.y += step.y
		elif absf(v.x) < 0.3:
			p.x = slide_toward(p.x, floorf(p.x / T) * T + 16, speed * delta, p, true)
		if step.x != 0 and blocked(p + Vector2(step.x, 0)) and absf(v.y) < 0.3:
			p.y = slide_toward(p.y, floorf((p.y - 4) / T) * T + 26, speed * delta, p, false)
		player.position = p
	# Doors
	var pt := player_tile()
	if pt == world.store_door_out:
		teleport(world.store_door_in + Vector2i(0, -1))
		player.facing = Vector2i(0, -1)
	elif pt == world.store_door_in:
		teleport(world.store_door_out + Vector2i(0, 1))
		player.facing = Vector2i(0, 1)
	# NPC "talk to me" bubbles
	for id in npcs:
		npcs[id].bubble = not state["talked"].has(id)
	# Clock
	minute_acc += delta
	while minute_acc >= D.SECONDS_PER_MINUTE:
		minute_acc -= D.SECONDS_PER_MINUTE
		state["minutes"] = int(state["minutes"]) + 1
		tick_shop()
	update_customers(delta)
	if int(state["minutes"]) >= D.DAY_END:
		end_day(true)

func update_light() -> void:
	var m: float = state["minutes"]
	var c := Color.WHITE
	if indoors():
		c = Color(1, 0.95, 0.88)
	elif m >= 1080:
		var k := clampf((m - 1080) / 180.0, 0.0, 1.0)
		c = Color.WHITE.lerp(Color(0.95, 0.75, 0.6), clampf(k * 2, 0, 1)).lerp(Color(0.42, 0.45, 0.7), clampf(k * 1.5 - 0.5, 0, 1))
	elif m < 420:
		c = Color(0.8, 0.8, 0.95)
	if state["rain"] and not indoors():
		c = c * Color(0.85, 0.88, 0.95)
	shade.color = c

# ------------------------------------------------------------------ shop

func tick_shop() -> void:
	var m: int = state["minutes"]
	if m < D.SHOP_OPEN or m > D.SHOP_CLOSE or m < next_customer:
		return
	next_customer = m + rng.randf_range(20, 45) * (1.0 if indoors() else 1.6)
	var stocked := []
	for i in state["shelves"].size():
		if state["shelves"][i]["id"] != "":
			stocked.append(i)
	if stocked.is_empty() or customers.size() >= 3:
		return
	var c := Customer.new()
	c.body_color = Color.from_hsv(rng.randf(), 0.4, 0.75)
	c.hat_color = Color.from_hsv(rng.randf(), 0.3, 0.45)
	c.shelf = stocked[rng.randi_range(0, stocked.size() - 1)]
	c.position = Vector2(world.store_door_in) * T + Vector2(16, 10)
	c.target = Vector2(world.shelf_tiles[c.shelf] + Vector2i(0, 1)) * T + Vector2(16, 26)
	c.z_index = 1
	add_child(c)
	customers.append(c)

func update_customers(delta: float) -> void:
	for c in customers.duplicate():
		var to: Vector2 = c.target - c.position
		if c.phase == 1:
			c.wait -= delta
			c.moving = false
			if c.wait <= 0:
				customer_decide(c)
				c.phase = 2
				c.target = Vector2(world.store_door_in) * T + Vector2(16, 20)
			continue
		if to.length() < 3:
			if c.phase == 0:
				c.phase = 1
				c.wait = 1.5
				c.facing = Vector2i(0, -1)
			else:
				customers.erase(c)
				c.queue_free()
			continue
		c.moving = true
		var stepv: Vector2 = to.normalized() * 70.0 * delta
		c.position += stepv if stepv.length() < to.length() else to
		c.facing = Vector2i(int(sign(to.x)), 0) if absf(to.x) > absf(to.y) else Vector2i(0, int(sign(to.y)))

func customer_decide(c: Customer) -> void:
	var sh: Dictionary = state["shelves"][c.shelf]
	if sh["id"] == "":
		return
	var id: String = sh["id"]
	var price := shelf_price(sh)
	var willing := market_price(id) * rng.randf_range(0.85, 1.55)
	if not indoors():
		willing *= 0.95
	if price <= willing:
		var n := 2 if rng.randf() < 0.15 and int(sh["n"]) >= 2 else 1
		sh["n"] = int(sh["n"]) - n
		state["coins"] = int(state["coins"]) + price * n
		state["day_log"]["earned"] = int(state["day_log"]["earned"]) + price * n
		state["day_log"]["sold"] = int(state["day_log"]["sold"]) + n
		state["market"][id] = maxf(0.5, float(state["market"][id]) - 0.04 * n)
		toast("Sold %s%s for %d coins." % ["2 x " if n == 2 else "", D.ITEMS[id]["name"], price * n])
		hurt_trade(D.ITEMS[id].get("trade", ""), 2 * n)
		if int(sh["n"]) <= 0:
			sh["id"] = ""
			sh["n"] = 0
	else:
		toast("A customer thought the %s was too pricey." % D.ITEMS[id]["name"])

## Hidden: selling goods from another villager's trade eats into their livelihood.
func hurt_trade(trade: String, n: int) -> void:
	if trade == "" or trade == state["start_trade"]:
		return
	for id in D.NPCS:
		if D.NPCS[id]["trade"] == trade:
			state["livelihood"][id] = maxi(0, int(state["livelihood"][id]) - n)

# ------------------------------------------------------------------ input

func _unhandled_input(event: InputEvent) -> void:
	if in_title:
		return
	if menu_open():
		if event.is_action_pressed("back") and menu_cooldown <= 0:
			close_menu()
			get_viewport().set_input_as_handled()
		return
	if menu_cooldown > 0:
		return
	if event.is_action_pressed("act"):
		act()
	elif event.is_action_pressed("tool"):
		use_tool()
	elif event.is_action_pressed("prev"):
		selected = (selected - 1 + D.HOTBAR) % D.HOTBAR
	elif event.is_action_pressed("next"):
		selected = (selected + 1) % D.HOTBAR
	elif event.is_action_pressed("skills"):
		skills_menu()
	elif event.is_action_pressed("help"):
		help_menu()
	elif event.is_action_pressed("back"):
		pause_menu()
	elif event is InputEventKey and event.pressed and not event.echo:
		var k: int = event.physical_keycode
		if k >= KEY_1 and k <= KEY_9:
			selected = k - KEY_1
		elif k == KEY_0:
			selected = 9
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			selected = (selected - 1 + D.HOTBAR) % D.HOTBAR
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			selected = (selected + 1) % D.HOTBAR
		elif event.button_index == MOUSE_BUTTON_LEFT:
			if not click_hotbar(event.position):
				face_mouse()
				use_tool()
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			face_mouse()
			act()

func click_hotbar(pos: Vector2) -> bool:
	var vs := hud.size
	var slot := 50.0
	var bx := vs.x / 2 - D.HOTBAR * slot / 2
	var by := vs.y - 70
	if pos.y >= by and pos.y <= by + slot and pos.x >= bx and pos.x <= bx + D.HOTBAR * slot:
		selected = int((pos.x - bx) / slot)
		return true
	return false

func face_mouse() -> void:
	var d := get_global_mouse_position() - (player.position - Vector2(0, 12))
	if absf(d.x) > absf(d.y):
		player.facing = Vector2i(int(sign(d.x)), 0)
	else:
		player.facing = Vector2i(0, int(sign(d.y)))

func prompt_text() -> String:
	if menu_open():
		return ""
	var t := target_tile()
	if npc_tiles.has(t):
		return "A / E: Talk to " + D.NPCS[npc_tiles[t]]["name"]
	var key := "%d,%d" % [t.x, t.y]
	if state["tilled"].has(key):
		var c: Dictionary = state["tilled"][key]
		if c["crop"] != "" and int(c["age"]) >= crop_days(c["crop"]):
			return "A / E: Harvest " + D.ITEMS[D.CROPS[c["crop"]]["yield"]]["name"]
	if world.interact.has(t):
		var it: Dictionary = world.interact[t]
		match it["type"]:
			"shelf": return "A / E: Stock shelf"
			"bed": return "A / E: Sleep"
			"bench": return "A / E: Sew"
			"board": return "A / E: Read the market board"
			"pact_stone": return "A / E: Look at the Pact Stone"
			"note": return "A / E: Read the note"
			"door": return "A / E: Knock"
			_: return "A / E: Look"
	return ""

func act() -> void:
	var t := target_tile()
	if npc_tiles.has(t):
		talk(npc_tiles[t])
		return
	var key := "%d,%d" % [t.x, t.y]
	if state["tilled"].has(key):
		var c: Dictionary = state["tilled"][key]
		if c["crop"] != "" and int(c["age"]) >= crop_days(c["crop"]):
			harvest(key)
			return
	if world.interact.has(t):
		interact(world.interact[t])
		return
	use_tool()

func interact(it: Dictionary) -> void:
	match it["type"]:
		"shelf": shelf_menu(int(it["index"]))
		"bed":
			open_menu("Bed", "Go to sleep and end the day? The game saves when you sleep.", [["Sleep", func(): close_menu(); end_day(false)], ["Not yet", close_menu]])
		"bench": bench_menu()
		"board": board_menu()
		"pact_stone":
			open_menu("The Pact Stone", "Six sigils ring the old stone: a sheaf of wheat, a horn, a needle, a ladle and a hammer.\n\nThe sixth has been chiselled away. Only a faint outline is left, the same shape as the mark over your store's door.", [["Close", close_menu]])
		"note":
			open_menu("A note on the desk", "In your great-aunt's spidery hand:\n\n\"Sell. Never make.\"\n\nThat's all it says. Grumpy shopkeeping advice, probably.", [["Close", close_menu]])
		"hearth":
			open_menu("The hearth", "The fire your great-aunt kept burning for forty years. It's warm.", [["Close", close_menu]])
		"old_well":
			open_menu("The old well", "Boarded over and chained. Cold air breathes up between the planks, and somewhere far below you hear something like a shop bell.\n\n(The Old Town delves come in a later build.)", [["Close", close_menu]])
		"door":
			toast("%s is closed right now." % it["name"])
		"sign":
			open_menu("Signpost", it["text"], [["Close", close_menu]])

func use_tool() -> void:
	var it = state["inv"][selected]
	if it == null:
		return
	var id: String = it["id"]
	var kind: String = D.ITEMS[id]["kind"]
	if kind == "food":
		state["energy"] = mini(D.MAX_ENERGY, int(state["energy"]) + int(D.ITEMS[id]["energy"]))
		remove_item(id, 1)
		toast("You ate the %s. +%d energy." % [D.ITEMS[id]["name"], D.ITEMS[id]["energy"]])
		return
	if int(state["energy"]) <= 0 and kind == "tool":
		toast("Too tired. Eat something or go to bed.")
		return
	var t := target_tile()
	var farmer: bool = state["start_trade"] == "farmer"
	var extra := (0 if farmer else 1) - (1 if has_perk("strong_back") else 0)
	match id:
		"hoe":
			var n := 0
			for i in (3 if int(state["tools"]["hoe"]) > 1 else 1):
				var tt := t + player.facing * i
				var key := "%d,%d" % [tt.x, tt.y]
				if world.is_tillable(tt) and not state["tilled"].has(key) and not npc_tiles.has(tt):
					state["tilled"][key] = {"w": state["rain"], "crop": "", "age": 0}
					n += 1
			if n == 0:
				toast("You can only till the soil in your yard behind the store.")
				return
			spend(8 * n, (3 + extra) * n)
			gain_xp("farmer", 2 * n)
		"can":
			var n := 0
			for i in (3 if int(state["tools"]["can"]) > 1 else 1):
				var tt := t + player.facing * i
				var key := "%d,%d" % [tt.x, tt.y]
				if state["tilled"].has(key) and not state["tilled"][key]["w"]:
					state["tilled"][key]["w"] = true
					n += 1
			if n == 0:
				return
			spend(4 * n, maxi(1, 2 + extra))
			gain_xp("farmer", 1 * n)
		_:
			if kind == "seed":
				var key := "%d,%d" % [t.x, t.y]
				if not state["tilled"].has(key):
					toast("Till the soil first with your hoe.")
					return
				if state["tilled"][key]["crop"] != "":
					return
				state["tilled"][key]["crop"] = D.ITEMS[id]["crop"]
				state["tilled"][key]["age"] = 0
				remove_item(id, 1)
				spend(3, 1)
				gain_xp("farmer", 1)
			else:
				toast("Put goods on your store shelves to sell them.")

func harvest(key: String) -> void:
	var c: Dictionary = state["tilled"][key]
	var crop: String = c["crop"]
	var n := 1
	if has_perk("bumper_crop") and rng.randf() < 0.25:
		n = 2
	if crop == "cotton" and rng.randf() < 0.5:
		n += 1
	if not add_item(D.CROPS[crop]["yield"], n):
		return
	c["crop"] = ""
	c["age"] = 0
	spend(3, 1)
	gain_xp("farmer", 10)
	toast("Harvested %d %s." % [n, D.ITEMS[D.CROPS[crop]["yield"]]["name"]])

# ------------------------------------------------------------------ menus

func build_menu() -> void:
	menu = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.14, 0.1, 0.08, 0.96)
	sb.border_color = Color(0.85, 0.7, 0.45)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(22)
	menu.add_theme_stylebox_override("panel", sb)
	menu.set_anchors_preset(Control.PRESET_CENTER)
	menu.custom_minimum_size = Vector2(620, 0)
	menu.visible = false
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(600, 0)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	menu.add_child(scroll)
	menu_box = VBoxContainer.new()
	menu_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	menu_box.add_theme_constant_override("separation", 8)
	scroll.add_child(menu_box)
	ui.add_child(menu)

func menu_open() -> bool:
	return menu != null and menu.visible

func open_menu(title: String, text: String, options: Array) -> void:
	for ch in menu_box.get_children():
		menu_box.remove_child(ch)
		ch.queue_free()
	var h := Label.new()
	h.text = title
	h.add_theme_font_size_override("font_size", 26)
	h.add_theme_color_override("font_color", Color(1, 0.85, 0.5))
	menu_box.add_child(h)
	if text != "":
		var l := Label.new()
		l.text = text
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(570, 0)
		l.add_theme_font_size_override("font_size", 17)
		menu_box.add_child(l)
	var first: Button = null
	for o in options:
		var b := Button.new()
		b.text = o[0]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_font_size_override("font_size", 18)
		b.custom_minimum_size = Vector2(0, 40)
		if o.size() > 2 and o[2]:
			b.disabled = true
		else:
			b.pressed.connect(o[1])
			if first == null:
				first = b
		menu_box.add_child(b)
	menu.visible = true
	menu.reset_size()
	var scroll: ScrollContainer = menu.get_child(0)
	var need := menu_box.get_combined_minimum_size().y
	scroll.custom_minimum_size.y = minf(need, hud.size.y - 120)
	menu.reset_size()
	menu.position = (hud.size - menu.size) / 2
	menu_cooldown = 0.2
	if first:
		first.call_deferred("grab_focus")

func close_menu() -> void:
	menu.visible = false
	menu_cooldown = 0.15

func show_title() -> void:
	in_title = true
	var opts := []
	if has_save():
		opts.append(["Continue your store", func(): close_menu(); load_game()])
	opts.append(["New game: start as a Farmer", func(): close_menu(); new_game("farmer")])
	opts.append(["New game: start as a Tailor", func(): close_menu(); new_game("tailor")])
	opts.append(["Rancher, Cook, Smith (coming in later builds)", func(): pass, true])
	open_menu("Hearthmark", "Run the general store at the crossroads. Choose what you make, what you buy, and who you depend on.\n\nTest build with placeholder art. Plays with an Xbox controller or keyboard and mouse.", opts)

func help_menu() -> void:
	open_menu("How to play",
		"Move: left stick, D-pad, WASD or arrows\nAct (talk, harvest, open, stock shelves): A, E or right-click\nUse the selected item or tool: X, Space or left-click\nChange item: LB / RB, Q / R, mouse wheel or 1-0\nSkills: Y or K      Back / pause: B or Esc\n\nThe loop: grow cotton and wheat in your yard, or buy them from villagers. Sew clothes at the bench in your store. Put goods on your shelves and set a price. Customers come in from 9 AM to 6 PM, faster when you're in the store. Prices move every day, and selling a lot of one thing drives its price down.\n\nEat food to get energy back. Sleep before 2 AM or you'll collapse.",
		[["Close", close_menu]])

func pause_menu() -> void:
	open_menu("Paused", "%s, %s. The game saves each time you sleep." % [date_text(), time_text()],
		[["Resume", close_menu], ["How to play", help_menu], ["Skills", skills_menu],
		["Save and quit to title", func(): close_menu(); quit_to_title()]])

func quit_to_title() -> void:
	save_game()
	for id in npcs:
		npcs[id].queue_free()
	npcs.clear()
	npc_tiles.clear()
	for c in customers:
		c.queue_free()
	customers.clear()
	state = {}
	show_title()

func talk(id: String) -> void:
	var d: Dictionary = D.NPCS[id]
	var lines: Array = d["lines"]
	var role: String = d["role"]
	var jobless := unemployed(id)
	if jobless:
		lines = D.UNEMPLOYED[id]["lines"]
		role = D.UNEMPLOYED[id]["role"]
	var first_today: bool = not state["talked"].has(id)
	if first_today:
		state["talked"][id] = true
		state["friend"][id] = mini(250, int(state["friend"][id]) + 15)
	var day_index: int = int(state["day"]) + int(state["season"]) * D.SEASON_DAYS
	var line: String = lines[day_index % lines.size()]
	var liv: int = state["livelihood"].get(id, 70)
	if not jobless and d["trade"] != "":
		if liv < 25:
			line = "I don't know how much longer I can keep this going. Nobody's buying from me anymore."
		elif liv < 45:
			line = "Slow week. Folk aren't buying from me like they used to."
	var hearts := int(state["friend"][id]) / 25
	var text := "%s\n%s\n\n\"%s\"" % [role, "Friendship: %d / 10" % hearts, line]
	var opts := []
	if not jobless and d["sells"].size() > 0:
		opts.append(["Buy", func(): buy_menu(id)])
	if not jobless and (typeof(d["buys"]) == TYPE_STRING or d["buys"].size() > 0):
		opts.append(["Sell to %s" % d["name"].split(" ")[0], func(): sell_menu(id)])
	if id == "greta":
		opts.append(["Tool upgrades", func(): upgrade_menu()])
	opts.append(["Goodbye", close_menu])
	open_menu(d["name"], text, opts)

func buy_menu(id: String) -> void:
	var d: Dictionary = D.NPCS[id]
	var opts := []
	for pair in d["sells"]:
		var item: String = pair[0]
		var price: int = int(round(pair[1] * (0.5 + 0.5 * float(state["market"][item]))))
		opts.append(["%s: %d coins   (you have %d)" % [D.ITEMS[item]["name"], price, count(item)], func(): buy(id, item, price, 1), int(state["coins"]) < price])
		opts.append(["   Buy 5 for %d" % (price * 5), func(): buy(id, item, price, 5), int(state["coins"]) < price * 5])
	opts.append(["Back", func(): talk(id)])
	open_menu("Buy from " + d["name"], "You have %d coins." % state["coins"], opts)

func buy(id: String, item: String, price: int, n: int) -> void:
	if int(state["coins"]) < price * n:
		return
	if not add_item(item, n):
		return
	state["coins"] = int(state["coins"]) - price * n
	state["livelihood"][id] = mini(100, int(state["livelihood"][id]) + 2 * n)
	if not state["bought_from"].has(id):
		state["bought_from"][id] = true
		state["friend"][id] = mini(250, int(state["friend"][id]) + 5)
	buy_menu(id)

func sell_menu(id: String) -> void:
	var d: Dictionary = D.NPCS[id]
	var opts := []
	var offers := []
	if typeof(d["buys"]) == TYPE_STRING:
		for it in state["inv"]:
			if it != null and D.ITEMS[it["id"]].has("base") and D.ITEMS[it["id"]]["kind"] != "tool":
				offers.append([it["id"], int(market_price(it["id"]) * 0.6)])
	else:
		for pair in d["buys"]:
			if count(pair[0]) > 0:
				offers.append([pair[0], int(round(pair[1] * float(state["market"][pair[0]])))])
	for o in offers:
		var item: String = o[0]
		var price: int = o[1]
		opts.append(["Sell %s: %d coins each   (you have %d)" % [D.ITEMS[item]["name"], price, count(item)], func(): sell_to(id, item, price, 1)])
		opts.append(["   Sell all for %d" % (price * count(item)), func(): sell_to(id, item, price, count(item))])
	if offers.is_empty():
		opts.append(["You have nothing they want right now.", func(): pass, true])
	opts.append(["Back", func(): talk(id)])
	open_menu("Sell to " + d["name"], "", opts)

func sell_to(id: String, item: String, price: int, n: int) -> void:
	n = mini(n, count(item))
	if n <= 0:
		return
	remove_item(item, n)
	state["coins"] = int(state["coins"]) + price * n
	state["day_log"]["earned"] = int(state["day_log"]["earned"]) + price * n
	if id != "saffi":
		state["livelihood"][id] = mini(100, int(state["livelihood"][id]) + n)
	toast("Sold %d %s for %d coins." % [n, D.ITEMS[item]["name"], price * n])
	sell_menu(id)

func upgrade_menu() -> void:
	var opts := []
	for u in D.UPGRADES:
		var have := int(state["tools"][u["tool"]]) >= int(u["level"])
		var label: String = "%s: %d coins" % [u["name"], u["price"]]
		if have:
			label = u["name"] + " (owned)"
		opts.append([label, func(): buy_upgrade(u), have or int(state["coins"]) < int(u["price"])])
	opts.append(["Back", func(): talk("greta")])
	open_menu("Greta's upgrades", "Better tools save you time and energy every day. You have %d coins." % state["coins"], opts)

func buy_upgrade(u: Dictionary) -> void:
	state["coins"] = int(state["coins"]) - int(u["price"])
	state["tools"][u["tool"]] = int(u["level"])
	state["livelihood"]["greta"] = mini(100, int(state["livelihood"]["greta"]) + 10)
	toast("Greta hands you the %s." % u["name"])
	upgrade_menu()

func bench_menu() -> void:
	var tailor: bool = state["start_trade"] == "tailor"
	var opts := []
	for r in D.RECIPES:
		var id: String = r["id"]
		var mins: int = r["minutes"] * (1 if tailor else 2)
		if has_perk("quick_stitch"):
			mins /= 2
		var needs := []
		var ok := true
		for m in r["needs"]:
			needs.append("%d %s (have %d)" % [r["needs"][m], D.ITEMS[m]["name"], count(m)])
			if count(m) < int(r["needs"][m]):
				ok = false
		var label := "%s: %s, %s" % [D.ITEMS[id]["name"], ", ".join(needs), "%dh %02dm" % [mins / 60, mins % 60]]
		opts.append([label, func(): craft(r), not ok])
	opts.append(["Close", close_menu])
	var note := "Sewing is your trade, so it goes quickly." if tailor else "You're not a trained tailor, so sewing takes you twice as long."
	open_menu("Sewing bench", note + " Market prices today: shirt %d, gloves %d, hat %d, boots %d." % [market_price("shirt"), market_price("gloves"), market_price("hat"), market_price("boots")], opts)

func craft(r: Dictionary) -> void:
	var tailor: bool = state["start_trade"] == "tailor"
	var mins: int = r["minutes"] * (1 if tailor else 2)
	if has_perk("quick_stitch"):
		mins /= 2
	if int(state["energy"]) < 6:
		toast("Too tired to sew. Eat something or go to bed.")
		return
	var saved := false
	for m in r["needs"]:
		var n: int = r["needs"][m]
		if has_perk("thrifty_cuts") and not saved and rng.randf() < 0.2:
			n -= 1
			saved = true
		if n > 0:
			remove_item(m, n)
	add_item(r["id"], 1)
	spend(mins, 6)
	gain_xp("tailor", 25)
	toast("You made a %s.%s" % [D.ITEMS[r["id"]]["name"], " You saved some material." if saved else ""])
	bench_menu()

func shelf_menu(i: int) -> void:
	var sh: Dictionary = state["shelves"][i]
	var opts := []
	var text := ""
	if sh["id"] != "":
		text = "On this shelf: %d %s at %d coins each (%s price; market price %d)." % [sh["n"], D.ITEMS[sh["id"]]["name"], shelf_price(sh), D.PRICE_TIER_NAMES[int(sh["tier"])], market_price(sh["id"])]
	else:
		text = "This shelf is empty."
	for it in state["inv"]:
		if it == null:
			continue
		var id: String = it["id"]
		var kind: String = D.ITEMS[id]["kind"]
		if kind == "tool" or kind == "seed":
			continue
		if sh["id"] == "" or sh["id"] == id:
			opts.append(["Stock all %s (%d)" % [D.ITEMS[id]["name"], it["n"]], func(): stock(i, id)])
	if sh["id"] != "":
		for tier in D.PRICE_TIERS.size():
			var p := int(round(market_price(sh["id"]) * D.PRICE_TIERS[tier]))
			opts.append(["Set price: %s (%d coins)%s" % [D.PRICE_TIER_NAMES[tier], p, "  <" if tier == int(sh["tier"]) else ""], func(): set_tier(i, tier)])
		opts.append(["Take everything back", func(): unstock(i)])
	opts.append(["Close", close_menu])
	open_menu("Shelf %d" % (i + 1), text + "\n\nHigher prices earn more per sale, but more customers walk away.", opts)

func stock(i: int, id: String) -> void:
	var sh: Dictionary = state["shelves"][i]
	var n := count(id)
	remove_item(id, n)
	sh["id"] = id
	sh["n"] = int(sh["n"]) + n
	shelf_menu(i)

func set_tier(i: int, tier: int) -> void:
	state["shelves"][i]["tier"] = tier
	shelf_menu(i)

func unstock(i: int) -> void:
	var sh: Dictionary = state["shelves"][i]
	if add_item(sh["id"], int(sh["n"])):
		sh["id"] = ""
		sh["n"] = 0
	shelf_menu(i)

func board_menu() -> void:
	var lines := []
	for id in ["wheat", "cotton", "leather", "shirt", "gloves", "hat", "boots", "bread", "stew"]:
		var m: float = state["market"][id]
		var trend := "steady"
		if m > 1.08:
			trend = "high"
		elif m < 0.92:
			trend = "low"
		lines.append("%s: %d coins (%s)" % [D.ITEMS[id]["name"], market_price(id), trend])
	var ev: String = state["event"]
	var head := ("News: " + ev + "\n\n") if ev != "" else ""
	open_menu("Market board", head + "\n".join(lines), [["Close", close_menu]])

func skills_menu() -> void:
	var pts := skill_points()
	var opts := []
	for p in D.PERKS:
		var pk: Dictionary = D.PERKS[p]
		var owned := has_perk(p)
		var label := "%s %s (%d pt): %s" % [D.TRADES[pk["path"]], pk["name"], pk["cost"], pk["text"]]
		if owned:
			label = "Learned: %s. %s" % [pk["name"], pk["text"]]
		opts.append([label, func(): learn(p), owned or pts < int(pk["cost"])])
	opts.append(["Close", close_menu])
	open_menu("Skills", "Farmer level %d (%d xp)   Tailor level %d (%d xp)\nSkill points to spend: %d\n\nYou earn a point each time a path levels up. Practise a path to level it." % [level("farmer"), state["xp"]["farmer"], level("tailor"), state["xp"]["tailor"], pts], opts)

func learn(p: String) -> void:
	var pk: Dictionary = D.PERKS[p]
	if skill_points() < int(pk["cost"]):
		return
	state["perks"].append(p)
	state["spent_points"] = int(state["spent_points"]) + int(pk["cost"])
	toast("Learned %s." % pk["name"])
	skills_menu()
