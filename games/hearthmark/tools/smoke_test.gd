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
	game.instant_tools = true
	await process_frame
	for trade in Data.TRADES:
		await play(trade)
	await homes_and_friends()
	await delves()
	pack_screen()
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
			game.teleport(Vector2i(28, 66))
			game.player.facing = Vector2i(1, 0)
			game.selected = slot_of("hoe")
			game.use_tool(); game.tool_cooldown = 0
			check(s["tilled"].size() == 1, "hoe tills the yard")
			game.selected = slot_of("wheat_seeds")
			game.use_tool(); game.tool_cooldown = 0
			game.selected = slot_of("can")
			game.use_tool(); game.tool_cooldown = 0
			var k := GameState.key(Vector2i(29, 66))
			check(s["tilled"][k]["crop"] == "wheat" and s["tilled"][k]["w"], "seed planted and watered")
			for d in 4:
				s["tilled"][k]["w"] = true
				game.run_night(false)
			game.teleport(Vector2i(28, 66))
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
			game.teleport(Vector2i(162, 64))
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
			check(game.gs.count("iron_ore") == ore and s["rock_hits"].size() == 1, "one swing only cracks an ore rock")
			for i in 8:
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

## Build 4 systems: homes, placed stations, tier-2 goods, gifts, seasons, festivals.
func homes_and_friends() -> void:
	print("--- homes, stations, friends, seasons")
	game.new_game("cook")
	game.screens.close()
	var s: Dictionary = game.gs.s
	s["coins"] = 5000
	game.do("buy", {"npc": "otto", "item": "churn", "n": 1})
	check(game.gs.count("churn") == 0, "the churn kit stays locked until Dairy level 2")
	game.gs.gain_skill("dairy", 100)
	check(game.gs.skill_level("dairy") == 2, "Dairy reached level 2")
	game.do("buy", {"npc": "otto", "item": "churn", "n": 1})
	check(game.gs.count("churn") == 1, "bought a butter churn kit from Otto")
	game.go_home("cook")
	var lo: Vector2i = game.world.rooms["cook"]["rect"].position
	game.teleport(lo + Vector2i(10, 8))
	game.player.facing = Vector2i(0, -1)
	game.selected = slot_of("churn")
	game.use_tool(); game.tool_cooldown = 0
	check(game.gs.placed_at("cook", lo + Vector2i(10, 7)) == "churn", "placed the churn in the Lantern home")
	var key := "cook|" + GameState.key(lo + Vector2i(10, 7))
	check(s["stations"].has(key), "the churn works as a station")
	game.do("craft", {"station": key, "recipe": "butter"})
	for i in 200:
		game.gs.tick_stations()
	game.do("collect", {"station": key})
	check(game.gs.count("butter") == 1, "churned butter (a tier-2 good)")
	game.teleport(Vector2i(16, 72))
	game.player.facing = Vector2i(1, 0)
	game.gs.add_item("chair", 1)
	game.selected = slot_of("chair")
	game.use_tool(); game.tool_cooldown = 0
	check(game.gs.placed_at("out", Vector2i(17, 72)) == "", "can't place on the Ostby yard without owning it")
	# gifts and birthdays
	game.gs.add_item("pumpkin", 1)
	var before: int = s["friend"]["maren"]
	game.do("gift", {"npc": "maren", "slot": slot_of("pumpkin")})
	check(int(s["friend"]["maren"]) == before + 80, "Maren loves pumpkins")
	game.gs.add_item("bread", 1)
	game.do("gift", {"npc": "maren", "slot": slot_of("bread")})
	check(int(s["friend"]["maren"]) == before + 80, "only one gift a day")
	# seasons
	s["tilled"]["26,66"] = {"w": true, "crop": "cotton", "age": 1}
	s["day"] = Data.SEASON_DAYS
	s["season"] = 1
	game.run_night(false)
	check(int(s["season"]) == 2 and s["tilled"]["26,66"]["crop"] == "", "summer cotton withers when autumn starts")
	s["day"] = Data.FESTIVAL_DAY - 1
	game.run_night(false)
	check(not game.gs.festival_today().is_empty() and game.npcs["hob"].position.distance_to(Vector2(85, 52) * 32) < 200, "the Harvest Supper gathers villagers in the square")
	game.screens.close()
	game.leave_session("")
	await process_frame

