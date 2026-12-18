extends RefCounted
## ---------------------------------------------------------------------------
## GameState: every rule of the simulation, with no drawing and no input.
##
## All saveable data lives in one Dictionary, `s`, which is written to disk as
## JSON. Keeping it in one plain structure is what lets online co-op sync it
## later: the host owns `s` and sends changes to the other players.
##
## Map tiles are stored as "x,y" string keys so the Dictionary survives JSON.
## ---------------------------------------------------------------------------

const Data = preload("res://scripts/data.gd")
const SAVE_PATH := "user://hearthmark_save.json"
const SAVE_VERSION := 6   # 5: the new valley map (Dec 17); older saves start fresh

var s := {}                     # the whole saved game
var rng := RandomNumberGenerator.new()
## Set by main.gd. toast.call(message, player_id) shows a message to that
## player, or to everyone when player_id is "".
var toast: Callable = func(_msg, _pid = ""): pass

func _init() -> void:
	rng.randomize()

static func key(t: Vector2i) -> String:
	return "%d,%d" % [t.x, t.y]

static func unkey(k: String) -> Vector2i:
	var p := k.split(",")
	return Vector2i(int(p[0]), int(p[1]))

# ============================================================ new game / save

## Starts a new save. Players are keyed by their name, so a co-op partner who
## rejoins with the same name gets their own trade and lantern back.
func new_game(trade: String, host_name: String) -> void:
	s = {
		"version": SAVE_VERSION,
		"host": host_name,     # the player who owns this save
		"players": {},         # player name -> {name, trade, grit}; one per co-op player
		"start_trade": trade,  # the host's trade
		"owned": [],           # trades whose property the store owns (start trade + buy-outs + partners')
		"day": 1, "season": 0, "year": 1,
		"minutes": Data.DAY_START,
		"coins": Data.START_COINS,
		"stations": {},        # station key -> {type, job: item, left: minutes, by: player id, done: [items]}
		                       # built-in workplaces use their type as key ("forge"); placed ones "home|x,y"
		"placed": {},          # home ("tailor"... or "out" for outdoors) -> {"x,y": item id}
		"gifted": {},          # villager -> true once you've given them a gift today
		"seen_events": [],     # heart scenes already shown, as "villager:hearts"
		"sleeping": [],        # player ids in bed (the day ends when everyone is)
		"inv": [], "shelves": [],
		"tilled": {},          # "x,y" -> {w: watered, crop: id, age: days grown}
		"rock_hits": {},       # "x,y" -> damage so far on a quarry rock
		"rocks": {},           # "x,y" -> "ore" | "coal"   (the Eastwood quarry)
		"animals": [],         # {kind, name, fed, petted, mood, days, ready: [items]}
		"trough": 0,           # wheat waiting in the feed trough
		"market": {},          # item -> price multiplier (1.0 = normal)
		"friend": {}, "talked": {}, "bought_from": {},
		"livelihood": {},      # HIDDEN: each villager's trade health, 0-100
		"xp": {}, "skill_xp": {}, "spent_points": 0, "perks": [],
		"tools": {"hoe": 0, "can": 0, "pickaxe": 0, "sword": 0},
		"delve_best": 0,       # furthest Old Town street reached
		"gates": [],           # Old Town gates opened (street numbers)
		"requests": [],        # help wanted: {npc, item, n, reward, days}
		"chests": {},          # "home|x,y" -> [{id, n}] for each placed storage chest
		"goals": {},           # first-steps checklist: goal id -> true when done
		"courting": "",        # the villager you gave a Hearth Ribbon to
		"spouse": "",          # the villager you share the shop's home with
		"lanterns": [1],       # Old Town street lanterns relit (you can climb down to these)
		"rain": false, "event": "",
		"day_log": {"earned": 0, "sold": 0},
		"town_projects": [],          # reserved for town building
		"unlocked_areas": ["town"],   # reserved for map expansions
	}
	for i in Data.INV_SIZE:
		s["inv"].append(null)
	for i in Data.SHELVES:
		s["shelves"].append({"id": "", "n": 0, "tier": 1})
	for id in Data.ITEMS:
		s["market"][id] = 1.0
	for id in Data.NPCS:
		s["friend"][id] = 0
		s["livelihood"][id] = 70
	for t in Data.TRADES:
		s["xp"][t] = 0
	for st in ["bench", "stove", "oven", "forge", "rack"]:   # the workplaces built into the rooms
		s["stations"][st] = {"type": st, "job": "", "left": 0, "by": "", "done": []}
	add_player(host_name, host_name, trade)
	add_item("bread", 3)
	respawn_rocks()
	new_requests()

