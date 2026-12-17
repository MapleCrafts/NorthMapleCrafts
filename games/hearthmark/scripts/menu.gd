extends PanelContainer
## ---------------------------------------------------------------------------
## Menu: the one dialog box the whole game uses (talking, shops, crafting...).
## open(title, text, options) where each option is
##   [label, callable]            a button
##   [label, callable, true]      a greyed-out button
##   ["@field", key, placeholder, start_text]   a text box; read it with field(key)
## Works with mouse, keyboard (arrows + Enter) and controller (D-pad/stick + A).
## Re-opening a menu with the same title keeps the same button selected, so
## a screen can redraw itself after every purchase without losing your place.
## ---------------------------------------------------------------------------

const Art = preload("res://scripts/art.gd")

var box: VBoxContainer
var scroll: ScrollContainer
var cooldown := 0.0   # ignores the button press that opened the menu
var last_title := ""
var fields := {}      # key -> LineEdit
var sfx               # sfx.gd, for clicks (set by main.gd)
var quiet := 0.0      # no click for the focus the menu itself sets
var anchor_y := 0.5   # where the box's middle sits, as a share of the screen height
var anchor_x := 0.5   # the same across (the title screen moves the box left of the town)
var width := 640      # box width; the title screen uses a narrower one
var portrait := ""    # sprite name (e.g. "npc_saffi") to show beside the title; used once

## The chat portrait. Prefers the detailed portrait (art/portrait_<id>.png:
## 4 frames of 56 x 72 - calm, blink, talking, breath follow-through - drawn 3x) and falls back to the
## villager's front-facing sprite. The portrait breathes, blinks every few
## seconds and talks for a moment when the box opens.
class Portrait extends Control:
	var t: Texture2D          # the walking sheet (fallback)
	var face: Texture2D       # the detailed portrait sheet
	var opened := 0
	const S := 5
	const PS := 3
	func _ready() -> void:
		opened = Time.get_ticks_msec()
	func _process(_d: float) -> void:
		queue_redraw()
	func _draw() -> void:
		var bg := StyleBoxFlat.new()
		bg.bg_color = Color(0.22, 0.17, 0.13)
		bg.border_color = Color(0.83, 0.66, 0.42, 0.55)
		bg.set_border_width_all(2)
		bg.set_corner_radius_all(12)
		bg.anti_aliasing = true
		draw_style_box(bg, Rect2(Vector2.ZERO, size))
		var now := Time.get_ticks_msec()
		if face:
			var fw := face.get_width() / 4
			var fh := face.get_height()
			var f := 0
			var since := now - opened
			if since < 1600 and int(since / 130) % 2 == 1:
				f = 2                                  # talking as the box opens
			elif now % 3400 < 140:
				f = 1                                  # blink
			var breath := 1.0 if (now / 900) % 2 == 1 else 0.0
			# a beat after each breath the chest settles (frame 3; same as calm
			# for most villagers, a 1px follow-through on curvy adult women)
			if f == 0 and breath > 0.0 and (now % 900) < 160:   # once per breath, brief
				f = 3
			# clip to the card so the shoulders end at its bottom edge
			var dst := Rect2((size.x - fw * PS) / 2, size.y - fh * PS - 4 + breath * PS, fw * PS, fh * PS - breath * PS)
			var src := Rect2(f * fw, 0, fw, fh - breath)
			draw_texture_rect_region(face, dst, src)
			return
		if t == null:
			return
		var fh2 := t.get_height() / 4
		var fw2 := int(round(fh2 * 20.0 / 36.0))
		var cols := t.get_width() / fw2
		var col := 0
		if cols >= 6:
			col = 4 + int(now / 650) % 2
		# show from the head to the knees: the top 27 rows of the frame
		var src2 := Rect2(col * fw2, 0, fw2, 27)
		var dst2 := Rect2((size.x - fw2 * S) / 2, size.y - 27 * S - 4, fw2 * S, 27 * S)
		draw_texture_rect_region(t, dst2, src2)

func _ready() -> void:
	# Dec 17 restyle (Alex: "make all of the boxes look better and smoother"):
	# a soft rounded card like the HUD's, rounded buttons, and Nunito text.
	var flat := StyleBoxFlat.new()
	flat.bg_color = Color(0.12, 0.09, 0.08, 0.96)
	flat.border_color = Color(0.83, 0.66, 0.42, 0.9)
	flat.set_border_width_all(2)
	flat.set_corner_radius_all(18)
	flat.set_content_margin_all(24)
	flat.shadow_color = Color(0, 0, 0, 0.4)
	flat.shadow_size = 12
	flat.shadow_offset = Vector2(0, 4)
	flat.anti_aliasing = true
	add_theme_stylebox_override("panel", flat)
	var theme_ := Theme.new()
	theme_.default_font = load("res://fonts/Nunito-SemiBold.ttf")
	var looks := {
		"normal": [Color(0.25, 0.19, 0.14), Color(0.05, 0.03, 0.02, 0.5), 1],
		"hover": [Color(0.4, 0.29, 0.17), Color(1.0, 0.82, 0.4), 2],
		"focus": [Color(0.4, 0.29, 0.17), Color(1.0, 0.82, 0.4), 2],
		"pressed": [Color(0.2, 0.15, 0.1), Color(1.0, 0.82, 0.4), 2],
		"disabled": [Color(0.2, 0.16, 0.13, 0.6), Color(0, 0, 0, 0.2), 1],
	}
	for state in looks:
		var b := StyleBoxFlat.new()
		b.bg_color = looks[state][0]
		b.border_color = looks[state][1]
		b.set_border_width_all(looks[state][2])
		b.set_corner_radius_all(10)
		b.anti_aliasing = true
		b.content_margin_left = 16
		b.content_margin_right = 16
		b.content_margin_top = 7
		b.content_margin_bottom = 8
		if state in ["hover", "focus"]:
			b.shadow_color = Color(1.0, 0.75, 0.3, 0.22)
			b.shadow_size = 5
		theme_.set_stylebox(state, "Button", b)
	var edit := StyleBoxFlat.new()
	edit.bg_color = Color(0.07, 0.05, 0.04)
	edit.border_color = Color(0.83, 0.66, 0.42, 0.6)
	edit.set_border_width_all(1)
	edit.set_corner_radius_all(8)
	edit.set_content_margin_all(8)
	edit.anti_aliasing = true
	theme_.set_stylebox("normal", "LineEdit", edit)
	var edit_f: StyleBoxFlat = edit.duplicate()
	edit_f.border_color = Color(1.0, 0.82, 0.4)
	theme_.set_stylebox("focus", "LineEdit", edit_f)
	theme_.set_color("font_color", "Button", Color(0.98, 0.93, 0.82))
	theme_.set_color("font_hover_color", "Button", Color(1, 0.9, 0.6))
	theme_.set_color("font_focus_color", "Button", Color(1, 0.9, 0.6))
	theme_.set_color("font_disabled_color", "Button", Color(0.6, 0.55, 0.5))
	theme_.set_color("font_color", "Label", Color(1.0, 0.95, 0.87))
	theme = theme_
	custom_minimum_size = Vector2(640, 0)
	visible = false
	scroll = ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(620, 0)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)
	box = VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 6)
	scroll.add_child(box)

