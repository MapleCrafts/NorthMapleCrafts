extends RefCounted
## ---------------------------------------------------------------------------
## Screens: every dialog in the game (title, villagers, shops, crafting,
## shelves, skills, help, co-op). Each function builds one screen with
## game.menu.open(title, text, buttons).
##
## Screens never change the save directly. Buttons call game.do(action, args),
## which runs the action (on the host, in co-op) and then redraws the screen.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const Actions = preload("res://scripts/actions.gd")

var game    # main.gd
var current := Callable()   # the screen to redraw when the state changes

func _init(g) -> void:
	game = g

var gs:
	get:
		return game.gs
var s: Dictionary:
	get:
		return game.gs.s

func show(title: String, text: String, options: Array, live: Callable = Callable()) -> void:
	current = live
	# on the title screen the box sits low and to the left, so the town scene shows
	game.menu.anchor_y = 0.64 if game.in_title else 0.5
	game.menu.anchor_x = 0.2 if game.in_title else 0.5
	game.menu.width = 400 if game.in_title else 640
	game.menu.open(title, text, options)

func close() -> void:
	current = Callable()
	game.menu.close()

## Redraws the open screen (after an action, or when the host sends news).
func refresh() -> void:
	if game.menu.is_open() and current.is_valid():
		current.call()

func act(action: String, args: Dictionary = {}) -> void:
	game.do(action, args)

# ============================================================ title and set-up

func title() -> void:
	var opts := []
	if gs.has_save():
		opts.append(["Continue your store", func(): game.continue_game()])
	opts.append(["Start a new store", pick_trade])
	if game.net.available():
		opts.append(["Join a friend's store (online co-op)", join])
	opts.append(["How to play", func(): help(title)])
	opts.append(["Settings", func(): settings(title)])
	if not OS.has_feature("web"):
		opts.append(["Quit", func(): game.get_tree().quit()])
	show("", "Test build. Plays with an Xbox controller or keyboard and mouse.", opts)

const TRADE_BLURBS := {
	"tailor": "Start at Varga Tailoring. Sew shirts, gloves, hats, boots and coats.",
	"cook": "Start at the Lantern. Bake and stew; food also refuels your lantern.",
	"smith": "Start at the Strand Smithy. Mine the quarry, smelt bars, forge goods and tools.",
	"rancher": "Start at Whitlock Ranch with two cows and two sheep. Feed, tend, tan hides.",
	"farmer": "Start at the Ostby Farm. Till the fields and grow wheat, cotton and potatoes.",
}

func pick_trade() -> void:
	var opts := []
	for t in Data.TRADES:
		opts.append(["%s: %s" % [Data.TRADES[t], TRADE_BLURBS[t]], func(): game.new_game(t)])
	opts.append(["Back", title])
	show("Choose your trade", "You can learn every trade in time, but your own trade is twice as fast and costs less grit.", opts)

func intro(trade: String) -> void:
	show("Your great-aunt's store",
		"Your great-aunt left you money and a name: Hearthmark. You used it to buy %s, and its front room is now your shop.\n\nYou came here as a %s. The town needs every trade: farmers, ranchers, tailors, cooks and smiths. Make goods yourself, or buy them from the villagers who make them. Make good friends, and one day they might sell you their business too.\n\nStock your shelves, set your prices, and sell from 9 AM to 6 PM. Sleep in the bed at the back to end the day. M opens the map (it marks villagers once you've met them). Press H or Start any time for help." % [Data.PROPERTIES[trade]["name"], Data.TRADES[trade].to_lower()],
		[["Start", close]])

# ============================================================ co-op

func join() -> void:
	var opts := [
		["@field", "name", "Your name", game.profile_name],
		["@field", "address", "Host address (for example 100.101.102.103)", game.last_address],
	]
	for t in Data.TRADES:
		opts.append(["Join as a %s" % Data.TRADES[t], func(): game.join(game.menu.field("name"), game.menu.field("address"), t)])
	opts.append(["Back", title])
	show("Join a friend's store",
		"Ask the host for their address (they see it after choosing \"Open store to co-op\" in their pause menu). If you've played in this store before under the same name, you keep your old trade whichever button you press.", opts)

