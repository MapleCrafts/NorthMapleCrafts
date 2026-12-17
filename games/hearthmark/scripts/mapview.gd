extends "res://scripts/hud.gd"
## ---------------------------------------------------------------------------
## The map screen (M, or click the right stick on a pad): the whole valley on
## one page, drawn from the world's own tiles, with every building, the
## districts, the closed roads out, and you (and your co-op partners).
## Hover a building with the mouse to see its name. M, Esc or B closes it.
##
## main.gd opens it and sends it input while it's open (see handle()).
## ---------------------------------------------------------------------------

const WorldScript = preload("res://scripts/world.gd")
const Town = preload("res://scripts/town.gd")

var tex: ImageTexture = null   # the valley, one pixel per tile (made once)
var hover := ""                 # the building under the mouse
var t := 0.0

const COLORS := {
	WorldScript.G.GRASS: Color("6f9a4c"), WorldScript.G.YARD: Color("82ad58"), WorldScript.G.PEN: Color("8fae5e"),
	WorldScript.G.PATH: Color("c8a46e"), WorldScript.G.COBBLE: Color("b0a898"), WorldScript.G.WATER: Color("4f86b8"),
	WorldScript.G.BRIDGE: Color("8a5a34"), WorldScript.G.FIELD: Color("8a6038"), WorldScript.G.QUARRY: Color("a89c8a"),
	WorldScript.G.CLIFF: Color("5a4c44"),
}
## District names and where to write them (tile coordinates of the label's centre).
const LABELS := [["Crossing Square", Vector2(85, 49)], ["Hollyhock Lane", Vector2(86, 37.5)], ["Chapel Meadow", Vector2(112, 9)],
	["Mill Green", Vector2(88, 76)], ["Main Street", Vector2(124, 56)], ["Smithy Row", Vector2(162, 44)], ["The Old Quarry", Vector2(163, 77)],
	["East Road", Vector2(186, 59)], ["Whitlock Uplands", Vector2(40, 19)], ["Ostby Fields", Vector2(34, 79)],
	["Riverside", Vector2(60, 86)], ["The Eastwood", Vector2(104, 122)], ["Mill River", Vector2(132, 82)]]
const EXITS := [["Frostcap", Vector2(67, 1)], ["Greywood", Vector2(1, 82)], ["Saltmere Coast", Vector2(118, 138)], ["Rail halt & airfield", Vector2(199, 55)]]

func open() -> void:
	visible = true
	game.hud.visible = false   # the clock, steps and hotbar would sit on the map
	if tex == null:
		tex = ImageTexture.create_from_image(make_image())

func close() -> void:
	visible = false
	game.hud.visible = true

## One pixel per tile, with trees and fences dotted in.
func make_image() -> Image:
	var w = game.world
	var img := Image.create(w.OUT_W, w.H, false, Image.FORMAT_RGBA8)
	for y in w.H:
		for x in w.OUT_W:
			var g: int = w.get_g(Vector2i(x, y))
			var c: Color = COLORS.get(g, Color("6f9a4c"))
			if g == WorldScript.G.CLIFF and (x + y) % 3 == 0:
				c = c.darkened(0.15)
			img.set_pixel(x, y, c)
	for tr in w.trees:
		if tr.x < w.OUT_W:
			img.set_pixel(tr.x, tr.y, Color("3f6a34"))
	for f in w.fences:
		img.set_pixel(f.x, f.y, Color("6a4a2c"))
	return img

func handle(event: InputEvent) -> void:
	if event.is_action_pressed("map") or event.is_action_pressed("back") or event.is_action_pressed("pack"):
		close()
	elif event is InputEventMouseMotion:
		queue_redraw()

func _process(delta: float) -> void:
	if visible:
		t += delta
		queue_redraw()

## Where the map sits on screen, and how big a tile is on it.
func frame() -> Array:
	var vs := get_viewport_rect().size
	var w = game.world
	var s: float = minf((vs.x - 120) / w.OUT_W, (vs.y - 150) / w.H)
	var size := Vector2(w.OUT_W, w.H) * s
	var o := Vector2((vs.x - size.x) / 2, (vs.y - size.y) / 2 + 22)
	return [o, s]