func delves() -> void:
	print("--- the Old Town delves")
	game.new_game("smith")
	game.screens.close()
	await process_frame
	var s: Dictionary = game.gs.s
	game.teleport(Vector2i(166, 49))
	game.player.facing = Vector2i(0, -1)
	check(game.focus().get("data", {}).get("type", "") == "old_well", "the old well is in the square")
	game.act()
	check(game.menu.is_open() and game.menu.last_title == "The old well", "the well opens a screen")
	game.do("find_sword")
	game.screens.close()
	check(game.gs.count("sword") == 1 and int(s["tools"]["sword"]) == 1, "found great-aunt's sword")
	game.enter_delve(1)
	await process_frame
	check(game.in_delve() and game.area_name.begins_with("Old Town"), "climbed down to street 1")
	check(game.delve.reachable(game.delve.ladder_up).has(game.delve.ladder_down), "the far end can be reached")
	check(int(s["delve_best"]) == 1, "furthest street is saved")
	# fight: put a monster right in front and swing until it drops
	for m in game.delve.monsters:
		m.queue_free()
	game.delve.monsters.clear()
	var t: Vector2i = game.player_tile() + Vector2i(1, 0)
	game.delve.walls.erase(t)
	game.delve.spawn_monster(t, "moth")
	game.player.facing = Vector2i(1, 0)
	game.selected = slot_of("sword")
	var dust_before: int = game.gs.count("hollow_dust") + game.gs.count("old_coin")
	for i in 6:
		game.tool_cooldown = 0
		game.delve.monsters.map(func(m): m.position = game.player.position + Vector2(26, 0))
		game.use_tool()
	check(game.delve.monsters.is_empty(), "the sword beats a rust-moth")
	check(game.gs.count("hollow_dust") + game.gs.count("old_coin") > dust_before, "the moth dropped loot")
	# mining
	var rt: Vector2i = game.player_tile() + Vector2i(1, 0)
	game.delve.rocks[rt] = "ore"
	game.selected = slot_of("pickaxe")
	var ore: int = game.gs.count("iron_ore")
	for i in 8:
		game.tool_cooldown = 0
		game.use_tool()
	check(game.gs.count("iron_ore") > ore, "mined ore below")
	game.delve.rocks[rt] = "coldstar"
	game.tool_cooldown = 0
	game.use_tool()
	check(game.delve.rocks.has(rt) and int(game.delve.rock_hits[rt]) <= 2, "a Coldstar rock barely chips")
	for i in 30:
		game.tool_cooldown = 0
		game.use_tool()
	check(game.gs.count("coldstar_shard") == 1, "a Coldstar Shard breaks free in the end")
	# wedge and flare (made at the forge, used instead of bombs)
	game.gs.add_item("wedge", 1)
	game.gs.add_item("flare", 1)
	var line_start: Vector2i = game.player_tile() + Vector2i(1, 0)
	for i in 3:
		game.delve.walls.erase(line_start + Vector2i(i, 0))
		game.delve.rocks[line_start + Vector2i(i, 0)] = "stone"
	game.selected = slot_of("wedge")
	game.tool_cooldown = 0
	game.use_tool()
	check(not game.delve.rocks.has(line_start + Vector2i(2, 0)) and game.gs.count("wedge") == 0, "a splitting wedge cracks a line of rubble")
	var hid: Vector2i = game.player_tile() + Vector2i(0, 1)
	game.delve.walls.erase(hid)
	game.delve.rocks[hid] = "stone"
	game.delve.hidden_ore[hid] = true
	game.selected = slot_of("flare")
	game.tool_cooldown = 0
	game.use_tool()
	check(game.delve.rocks.get(hid, "") == "ore" and game.gs.count("flare") == 0, "a flare shows ore hidden in rubble")
	# lantern shortcut
	game.gs.add_item("coal", 2)
	game.delve.floor_n = 1
	game.do("light_lantern", {"street": 3})
	check(s["lanterns"].has(3), "relit a street lantern with coal")
	# deeper: street 2 ends in a caved-in stair that needs leather (rancher)
	game.delve_act("down")
	check(game.delve.floor_n == 2 and int(s["delve_best"]) == 2, "walked on to street 2")
	check(game.delve.far_end() == "gate", "street 2 ends in a blocked stair")
	game.delve_act("down")
	check(game.menu.is_open() and game.delve.floor_n == 2, "the blocked stair needs goods")
	game.screens.close()
	game.gs.add_item("leather", 4)
	game.do("open_gate", {"street": 2})
	check(s["gates"].has(2) and game.delve.far_end() == "", "leather straps open the way")
	game.delve_act("down")
	check(game.delve.floor_n == 3, "walked on to street 3")
	# knocked out
	var coins: int = s["coins"]
	game.delve.hurt_player(999, Vector2.ZERO)
	await process_frame
	check(not game.in_delve() and game.in_shop(), "knocked out: wake up at home")
	check(int(s["coins"]) <= coins, "lost a few coins")
	game.screens.close()
	game.enter_delve(1)
	game.delve_act("up")
	check(not game.in_delve() and game.player_tile() == Vector2i(166, 49), "climbed back out by the well")
	# first steps (a new store shows them; the smoke test has done several by now)
	game.gs.add_item("coal", 2)
	game.do("stock", {"shelf": 5, "item": "coal"})
	check(s["goals"].has("stock") and not s["goals"].has("all"), "first steps tick off as you play")
	# help wanted on the market board
	check(s["requests"].size() >= 1, "villagers post requests on the market board")
	var r: Dictionary = s["requests"][0]
	var before: int = s["coins"]
	var fr: int = s["friend"][r["npc"]]
	game.gs.add_item(r["item"], int(r["n"]))
	game.do("deliver", {"npc": r["npc"]})
	check(int(s["coins"]) == before + int(r["reward"]) and int(s["friend"][r["npc"]]) > fr, "delivering a request pays coins and friendship")
	check(game.gs.request_for(r["npc"]) < 0, "the request is crossed off")
	for d in 4:
		game.gs.new_requests()
	check(s["requests"].size() <= 4, "no more than 4 requests at once")
	# courting and marriage
	s["gifted"] = {}
	s["friend"]["hob"] = 210
	game.gs.add_item("ribbon", 1)
	game.do("gift", {"npc": "hob", "slot": slot_of("ribbon")})
	check(s["courting"] == "", "friends-only villagers (Hob) can't be courted")
	if game.gs.count("ribbon") > 0:
		game.gs.remove_item("ribbon", game.gs.count("ribbon"))
	s["gifted"] = {}
	s["friend"]["greta"] = 150
	game.gs.add_item("ribbon", 1)
	game.do("gift", {"npc": "greta", "slot": slot_of("ribbon")})
	check(s["courting"] == "" and game.gs.count("ribbon") == 1, "a ribbon below 8 hearts is politely refused")
	s["friend"]["greta"] = 210
	game.do("gift", {"npc": "greta", "slot": slot_of("ribbon")})
	check(s["courting"] == "greta" and game.gs.count("ribbon") == 0, "a ribbon at 8 hearts starts courting")
	s["gifted"] = {}
	s["friend"]["greta"] = 250
	game.gs.add_item("pact_ring", 1)
	game.do("gift", {"npc": "greta", "slot": slot_of("pact_ring")})
	check(s["spouse"] == "greta" and s["courting"] == "", "a pact ring at 10 hearts: married")
	var lines: Array = game.actions.end_day(false)
	check(" ".join(lines).contains("Pact Stone"), "the wedding is in the morning summary")
	s["minutes"] = 1200
	game.refresh_people()
	game.npc_layout = "?"
	game.refresh_people()
	var sp_room: String = game.world.room_at(game.Routines.tile_of(game.npcs["greta"].position))
	check(sp_room == game.gs.trade_of(game.me), "your spouse is home in the evening")
	s["minutes"] = 700
	game.refresh_people()
	check(game.npc_tiles.get(Data.SPOUSE_SPOT, "") == "", "and at work during store hours")
	# storage chest
	var ct := Vector2i(14, 73)
	game.gs.place("out", ct, "chest")
	var ck: String = "out|" + game.gs.key(ct)
	game.gs.add_item("potato", 7)
	game.do("chest_put", {"chest": ck, "item": "potato"})
	check(game.gs.count("potato") == 0 and s["chests"][ck][0]["n"] == 7, "put potatoes in a chest")
	game.do("pickup", {"home": "out", "tile": ct})
	check(game.gs.placed_at("out", ct) == "chest", "a full chest can't be picked up")
	game.do("chest_take", {"chest": ck, "index": 0})
	check(game.gs.count("potato") == 7 and s["chests"][ck].is_empty(), "took them back out")
	game.do("pickup", {"home": "out", "tile": ct})
	check(game.gs.placed_at("out", ct) == "" and game.gs.count("chest") == 1, "an empty chest picks up")

