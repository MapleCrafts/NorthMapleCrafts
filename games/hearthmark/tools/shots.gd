extends SceneTree
## ---------------------------------------------------------------------------
## Screenshots for checking art. Needs a real window (not --headless):
##   xvfb-run -a godot --path . --rendering-driver opengl3 --script res://tools/shots.gd -- /tmp/shots
## Saves a few PNGs of fixed places around town into the folder given.
## ---------------------------------------------------------------------------

const SPOTS := [
	["square", "tailor", Vector2i(85, 56)],
	["farm", "farmer", Vector2i(26, 72)],
	["ranch", "rancher", Vector2i(46, 40)],
	["smithy", "smith", Vector2i(153, 49)],
	["lantern", "cook", Vector2i(61, 49)],
	["shop", "tailor", Vector2i(211, 15)],
	["ostby", "farmer", Vector2i(17, 73)],
	["tailoring", "tailor", Vector2i(111, 53)],
	["school", "tailor", Vector2i(83, 31)],
	["reeves", "tailor", Vector2i(103, 31)],
	["barn", "rancher", Vector2i(35, 42)],
	["green", "tailor", Vector2i(88, 66)],
	["mill", "tailor", Vector2i(105, 84)],
	["bridge", "tailor", Vector2i(143, 56)],
	["ridge", "rancher", Vector2i(60, 26)],
]

func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "/tmp/shots"
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	for i in 5:
		await process_frame
	var only: Array = OS.get_cmdline_user_args().slice(1)
	for s in SPOTS:
		if only.size() > 0 and not only.has(s[0]):
			continue
		game.new_game(s[1])
		game.screens.close()
		game.teleport(s[2])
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
