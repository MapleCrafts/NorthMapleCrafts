extends SceneTree
## Day-one sim: each trade crafts its starting stock, stocks shelves and sells until close (40x speed).
##   godot --headless --path . --script res://tools/day_sim.gd
const Data = preload("res://scripts/data.gd")
const ST := {"tailor": "bench", "cook": "stove", "smith": "forge", "rancher": "rack", "farmer": ""}
var game
func _initialize() -> void:
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	for trade in ["tailor", "cook", "smith", "rancher"]:
		game.new_game(trade)
		game.screens.close()
		var s: Dictionary = game.gs.s
		var pack := {}
		for it in s["inv"]:
			if it != null:
				pack[it["id"]] = it["n"]
		print(trade, " start pack ", pack, " coins ", s["coins"])
		var st: String = ST[trade]
		var made := {}
		Engine.time_scale = 40.0
		var sold_before: int = int(s["coins"])
		while int(s["minutes"]) < Data.SHOP_CLOSE:
			var sta: Dictionary = s["stations"][st]
			if sta["job"] == "":
				if sta["done"].size() > 0:
					game.do("collect", {"station": st})
				for r in Data.RECIPES:
					if r["station"] == st:
						var ok := true
						for m in r["needs"]:
							if game.gs.count(m) < int(r["needs"][m]): ok = false
						if ok:
							game.do("craft", {"station": st, "recipe": r["id"]})
							made[r["id"]] = int(made.get(r["id"], 0)) + 1
							break
			# stock everything made on shelves
			for r in Data.RECIPES:
				if r["station"] == st and game.gs.count(r["id"]) > 0:
					for i in s["shelves"].size():
						if s["shelves"][i]["id"] == "" or s["shelves"][i]["id"] == r["id"]:
							game.do("stock", {"shelf": i, "item": r["id"]})
							break
			await process_frame
		Engine.time_scale = 1.0
		var left := 0
		for sh in s["shelves"]:
			left += int(sh["n"])
		print("   made ", made, "; coins at close ", s["coins"], " (", int(s["coins"]) - sold_before, "); left on shelves ", left, "; goals ", s["goals"].keys())
	quit(0)
