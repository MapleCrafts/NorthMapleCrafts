extends SceneTree
## ---------------------------------------------------------------------------
## Screenshots for checking art. Needs a real window (not --headless):
##   xvfb-run -a godot --path . --rendering-driver opengl3 --script res://tools/shots.gd -- /tmp/shots
## Saves a few PNGs of fixed places around town into the folder given.
## ---------------------------------------------------------------------------

const SPOTS := [
	["farm", "farmer", Vector2i(26, 72)],
	["green", "tailor", Vector2i(88, 66)],
	["square", "tailor", Vector2i(85, 56)],
	["lantern", "cook", Vector2i(61, 49)],
	["tailoring", "tailor", Vector2i(111, 53)],
	["smithy", "smith", Vector2i(153, 49)],
	["barn", "rancher", Vector2i(33, 46)],
	["ostby", "farmer", Vector2i(20, 71)],
	["cottages", "tailor", Vector2i(74, 35)],
	["school", "tailor", Vector2i(85, 23)],
	["apothecary", "tailor", Vector2i(80, 47)],
	["quarry", "smith", Vector2i(162, 64)],
	["pasture", "rancher", Vector2i(47, 37)],
	["boarding", "tailor", Vector2i(102, 70)],
	["river", "tailor", Vector2i(80, 87)],
	["bridge", "smith", Vector2i(143, 51)],
	["pond", "tailor", Vector2i(88, 68)],
]

func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "/tmp/shots"
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	for i in 5:
		await process_frame
	var only: Array = OS.get_cmdline_user_args().slice(1)
	if only.has("title"):   # the title screen, as the game opens
		for i in 40:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/title.png" % out)
		print("saved title")
	for s in SPOTS:
		if only.size() > 0 and not only.has(s[0]):
			continue
		game.new_game(s[1])
		game.screens.close()
		game.teleport(s[2])
		if only.has("noon"):   # shoot at midday light
			game.gs.s["minutes"] = 12 * 60
		game.player.facing = Vector2i(0, 1)
		for i in 40:
			await process_frame
		var img := root.get_viewport().get_texture().get_image()
		img.save_png("%s/%s.png" % [out, s[0]])
		print("saved ", s[0])
	# "talk:<villager>" args shoot a conversation box with that villager
	for a in only:
		if String(a).begins_with("talk:"):
			var who := String(a).substr(5)
			game.new_game("tailor")
			game.screens.close()
			game.teleport(Vector2i(85, 56))
			game.screens.talk(who)
			for i in 30:
				await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/talk_%s.png" % [out, who])
			print("saved talk ", who)
	# "grit:<n>" args shoot the square with the player's grit set to n
	for a in only:
		if String(a).begins_with("grit:"):
			var n := int(String(a).substr(5))
			game.new_game("tailor")
			game.screens.close()
			game.teleport(Vector2i(85, 56))
			game.gs.s["players"][game.me]["grit"] = n
			for i in 30:
				await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/grit_%d.png" % [out, n])
			print("saved grit ", n)
	# "room:<id>" args shoot the inside of that building
	for a in only:
		if String(a).begins_with("room:"):
			var rid := String(a).substr(5)
			game.new_game("tailor")
			game.screens.close()
			game.gs.s["minutes"] = 1080 if only.has("evening") else 600
			game.enter_room(rid)
			if only.has("stock"):
				var goods := ["shirt", "bread", "cheese", "tomato", "iron_bar", "pumpkin"]
				for i in 6:
					game.gs.s["shelves"][i] = {"id": goods[i], "n": 3, "tier": 1}
			if only.has("whole"):
				# stand mid-room so the camera shows the back wall too
				var rr: Rect2i = game.world.rooms[rid]["rect"]
				game.teleport(rr.position + Vector2i(rr.size.x / 2, 2))
			for i in 40:
				await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/room_%s.png" % [out, rid])
			print("saved room ", rid)
	# "delve:<n>" shoots street n of the Old Town (from the ladder, then mid-street)
	for a in only:
		if String(a).begins_with("delve:"):
			var n := int(String(a).substr(6))
			game.new_game("smith")
			game.screens.close()
			game.enter_delve(n)
			for i in 30:
				await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/delve_%d_a.png" % [out, n])
			game.teleport(game.delve.ladder_down + Vector2i(-3, 0))
			for i in 30:
				await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/delve_%d_b.png" % [out, n])
			print("saved delve ", n)
	# "cliff" finds a spot below the valley's northern ridge and shoots it
	if only.has("cliff"):
		game.new_game("tailor")
		game.screens.close()
		game.gs.s["minutes"] = 12 * 60
		var w = game.world
		for y in range(4, 40):
			var t := Vector2i(120, y)
			if w.get_g(t) == w.G.GRASS and w.get_g(t + Vector2i(0, -2)) == w.G.CLIFF:
				game.teleport(t + Vector2i(0, 2))
				break
		for i in 30:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/cliff.png" % out)
		print("saved cliff")
	# "map" shoots the map screen
	if only.has("map"):
		game.new_game("tailor")
		game.screens.close()
		game.teleport(Vector2i(85, 56))
		game.mapview.open()
		for i in 30:
			await process_frame
		root.get_viewport().get_texture().get_image().save_png("%s/map.png" % out)
		print("saved map")
	# "pack" / "skills" shoot the two pages of the pack screen (some xp so the bars show)
	for pg in ["pack", "skills"]:
		if only.has(pg):
			game.new_game("farmer")
			game.screens.close()
			game.teleport(Vector2i(85, 56))
			var xp := {"fieldwork": 130, "orchard": 45, "milling": 20, "husbandry": 60, "dairy": 110, "kitchen": 50, "mining": 15}
			for sk in xp:
				game.gs.gain_skill(sk, xp[sk])
			game.gs.add_item("wheat", 14)
			game.gs.add_item("bread", 3)
			game.pack.open(1 if pg == "skills" else 0)
			game.pack.use_cursor = true   # point at the bread, so the info strip shows
			game.pack.cursor = game.gs.s["inv"].find(game.gs.s["inv"].filter(func(x): return x != null and x["id"] == "bread")[0])
			for i in 30:
				await process_frame
			root.get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, pg])
			game.pack.close()
			print("saved " + pg)
	if only.size() > 0:
		quit(0)
		return
	# a conversation box, to check the menu art and font
	game.new_game("tailor")
	game.screens.close()
	game.teleport(Vector2i(85, 56))
	game.screens.talk("ines")
	for i in 30:
		await process_frame
	root.get_viewport().get_texture().get_image().save_png("%s/talk.png" % out)
	# the title screen
	game.screens.close()
	game.in_title = true
	game.screens.title()
	for i in 30:
		await process_frame
	root.get_viewport().get_texture().get_image().save_png("%s/title.png" % out)
	quit(0)