func connecting(address: String) -> void:
	show("Connecting", "Knocking on the door at %s..." % address, [["Cancel", func(): game.leave_session("")]])

func coop_info() -> void:
	var lines := []
	for ip in game.net.local_addresses():
		lines.append(("%s   (Tailscale, use this one)" % ip) if ip.begins_with("100.") else ip)
	var addr := "\n".join(lines) if lines.size() > 0 else "(no network address found)"
	var who := []
	for pid in game.online_players():
		who.append("%s (%s)" % [pid, Data.TRADES[gs.trade_of(pid)]])
	show("Your store is open to co-op",
		"Your partner chooses \"Join a friend's store\" and types one of these addresses:\n\n%s\n\nIn the store now: %s.\nUp to 4 players. Coins, pack and shelves are shared, like a joint business. Each of you has your own lantern. The day ends when everyone is in bed." % [addr, ", ".join(who)],
		[["Close", close]], coop_info)

# ============================================================ pause and help

func pause() -> void:
	var opts := [["Resume", close], ["How to play", func(): help(pause)], ["Skills", skills], ["Settings", func(): settings(pause)]]
	if game.is_host() and game.net.available() and not game.net.active():
		opts.append(["Open store to co-op (host)", func(): game.open_coop()])
	elif game.net.active() and game.is_host():
		opts.append(["Co-op: show my address", coop_info])
	var quit_label := "Leave the store" if game.is_client() else "Save and quit to title"
	opts.append([quit_label, func(): game.leave_session("")])
	var note := "Your partner's store saves when everyone sleeps." if game.is_client() else "The game saves each time the day ends."
	show("Paused", "%s, %s. %s" % [gs.date_text(), gs.time_text(), note], opts)

## Sound, screen shake, the controls line and fullscreen. Saved on this
## computer (not in the store's save), so each co-op player keeps their own.
func settings(back: Callable = close) -> void:
	var g = game
	var pct := func(v: float) -> String: return "%d%%" % int(round(v * 100))
	var step := func(v: float) -> float: return 0.0 if v >= 0.99 else minf(1.0, snappedf(v + 0.2, 0.2))
	var changed := func() -> void:
		g.save_profile()
		settings(back)
	var opts := [
		["Sound effects: %s" % pct.call(g.sfx.sfx_volume), func(): g.sfx.sfx_volume = step.call(g.sfx.sfx_volume); g.sfx.play("coin"); changed.call()],
		["Music: %s" % pct.call(g.sfx.music_volume), func(): g.sfx.music_volume = step.call(g.sfx.music_volume); changed.call()],
		["Screen shake: %s" % ("on" if g.settings_shake else "off"), func(): g.settings_shake = not g.settings_shake; changed.call()],
		["Controls reminder at the bottom: %s" % ("on" if g.settings_hints else "off"), func(): g.settings_hints = not g.settings_hints; changed.call()],
	]
	if not OS.has_feature("web"):
		opts.append(["Fullscreen: %s" % ("on" if g.settings_fullscreen else "off"), func(): g.settings_fullscreen = not g.settings_fullscreen; g.apply_fullscreen(); changed.call()])
	opts.append(["Back", back])
	show("Settings", "Press a setting to change it. These are saved on this computer.", opts)

