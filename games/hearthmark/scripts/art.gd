extends RefCounted
## ---------------------------------------------------------------------------
## Art: every piece of placeholder art, drawn with code.
##
## ART FILES. Pixel art is made at 16 px per map tile and shown at 2x.
##   art/<name>.png           the game's art, made by tools/art/make_art.py
##   art/stand-in/<name>.png  old placeholders, used only if art/ lacks a file
## art/art_list.json lists every file name, its size and what it shows.
## If neither file exists, the code-drawn shapes below are used.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")

const OUTLINE := Color(0.13, 0.09, 0.08)
const SKIN := Color(0.96, 0.8, 0.64)

static var _tex_cache := {}

## Returns art/<name>.png (your art) or art/stand-in/<name>.png, or null.
static func tex(name: String) -> Texture2D:
	if name == "":
		return null
	if _tex_cache.has(name):
		return _tex_cache[name]
	var t: Texture2D = null
	for path in ["res://art/%s.png" % name, "res://art/stand-in/%s.png" % name]:
		if ResourceLoader.exists(path):
			t = load(path)
			break
	_tex_cache[name] = t
	return t

static var _boxes := {}

## A 9-slice box from art/ui_<name>.png (drawn 1:1; the art is saved at 2x).
## margin is in screen pixels. Returns null if the file isn't there.
static func ui_box(name: String, margin: int, content := -1) -> StyleBoxTexture:
	if _boxes.has(name):
		return _boxes[name]
	var t := tex("ui_" + name)
	var sb: StyleBoxTexture = null
	if t:
		sb = StyleBoxTexture.new()
		sb.texture = t
		sb.set_texture_margin_all(margin)
		sb.set_content_margin_all(content if content >= 0 else margin)
		sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
		sb.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	_boxes[name] = sb
	return sb

static func panel_box() -> StyleBoxTexture:
	return ui_box("panel", 12)

## Draws frame `i` of a horizontal strip of `frame_w`-wide frames at 2x,
## with its bottom-centre at `foot`. Use frame_w = 0 for a single image.
static func draw2x(ci: CanvasItem, t: Texture2D, foot: Vector2, frame_w: int = 0, i: int = 0, row_h: int = 0, row: int = 0, flip := false, tint := Color.WHITE) -> void:
	var fw: int = frame_w if frame_w > 0 else t.get_width()
	var fh: int = row_h if row_h > 0 else t.get_height()
	var src := Rect2((i % maxi(1, t.get_width() / fw)) * fw, row * fh, fw, fh)
	var dst := Rect2(foot.x - fw, foot.y - fh * 2, fw * 2, fh * 2)
	if flip:
		dst = Rect2(dst.position.x + dst.size.x, dst.position.y, -dst.size.x, dst.size.y)
	ci.draw_texture_rect_region(t, dst, src, tint)

## How many frames of width w a strip holds.
static func frames(t: Texture2D, w: int) -> int:
	return maxi(1, t.get_width() / w)

static func shadow(ci: CanvasItem, at: Vector2, w: float) -> void:
	ci.draw_set_transform(at, 0, Vector2(1, 0.38))
	ci.draw_circle(Vector2.ZERO, w, Color(0, 0, 0, 0.22))
	ci.draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)

# ------------------------------------------------------------------ people

