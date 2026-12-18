extends RefCounted
## ---------------------------------------------------------------------------
## Actions: everything a player can DO that changes the saved game.
##
## Only the host runs these. In single-player the host is you. In co-op a
## partner's button press is sent to the host (see net.gd), the host runs the
## action here, and the new state is sent back to everyone. That is why every
## action takes `pid` (the player's name) and plain arguments instead of
## reading the local player directly.
##
## To add a new action: write a function below, then add a line to perform().
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const GameState = preload("res://scripts/game_state.gd")
const WorldScript = preload("res://scripts/world.gd")

var gs     # GameState
var world  # world.gd

func _init(game_state, world_node) -> void:
	gs = game_state
	world = world_node

func toast(msg: String, pid: String = "") -> void:
	gs.toast.call(msg, pid)

## The one entry point. Returns true if the action was recognised.
func perform(pid: String, action: String, a: Dictionary) -> bool:
	if not gs.s["players"].has(pid):
		return false
	match action:
		"use": use_item(pid, int(a["slot"]), a["tile"], a["dir"], a.get("home", "out"))
		"pickup": pick_up(pid, a["home"], a["tile"])
		"gift": give_gift(pid, a["npc"], int(a["slot"]))
		"seen_event": gs.s["seen_events"].append(a["event"])
		"loot": loot(pid, a["item"], int(a["n"]), int(a.get("xp", 0)), int(a.get("grit", 0)))
		"find_sword": find_sword(pid)
		"delve_floor": gs.s["delve_best"] = maxi(int(gs.s["delve_best"]), int(a["floor"]))
		"open_gate": open_gate(pid, int(a["street"]))
		"light_lantern": light_lantern(pid, int(a["street"]))
		"spend": gs.remove_item(a["item"], int(a.get("n", 1)))
		"delve_loss": delve_loss(pid)
		"harvest": harvest(pid, a["tile"])
		"feed": fill_trough(pid)
		"tend": tend_animal(pid, int(a["index"]))
		"talk": talk(pid, a["npc"])
		"deliver": deliver(pid, a["npc"])
		"goal": gs.goal(a["id"])
		"chest_put": chest_put(pid, a["chest"], a["item"])
		"chest_take": chest_take(pid, a["chest"], int(a["index"]))
		"buy": buy(pid, a["npc"], a["item"], int(a["n"]))
		"sell": sell(pid, a["npc"], a["item"], int(a["n"]))
		"buy_tool": buy_tool(pid, a["tool"])
		"buy_upgrade": buy_upgrade(pid, a["tool"])
		"forge_tool": forge_tool(pid, a["tool"])
		"buy_animal": buy_animal(pid, a["npc"], a["kind"])
		"buy_out": buy_out(pid, a["trade"])
		"craft": craft(pid, a["station"], a["recipe"])
		"collect": collect(pid, a["station"])
		"stock": stock(int(a["shelf"]), a["item"])
		"price": gs.s["shelves"][int(a["shelf"])]["tier"] = int(a["tier"])
		"unstock": unstock(int(a["shelf"]))
		"learn": learn(pid, a["perk"])
		"sleep": sleep(pid, true)
		"wake": sleep(pid, false)
		"inv_move": inv_move(int(a["a"]), int(a["b"]), int(a.get("n", 0)))
		"inv_trash": inv_trash(pid, int(a["a"]), int(a.get("n", 0)))
		"inv_sort": inv_sort()
		_: return false
	return true

# ============================================================ the pack screen

## Moves n of the stack in slot a to slot b: into an empty slot, onto the same
## item (merging), or, when the whole stack moves, swapping with what is there.
func inv_move(a: int, b: int, n: int) -> void:
	var inv: Array = gs.s["inv"]
	if a == b or a < 0 or b < 0 or a >= inv.size() or b >= inv.size() or inv[a] == null:
		return
	var src: Dictionary = inv[a]
	var have := int(src["n"])
	n = have if n <= 0 else mini(n, have)
	var dst = inv[b]
	if dst == null:
		if n == have:
			inv[b] = src
			inv[a] = null
		else:
			inv[b] = {"id": src["id"], "n": n}
			src["n"] = have - n
	elif dst["id"] == src["id"]:
		dst["n"] = int(dst["n"]) + n
		src["n"] = have - n
		if int(src["n"]) <= 0:
			inv[a] = null
	elif n == have:
		inv[a] = dst
		inv[b] = src

## Throws n of slot a away. Tools and keepsakes can't be thrown away.
func inv_trash(pid: String, a: int, n: int) -> void:
	var inv: Array = gs.s["inv"]
	if a < 0 or a >= inv.size() or inv[a] == null:
		return
	var kind: String = Data.ITEMS[inv[a]["id"]]["kind"]
	if kind in ["tool", "keepsake"]:
		toast("You can't throw that away.", pid)
		return
	var have := int(inv[a]["n"])
	n = have if n <= 0 else mini(n, have)
	inv[a]["n"] = have - n
	if int(inv[a]["n"]) <= 0:
		inv[a] = null