## The pack screen: move, split, merge, swap, bin and sort (Dec 17).
func pack_screen() -> void:
	game.new_game("tailor")
	game.screens.close()
	var inv: Array = game.gs.s["inv"]
	check(inv.size() == Data.INV_SIZE, "the pack has 36 slots")
	game.gs.add_item("potato", 10)
	var a := slot_of("potato")
	game.do("inv_move", {"a": a, "b": 20, "n": 10})
	check(inv[a] == null and inv[20]["id"] == "potato", "moved a stack into the pack")
	game.do("inv_move", {"a": 20, "b": 21, "n": 4})
	check(int(inv[20]["n"]) == 6 and int(inv[21]["n"]) == 4, "split a stack")
	game.do("inv_move", {"a": 21, "b": 20, "n": 4})
	check(int(inv[20]["n"]) == 10 and inv[21] == null, "merged it back")
	game.gs.add_item("hoe", 1)
	var tool_slot := -1
	for i in Data.HOTBAR:
		if inv[i] != null and Data.ITEMS[inv[i]["id"]]["kind"] == "tool":
			tool_slot = i
			break
	game.do("inv_move", {"a": 20, "b": tool_slot, "n": 10})
	check(inv[tool_slot]["id"] == "potato" and inv[20] != null and Data.ITEMS[inv[20]["id"]]["kind"] == "tool", "swapped with a tool")
	game.do("inv_trash", {"a": 20, "n": 1})
	check(inv[20] != null, "tools can't be binned")
	game.do("inv_trash", {"a": tool_slot, "n": 3})
	check(int(inv[tool_slot]["n"]) == 7, "binned 3 potatoes")
	game.gs.add_item("cotton", 2)
	game.do("inv_move", {"a": slot_of("cotton"), "b": 35, "n": 0})
	game.do("inv_sort")
	check(inv[35] == null and inv[Data.HOTBAR] != null, "sorting packs the rows to the front")
	game.pack.open()
	check(game.ui_busy(), "the pack pauses play")
	game.pack.close()

func slot_of(id: String) -> int:
	var inv: Array = game.gs.s["inv"]
	for i in inv.size():
		if inv[i] != null and inv[i]["id"] == id:
			return i
	return 0
