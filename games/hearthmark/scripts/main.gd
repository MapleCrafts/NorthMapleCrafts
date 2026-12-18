extends Node2D
## ---------------------------------------------------------------------------
## Main: the game's conductor. It builds the scene, reads input, moves the
## player and camera, runs the clock, the store's customers and co-op, and
## hands everything else to the other scripts:
##
##   data.gd        content tables (items, recipes, villagers...)
##   game_state.gd  the saved game and its rules
##   actions.gd     what players can do (runs on the host)
##   screens.gd     every dialog box
##   world.gd       the town map        art.gd     placeholder drawing
##   actors.gd      people and animals  overlay.gd crops, rocks, shelf goods
##   hud.gd         on-screen display   menu.gd    the dialog box widget
##   net.gd         online co-op    delve.gd   the Old Town under the well
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const GameState = preload("res://scripts/game_state.gd")
const WorldScript = preload("res://scripts/world.gd")
const Actors = preload("res://scripts/actors.gd")
const Routines = preload("res://scripts/routines.gd")
const Town = preload("res://scripts/town.gd")
const OverlayScript = preload("res://scripts/overlay.gd")
const PackScript = preload("res://scripts/inventory.gd")
const MapScript = preload("res://scripts/mapview.gd")
const HudScript = preload("res://scripts/hud.gd")
const MenuScript = preload("res://scripts/menu.gd")
const Screens = preload("res://scripts/screens.gd")
const Actions = preload("res://scripts/actions.gd")
const NetScript = preload("res://scripts/net.gd")
const DelveScript = preload("res://scripts/delve.gd")
const LightsScript = preload("res://scripts/lights.gd")
const FxScript = preload("res://scripts/fx.gd")
const AmbientScript = preload("res://scripts/ambient.gd")
const SfxScript = preload("res://scripts/sfx.gd")

const T := 32
const WALK_SPEED := 150.0
const PROFILE_PATH := "user://profile.cfg"
const WELL_EXIT := Vector2i(166, 49)   # where you climb back out of the delve

## What each trade's shopkeeper wears (placeholder until real sprites exist).
const PLAYER_LOOKS := {
	"tailor": {"body": Color(0.55, 0.3, 0.55), "hat": Color(0.25, 0.18, 0.25), "hair": Color(0.3, 0.18, 0.1)},
	"cook": {"body": Color(0.9, 0.88, 0.82), "hat": Color(0.97, 0.97, 0.97), "hair": Color(0.55, 0.3, 0.15)},
	"smith": {"body": Color(0.38, 0.38, 0.44), "hat": Color(0.18, 0.18, 0.2), "hair": Color(0.15, 0.12, 0.1)},
	"rancher": {"body": Color(0.6, 0.38, 0.22), "hat": Color(0.4, 0.28, 0.15), "hair": Color(0.75, 0.55, 0.3)},
	"farmer": {"body": Color(0.35, 0.55, 0.3), "hat": Color(0.88, 0.78, 0.45), "hair": Color(0.45, 0.28, 0.15)},
}

# --- the pieces of the game
var gs: GameState
var actions: Actions
var screens: Screens
var world
var overlay
var hud
var pack   # inventory.gd: the pack screen (I / Tab)
var mapview   # mapview.gd: the map screen (M)
var menu
var net
var delve            # the Old Town floors (runs on this machine only)
var player: Actors.Person
var sorted: Node2D   # the y-sorted layer
var cam: Camera2D
var shade: CanvasModulate
var lights           # evening lamps and your lantern (lights.gd)
var fx               # bits, sparkles and floating words (fx.gd)
var sfx              # sound effects and music (sfx.gd)
var settings_shake := true      # screen shake on/off (pause menu > Settings)
var settings_fullscreen := false
var settings_hints := true      # the controls line at the bottom of the screen
var step_timer := 0.0           # footsteps
var coins_seen := -1            # to chime when coins come in
var using_pad := false          # last input came from a controller (changes the button names shown)
var shake := 0.0     # screen shake left (0..1)
var inv_seen := {}   # item -> count last frame, to show "+2 Wheat" when you gain things
var ui: CanvasLayer

# --- people and animals on the map
var npcs := {}          # villager id -> Person
var npc_tiles := {}     # Vector2i -> villager id (they block that tile)
var npc_home := {}      # villager id -> their spot today (home, moved-to home)
var walkers := {}       # villager ids that follow a daily routine
var walk_grid: AStarGrid2D
var npc_layout := ""    # which trades were out of work when villagers were placed
var animal_nodes := []  # Animal, one per entry in gs.s["animals"]
var customers := []     # host: shoppers walking in the store
var crowd_nodes := []   # partner: copies of the host's shoppers
var remotes := {}       # partner name -> Person

# --- this machine
var me := ""                 # my player name (the key into gs.s["players"])
var exit_door := Vector2i.ZERO   # the property door I came in through
var current_home := ""           # the home I'm inside (a trade name), or "" outdoors
var profile_name := "Shopkeeper"
var last_address := ""
var pending_join := {}       # name and trade to send once connected
var awaiting_refresh := false
var selected := 0
var in_title := true
var area_name := ""
var anim := 0.0
var minute_acc := 0.0
var next_customer := 0.0
var tool_cooldown := 0.0
var toasts := []
var ground_life: Node2D
var air_life: Node2D

# ============================================================ set-up

func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.05, 0.04, 0.06))
	setup_input()
	sfx = SfxScript.new()
	add_child(sfx)
	load_profile()
	world = WorldScript.new()
	add_child(world)
	overlay = OverlayScript.new()
	overlay.game = self
	add_child(overlay)
	delve = DelveScript.new()
	delve.game = self
	delve.visible = false
	add_child(delve)
	ground_life = AmbientScript.new()   # swaying grass, under everyone
	ground_life.game = self
	add_child(ground_life)
	sorted = Node2D.new()   # people, trees, buildings and props, drawn by how far down they stand
	sorted.y_sort_enabled = true
	add_child(sorted)
	world.make_standing(sorted)
	fx = FxScript.new()
	fx.z_index = 5
	player = Actors.Person.new()
	sorted.add_child(player)
	cam = Camera2D.new()
	cam.zoom = Vector2(2, 2)   # 4 screen px per art pixel at 720p (6 at 1080p): crisp, even pixels
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 8.0
	player.add_child(cam)
	add_child(fx)
	air_life = AmbientScript.new()      # butterflies, birds, leaves, smoke, fireflies
	air_life.game = self
	air_life.layer = "air"
	air_life.z_index = 4
	add_child(air_life)
	shade = CanvasModulate.new()
	add_child(shade)
	lights = LightsScript.new()
	lights.game = self
	add_child(lights)
	lights.setup(world)
	ui = CanvasLayer.new()
	ui.layer = 10
	add_child(ui)
	hud = HudScript.new()
	hud.game = self
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(hud)
	pack = PackScript.new()
	pack.game = self
	pack.set_anchors_preset(Control.PRESET_FULL_RECT)
	pack.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pack.visible = false
	ui.add_child(pack)
	mapview = MapScript.new()
	mapview.game = self
	mapview.set_anchors_preset(Control.PRESET_FULL_RECT)
	mapview.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mapview.visible = false
	ui.add_child(mapview)
	menu = MenuScript.new()
	menu.sfx = sfx
	ui.add_child(menu)
	net = NetScript.new()
	net.name = "Net"
	net.game = self
	add_child(net)
	gs = GameState.new()
	gs.toast = state_toast
	actions = Actions.new(gs, world)
	screens = Screens.new(self)
	player.position = Vector2(85, 55) * T
	screens.title()
	setup_debug()