## Tidies the two pack rows (not the hotbar): merges stacks, then orders them
## by kind (tools, seeds, goods, food, kits) and name.
func inv_sort() -> void:
	var inv: Array = gs.s["inv"]
	var order := ["tool", "seed", "good", "food", "station", "furniture", "keepsake"]
	var totals := {}
	for i in range(Data.HOTBAR, inv.size()):
		if inv[i] != null:
			totals[inv[i]["id"]] = int(totals.get(inv[i]["id"], 0)) + int(inv[i]["n"])
			inv[i] = null
	var ids: Array = totals.keys()
	ids.sort_custom(func(x, y):
		var kx: int = order.find(Data.ITEMS[x]["kind"])
		var ky: int = order.find(Data.ITEMS[y]["kind"])
		if kx != ky:
			return kx < ky
		return String(Data.ITEMS[x]["name"]) < String(Data.ITEMS[y]["name"]))
	var i := Data.HOTBAR
	for id in ids:
		inv[i] = {"id": id, "n": totals[id]}
		i += 1

# ============================================================ tools and items

## Uses the item in hotbar `slot` on map tile `t`, facing `dir`.
func use_item(pid: String, slot: int, t: Vector2i, dir: Vector2i, home: String = "out") -> void:
	var it = gs.s["inv"][slot]
	if it == null:
		return
	var id: String = it["id"]
	var kind: String = Data.ITEMS[id]["kind"]
	if kind == "food":
		gs.eat(id, pid)
	elif kind == "furniture" or kind == "station":
		place_item(pid, id, home, t)
	elif id == "hoe":
		till(pid, t, dir)
	elif id == "can":
		water(pid, t, dir)
	elif id == "pickaxe":
		mine(pid, t)
	elif kind == "seed":
		plant(pid, id, t)
	elif id == "wheat" and is_trough(t):
		fill_trough(pid)
	else:
		toast("Put goods on your store shelves to sell them.", pid)

## Farm work costs a little more grit if farming isn't your trade.
func farm_cost(base: int, pid: String) -> int:
	var c: int = gs.grit_cost(base, "farmer", pid)
	if gs.has_perk("strong_back"):
		c -= 1
	return maxi(1, c)

## Every workplace belongs to someone. You can use it once the store owns it.
func need_property(trade: String, pid: String) -> bool:
	if gs.owns(trade):
		return true
	var owner: String = Data.PROPERTIES[trade]["owner"]
	toast("That belongs to %s. Buy out %s to use it." % [Data.NPCS[owner]["name"].split(" ")[0], Data.PROPERTIES[trade]["name"]], pid)
	return false

func till(pid: String, t: Vector2i, dir: Vector2i) -> void:
	if world.is_tillable(t) and not need_property("farmer", pid):
		return
	var reach := 3 if int(gs.s["tools"]["hoe"]) > 1 else 1
	var n := 0
	for i in reach:
		var tt: Vector2i = t + dir * i
		var k := GameState.key(tt)
		if world.is_tillable(tt) and not gs.s["tilled"].has(k):
			gs.s["tilled"][k] = {"w": gs.s["rain"], "crop": "", "age": 0}
			n += 1
	if n == 0:
		toast("You can only till the soil in the Ostby fields.", pid)
		return
	gs.burn(pid, farm_cost(3, pid) * n)
	gs.gain_xp("farmer", 2 * n, "fieldwork")

func water(pid: String, t: Vector2i, dir: Vector2i) -> void:
	var reach := 3 if int(gs.s["tools"]["can"]) > 1 else 1
	var n := 0
	for i in reach:
		var k := GameState.key(t + dir * i)
		if gs.s["tilled"].has(k) and not gs.s["tilled"][k]["w"]:
			gs.s["tilled"][k]["w"] = true
			n += 1
	if n > 0:
		gs.burn(pid, farm_cost(2, pid))
		gs.gain_xp("farmer", n, "fieldwork")

func plant(pid: String, seed: String, t: Vector2i) -> void:
	var k := GameState.key(t)
	if not gs.s["tilled"].has(k):
		toast("Till the soil first with a hoe.", pid)
		return
	if gs.s["tilled"][k]["crop"] != "":
		return
	if not gs.in_season(Data.ITEMS[seed]["crop"]):
		var names := []
		for i in Data.CROPS[Data.ITEMS[seed]["crop"]]["seasons"]:
			names.append(Data.SEASONS[i])
		toast("%s only grow in %s." % [Data.ITEMS[seed]["name"], " and ".join(names)], pid)
		return
	gs.s["tilled"][k]["crop"] = Data.ITEMS[seed]["crop"]
	gs.s["tilled"][k]["age"] = 0
	gs.remove_item(seed, 1)
	gs.burn(pid, 1)
	gs.gain_xp("farmer", 1, "fieldwork")
	gs.goal("make")

