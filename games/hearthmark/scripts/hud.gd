extends Control
## ---------------------------------------------------------------------------
## HUD: everything drawn on top of the game: clock, coins, area name, your
## grit lantern, the hotbar, the button prompt, co-op roster and messages.
## It only reads the game; it never changes it.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const Art = preload("res://scripts/art.gd")

const SLOT := 50.0   # hotbar slot size in pixels

var game   # main.gd
var flash := 0.0        # seconds left on the "+45" next to your coins
var flash_amount := 0

func coin_flash(n: int) -> void:
	flash_amount = n if flash <= 0 else flash_amount + n
	flash = 1.6

func _process(delta: float) -> void:
	flash = maxf(0.0, flash - delta)
	queue_redraw()

func panel(r: Rect2) -> void:
	var sb: StyleBox = Art.panel_box()
	if sb:
		draw_style_box(sb, r.grow(4))
		return
	draw_rect(r, Color(0.12, 0.09, 0.07, 0.84))
	draw_rect(r, Color(0.86, 0.7, 0.45, 0.9), false, 2.0)

func text(pos: Vector2, t: String, size: int, col: Color = Color.WHITE, width: float = -1, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(ThemeDB.fallback_font, pos, t, align, width, size, col)

func text_width(t: String, size: int) -> float:
	return ThemeDB.fallback_font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x

## Where the hotbar sits on screen (also used for mouse clicks).
func hotbar_rect() -> Rect2:
	return Rect2(size.x / 2 - Data.HOTBAR * SLOT / 2, size.y - 80, Data.HOTBAR * SLOT, SLOT)

func hotbar_slot_at(pos: Vector2) -> int:
	var r := hotbar_rect()
	return int((pos.x - r.position.x) / SLOT) if r.has_point(pos) else -1

func _draw() -> void:
	if game != null and game.in_title:
		draw_logo()
		return
	if game == null or game.gs.s.is_empty():
		return
	var s: Dictionary = game.gs.s
	draw_clock(s)
	draw_area()
	draw_lantern()
	draw_hotbar(s)
	draw_prompt()
	var roster_h := draw_roster(s)
	draw_goals(s, roster_h)
	if game.in_delve():
		draw_health()
	draw_toasts()
	if game.settings_hints:
		var hint := "A act   X use   LB / RB item   Y skills   Start help   B pause" if game.using_pad else "E act   Space use   Q / R or wheel: item   K skills   H help   Esc pause"
		text(Vector2(size.x - 16 - text_width(hint, 12), size.y - 8), hint, 12, Color(1, 1, 1, 0.55))
	if s["rain"] and not game.indoors() and not game.in_delve():
		if int(s["season"]) == 3:   # winter: snow instead of rain
			for i in 110:
				var sx := fmod(i * 97.3 + game.anim * 30.0 + sin(game.anim * 1.3 + i) * 12.0, size.x)
				var sy := fmod(i * 53.7 + game.anim * (60.0 + (i % 5) * 12.0), size.y)
				draw_circle(Vector2(sx, sy), 1.5 + (i % 3) * 0.7, Color(1, 1, 1, 0.75))
		else:
			for i in 90:
				var rx := fmod(i * 97.3 + game.anim * 300.0, size.x)
				var ry := fmod(i * 53.7 + game.anim * 700.0, size.y)
				draw_line(Vector2(rx, ry), Vector2(rx - 4, ry + 14), Color(0.75, 0.85, 1.0, 0.45), 1.5)

## The title screen: the town at dusk (art/ui_title_bg.png) filling the
## screen, the logo on top, fireflies drifting over the fields.
func draw_logo() -> void:
	var bg: Texture2D = Art.tex("ui_title_bg")
	var lg: Texture2D = Art.tex("ui_logo")
	if bg and lg:
		# cover the screen, keeping the art's shape (crop the overflow)
		var sc: float = maxf(size.x / bg.get_width(), size.y / bg.get_height())
		var bs := Vector2(bg.get_width(), bg.get_height()) * sc
		draw_texture_rect(bg, Rect2((size - bs) / 2, bs), false)
		var ls := Vector2(lg.get_width(), lg.get_height()) * 3.0
		var bob := sin(game.anim * 1.2) * 2.0
		draw_texture_rect(lg, Rect2(Vector2(size.x / 2 - ls.x / 2, size.y * 0.06 + bob), ls), false)
		var sub := "A general store at the crossroads"
		var sw := text_width(sub, 20)
		var sp := Vector2(size.x / 2 - sw / 2, size.y * 0.06 + ls.y + 24)
		draw_string_outline(ThemeDB.fallback_font, sp, sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, 6, Color(0.1, 0.06, 0.14))
		text(sp, sub, 20, Color(1, 0.93, 0.8))
		# fireflies
		for i in 26:
			var fx := fmod(i * 173.3 + sin(game.anim * 0.4 + i) * 40.0 + game.anim * (6.0 + i % 4), size.x)
			var fy := size.y * 0.72 + fmod(i * 61.7, size.y * 0.26) + sin(game.anim * 0.9 + i * 1.7) * 10.0
			var on := 0.5 + 0.5 * sin(game.anim * (1.5 + (i % 5) * 0.3) + i)
			draw_circle(Vector2(fx, fy), 6.0, Color(1.0, 0.85, 0.4, 0.10 * on))
			draw_rect(Rect2(floor(fx / 2) * 2, floor(fy / 2) * 2, 3, 3), Color(1.0, 0.92, 0.55, 0.9 * on))
		return
	var font := ThemeDB.fallback_font
	var t := "Hearthmark"
	var big := 78
	var w := font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, big).x
	var p := Vector2(size.x / 2 - w / 2, size.y * 0.24)
	draw_string_outline(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, big, 12, Color(0.22, 0.13, 0.08))
	draw_string(font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, big, Color(1, 0.86, 0.5))