func load_profile() -> void:
	var cfg := ConfigFile.new()
	var fallback := OS.get_environment("USER")
	if fallback == "":
		fallback = OS.get_environment("USERNAME")
	fallback = fallback.capitalize() if fallback != "" else "Shopkeeper"
	if cfg.load(PROFILE_PATH) == OK:
		profile_name = cfg.get_value("player", "name", fallback)
		last_address = cfg.get_value("player", "last_address", "")
	else:
		profile_name = fallback
	sfx.sfx_volume = cfg.get_value("settings", "sfx", 0.8)
	sfx.music_volume = cfg.get_value("settings", "music", 0.6)
	settings_shake = cfg.get_value("settings", "shake", true)
	settings_hints = cfg.get_value("settings", "hints", true)
	settings_fullscreen = cfg.get_value("settings", "fullscreen", false)
	apply_fullscreen()

func save_profile() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("player", "name", profile_name)
	cfg.set_value("player", "last_address", last_address)
	cfg.set_value("settings", "sfx", sfx.sfx_volume)
	cfg.set_value("settings", "music", sfx.music_volume)
	cfg.set_value("settings", "shake", settings_shake)
	cfg.set_value("settings", "hints", settings_hints)
	cfg.set_value("settings", "fullscreen", settings_fullscreen)
	cfg.save(PROFILE_PATH)

func apply_fullscreen() -> void:
	if OS.has_feature("web"):
		return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if settings_fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)