func harvest(pid: String, t: Vector2i) -> void:
	var k := GameState.key(t)
	if not gs.s["tilled"].has(k):
		return
	var c: Dictionary = gs.s["tilled"][k]
	var crop: String = c["crop"]
	if crop == "" or int(c["age"]) < gs.crop_days(crop):
		return
	var info: Dictionary = Data.CROPS[crop]
	var n: int = gs.rng.randi_range(info["amount"][0], info["amount"][1])
	if gs.has_perk("bumper_crop") and gs.rng.randf() < 0.25:
		n *= 2
	if not gs.add_item(info["yield"], n):
		return
	if int(info.get("regrow", 0)) > 0:
		# tomatoes, beans, berries...: the plant stays and fruits again in a few days
		c["age"] = gs.crop_days(crop) - int(info["regrow"])
	else:
		c["crop"] = ""
		c["age"] = 0
	gs.burn(pid, 1)
	gs.gain_xp("farmer", 10, "orchard" if int(info.get("regrow", 0)) > 0 or info.get("perennial", false) else "fieldwork")
	toast("Harvested %d %s." % [n, Data.ITEMS[info["yield"]]["name"]], pid)

## Breaks a quarry rock with the pickaxe. Smiths swing it best.
func mine(pid: String, t: Vector2i) -> void:
	var k := GameState.key(t)
	if not gs.s["rocks"].has(k):
		toast("Rocks worth mining are in the Old Quarry, south across the river.", pid)
		return
	var kind: String = gs.s["rocks"][k]
	# a rock takes a few swings (Data.ROCK_HP); the cracks show how close it is
	if not gs.s.has("rock_hits"):
		gs.s["rock_hits"] = {}
	var power: int = Data.PICK_POWER[clampi(int(gs.s["tools"]["pickaxe"]), 1, 2)] + (1 if gs.has_perk("strong_swing") else 0)
	var done: int = int(gs.s["rock_hits"].get(k, 0)) + power
	if done < int(Data.ROCK_HP.get(kind, 4)):
		gs.s["rock_hits"][k] = done
		gs.burn(pid, gs.grit_cost(1, "smith", pid))
		return
	gs.s["rock_hits"].erase(k)
	gs.s["rocks"].erase(k)
	var id := "coal" if kind == "coal" else "iron_ore"
	var n := 1
	if int(gs.s["tools"]["pickaxe"]) > 1 and gs.rng.randf() < 0.5:
		n += 1
	if gs.has_perk("strong_swing"):
		n += 1
	gs.add_item(id, n)
	gs.burn(pid, gs.grit_cost(4, "smith", pid))
	gs.gain_xp("smith", 6, "mining")
	toast("You broke the rock: %d %s." % [n, Data.ITEMS[id]["name"]], pid)

# ============================================================ the Old Town delves

## Loot found below (the delve itself runs on the finder's machine).
func loot(pid: String, id: String, n: int, xp: int, grit: int) -> void:
	if id != "" and n > 0:
		gs.add_item(id, n)
	if grit > 0:
		gs.burn(pid, gs.grit_cost(grit, "smith", pid))
	if xp > 0 and id in ["iron_ore", "coal", "strayheart_ore", "coldstar_shard"]:
		gs.gain_xp("smith", xp, "mining")

## Your great-aunt left a sword under the well's boards.
func find_sword(pid: String) -> void:
	if int(gs.s["tools"]["sword"]) > 0:
		return
	gs.s["tools"]["sword"] = 1
	gs.add_item("sword", 1)

## Opens the blocked way at the end of an Old Town street with trade-made goods.
func open_gate(pid: String, street: int) -> void:
	var g: Dictionary = Data.GATES.get(street, {})
	if g.is_empty() or gs.s["gates"].has(street):
		return
	if gs.count(g["item"]) < int(g["n"]):
		toast("You need %d %s." % [int(g["n"]), Data.ITEMS[g["item"]]["name"].to_lower()], pid)
		return
	gs.remove_item(g["item"], int(g["n"]))
	gs.s["gates"].append(street)
	gs.gain_xp(g["trade"], 25)
	toast("The way to %s is open." % Data.STREETS[street], pid)

## Relights a street lantern with coal. Lit lanterns are shortcuts from the well.
func light_lantern(pid: String, street: int) -> void:
	if gs.s["lanterns"].has(street):
		return
	if gs.count("coal") < Data.LANTERN_COST:
		toast("The lantern needs a lump of coal.", pid)
		return
	gs.remove_item("coal", Data.LANTERN_COST)
	gs.s["lanterns"].append(street)
	toast("The lantern on %s burns again. You can climb straight down here from the well." % Data.STREETS[street - 1], pid)

func delve_loss(pid: String) -> void:
	var lost := mini(int(int(gs.s["coins"]) * 0.1), 200)
	gs.s["coins"] = int(gs.s["coins"]) - lost
	toast("Someone hauled you out of the well. %d coins are missing." % lost, pid)

