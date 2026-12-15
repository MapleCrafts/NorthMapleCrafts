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
			game.teleport(Vector2i(17, 44))
			game.player.facing = Vector2i(1, 0)
			game.selected = slot_of("hoe")
			game.use_tool(); game.tool_cooldown = 0
			check(s["tilled"].size() == 1, "hoe tills the yard")
			game.selected = slot_of("wheat_seeds")
			game.use_tool(); game.tool_cooldown = 0
			game.selected = slot_of("can")
			game.use_tool(); game.tool_cooldown = 0
			var k := GameState.key(Vector2i(18, 44))
			check(s["tilled"][k]["crop"] == "wheat" and s["tilled"][k]["w"], "seed planted and watered")
			for d in 4:
				s["tilled"][k]["w"] = true
				game.run_night(false)
			game.teleport(Vector2i(17, 44))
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
			check(game.gs.villager_status("ines") == "moved", "Ines has moved out in a tailor start")
			check(not game.gs.owns("smith") and game.gs.count("iron_bar") == 0, "the smithy isn't yours yet")
			game.do("craft", {"station": "forge", "recipe": "iron_bar"})
			check(s["stations"]["forge"]["job"] == "", "can't use Greta's forge before buying it")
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
	# buy-outs: needs coins and 3 hearts
	var target: String = "rancher" if trade != "rancher" else "farmer"
	var owner: String = Data.PROPERTIES[target]["owner"]
	s["coins"] = 5000
	game.do("buy_out", {"trade": target})
	check(not game.gs.owns(target), "no buy-out without friendship")
	s["friend"][owner] = 80
	game.do("buy_out", {"trade": target})
	check(game.gs.owns(target) and int(s["coins"]) < 5000, "bought out %s" % Data.PROPERTIES[target]["name"])
	check(game.gs.villager_status(owner) == "moved" and not game.tent_village(), "the owner moved house, nobody homeless yet")
	# co-op rules, without a network: add a partner with another trade
	var other: String = "cook" if trade != "cook" and target != "cook" else "smith"
	game.player_joined("Partner", other)
	check(game.gs.player_trades().size() == 2 and game.gs.owns(other), "a co-op partner joins and brings their property")
	check(game.tent_village() and game.gs.villager_status(owner) == "homeless", "with 3 trades owned, bought-out villagers end up in the tents")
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
