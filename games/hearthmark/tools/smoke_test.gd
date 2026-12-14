extends SceneTree
## ---------------------------------------------------------------------------
## Smoke test: plays a few days of every trade with no window, and checks the
## basic loops still work. Run it from the project folder with:
##
##   godot --headless --path . --script res://tools/smoke_test.gd
##
## It prints PASS / FAIL lines and exits with code 1 if anything failed.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const GameState = preload("res://scripts/game_state.gd")

var game
var failures := 0

func check(ok: bool, what: String) -> void:
	print(("PASS  " if ok else "FAIL  ") + what)
	if not ok:
		failures += 1

func _initialize() -> void:
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	for trade in Data.TRADES:
		await play(trade)
	print("%d failure(s)" % failures)
	quit(1 if failures > 0 else 0)

func play(trade: String) -> void:
	game.new_game(trade)
	game.screens.close()
	await process_frame
	var s: Dictionary = game.gs.s
	var me: String = game.me
	print("--- %s" % trade)
	check(game.gs.trade_of(me) == trade, "starts as a %s" % trade)
	check((game.gs.count("hoe") > 0) == (trade == "farmer"), "only the farmer starts with a hoe")
	match trade:
		"farmer":
			game.teleport(Vector2i(36, 8))
			game.player.facing = Vector2i(1, 0)
			game.selected = slot_of("hoe")
			game.use_tool(); game.tool_cooldown = 0
			check(s["tilled"].size() == 1, "hoe tills the yard")
			game.selected = slot_of("wheat_seeds")
			game.use_tool(); game.tool_cooldown = 0
			game.selected = slot_of("can")
			game.use_tool(); game.tool_cooldown = 0
			var k := GameState.key(Vector2i(37, 8))
			check(s["tilled"][k]["crop"] == "wheat" and s["tilled"][k]["w"], "seed planted and watered")
			for d in 4:
				s["tilled"][k]["w"] = true
				game.run_night(false)
			game.teleport(Vector2i(36, 8))
			game.player.facing = Vector2i(1, 0)
			var before: int = game.gs.count("wheat")
			game.act()
			check(game.gs.count("wheat") > before, "wheat harvested after 4 watered days")
		"rancher":
			check(s["animals"].size() == 4 and game.animal_nodes.size() == 4, "four animals in the pen")
			game.do("feed")
			check(int(s["trough"]) == 12, "wheat goes into the trough")
			game.run_night(false)
			check(s["animals"][0]["ready"].size() > 0, "a fed cow gives milk overnight")
			game.do("tend", {"index": 0})
			check(game.gs.count("milk") > 0, "milk collected")
			game.gs.add_item("rawhide", 1)
			game.do("craft", {"station": "rack", "recipe": "leather"})
			check(s["stations"]["rack"]["job"] == "leather", "tanning rack started")
		"smith":
			game.teleport(Vector2i(63, 66))
			var rock := ""
			for k in s["rocks"]:
				rock = k
				break
			var t: Vector2i = GameState.unkey(rock)
			s["rocks"].clear()
			s["rocks"][rock] = "ore"
			game.teleport(t + Vector2i(-1, 0))
			game.player.facing = Vector2i(1, 0)
			game.selected = slot_of("pickaxe")
			var ore: int = game.gs.count("iron_ore")
			game.use_tool(); game.tool_cooldown = 0
			check(game.gs.count("iron_ore") > ore, "pickaxe mines ore")
			game.do("craft", {"station": "forge", "recipe": "iron_bar"})
			check(s["stations"]["forge"]["job"] == "iron_bar", "forge smelting")
			for i in 200:
				game.gs.tick_stations()
			game.do("collect", {"station": "forge"})
			check(game.gs.count("iron_bar") == 1, "iron bar collected")
			game.do("forge_tool", {"tool": "hoe"})
			check(game.gs.count("hoe") == 1, "forged a hoe from an iron bar")
		"cook":
			game.do("craft", {"station": "stove", "recipe": "bread"})
			for i in 100:
				game.gs.tick_stations()
			game.do("collect", {"station": "stove"})
			check(game.gs.count("bread") >= 4, "baked bread")
		"tailor":
			check(game.gs.unemployed("ines"), "Ines is out of work in a tailor start")
			game.do("craft", {"station": "bench", "recipe": "shirt"})
			for i in 100:
				game.gs.tick_stations()
			game.do("collect", {"station": "bench"})
			check(game.gs.count("shirt") == 1, "sewed a shirt")
			game.do("stock", {"shelf": 0, "item": "shirt"})
			var coins: int = s["coins"]
			game.do("price", {"shelf": 0, "tier": 0})
			var sold := false
			for i in 20:
				if game.actions.customer_decides(0, true):
					sold = true
					break
				if s["shelves"][0]["id"] == "":
					break
			check(sold and int(s["coins"]) > coins, "a customer bought the shirt")
	# grit and sleep
	s["players"][me]["grit"] = Data.MAX_GRIT
	game.gs.burn(me, 80)
	check(game.gs.grit(me) == 20, "work burns grit")
	game.go_to_sleep()
	check(game.gs.grit(me) == Data.MAX_GRIT and game.menu.last_title.begins_with("Morning"), "sleeping ends the day and refills the lantern")
	# co-op rules, without a network: add a partner with another trade
	var other: String = "cook" if trade != "cook" else "smith"
	game.player_joined("Partner", other)
	check(game.gs.player_trades().size() == 2, "a co-op partner joins with their own trade")
	check(game.tent_village(), "two villagers out of work move to the tents")
	game.actions.perform("Partner", "buy", {"npc": "saffi", "item": "coal", "n": 1})
	check(game.gs.count("coal") >= 1, "a partner's purchase lands in the shared pack")
	game.screens.close()
	game.leave_session("")
	await process_frame

func slot_of(id: String) -> int:
	var inv: Array = game.gs.s["inv"]
	for i in inv.size():
		if inv[i] != null and inv[i]["id"] == id:
			return i
	return 0