## Draws a villager or the player with their feet at (0, 0).
## look: {body, hat, hair, sprite}. walk: animation phase in radians.
## pose: -1 normal, 6 "raise" (hands up), 7 "strike" (hands down in front) on 8-column sheets.
static func person(ci: CanvasItem, look: Dictionary, facing: Vector2i, walk: float, moving: bool, pose := -1) -> void:
	shadow(ci, Vector2(0, 0), 11)
	var t := tex(look.get("sprite", ""))
	if t:
		# sheet: 4 rows (down, left, right, up) of 20 x 36 frames, feet on
		# the third row from the bottom. Columns: 0-3 walk cycle, then (on
		# the new 6-column sheets) 4-5 a slow breathing idle.
		var fh := t.get_height() / 4
		var fw := int(round(fh * 20.0 / 36.0)) if fh >= 32 else t.get_width() / 4
		var cols := maxi(1, t.get_width() / fw)
		var row := 0
		if facing.x < 0: row = 1
		elif facing.x > 0: row = 2
		elif facing.y < 0: row = 3
		var col := 0
		if pose >= 0 and cols >= 8:
			col = pose
		elif moving:
			col = int(walk / 1.4) % 4
		elif cols >= 6:
			# everyone breathes at their own pace so a crowd doesn't pulse in sync
			var phase := float(hash(String(look.get("sprite", ""))) % 1000)
			col = 4 + int((Time.get_ticks_msec() + phase * 7.0) / 650.0) % 2
		draw2x(ci, t, Vector2(0, 3 if fh >= 32 else 1), fw, col, fh, row, false, look.get("tint", Color.WHITE))
		return
	var body: Color = look["body"]
	var hat: Color = look["hat"]
	var hair: Color = look["hair"]
	var pants := body.darkened(0.55)
	var swing := sin(walk) * 3.0 if moving else 0.0
	var bob := absf(sin(walk)) * -1.5 if moving else 0.0
	# legs and boots
	ci.draw_rect(Rect2(-6, -12 + bob, 5, 10 + swing * 0.5), pants)
	ci.draw_rect(Rect2(1, -12 + bob, 5, 10 - swing * 0.5), pants)
	ci.draw_rect(Rect2(-7, -3 + swing * 0.5, 6, 3), OUTLINE)
	ci.draw_rect(Rect2(1, -3 - swing * 0.5, 6, 3), OUTLINE)
	# torso with outline and belt
	ci.draw_rect(Rect2(-9, -27 + bob, 18, 17), OUTLINE)
	ci.draw_rect(Rect2(-8, -26 + bob, 16, 15), body)
	ci.draw_rect(Rect2(-8, -26 + bob, 16, 3), body.lightened(0.18))
	ci.draw_rect(Rect2(-8, -14 + bob, 16, 2), Color(0.3, 0.2, 0.12))
	# arms
	if facing.x == 0:
		ci.draw_rect(Rect2(-12, -25 + bob - swing, 4, 12), body.darkened(0.15))
		ci.draw_rect(Rect2(8, -25 + bob + swing, 4, 12), body.darkened(0.15))
		ci.draw_rect(Rect2(-12, -14 + bob - swing, 4, 3), SKIN)
		ci.draw_rect(Rect2(8, -14 + bob + swing, 4, 3), SKIN)
	else:
		ci.draw_rect(Rect2(-2 + swing, -25 + bob, 4, 12), body.darkened(0.2))
		ci.draw_rect(Rect2(-2 + swing, -14 + bob, 4, 3), SKIN)
	# head
	var hy := -35 + bob
	ci.draw_circle(Vector2(0, hy), 9, OUTLINE)
	ci.draw_circle(Vector2(0, hy), 8, SKIN)
	if facing.y < 0:
		ci.draw_circle(Vector2(0, hy), 8, hair)
	else:
		ci.draw_rect(Rect2(-8, hy - 7, 16, 4), hair)
		if facing.x != 0:
			ci.draw_rect(Rect2(-8 * facing.x - (0 if facing.x > 0 else 0), hy - 6, 4, 9), hair)
		var ex := facing.x * 3
		ci.draw_rect(Rect2(-4 + ex, hy - 1, 2, 3), OUTLINE)
		ci.draw_rect(Rect2(2 + ex, hy - 1, 2, 3), OUTLINE)
		ci.draw_rect(Rect2(-5 + ex, hy + 3, 2, 1), Color(0.95, 0.6, 0.55, 0.6))
		ci.draw_rect(Rect2(3 + ex, hy + 3, 2, 1), Color(0.95, 0.6, 0.55, 0.6))
	# hat
	ci.draw_rect(Rect2(-12, hy - 8, 24, 4), OUTLINE)
	ci.draw_rect(Rect2(-11, hy - 8, 22, 3), hat)
	ci.draw_rect(Rect2(-7, hy - 15, 14, 8), OUTLINE)
	ci.draw_rect(Rect2(-6, hy - 14, 12, 7), hat)
	ci.draw_rect(Rect2(-6, hy - 9, 12, 2), hat.darkened(0.35))

