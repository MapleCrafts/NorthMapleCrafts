extends Node2D
## ---------------------------------------------------------------------------
## Lights: evening and night lighting. main.gd darkens the world with a
## CanvasModulate as the sun goes down; these lights push the dark back:
##   - street lamps and the windows by every door glow warm after dusk
##   - your grit lantern lights a circle around you (bigger when grit is high)
##   - in the Old Town your lantern is the main light, plus relit street lanterns
## Every light is a PointLight2D using one soft round texture made in code.
## ---------------------------------------------------------------------------

const T := 32

var game              # main.gd
var glow: Texture2D   # soft round light, shared by every light
var player_light: PointLight2D
var town_lights := [] # [PointLight2D, base energy]
var delve_light: PointLight2D

func _init() -> void:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.45, Color(1, 1, 1, 0.55))
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 256
	tex.height = 256
	glow = tex

func make_light(pos: Vector2, color: Color, radius_tiles: float, energy: float) -> PointLight2D:
	var l := PointLight2D.new()
	l.texture = glow
	l.color = color
	l.position = pos
	l.texture_scale = radius_tiles * T * 2.0 / 256.0
	l.energy = energy
	l.enabled = false
	add_child(l)
	return l

## Called once the map exists.
func setup(world) -> void:
	player_light = make_light(Vector2.ZERO, Color(1.0, 0.82, 0.55), 4.0, 0.9)
	delve_light = make_light(Vector2.ZERO, Color(1.0, 0.8, 0.5), 0.0, 1.0)
	for p in world.props:
		if p["type"] == "lamp":
			town_lights.append([make_light(Vector2(p["tile"]) * T + Vector2(16, 2), Color(1.0, 0.8, 0.45), 4.5, 1.1), 1.1])
	for b in world.buildings:
		var door: Vector2 = Vector2(b["door"]) * T + Vector2(16, 20)
		town_lights.append([make_light(door, Color(1.0, 0.72, 0.4), 2.6, 0.8), 0.8])

## `dark` is 0 in daylight and 1 at the dead of night.
func update(dark: float, where: String, grit: int, delta: float) -> void:
	var feet: Vector2 = game.player.position + Vector2(0, -14)
	var outdoors_night: bool = where == "out" and dark > 0.02
	for e in town_lights:
		e[0].enabled = outdoors_night
		e[0].energy = e[1] * dark * (0.92 + 0.08 * sin(game.anim * 6.0 + e[0].position.x))
	player_light.enabled = outdoors_night or where == "delve"
	var r := 2.6 + 2.4 * clampf(grit / 100.0, 0.0, 1.0)
	if where == "delve":
		r += 2.0
	player_light.position = feet
	player_light.texture_scale = r * T * 2.0 / 256.0
	player_light.energy = (0.9 if where == "delve" else 0.75 * dark) * (0.95 + 0.05 * sin(game.anim * 9.0))
	delve_light.enabled = false