func help(back: Callable = close) -> void:
	show("How to play",
		"Move: left stick, D-pad, WASD or arrows\nAct (talk, harvest, open, tend animals): A, E or right-click\nUse the selected item or tool (and eat food): X, Space or left-click\nChange item: LB / RB, Q / R, mouse wheel or 1-0\nSkills: Y or K      Back / pause: B or Esc\n\n" +
		"THE STORE: put goods on your shelves and set a price. Customers come in from 9 AM to 6 PM, faster when someone is in the store. Prices move every day, and selling lots of one thing drives its price down.\n\n" +
		"YOUR PROPERTY: each trade has a home on the map: the ranch, the farm, the smithy, the tailor's and the Lantern. Any property you own opens into your shop. Its workplace (forge, sewing bench, stove, tanning rack, fields, pasture) only works for you once you own it.\n\n" +
		"MAKING THINGS: start a job at a workplace and it runs while you do other things. Come back to collect it. Your own trade works twice as fast.\n\n" +
		"HOMES: each property you own has a home inside. Buy furniture and station kits (mill, loom, churn, oven, cheese cellar, smelter) from Otto the carpenter, select them and press X / Space to place them in a home or on your yard. New stations turn goods into better ones.\n\n" +
		"FRIENDS: talk every day and give gifts (one a day each; birthdays count triple). Festivals on day 13 of each season bring everyone to the square.\n\n" +
		"SEASONS: crops only grow in their seasons and wither when the season turns. Nothing grows in winter.\n\n" +
		"GROWING: make friends with a villager (3 hearts) and save up, and you can buy out their business. They move out to a new home in town.\n\n" +
		"BUYING INSTEAD: every villager sells what they make. Buying saves your time and grit.\n\n" +
		"YOUR LANTERN: work burns grit. A low lantern makes you slower but never stops you. Eat food to refuel and sleep before 2 AM.",
		[["Back", back]])

# ============================================================ villagers

func talk(id: String) -> void:
	current = Callable()
	act("talk", {"npc": id})
	var d: Dictionary = Data.NPCS[id]
	var lines: Array = d["lines"]
	var role: String = d["role"]
	var status: String = gs.villager_status(id)
	var jobless: bool = status != "working"
	if status == "moved":
		lines = Data.MOVED[id]["lines"]
		role = Data.MOVED[id]["role"]
	elif status == "homeless":
		lines = Data.HOMELESS_LINES
		role = "Lives in the riverside tents"
	var day_index: int = int(s["day"]) + int(s["season"]) * Data.SEASON_DAYS
	var line: String = lines[day_index % lines.size()]
	var liv: int = s["livelihood"].get(id, 70)
	if not jobless and d["trade"] != "":
		if liv < 25:
			line = "I don't know how much longer I can keep this going. Nobody's buying from me anymore."
		elif liv < 45:
			line = "Slow week. Folk aren't buying from me like they used to."
	if s.get("spouse", "") == id:
		role = "Your spouse. " + role
		lines = Data.SPOUSE_LINES
		line = lines[day_index % lines.size()]
	elif s.get("courting", "") == id:
		role += ". Wearing your Hearth Ribbon"
	var hearts := int(s["friend"][id]) / 25
	# a heart scene the first time you reach 4 or 8 hearts
	if Data.HEART_EVENTS.has(id):
		for need in [4, 8]:
			var tag := "%s:%d" % [id, need]
			if hearts >= need and not s["seen_events"].has(tag):
				act("seen_event", {"event": tag})
				if game.is_client():
					s["seen_events"].append(tag)   # so it doesn't show twice before the host replies
				show("%s (%d hearts)" % [d["name"], need], Data.HEART_EVENTS[id][need], [["Continue", func(): talk(id)]])
				return
	var extra := ""
	if gs.is_birthday(id):
		extra = "\nIt's %s's birthday today." % d["name"].split(" ")[0]
	var text := "%s\nFriendship: %d / 10%s\n\n\"%s\"" % [role, hearts, extra, line]
	var opts := []
	var ri: int = gs.request_for(id)
	if ri >= 0:
		var r: Dictionary = s["requests"][ri]
		var have: int = gs.count(r["item"])
		text += "\n\nAsked on the market board for %d %s (%d days left)." % [r["n"], gs.item_name(r["item"]), r["days"]]
		opts.append(["Deliver %d %s for %d coins (you have %d)" % [r["n"], gs.item_name(r["item"]), r["reward"], have],
			func(): act("deliver", {"npc": id}); talk(id), have < int(r["n"])])
	opts.append(["Give a gift" if not s["gifted"].has(id) else "Give a gift (already gave one today)", func(): gift(id), s["gifted"].has(id)])
	if not jobless and d["sells"].size() > 0:
		opts.append(["Buy", func(): buy(id)])
	if not jobless and (typeof(d["buys"]) == TYPE_STRING or d["buys"].size() > 0):
		opts.append(["Sell to %s" % d["name"].split(" ")[0], func(): sell(id)])
	if id == "greta" and not jobless:
		opts.append(["Tools and upgrades", greta_tools])
	if (id == "cal" and not jobless) or id == "saffi":
		opts.append(["Buy animals", func(): animals(id)])
	if not jobless and d["trade"] != "":
		opts.append(["Ask about buying %s" % Data.PROPERTIES[d["trade"]]["name"], func(): buy_out(id)])
	opts.append(["Goodbye", close])
	game.menu.portrait = "npc_" + id
	show(d["name"], text, opts)

