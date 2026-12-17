extends "res://scripts/hud.gd"
## ---------------------------------------------------------------------------
## The pack screen (I / Tab, or Back on a pad): your whole inventory, 3 rows
## of 12. The top row is the hotbar. Pick a stack up and put it down somewhere
## else to move, merge or swap it; take half a stack; throw things away; sort.
##
## It only shows the pack and turns clicks into actions. The moves themselves
## are host actions in actions.gd (inv_move, inv_trash, inv_sort), so they
## work the same in co-op. A stack you pick up stays in its slot until you put
## it down, so closing the screen can never lose anything.
##
## main.gd sends it input while it is open (see handle()).
## ---------------------------------------------------------------------------

const COLS := 12
const PAD := 28.0
const TRASH := 100
const SORT := 101

var held_from := -1     # the slot of the stack in your hand, or -1
var held_n := 0         # how many of it you hold
var hover := -1         # slot (or TRASH / SORT) under the mouse or the cursor
var cursor := 0         # keyboard / pad cursor
var use_cursor := false # true after a key or pad press, false after the mouse moves
var mouse := Vector2.ZERO
var press_slot := -1    # where the last mouse press picked something up (for drag and drop)

func open() -> void:
	visible = true
	held_from = -1
	cursor = game.selected
	use_cursor = game.using_pad

func close() -> void:
	visible = false
	held_from = -1

func _process(_delta: float) -> void:
	if not visible:
		return
	# what you hold must still be there (in co-op a partner may have used it)
	var inv: Array = game.gs.s["inv"]
	if held_from >= 0:
		var it = inv[held_from]
		if it == null:
			held_from = -1
		else:
			held_n = clampi(held_n, 1, int(it["n"]))
	hover = cursor if use_cursor else slot_at(mouse)
	queue_redraw()

# ------------------------------------------------------------------ layout

func box() -> Rect2:
	var w := COLS * (SLOT + GAP) - GAP + PAD * 2
	var h := 470.0
	return Rect2((size - Vector2(w, h)) / 2, Vector2(w, h))

## Slot i's square. Row 0 (the hotbar) sits a little apart from the pack rows.
func slot_rect(i: int) -> Rect2:
	var b := box()
	var row := i / COLS
	var col := i % COLS
	var y := b.position.y + 74 + row * (SLOT + GAP) + (14.0 if row > 0 else 0.0)
	return Rect2(b.position.x + PAD + col * (SLOT + GAP), y, SLOT, SLOT)

func trash_rect() -> Rect2:
	var b := box()
	return Rect2(b.end.x - PAD - SLOT, b.end.y - 94, SLOT, SLOT)

func sort_rect() -> Rect2:
	var t := trash_rect()
	return Rect2(t.position.x - 132, t.position.y + 8, 120, 36)

func slot_at(p: Vector2) -> int:
	for i in Data.INV_SIZE:
		if slot_rect(i).has_point(p):
			return i
	if trash_rect().has_point(p):
		return TRASH
	if sort_rect().has_point(p):
		return SORT
	return -1

# ------------------------------------------------------------------ input

