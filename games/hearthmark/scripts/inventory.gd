extends "res://scripts/hud.gd"
## ---------------------------------------------------------------------------
## The pack screen (I / Tab, or Back on a pad). Two pages, picked with the
## tabs on top (or Q / R, the shoulder buttons):
##   Pack   - your whole inventory, 3 rows of 12. The top row is the hotbar.
##   Skills - the 3 skills of each trade, their levels and the buildings they
##            unlock (Data.SKILLS). K / Y opens the pack on this page.
## On the Pack page: Pick a stack up and put it down somewhere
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
const SLOTP := 64.0     # pack slots are 16 art pixels, a little bigger than the hotbar's
const PAD := 28.0
const TRASH := 100
const SORT := 101
const PERKS := 102
const TAB0 := 110       # TAB0 + i: the page tabs
const PAGES := ["Pack", "Skills"]
const W := 1100.0       # the panel's size (multiples of 4: the HUD's pixel grid)
const H := 508.0

var page := 0           # 0 Pack, 1 Skills
var sk_cursor := 0      # Skills page: which of the 15 skills (row = trade, col = skill)

var held_from := -1     # the slot of the stack in your hand, or -1
var held_n := 0         # how many of it you hold
var hover := -1         # slot (or TRASH / SORT) under the mouse or the cursor
var cursor := 0         # keyboard / pad cursor
var use_cursor := false # true after a key or pad press, false after the mouse moves
var mouse := Vector2.ZERO
var press_slot := -1    # where the last mouse press picked something up (for drag and drop)

func open(p := 0) -> void:
	visible = true
	page = p
	held_from = -1
	cursor = game.selected
	use_cursor = game.using_pad
	# the Skills page starts on your own trade's first skill
	var mine: String = game.gs.s["players"].get(game.me, {}).get("trade", "")
	var ti := Data.TRADES.keys().find(mine)
	sk_cursor = maxi(0, ti) * 3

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
	return Rect2(((size - Vector2(W, H + 40)) / 2 + Vector2(0, 40)).snapped(Vector2(4, 4)), Vector2(W, H))

func tab_rect(i: int) -> Rect2:
	var b := box()
	return Rect2(b.position.x + 24 + i * 156, b.position.y - 48 + (4 if i == page else 0), 148, 72)

## Slot i's square. Row 0 (the hotbar) sits a little apart from the pack rows.
func slot_rect(i: int) -> Rect2:
	var b := box()
	var row := i / COLS
	var col := i % COLS
	var x0 := skills_x()
	var y := b.position.y + 64 + row * (SLOTP + GAP) + (16.0 if row > 0 else 0.0)
	return Rect2(x0 + col * (SLOTP + GAP), y, SLOTP, SLOTP)

func trash_rect() -> Rect2:
	return Rect2(slot_rect(Data.INV_SIZE - 1).position.x, slot_rect(Data.INV_SIZE - 1).end.y + 16, SLOTP, SLOTP)

func sort_rect() -> Rect2:
	var t := trash_rect()
	return Rect2(t.position.x - 160, t.position.y + 8, 144, 48)

func slot_at(p: Vector2) -> int:
	for i in PAGES.size():
		if tab_rect(i).has_point(p) and p.y < box().position.y:
			return TAB0 + i
	if page == 1:
		if perks_rect().has_point(p):
			return PERKS
		for i in 15:
			if skill_rect(i).has_point(p):
				return 200 + i
		return -1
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
		if at >= TAB0 and at < TAB0 + PAGES.size():
			if event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				set_page(at - TAB0)
			return
		if page == 1:
			if event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				if at == PERKS:
					open_perks()
				elif at >= 200:
					sk_cursor = at - 200
			return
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
	if event.is_action_pressed("prev") or event.is_action_pressed("next"):
		set_page((page + (1 if event.is_action_pressed("next") else PAGES.size() - 1)) % PAGES.size())
		return
	if page == 1:
		handle_skills(event)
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

func set_page(p: int) -> void:
	if p == page:
		return
	page = p
	held_from = -1
	game.sfx.play("menu_move")

func open_perks() -> void:
	game.sfx.play("menu_ok")
	close()
	game.screens.skills()