func gift(id: String) -> void:
	var opts := []
	var seen := {}
	for i in s["inv"].size():
		var it = s["inv"][i]
		if it == null or seen.has(it["id"]) or Data.ITEMS[it["id"]]["kind"] == "tool":
			continue
		seen[it["id"]] = true
		var slot: int = i
		opts.append([Data.ITEMS[it["id"]]["name"], func(): act("gift", {"npc": id, "slot": slot}); close()])
	if opts.is_empty():
		opts.append(["You have nothing to give.", func(): pass, true])
	opts.append(["Back", func(): talk(id)])
	show("A gift for " + Data.NPCS[id]["name"].split(" ")[0], "Everyone has things they love. Birthday gifts count three times. Nell's archive and Otto's ledger know birthdays: check the calendar on the market board.", opts)

func buy_out(id: String) -> void:
	var trade: String = Data.NPCS[id]["trade"]
	var prop: Dictionary = Data.PROPERTIES[trade]
	var price: int = gs.buyout_price(trade)
	var blocker: String = game.actions.buyout_blocker(trade)
	var text := "%s would sell %s, its workplace and everything that comes with it for %d coins. You have %d.\n\nThey'd move out to a new home elsewhere in town." % [Data.NPCS[id]["name"].split(" ")[0], prop["name"], price, s["coins"]]
	if blocker != "":
		text += "\n\n" + blocker
	show("Buy " + prop["name"], text,
		[["Buy it for %d coins" % price, func(): act("buy_out", {"trade": trade}); close(), blocker != ""],
		["Not now", func(): talk(id)]])

func buy(id: String) -> void:
	var d: Dictionary = Data.NPCS[id]
	var opts := []
	var coins: int = s["coins"]
	var hidden := 0
	for pair in d["sells"]:
		var item: String = pair[0]
		var price: int = gs.villager_price(item, pair[1])
		var note := ""
		if Data.ITEMS[item]["kind"] == "seed":
			var crop: Dictionary = Data.CROPS[Data.ITEMS[item]["crop"]]
			if not gs.in_season(Data.ITEMS[item]["crop"]):
				hidden += 1   # seeds only go on sale in a season they grow in
				continue
			note = "  %dd" % int(crop["days"]) + (", regrows" if int(crop.get("regrow", 0)) > 0 else "") + (", perennial" if crop.get("perennial", false) else "")
		if not gs.building_unlocked(item):
			var need: Array = gs.building_need(item)
			opts.append(["%s: needs %s %d (see Skills)" % [Data.ITEMS[item]["name"], Data.SKILLS[need[0]]["name"], need[1]], func(): pass, true])
			continue
		opts.append(["%s: %d coins%s   (you have %d)" % [Data.ITEMS[item]["name"], price, note, gs.count(item)], func(): act("buy", {"npc": id, "item": item, "n": 1}), coins < price])
		if not Data.ITEMS[item]["kind"] in ["furniture", "station"]:
			opts.append(["      Buy 5 for %d" % (price * 5), func(): act("buy", {"npc": id, "item": item, "n": 5}), coins < price * 5])
	opts.append(["Back", func(): talk(id)])
	show("Buy from " + d["name"], "You have %d coins." % coins + ("  Seeds for other seasons come back when their season does." if hidden > 0 else ""), opts, func(): buy(id))