## Adds a player and their trade's starting kit. Co-op partners share the
## store, coins and pack (a joint corporation); each has their own grit.
func add_player(pid: String, pname: String, trade: String) -> void:
	if s["players"].has(pid):
		return
	s["players"][pid] = {"name": pname, "trade": trade, "grit": Data.MAX_GRIT}
	if not owns(trade):
		s["owned"].append(trade)   # a partner brings their own property into the business
	s["xp"][trade] = maxi(int(s["xp"][trade]), 200)   # you arrive trained: level 2
	var kit: Dictionary = Data.START_KITS[trade]
	for pair in kit["items"]:
		if Data.ITEMS[pair[0]]["kind"] == "tool" and count(pair[0]) > 0:
			continue
		add_item(pair[0], pair[1])
	for tool in kit["tools"]:
		s["tools"][tool] = maxi(int(s["tools"][tool]), kit["tools"][tool])
	for kind in kit["animals"]:
		add_animal(kind)

func trade_of(pid: String) -> String:
	return s["players"][pid]["trade"] if s["players"].has(pid) else s["start_trade"]

func grit(pid: String) -> int:
	return int(s["players"][pid]["grit"]) if s["players"].has(pid) else 0

func save() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(s))

static func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)

func load_save() -> bool:
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return false
	var data = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY or int(data.get("version", 1)) < SAVE_VERSION:
		return false   # saves from the very first test build are not carried over
	s = data
	# JSON stores every number as a float; turn counters back into ints
	for k in ["day", "season", "year", "minutes", "coins", "spent_points", "trough"]:
		s[k] = int(s[k])
	for pid in s["players"]:
		s["players"][pid]["grit"] = int(s["players"][pid]["grit"])
	for st in s["stations"]:
		s["stations"][st]["left"] = int(s["stations"][st]["left"])
	if not s.has("placed"):
		s["placed"] = {}
	# Old Town streets (added in build 5): fill in for older saves, ints again after JSON
	s["gates"] = (s.get("gates", []) as Array).map(func(v): return int(v))
	for id in Data.NPCS:    # villagers who moved to town since this save was made
		if not s["friend"].has(id):
			s["friend"][id] = 0
		if not s["livelihood"].has(id):
			s["livelihood"][id] = 70
	for id in Data.ITEMS:   # items added since this save was made
		if not s["market"].has(id):
			s["market"][id] = 1.0
	if not s.has("requests"):
		s["requests"] = []
	if not s.has("chests"):
		s["chests"] = {}
	if not s.has("goals"):
		s["goals"] = {"all": true}   # stores from older builds skip the first-steps list
	for k in s["chests"]:
		for st in s["chests"][k]:
			st["n"] = int(st["n"])
	for k in ["courting", "spouse"]:
		if not s.has(k):
			s[k] = ""
	for r in s["requests"]:
		for k in ["n", "reward", "days"]:
			r[k] = int(r[k])
	s["lanterns"] = (s.get("lanterns", [1]) as Array).map(func(v): return int(v))
	s["delve_best"] = int(s.get("delve_best", 0))
	if not s.has("rock_hits"):
		s["rock_hits"] = {}
	for k in s["rock_hits"]:
		s["rock_hits"][k] = int(s["rock_hits"][k])
	for it in s["inv"]:
		if it != null:
			it["n"] = int(it["n"])
	while (s["inv"] as Array).size() < Data.INV_SIZE:   # older saves had a 14-slot pack
		s["inv"].append(null)
	for sh in s["shelves"]:
		sh["n"] = int(sh["n"])
		sh["tier"] = int(sh["tier"])
	for k in s["tilled"]:
		s["tilled"][k]["age"] = int(s["tilled"][k]["age"])
	for t in s["tools"]:
		s["tools"][t] = int(s["tools"][t])
	for a in s["animals"]:
		a["mood"] = int(a["mood"])
		a["days"] = int(a["days"])
	return true