# ============================================================ animals

func is_trough(t: Vector2i) -> bool:
	return world.interact.has(t) and world.interact[t]["type"] == "trough"

## Moves wheat from the pack into the feed trough (up to 20 waiting).
func fill_trough(pid: String) -> void:
	if not need_property("rancher", pid):
		return
	var room: int = 20 - int(gs.s["trough"])
	var n := mini(gs.count("wheat"), room)
	if n <= 0:
		toast("You need wheat to fill the trough." if room > 0 else "The trough is full.", pid)
		return
	gs.remove_item("wheat", n)
	gs.s["trough"] = int(gs.s["trough"]) + n
	gs.burn(pid, 1)
	gs.gain_xp("rancher", 2, "husbandry")
	toast("You put %d wheat in the trough. Each animal eats one a night." % n, pid)

## Pets an animal and collects anything it has made.
func tend_animal(pid: String, i: int) -> void:
	if i < 0 or i >= gs.s["animals"].size():
		return
	if not need_property("rancher", pid):
		return
	var a: Dictionary = gs.s["animals"][i]
	var got := []
	var ready: Array = a["ready"]
	while ready.size() > 0:
		var id: String = ready[0]
		if not gs.add_item(id, 1):
			break
		ready.pop_front()
		got.append(Data.ITEMS[id]["name"])
		gs.gain_xp("rancher", 4, "dairy" if id == "milk" else "hides")
	if not a["petted"]:
		a["petted"] = true
		a["mood"] = mini(100, int(a["mood"]) + 3)
		gs.burn(pid, 1)
		gs.gain_xp("rancher", 3, "husbandry")
	var mood := "happy" if int(a["mood"]) > 70 else ("content" if int(a["mood"]) > 40 else "unsettled")
	if got.is_empty():
		toast("You pet %s. They seem %s." % [a["name"], mood], pid)
	else:
		toast("From %s: %s." % [a["name"], ", ".join(got)], pid)

func buy_animal(pid: String, npc: String, kind: String) -> void:
	if not need_property("rancher", pid):
		return
	var price := animal_price(npc, kind)
	if gs.s["animals"].size() >= Data.MAX_ANIMALS:
		toast("Your pen is full.", pid)
		return
	if int(gs.s["coins"]) < price:
		return
	gs.s["coins"] = int(gs.s["coins"]) - price
	gs.add_animal(kind)
	gs.help_villager(npc, 8)
	toast("%s is yours. They're waiting in the pen behind the store." % gs.s["animals"][-1]["name"], pid)

func animal_price(npc: String, kind: String) -> int:
	var p: int = Data.ANIMALS[kind]["price"]
	return int(p * Data.ROAD_MARKUP) if npc == "saffi" else p

# ============================================================ crafting stations

func craft(pid: String, station: String, recipe_id: String) -> void:
	var type: String = gs.station_type(station)
	if not "|" in station and not need_property(Data.STATIONS[type]["trade"], pid):
		return   # built-in workplaces need their property; placed ones are already on yours
	for r in Data.RECIPES:
		if r["id"] == recipe_id and r["station"] == type:
			for m in r["needs"]:
				if gs.count(m) < int(r["needs"][m]):
					return
			if gs.start_job(station, r, pid):
				gs.goal("make")
				var mins: int = gs.s["stations"][station]["left"]
				toast("You started a %s. Ready in %s." % [Data.ITEMS[recipe_id]["name"], minutes_text(mins)], pid)
			return

func collect(pid: String, station: String) -> void:
	var done: Array = gs.s["stations"][station]["done"]
	var got := {}
	while done.size() > 0:
		if not gs.add_item(done[0], 1):
			break
		got[done[0]] = int(got.get(done[0], 0)) + 1
		done.pop_front()
	for id in got:
		toast("Collected %d %s." % [got[id], Data.ITEMS[id]["name"]], pid)

## "9 AM", "5:30 PM": a time of day from minutes after midnight.
static func clock_text(m: int) -> String:
	var h: int = (m / 60) % 24
	var ap := "AM" if h < 12 else "PM"
	var h12: int = h % 12 if h % 12 != 0 else 12
	return ("%d %s" % [h12, ap]) if m % 60 == 0 else ("%d:%02d %s" % [h12, m % 60, ap])

static func minutes_text(m: int) -> String:
	return "%dh %02dm" % [m / 60, m % 60] if m >= 60 else "%d min" % m

# ============================================================ placing furniture and stations