func sell(id: String) -> void:
	var d: Dictionary = Data.NPCS[id]
	var opts := []
	var seen := {}
	for it in s["inv"]:
		if it == null or seen.has(it["id"]):
			continue
		seen[it["id"]] = true
		var item: String = it["id"]
		var price: int = game.actions.offer(id, item)
		if price < 0:
			continue
		var have: int = gs.count(item)
		opts.append(["Sell %s: %d coins each   (you have %d)" % [Data.ITEMS[item]["name"], price, have], func(): act("sell", {"npc": id, "item": item, "n": 1})])
		opts.append(["      Sell all for %d" % (price * have), func(): act("sell", {"npc": id, "item": item, "n": have})])
	if opts.is_empty():
		opts.append(["You have nothing they want right now.", func(): pass, true])
	opts.append(["Back", func(): talk(id)])
	show("Sell to " + d["name"], "", opts, func(): sell(id))

func greta_tools() -> void:
	var opts := []
	var coins: int = s["coins"]
	for tool in Data.BASIC_TOOLS:
		if int(s["tools"][tool]) == 0:
			var price: int = Data.BASIC_TOOLS[tool]
			opts.append(["Buy a %s: %d coins" % [Data.ITEMS[tool]["name"], price], func(): act("buy_tool", {"tool": tool}), coins < price])
	for u in Data.UPGRADES:
		var lvl: int = s["tools"][u["tool"]]
		if lvl == 0:
			continue
		if lvl >= int(u["level"]):
			opts.append([u["name"] + " (owned)", func(): pass, true])
		else:
			opts.append(["%s: %d coins" % [u["name"], u["price"]], func(): act("buy_upgrade", {"tool": u["tool"]}), coins < int(u["price"])])
	opts.append(["Back", func(): talk("greta")])
	show("Greta's tools", "Better tools save you grit every day. You have %d coins." % coins, opts, greta_tools)

func animals(npc: String) -> void:
	var opts := []
	var coins: int = s["coins"]
	var full: bool = s["animals"].size() >= Data.MAX_ANIMALS
	for kind in Data.ANIMALS:
		var price: int = game.actions.animal_price(npc, kind)
		var info: Dictionary = Data.ANIMALS[kind]
		opts.append(["A %s: %d coins (gives %s)" % [info["name"].to_lower(), price, Data.ITEMS[info["product"]]["name"].to_lower()], func(): act("buy_animal", {"npc": npc, "kind": kind}), full or coins < price])
	opts.append(["Back", func(): talk(npc)])
	var note := "Your animals live in the Whitlock pasture once you own the ranch. It holds %d animals. You have %d. Fill the trough with wheat; each animal eats one a night, and fed animals produce every morning." % [Data.MAX_ANIMALS, s["animals"].size()]
	if npc == "saffi":
		note = "Road prices: a quarter more than the ranch. " + note
	show("Animals for sale", note + "\n\nYou have %d coins." % coins, opts, func(): animals(npc))

# ============================================================ making things