func _draw() -> void:
	if not visible or tex == null:
		return
	var vs := get_viewport_rect().size
	draw_rect(Rect2(Vector2.ZERO, vs), Color(0.05, 0.04, 0.03, 0.82))
	var f := frame()
	var o: Vector2 = f[0]
	var s: float = f[1]
	var w = game.world
	var r := Rect2(o, Vector2(w.OUT_W, w.H) * s)
	panel(r.grow(16), 14)
	draw_texture_rect(tex, r, false)
	btext(Vector2(o.x, o.y - 28), "Kettle Crossing and the valley", 20, GOLD)
	btext(Vector2(o.x + r.size.x - 260, o.y - 26), "M or Esc to close", 14, MUTED, 260, HORIZONTAL_ALIGNMENT_RIGHT)
	# buildings: little roofs, your own in gold
	var mouse := get_local_mouse_position()
	hover = ""
	for b in Town.BUILDINGS:
		var br: Rect2i = b["rect"]
		var rr := Rect2(o + Vector2(br.position) * s, Vector2(br.size) * s)
		var mine: bool = game.gs.owns(b["id"])
		draw_rect(rr.grow(1), Color(0.12, 0.08, 0.06))
		draw_rect(rr, GOLD if mine else b["roof"].lightened(0.15))
		draw_rect(Rect2(rr.position + Vector2(0, rr.size.y * 0.55), Vector2(rr.size.x, rr.size.y * 0.45)), (b["wall"] if not mine else Color(0.95, 0.8, 0.5)).darkened(0.05))
		if rr.grow(3).has_point(mouse):
			hover = b["name"] + ("  (yours)" if mine else "")
	# district names and the roads out
	for l in LABELS:
		var p: Vector2 = o + l[1] * s
		var tw := text_width(l[0], 13)
		text(p + Vector2(-tw / 2 + 1, 1), l[0], 13, Color(0, 0, 0, 0.6))
		text(p + Vector2(-tw / 2, 0), l[0], 13, CREAM)
	for e in EXITS:
		var p: Vector2 = o + e[1] * s
		var tw := text_width(e[0] + " (closed)", 12)
		p.x = clampf(p.x - tw / 2, r.position.x + 4, r.end.x - tw - 4)
		p.y = clampf(p.y + 4, r.position.y + 14, r.end.y - 6)
		text(p + Vector2(1, 1), e[0] + " (closed)", 12, Color(0, 0, 0, 0.6))
		text(p, e[0] + " (closed)", 12, Color(1, 0.8, 0.7))
	# villagers you've met (talk to someone once and they show up here)
	for id in game.npcs:
		if int(game.gs.s["friend"].get(id, 0)) <= 0 or not Data.NPCS.has(id):
			continue
		var n = game.npcs[id]
		var at := dot(o, s, n.position, Color(0.95, 0.75, 0.85), 3.0)
		if at.distance_to(mouse) < 8:
			var d: Dictionary = Data.NPCS[id]
			var sells: Array = d["sells"].map(func(pair): return Data.ITEMS[pair[0]]["name"].to_lower())
			hover = d["name"] + ((": sells " + ", ".join(sells.slice(0, 5))) if sells.size() > 0 else "")
	# partners, then you (a pulsing gold dot; inside, at the building's door)
	for pn in game.remotes:
		dot(o, s, game.remotes[pn].position, Color(0.55, 0.8, 1.0), 4.0)
	dot(o, s, game.player.position, GOLD, 5.0 + sin(t * 5.0) * 1.5)
	var where: String = game.area_name
	btext(Vector2(o.x, r.end.y + 22), "You are here: " + where, 16, CREAM)
	if hover != "":
		var tw := text_width(hover, 15) + 20
		var hp := mouse + Vector2(14, 10)
		pill(Rect2(hp, Vector2(tw, 26)))
		btext(hp + Vector2(10, 19), hover, 15, CREAM)

## A marker at world position `wp` (people inside a room show at its door).
func dot(o: Vector2, s: float, wp: Vector2, c: Color, rad: float) -> Vector2:
	var tile := Vector2i(floori(wp.x / 32), floori(wp.y / 32))
	var rm: String = game.world.room_at(tile)
	var p := Vector2(tile) + Vector2(0.5, 0.5)
	if rm != "":
		p = Vector2(game.world.rooms[rm]["door"]) + Vector2(0.5, 1.0)
	elif tile.x >= game.world.OUT_W:
		p = Vector2(166.5, 49)   # down the old well
	var at := o + p * s
	draw_circle(at, rad + 2, Color(0.1, 0.06, 0.04))
	draw_circle(at, rad, c)
	return at
