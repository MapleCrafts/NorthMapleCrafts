extends SceneTree
## ---------------------------------------------------------------------------
## Screenshots for checking art. Needs a real window (not --headless):
##   xvfb-run -a godot --path . --rendering-driver opengl3 --script res://tools/shots.gd -- /tmp/shots
## Saves a few PNGs of fixed places around town into the folder given.
## ---------------------------------------------------------------------------

const SPOTS := [
	["square", "tailor", Vector2i(52, 40)],
	["farm", "farmer", Vector2i(10, 47)],
	["ranch", "rancher", Vector2i(16, 18)],
	["smithy", "smith", Vector2i(73, 30)],
	["lantern", "cook", Vector2i(69, 54)],
	["shop", "tailor", Vector2i(121, 15)],
]

func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "/tmp/shots"
	var game = load("res://main.tscn").instantiate()
	root.add_child(game)
	for i in 5:
		await process_frame
	for s in SPOTS:
		game.new_game(s[1])
		game.screens.close()
		game.teleport(s[2])
		game.player.facing = Vector2i(0, 1)
		for i in 40:
			await process_frame
		var img := root.get_viewport().get_texture().get_image()
		img.save_png("%s/%s.png" % [out, s[0]])
		print("saved ", s[0])
	# a conversation box, to check the menu art and font
	game.new_game("tailor")
	game.screens.close()
	game.teleport(Vector2i(52, 40))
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