# ============================================================ inventory

func count(id: String) -> int:
	var n := 0
	for it in s["inv"]:
		if it != null and it["id"] == id:
			n += int(it["n"])
	return n

func add_item(id: String, n: int) -> bool:
	var inv: Array = s["inv"]
	for it in inv:
		if it != null and it["id"] == id:
			it["n"] = int(it["n"]) + n
			return true
	for i in inv.size():
		if inv[i] == null:
			inv[i] = {"id": id, "n": n}
			return true
	toast.call("Your pack is full.")
	return false

func remove_item(id: String, n: int) -> void:
	var inv: Array = s["inv"]
	for i in inv.size():
		var it = inv[i]
		if it != null and it["id"] == id:
			it["n"] = int(it["n"]) - n
			if int(it["n"]) <= 0:
				inv[i] = null
			return

func item_name(id: String) -> String:
	var it: Dictionary = Data.ITEMS[id]
	if it["kind"] == "tool" and int(s["tools"].get(id, 0)) > 1:
		return "Iron " + it["name"]
	return it["name"]

# ============================================================ money and market

func add_coins(n: int) -> void:
	s["coins"] = int(s["coins"]) + n
	if n > 0:
		s["day_log"]["earned"] = int(s["day_log"]["earned"]) + n

func market_price(id: String) -> int:
	var base: float = Data.ITEMS[id].get("base", 0)
	var season_mod := 1.0
	var season: int = s["season"]
	if season == 1 and id == "hat":
		season_mod = 1.25
	if season >= 2 and id in ["boots", "gloves", "coat"]:
		season_mod = 1.25
	return maxi(1, int(round(base * float(s["market"][id]) * season_mod)))

func shelf_price(sh: Dictionary) -> int:
	var id: String = sh["id"]
	var p: float = market_price(id) * Data.PRICE_TIERS[int(sh["tier"])]
	if has_perk("fine_seams") and Data.ITEMS[id].get("trade", "") == "tailor":
		p *= 1.25
	return int(round(p))

## A villager's price moves with the market, but only half as much.
func villager_price(item: String, base_price: int) -> int:
	return int(round(base_price * (0.5 + 0.5 * float(s["market"][item]))))

# ============================================================ skills

func level(trade: String) -> int:
	return mini(10, int(s["xp"].get(trade, 0)) / 100)

func skill_points() -> int:
	var total := 0
	for t in Data.TRADES:
		total += level(t)
	return total - int(s["spent_points"])

func has_perk(p: String) -> bool:
	return p in s["perks"]

## Work earns trade xp (skill points for perks) and, when a skill is named, skill xp.
func gain_xp(trade: String, n: int, skill := "") -> void:
	var before := level(trade)
	s["xp"][trade] = int(s["xp"].get(trade, 0)) + n
	if level(trade) > before:
		toast.call("%s level %d! You have a new skill point (Y or K)." % [Data.TRADES[trade], level(trade)])
	if skill != "":
		gain_skill(skill, n)

func skill_xp(skill: String) -> int:
	if not s.has("skill_xp"):
		s["skill_xp"] = {}
	return int(s["skill_xp"].get(skill, 0))

func skill_level(skill: String) -> int:
	var xp := skill_xp(skill)
	var lv := 0
	for i in Data.SKILL_XP.size():
		if xp >= int(Data.SKILL_XP[i]):
			lv = i
	return lv

## 0..1 progress toward the next level (1 at max).
func skill_progress(skill: String) -> float:
	var lv := skill_level(skill)
	if lv >= Data.SKILL_XP.size() - 1:
		return 1.0
	var a: int = Data.SKILL_XP[lv]
	var b: int = Data.SKILL_XP[lv + 1]
	return float(skill_xp(skill) - a) / float(b - a)