## Can something be placed on tile t of this home? Returns "" if yes, or why not.
func place_blocker(home: String, t: Vector2i) -> String:
	if gs.placed_at(home, t) != "":
		return "Something is already there."
	if home == "out":
		var mine := false
		for trade in Data.PROPERTIES:
			if gs.owns(trade) and Data.PROPERTIES[trade]["land"].has_point(t):
				mine = true
		if not mine:
			return "You can only place things on land you own (the yard by each of your properties)."
		if world.is_solid(t) or world.interact.has(t) or gs.s["tilled"].has(GameState.key(t)) or world.get_g(t) == WorldScript.G.WATER:
			return "There's no room there."
		return ""
	if not gs.owns(home):
		return "This isn't your home."
	if not world.rooms.has(home) or not world.rooms[home]["rect"].grow(-1).has_point(t) or t.y >= world.rooms[home]["door_in"].y - 1:
		return "There's no room there."
	var in_shop: bool = home == gs.shop_home()
	if world.blocks_at(t, in_shop) or not world.interact_at(t, in_shop).is_empty():
		return "There's no room there."
	return ""

func place_item(pid: String, id: String, home: String, t: Vector2i) -> void:
	var why := place_blocker(home, t)
	if why != "":
		toast(why, pid)
		return
	gs.remove_item(id, 1)
	gs.place(home, t, id)
	toast("You placed the %s. Face it and press A / E to use it or pick it up." % Data.ITEMS[id]["name"].to_lower(), pid)

func pick_up(pid: String, home: String, t: Vector2i) -> void:
	var id: String = gs.placed_at(home, t)
	if id == "":
		return
	var sk := home + "|" + GameState.key(t)
	if gs.s["stations"].has(sk) and (gs.s["stations"][sk]["job"] != "" or gs.s["stations"][sk]["done"].size() > 0):
		toast("Empty the %s before you move it." % Data.ITEMS[id]["name"].to_lower(), pid)
		return
	if id == "chest" and gs.s["chests"].get(sk, []).size() > 0:
		toast("Empty the chest before you move it.", pid)
		return
	if gs.add_item(id, 1):
		gs.unplace(home, t)
		gs.s["chests"].erase(sk)

# ============================================================ storage chests

## Puts every one of `item` from the pack into the chest at key `ck`.
func chest_put(pid: String, ck: String, item: String) -> void:
	var box: Array = gs.s["chests"].get(ck, [])
	var n: int = gs.count(item)
	if n <= 0:
		return
	var stack = null
	for st in box:
		if st["id"] == item:
			stack = st
	if stack == null:
		if box.size() >= Data.CHEST_SLOTS:
			toast("The chest is full.", pid)
			return
		stack = {"id": item, "n": 0}
		box.append(stack)
	stack["n"] = int(stack["n"]) + n
	gs.remove_item(item, n)
	gs.s["chests"][ck] = box

## Takes one whole stack out of the chest (as much as fits in the pack).
func chest_take(pid: String, ck: String, i: int) -> void:
	var box: Array = gs.s["chests"].get(ck, [])
	if i < 0 or i >= box.size():
		return
	var st: Dictionary = box[i]
	var moved := 0
	while moved < int(st["n"]) and gs.add_item(st["id"], 1):
		moved += 1
	st["n"] = int(st["n"]) - moved
	if moved == 0:
		toast("Your pack is full.", pid)
	if int(st["n"]) <= 0:
		box.remove_at(i)

# ============================================================ villagers

## The first chat with a villager each day raises your friendship.
func talk(pid: String, npc: String) -> void:
	if gs.s["talked"].has(npc):
		return
	gs.s["talked"][npc] = true
	if gs.s["talked"].size() >= 3:
		gs.goal("talk")
	var pts := 30 if not gs.festival_today().is_empty() else 15   # festivals count double
	gs.s["friend"][npc] = mini(250, int(gs.s["friend"][npc]) + pts)

## Hand over what a villager asked for on the market board.
func deliver(pid: String, npc: String) -> void:
	var i: int = gs.request_for(npc)
	if i < 0:
		return
	var r: Dictionary = gs.s["requests"][i]
	if gs.count(r["item"]) < int(r["n"]):
		toast("You need %d %s for that." % [r["n"], gs.item_name(r["item"])], pid)
		return
	gs.remove_item(r["item"], int(r["n"]))
	gs.add_coins(int(r["reward"]))
	gs.s["friend"][npc] = mini(250, int(gs.s["friend"][npc]) + Data.REQUEST_FRIENDSHIP)
	gs.s["requests"].remove_at(i)
	gs.s["delivered"] = int(gs.s.get("delivered", 0)) + 1
	toast("%s is delighted: +%d coins and a warmer welcome." % [Data.NPCS[npc]["name"].split(" ")[0], r["reward"]], pid)

## How a villager feels about an item: "loved", "liked" or "neutral".
static func taste(npc: String, item: String) -> String:
	if item in Data.NPCS[npc]["loves"]:
		return "loved"
	if item in Data.NPCS[npc]["likes"]:
		return "liked"
	return "neutral"