## Keys and pad on the Skills page: move between the 15 skills, A on Perks.
func handle_skills(event: InputEvent) -> void:
	if event.is_action_pressed("back") or event.is_action_pressed("pack") or event.is_action_pressed("skills"):
		close()
		game.sfx.play("menu_back")
		return
	var d := Vector2i.ZERO
	if event.is_action_pressed("move_left") or event.is_action_pressed("ui_left"):
		d = Vector2i(-1, 0)
	elif event.is_action_pressed("move_right") or event.is_action_pressed("ui_right"):
		d = Vector2i(1, 0)
	elif event.is_action_pressed("move_up") or event.is_action_pressed("ui_up"):
		d = Vector2i(0, -1)
	elif event.is_action_pressed("move_down") or event.is_action_pressed("ui_down"):
		d = Vector2i(0, 1)
	if d != Vector2i.ZERO:
		use_cursor = true
		game.sfx.play("menu_move")
		if sk_cursor == PERKS:
			if d.x > 0:
				sk_cursor = 0
			return
		var col := sk_cursor % 3 + d.x
		var row := clampi(sk_cursor / 3 + d.y, 0, 4)
		if col < 0:
			sk_cursor = PERKS
			return
		sk_cursor = row * 3 + clampi(col, 0, 2)
		return
	if (event.is_action_pressed("act") or event.is_action_pressed("ui_accept")) and sk_cursor == PERKS:
		open_perks()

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
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.03, 0.05, 0.45))
	var b := box()
	# tabs first, so the panel's frame covers their feet
	for i in PAGES.size():
		var tr := tab_rect(i)
		if not nine("ui9_tab_sel" if i == page else "ui9_tab", tr, 3):
			pill(tr)
		btext(Vector2(tr.position.x, tr.position.y + 32), PAGES[i], 20, GOLD if i == page else MUTED, tr.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	panel(b, 18)
	var close_hint := ("LB / RB pages   B close" if game.using_pad else "Q / R pages   Esc close")
	btext(Vector2(b.end.x - 28 - 300, b.position.y - 14), close_hint, 16, Color(0.98, 0.92, 0.8, 0.85), 300, HORIZONTAL_ALIGNMENT_RIGHT)
	if page == 1:
		draw_skills(s, b)
	else:
		draw_pack(s, b)

func draw_pack(s: Dictionary, b: Rect2) -> void:
	var inv: Array = s["inv"]
	var r0 := slot_rect(0)
	btext(Vector2(r0.position.x, r0.position.y - 12), "Hotbar", 16, MUTED)
	btext(Vector2(slot_rect(COLS - 1).end.x - 300, r0.position.y - 12), "%d / %d slots used" % [inv.filter(func(x): return x != null).size(), inv.size()], 16, MUTED, 300, HORIZONTAL_ALIGNMENT_RIGHT)
	# a rule between the hotbar and the pack rows
	var r1 := slot_rect(COLS)
	draw_rect(Rect2(r0.position.x, r1.position.y - 12, slot_rect(COLS - 1).end.x - r0.position.x, 4), Color("dcaa6c"))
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
					draw_rect(sr.grow(-8), Color(0.96, 0.88, 0.7, 0.6))
				if Data.ITEMS[it["id"]]["kind"] != "tool" and left > 1:
					btext(Vector2(sr.position.x, sr.end.y - 4), str(left), 16, Color("fff4dc"), sr.size.x - 6, HORIZONTAL_ALIGNMENT_RIGHT)
		if use_cursor and i == cursor:
			cursor_frame(sr)
	draw_you(s, b)
	draw_pack_tools(b)
	# the stack in your hand follows the mouse (or sits on the cursor's slot)
	if held_from >= 0 and inv[held_from] != null:
		var at := mouse + Vector2(14, 14)
		if use_cursor:
			at = (slot_rect(cursor) if cursor < Data.INV_SIZE else (trash_rect() if cursor == TRASH else sort_rect())).get_center() + Vector2(14, -18)
		Art.icon(self, inv[held_from]["id"], at)
		if held_n > 1:
			btext(at + Vector2(-2, 22), str(held_n), 16, Color("fff4dc"))
	var look := hover if hover >= 0 and hover < Data.INV_SIZE else (held_from if held_from >= 0 else -1)
	draw_item_info(inv[look] if look >= 0 else null, b)

## Four bright corner brackets round the slot the keys / pad point at.
func cursor_frame(sr: Rect2) -> void:
	var a := 0.65 + 0.35 * sin(Time.get_ticks_msec() / 160.0)
	var c := Color(1.0, 0.72, 0.38, a)
	var r := sr.grow(8)
	var L := 16.0
	var t := 4.0
	for corner in [r.position, Vector2(r.end.x - L, r.position.y), Vector2(r.position.x, r.end.y - L), r.end - Vector2(L, L)]:
		var cx: float = corner.x
		var cy: float = corner.y
		var left: bool = cx <= r.position.x
		var top: bool = cy <= r.position.y
		draw_rect(Rect2(cx, r.position.y if top else r.end.y - t, L, t), c)
		draw_rect(Rect2(r.position.x if left else r.end.x - t, cy, t, L), c)

## Your portrait: the player sprite at the world's own scale, standing in front
## of a little painted valley, inside a slot frame.
func draw_portrait(pos: Vector2) -> Rect2:
	var bg: Texture2D = Art.tex("ui_portrait_bg")
	var inner := Vector2(160, 184)
	var frame := Rect2(pos, inner + Vector2(24, 24))
	draw_slot(frame, false)
	var ip := pos + Vector2(12, 12)
	if bg:
		draw_texture_rect(bg, Rect2(ip, inner), false)
	var tex: Texture2D = Art.tex(game.player.look.get("sprite", "")) if game.player.look.get("sprite", "") != "" else null
	if tex:
		var fh := tex.get_height() / 4
		var fw := int(round(fh * 20.0 / 36.0))
		var col := 4 + int(Time.get_ticks_msec() / 650) % 2 if tex.get_width() / fw >= 6 else 0
		var S := UI_S
		var feet := ip.y + 43 * S
		draw_texture_rect_region(tex, Rect2(ip.x + roundf((inner.x - fw * S) / 8) * 4, feet - fh * S, fw * S, fh * S), Rect2(col * fw, 0, fw, fh))
	return frame

## The left column on both pages: your portrait, name, trade, coins and grit.
func draw_you(s: Dictionary, b: Rect2) -> void:
	var p: Dictionary = s["players"].get(game.me, {})
	var pr := draw_portrait(b.position + Vector2(28, 36))
	var x := pr.position.x
	btext(Vector2(x, pr.end.y + 30), str(game.me), 20, CREAM)
	btext(Vector2(x, pr.end.y + 56), Data.TRADES.get(p.get("trade", ""), "") + "  ·  " + Data.SEASONS[int(s["season"])] + " " + str(int(s["day"])), 16, MUTED)
	if page == 1:
		return
	coin_icon(Vector2(x + 14, pr.end.y + 84))
	btext(Vector2(x + 34, pr.end.y + 92), str(int(s["coins"])), 20, COIN_INK)
	# grit: a pixel tube of lamp oil
	var g := clampf(float(p.get("grit", Data.MAX_GRIT)) / float(Data.MAX_GRIT), 0, 1)
	btext(Vector2(x, pr.end.y + 132), "Grit", 16, MUTED)
	var bar := Rect2(x + 52, pr.end.y + 116, 132, 20)
	draw_rect(bar, Color("4a2210"))
	draw_rect(bar.grow(-4), Color("c89058"))
	var oil: Array = OIL if g > 0.25 else OIL_LOW
	var fw2 := floorf((bar.size.x - 8) * g / 4) * 4
	if fw2 > 0:
		draw_rect(Rect2(bar.position + Vector2(4, 4), Vector2(fw2, 12)), oil[2])
		draw_rect(Rect2(bar.position + Vector2(4, 4), Vector2(fw2, 4)), oil[3])

## Sort, the bin and the how-to line under the slots.
func draw_pack_tools(b: Rect2) -> void:
	var how := "A pick up / put down   X take half   Y sort   1-0 - = send to hotbar" if game.using_pad else "Click: pick up, put down   Right-click: half   1-0: to hotbar"
	btext(Vector2(skills_x(), trash_rect().get_center().y + 8), how, 16, Color(MUTED.r, MUTED.g, MUTED.b, 0.5))
	var sr := sort_rect()
	if not nine("ui9_button_hot" if hover == SORT else "ui9_button", sr, 3):
		pill(sr)
	btext(Vector2(sr.position.x, sr.position.y + 30), "Sort pack", 16, CREAM, sr.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if use_cursor and cursor == SORT:
		cursor_frame(sr)
	var tr := trash_rect()
	draw_slot(tr, false, hover == TRASH)
	ui_icon("ui_bin_open" if (hover == TRASH and held_from >= 0) else "ui_bin", tr.get_center())
	if use_cursor and cursor == TRASH:
		cursor_frame(tr)

## The strip along the bottom: the item under the mouse or cursor.
func draw_item_info(it, b: Rect2) -> void:
	var x := skills_x()
	var r := Rect2(x, b.end.y - 112, b.end.x - 28 - x, 88)
	nine("ui9_slot", r, 3)
	if it == null:
		btext(r.position + Vector2(20, 52), "Point at something in your pack to read about it.", 16, MUTED)
		return
	var d: Dictionary = Data.ITEMS[it["id"]]
	var kind: String = d["kind"]
	var kinds := {"good": "Trade good", "food": "Food", "seed": "Seeds", "tool": "Tool", "furniture": "Furniture", "station": "Station kit", "keepsake": "Keepsake"}
	var name: String = game.gs.item_name(it["id"])
	var cx := r.position.x + 20
	btext(Vector2(cx, r.position.y + 34), name, 20, CREAM)
	cx += bold.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 16
	var bits: Array = [[kinds.get(kind, kind.capitalize()), MUTED]]
	if d.has("trade") and Data.TRADES.has(d["trade"]):
		bits.append(["the %s's trade" % Data.TRADES[d["trade"]].to_lower(), MUTED])
	if int(d.get("base", 0)) > 0:
		bits.append(["market price %d" % game.gs.market_price(it["id"]), COIN_INK])
	if kind == "food":
		bits.append(["eat: +%d grit" % int(d.get("grit", 0)), GOLD])
	for bt in bits:
		btext(Vector2(cx, r.position.y + 34), bt[0], 16, bt[1])
		cx += bold.get_string_size(bt[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 20
	var line := String(d.get("desc", ""))
	if line == "" and kind == "station":
		var need: Array = game.gs.building_need(it["id"])
		line = "Place it in a home or on land you own." + ("" if need.is_empty() else "  Needs %s level %d to buy." % [Data.SKILLS[need[0]]["name"], need[1]])
	if line != "":
		var cut := false
		while line.find(" ") > 0 and bold.get_string_size(line + ("..." if cut else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > r.size.x - 40:
			line = line.substr(0, line.rfind(" "))
			cut = true
		line += "..." if cut else ""
		btext(r.position + Vector2(20, 66), line, 16, CREAM)

# ------------------------------------------------------------------ the Skills page

## The 15 skills in the same trade order as everywhere else (Data.TRADES), 3 per trade.
func skill_order() -> Array:
	var out := []
	for t in Data.TRADES:
		for sk in Data.SKILLS:
			if Data.SKILLS[sk]["trade"] == t:
				out.append(sk)
	return out

func skills_x() -> float:
	return box().position.x + 28 + 184 + 28

func skill_rect(i: int) -> Rect2:
	var b := box()
	var x0 := skills_x() + 104
	var cw := floorf((b.end.x - 28 - x0) / 12) * 4
	return Rect2(x0 + (i % 3) * cw, b.position.y + 36 + (i / 3) * 72, cw, 68)

func perks_rect() -> Rect2:
	var b := box()
	return Rect2(b.position.x + 28, b.position.y + 36 + 208 + 112, 184, 48)

func draw_skills(s: Dictionary, b: Rect2) -> void:
	var p: Dictionary = s["players"].get(game.me, {})
	var mine: String = p.get("trade", "")
	if not use_cursor and hover >= 200:
		sk_cursor = hover - 200
	draw_you(s, b)
	var pts: int = game.gs.skill_points()
	var kr := perks_rect()
	if not nine("ui9_button_hot" if (hover == PERKS or sk_cursor == PERKS) else "ui9_button", kr, 3):
		pill(kr)
	btext(Vector2(kr.position.x, kr.position.y + 30), "Perks  (%d pt%s)" % [pts, "" if pts == 1 else "s"], 16, CREAM, kr.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	if use_cursor and sk_cursor == PERKS:
		cursor_frame(kr)
	# right: the 5 trades, 3 skills each
	var keys := skill_order()
	var ti := 0
	for t in Data.TRADES:
		var row := skill_rect(ti * 3)
		var ry := row.position.y
		if ti > 0:
			draw_rect(Rect2(skills_x(), ry - 4, b.end.x - 28 - skills_x(), 4), Color("dcaa6c"))
		btext(Vector2(skills_x(), ry + 30), Data.TRADES[t], 20, GOLD if t == mine else CREAM)
		if t == mine:
			btext(Vector2(skills_x(), ry + 52), "your trade", 16, MUTED)
		for j in 3:
			var i := ti * 3 + j
			var sk: String = keys[i]
			var cr := skill_rect(i)
			if i == sk_cursor:
				draw_rect(Rect2(cr.position + Vector2(0, 4), cr.size - Vector2(8, 8)), Color("dcaa6c"))
			draw_skill(sk, cr)
			if use_cursor and i == sk_cursor:
				cursor_frame(Rect2(cr.position + Vector2(0, 4), cr.size - Vector2(8, 8)).grow(-8))
		ti += 1
	draw_skill_detail(keys[sk_cursor] if sk_cursor < 15 else keys[maxi(0, Data.TRADES.keys().find(mine)) * 3], b)

## One skill: icon, name, level, and a bar of 10 levels (brass ones unlock a building).
func draw_skill(sk: String, r: Rect2) -> void:
	var d: Dictionary = Data.SKILLS[sk]
	var lv: int = game.gs.skill_level(sk)
	ui_icon("ui_skill_" + sk, r.position + Vector2(24, 34))
	btext(Vector2(r.position.x + 48, r.position.y + 28), d["name"], 16, CREAM)
	btext(Vector2(r.position.x + 48 + 160 + 4, r.position.y + 62), str(lv), 20, GOLD if lv > 0 else MUTED, 28, HORIZONTAL_ALIGNMENT_RIGHT)
	var marks := {}
	for u in d["unlocks"]:
		marks[int(u[0])] = true
	for k in 10:
		var on := k < lv
		var u := marks.has(k + 1)
		var t: Texture2D = Art.tex("ui_seg_" + ("on" if on else "off") + ("_u" if u else ""))
		var pos := Vector2(r.position.x + 48 + k * 16, r.position.y + 40)
		if t:
			# a level that unlocks a building stands taller, like a milestone
			draw_texture_rect(t, Rect2(pos - Vector2(0, t.get_height() * 4 - 20), Vector2(12, t.get_height() * 4)), false)
	# progress into the next level: a thin line under the next segment
	if lv < 10:
		var f: float = game.gs.skill_progress(sk)
		var w := floorf(12 * f / 4) * 4
		if w > 0:
			draw_rect(Rect2(r.position.x + 48 + lv * 16, r.position.y + 60, w, 4), Color("4a8a2a"))

## The strip along the bottom: what the chosen skill trains and what it unlocks.
func draw_skill_detail(sk: String, b: Rect2) -> void:
	var d: Dictionary = Data.SKILLS[sk]
	var lv: int = game.gs.skill_level(sk)
	var x := skills_x()
	var r := Rect2(x, b.end.y - 112, b.end.x - 28 - x, 88)
	nine("ui9_slot", r, 3)
	var xp: int = game.gs.skill_xp(sk)
	var head := "%s   Level %d" % [d["name"], lv]
	if lv < 10:
		head += "   %d / %d xp" % [xp, int(Data.SKILL_XP[lv + 1])]
	btext(r.position + Vector2(20, 32), head, 16, GOLD)
	btext(Vector2(r.position.x + 20 + bold.get_string_size(head, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 16, r.position.y + 32), d["text"], 16, MUTED)
	var cx := r.position.x + 20
	btext(Vector2(cx, r.position.y + 64), "Builds:", 16, CREAM)
	cx += bold.get_string_size("Builds:", HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 12
	for u in d["unlocks"]:
		var got: bool = lv >= int(u[0])
		var t := "Lv %d %s%s" % [int(u[0]), u[2], "  (open)" if got and u[1] != "" else ""]
		btext(Vector2(cx, r.position.y + 64), t, 16, Color("3a7a1a") if got else CREAM)
		cx += bold.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 24