func station(name: String) -> void:
	var type: String = gs.station_type(name)
	var info: Dictionary = Data.STATIONS[type]
	var st: Dictionary = s["stations"][name]
	var trade: String = info["trade"]
	var opts := []
	if not "|" in name and not gs.owns(trade):
		var prop: Dictionary = Data.PROPERTIES[trade]
		show(info["name"], "This belongs to %s at %s. Buy out the business to use it." % [Data.NPCS[prop["owner"]]["name"], prop["name"]], [["Close", close]])
		return
	var done: Array = st["done"]
	if done.size() > 0:
		opts.append(["Collect %d finished %s" % [done.size(), "item" if done.size() == 1 else "items"], func(): act("collect", {"station": name})])
	var head := ""
	if st["job"] != "":
		head = "Working on: %s, %s left.\n\n" % [Data.ITEMS[st["job"]]["name"], Actions.minutes_text(int(st["left"]))]
	for r in Data.RECIPES:
		if r["station"] != type:
			continue
		var mins: int = gs.job_minutes(int(r["minutes"]), trade, game.me)
		var needs := []
		var ok: bool = st["job"] == ""
		for m in r["needs"]:
			needs.append("%d %s (have %d)" % [r["needs"][m], Data.ITEMS[m]["name"], gs.count(m)])
			if gs.count(m) < int(r["needs"][m]):
				ok = false
		var label := "%s: %s, %s, sells ~%d" % [Data.ITEMS[r["id"]]["name"], ", ".join(needs), Actions.minutes_text(mins), gs.market_price(r["id"])]
		opts.append([label, func(): act("craft", {"station": name, "recipe": r["id"]}), not ok])
	if type == "forge":
		for tool in ["hoe", "can", "pickaxe"]:
			var lvl: int = s["tools"][tool]
			if lvl >= 2:
				continue
			var bars: int = 1 if lvl == 0 else int(game.actions.upgrade_info(tool)["bars"])
			var what: String = ("Forge a " + Data.ITEMS[tool]["name"]) if lvl == 0 else ("Forge the " + game.actions.upgrade_info(tool)["name"])
			opts.append(["%s: %d iron bar%s (have %d)" % [what, bars, "" if bars == 1 else "s", gs.count("iron_bar")], func(): act("forge_tool", {"tool": tool}), gs.count("iron_bar") < bars])
	if "|" in name and st["job"] == "" and done.is_empty():
		var parts: PackedStringArray = name.split("|")
		opts.append(["Pick up the %s" % info["name"].to_lower(), func(): act("pickup", {"home": parts[0], "tile": gs.unkey(parts[1])}); close()])
	opts.append(["Close", close])
	var note := "This is your trade, so it goes quickly." if gs.is_my_trade(trade, game.me) else "%s work isn't your trade, so it takes you twice as long." % Data.TRADES[trade]
	show(info["name"], head + note + " Jobs keep working while you do other things.", opts, func(): station(name))

# ============================================================ the store

func shelf(i: int) -> void:
	var sh: Dictionary = s["shelves"][i]
	var opts := []
	var text := "This shelf is empty."
	if sh["id"] != "":
		text = "On this shelf: %d %s at %d coins each (%s price; market price %d)." % [sh["n"], Data.ITEMS[sh["id"]]["name"], gs.shelf_price(sh), Data.PRICE_TIER_NAMES[int(sh["tier"])], gs.market_price(sh["id"])]
	var seen := {}
	for it in s["inv"]:
		if it == null or seen.has(it["id"]):
			continue
		var id: String = it["id"]
		seen[id] = true
		var kind: String = Data.ITEMS[id]["kind"]
		if kind == "tool" or kind == "seed" or kind == "keepsake":
			continue
		if sh["id"] == "" or sh["id"] == id:
			opts.append(["Stock all %s (%d)" % [Data.ITEMS[id]["name"], gs.count(id)], func(): act("stock", {"shelf": i, "item": id})])
	if sh["id"] != "":
		for tier in Data.PRICE_TIERS.size():
			var p := int(round(gs.market_price(sh["id"]) * Data.PRICE_TIERS[tier]))
			opts.append(["Set price: %s (%d coins)%s" % [Data.PRICE_TIER_NAMES[tier], p, "   <" if tier == int(sh["tier"]) else ""], func(): act("price", {"shelf": i, "tier": tier})])
		opts.append(["Take everything back", func(): act("unstock", {"shelf": i})])
	opts.append(["Close", close])
	show("Shelf %d" % (i + 1), text + "\n\nHigher prices earn more per sale, but more customers walk away.", opts, func(): shelf(i))

## A storage chest: put whole stacks in, take whole stacks out.
func chest(ck: String, home: String, tile: Vector2i) -> void:
	var box: Array = s["chests"].get(ck, [])
	var opts := []
	for i in box.size():
		var st: Dictionary = box[i]
		var idx: int = i
		opts.append(["Take out %s x%d" % [gs.item_name(st["id"]), st["n"]], func(): act("chest_take", {"chest": ck, "index": idx})])
	var seen := {}
	for it in s["inv"]:
		if it == null or seen.has(it["id"]) or Data.ITEMS[it["id"]]["kind"] == "tool":
			continue
		var id: String = it["id"]
		seen[id] = true
		opts.append(["Put in all %s (%d)" % [gs.item_name(id), gs.count(id)], func(): act("chest_put", {"chest": ck, "item": id})])
	if box.is_empty():
		opts.append(["Pick up the chest", func(): act("pickup", {"home": home, "tile": tile}); close()])
	opts.append(["Close", close])
	var text := "Empty. Up to %d different goods fit, any amount of each." % Data.CHEST_SLOTS if box.is_empty() else "%d of %d spaces used. Everyone in the store shares it." % [box.size(), Data.CHEST_SLOTS]
	show("Storage chest", text, opts, func(): chest(ck, home, tile))