## Keyboard, mouse and Xbox controller bindings.
func setup_input() -> void:
	var keys := {
		"move_left": [KEY_A, KEY_LEFT], "move_right": [KEY_D, KEY_RIGHT],
		"move_up": [KEY_W, KEY_UP], "move_down": [KEY_S, KEY_DOWN],
		"act": [KEY_E], "tool": [KEY_SPACE, KEY_C], "prev": [KEY_Q], "next": [KEY_R],
		"skills": [KEY_K], "help": [KEY_H, KEY_F1], "back": [KEY_ESCAPE],
		"pack": [KEY_I, KEY_TAB], "map": [KEY_M],
	}
	var pad := {
		"move_left": JOY_BUTTON_DPAD_LEFT, "move_right": JOY_BUTTON_DPAD_RIGHT,
		"move_up": JOY_BUTTON_DPAD_UP, "move_down": JOY_BUTTON_DPAD_DOWN,
		"act": JOY_BUTTON_A, "tool": JOY_BUTTON_X, "prev": JOY_BUTTON_LEFT_SHOULDER,
		"next": JOY_BUTTON_RIGHT_SHOULDER, "skills": JOY_BUTTON_Y, "help": JOY_BUTTON_START,
		"back": JOY_BUTTON_B, "pack": JOY_BUTTON_BACK, "map": JOY_BUTTON_RIGHT_STICK,
	}
	for action in keys:
		if not InputMap.has_action(action):
			InputMap.add_action(action, 0.3)
		for k in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)
		var jb := InputEventJoypadButton.new()
		jb.button_index = pad[action]
		InputMap.action_add_event(action, jb)
	var sticks := [["move_left", JOY_AXIS_LEFT_X, -1.0], ["move_right", JOY_AXIS_LEFT_X, 1.0],
		["move_up", JOY_AXIS_LEFT_Y, -1.0], ["move_down", JOY_AXIS_LEFT_Y, 1.0],
		["ui_left", JOY_AXIS_LEFT_X, -1.0], ["ui_right", JOY_AXIS_LEFT_X, 1.0],
		["ui_up", JOY_AXIS_LEFT_Y, -1.0], ["ui_down", JOY_AXIS_LEFT_Y, 1.0]]
	for a in sticks:
		var ev := InputEventJoypadMotion.new()
		ev.axis = a[1]
		ev.axis_value = a[2]
		InputMap.action_add_event(a[0], ev)
	for pair in [["ui_up", JOY_BUTTON_DPAD_UP], ["ui_down", JOY_BUTTON_DPAD_DOWN], ["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:
		var jb := InputEventJoypadButton.new()
		jb.button_index = pair[1]
		InputMap.action_add_event(pair[0], jb)

# ============================================================ sessions

## True while a menu or the pack is open: you stand still, and solo play pauses.
func ui_busy() -> bool:
	return menu.is_open() or (pack != null and pack.visible) or (mapview != null and mapview.visible)

func is_client() -> bool:
	return net.is_client()

func is_host() -> bool:
	return not net.is_client()

func new_game(trade: String) -> void:
	gs.new_game(trade, profile_name)
	me = profile_name
	start_session()
	screens.intro(trade)

func continue_game() -> void:
	if not gs.load_save():
		screens.show("Couldn't load", "That save is from an older test build, so it can't be continued. Start a new store instead.", [["OK", screens.title]])
		return
	me = gs.s["host"]
	start_session()
	screens.close()
	toast("Welcome back. Press H or Start for help.")

func start_session() -> void:
	in_title = false
	world.set_shop_room(gs.shop_home())
	npc_layout = "?"
	refresh_people()
	go_home(gs.trade_of(me))
	next_customer = maxf(Data.SHOP_OPEN, float(gs.s["minutes"])) + randf_range(0, 20)
	teleport(bed_spot())

## Back to the title screen (also used when a co-op connection ends).
func leave_session(reason: String) -> void:
	if not in_title and is_host() and not gs.s.is_empty():
		gs.save()
	net.stop()
	for n in npcs.values() + animal_nodes + customers + crowd_nodes + remotes.values():
		n.queue_free()
	npcs.clear()
	npc_tiles.clear()
	animal_nodes.clear()
	customers.clear()
	crowd_nodes.clear()
	remotes.clear()
	gs.s = {}
	in_title = true
	pending_join = {}
	if reason != "":
		screens.show("Hearthmark", reason, [["OK", screens.title]])
	else:
		screens.title()

func open_coop() -> void:
	if net.host():
		toast("Your store is open. Your partner can join now.")
		screens.coop_info()
	else:
		screens.show("Couldn't open co-op", "Port %d is busy. Is another copy of Hearthmark open?" % net.PORT, [["OK", screens.close]])

func join(pname: String, address: String, trade: String) -> void:
	if pname != "":
		profile_name = pname
	if address == "":
		toast("Type the host's address first.")
		return
	last_address = address
	save_profile()
	pending_join = {"name": profile_name, "trade": trade}
	if net.join(address):
		screens.connecting(address)
	else:
		screens.show("Couldn't connect", "That address doesn't look right.", [["OK", screens.join]])

## Partner: the connection is up, so introduce ourselves to the host.
func connected() -> void:
	if not pending_join.is_empty():
		net.say_hello(pending_join["name"], pending_join["trade"])

## Partner: the host let us in.
func joined_as(pname: String, state: Dictionary) -> void:
	me = pname
	gs.s = state
	start_session()
	teleport(exit_door + Vector2i(0, 1))
	var trade: String = gs.trade_of(me)
	screens.show("You joined %s's store" % gs.s["host"],
		"You're the store's %s. Coins, pack and shelves are shared with your partners, but your lantern is your own.\n\nThe day ends when everyone is in bed. Press H or Start for help." % Data.TRADES[trade].to_lower(),
		[["Start", screens.close]])

## Host: a partner arrived.
func player_joined(pname: String, trade: String) -> void:
	var is_new: bool = not gs.s["players"].has(pname)
	gs.add_player(pname, pname, trade)
	if is_new:
		toast("%s joined the store as a %s." % [pname, Data.TRADES[trade].to_lower()])
	else:
		toast("%s is back." % pname)
	refresh_people()
	net.dirty = true

## Host: a partner left (or lost connection).
func player_left(pname: String) -> void:
	if remotes.has(pname):
		remotes[pname].queue_free()
		remotes.erase(pname)
	gs.s["sleeping"].erase(pname)
	toast("%s left the store." % pname)
	check_all_asleep()

## Everyone currently playing, starting with me.
func online_players() -> Array:
	var out := [me]
	if is_host():
		out.append_array(net.peer_to_name.values())
	else:
		out.append_array(remotes.keys())
	return out

# ============================================================ actions

## Every button press that changes the game comes through here. The host runs
## it at once; a partner sends it to the host and waits for the new state.
func do(action: String, args: Dictionary = {}) -> void:
	if is_client():
		awaiting_refresh = true
		net.send_action(action, args)
	else:
		perform(me, action, args)

## Host only: run an action for any player.
func perform(pid: String, action: String, args: Dictionary) -> void:
	actions.perform(pid, action, args)
	if action == "sleep":
		check_all_asleep()
	if action == "buy_animal":
		refresh_people()
	net.dirty = true
	screens.refresh()

## Messages from the rules (game_state.gd / actions.gd). On the host they are
## also sent to partners; pid "" means everyone.
func state_toast(msg: String, pid: String = "") -> void:
	if pid == "" or pid == me:
		toast(msg)
		if "new skill point" in msg:
			sfx.play("levelup")
	if net.active() and not is_client():
		net.toast_to.rpc(msg, pid)

func toast(text: String) -> void:
	toasts.append({"text": text, "t": 4.0})
	if toasts.size() > 5:
		toasts.pop_front()

## Partner: the host sent the latest state.
func receive_state(state: Dictionary) -> void:
	gs.s = state
	refresh_people()
	if awaiting_refresh or menu.last_title == "Sleeping":
		awaiting_refresh = false
		screens.refresh()

# ============================================================ sleep and days

func go_to_sleep() -> void:
	sfx.play("sleep")
	screens.sleeping()
	do("sleep")

func check_all_asleep() -> void:
	if is_client() or in_title:
		return
	for pid in online_players():
		if not gs.s["sleeping"].has(pid):
			return
	run_night(false)

## Host: ends the day for everyone.
func run_night(passed_out: bool) -> void:
	var lines: Array = actions.end_day(passed_out)
	gs.save()
	for c in customers:
		c.queue_free()
	customers.clear()
	next_customer = Data.SHOP_OPEN + randf_range(0, 20)
	if net.active():
		net.morning.rpc(lines, gs.s)
	wake_up(lines)

func wake_up(lines: Array) -> void:
	go_home(gs.trade_of(me))
	teleport(bed_spot())
	refresh_people()
	screens.day_end(lines)

## Where I wake up: beside the bed in my own home, one space per player.
func bed_spot() -> Vector2i:
	var i: int = maxi(0, gs.s["players"].keys().find(me))
	return world.bed_in(current_home) + Vector2i(-i, 0)

# ============================================================ villagers, animals, partners

## Puts villagers and animals where the current state says they should be.
## How a player of `trade` looks: art/player_<trade>.png, or coloured shapes.
func look_for(trade: String) -> Dictionary:
	var l: Dictionary = PLAYER_LOOKS.get(trade, PLAYER_LOOKS["tailor"]).duplicate()
	l["sprite"] = "player_" + trade
	return l

func refresh_people() -> void:
	var layout: String = ",".join(gs.s["owned"]) + str(tent_village()) + str(gs.festival_today().is_empty()) + gs.s.get("spouse", "")
	if layout != npc_layout:
		npc_layout = layout
		spawn_npcs()
	var list: Array = gs.s["animals"]
	if animal_nodes.size() != list.size():
		for a in animal_nodes:
			a.queue_free()
		animal_nodes.clear()
		for i in list.size():
			var node := Actors.Animal.new()
			node.data = list[i]
			node.pen = world.PEN
			node.position = Vector2(world.PEN.position.x + 1 + (i % 4) * 1.4, world.PEN.position.y + 1 + (i / 4) * 2.5) * T
			sorted.add_child(node)
			animal_nodes.append(node)
	else:
		for i in list.size():
			animal_nodes[i].data = list[i]   # new state, same animals
	player.look = look_for(gs.trade_of(me))

## True once bought-out villagers have lost their homes and camp in the tents.
func tent_village() -> bool:
	return gs.homeless_now()

## Your spouse works their trade during store hours and is home otherwise.
func spouse_home() -> bool:
	var m: int = gs.s["minutes"]
	return gs.s.get("spouse", "") != "" and (m < Data.SHOP_OPEN or m >= Data.SHOP_CLOSE)

func spawn_npcs() -> void:
	for n in npcs.values():
		n.queue_free()
	npcs.clear()
	npc_tiles.clear()
	npc_home.clear()
	walkers.clear()
	walk_grid = Routines.make_grid(world)
	var tent_i := 0
	var fest_i := 0
	var festival: bool = not gs.festival_today().is_empty()
	for id in Data.NPCS:
		var d: Dictionary = Data.NPCS[id]
		var p := Actors.Person.new()
		p.look = {"body": d["body"], "hat": d["hat"], "hair": d["hair"], "sprite": "npc_" + id}
		p.title = d["name"].split(" ")[0]
		sorted.add_child(p)
		npcs[id] = p
		var status: String = gs.villager_status(id)
		npc_home[id] = home_room_of(id)
		if status == "homeless":
			p.look["body"] = d["body"].darkened(0.4)
			p.look["tint"] = Color(0.72, 0.68, 0.66)   # worn and dusty
			p.position = Routines.centre(Data.TENT_VILLAGE[tent_i])
			tent_i += 1
		elif festival and fest_i < Data.FESTIVAL_SPOTS.size():
			p.position = Routines.centre(Data.FESTIVAL_SPOTS[fest_i])   # everyone's at the festival in the square
			fest_i += 1
		else:
			walkers[id] = true   # follows their own day (routines.gd)
			Routines.place_at(p, walk_grid, villager_goal(id))
		npc_tiles[Routines.tile_of(p.position)] = id

## The room `id` sleeps in: their own home, the boarding house once bought
## out, or your home once you're married.
func home_room_of(id: String) -> String:
	if id == gs.s.get("spouse", ""):
		return gs.trade_of(gs.s["host"])
	if gs.villager_status(id) == "moved":
		return "boarding"
	return Town.HOME_OF.get(id, "")

## Where villager `id` wants to be right now (routines.gd explains goals).
func villager_goal(id: String) -> Dictionary:
	var m: int = int(gs.s["minutes"])
	var weekday: int = (int(gs.s["day"]) - 1 + int(gs.s["season"]) * Data.SEASON_DAYS) % 7
	var idle: bool = gs.villager_status(id) != "working"
	var e: Array = Routines.entry_now(id, m, weekday, bool(gs.s["rain"]), idle)
	var work: String = "" if idle else Routines.WORK.get(id, "")
	if id == gs.s.get("spouse", "") and (m < Data.SHOP_OPEN or m >= Data.SHOP_CLOSE) and e[1] != "bed":
		e[1] = "home"   # married: evenings at home with you
	var g: Dictionary = Routines.resolve(world, id, e[1], npc_home[id], work, m, e[0])
	g["busy"] = str(e[1]).begins_with("work")
	if id == gs.s.get("spouse", "") and g["hide"]:
		g["hide"] = false   # your spouse sleeps beside you: you see them at home
	return g

func move_remote(pname: String, p: Vector2, facing: Vector2i, moving: bool, home: String = "") -> void:
	if pname == me or in_title:
		return
	if not remotes.has(pname):
		var r := Actors.Person.new()
		r.title = pname
		r.is_player = true
		sorted.add_child(r)
		remotes[pname] = r
	var node: Actors.Person = remotes[pname]
	node.look = look_for(gs.trade_of(pname))
	node.position = p
	node.facing = facing
	node.moving = moving
	node.visible = home == current_home   # partners in another home aren't drawn in this one

# ============================================================ the store's customers (host)

func tick_shop() -> void:
	var m: int = gs.s["minutes"]
	if m < Data.SHOP_OPEN or m > Data.SHOP_CLOSE or m < next_customer:
		return
	next_customer = m + randf_range(20, 45) * (1.0 if someone_in_store() else 1.6) * (0.5 if not gs.festival_today().is_empty() else 1.0)
	var stocked := []
	for i in gs.s["shelves"].size():
		if gs.s["shelves"][i]["id"] != "":
			stocked.append(i)
	if stocked.is_empty() or customers.size() >= 3:
		return
	var c := Actors.Customer.new()
	c.look = {"body": Color.from_hsv(randf(), 0.4, 0.75), "hat": Color.from_hsv(randf(), 0.3, 0.45), "hair": Color.from_hsv(randf() * 0.1, 0.5, randf_range(0.15, 0.6)), "sprite": "customer_%d" % randi_range(1, 4)}
	c.shelf = stocked[randi() % stocked.size()]
	c.position = Vector2(world.store_door_in) * T + Vector2(16, 10)
	c.target = Vector2(world.shelf_tiles[c.shelf] + Vector2i(0, 1)) * T + Vector2(16, 26)
	sorted.add_child(c)
	customers.append(c)

func someone_in_store() -> bool:
	if in_shop():
		return true
	for r in remotes.values():
		if world.room_at(Vector2i(r.position / T)) == world.shop_room:
			return true
	return false

func update_customers(delta: float) -> void:
	for c in customers.duplicate():
		var to: Vector2 = c.target - c.position
		if c.phase == 1:
			c.wait -= delta
			c.moving = false
			if c.wait <= 0:
				var before: int = gs.s["coins"]
				var sold: bool = actions.customer_decides(c.shelf, someone_in_store())
				var above: Vector2 = c.position + Vector2(0, -60)
				if sold:
					fx.float_text(above, "+%d" % (int(gs.s["coins"]) - before), Color(1, 0.85, 0.3))
					if c.visible:
						sfx.play("sell")
				else:
					fx.float_text(above, "Too pricey", Color(0.85, 0.8, 0.75))
				net.dirty = true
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

## Host: shoppers as plain data, for partners to draw.
func crowd_snapshot() -> Array:
	var out := []
	for c in customers:
		out.append([c.position, c.facing, c.moving, c.look["body"], c.look["hat"], c.look["hair"], c.look.get("sprite", "")])
	return out

## Partner: draw the host's shoppers.
func show_crowd(list: Array) -> void:
	if in_title:
		return
	while crowd_nodes.size() < list.size():
		var c := Actors.Person.new()
		sorted.add_child(c)
		crowd_nodes.append(c)
	while crowd_nodes.size() > list.size():
		crowd_nodes.pop_back().queue_free()
	for i in list.size():
		var e: Array = list[i]
		var c: Actors.Person = crowd_nodes[i]
		c.position = e[0]
		c.facing = e[1]
		c.moving = e[2]
		c.look = {"body": e[3], "hat": e[4], "hair": e[5], "sprite": e[6] if e.size() > 6 else ""}

# ============================================================ the main loop

func _process(delta: float) -> void:
	anim += delta
	tool_cooldown = maxf(0.0, tool_cooldown - delta)
	for m in toasts:
		m["t"] -= delta
	toasts = toasts.filter(func(m): return m["t"] > 0)
	if in_title or gs.s.is_empty():
		sfx.music("day")
		sfx.ambience("birds")
		title_drift(delta)
		return
	player.visible = true
	Actors.Person.focus = player.position
	pick_music()
	watch_coins()
	world.set_season(int(gs.s["season"]))
	area_name = delve.area_name() if in_delve() else world.zone_name(player_tile())
	update_light()
	fade_cover(delta)
	sway_trees()
	watch_pack()
	shake = maxf(0.0, shake - delta * 3.0)
	cam.offset = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * 7.0 * shake * shake if settings_shake else Vector2.ZERO
	if menu.is_open() and pack.visible:
		pack.close()
	if ui_busy():
		player.moving = false
	else:
		move_player(delta)
	for id in npcs:
		npcs[id].bubble = not gs.s["talked"].has(id)
		npcs[id].wants = gs.request_for(id) >= 0
	move_villagers(delta)
	if is_client():
		return
	# Host: the clock. Solo play pauses while a menu is open; co-op never pauses.
	var paused: bool = ui_busy() and net.peer_to_name.is_empty()
	if paused:
		return
	minute_acc += delta
	while minute_acc >= Data.SECONDS_PER_MINUTE:
		minute_acc -= Data.SECONDS_PER_MINUTE
		gs.s["minutes"] = int(gs.s["minutes"]) + 1
		gs.tick_stations()
		tick_shop()
		if int(gs.s["minutes"]) % 30 == 0:
			refresh_people()
	update_customers(delta)
	if int(gs.s["minutes"]) >= Data.DAY_END:
		run_night(true)

## Trees lean gently with the wind (the skew pivots on the trunk's foot).
func sway_trees() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var wind: float = air_life.wind if air_life else 0.5
	var view := Rect2(player.position - Vector2(700, 450), Vector2(1400, 900))
	for st in world.standing:
		if st.kind == "tree" and view.has_point(st.position):
			st.skew = sin(t * 1.3 + st.position.x * 0.013) * (0.012 + wind * 0.022)

## Villagers walk their daily routines (see routines.gd). Runs on every
## machine in co-op: the goals come from the shared clock, so everyone sees
## people heading to the same places.
func move_villagers(delta: float) -> void:
	if walk_grid == null or in_delve():
		return
	var stop: bool = ui_busy()
	Routines.taken.clear()
	for t in body_tiles(player.position):   # every tile your feet touch, so nobody walks into you
		Routines.taken[t] = player
	for id in npcs:
		if npcs[id].visible:
			Routines.taken[Routines.tile_of(npcs[id].position)] = npcs[id]
	npc_tiles.clear()
	for id in npcs:
		var n: Actors.Person = npcs[id]
		if walkers.has(id) and not stop:
			var goal := villager_goal(id)
			n.set_meta("busy", goal["busy"])
			Routines.taken.erase(Routines.tile_of(n.position))
			Routines.step(n, world, walk_grid, goal, delta)
			if n.visible:
				Routines.taken[Routines.tile_of(n.position)] = n
		elif stop:
			n.moving = false
		if n.visible:
			npc_tiles[Routines.tile_of(n.position)] = id
	# standing villagers turn to you when you're close, or chat with a neighbour
	var ids := npcs.keys()
	for i in ids.size():
		var n: Actors.Person = npcs[ids[i]]
		n.chatting = false
		if n.moving or not n.visible:
			continue
		if n.position.distance_to(player.position) < 60 and world.interact.get(Routines.tile_of(n.position) + n.facing, {}).get("type", "") != "counter":
			n.facing = face_dir(player.position - n.position)
			continue
		if n.get_meta("busy", false):   # at work: eyes on the job
			continue
		if n.position.distance_to(player.position) < 60:
			n.facing = face_dir(player.position - n.position)
			continue
		for j in ids.size():
			var o: Actors.Person = npcs[ids[j]]
			if j != i and not o.moving and o.visible and n.position.distance_to(o.position) < 50:
				n.facing = face_dir(o.position - n.position)
				n.chatting = (i + int(Time.get_ticks_msec() / 2500)) % 2 == 0   # take turns talking
				break

func face_dir(d: Vector2) -> Vector2i:
	if absf(d.x) > absf(d.y):
		return Vector2i(int(signf(d.x)), 0)
	return Vector2i(0, int(signf(d.y)) if d.y != 0 else 1)

func move_player(delta: float) -> void:
	var v := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	player.moving = v.length() > 0.1
	if player.moving:
		if absf(v.x) > absf(v.y):
			player.facing = Vector2i(int(sign(v.x)), 0)
		else:
			player.facing = Vector2i(0, int(sign(v.y)))
		# a low lantern slows your walk
		var g: int = gs.grit(me)
		var speed := WALK_SPEED * (0.6 if g <= 0 else (0.85 if g < 30 else 1.0))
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
		step_timer -= delta * speed / WALK_SPEED
		if step_timer <= 0:
			step_timer = 0.3
			sfx.play(step_sound(), 0.8, 0.12)
	# walking out of a room puts you back outside its front door
	var rm: String = world.room_at(player_tile())
	if rm != "" and player_tile() == world.rooms[rm]["door_in"]:
		sfx.play("door")
		current_home = ""
		teleport(world.rooms[rm]["door"] + Vector2i(0, 1))
		player.facing = Vector2i(0, 1)

## Behind the title screen: a slow drift across town in the late afternoon.
func title_drift(delta: float) -> void:
	player.visible = false
	current_home = ""
	if world.standing.size() > 0 and last_where != "out":
		last_where = "out"
		world.show_outdoors(true)
	update_camera_limits()
	player.position += Vector2(18.0 * delta, 0)
	if player.position.x > 140 * T or player.position.y < 20 * T:
		player.position = Vector2(60, 56) * T
		cam.reset_smoothing()
	shade.color = Color(1.0, 0.88, 0.76)
	lights.update(0.25, "out", 100, delta)
	lights.player_light.enabled = false

## Day tune, night tune, or the Old Town.
func pick_music() -> void:
	var m: int = gs.s["minutes"]
	var night: bool = m >= 1200 or m < 330
	if in_delve():
		sfx.music("delve")
	elif night:
		sfx.music("night")
	else:
		sfx.music("day")
	var air := ""
	if not in_delve() and not indoors():
		if gs.s["rain"] and int(gs.s["season"]) != 3:
			air = "rain"
		elif int(gs.s["season"]) != 3:
			air = "crickets" if night else ("birds" if m < 1140 else "")
	sfx.ambience(air)

func watch_coins() -> void:
	var c: int = gs.s["coins"]
	if coins_seen >= 0 and c > coins_seen:
		sfx.play("coin")
		hud.coin_flash(c - coins_seen)
	coins_seen = c

## Shows "+2 Wheat" over your head whenever the pack gains something.
func watch_pack() -> void:
	var now := {}
	for it in gs.s["inv"]:
		if it != null:
			now[it["id"]] = int(now.get(it["id"], 0)) + int(it["n"])
	if not inv_seen.is_empty():
		var y := 0
		for id in now:
			var gain: int = now[id] - int(inv_seen.get(id, 0))
			if gain > 0 and Data.ITEMS[id]["kind"] != "tool":
				fx.float_text(player.position + Vector2(0, -64 - y), "+%d %s" % [gain, gs.item_name(id)], Color(1, 0.95, 0.75))
				y += 16
				sfx.play("pickup", 0.7)
	inv_seen = now

func add_shake(amount: float) -> void:
	shake = minf(1.0, shake + amount)

## The look and feel of using a tool on tile t (runs before the action).
func tool_fx(id: String, t: Vector2i) -> void:
	var k := GameState.key(t)
	var c := Vector2(t) * T + Vector2(16, 20)
	var kind: String = Data.ITEMS[id]["kind"]
	if in_delve():
		return
	match id:
		"hoe":
			if world.is_tillable(t) and not gs.s["tilled"].has(k):
				fx.burst(c, [Color(0.45, 0.3, 0.18), Color(0.55, 0.38, 0.22), Color(0.35, 0.5, 0.22)], 9)
				sfx.play("dig")
		"can":
			if gs.s["tilled"].has(k):
				fx.splash(c)
				sfx.play("water")
		"pickaxe":
			if gs.s["rocks"].has(k):
				var kind_r: String = gs.s["rocks"][k]
				var hp: int = Data.ROCK_HP.get(kind_r, 4)
				var after: int = int(gs.s.get("rock_hits", {}).get(k, 0)) + pick_power()
				jolt(k)
				if after < hp:
					rock_chip(c, kind_r, float(after) / hp)
				else:
					fx.burst(c, [Color(0.6, 0.58, 0.55), Color(0.45, 0.43, 0.42), Color(0.75, 0.72, 0.68)], 16, 140.0)
					add_shake(0.4)
					sfx.play("rock_break")
			else:
				sfx.play("swish")
		_:
			if kind == "seed" and gs.s["tilled"].has(k) and gs.s["tilled"][k]["crop"] == "":
				fx.burst(c, [Color(0.4, 0.65, 0.3), Color(0.6, 0.8, 0.4)], 5, 50.0)
				sfx.play("plant")
			elif kind == "tool":
				sfx.play("swish")

## How hard one pickaxe swing hits (Data.PICK_POWER, +1 with Strong Swing).
func pick_power() -> int:
	return Data.PICK_POWER[clampi(int(gs.s["tools"]["pickaxe"]), 1, 2)] + (1 if gs.has_perk("strong_swing") else 0)

## A swing that doesn't break the rock yet: chips fly, it shudders, a click.
func rock_chip(at: Vector2, kind: String, frac: float) -> void:
	var cols := [Color(0.6, 0.58, 0.55), Color(0.45, 0.43, 0.42)]
	if kind == "ore":
		cols.append(Color(0.85, 0.5, 0.3))
	elif kind == "coal":
		cols = [Color(0.2, 0.18, 0.22), Color(0.35, 0.33, 0.38)]
	elif kind == "strayheart":
		cols = [Color(0.25, 0.2, 0.3), Color(0.35, 0.9, 0.82), Color(0.9, 0.4, 0.85)]
	elif kind == "coldstar":
		cols = [Color(0.85, 0.92, 1.0), Color(1, 1, 1), Color(0.6, 0.75, 0.95)]
	fx.burst(at, cols, 4 + int(frac * 5), 90.0, 380.0, 2.0)
	if kind in ["strayheart", "coldstar"]:
		fx.sparkle(at + Vector2(0, -4), cols[1])
	add_shake(0.12 + frac * 0.1)
	sfx.play("rock", 0.8, 0.12)

var jolts := {}   # rock key -> msec of the last hit (the rock shudders for a moment)
func jolt(key) -> void:
	jolts[str(key)] = Time.get_ticks_msec()

func jolt_of(key) -> float:
	var at: int = jolts.get(str(key), -100000)
	return clampf(1.0 - (Time.get_ticks_msec() - at) / 220.0, 0.0, 1.0)

## Trees you walk behind turn see-through, so you never lose yourself.
func fade_cover(delta: float) -> void:
	var p := player.position
	for n in world.standing:
		if n.kind != "tree":
			continue
		var d: Vector2 = p - n.position
		if absf(d.x) > 80 or absf(d.y) > 120:
			if n.modulate.a < 1.0:
				n.modulate.a = 1.0
			continue
		var behind: bool = d.y < -2 and d.y > -84 and absf(d.x) < 34
		n.modulate.a = move_toward(n.modulate.a, 0.4 if behind else 1.0, delta * 4.0)

var last_where := ""
const NIGHT := Color(0.24, 0.27, 0.48)
const DUSK := Color(0.98, 0.74, 0.58)

## Sunlight: warm at dusk, deep blue at night, pale at dawn. The lights in
## lights.gd glow in proportion to `dark`.
func step_sound() -> String:
	if in_delve():
		return "step_stone"
	if indoors():
		return "step_wood"
	var G = WorldScript.G
	if world.get_g(player_tile()) in [G.COBBLE, G.PATH, G.QUARRY, G.BRIDGE]:
		return "step_stone"
	return "step_grass"

func update_light() -> void:
	var m: float = gs.s["minutes"]
	var c := Color.WHITE
	var dark := 0.0
	var where := "out"
	if in_delve():
		c = Color(0.34, 0.32, 0.44)
		where = "delve"
	elif indoors():
		c = Color(1, 0.95, 0.88) if m < 1140 else Color(0.86, 0.78, 0.72)
		where = "in"
	elif m >= 1050:   # 5:30 PM on: golden hour, then dusk, then night
		var k := clampf((m - 1050) / 180.0, 0.0, 1.0)
		c = Color.WHITE.lerp(DUSK, clampf(k * 2.0, 0, 1)).lerp(NIGHT, clampf(k * 1.6 - 0.6, 0, 1))
		dark = clampf(k * 1.5 - 0.35, 0.0, 1.0)
	elif m < 600:     # morning: a soft warm light that fades by 10 AM
		c = Color(1.0, 0.94, 0.84).lerp(Color.WHITE, clampf((m - 420) / 180.0, 0.0, 1.0))
		if m < 420:
			var k0 := clampf((m - 360) / 60.0, 0.0, 1.0)
			c = Color(0.62, 0.64, 0.86).lerp(Color(1.0, 0.94, 0.84), k0)
			dark = 0.4 * (1.0 - k0)
	if gs.s["rain"] and where == "out":
		c = c * Color(0.82, 0.85, 0.93)
	shade.color = c
	if where != last_where:
		last_where = where
		world.show_outdoors(where == "out")
	lights.update(dark, where, gs.grit(me), get_process_delta_time())

# ============================================================ position helpers

## True when I'm inside the home that has the shop counter and shelves.
func in_shop() -> bool:
	return current_home != "" and current_home == gs.shop_home()

## Where placed things live for my current spot: a home, or "out".
func place_home() -> String:
	if current_home == "delve":
		return "delve"
	return current_home if current_home != "" else "out"

func indoors() -> bool:
	return world.room_at(player_tile()) != ""

func in_delve() -> bool:
	return current_home == "delve"

func player_tile() -> Vector2i:
	return Vector2i(floor(player.position.x / T), floor((player.position.y - 4) / T))

func target_tile() -> Vector2i:
	return player_tile() + player.facing

func teleport(t: Vector2i) -> void:
	player.position = Vector2(t) * T + Vector2(16, 26)
	cam.reset_smoothing()
	update_camera_limits()

func update_camera_limits() -> void:
	if in_delve():
		var dr: Rect2i = DelveScript.RECT
		cam.limit_left = dr.position.x * T - 200
		cam.limit_right = dr.end.x * T + 200
		cam.limit_top = dr.position.y * T - 120
		cam.limit_bottom = dr.end.y * T + 120
	elif indoors():
		# frame the room you're in (rooms sit far enough apart that you never see the next one)
		var r: Rect2i = world.rooms[world.room_at(player_tile())]["rect"]
		var c := (Vector2(r.position) + Vector2(r.size) / 2.0) * T
		var hw := maxf(400.0, r.size.x * 16.0 + 48.0)
		var hh := maxf(225.0, r.size.y * 16.0 + 48.0)
		cam.limit_left = int(c.x - hw)
		cam.limit_right = int(c.x + hw)
		cam.limit_top = int(c.y - hh)
		cam.limit_bottom = int(c.y + hh + 40)
	else:
		cam.limit_left = 0
		cam.limit_top = 0
		cam.limit_right = world.OUT_W * T
		cam.limit_bottom = world.H * T

## The tiles the player's feet touch at `pos` (the four corners of the foot box).
func body_tiles(pos: Vector2) -> Array:
	var out := []
	for off in BODY_CORNERS:
		var p: Vector2 = pos + off
		var t := Vector2i(floor(p.x / T), floor(p.y / T))
		if not t in out:
			out.append(t)
	return out
const BODY_CORNERS := [Vector2(-9, -6), Vector2(9, -6), Vector2(-9, 3), Vector2(9, 3)]

func blocked(pos: Vector2) -> bool:
	# A villager who is already overlapping you never pins you in place: you
	# can always walk out of them (Alex got stuck in Dessa, Dec 17).
	var under: Array = body_tiles(player.position)
	for off in BODY_CORNERS:
		var p: Vector2 = pos + off
		var t := Vector2i(floor(p.x / T), floor(p.y / T))
		var npc_here: bool = npc_tiles.has(t) and not t in under
		if in_delve():
			if delve.blocks(t):
				return true
			continue
		if gs.placed_at(place_home(), t) != "":
			return true
		if indoors():
			if world.is_solid(t) or npc_here:
				return true
		elif world.is_solid(t) or npc_here or gs.s["rocks"].has(GameState.key(t)):
			return true
	return false

## Nudges the player toward the middle of a tile so corners don't snag.
func slide_toward(cur: float, goal: float, amt: float, p: Vector2, is_x: bool) -> float:
	var d := goal - cur
	if absf(d) > 15 or absf(d) < 0.5:
		return cur
	var nv := cur + clampf(d, -amt, amt)
	var test := Vector2(nv, p.y) if is_x else Vector2(p.x, nv)
	return cur if blocked(test) else nv

# ============================================================ what's in front of me

## Describes the thing the player is facing: a villager, an animal, a ripe
## crop or an object. Empty when there's nothing to act on.
func focus() -> Dictionary:
	var t := target_tile()
	if in_delve():
		if t == delve.ladder_down or player_tile() == delve.ladder_down:
			return {"kind": "delve", "what": "down"}
		if t == delve.ladder_up or player_tile() == delve.ladder_up:
			return {"kind": "delve", "what": "up"}
		if t == delve.shopfront:
			return {"kind": "delve", "what": "shopfront"}
		if t == delve.lantern and not gs.s["lanterns"].has(delve.floor_n):
			return {"kind": "delve", "what": "lantern"}
		return {}
	if npc_tiles.has(t):
		return {"kind": "npc", "id": npc_tiles[t]}
	# a counter or desk: deal with whoever is working on the far side of it
	if world.interact.get(t, {}).get("type", "") == "counter" and npc_tiles.has(t + player.facing):
		return {"kind": "npc", "id": npc_tiles[t + player.facing]}
	var ai := animal_in_front()
	if ai >= 0:
		return {"kind": "animal", "index": ai}
	var k := GameState.key(t)
	var placed: String = gs.placed_at(place_home(), t)
	if placed != "":
		return {"kind": "placed", "id": placed, "home": place_home(), "tile": t, "station": place_home() + "|" + k}
	if gs.s["tilled"].has(k):
		var c: Dictionary = gs.s["tilled"][k]
		if c["crop"] != "" and int(c["age"]) >= gs.crop_days(c["crop"]):
			return {"kind": "harvest", "tile": t}
	var d: Dictionary = world.interact_at(t, in_shop()) if indoors() else world.interact.get(t, {})
	if not d.is_empty():
		return {"kind": "thing", "data": d, "tile": t}
	return {}

func animal_in_front() -> int:
	var spot := player.position + Vector2(player.facing) * 26 + Vector2(0, -6)
	var best := -1
	var best_d := 28.0
	for i in animal_nodes.size():
		var d: float = animal_nodes[i].position.distance_to(spot)
		if d < best_d:
			best_d = d
			best = i
	return best

func prompt_text() -> String:
	if ui_busy():
		return ""
	var f := focus()
	match f.get("kind", ""):
		"npc":
			return "A / E: Talk to " + Data.NPCS[f["id"]]["name"]
		"animal":
			var a: Dictionary = gs.s["animals"][f["index"]]
			if a["ready"].size() > 0:
				return "A / E: Collect %s from %s" % [Data.ITEMS[a["ready"][0]]["name"].to_lower(), a["name"]]
			return ("A / E: Pet " if not a["petted"] else "A / E: Check on ") + a["name"]
		"harvest":
			return "A / E: Harvest " + Data.ITEMS[Data.CROPS[gs.s["tilled"][GameState.key(f["tile"])]["crop"]]["yield"]]["name"]
		"thing":
			return "A / E: " + thing_prompt(f["data"])
		"delve":
			match f["what"]:
				"down":
					match delve.far_end():
						"gate": return "A / E: Look at " + Data.GATES[delve.floor_n]["name"].to_lower()
						"sealed": return "A / E: Look at the sealed door"
					return "A / E: Go on to " + Data.STREETS[delve.floor_n]
				"lantern": return "A / E: Relight the old lantern (1 coal)"
				"up": return "A / E: Climb back up to Hearthmark"
				_: return "A / E: Look at the old shopfront"
		"placed":
			if Data.ITEMS[f["id"]]["kind"] == "station":
				return "A / E: " + thing_prompt({"type": "station", "station": f["station"]})
			if f["id"] == "chest":
				return "A / E: Open the chest"
			return "A / E: Pick up the " + Data.ITEMS[f["id"]]["name"].to_lower()
	return tool_prompt()

func thing_prompt(d: Dictionary) -> String:
	match d["type"]:
		"shelf": return "Stock shelf %d" % (int(d["index"]) + 1)
		"bed": return "Sleep"
		"station":
			var st: Dictionary = gs.s["stations"][d["station"]]
			var sname: String = Data.STATIONS[gs.station_type(d["station"])]["name"].to_lower()
			if st["done"].size() > 0:
				return "Collect from the " + sname
			if st["job"] != "":
				return "The %s is busy (%s left)" % [sname, Actions.minutes_text(int(st["left"]))]
			return "Use the " + sname
		"trough": return "Fill the trough with wheat (%d in it)" % int(gs.s["trough"])
		"board": return "Read the market board"
		"pact_stone": return "Look at the Pact Stone"
		"note": return "Read the note"
		"old_well": return "Look at the old well"
		"enter":
			var b: Dictionary = Town.by_id(d["room"])
			if gs.owns(d["room"]):
				return "Go into " + b["name"] + (" (your shop)" if d["room"] == gs.shop_home() else " (yours)")
			return ("Go into " + b["name"]) if Town.is_open(d["room"], int(gs.s["minutes"])) else (b["name"] + " is shut for now")
		"bed": return "Sleep" if d.get("room", "") == "" or gs.owns(d["room"]) else "Someone's bed"
		"sign": return "Read the sign"
	return "Look"

## What X / Space would do with the selected item, if anything useful.
func tool_prompt() -> String:
	var it = gs.s["inv"][selected]
	if it == null:
		return ""
	var t := target_tile()
	var k := GameState.key(t)
	var id: String = it["id"]
	if in_delve():
		if id == "sword":
			return "X / Space: Swing the sword"
		if id == "wedge":
			return "X / Space: Drive in a splitting wedge"
		if id == "flare":
			return "X / Space: Light a flare"
		if id == "pickaxe" and delve.rocks.has(t):
			return "X / Space: Break the rock"
		if Data.ITEMS[id]["kind"] == "food":
			return "X / Space: Eat (heals you)"
		return ""
	if id == "pickaxe" and gs.s["rocks"].has(k):
		return "X / Space: Mine the rock"
	if id == "hoe" and world.is_tillable(t) and not gs.s["tilled"].has(k):
		return "X / Space: Till the soil"
	if id == "can" and gs.s["tilled"].has(k) and not gs.s["tilled"][k]["w"]:
		return "X / Space: Water"
	if Data.ITEMS[id]["kind"] == "seed" and gs.s["tilled"].has(k) and gs.s["tilled"][k]["crop"] == "":
		return "X / Space: Plant " + Data.ITEMS[id]["name"].to_lower()
	if Data.ITEMS[id]["kind"] in ["station", "furniture"] and actions.place_blocker(place_home(), t) == "":
		return "X / Space: Place the " + Data.ITEMS[id]["name"].to_lower()
	return ""

# ============================================================ input

func _input(event: InputEvent) -> void:
	if event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.5):
		using_pad = true
	elif event is InputEventKey or event is InputEventMouseButton:
		using_pad = false

## Swaps "A / E" style button names for the device you're actually using.
func buttons(text: String) -> String:
	if using_pad:
		return text.replace("A / E", "A").replace("X / Space", "X")
	return text.replace("A / E", "E").replace("X / Space", "Space")

func _unhandled_input(event: InputEvent) -> void:
	if in_title:
		return
	if mapview.visible and not menu.is_open():
		mapview.handle(event)
		get_viewport().set_input_as_handled()
		return
	if pack.visible and not menu.is_open():
		pack.handle(event)
		get_viewport().set_input_as_handled()
		return
	if menu.is_open():
		if event.is_action_pressed("back") and menu.cooldown <= 0 and menu.last_title != "Sleeping":
			sfx.play("menu_back")
			screens.close()
			get_viewport().set_input_as_handled()
		return
	if menu.cooldown > 0:
		return
	if event.is_action_pressed("act"):
		act()
	elif event.is_action_pressed("tool"):
		use_tool()
	elif event.is_action_pressed("prev"):
		selected = (selected - 1 + Data.HOTBAR) % Data.HOTBAR
	elif event.is_action_pressed("next"):
		selected = (selected + 1) % Data.HOTBAR
	elif event.is_action_pressed("pack"):
		pack.open()
		sfx.play("menu_ok")
	elif event.is_action_pressed("map"):
		mapview.open()
		sfx.play("menu_ok")
	elif event.is_action_pressed("skills"):
		pack.open(1)   # the Skills page; its Perks button opens screens.skills()
		sfx.play("menu_ok")
	elif event.is_action_pressed("help"):
		screens.help()
	elif event.is_action_pressed("back"):
		screens.pause()
	elif event is InputEventKey and event.pressed and not event.echo:
		var k: int = event.physical_keycode
		if k >= KEY_1 and k <= KEY_9:
			selected = k - KEY_1
		elif k == KEY_0:
			selected = 9
		elif k == KEY_MINUS:
			selected = 10
		elif k == KEY_EQUAL:
			selected = 11
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			selected = (selected - 1 + Data.HOTBAR) % Data.HOTBAR
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			selected = (selected + 1) % Data.HOTBAR
		elif event.button_index == MOUSE_BUTTON_LEFT:
			var slot: int = hud.hotbar_slot_at(event.position)
			if slot >= 0:
				selected = slot
			else:
				face_mouse()
				use_tool()
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			face_mouse()
			act()

func face_mouse() -> void:
	var d := get_global_mouse_position() - (player.position - Vector2(0, 12))
	if absf(d.x) > absf(d.y):
		player.facing = Vector2i(int(sign(d.x)), 0)
	else:
		player.facing = Vector2i(0, int(sign(d.y)))

## A / E: talk, tend, harvest or open whatever is in front of you.
func act() -> void:
	var f := focus()
	match f.get("kind", ""):
		"npc": screens.talk(f["id"])
		"animal":
			sfx.play("animal")
			fx.sparkle(animal_nodes[f["index"]].position + Vector2(0, -20), Color(1, 0.6, 0.7))
			do("tend", {"index": f["index"]})
		"harvest":
			sfx.play("harvest")
			var hc: Vector2 = Vector2(f["tile"]) * T + Vector2(16, 14)
			fx.sparkle(hc)
			fx.burst(hc, [Color(0.4, 0.7, 0.3), Color(0.6, 0.8, 0.35)], 6, 70.0)
			do("harvest", {"tile": f["tile"]})
		"thing": use_thing(f["data"])
		"delve": delve_act(f["what"])
		"placed":
			if Data.ITEMS[f["id"]]["kind"] == "station":
				use_thing({"type": "station", "station": f["station"]})
			elif f["id"] == "chest":
				sfx.play("door", 0.6)
				screens.chest(f["station"], f["home"], f["tile"])
			else:
				do("pickup", {"home": f["home"], "tile": f["tile"]})
		_: use_tool()

func use_thing(d: Dictionary) -> void:
	match d["type"]:
		"shelf": screens.shelf(int(d["index"]))
		"bed":
			if d.get("room", "") != "" and not gs.owns(d["room"]):
				toast("That's not your bed.")
			else:
				screens.bed()
		"station":
			if gs.s["stations"][d["station"]]["done"].size() > 0:
				sfx.play("craft_done")
				fx.sparkle(player.position + Vector2(Vector2(player.facing)) * 30 + Vector2(0, -20))
				do("collect", {"station": d["station"]})
			else:
				screens.station(d["station"])
		"trough": do("feed")
		"board": screens.board()
		"enter": enter_room(d["room"])
		"counter": toast("Nobody's behind the counter right now.")
		_: screens.lore(d)

## Walks you through a building's front door into its room. Your own
## properties are always open to you; everyone else keeps their hours.
func enter_room(id: String) -> void:
	var b: Dictionary = Town.by_id(id)
	if not gs.owns(id) and not Town.is_open(id, int(gs.s["minutes"])):
		var o: Array = b["open"]
		toast("%s is shut. Open %s to %s." % [b["name"], Actions.clock_text(int(o[0])), Actions.clock_text(int(o[1]))])
		return
	sfx.play("door")
	go_home(id)
	teleport(world.rooms[id]["door_in"] + Vector2i(0, -1))
	player.facing = Vector2i(0, -1)

## Puts me in room `id` (a trade property, or any other building's room).
func go_home(id: String) -> void:
	if in_delve():
		delve.leave()
	current_home = id
	exit_door = world.rooms[id]["door"] if world.rooms.has(id) else exit_door
	world.queue_redraw()

## X / Space: use the selected hotbar item on the tile in front of you.
## Tools swing first (actors.gd draws the wind-up and strike); the hit lands
## at the impact beat, so the soil turns or the rock cracks as the head lands.
var instant_tools := false   # the smoke test sets this to skip the wait

func use_tool() -> void:
	if tool_cooldown > 0 or gs.s["inv"][selected] == null:
		return
	tool_cooldown = 0.2
	var id: String = gs.s["inv"][selected]["id"]
	if id == "sword":
		if in_delve():
			tool_cooldown = 0.3
			player.swing = 0.25
			player.start_tool("sword")
			delve.attack(Data.SWORD_POWER[clampi(int(gs.s["tools"]["sword"]), 1, 2)])
		else:
			toast("Best keep the sword for the Old Town.")
		return
	var tile := target_tile()
	var slot := selected
	if id in ["hoe", "pickaxe", "can"]:
		var len: float = Actors.Person.swing_time(id)
		tool_cooldown = len * 0.9
		player.start_tool(id)
		sfx.play("swish", 0.5)
		if not instant_tools:
			var impact: float = len * (0.55 if id != "can" else 0.35)
			get_tree().create_timer(impact).timeout.connect(func(): land_tool(id, tile, slot))
			return
	land_tool(id, tile, slot)

## The moment the tool (or item) acts on the tile.
func land_tool(id: String, tile: Vector2i, slot: int) -> void:
	if gs.s["inv"][slot] == null or gs.s["inv"][slot]["id"] != id:
		return   # it was moved or used up meanwhile
	if in_delve():
		if id == "pickaxe":
			tool_fx(id, tile)
			if not delve.mine(tile):
				toast("Nothing to break there.")
		elif id == "wedge":
			var n: int = delve.split_line(tile, player.facing)
			if n > 0:
				do("spend", {"item": "wedge"})
				toast("Crack! %d rocks split." % n)
			else:
				toast("Face a line of rubble first.")
		elif id == "flare":
			do("spend", {"item": "flare"})
			delve.flare(player.position)
			toast("The flare blazes. The Hollows freeze, and ore glints in the rubble.")
		elif Data.ITEMS[id]["kind"] == "food":
			delve.hp = mini(DelveScript.MAX_HP, delve.hp + 25)
			do("use", {"slot": slot, "tile": tile, "dir": player.facing, "home": "delve"})
		return
	tool_fx(id, tile)
	do("use", {"slot": slot, "tile": tile, "dir": player.facing, "home": place_home()})

# ============================================================ the Old Town delves

## Climb down the old well to floor `n`.
func enter_delve(n: int) -> void:
	current_home = "delve"
	delve.hp = DelveScript.MAX_HP
	delve.enter(n)
	do("delve_floor", {"floor": n})
	teleport(delve.ladder_up + Vector2i(1, 0))
	player.facing = Vector2i(1, 0)

func delve_act(what: String) -> void:
	match what:
		"down":
			match delve.far_end():
				"sealed":
					screens.show("A sealed door", "At the end of the first Hearthmark's street is a door of black iron with the same six sigils as the Pact Stone. The sixth sigil glows faintly when you come near.\n\nIt won't open. Not yet.", [["Close", screens.close]])
					return
				"gate":
					screens.gate(delve.floor_n)
					return
			delve.enter(delve.floor_n + 1)
			do("delve_floor", {"floor": delve.floor_n})
			teleport(delve.ladder_up + Vector2i(1, 0))
			toast("You come out on %s." % delve.street_name())
		"lantern":
			do("light_lantern", {"street": delve.floor_n})
			delve.queue_redraw()
		"up": leave_delve()
		"shopfront": screens.shopfront(delve.floor_n)

func leave_delve() -> void:
	delve.leave()
	current_home = ""
	teleport(WELL_EXIT)
	player.facing = Vector2i(0, 1)

## Knocked down below: you wake up at home, a little poorer.
func delve_defeat() -> void:
	delve.leave()
	go_home(gs.shop_home())
	var b := bed_spot()
	teleport(b)
	do("delve_loss")
	screens.show("Back home", "Everything went dark. You wake up in your own bed with a lump on your head and lighter pockets.", [["Ouch", screens.close]])

# ============================================================ test hook

## Only on the web build, and only when the page address has ?debug in it.
## Lets automated tests drive the game: window.hmCmd("tp 40 10").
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
	var p: PackedStringArray = str(args[0]).split(" ")
	match p[0]:
		"new": new_game(p[1]); screens.close()
		"tp":
			if in_delve():
				delve.leave()
				current_home = ""
			teleport(Vector2i(int(p[1]), int(p[2])))
		"above_tree":   # stand just north of the nearest tree (depth test)
			var best: Vector2i = world.trees[0]
			for t in world.trees:
				if t.distance_to(player_tile()) < best.distance_to(player_tile()) and t.y > 2:
					best = t
			teleport(best + Vector2i(0, -1))
		"above_rock":   # stand just north of a quarry rock, facing it
			var rk: Vector2i = gs.unkey(gs.s["rocks"].keys()[0])
			teleport(rk + Vector2i(0, -1))
			player.facing = Vector2i(0, 1)
		"marry": gs.s["spouse"] = p[1]; refresh_people()
		"face": player.facing = Vector2i(int(p[1]), int(p[2]))
		"time": gs.s["minutes"] = int(p[1])
		"give": gs.add_item(p[1], int(p[2]))
		"coins": gs.s["coins"] = int(p[1])
		"friend": gs.s["friend"][p[1]] = int(p[2])
		"day": gs.s["day"] = int(p[1]); refresh_people()
		"season": gs.s["season"] = int(p[1])
		"select": selected = int(p[1])
		"act": act()
		"use": use_tool(); tool_cooldown = 0.0
		"close": screens.close(); pack.close()
		"pack": pack.open()
		"sleep": go_to_sleep()
		"night": run_night(false)
		"partner": player_joined(p[1], p[2])
		"delve": enter_delve(int(p[1]))   # pretend a co-op partner joined
	var snap := {}
	if not gs.s.is_empty():
		snap = {"tile": [player_tile().x, player_tile().y], "coins": gs.s["coins"], "grit": gs.grit(me),
			"minutes": gs.s["minutes"], "inv": gs.s["inv"], "shelves": gs.s["shelves"], "tilled": gs.s["tilled"].size(),
			"rocks": gs.s["rocks"].size(), "stations": gs.s["stations"], "animals": gs.s["animals"], "trough": gs.s["trough"],
			"xp": gs.s["xp"], "day": gs.s["day"], "prompt": prompt_text(), "home": current_home, "hp": delve.hp, "floor": delve.floor_n if in_delve() else 0, "friend": gs.s["friend"], "owned": gs.s["owned"]}
	snap["menu"] = menu.last_title if menu.is_open() else ""
	JavaScriptBridge.eval("window.hmState = " + JSON.stringify(snap), true)