## One gift a day per villager. Birthdays count three times.
func give_gift(pid: String, npc: String, slot: int) -> void:
	var it = gs.s["inv"][slot]
	if it == null or gs.s["gifted"].has(npc) or Data.ITEMS[it["id"]]["kind"] in ["tool"]:
		return
	var item: String = it["id"]
	if item == "ribbon" or item == "pact_ring":
		romance_gift(pid, npc, item)
		return
	var t := taste(npc, item)
	var pts: int = Data.GIFT_POINTS[t] * (3 if gs.is_birthday(npc) else 1)
	gs.remove_item(item, 1)
	gs.s["gifted"][npc] = true
	gs.s["friend"][npc] = mini(250, int(gs.s["friend"][npc]) + pts)
	var first: String = Data.NPCS[npc]["name"].split(" ")[0]
	var reaction := {"loved": "%s's face lights up. \"How did you know? I love this!\"", "liked": "%s smiles. \"That's thoughtful. Thank you.\"", "neutral": "%s nods politely. \"Oh. Thanks.\""}
	toast(reaction[t] % first + (" It's their birthday!" if gs.is_birthday(npc) else ""), pid)

## The Hearth Ribbon starts courting; the Pact Ring asks them to share your hearth.
func romance_gift(pid: String, npc: String, item: String) -> void:
	var first: String = Data.NPCS[npc]["name"].split(" ")[0]
	var hearts: int = int(gs.s["friend"][npc]) / 25
	if not npc in Data.ROMANCEABLE:
		toast("%s smiles, but hands it back. \"Keep that for someone special.\"" % first, pid)
		return
	if gs.s["spouse"] != "":
		toast("You already share your hearth with %s." % Data.NPCS[gs.s["spouse"]]["name"].split(" ")[0], pid)
		return
	if item == "ribbon":
		if gs.s["courting"] == npc:
			toast("%s is already wearing your ribbon." % first, pid)
		elif gs.s["courting"] != "":
			toast("You're already courting %s." % Data.NPCS[gs.s["courting"]]["name"].split(" ")[0], pid)
		elif hearts < Data.RIBBON_HEARTS:
			toast("%s blushes, but shakes their head. \"Not yet. Let's get to know each other first.\" (needs %d hearts)" % [first, Data.RIBBON_HEARTS], pid)
		else:
			gs.remove_item("ribbon", 1)
			gs.s["courting"] = npc
			gs.s["gifted"][npc] = true
			toast("%s ties the ribbon around their wrist. \"Well. I suppose this means we're courting.\"" % first, pid)
		return
	# the ring
	if gs.s["courting"] != npc:
		toast("%s looks startled. \"A ring? We haven't even been courting!\"" % first, pid)
	elif hearts < Data.RING_HEARTS:
		toast("\"Ask me again when we're closer,\" %s says softly. (needs %d hearts)" % [first, Data.RING_HEARTS], pid)
	else:
		gs.remove_item("pact_ring", 1)
		gs.s["spouse"] = npc
		gs.s["courting"] = ""
		gs.s["gifted"][npc] = true
		gs.s["wedding"] = npc
		toast("%s says yes. The town will gather at the Pact Stone tomorrow morning." % first, pid)

func buy(pid: String, npc: String, item: String, n: int) -> void:
	var price := -1
	for pair in Data.NPCS[npc]["sells"]:
		if pair[0] == item:
			price = gs.villager_price(item, pair[1])
	if price < 0 or int(gs.s["coins"]) < price * n:
		return
	if not gs.building_unlocked(item):
		var need: Array = gs.building_need(item)
		toast("You need %s level %d to build a %s." % [Data.SKILLS[need[0]]["name"], need[1], Data.ITEMS[item]["name"]], pid)
		return
	if not gs.add_item(item, n):
		return
	gs.s["coins"] = int(gs.s["coins"]) - price * n
	gs.help_villager(npc, 2 * n)
	gs.goal("buy")
	if not gs.s["bought_from"].has(npc):
		gs.s["bought_from"][npc] = true
		gs.s["friend"][npc] = mini(250, int(gs.s["friend"][npc]) + 5)

## What a villager pays for an item, or -1 if they don't want it.
func offer(npc: String, item: String) -> int:
	var buys = Data.NPCS[npc]["buys"]
	if typeof(buys) == TYPE_STRING:
		var it: Dictionary = Data.ITEMS[item]
		return int(gs.market_price(item) * 0.6) if int(it.get("base", 0)) > 0 and not it["kind"] in ["tool", "keepsake"] else -1
	for pair in buys:
		if pair[0] == item:
			return int(round(pair[1] * float(gs.s["market"][item])))
	return -1

func sell(pid: String, npc: String, item: String, n: int) -> void:
	var price := offer(npc, item)
	n = mini(n, gs.count(item))
	if price < 0 or n <= 0:
		return
	gs.remove_item(item, n)
	gs.add_coins(price * n)
	if npc != "saffi":
		gs.help_villager(npc, n)
	toast("Sold %d %s for %d coins." % [n, Data.ITEMS[item]["name"], price * n], pid)

