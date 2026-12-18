extends Control
## ---------------------------------------------------------------------------
## HUD: everything drawn on top of the game: clock, coins, area name, your
## grit lantern, the hotbar, the button prompt, co-op roster and messages.
## It only reads the game; it never changes it.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const Art = preload("res://scripts/art.gd")

const SLOT := 52.0   # hotbar slot size in pixels
const GAP := 4.0     # space between hotbar slots

var game   # main.gd
var flash := 0.0        # seconds left on the "+45" next to your coins
var flash_amount := 0

func coin_flash(n: int) -> void:
	flash_amount = n if flash <= 0 else flash_amount + n
	flash = 1.6

func _process(delta: float) -> void:
	flash = maxf(0.0, flash - delta)
	queue_redraw()

## The look of every HUD box (Dec 17 redesign): a soft, rounded, warm-dark
## card with a thin brass edge and a drop shadow. Change the colours here.
const CARD_BG := Color(0.11, 0.085, 0.075, 0.88)
const CARD_EDGE := Color(0.83, 0.66, 0.42, 0.85)
const GOLD := Color(1.0, 0.84, 0.45)
const CREAM := Color(1.0, 0.96, 0.88)
const MUTED := Color(1.0, 0.94, 0.85, 0.62)
var _cards := {}
var bold: Font = load("res://fonts/Nunito-ExtraBold.ttf")

func card_style(radius: int, alpha := 1.0) -> StyleBoxFlat:
	var key := "%d_%.2f" % [radius, alpha]
	if not _cards.has(key):
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(CARD_BG.r, CARD_BG.g, CARD_BG.b, CARD_BG.a * alpha)
		sb.border_color = Color(CARD_EDGE.r, CARD_EDGE.g, CARD_EDGE.b, CARD_EDGE.a * alpha)
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(radius)
		sb.shadow_color = Color(0, 0, 0, 0.32 * alpha)
		sb.shadow_size = 6
		sb.shadow_offset = Vector2(0, 3)
		sb.anti_aliasing = true
		_cards[key] = sb
	return _cards[key]

## Every HUD box is pixel art now (tools/art/hud3.py, Dec 18): a 9-slice
## texture drawn at 2 screen pixels per art pixel. The edges are one colour
## along their length, so stretching them never smears a pattern.
const UI_S := 2.0
func nine(name: String, r: Rect2, m: int, alpha := 1.0) -> bool:
	var t: Texture2D = Art.tex(name)
	if t == null:
		return false
	r = Rect2(r.position.round(), (r.size / UI_S).round() * UI_S)
	var tw := float(t.get_width())
	var th := float(t.get_height())
	var ms := m * UI_S
	var xs := [0.0, m, tw - m, tw]
	var ys := [0.0, m, th - m, th]
	var dx := [r.position.x, r.position.x + ms, r.end.x - ms, r.end.x]
	var dy := [r.position.y, r.position.y + ms, r.end.y - ms, r.end.y]
	var col := Color(1, 1, 1, alpha)
	for j in 3:
		for i in 3:
			var src := Rect2(xs[i], ys[j], xs[i + 1] - xs[i], ys[j + 1] - ys[j])
			var dst := Rect2(dx[i], dy[j], dx[i + 1] - dx[i], dy[j + 1] - dy[j])
			if dst.size.x > 0 and dst.size.y > 0:
				draw_texture_rect_region(t, dst, src, col)
	return true

## A small HUD icon (hud3.py) centred on c, at the HUD's pixel scale.
func ui_icon(name: String, c: Vector2, alpha := 1.0) -> void:
	var t: Texture2D = Art.tex(name)
	if t:
		var sz := Vector2(t.get_width(), t.get_height()) * UI_S
		draw_texture_rect(t, Rect2((c - sz / 2).round(), sz), false, Color(1, 1, 1, alpha))

func panel(r: Rect2, radius := 12, alpha := 1.0) -> void:
	if nine("ui9_panel", r, 6, alpha):
		return
	draw_style_box(card_style(radius, alpha), r)

## A one-line box (prompts, toasts, the area name).
func pill(r: Rect2, alpha := 1.0) -> void:
	if nine("ui9_pill", r, 3, alpha):
		return
	panel(r, int(r.size.y / 2), alpha)