func gain_skill(skill: String, n: int) -> void:
	var before := skill_level(skill)
	s["skill_xp"][skill] = skill_xp(skill) + n
	var lv := skill_level(skill)
	if lv > before:
		var msg := "%s level %d!" % [Data.SKILLS[skill]["name"], lv]
		for u in Data.SKILLS[skill]["unlocks"]:
			if int(u[0]) == lv:
				msg += " Unlocked: %s." % u[2]
		toast.call(msg)

## The skill and level a building needs, or [] if it needs none.
func building_need(item: String) -> Array:
	for sk in Data.SKILLS:
		for u in Data.SKILLS[sk]["unlocks"]:
			if u[1] == item:
				return [sk, int(u[0])]
	return []

func building_unlocked(item: String) -> bool:
	var need: Array = building_need(item)
	return need.is_empty() or skill_level(need[0]) >= int(need[1])

func is_my_trade(trade: String, pid: String) -> bool:
	return trade_of(pid) == trade

## Work outside your own trade takes twice as long, and a low lantern slows you.
func job_minutes(base: int, trade: String, pid: String) -> int:
	var m := base if is_my_trade(trade, pid) else base * 2
	var g := grit(pid)
	if g <= 0:
		m *= 2
	elif g < 30:
		m = int(m * 1.5)
	return m

## Extra grit cost for work outside your trade.
func grit_cost(base: int, trade: String, pid: String) -> int:
	return base if is_my_trade(trade, pid) else base + 2

func crop_days(crop: String) -> int:
	return int(Data.CROPS[crop]["days"]) - (1 if has_perk("green_thumb") else 0)

# ============================================================ time and grit

## Work burns grit (your lantern). Grit never stops you working: a low
## lantern only makes you slower (see job_minutes and the walking speed).
func burn(pid: String, amount: int) -> void:
	var p: Dictionary = s["players"][pid]
	var g: int = p["grit"]
	var after := maxi(0, g - amount)
	p["grit"] = after
	if g >= 30 and after < 30:
		toast.call("Your lantern is burning low. Work goes slower until you eat or rest.", pid)
	elif g > 0 and after == 0:
		toast.call("Your lantern is out. Everything takes twice as long now.", pid)

func eat(id: String, pid: String) -> void:
	var g: int = Data.ITEMS[id]["grit"]
	if has_perk("hearty_portions"):
		g = int(g * 1.5)
	var p: Dictionary = s["players"][pid]
	p["grit"] = mini(Data.MAX_GRIT, int(p["grit"]) + g)
	remove_item(id, 1)
	toast.call("You ate the %s. +%d grit." % [Data.ITEMS[id]["name"], g], pid)

# ============================================================ hidden livelihood

## Selling another villager's kind of goods quietly eats into their trade.
## Nothing in the UI ever shows this number.
func hurt_trade(trade: String, n: int) -> void:
	if trade == "" or owns(trade):
		return
	for id in Data.NPCS:
		if Data.NPCS[id]["trade"] == trade:
			s["livelihood"][id] = maxi(0, int(s["livelihood"][id]) - n)

func help_villager(id: String, n: int) -> void:
	if s["livelihood"].has(id):
		s["livelihood"][id] = mini(100, int(s["livelihood"][id]) + n)

func owns(trade: String) -> bool:
	return trade in s.get("owned", [])

## True once enough trades are owned that bought-out villagers lose their homes.
func homeless_now() -> bool:
	return s.get("owned", []).size() >= Data.HOMELESS_AT

## Where a villager stands in the story: "working", "moved" (bought out) or "homeless".
func villager_status(id: String) -> String:
	if not unemployed(id):
		return "working"
	return "homeless" if homeless_now() else "moved"

## Price to buy out a villager's business. A struggling business is cheaper.
func buyout_price(trade: String) -> int:
	var owner: String = Data.PROPERTIES[trade]["owner"]
	var health: float = float(s["livelihood"].get(owner, 70)) / 100.0
	return int(round(Data.BUYOUT_BASE * (0.6 + 0.6 * health) / 50.0)) * 50