## Called by main.gd while the pack is open. Returns nothing; eats everything.
func handle(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		mouse = event.position
		if event.relative.length() > 1.0:
			use_cursor = false
		return
	if event is InputEventMouseButton:
		mouse = event.position
		use_cursor = false
		var at := slot_at(event.position)
		if event.button_index == MOUSE_BUTTON_LEFT:
			if event.pressed:
				press_slot = -1
				if held_from < 0 and at >= 0 and at < Data.INV_SIZE and game.gs.s["inv"][at] != null:
					press_slot = at
				choose(at)
			elif press_slot >= 0 and held_from == press_slot and at != press_slot and at != -1:
				choose(at)   # dragged and let go somewhere else: drop it there
		elif event.button_index == MOUSE_BUTTON_RIGHT and event.pressed:
			half(at)
		return
	if event.is_action_pressed("back") or event.is_action_pressed("pack"):
		if held_from >= 0 and event.is_action_pressed("back"):
			held_from = -1     # first press just puts the stack back
		else:
			close()
		game.sfx.play("menu_back")
		return
	var dir := Vector2i.ZERO
	if event.is_action_pressed("move_left") or event.is_action_pressed("ui_left"):
		dir = Vector2i(-1, 0)
	elif event.is_action_pressed("move_right") or event.is_action_pressed("ui_right"):
		dir = Vector2i(1, 0)
	elif event.is_action_pressed("move_up") or event.is_action_pressed("ui_up"):
		dir = Vector2i(0, -1)
	elif event.is_action_pressed("move_down") or event.is_action_pressed("ui_down"):
		dir = Vector2i(0, 1)
	if dir != Vector2i.ZERO:
		move_cursor(dir)
		return
	if event.is_action_pressed("act") or event.is_action_pressed("ui_accept"):
		use_cursor = true
		choose(cursor)
	elif event.is_action_pressed("tool"):
		use_cursor = true
		half(cursor)
	elif event.is_action_pressed("skills"):
		choose(SORT)
	elif event is InputEventKey and event.pressed and not event.echo:
		# number keys put the hovered stack into that hotbar slot, like Stardew
		var k: int = event.physical_keycode
		var to := -1
		if k >= KEY_1 and k <= KEY_9:
			to = k - KEY_1
		elif k == KEY_0:
			to = 9
		elif k == KEY_MINUS:
			to = 10
		elif k == KEY_EQUAL:
			to = 11
		if to >= 0 and hover >= 0 and hover < Data.INV_SIZE and hover != to and game.gs.s["inv"][hover] != null:
			game.do("inv_move", {"a": hover, "b": to, "n": int(game.gs.s["inv"][hover]["n"])})
			game.sfx.play("menu_move")

func move_cursor(d: Vector2i) -> void:
	use_cursor = true
	game.sfx.play("menu_move")
	if cursor == TRASH or cursor == SORT:
		if d.y < 0:
			cursor = Data.INV_SIZE - 1
		elif d.x < 0:
			cursor = SORT
		elif d.x > 0:
			cursor = TRASH
		return
	var col := cursor % COLS
	var row := cursor / COLS
	col = (col + d.x + COLS) % COLS
	row += d.y
	if row < 0:
		row = 2
	if row > 2:
		cursor = SORT if col < COLS - 1 else TRASH
		return
	cursor = row * COLS + col

## Left click / A: pick up, put down, merge, swap, throw away or sort.
func choose(at: int) -> void:
	var inv: Array = game.gs.s["inv"]
	if at == SORT:
		held_from = -1
		game.do("inv_sort")
		game.sfx.play("menu_ok")
		return
	if at == TRASH:
		if held_from >= 0:
			game.do("inv_trash", {"a": held_from, "n": held_n})
			game.sfx.play("menu_back")
			held_from = -1
		return
	if at < 0:
		held_from = -1
		return
	if held_from < 0:
		if inv[at] != null:
			held_from = at
			held_n = int(inv[at]["n"])
			game.sfx.play("menu_move")
		return
	if at != held_from:
		game.do("inv_move", {"a": held_from, "b": at, "n": held_n})
		game.sfx.play("menu_ok")
	held_from = -1

## Right click / X: with empty hands take half a stack; while holding, drop one.
func half(at: int) -> void:
	if at < 0 or at >= Data.INV_SIZE:
		return
	var inv: Array = game.gs.s["inv"]
	if held_from < 0:
		if inv[at] != null:
			held_from = at
			held_n = maxi(1, int(ceil(int(inv[at]["n"]) / 2.0)))
			game.sfx.play("menu_move")
		return
	if at == held_from:
		return
	var dst = inv[at]
	if dst == null or dst["id"] == inv[held_from]["id"]:
		game.do("inv_move", {"a": held_from, "b": at, "n": 1})
		game.sfx.play("menu_move")
		held_n -= 1
		if held_n <= 0:
			held_from = -1

# ------------------------------------------------------------------ drawing

func _draw() -> void:
	if not visible or game == null or game.gs.s.is_empty():
		return
	var s: Dictionary = game.gs.s
	var inv: Array = s["inv"]
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.03, 0.05, 0.45))
	var b := box()
	panel(b, 18)
	draw_style_box(card_style(18, 0.8), b)   # second coat: the pack is more solid than the HUD cards
	btext(b.position + Vector2(PAD, 44), "Pack", 24, GOLD)
	btext(b.position + Vector2(PAD + 76, 43), "%d / %d slots used" % [inv.filter(func(x): return x != null).size(), inv.size()], 13, MUTED)
	var close_hint := "B close" if game.using_pad else "I / Esc close"
	btext(Vector2(b.end.x - PAD - 160, b.position.y + 43), close_hint, 13, MUTED, 160, HORIZONTAL_ALIGNMENT_RIGHT)
	# a thin label above the hotbar row, and a rule between it and the pack
	var r0 := slot_rect(0)
	var r1 := slot_rect(COLS)
	draw_line(Vector2(r0.position.x, r1.position.y - 9), Vector2(slot_rect(COLS - 1).end.x, r1.position.y - 9), Color(CARD_EDGE.r, CARD_EDGE.g, CARD_EDGE.b, 0.35), 1.0)
	for i in Data.INV_SIZE:
		var sr := slot_rect(i)
		var it = inv[i]
		var lifted: bool = i == held_from
		draw_slot(sr, i == game.selected and i < COLS, i == hover)
		if it != null:
			var left: int = int(it["n"]) - (held_n if lifted else 0)
			if left > 0 or not lifted:
				var c := sr.get_center() + Vector2(0, 1)
				Art.icon(self, it["id"], c)
				if lifted:
					draw_rect(sr.grow(-3), Color(0.1, 0.08, 0.06, 0.45))
				if Data.ITEMS[it["id"]]["kind"] != "tool" and left > 1:
					btext(Vector2(sr.position.x, sr.end.y - 5), str(left), 13, CREAM, sr.size.x - 5, HORIZONTAL_ALIGNMENT_RIGHT)
		if use_cursor and i == cursor:
			cursor_frame(sr)
	draw_footer(s, b)
	# the stack in your hand follows the mouse (or sits on the cursor's slot)
	if held_from >= 0 and inv[held_from] != null:
		var at := mouse + Vector2(14, 14)
		if use_cursor:
			at = (slot_rect(cursor) if cursor < Data.INV_SIZE else (trash_rect() if cursor == TRASH else sort_rect())).get_center() + Vector2(14, -18)
		Art.icon(self, inv[held_from]["id"], at)
		if held_n > 1:
			btext(at + Vector2(-2, 20), str(held_n), 13, CREAM)
	elif hover >= 0 and hover < Data.INV_SIZE and inv[hover] != null:
		draw_tooltip(inv[hover], slot_rect(hover))

