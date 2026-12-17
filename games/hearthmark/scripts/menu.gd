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

func _ready() -> void:
	var sb: StyleBox = Art.ui_box("panel", 12, 24)
	if sb == null:
		var flat := StyleBoxFlat.new()
		flat.bg_color = Color(0.15, 0.11, 0.08, 0.97)
		flat.border_color = Color(0.86, 0.7, 0.45)
		flat.set_border_width_all(3)
		flat.set_corner_radius_all(10)
		flat.set_content_margin_all(22)
		sb = flat
	add_theme_stylebox_override("panel", sb)
	# pixel-art buttons (art/ui_button*.png), if they're there
	var looks := {"normal": "button", "hover": "button_hover", "focus": "button_hover", "pressed": "button_pressed", "disabled": "button_disabled"}
	var theme_ := Theme.new()
	for state in looks:
		var b: StyleBoxTexture = Art.ui_box(looks[state], 6)
		if b:
			b = b.duplicate()
			b.content_margin_left = 14
			b.content_margin_right = 14
			b.content_margin_top = 6
			b.content_margin_bottom = 7
			theme_.set_stylebox(state, "Button", b)
	theme_.set_color("font_color", "Button", Color(0.98, 0.93, 0.82))
	theme_.set_color("font_hover_color", "Button", Color(1, 0.95, 0.7))
	theme_.set_color("font_focus_color", "Button", Color(1, 0.95, 0.7))
	theme_.set_color("font_disabled_color", "Button", Color(0.6, 0.55, 0.5))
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
	if title != "":
		var h := Label.new()
		h.text = title
		h.add_theme_font_size_override("font_size", 26)
		h.add_theme_color_override("font_color", Color(1, 0.85, 0.5))
		box.add_child(h)
	if text != "":
		var l := Label.new()
		l.text = text
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(590, 0)
		l.add_theme_font_size_override("font_size", 17)
		box.add_child(l)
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
	position = Vector2((screen.x - size.x) / 2, clampf(screen.y * anchor_y - size.y / 2, 20, screen.y - size.y - 20))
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