func board() -> void:
	if not s["goals"].has("board"):
		act("goal", {"id": "board"})
	var lines := []
	for id in ["wheat", "cotton", "potato", "corn", "pumpkin", "milk", "wool", "leather", "iron_bar", "flour", "butter", "cloth",
			"shirt", "boots", "coat", "fine_dress", "bread", "cheese", "stew", "potato_pie", "butter_cake", "steel_bar", "horseshoes", "steel_knife"]:
		var m: float = s["market"][id]
		var trend := "steady"
		if m > 1.08:
			trend = "high"
		elif m < 0.92:
			trend = "low"
		lines.append("%s: %d (%s)" % [Data.ITEMS[id]["name"], gs.market_price(id), trend])
	var head: String = ("News: " + s["event"] + "\n\n") if s["event"] != "" else ""
	if s["requests"].size() > 0:
		var wants := []
		for r in s["requests"]:
			wants.append("%s wants %d %s: pays %d coins (%d days left)" % [Data.NPCS[r["npc"]]["name"].split(" ")[0], r["n"], gs.item_name(r["item"]), r["reward"], r["days"]])
		head += "HELP WANTED (talk to them to deliver)\n" + "\n".join(wants) + "\n\n"
	var fest: Dictionary = Data.FESTIVALS[int(s["season"])]
	var cal := ["%s %d: %s" % [Data.SEASONS[s["season"]], Data.FESTIVAL_DAY, fest["name"]]]
	for npc in Data.NPCS:
		var b: Array = Data.NPCS[npc]["birthday"]
		if int(b[0]) == int(s["season"]):
			cal.append("%s %d: %s's birthday" % [Data.SEASONS[s["season"]], b[1], Data.NPCS[npc]["name"].split(" ")[0]])
	head += "This season: " + ", ".join(cal) + "\n\n"
	var rows := []
	for i in range(0, lines.size(), 4):
		rows.append("   ".join(lines.slice(i, i + 4)))
	show("Market board", head + "\n".join(rows), [["Close", close]])

func skills() -> void:
	var pts: int = gs.skill_points()
	var opts := []
	for p in Data.PERKS:
		var pk: Dictionary = Data.PERKS[p]
		var owned: bool = gs.has_perk(p)
		var label := "%s: %s (%d pt). %s" % [Data.TRADES[pk["trade"]], pk["name"], pk["cost"], pk["text"]]
		if owned:
			label = "Learned: %s. %s" % [pk["name"], pk["text"]]
		opts.append([label, func(): act("learn", {"perk": p}), owned or pts < int(pk["cost"])])
	opts.append(["Close", close])
	var lv := []
	for t in Data.TRADES:
		lv.append("%s %d" % [Data.TRADES[t], gs.level(t)])
	show("Skills", "Levels: %s\nSkill points to spend: %d (shared by the whole store)\n\nYou earn a point each time a trade levels up. Practise a trade to level it." % ["   ".join(lv), pts], opts, skills)

# ============================================================ sleep

func bed() -> void:
	show("Bed", "Go to sleep and end the day? The game saves when the day ends.", [["Sleep", func(): game.go_to_sleep()], ["Not yet", close]])

func sleeping() -> void:
	var awake := []
	for pid in game.online_players():
		if not s["sleeping"].has(pid):
			awake.append(pid)
	show("Sleeping", "Waiting for %s to go to bed." % (" and ".join(awake) if awake.size() > 0 else "the others"),
		[["Get up again", func(): act("wake"); close()]], sleeping)

func day_end(lines: Array) -> void:
	show("Morning, " + gs.date_text(), "\n".join(lines), [["Good morning", close]])