func cursor_frame(sr: Rect2) -> void:
	var sb := StyleBoxFlat.new()
	sb.draw_center = false
	sb.set_border_width_all(3)
	sb.border_color = Color(1, 1, 1, 0.55 + 0.35 * sin(Time.get_ticks_msec() / 160.0))
	sb.set_corner_radius_all(11)
	sb.anti_aliasing = true
	draw_style_box(sb, sr.grow(3))

## The bottom part: who you are, coins and grit, then Sort and the bin.
func draw_footer(s: Dictionary, b: Rect2) -> void:
	var top := slot_rect(Data.INV_SIZE - 1).end.y + 22
	draw_line(Vector2(b.position.x + PAD, top - 10), Vector2(b.end.x - PAD, top - 10), Color(CARD_EDGE.r, CARD_EDGE.g, CARD_EDGE.b, 0.25), 1.0)
	# a portrait of your character in a rounded frame
	var pr := Rect2(b.position.x + PAD, top, 96, 112)
	draw_slot(pr, false)
	var tex: Texture2D = Art.tex(game.player.look.get("sprite", "")) if game.player.look.get("sprite", "") != "" else null
	if tex:
		var fh := tex.get_height() / 4
		var fw := int(round(fh * 20.0 / 36.0))
		var col := 4 + int(Time.get_ticks_msec() / 650) % 2 if tex.get_width() / fw >= 6 else 0
		var S := 3.0
		draw_texture_rect_region(tex, Rect2(pr.position.x + (pr.size.x - fw * S) / 2, pr.end.y - fh * S + 2, fw * S, fh * S - 6), Rect2(col * fw, 0, fw, fh - 2))
	var p: Dictionary = s["players"].get(game.me, {})
	var x := pr.end.x + 18
	btext(Vector2(x, top + 22), str(game.me), 18, CREAM)
	btext(Vector2(x, top + 44), Data.TRADES.get(p.get("trade", ""), "") + "  ·  " + Data.SEASONS[int(s["season"])] + " " + str(int(s["day"])), 13, MUTED)
	coin_icon(Vector2(x + 8, top + 66))
	btext(Vector2(x + 22, top + 72), str(int(s["coins"])), 16, GOLD)
	# grit bar
	var g := float(p.get("grit", Data.MAX_GRIT)) / float(Data.MAX_GRIT)
	btext(Vector2(x, top + 100), "Grit", 13, MUTED)
	var bar := Rect2(x + 38, top + 89, 150, 12)
	var bg := StyleBoxFlat.new()
	bg.set_corner_radius_all(6)
	bg.bg_color = Color(0.2, 0.14, 0.08)
	bg.anti_aliasing = true
	draw_style_box(bg, bar)
	var fg: StyleBoxFlat = bg.duplicate()
	fg.bg_color = Color(0.96, 0.66, 0.2) if g > 0.25 else Color(0.88, 0.3, 0.2)
	if g > 0.02:
		draw_style_box(fg, Rect2(bar.position, Vector2(bar.size.x * clampf(g, 0, 1), bar.size.y)))
	# how-to line
	var how := "A pick up / put down   X take half   Y sort   1-0 - = send to hotbar" if game.using_pad else "Click: pick up / put down   Right-click: take half   Drag to move   1-0 - =: send to hotbar"
	btext(Vector2(b.position.x + PAD, b.end.y - 14), how, 12, Color(MUTED.r, MUTED.g, MUTED.b, 0.5))
	# Sort button
	var sr := sort_rect()
	var sb := StyleBoxFlat.new()
	sb.set_corner_radius_all(18)
	sb.bg_color = Color(0.42, 0.3, 0.16) if hover == SORT else Color(0.3, 0.22, 0.14)
	sb.border_color = GOLD if hover == SORT else Color(CARD_EDGE.r, CARD_EDGE.g, CARD_EDGE.b, 0.6)
	sb.set_border_width_all(2)
	sb.anti_aliasing = true
	draw_style_box(sb, sr)
	btext(Vector2(sr.position.x, sr.position.y + 24), "Sort pack", 14, CREAM, sr.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if use_cursor and cursor == SORT:
		cursor_frame(sr)
	# the bin
	var tr := trash_rect()
	draw_slot(tr, false, hover == TRASH)
	var c := tr.get_center()
	var lid := -3.0 if (hover == TRASH and held_from >= 0) else 0.0
	var tin := Color(0.72, 0.7, 0.66)
	draw_rect(Rect2(c + Vector2(-9, -6), Vector2(18, 20)), tin)
	for k in 3:
		draw_line(c + Vector2(-5 + k * 5, -2), c + Vector2(-5 + k * 5, 10), Color(0.45, 0.43, 0.4), 1.5)
	draw_rect(Rect2(c + Vector2(-12, -11 + lid), Vector2(24, 4)), tin.lightened(0.15))
	draw_rect(Rect2(c + Vector2(-3, -14 + lid), Vector2(6, 3)), tin.lightened(0.15))
	if use_cursor and cursor == TRASH:
		cursor_frame(tr)

## The item card beside the hovered slot: name, kind, worth and use.
func draw_tooltip(it: Dictionary, near: Rect2) -> void:
	var d: Dictionary = Data.ITEMS[it["id"]]
	var lines: Array = []
	var kind: String = d["kind"]
	var kinds := {"good": "Trade good", "food": "Food", "seed": "Seeds", "tool": "Tool", "furniture": "Furniture", "station": "Station kit", "keepsake": "Keepsake"}
	lines.append([kinds.get(kind, kind.capitalize()), 12, MUTED])
	if int(d.get("base", 0)) > 0:
		lines.append(["Market price  %d" % game.gs.market_price(it["id"]), 13, GOLD])
	if kind == "food":
		lines.append(["Eat: +%d grit" % int(d.get("grit", 0)), 13, Color(1.0, 0.75, 0.4)])
	if d.has("trade") and Data.TRADES.has(d["trade"]):
		lines.append(["From the %s's trade" % Data.TRADES[d["trade"]].to_lower(), 12, MUTED])
	if d.has("desc"):
		# a line or two of lore, wrapped by words
		var row := ""
		for w in String(d["desc"]).split(" "):
			if row.length() + w.length() > 40:
				lines.append([row, 12, CREAM])
				row = ""
			row += ("" if row == "" else " ") + w
		if row != "":
			lines.append([row, 12, CREAM])
	var name: String = game.gs.item_name(it["id"])
	var w := bold.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
	for l in lines:
		w = maxf(w, bold.get_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[1]).x)
	var r := Rect2(near.end.x + 8, near.position.y - 4, w + 28, 36 + lines.size() * 19)
	if r.end.x > size.x - 8:
		r.position.x = near.position.x - r.size.x - 8
	panel(r, 10)
	btext(r.position + Vector2(14, 25), name, 16, CREAM)
	for i in lines.size():
		btext(r.position + Vector2(14, 46 + i * 19), lines[i][0], lines[i][1], lines[i][2])