func player_trades() -> Array:
	var out := []
	for pid in s.get("players", {}):
		out.append(s["players"][pid]["trade"])
	return out

## A villager whose property the store owns no longer runs their business.
func unemployed(id: String) -> bool:
	return Data.NPCS[id]["trade"] != "" and owns(Data.NPCS[id]["trade"])

# ============================================================ stations

## Starts a crafting job. The station works on its own while you do other
## things; collect the result when it's done.
func station_type(key: String) -> String:
	return s["stations"][key].get("type", key) if s["stations"].has(key) else key

func start_job(key: String, recipe: Dictionary, pid: String) -> bool:
	var st: Dictionary = s["stations"][key]
	var station := station_type(key)
	if st["job"] != "":
		return false
	var saved := false
	for m in recipe["needs"]:
		var n: int = recipe["needs"][m]
		if has_perk("thrifty_cuts") and station == "bench" and not saved and rng.randf() < 0.2:
			n -= 1
			saved = true
		if n > 0:
			remove_item(m, n)
	var mins := job_minutes(int(recipe["minutes"]), Data.STATIONS[station]["trade"], pid)
	if (has_perk("quick_stitch") and station == "bench") or (has_perk("hot_forge") and station == "forge"):
		mins = maxi(10, mins / 2)
	st["job"] = recipe["id"]
	st["left"] = mins
	st["by"] = pid
	burn(pid, grit_cost(4, Data.STATIONS[station]["trade"], pid))
	gain_xp(Data.STATIONS[station]["trade"], 20, Data.SKILL_OF_RECIPE.get(recipe["id"], Data.SKILL_OF_STATION.get(station, "")))
	if saved:
		toast.call("Thrifty cuts: you saved some material.", pid)
	return true

## Runs every game minute.
func tick_stations() -> void:
	for name in s["stations"]:
		var st: Dictionary = s["stations"][name]
		if st["job"] == "":
			continue
		st["left"] = int(st["left"]) - 1
		if int(st["left"]) <= 0:
			finish_job(name)

func finish_job(name: String) -> void:
	var st: Dictionary = s["stations"][name]
	var type := station_type(name)
	st["done"].append(st["job"])
	if type in ["stove", "oven"] and has_perk("batch_cooking") and rng.randf() < 0.25:
		st["done"].append(st["job"])
	toast.call("The %s finished: %s." % [Data.STATIONS[type]["name"].to_lower(), Data.ITEMS[st["job"]]["name"]], "")
	st["job"] = ""
	st["left"] = 0

# ============================================================ homes and placed things

## The home with the counter and shelves: the host's starting property.
func shop_home() -> String:
	return s["start_trade"]

## What's placed on tile t in a home ("out" = outdoors), or "".
func placed_at(home: String, t: Vector2i) -> String:
	return s["placed"].get(home, {}).get(key(t), "")

func place(home: String, t: Vector2i, id: String) -> void:
	if not s["placed"].has(home):
		s["placed"][home] = {}
	s["placed"][home][key(t)] = id
	if Data.ITEMS[id]["kind"] == "station":
		s["stations"][home + "|" + key(t)] = {"type": id, "job": "", "left": 0, "by": "", "done": []}

func unplace(home: String, t: Vector2i) -> void:
	s["placed"][home].erase(key(t))
	s["stations"].erase(home + "|" + key(t))

# ============================================================ seasons and festivals

func in_season(crop: String) -> bool:
	return int(s["season"]) in Data.CROPS[crop]["seasons"]

## Today's festival, or an empty Dictionary.
func festival_today() -> Dictionary:
	return Data.FESTIVALS[int(s["season"])] if int(s["day"]) == Data.FESTIVAL_DAY else {}

func is_birthday(id: String) -> bool:
	var b: Array = Data.NPCS[id]["birthday"]
	return int(b[0]) == int(s["season"]) and int(b[1]) == int(s["day"])

# ============================================================ animals

