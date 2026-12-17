extends SceneTree
## ---------------------------------------------------------------------------
## Two-player network test on one computer. Run the host, then the partner:
##
##   godot --headless --path . --script res://tools/net_test.gd -- host
##   godot --headless --path . --script res://tools/net_test.gd -- partner
##
## The partner joins over 127.0.0.1, does a few things, and both print what
## they saw. The partner exits with code 1 if a check failed.
## ---------------------------------------------------------------------------

var game
var fails := 0

func check(ok: bool, what: String) -> void:
	print(("PASS  " if ok else "FAIL  ") + what)
	if not ok:
		fails += 1

func wait(seconds: float) -> void:
	await create_timer(seconds).timeout

func _initialize() -> void:
	var role: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "host"
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	if role == "host":
		game.profile_name = "Host"
		game.new_game("tailor")
		game.screens.close()
		game.open_coop()
		game.screens.close()
		await wait(8.0)   # the partner joins and goes to bed first
		check(game.remotes.has("Wren"), "host sees the partner walking around")
		game.go_to_sleep()
		await wait(2.5)
		var s: Dictionary = game.gs.s
		print("HOST players=%s sleeping=%s day=%d coal=%d" % [s["players"].keys(), s["sleeping"], s["day"], game.gs.count("coal")])
		check(s["players"].has("Wren"), "host sees the partner in the save")
		check(int(s["day"]) == 2, "the day ended once both slept")
		await wait(4.0)   # stay up until the partner has checked its morning
		quit(1 if fails > 0 else 0)
	else:
		await wait(1.0)
		game.join("Wren", "127.0.0.1", "cook")
		await wait(1.5)
		check(game.me == "Wren" and not game.in_title, "partner joined the host's store")
		check(game.gs.trade_of("Wren") == "cook", "partner is the store's cook")
		check(game.gs.owns("cook") and game.gs.owns("tailor"), "the business owns both partners' properties")
		check(game.gs.villager_status("hob") == "moved", "Hob has moved out of the Lantern")
		game.screens.close()
		game.do("buy", {"npc": "saffi", "item": "coal", "n": 2})
		await wait(0.8)
		check(game.gs.count("coal") == 2, "partner's purchase reached the shared pack")
		game.go_to_sleep()
		await wait(0.5)
		check(game.menu.last_title == "Sleeping", "partner waits in bed for the host")
		await wait(3.0)
		check(int(game.gs.s["day"]) == 2 and game.menu.last_title.begins_with("Morning"), "morning arrived for the partner")
		quit(1 if fails > 0 else 0)