func _process(delta: float) -> void:
	cooldown = maxf(0.0, cooldown - delta)
	quiet = maxf(0.0, quiet - delta)

func click(name: String) -> void:
	if sfx and quiet <= 0:
		sfx.play(name, 1.0, 0.02)

func is_open() -> bool:
	return visible

func field(k: String) -> String:
	return fields[k].text.strip_edges() if fields.has(k) else ""

func open(title: String, text: String, options: Array) -> void:
	var keep := -1
	if visible and title == last_title:
		var f := get_viewport().gui_get_focus_owner()
		if f is Button and f.get_parent() == box:
			keep = f.get_index()
	last_title = title
	fields.clear()
	for ch in box.get_children():
		box.remove_child(ch)
		ch.queue_free()
	var pt: Texture2D = Art.tex(portrait) if portrait != "" else null
	# "npc_saffi" -> the detailed "portrait_saffi" when there is one
	var pface: Texture2D = null
	if portrait != "":
		pface = Art.tex("portrait_" + (portrait.substr(4) if portrait.begins_with("npc_") else portrait))
	portrait = ""
	var head: Container = box
	custom_minimum_size.x = width
	scroll.custom_minimum_size.x = width - 20
	var text_w := width - 50
	if pt or pface:
		# portrait on the left, title and text on the right
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		var p := Portrait.new()
		p.t = pt
		p.face = pface
		if pface:
			p.custom_minimum_size = Vector2(56 * Portrait.PS + 12, 72 * Portrait.PS + 8)
		else:
			p.custom_minimum_size = Vector2(20 * Portrait.S + 16, 27 * Portrait.S + 12)
		p.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		row.add_child(p)
		head = VBoxContainer.new()
		head.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(head)
		box.add_child(row)
		text_w = width - (230 if pface else 180)
	if title != "":
		var h := Label.new()
		h.text = title
		h.add_theme_font_override("font", load("res://fonts/Nunito-ExtraBold.ttf"))
		h.add_theme_font_size_override("font_size", 26)
		h.add_theme_color_override("font_color", Color(1, 0.85, 0.5))
		head.add_child(h)
	if text != "":
		var l := Label.new()
		l.text = text
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(text_w, 0)
		l.add_theme_font_size_override("font_size", 17)
		head.add_child(l)
	var first: Button = null
	for o in options:
		if o[0] == "@field":
			var e := LineEdit.new()
			e.placeholder_text = o[2]
			e.text = o[3]
			e.add_theme_font_size_override("font_size", 18)
			e.custom_minimum_size = Vector2(0, 40)
			fields[o[1]] = e
			box.add_child(e)
			continue
		var b := Button.new()
		b.text = o[0]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_font_size_override("font_size", 17)
		b.custom_minimum_size = Vector2(0, 38)
		if o.size() > 2 and o[2]:
			b.disabled = true
		else:
			b.pressed.connect(func(): click("menu_ok"))
			b.pressed.connect(o[1])
			if first == null:
				first = b
		b.focus_entered.connect(func(): click("menu_move"))
		box.add_child(b)
	visible = true
	var screen := get_viewport_rect().size
	scroll.custom_minimum_size.y = 0
	reset_size()
	scroll.custom_minimum_size.y = minf(box.get_combined_minimum_size().y, screen.y - 140)
	reset_size()
	position = Vector2(clampf(screen.x * anchor_x - size.x / 2, 20, screen.x - size.x - 20), clampf(screen.y * anchor_y - size.y / 2, 20, screen.y - size.y - 20))
	cooldown = 0.2
	quiet = 0.1
	if keep >= 0 and keep < box.get_child_count() and box.get_child(keep) is Button and not box.get_child(keep).disabled:
		call_deferred("_focus", box.get_child(keep))
	elif first:
		call_deferred("_focus", first)

## Focus is set a frame later; the button may be gone by then if the menu
## was redrawn again in the meantime.
func _focus(b) -> void:
	if is_instance_valid(b) and b.is_inside_tree() and visible:
		b.grab_focus()

func close() -> void:
	visible = false
	last_title = ""
	cooldown = 0.15