## Health only matters below, in the Old Town.
func draw_health() -> void:
	var hp: int = game.delve.hp
	var r := Rect2(16, 144, 260, 34)
	panel(r)
	text(Vector2(28, 167), "Health", 16)
	draw_rect(Rect2(96, 154, 166, 14), Color(0.25, 0.08, 0.08))
	draw_rect(Rect2(96, 154, 166.0 * clampf(hp / 100.0, 0, 1), 14), Color(0.85, 0.25, 0.25))

func draw_clock(s: Dictionary) -> void:
	panel(Rect2(16, 16, 260, 92))
	var m: int = s["minutes"]
	var open: bool = m >= Data.SHOP_OPEN and m < Data.SHOP_CLOSE
	var stocked := 0
	for sh in s["shelves"]:
		if sh["id"] != "":
			stocked += 1
	var store := ("Store open" if open else ("Store opens at 9 AM" if m < Data.SHOP_OPEN else "Store closed")) + "   shelves %d/%d" % [stocked, s["shelves"].size()]
	panel(Rect2(16, 112, 260, 26))
	text(Vector2(28, 131), store, 13, Color(0.7, 1, 0.6) if open and stocked > 0 else Color(1, 1, 1, 0.75))
	text(Vector2(30, 44), game.gs.date_text(), 18)
	var weather := ("   Snow" if int(s["season"]) == 3 else "   Rain") if s["rain"] else "   Clear"
	text(Vector2(30, 70), game.gs.time_text() + weather, 18, Color(1, 0.92, 0.7))
	text(Vector2(30, 96), "%d coins" % s["coins"], 18, Color(1, 0.85, 0.3))
	if flash > 0:
		var a := clampf(flash / 0.5, 0.0, 1.0)
		text(Vector2(40 + text_width("%d coins" % s["coins"], 18), 96 - (1.6 - flash) * 6), "+%d" % flash_amount, 18, Color(0.6, 1, 0.5, a))

func draw_area() -> void:
	var area: String = game.area_name
	var w := text_width(area, 18) + 32
	panel(Rect2(size.x / 2 - w / 2, 16, w, 34))
	text(Vector2(size.x / 2 - w / 2, 40), area, 18, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER)

## Grit is a lantern whose flame burns down as you work.
## The grit gauge: a brass lantern on a glass oil tube (art/ui_grit_gauge.png,
## drawn 3x). The oil level is your grit; the flame grows and shrinks with it,
## and both turn red when you're running low.
const GAUGE_S := 2.0
const GAUGE_TUBE := Rect2i(10, 30, 6, 46)   # the tube's inside, in gauge pixels
const OIL := [Color("7a3a10"), Color("b86418"), Color("e89a2a"), Color("f8c850"), Color("fff0a0")]
const OIL_LOW := [Color("5a1410"), Color("9a2a14"), Color("c8461c"), Color("e8743a"), Color("f8b080")]

func gauge_px(o: Vector2, x: float, y: float, w: float, h: float, c: Color) -> void:
	draw_rect(Rect2(o + Vector2(x, y) * GAUGE_S, Vector2(w, h) * GAUGE_S), c)