static func name_tag(ci: CanvasItem, text: String, y: float) -> void:
	var f := ThemeDB.fallback_font
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
	ci.draw_rect(Rect2(-w / 2 - 4, y - 11, w + 8, 15), Color(0, 0, 0, 0.45))
	ci.draw_string(f, Vector2(-w / 2, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color.WHITE)

# ------------------------------------------------------------------ animals

## How far above its feet an animal's name tag should sit.
static func animal_top(kind: String) -> float:
	var t := tex(kind)
	return -(t.get_height() * 2.0 + 4.0) if t and t.get_width() > 48 else -38.0

static func animal(ci: CanvasItem, kind: String, left: bool, walk: float) -> void:
	shadow(ci, Vector2(0, 0), 16)
	var t := tex(kind)
	if t:
		if t.get_width() > 48:
			# 6-frame sheet (tools/art/animals2.py): 0-3 walking, 4-5 grazing
			var fw := t.get_width() / 6
			var f := 0
			var moving := fmod(walk, 1000.0) != fmod(ci.get_meta("last_walk", -1.0), 1000.0)
			ci.set_meta("last_walk", walk)
			if moving and walk > 0:
				f = int(walk / 1.5) % 4
			else:
				# standing: graze now and then, chewing between two frames
				var ms := Time.get_ticks_msec() + int(ci.get_instance_id() % 5000)
				if ms % 7000 < 3200:
					f = 4 + (ms / 350) % 2
			draw2x(ci, t, Vector2(0, 1), fw, f, 0, 0, left)
			return
		draw2x(ci, t, Vector2(0, 1), 24, int(walk / 1.5) % 2 if walk > 0 else 0, 0, 0, left)
		return
	var d := -1.0 if left else 1.0
	var leg := sin(walk) * 2.0
	if kind == "cow":
		for lx in [-11.0, -5.0, 6.0, 12.0]:
			ci.draw_rect(Rect2(lx - 2, -9 + (leg if lx < 0 else -leg), 4, 9), Color(0.3, 0.25, 0.2))
		ci.draw_rect(Rect2(-17, -26, 34, 18), OUTLINE)
		ci.draw_rect(Rect2(-16, -25, 32, 16), Color(0.96, 0.94, 0.9))
		ci.draw_rect(Rect2(-8, -25, 10, 8), Color(0.22, 0.16, 0.13))
		ci.draw_rect(Rect2(4, -17, 7, 6), Color(0.22, 0.16, 0.13))
		ci.draw_rect(Rect2(d * 14 - 6, -31, 13, 13), OUTLINE)
		ci.draw_rect(Rect2(d * 14 - 5, -30, 11, 11), Color(0.94, 0.9, 0.86))
		ci.draw_rect(Rect2(d * 14 - 5, -23, 11, 4), Color(0.95, 0.7, 0.68))
		ci.draw_rect(Rect2(d * 14 - 6, -33, 3, 3), Color(0.85, 0.8, 0.65))
		ci.draw_rect(Rect2(d * 14 + 4, -33, 3, 3), Color(0.85, 0.8, 0.65))
	else:
		for lx in [-8.0, -3.0, 4.0, 9.0]:
			ci.draw_rect(Rect2(lx - 1.5, -8 + (leg if lx < 0 else -leg), 3, 8), Color(0.2, 0.18, 0.16))
		ci.draw_circle(Vector2(0, -16), 13, OUTLINE)
		for c in [Vector2(-7, -17), Vector2(0, -21), Vector2(7, -17), Vector2(0, -12), Vector2(-5, -11), Vector2(6, -11)]:
			ci.draw_circle(c, 6.5, Color(0.95, 0.93, 0.88))
		ci.draw_rect(Rect2(d * 12 - 5, -24, 10, 10), OUTLINE)
		ci.draw_rect(Rect2(d * 12 - 4, -23, 8, 8), Color(0.25, 0.22, 0.2))

# ------------------------------------------------------------------ nature

## season: 0 spring, 1 summer, 2 autumn, 3 winter (art/tree_autumn.png, tree_winter.png)
static func tree(ci: CanvasItem, p: Vector2, variant: int, season: int = 0) -> void:
	var t: Texture2D = null
	if season >= 2:
		t = tex(["tree_autumn", "tree_winter"][season - 2])
	if t == null:
		t = tex("tree")
	if t:
		shadow(ci, p + Vector2(18, 30), 18)
		draw2x(ci, t, p + Vector2(16, 34), 32, variant % frames(t, 32))
		return
	var c := p + Vector2(16, 0)
	shadow(ci, c + Vector2(4, 30), 16)
	ci.draw_rect(Rect2(c.x - 4, c.y + 8, 8, 24), Color(0.36, 0.24, 0.14))
	ci.draw_rect(Rect2(c.x - 4, c.y + 8, 3, 24), Color(0.44, 0.3, 0.18))
	var dark := Color(0.16, 0.34, 0.18) if variant % 3 else Color(0.2, 0.36, 0.16)
	var mid := dark.lightened(0.18)
	var light := dark.lightened(0.38)
	ci.draw_circle(c + Vector2(0, -2), 19, dark)
	ci.draw_circle(c + Vector2(-9, 4), 12, dark)
	ci.draw_circle(c + Vector2(9, 4), 12, dark)
	ci.draw_circle(c + Vector2(-2, -6), 15, mid)
	ci.draw_circle(c + Vector2(-6, -11), 7, light)
	if variant % 4 == 0:
		for a in [Vector2(-8, 0), Vector2(6, -8), Vector2(9, 5)]:
			ci.draw_circle(c + a, 2.2, Color(0.85, 0.25, 0.2))

## A rock. dmg 0..1 is how close it is to breaking (cracks spread over it);
## jolt 0..1 makes it shudder for a moment after a hit.
const CRACKS := [
	[Vector2i(9, 6), Vector2i(9, 7), Vector2i(10, 8)],
	[Vector2i(10, 9), Vector2i(11, 10), Vector2i(8, 8), Vector2i(7, 9), Vector2i(6, 9), Vector2i(12, 10)],
	[Vector2i(5, 10), Vector2i(4, 11), Vector2i(7, 10), Vector2i(7, 11), Vector2i(8, 12), Vector2i(11, 11), Vector2i(12, 12), Vector2i(10, 5), Vector2i(11, 4)],
]
static func rock(ci: CanvasItem, p: Vector2, kind: String, dmg := 0.0, jolt := 0.0) -> void:
	var t := tex("rock_" + kind)
	if t:
		shadow(ci, p + Vector2(16, 28), 13)
		var off := Vector2(sin(jolt * 40.0) * 2.0 * jolt, -absf(sin(jolt * 20.0)) * 1.5 * jolt)
		if kind == "coldstar":
			# a cold glow around the white dwarf shard
			ci.draw_circle(p + Vector2(16, 20), 15, Color(0.7, 0.85, 1.0, 0.10 + 0.04 * sin(Time.get_ticks_msec() / 400.0)))
		draw2x(ci, t, p + Vector2(16, 32) + off)
		# cracks: more of them the closer it is to breaking, in pixel steps
		var stages := int(ceil(dmg * 3.0 - 0.01)) if dmg > 0 else 0
		var dark := Color(0.08, 0.06, 0.09, 0.9)
		var o := p + Vector2(0, 0) + off
		for s in mini(stages, 3):
			for c in CRACKS[s]:
				# an engraved look: a lit lip under each dark crack pixel
				ci.draw_rect(Rect2(o + Vector2(c) * 2 + Vector2(0, 2), Vector2(2, 2)), Color(1, 0.97, 0.9, 0.28))
		for s in mini(stages, 3):
			for c in CRACKS[s]:
				ci.draw_rect(Rect2(o + Vector2(c) * 2 + Vector2(-1, 0), Vector2(3, 2)), dark)
		if stages >= 3:
			# a chunk already knocked off the top
			ci.draw_rect(Rect2(o + Vector2(18, 8), Vector2(4, 2)), Color(0.08, 0.06, 0.09, 0.6))
		return
	var c := p + Vector2(16, 20)
	shadow(ci, c + Vector2(0, 8), 13)
	ci.draw_circle(c, 13, OUTLINE)
	ci.draw_circle(c, 12, Color(0.52, 0.5, 0.48))
	ci.draw_circle(c + Vector2(-3, -4), 7, Color(0.62, 0.6, 0.58))
	var fleck := Color(0.78, 0.5, 0.35) if kind == "ore" else Color(0.1, 0.1, 0.12)
	for f in [Vector2(4, 2), Vector2(-5, 4), Vector2(1, -5)]:
		ci.draw_rect(Rect2(c + f, Vector2(3, 3)), fleck)

# ------------------------------------------------------------------ items

## Draws an item icon centred on c, about 28 px across.
## An item shown in the world (on a shelf, in a thought bubble): its 16 px
## mini icon at 2x, so it sits on the same pixel grid as everything else.
## `foot` is the bottom centre. Falls back to the big icon if there is no mini.
static func mini(ci: CanvasItem, id: String, foot: Vector2) -> void:
	var t := tex("mini_" + id)
	if t:
		draw2x(ci, t, foot)
		return
	icon(ci, id, foot - Vector2(0, 16))

static func icon(ci: CanvasItem, id: String, c: Vector2) -> void:
	var t := tex("item_" + id)
	if t:
		ci.draw_texture_rect(t, Rect2(c - Vector2(16, 16), Vector2(32, 32)), false)
		return
	var it: Dictionary = Data.ITEMS[id]
	var col: Color = it["color"]
	match it["kind"]:
		"tool":
			if id == "sword":
				ci.draw_line(c + Vector2(-10, 12), c + Vector2(12, -12), Color(0.82, 0.84, 0.9), 4)
				ci.draw_line(c + Vector2(-10, 4), c + Vector2(-2, 12), Color(0.55, 0.4, 0.2), 4)
				ci.draw_line(c + Vector2(-13, 15), c + Vector2(-8, 10), Color(0.4, 0.28, 0.15), 4)
				return
			ci.draw_line(c + Vector2(-10, 12), c + Vector2(8, -8), Color(0.5, 0.35, 0.2), 4)
			match id:
				"hoe": ci.draw_rect(Rect2(c + Vector2(2, -14), Vector2(12, 6)), Color(0.62, 0.62, 0.66))
				"pickaxe": ci.draw_line(c + Vector2(-2, -14), c + Vector2(16, -2), Color(0.62, 0.62, 0.66), 4)
				_: ci.draw_rect(Rect2(c + Vector2(-12, -6), Vector2(18, 14)), col)
		"seed":
			ci.draw_rect(Rect2(c + Vector2(-10, -12), Vector2(20, 24)), Color(0.75, 0.6, 0.4))
			ci.draw_rect(Rect2(c + Vector2(-10, -12), Vector2(20, 5)), Color(0.6, 0.45, 0.3))
			ci.draw_circle(c + Vector2(0, 3), 5, col)
		"food":
			ci.draw_circle(c + Vector2(0, 4), 13, Color(0.85, 0.82, 0.78))
			ci.draw_circle(c, 10, col)
			ci.draw_circle(c + Vector2(-3, -3), 3.5, col.lightened(0.35))
		_:
			match id:
				"milk":
					ci.draw_rect(Rect2(c + Vector2(-8, -12), Vector2(16, 24)), OUTLINE)
					ci.draw_rect(Rect2(c + Vector2(-7, -11), Vector2(14, 22)), col)
					ci.draw_rect(Rect2(c + Vector2(-7, -11), Vector2(14, 5)), Color(0.55, 0.4, 0.3))
				"wool", "cotton":
					for o in [Vector2(-5, 2), Vector2(5, 2), Vector2(0, -5)]:
						ci.draw_circle(c + o, 8, col.darkened(0.1))
						ci.draw_circle(c + o + Vector2(-1, -1), 6, col)
				"potato", "iron_ore", "coal":
					ci.draw_circle(c, 11, OUTLINE)
					ci.draw_circle(c, 10, col)
					ci.draw_circle(c + Vector2(-3, -3), 3, col.lightened(0.25))
				"iron_bar":
					ci.draw_rect(Rect2(c + Vector2(-13, -6), Vector2(26, 12)), OUTLINE)
					ci.draw_rect(Rect2(c + Vector2(-12, -5), Vector2(24, 10)), col)
					ci.draw_rect(Rect2(c + Vector2(-12, -5), Vector2(24, 3)), col.lightened(0.3))
				"wheat":
					for i in 3:
						ci.draw_line(c + Vector2(-6 + i * 6, 12), c + Vector2(-6 + i * 6, -6), Color(0.7, 0.6, 0.25), 2)
						ci.draw_circle(c + Vector2(-6 + i * 6, -8), 4, col)
				_:
					ci.draw_rect(Rect2(c + Vector2(-13, -13), Vector2(26, 26)), OUTLINE)
					ci.draw_rect(Rect2(c + Vector2(-12, -12), Vector2(24, 24)), col)
					ci.draw_rect(Rect2(c + Vector2(-12, -12), Vector2(24, 5)), col.lightened(0.25))

# ------------------------------------------------------------------ buildings

## Draws a building footprint (pixels). The roof covers the top 55%.
## `reveal` (0..1) opens the hanging sign to show the name; world.gd raises it
## as the player walks close.
static func building(ci: CanvasItem, px: Rect2, wall: Color, roof: Color, door: Vector2, label: String, reveal := 0.0) -> void:
	var f := ThemeDB.fallback_font
	var roof_h := px.size.y * 0.55
	ci.draw_rect(Rect2(px.position + Vector2(8, 10), px.size), Color(0, 0, 0, 0.2))
	var bt := tex("building_" + slug(label))
	if bt:
		# the image's bottom centre sits on the footprint's bottom centre
		var sz := Vector2(bt.get_width(), bt.get_height()) * 2
		ci.draw_texture_rect(bt, Rect2(Vector2(px.position.x + px.size.x / 2 - sz.x / 2, px.end.y - sz.y), sz), false)
		# the sign's arm comes out of the wall just right of the door, at the door's top
		var hook := Vector2(door.x + 32 + 4 - px.position.x, px.size.y - 78)
		hanging_sign(ci, px, hook, label, reveal)
		return
	# wall planks
	ci.draw_rect(px, OUTLINE)
	var inner := px.grow(-2)
	ci.draw_rect(inner, wall)
	var y := inner.position.y + roof_h
	while y < inner.end.y:
		ci.draw_line(Vector2(inner.position.x, y), Vector2(inner.end.x, y), wall.darkened(0.12), 1)
		y += 8
	# roof with shingle rows and an eave shadow
	ci.draw_rect(Rect2(px.position.x - 4, px.position.y, px.size.x + 8, roof_h + 2), OUTLINE)
	ci.draw_rect(Rect2(px.position.x - 3, px.position.y + 1, px.size.x + 6, roof_h), roof)
	var row := 0
	var ry := px.position.y + 8
	while ry < px.position.y + roof_h:
		ci.draw_line(Vector2(px.position.x - 3, ry), Vector2(px.end.x + 3, ry), roof.darkened(0.22), 2)
		var off := 8 if row % 2 else 0
		var sx := px.position.x + off
		while sx < px.end.x:
			ci.draw_line(Vector2(sx, ry - 8), Vector2(sx, ry), roof.darkened(0.15), 1)
			sx += 16
		ry += 8
		row += 1
	ci.draw_rect(Rect2(px.position.x - 3, px.position.y + 1, px.size.x + 6, 3), roof.lightened(0.2))
	ci.draw_rect(Rect2(px.position.x, px.position.y + roof_h, px.size.x, 5), Color(0, 0, 0, 0.25))
	# chimney
	ci.draw_rect(Rect2(px.end.x - 40, px.position.y - 14, 14, 22), OUTLINE)
	ci.draw_rect(Rect2(px.end.x - 39, px.position.y - 13, 12, 20), Color(0.55, 0.35, 0.28))
	# windows
	var wy := px.position.y + roof_h + 14
	if wy + 22 < door.y + 4:
		for wx in [px.position.x + 16, px.end.x - 44]:
			ci.draw_rect(Rect2(wx - 2, wy - 2, 30, 24), OUTLINE)
			ci.draw_rect(Rect2(wx, wy, 26, 20), Color(0.98, 0.86, 0.5))
			ci.draw_line(Vector2(wx + 13, wy), Vector2(wx + 13, wy + 20), OUTLINE, 2)
			ci.draw_line(Vector2(wx, wy + 10), Vector2(wx + 26, wy + 10), OUTLINE, 2)
			ci.draw_rect(Rect2(wx - 3, wy + 20, 32, 4), wall.darkened(0.3))
	# door
	ci.draw_rect(Rect2(door.x + 2, door.y - 4, 28, 36), OUTLINE)
	ci.draw_rect(Rect2(door.x + 4, door.y - 2, 24, 34), Color(0.38, 0.22, 0.12))
	ci.draw_line(Vector2(door.x + 16, door.y - 2), Vector2(door.x + 16, door.y + 32), Color(0.28, 0.16, 0.08), 2)
	ci.draw_circle(Vector2(door.x + 22, door.y + 16), 2, Color(0.9, 0.75, 0.35))
	hanging_sign(ci, px, Vector2(px.size.x / 2, roof_h - 16), label, reveal)

## Building names stay as text so they're easy to change.
## Where each building's name plank hangs: its centre, in art pixels from the
## footprint's top-left (buildings not listed get one in the middle of the roof).
## Where each older building's sign hangs (screen px from the footprint's
## top-left: the top centre of the sign). Others hang over their door.
## Buildings whose art has its own hanging sign (an anvil, shears...): the
## bottom centre of that sign, in art pixels from the footprint's top-left.
const ART_SIGN := {"Strand Smithy": Vector2(87, 79), "Varga Tailoring": Vector2(76, 78)}

static var sign_font: Font = load("res://fonts/Nunito-ExtraBold.ttf")

## A painted sign on an iron arm beside the door, with a picture of what's
## inside (signs.py). As `reveal` goes 0 -> 1 (you walk up) it swings a little
## and the building's name appears in a small label under it.

static func hanging_sign(ci: CanvasItem, px: Rect2, hook: Vector2, label: String, reveal: float) -> void:
	var board := tex("sign_" + slug(label))
	if board == null:
		return
	var sz := Vector2(board.get_width(), board.get_height()) * 2
	var top := px.position + hook
	ci.draw_texture_rect(board, Rect2(top, sz), false)
	if reveal > 0.01:
		var a := smoothstep(0.0, 1.0, reveal)
		var fs := 15
		var tw := sign_font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var c := top + Vector2(sz.x - 20, sz.y + 6)   # under the board
		var r := Rect2(c.x - tw / 2 - 10, c.y, tw + 20, 24)
		var box := StyleBoxFlat.new()
		box.bg_color = Color(0.11, 0.08, 0.06, 0.88 * a)
		box.border_color = Color(0.86, 0.68, 0.36, a)
		box.set_border_width_all(2)
		box.set_corner_radius_all(8)
		ci.draw_style_box(box, r)
		ci.draw_string(sign_font, Vector2(r.position.x + 10, r.position.y + 18), label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1.0, 0.93, 0.78, a))