func add_animal(kind: String) -> void:
	var used := []
	for a in s["animals"]:
		used.append(a["name"])
	var aname: String = kind.capitalize()
	for n in Data.ANIMAL_NAMES:
		if not n in used:
			aname = n
			break
	s["animals"].append({"kind": kind, "name": aname, "fed": false, "petted": false, "mood": 50, "days": 0, "ready": []})

# ============================================================ the Eastwood quarry

const QUARRY := Rect2i(150, 59, 26, 17)   # keep in step with world.gd QUARRY_RECT

## True on the quarry's floor: an oval in QUARRY with a wobbly rim (world.gd
## digs the same shape).
static func in_pit(t: Vector2i) -> bool:
	var c := Vector2(t.x + 0.5, t.y + 0.5) - Vector2(QUARRY.get_center())
	var e := Vector2(QUARRY.size) / 2.0
	return (c.x * c.x) / (e.x * e.x) + (c.y * c.y) / (e.y * e.y) <= 1.0 + 0.12 * sin(t.x * 0.9 + t.y * 0.5)

## The pit's rim and the ramp down from the road stay clear of rocks.
static func in_pit_edge(t: Vector2i) -> bool:
	for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		if not in_pit(t + d):
			return true
	return t.x >= 159 and t.x <= 161 and t.y <= 62

func respawn_rocks() -> void:
	var rocks: Dictionary = s["rocks"]
	var tries := 0
	while rocks.size() < 26 and tries < 400:
		tries += 1
		var t := Vector2i(rng.randi_range(QUARRY.position.x, QUARRY.end.x - 1), rng.randi_range(QUARRY.position.y, QUARRY.end.y - 1))
		if in_pit(t) and not in_pit_edge(t) and not rocks.has(key(t)) and t != Vector2i(160, 59):
			rocks[key(t)] = "coal" if rng.randf() < 0.3 else "ore"

# ============================================================ days

## Morning set-up: weather, market moves, events, animals.
func start_day() -> void:
	s["minutes"] = Data.DAY_START
	s["sleeping"] = []
	s["talked"] = {}
	s["bought_from"] = {}
	s["gifted"] = {}
	s["day_log"] = {"earned": 0, "sold": 0}
	s["rain"] = rng.randf() < 0.2
	if s["rain"]:
		for k in s["tilled"]:
			s["tilled"][k]["w"] = true
	for id in s["market"]:
		var m: float = s["market"][id]
		m = lerpf(m, 1.0, 0.3) + rng.randf_range(-0.08, 0.08)
		s["market"][id] = clampf(m, 0.5, 1.7)
	s["event"] = ""
	if rng.randf() < 0.2:
		var ev: Dictionary = Data.EVENTS[rng.randi_range(0, Data.EVENTS.size() - 1)]
		s["event"] = ev["text"]
		for id in ev["items"]:
			s["market"][id] = clampf(float(s["market"][id]) + ev["items"][id], 0.5, 1.7)
		toast.call(ev["text"])
	var fest := festival_today()
	if not fest.is_empty():
		for id in fest["items"]:
			s["market"][id] = clampf(float(s["market"][id]) + fest["items"][id], 0.5, 1.8)
	new_requests()

## Help wanted: old requests lapse, and up to two villagers post new ones.
func new_requests() -> void:
	var keep := []
	for r in s["requests"]:
		r["days"] = int(r["days"]) - 1
		if int(r["days"]) > 0:
			keep.append(r)
	s["requests"] = keep
	var asking := keep.map(func(r): return r["npc"])
	var who := Data.REQUEST_WANTS.keys().filter(func(id): return not asking.has(id) and villager_status(id) != "homeless")
	for i in Data.REQUESTS_PER_DAY:
		if who.is_empty() or s["requests"].size() >= 4:
			break
		var npc: String = who.pop_at(rng.randi_range(0, who.size() - 1))
		var wants: Array = Data.REQUEST_WANTS[npc]
		var item: String = wants[rng.randi_range(0, wants.size() - 1)]
		var base: int = Data.ITEMS[item].get("base", 50)
		var n := rng.randi_range(3, 6) if base < 60 else (rng.randi_range(2, 3) if base < 150 else 1)
		var reward := int(round(market_price(item) * n * Data.REQUEST_BONUS / 5.0)) * 5
		s["requests"].append({"npc": npc, "item": item, "n": n, "reward": reward, "days": Data.REQUEST_DAYS})