# ============================================================ lore and signs

func lore(it: Dictionary) -> void:
	match it["type"]:
		"pact_stone":
			show("The Pact Stone", "Six sigils ring the old stone: a sheaf of wheat, a horn, a needle, a ladle and a hammer.\n\nThe sixth has been chiselled away. Only a faint outline is left, the same shape as the mark over your store's door.", [["Close", close]])
		"note":
			show("A note on the desk", "In your great-aunt's spidery hand:\n\n\"Sell. Never make.\"\n\nThat's all it says. Grumpy shopkeeping advice, probably.", [["Close", close]])
		"old_well": old_well()
		"sign":
			show("Signpost", it["text"], [["Close", close]])
		"door":
			game.toast("%s is closed right now." % it["name"])

# ============================================================ the Old Town delves

## The old well in the square leads down to the Old Town, the first Hearthmark.
func old_well() -> void:
	var gs = game.gs
	if int(gs.s["tools"]["sword"]) == 0:
		show("The old well", "The boards over the well are loose. Under them, wrapped in oilcloth, is a short sword with your great-aunt's mark on the hilt, and a note:\n\n\"The Old Town is under all of us. Mind the Hollows. Bring bread.\"\n\nA rope ladder goes down into the dark.",
			[["Take the sword", func(): act("find_sword"); close(); game.toast("You got a sword. Pick it on your hotbar and press X / Space to swing.")]])
		return
	var opts := []
	var lit: Array = gs.s["lanterns"].duplicate()
	lit.sort()
	for n in lit:
		opts.append(["Climb down to %s" % Data.STREETS[n - 1], func(): close(); game.enter_delve(n)])
	opts.append(["Not now", close])
	var txt := "Cold air breathes up from the Old Town, the first Hearthmark, buried under this one. Somewhere below, a shop bell rings.\n\nFurthest street reached: %d of %d.\nRelight a street's old lantern with coal and you can climb straight down to it. Smiths make splitting wedges and flare lanterns at the forge. Food heals you down there." % [int(gs.s["delve_best"]), Data.STREETS.size()]
	show("The old well", txt, opts)

## A blocked way at the end of a street, opened with goods from a trade.
func gate(street: int) -> void:
	var g: Dictionary = Data.GATES[street]
	var have: int = game.gs.count(g["item"])
	var need: int = g["n"]
	var txt := "%s\n\nNeeds %d %s (you have %d). That's %s work." % [g["text"], need, Data.ITEMS[g["item"]]["name"].to_lower(), have, "a " + Data.TRADES[g["trade"]].to_lower() + "'s"]
	show(g["name"], txt, [["Use %d %s" % [need, Data.ITEMS[g["item"]]["name"].to_lower()], func(): act("open_gate", {"street": street}); close(), have < need], ["Leave it", close]])

## Some streets have the front of an old shop, with a scrap of the town's story.
const SHOPFRONTS := {
	3: ["A chandler's shopfront", "Candle moulds and a cold vat. A notice in the window: \"Six trades, six doors, one square. What one makes, another needs.\""],
	5: ["A weaver's shopfront", "Bolts of cloth gone to dust. Over the door, a needle sigil, the same as one on the Pact Stone. A ledger on the counter lists the same family name for two hundred years."],
	7: ["A baker's shopfront", "The oven door hangs open. Scratched into the bricks: \"The grocer bought the mill. Then the dairy. Then us.\""],
	9: ["A grocer's shopfront", "The shelves are full of tins with your great-aunt's mark, but older, much older. A sign in the window reads: \"We sell what others make. Everyone needs us.\" Someone has scratched underneath: \"Until there's no one left to make anything.\""],
	12: ["The first Hearthmark", "This is your store. The same counter, the same door, the same mark. A painted list on the wall names five trades, crossed out one by one. The last line, in fresh paint: \"The town above starts again.\""],
}

func shopfront(floor_n: int) -> void:
	var d: Array = SHOPFRONTS.get(floor_n, ["An old shopfront", "Empty shelves and a cold stove."])
	show(d[0], d[1], [["Close", close]])