func buy_tool(pid: String, tool: String) -> void:
	var price: int = Data.BASIC_TOOLS[tool]
	if int(gs.s["tools"][tool]) > 0 or int(gs.s["coins"]) < price:
		return
	if not gs.add_item(tool, 1):
		return
	gs.s["coins"] = int(gs.s["coins"]) - price
	gs.s["tools"][tool] = 1
	gs.help_villager("greta", 5)
	toast("Greta sells you a %s." % Data.ITEMS[tool]["name"], pid)

func upgrade_info(tool: String) -> Dictionary:
	for u in Data.UPGRADES:
		if u["tool"] == tool:
			return u
	return {}

func buy_upgrade(pid: String, tool: String) -> void:
	var u := upgrade_info(tool)
	if u.is_empty() or int(gs.s["tools"][tool]) != 1 or int(gs.s["coins"]) < int(u["price"]):
		return
	gs.s["coins"] = int(gs.s["coins"]) - int(u["price"])
	gs.s["tools"][tool] = int(u["level"])
	gs.help_villager("greta", 10)
	toast("Greta hands you the %s." % u["name"], pid)

## At the forge: make a basic tool from 1 iron bar, or upgrade one with 3.
func forge_tool(pid: String, tool: String) -> void:
	if not need_property("smith", pid):
		return
	var lvl: int = gs.s["tools"][tool]
	var bars := 1 if lvl == 0 else int(upgrade_info(tool)["bars"])
	if lvl >= 2 or gs.count("iron_bar") < bars:
		return
	if lvl == 0 and not gs.add_item(tool, 1):
		return
	gs.remove_item("iron_bar", bars)
	gs.s["tools"][tool] = lvl + 1
	gs.burn(pid, gs.grit_cost(8, "smith", pid))
	gs.gain_xp("smith", 30, "forging")
	toast("You forged %s." % ("a " + Data.ITEMS[tool]["name"] if lvl == 0 else "the " + upgrade_info(tool)["name"]), pid)

# ============================================================ buy-outs

## What stops you buying out a trade right now ("" if nothing does).
func buyout_blocker(trade: String) -> String:
	var owner: String = Data.PROPERTIES[trade]["owner"]
	var hearts := int(gs.s["friend"][owner]) / 25
	if gs.owns(trade):
		return "Already yours."
	if hearts < Data.BUYOUT_HEARTS:
		return "%s won't sell to someone they barely know (%d of %d hearts)." % [Data.NPCS[owner]["name"].split(" ")[0], hearts, Data.BUYOUT_HEARTS]
	if int(gs.s["coins"]) < gs.buyout_price(trade):
		return "You need %d coins." % gs.buyout_price(trade)
	return ""

## Buys a villager's business and property. They move out to a new home.
func buy_out(pid: String, trade: String) -> void:
	if buyout_blocker(trade) != "":
		return
	var prop: Dictionary = Data.PROPERTIES[trade]
	var price: int = gs.buyout_price(trade)
	gs.s["coins"] = int(gs.s["coins"]) - price
	gs.s["owned"].append(trade)
	gs.s["xp"][trade] = maxi(int(gs.s["xp"][trade]), 100)   # they show you the basics on the way out
	var extras: Dictionary = Data.BUYOUT_EXTRAS[trade]
	for pair in extras["items"]:
		if Data.ITEMS[pair[0]]["kind"] == "tool":
			if int(gs.s["tools"][pair[0]]) > 0:
				continue
			gs.s["tools"][pair[0]] = 1
		gs.add_item(pair[0], pair[1])
	for kind in extras["animals"]:
		if gs.s["animals"].size() < Data.MAX_ANIMALS:
			gs.add_animal(kind)
	var owner: String = Data.NPCS[prop["owner"]]["name"].split(" ")[0]
	toast("%s is yours for %d coins. %s is packing up and moving out." % [prop["name"], price, owner])

# ============================================================ store shelves

func stock(i: int, id: String) -> void:
	var sh: Dictionary = gs.s["shelves"][i]
	if sh["id"] != "" and sh["id"] != id:
		return
	var n: int = gs.count(id)
	if n <= 0:
		return
	gs.remove_item(id, n)
	sh["id"] = id
	sh["n"] = int(sh["n"]) + n
	gs.goal("stock")

func unstock(i: int) -> void:
	var sh: Dictionary = gs.s["shelves"][i]
	if sh["id"] != "" and gs.add_item(sh["id"], int(sh["n"])):
		sh["id"] = ""
		sh["n"] = 0