## Ticks off a first-steps goal.
func goal(id: String) -> void:
	var g: Dictionary = s["goals"]
	if g.has("all") or g.has(id):
		return
	g[id] = true
	var left := 0
	for e in Data.GOALS:
		if not g.has(e[0]):
			left += 1
	if left == 0:
		g["all"] = true
		toast.call("First steps done. The rest of Hearthmark is yours to figure out.")
	else:
		for e in Data.GOALS:
			if e[0] == id:
				toast.call("Done: %s." % e[1].to_lower())

func request_for(npc: String) -> int:
	for i in s["requests"].size():
		if s["requests"][i]["npc"] == npc:
			return i
	return -1

## Overnight: crops grow, animals eat and produce, villagers' trades recover.
## Returns lines for the end-of-day summary.
func end_day() -> Array:
	var lines := []
	for k in s["tilled"]:
		var c: Dictionary = s["tilled"][k]
		if c["w"] and c["crop"] != "" and in_season(c["crop"]):
			c["age"] = int(c["age"]) + 1
		c["w"] = false
	var made := 0
	for a in s["animals"]:
		var fed := false
		if int(s["trough"]) > 0:
			s["trough"] = int(s["trough"]) - 1
			fed = true
		a["mood"] = clampi(int(a["mood"]) + (5 if fed else -10) + (8 if a["petted"] else -3), 0, 100)
		a["days"] = int(a["days"]) + 1
		a["petted"] = false
		var info: Dictionary = Data.ANIMALS[a["kind"]]
		var produces := fed or rng.randf() < (0.8 if has_perk("good_grazing") else 0.35)
		if produces and int(a["days"]) % int(info["every"]) == 0:
			var n := 2 if has_perk("gentle_hands") and int(a["mood"]) > 80 and rng.randf() < 0.3 else 1
			for i in n:
				a["ready"].append(info["product"])
			made += n
			if info["extra"] != "" and int(a["days"]) % int(info["extra_every"]) == 0:
				a["ready"].append(info["extra"])
	if s["animals"].size() > 0:
		lines.append("Your animals made %d goods overnight. %d wheat left in the trough." % [made, s["trough"]])
	for id in s["livelihood"]:
		help_villager(id, 1)
	for name in s["stations"]:
		if s["stations"][name]["job"] != "":
			finish_job(name)
	respawn_rocks()
	s["day"] = int(s["day"]) + 1
	if int(s["day"]) > Data.SEASON_DAYS:
		s["day"] = 1
		s["season"] = int(s["season"]) + 1
		if int(s["season"]) > 3:
			s["season"] = 0
			s["year"] = int(s["year"]) + 1
		lines.append("A new season begins: %s." % Data.SEASONS[s["season"]])
		var withered := 0
		for k in s["tilled"]:
			var c: Dictionary = s["tilled"][k]
			if c["crop"] != "" and not in_season(c["crop"]) and not Data.CROPS[c["crop"]].get("perennial", false):
				c["crop"] = ""
				c["age"] = 0
				withered += 1
		if withered > 0:
			lines.append("%d crops withered: they don't grow in %s. (Perennials like rhubarb and berry bushes just rest.)" % [withered, Data.SEASONS[s["season"]]])
	return lines

# ============================================================ text helpers

func date_text() -> String:
	return "%s %d, Year %d" % [Data.SEASONS[s["season"]], s["day"], s["year"]]

func time_text() -> String:
	var m: int = s["minutes"]
	var h := (m / 60) % 24
	var mm := (m % 60) / 10 * 10
	var h12 := h % 12
	if h12 == 0:
		h12 = 12
	return "%d:%02d %s" % [h12, mm, "AM" if h < 12 else "PM"]