## Text with a soft dark outline so it reads on any background.
func btext(pos: Vector2, t: String, sz: int, col: Color = CREAM, width: float = -1, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string_outline(bold, pos, t, align, width, sz, 4, Color(0.05, 0.03, 0.02, 0.55 * col.a))
	draw_string(bold, pos, t, align, width, sz, col)

func text(pos: Vector2, t: String, size: int, col: Color = Color.WHITE, width: float = -1, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_string(ThemeDB.fallback_font, pos, t, align, width, size, col)

func text_width(t: String, size: int) -> float:
	return ThemeDB.fallback_font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x

## Where the hotbar sits on screen (also used for mouse clicks).
func hotbar_rect() -> Rect2:
	var w := Data.HOTBAR * (SLOT + GAP) - GAP
	return Rect2(size.x / 2 - w / 2, size.y - SLOT - 22, w, SLOT)

func hotbar_slot_at(pos: Vector2) -> int:
	var r := hotbar_rect()
	return int((pos.x - r.position.x) / (SLOT + GAP)) if r.has_point(pos) else -1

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
	var packed: bool = game.pack != null and game.pack.visible
	if not packed:
		draw_hotbar(s)
		draw_prompt()
	var roster_h := draw_roster(s)
	if not packed:
		draw_goals(s, roster_h)
	if game.in_delve():
		draw_health()
	draw_toasts()
	if game.settings_hints:
		var hint: Array = ["A act   X use   LB / RB item   Back pack", "Y skills   R3 map   Start help   B pause"] if game.using_pad else ["E act   Space use   Q / R item   I pack", "K skills   M map   H help   Esc pause"]
		if not packed:
			btext(Vector2(16, size.y - 28), hint[0], 12, Color(1, 0.96, 0.88, 0.55))
			btext(Vector2(16, size.y - 11), hint[1], 12, Color(1, 0.96, 0.88, 0.55))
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
	var r := Rect2(16, 166, 236, 34)
	pill(r)
	btext(Vector2(32, 189), "Health", 14, CREAM)
	var bar := Rect2(96, 177, 140, 12)
	var bg := StyleBoxFlat.new()
	bg.set_corner_radius_all(6)
	bg.bg_color = Color(0.25, 0.08, 0.08)
	bg.anti_aliasing = true
	draw_style_box(bg, bar)
	var fg := bg.duplicate()
	fg.bg_color = Color(0.9, 0.3, 0.28)
	draw_style_box(fg, Rect2(bar.position, Vector2(bar.size.x * clampf(hp / 100.0, 0, 1), bar.size.y)))

func draw_clock(s: Dictionary) -> void:
	var r := Rect2(16, 16, 236, 112)
	panel(r, 14)
	var m: int = s["minutes"]
	# date line: a little season dot, then "Spring 1  ·  Year 1"
	var season := int(s["season"])
	var scol: Color = [Color(0.55, 0.85, 0.45), Color(1.0, 0.78, 0.3), Color(0.95, 0.5, 0.2), Color(0.7, 0.85, 1.0)][season]
	if Art.tex("ui_season_0"):
		ui_icon("ui_season_%d" % season, Vector2(34, 37))
	else:
		draw_circle(Vector2(34, 37), 6, scol)
	btext(Vector2(48, 43), "%s %d" % [Data.SEASONS[season], s["day"]], 17, CREAM)
	btext(Vector2(48, 43), "Year %d" % s["year"], 13, MUTED, r.size.x - 46, HORIZONTAL_ALIGNMENT_RIGHT)
	# big time, with a weather glyph
	btext(Vector2(28, 78), game.gs.time_text(), 26, GOLD)
	weather_icon(Vector2(r.end.x - 30, 68), s)
	# coins
	draw_rect(Rect2(26, 90, r.size.x - 20, 2), Color(0.1, 0.06, 0.04, 0.6))
	coin_icon(Vector2(36, 108))
	btext(Vector2(50, 114), "%d" % s["coins"], 17, Color(1, 0.88, 0.4))
	if flash > 0:
		var a: float = clampf(flash / 0.5, 0.0, 1.0)
		btext(Vector2(58 + bold.get_string_size("%d" % s["coins"], HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x, 114 - (1.6 - flash) * 6), "+%d" % flash_amount, 16, Color(0.6, 1, 0.5, a))
	# store status pill under the card
	var open: bool = m >= Data.SHOP_OPEN and m < Data.SHOP_CLOSE
	var stocked := 0
	for sh in s["shelves"]:
		if sh["id"] != "":
			stocked += 1
	var store := ("Store open" if open else ("Opens 9 AM" if m < Data.SHOP_OPEN else "Store closed")) + "  ·  shelves %d/%d" % [stocked, s["shelves"].size()]
	var pr := Rect2(16, 134, 236, 26)
	pill(pr, 0.9)
	draw_rect(Rect2(28, 143, 8, 8), Color("1a0f0a"))
	draw_rect(Rect2(30, 145, 4, 4), Color(0.55, 0.95, 0.45) if open else Color(0.9, 0.45, 0.35))
	btext(Vector2(42, 152), store, 13, CREAM if open else MUTED)

func coin_icon(c: Vector2) -> void:
	if Art.tex("ui_coin"):
		ui_icon("ui_coin", c)
		return
	draw_circle(c, 7, Color(0.6, 0.38, 0.08))
	draw_circle(c + Vector2(0, -0.5), 6, Color(1.0, 0.78, 0.25))
	draw_circle(c + Vector2(-1.5, -2), 2.2, Color(1, 0.95, 0.7, 0.8))

func weather_icon(c: Vector2, s: Dictionary) -> void:
	if Art.tex("ui_sun"):
		var night: bool = int(s["minutes"]) >= 1140 or int(s["minutes"]) < 360
		var n := "ui_moon" if night else "ui_sun"
		if s["rain"]:
			n = "ui_snow" if int(s["season"]) == 3 else "ui_rain"
		ui_icon(n, c)
		return
	if not s["rain"]:
		var night: bool = int(s["minutes"]) >= 1140 or int(s["minutes"]) < 360
		if night:
			draw_circle(c, 9, Color(0.95, 0.92, 0.75))
			draw_circle(c + Vector2(4, -3), 8, CARD_BG.lerp(Color(0.11, 0.085, 0.075), 0.0))
		else:
			for i in 8:
				var a: float = TAU * i / 8.0 + game.anim * 0.3
				draw_line(c + Vector2(cos(a), sin(a)) * 11, c + Vector2(cos(a), sin(a)) * 14, Color(1, 0.82, 0.3), 2.0, true)
			draw_circle(c, 8, Color(1, 0.8, 0.28))
			draw_circle(c + Vector2(-2, -2), 3, Color(1, 0.95, 0.7, 0.7))
		return
	var cloud := Color(0.86, 0.88, 0.94)
	draw_circle(c + Vector2(-6, 0), 6, cloud)
	draw_circle(c + Vector2(1, -4), 8, cloud)
	draw_circle(c + Vector2(8, 1), 5, cloud)
	draw_rect(Rect2(c.x - 6, c.y, 14, 6), cloud)
	var snow: bool = int(s["season"]) == 3
	for i in 3:
		var p := c + Vector2(-5 + i * 6, 11 + fmod(game.anim * 12.0 + i * 3.0, 6.0))
		if snow:
			draw_circle(p, 1.6, Color.WHITE)
		else:
			draw_line(p, p + Vector2(-1.5, 4), Color(0.55, 0.75, 1.0), 1.5, true)

## The area name: a small pill at the top that shows when you enter a new
## place and fades away after a few seconds.
var _area := ""
var _area_t := 0.0
func draw_area() -> void:
	var area: String = game.area_name
	if area != _area:
		_area = area
		_area_t = 3.5
	_area_t = maxf(0.0, _area_t - get_process_delta_time())
	if _area_t <= 0.0:
		return
	var a: float = clampf(_area_t / 0.8, 0.0, 1.0)
	var w := bold.get_string_size(area, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x + 40
	pill(Rect2(size.x / 2 - w / 2, 18, w, 36), a)
	btext(Vector2(size.x / 2 - w / 2, 43), area, 18, Color(CREAM.r, CREAM.g, CREAM.b, a), w, HORIZONTAL_ALIGNMENT_CENTER)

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
	panel(r.grow(10), 16)
	var inv: Array = s["inv"]
	const KEYS := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="]
	for i in Data.HOTBAR:
		var sel: bool = i == game.selected
		var sr := Rect2(r.position.x + i * (SLOT + GAP), r.position.y, SLOT, SLOT)
		if sel:
			sr = sr.grow(2)
			sr.position.y -= 4
		draw_slot(sr, sel)
		var it = inv[i]
		if it != null:
			Art.icon(self, it["id"], sr.get_center() + Vector2(0, 1))
			if Data.ITEMS[it["id"]]["kind"] != "tool" and int(it["n"]) > 1:
				btext(Vector2(sr.position.x, sr.end.y - 5), str(it["n"]), 13, CREAM, sr.size.x - 5, HORIZONTAL_ALIGNMENT_RIGHT)
		if not game.using_pad:
			draw_string(bold, sr.position + Vector2(5, 13), KEYS[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(1, 0.94, 0.85, 0.35))
	var sel = inv[game.selected]
	if sel == null:
		return
	var label: String = game.gs.item_name(sel["id"])
	var extra := ""
	if int(Data.ITEMS[sel["id"]].get("base", 0)) > 0:
		extra = "market %d" % game.gs.market_price(sel["id"])
	if Data.ITEMS[sel["id"]]["kind"] == "food":
		extra += game.buttons("   X / Space: eat (+%d grit)" % Data.ITEMS[sel["id"]]["grit"])
	var w := bold.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + (bold.get_string_size(extra, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 14 if extra != "" else 0.0) + 32
	var pr := Rect2(size.x / 2 - w / 2, r.position.y - 50, w, 28)
	pill(pr, 0.92)
	btext(Vector2(pr.position.x + 16, pr.position.y + 19), label, 15, GOLD)
	if extra != "":
		btext(Vector2(pr.position.x + 30 + bold.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x, pr.position.y + 19), extra, 12, MUTED)

## One item slot: a soft inset square; the selected one glows gold.
func draw_slot(sr: Rect2, sel: bool, hover := false) -> void:
	if nine("ui9_slot_sel" if sel else "ui9_slot", sr, 3):
		if hover and not sel:
			draw_rect(sr.grow(-6), Color(1, 0.9, 0.7, 0.08))
		return
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.24, 0.19, 0.15, 0.95) if not sel else Color(0.36, 0.28, 0.18, 0.98)
	sb.set_corner_radius_all(9)
	draw_style_box(sb, sr)

func draw_prompt() -> void:
	var prompt: String = game.buttons(game.prompt_text())
	if prompt == "":
		return
	var w := bold.get_string_size(prompt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 36
	var sel_named: bool = game.gs.s["inv"][game.selected] != null
	var y := hotbar_rect().position.y - (92 if sel_named else 52)
	pill(Rect2(size.x / 2 - w / 2, y, w, 30))
	btext(Vector2(size.x / 2 - w / 2, y + 21), prompt, 15, CREAM, w, HORIZONTAL_ALIGNMENT_CENTER)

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
	var r := Rect2(size.x - 292, 16 + top, 276, 44 + Data.GOALS.size() * 24)
	panel(r, 14)
	btext(Vector2(r.position.x + 16, r.position.y + 28), "First steps", 16, GOLD)
	var y := r.position.y + 54
	for e in Data.GOALS:
		var done: bool = g.has(e[0])
		var box := Rect2(r.position.x + 16, y - 13, 14, 14)
		if Art.tex("ui_check_on"):
			ui_icon("ui_check_on" if done else "ui_check_off", box.get_center())
		else:
			_old_check(box, done)
		var label: String = e[1]
		if e[0] == "make":
			label = Data.GOAL_MAKE.get(game.gs.trade_of(game.me), label)
		label = Data.GOAL_HINT.get(e[0], label)
		btext(Vector2(r.position.x + 38, y), label, 13, MUTED if done else CREAM)
		y += 24

func _old_check(box: Rect2, done: bool) -> void:
	var sb := StyleBoxFlat.new()
	sb.set_corner_radius_all(4)
	sb.anti_aliasing = true
	sb.bg_color = Color(0.45, 0.75, 0.35) if done else Color(0, 0, 0, 0.25)
	sb.set_border_width_all(0 if done else 2)
	sb.border_color = Color(1, 0.94, 0.85, 0.5)
	draw_style_box(sb, box)
	if done:
		draw_polyline(PackedVector2Array([box.position + Vector2(3, 7), box.position + Vector2(6, 10), box.position + Vector2(11, 3)]), Color.WHITE, 2.0, true)

func draw_toasts() -> void:
	var y := 210.0 if game.in_delve() else 170.0
	for m in game.toasts:
		var a: float = clampf(m["t"], 0.0, 1.0)
		var w := bold.get_string_size(m["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 32
		pill(Rect2(16, y, w, 28), a * 0.95)
		btext(Vector2(32, y + 19), m["text"], 14, Color(CREAM.r, CREAM.g, CREAM.b, a))
		y += 34