func draw_lantern() -> void:
	var g: int = game.gs.grit(game.me)
	var e := clampf(float(g) / Data.MAX_GRIT, 0.0, 1.0)
	var frame: Texture2D = Art.tex("ui_grit_gauge")
	var flame: Texture2D = Art.tex("ui_grit_flame")
	if frame and flame:
		var o := Vector2(size.x - 26 * GAUGE_S - 24, size.y - 88 * GAUGE_S - 58)
		var low := g < 30
		panel(Rect2(o.x - 10, o.y - 6, 26 * GAUGE_S + 20, 88 * GAUGE_S + 30))
		var oil: Array = OIL_LOW if low else OIL
		# warm glow around the lantern, stronger with more grit
		if e > 0.0:
			var gc := Color(1.0, 0.45, 0.2) if low else Color(1.0, 0.75, 0.35)
			var pulse := 1.0 + sin(game.anim * 5.0) * 0.04
			for i in 3:
				draw_circle(o + Vector2(13, 14) * GAUGE_S, (10.0 + 6.0 * e + i * 5.0) * GAUGE_S * pulse * 0.5, Color(gc.r, gc.g, gc.b, (0.05 + 0.07 * e) / (i + 1)))
		# dark glass behind the flame and the oil
		gauge_px(o, 8, 8, 10, 14, Color(0.11, 0.09, 0.15, 0.85))
		gauge_px(o, GAUGE_TUBE.position.x, GAUGE_TUBE.position.y, GAUGE_TUBE.size.x, GAUGE_TUBE.size.y, Color(0.1, 0.085, 0.15, 0.92))
		# the oil column: lit on the left, a bright meniscus on top
		var th := GAUGE_TUBE.size.y
		var h := int(round(th * e))
		if g > 0 and h == 0:
			h = 1
		if h > 0:
			var tx := GAUGE_TUBE.position.x
			var top := GAUGE_TUBE.end.y - h
			gauge_px(o, tx, top, 6, h, oil[2])
			gauge_px(o, tx + 1, top, 1, h, oil[3])
			gauge_px(o, tx + 4, top, 2, h, oil[1])
			gauge_px(o, tx, top, 6, 1, oil[4])
			if h > 2:
				gauge_px(o, tx, top + 1, 6, 1, oil[3])
			# two bubbles drifting up through the oil
			for b in 2:
				var span := maxi(1, h - 3)
				var by := GAUGE_TUBE.end.y - 1 - int(fmod(game.anim * (6.0 + b * 3.0) + b * 17.0, float(span)))
				if by > top + 2:
					gauge_px(o, tx + 2 + b * 2, by, 1, 1, oil[4])
		# the flame in the lantern glass
		if e > 0.0:
			var row := clampi(int(ceil(e * 6.0)) - 1, 0, 5)
			var fr := int(game.anim * 8.0) % 4
			var tint := Color(1.0, 0.75, 0.65) if low else Color.WHITE
			draw_texture_rect_region(flame, Rect2(o + Vector2(7, 5) * GAUGE_S, Vector2(12, 16) * GAUGE_S), Rect2(fr * 12, row * 16, 12, 16), tint)
		draw_texture_rect(frame, Rect2(o, Vector2(26, 88) * GAUGE_S), false)
		var label := "%d" % g if g > 0 else "Out"
		var col := Color(1.0, 0.6, 0.5) if low else Color(1.0, 0.93, 0.78)
		var lw := 26 * GAUGE_S + 20
		var ly := o.y + 88 * GAUGE_S + 16
		text(Vector2(o.x - 10 + 1, ly + 1), label, 14, Color(0, 0, 0, 0.6), lw, HORIZONTAL_ALIGNMENT_CENTER)
		text(Vector2(o.x - 10, ly), label, 14, col, lw, HORIZONTAL_ALIGNMENT_CENTER)
		return
	var c := Vector2(size.x - 64, size.y - 150)
	var metal := Color(0.35, 0.3, 0.25)
	draw_rect(Rect2(c.x - 10, c.y - 84, 20, 6), metal)
	draw_rect(Rect2(c.x - 26, c.y - 76, 52, 96), Color(0.95, 0.85, 0.55, 0.12 + 0.2 * e))
	draw_rect(Rect2(c.x - 26, c.y - 76, 52, 96), metal, false, 4.0)
	draw_rect(Rect2(c.x - 30, c.y + 20, 60, 8), metal)
	if e > 0.0:
		var fl := 6.0 + 40.0 * e + sin(game.anim * 9.0) * 2.0
		var fc := Color(1.0, 0.75, 0.25) if g >= 30 else Color(0.95, 0.4, 0.2)
		draw_circle(Vector2(c.x, c.y + 6 - fl * 0.35), fl * 0.42, Color(fc.r, fc.g, fc.b, 0.25))
		draw_colored_polygon(PackedVector2Array([Vector2(c.x - fl * 0.22, c.y + 8), Vector2(c.x, c.y + 8 - fl), Vector2(c.x + fl * 0.22, c.y + 8)]), fc)
		draw_circle(Vector2(c.x, c.y + 4), fl * 0.16, Color(1, 0.95, 0.7))
	else:
		text(Vector2(c.x - 26, c.y - 20), "out", 14, Color(0.9, 0.6, 0.5), 52, HORIZONTAL_ALIGNMENT_CENTER)
	text(Vector2(c.x - 44, c.y + 50), "Grit %d" % g, 15, Color.WHITE, 88, HORIZONTAL_ALIGNMENT_CENTER)