## Old style: a name plank on the wall (kept for anything that still wants one).
static func sign_plank(ci: CanvasItem, px: Rect2, centre: Vector2, label: String) -> void:
	var f := ThemeDB.fallback_font
	var w := f.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 22
	var sp := px.position + centre - Vector2(w / 2, 12)
	var sb := ui_box("sign", 8, 0)
	if sb:
		sb.draw(ci.get_canvas_item(), Rect2(sp, Vector2(w, 24)))
		ci.draw_string(f, sp + Vector2(11, 18), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.16, 0.09, 0.06, 0.55))
		ci.draw_string(f, sp + Vector2(11, 17), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1.0, 0.93, 0.78))
		return
	ci.draw_rect(Rect2(sp - Vector2(2, 2), Vector2(w + 4, 24)), OUTLINE)
	ci.draw_rect(Rect2(sp, Vector2(w, 20)), Color(0.78, 0.62, 0.4))
	ci.draw_string(f, sp + Vector2(8, 15), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.2, 0.12, 0.08))

# ------------------------------------------------------------------ furniture and placed stations

## Draws a placeable item on the tile whose top-left corner is p.
static func furniture(ci: CanvasItem, id: String, p: Vector2) -> void:
	var t := tex("furniture_" + id)
	if t:
		if not id in ["rug", "ragrug", "painting", "window", "shelf", "potrack", "toolrack"]:
			shadow(ci, p + Vector2(16, 30), 12)
		draw2x(ci, t, p + Vector2(16, 32))
		return
	var c: Color = Data.ITEMS[id]["color"]
	var wood := Color(0.5, 0.33, 0.18)
	match id:
		"chair":
			ci.draw_rect(Rect2(p.x + 9, p.y + 2, 14, 16), OUTLINE)
			ci.draw_rect(Rect2(p.x + 10, p.y + 3, 12, 14), c)
			ci.draw_rect(Rect2(p.x + 7, p.y + 16, 18, 6), c.darkened(0.2))
			ci.draw_rect(Rect2(p.x + 8, p.y + 22, 3, 8), OUTLINE)
			ci.draw_rect(Rect2(p.x + 21, p.y + 22, 3, 8), OUTLINE)
		"table":
			ci.draw_rect(Rect2(p.x + 1, p.y + 8, 30, 12), OUTLINE)
			ci.draw_rect(Rect2(p.x + 2, p.y + 9, 28, 9), c)
			ci.draw_rect(Rect2(p.x + 4, p.y + 20, 4, 10), OUTLINE)
			ci.draw_rect(Rect2(p.x + 24, p.y + 20, 4, 10), OUTLINE)
		"plant", "flowerbox":
			ci.draw_rect(Rect2(p.x + 8, p.y + 18, 16, 12), Color(0.65, 0.35, 0.2))
			for i in 5:
				ci.draw_circle(p + Vector2(10 + i * 3, 12 - (i % 2) * 5), 6, Color(0.25, 0.55, 0.25))
			if id == "flowerbox":
				for i in 3:
					ci.draw_circle(p + Vector2(10 + i * 6, 9), 3, c)
		"bookshelf":
			ci.draw_rect(Rect2(p.x + 2, p.y - 14, 28, 44), OUTLINE)
			ci.draw_rect(Rect2(p.x + 4, p.y - 12, 24, 40), c)
			for i in 3:
				for b in 5:
					ci.draw_rect(Rect2(p.x + 5 + b * 4.6, p.y - 10 + i * 13, 3.5, 10), Color.from_hsv(float(b * 3 + i) / 15.0, 0.5, 0.7))
		"rug":
			ci.draw_rect(Rect2(p.x + 1, p.y + 4, 30, 24), c)
			ci.draw_rect(Rect2(p.x + 4, p.y + 7, 24, 18), c.lightened(0.3), false, 2.0)
		"painting":
			ci.draw_rect(Rect2(p.x + 4, p.y + 2, 24, 18), Color(0.7, 0.55, 0.25))
			ci.draw_rect(Rect2(p.x + 6, p.y + 4, 20, 14), c)
			ci.draw_rect(Rect2(p.x + 6, p.y + 12, 20, 6), Color(0.35, 0.6, 0.3))
		"lamp":
			ci.draw_rect(Rect2(p.x + 15, p.y + 6, 2, 24), OUTLINE)
			ci.draw_colored_polygon(PackedVector2Array([p + Vector2(8, 10), p + Vector2(24, 10), p + Vector2(20, -2), p + Vector2(12, -2)]), c)
			ci.draw_circle(p + Vector2(16, 6), 12, Color(1, 0.9, 0.5, 0.15))
		_:
			# station kits: a sturdy block with a hint of what it is
			ci.draw_rect(Rect2(p.x + 1, p.y - 4, 30, 34), OUTLINE)
			ci.draw_rect(Rect2(p.x + 2, p.y - 3, 28, 32), c)
			ci.draw_rect(Rect2(p.x + 2, p.y + 22, 28, 7), c.darkened(0.3))
			match id:
				"mill": ci.draw_circle(p + Vector2(16, 9), 9, Color(0.75, 0.72, 0.68))
				"loom":
					for i in 5:
						ci.draw_line(p + Vector2(6 + i * 5, 0), p + Vector2(6 + i * 5, 20), Color(0.95, 0.92, 0.85), 1)
				"churn": ci.draw_rect(Rect2(p.x + 10, p.y - 10, 12, 30), Color(0.8, 0.65, 0.42))
				"cellar": ci.draw_rect(Rect2(p.x + 6, p.y + 2, 20, 18), Color(0.2, 0.15, 0.12))
				"oven", "smelter": ci.draw_rect(Rect2(p.x + 8, p.y + 6, 16, 12), Color(1, 0.6, 0.2))
			var label: String = Data.ITEMS[id]["name"]
			var w := ThemeDB.fallback_font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
			ci.draw_string(ThemeDB.fallback_font, p + Vector2(16 - w / 2, -8), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color.WHITE)

## "Reeve's House" -> "reeves_house" (matches the art file names).
static func slug(name: String) -> String:
	var out := ""
	for ch in name.to_lower().replace(" ", "_"):
		if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9") or ch == "_":
			out += ch
	return out

## Draws a prop from art/ if there is one. Returns false if there isn't.
## anchor: where the sprite's bottom-centre goes.
static func prop(ci: CanvasItem, type: String, anchor: Vector2) -> bool:
	var t := tex("prop_" + type)
	if not t:
		return false
	draw2x(ci, t, anchor)
	return true