## A customer at shelf i decides whether the price is fair. Returns true on a sale.
func customer_decides(i: int, someone_inside: bool) -> bool:
	var sh: Dictionary = gs.s["shelves"][i]
	if sh["id"] == "":
		return false
	var id: String = sh["id"]
	var price: int = gs.shelf_price(sh)
	var willing: float = gs.market_price(id) * gs.rng.randf_range(0.85, 1.55)
	if not someone_inside:
		willing *= 0.95   # nobody at the counter to talk them into it
	if price > willing:
		toast("A customer thought the %s was too pricey." % Data.ITEMS[id]["name"])
		gs.s["day_log"]["walked"] = int(gs.s["day_log"].get("walked", 0)) + 1
		return false
	var n := 2 if gs.rng.randf() < 0.15 and int(sh["n"]) >= 2 else 1
	sh["n"] = int(sh["n"]) - n
	gs.add_coins(price * n)
	gs.s["day_log"]["sold"] = int(gs.s["day_log"]["sold"]) + n
	gs.s["sold_total"] = int(gs.s.get("sold_total", 0)) + n
	if int(gs.s["sold_total"]) >= 3:
		gs.goal("sell")
	var by_item: Dictionary = gs.s["day_log"].get("items", {})
	by_item[id] = int(by_item.get(id, 0)) + n
	gs.s["day_log"]["items"] = by_item
	gs.s["market"][id] = maxf(0.5, float(gs.s["market"][id]) - 0.04 * n)
	gs.hurt_trade(Data.ITEMS[id].get("trade", ""), 2 * n)
	toast("Sold %s%s for %d coins." % ["2 x " if n == 2 else "", Data.ITEMS[id]["name"], price * n])
	if int(sh["n"]) <= 0:
		sh["id"] = ""
		sh["n"] = 0
	return true

# ============================================================ skills

func learn(pid: String, perk: String) -> void:
	var pk: Dictionary = Data.PERKS[perk]
	if gs.has_perk(perk) or gs.skill_points() < int(pk["cost"]):
		return
	gs.s["perks"].append(perk)
	gs.s["spent_points"] = int(gs.s["spent_points"]) + int(pk["cost"])
	toast("Learned %s." % pk["name"])

# ============================================================ sleep and the day's end

func sleep(pid: String, on: bool) -> void:
	var z: Array = gs.s["sleeping"]
	if on and not z.has(pid):
		z.append(pid)
	elif not on:
		z.erase(pid)

## Runs the night. Returns the lines for the morning summary.
func end_day(passed_out: bool) -> Array:
	var log: Dictionary = gs.s["day_log"]
	gs.goal("sleep")
	var lines := ["You earned %d coins today and sold %d goods in the store." % [log["earned"], log["sold"]]]
	var by_item: Dictionary = log.get("items", {})
	if by_item.size() > 0:
		var best: String = by_item.keys()[0]
		for id in by_item:
			if int(by_item[id]) > int(by_item[best]):
				best = id
		lines.append("Best seller: %s (%d sold)." % [gs.item_name(best), by_item[best]])
	if int(log.get("walked", 0)) > 0:
		lines.append("%d customer%s left without buying because of the price." % [log["walked"], "" if int(log["walked"]) == 1 else "s"])
	if passed_out:
		var lost := mini(int(int(gs.s["coins"]) * 0.1), 100)
		gs.s["coins"] = int(gs.s["coins"]) - lost
		lines.append("Nobody made it to bed by 2 AM. %s carried you home, and %d coins went missing on the way." % [best_friend(), lost])
	lines.append_array(gs.end_day())
	gs.start_day()
	for pid in gs.s["players"]:
		gs.s["players"][pid]["grit"] = 60 if passed_out else Data.MAX_GRIT
	if gs.s["event"] != "":
		lines.append("News: " + gs.s["event"])
	var sp: String = gs.s.get("spouse", "")
	if gs.s.get("wedding", "") != "":
		lines.append("This morning the whole town gathered at the Pact Stone, and you and %s shared a hearth. %s has moved into your home behind the shop." % [Data.NPCS[sp]["name"].split(" ")[0], Data.NPCS[sp]["name"].split(" ")[0]])
		gs.s["wedding"] = ""
	elif sp != "" and gs.rng.randf() < 0.75 and gs.villager_status(sp) != "homeless":
		var g: Array = Data.SPOUSE_GIFTS.get(sp, ["bread", 1])
		if gs.add_item(g[0], int(g[1])):
			lines.append("%s left you %d %s on the table." % [Data.NPCS[sp]["name"].split(" ")[0], g[1], gs.item_name(g[0]).to_lower()])
	for r in gs.s["requests"]:
		if int(r["days"]) == Data.REQUEST_DAYS:
			lines.append("Help wanted: %s would pay %d coins for %d %s." % [Data.NPCS[r["npc"]]["name"].split(" ")[0], r["reward"], r["n"], gs.item_name(r["item"]).to_lower()])
	if gs.s["rain"]:
		lines.append("It's snowing. Bundle up." if int(gs.s["season"]) == 3 else "It's raining, so the soil is already watered.")
	return lines

func best_friend() -> String:
	var best := "Nell"
	var top := -1
	for id in gs.s["friend"]:
		if int(gs.s["friend"][id]) > top:
			top = int(gs.s["friend"][id])
			best = Data.NPCS[id]["name"].split(" ")[0]
	return best