func draw_hotbar(s: Dictionary) -> void:
	var r := hotbar_rect()
	panel(r.grow(8))
	var inv: Array = s["inv"]
	for i in Data.HOTBAR:
		var sr := Rect2(r.position.x + i * SLOT + 2, r.position.y + 2, SLOT - 4, SLOT - 4)
		var st: Texture2D = Art.tex("ui_slot_selected" if i == game.selected else "ui_slot")
		if st:
			draw_texture_rect(st, sr.grow(1), false)
		else:
			draw_rect(sr, Color(0.3, 0.24, 0.18))
			if i == game.selected:
				draw_rect(sr.grow(2), Color(1, 0.85, 0.3), false, 3.0)
		var it = inv[i]
		if it != null:
			Art.icon(self, it["id"], sr.get_center())
			if Data.ITEMS[it["id"]]["kind"] != "tool":
				text(sr.position + Vector2(4, 44), str(it["n"]), 13)
	var sel = inv[game.selected]
	var label: String = game.gs.item_name(sel["id"]) if sel != null else "Empty hands"
	if sel != null and int(Data.ITEMS[sel["id"]].get("base", 0)) > 0:
		label += "   (market %d)" % game.gs.market_price(sel["id"])
	if sel != null and Data.ITEMS[sel["id"]]["kind"] == "food":
		label += game.buttons("  (X / Space to eat, +%d grit)" % Data.ITEMS[sel["id"]]["grit"])
	text(Vector2(r.position.x, r.position.y - 16), label, 16)

func draw_prompt() -> void:
	var prompt: String = game.buttons(game.prompt_text())
	if prompt == "":
		return
	var w := text_width(prompt, 16) + 28
	var y := hotbar_rect().position.y - 64
	panel(Rect2(size.x / 2 - w / 2, y, w, 30))
	text(Vector2(size.x / 2 - w / 2, y + 21), prompt, 16, Color.WHITE, w, HORIZONTAL_ALIGNMENT_CENTER)

## In co-op: who's here, their trade, and who's already in bed.
func draw_roster(s: Dictionary) -> float:
	var online: Array = game.online_players()
	if online.size() < 2:
		return 0.0
	var h := 16 + online.size() * 24
	panel(Rect2(size.x - 280, 16, 264, h))
	var y := 38.0
	for pid in online:
		var p: Dictionary = s["players"].get(pid, {})
		var line := "%s, %s   grit %d%s" % [pid, Data.TRADES.get(p.get("trade", ""), "?"), int(p.get("grit", 0)), "   asleep" if s["sleeping"].has(pid) else ""]
		text(Vector2(size.x - 268, y), line, 15, Color(1, 0.95, 0.8) if pid == game.me else Color.WHITE)
		y += 24
	return h + 8.0

## "First steps" for a new store, top right, until they're all done.
func draw_goals(s: Dictionary, top: float) -> void:
	var g: Dictionary = s.get("goals", {"all": true})
	if g.has("all") or game.in_delve():
		return
	var r := Rect2(size.x - 300, 16 + top, 284, 34 + Data.GOALS.size() * 22)
	panel(r)
	text(Vector2(r.position.x + 12, r.position.y + 24), "First steps", 16, Color(1, 0.85, 0.5))
	var y := r.position.y + 48
	for e in Data.GOALS:
		var done: bool = g.has(e[0])
		draw_rect(Rect2(r.position.x + 12, y - 11, 11, 11), Color(1, 1, 1, 0.7), false, 1.5)
		if done:
			draw_line(Vector2(r.position.x + 13, y - 6), Vector2(r.position.x + 17, y - 1), Color(0.6, 1, 0.5), 2)
			draw_line(Vector2(r.position.x + 17, y - 1), Vector2(r.position.x + 24, y - 13), Color(0.6, 1, 0.5), 2)
		text(Vector2(r.position.x + 30, y), e[1], 13, Color(1, 1, 1, 0.45) if done else Color.WHITE)
		y += 22

func draw_toasts() -> void:
	var y := 188.0 if game.in_delve() else 148.0
	for m in game.toasts:
		var a := clampf(m["t"], 0.0, 1.0)
		var w := text_width(m["text"], 16) + 24
		draw_rect(Rect2(16, y, w, 28), Color(0.1, 0.08, 0.06, 0.78 * a))
		text(Vector2(28, y + 20), m["text"], 16, Color(1, 1, 1, a))
		y += 32
