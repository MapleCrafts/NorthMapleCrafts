extends RefCounted
## ---------------------------------------------------------------------------
## Town: every building in the valley, who lives or works in it, and the room
## you walk into through its door.
##
## Each entry:
##   id       - the room's id. The five trade properties use their trade name
##              ("cook", "tailor"...), so owning a trade = owning that room.
##   name     - shown on the hanging sign by the door
##   rect     - footprint on the outdoor map (tiles; the door is on the bottom row)
##   door     - the door tile (on the bottom row of rect)
##   room     - the interior size in tiles, walls included
##   kind     - what the room is: "inn", "shop", "work", "home", "school"...
##   open     - [from, to] in minutes when visitors may walk in ([] = always)
##   wall, roof - stand-in colours (art/building_<name>.png wins)
##
## The outdoor map is drawn in world.gd; the rooms are laid out off the map to
## the right (x 226 and up), one slot each, and furnished by world.gd too.
## To add a building: add an entry here, give it art (tools/art/cottages.py),
## and point a villager's home or work at its id in routines.gd.
## ---------------------------------------------------------------------------

const BUILDINGS := [
	# --- the five trade properties (you can buy these)
	{"id": "cook", "name": "The Lantern", "rect": Rect2i(56, 39, 11, 8), "door": Vector2i(61, 46), "room": Vector2i(26, 16), "kind": "inn",
		"open": [], "wall": Color(0.68, 0.52, 0.32), "roof": Color(0.52, 0.3, 0.16)},
	{"id": "tailor", "name": "Varga Tailoring", "rect": Rect2i(108, 44, 8, 7), "door": Vector2i(111, 50), "room": Vector2i(22, 15), "kind": "shop",
		"open": [480, 1080], "wall": Color(0.74, 0.58, 0.62), "roof": Color(0.48, 0.26, 0.42)},
	{"id": "smith", "name": "Strand Smithy", "rect": Rect2i(150, 40, 8, 7), "door": Vector2i(153, 46), "room": Vector2i(22, 15), "kind": "shop",
		"open": [420, 1080], "wall": Color(0.45, 0.44, 0.46), "roof": Color(0.28, 0.28, 0.32)},
	{"id": "rancher", "name": "Whitlock Barn", "rect": Rect2i(28, 36, 10, 8), "door": Vector2i(33, 43), "room": Vector2i(22, 15), "kind": "shop",
		"open": [360, 1140], "wall": Color(0.62, 0.26, 0.2), "roof": Color(0.38, 0.32, 0.3)},
	{"id": "farmer", "name": "Ostby House", "rect": Rect2i(17, 62, 7, 7), "door": Vector2i(20, 68), "room": Vector2i(22, 15), "kind": "shop",
		"open": [360, 1140], "wall": Color(0.74, 0.64, 0.48), "roof": Color(0.42, 0.36, 0.26)},
	# --- round the square
	{"id": "apothecary", "name": "Marlow Apothecary", "rect": Rect2i(73, 39, 6, 6), "door": Vector2i(75, 44), "room": Vector2i(16, 12), "kind": "shop",
		"open": [540, 1080], "wall": Color(0.3, 0.28, 0.34), "roof": Color(0.22, 0.2, 0.26)},
	{"id": "office", "name": "Gilt & Company", "rect": Rect2i(87, 39, 5, 6), "door": Vector2i(89, 44), "room": Vector2i(14, 11), "kind": "office",
		"open": [540, 1020], "wall": Color(0.8, 0.78, 0.72), "roof": Color(0.25, 0.3, 0.36)},
	{"id": "lodge", "name": "Keeper's Lodge", "rect": Rect2i(93, 40, 5, 5), "door": Vector2i(95, 44), "room": Vector2i(14, 11), "kind": "home",
		"open": [480, 1200], "wall": Color(0.55, 0.52, 0.48), "roof": Color(0.3, 0.36, 0.28)},
	# --- Hollyhock Lane
	{"id": "bram", "name": "Tolliver Cottage", "rect": Rect2i(66, 27, 5, 6), "door": Vector2i(68, 32), "room": Vector2i(14, 11), "kind": "home",
		"open": [600, 1080], "wall": Color(0.72, 0.6, 0.44), "roof": Color(0.4, 0.3, 0.22)},
	{"id": "junie", "name": "Hollyhock Cottage", "rect": Rect2i(73, 27, 5, 6), "door": Vector2i(75, 32), "room": Vector2i(14, 11), "kind": "home",
		"open": [1020, 1260], "wall": Color(0.84, 0.8, 0.7), "roof": Color(0.5, 0.28, 0.26)},
	{"id": "rook", "name": "Rook Cottage", "rect": Rect2i(89, 27, 6, 6), "door": Vector2i(91, 32), "room": Vector2i(16, 11), "kind": "home",
		"open": [480, 1200], "wall": Color(0.6, 0.58, 0.52), "roof": Color(0.32, 0.34, 0.38)},
	{"id": "surgery", "name": "Pryor Surgery", "rect": Rect2i(98, 26, 8, 7), "door": Vector2i(101, 32), "room": Vector2i(20, 13), "kind": "surgery",
		"open": [480, 1080], "wall": Color(0.86, 0.86, 0.82), "roof": Color(0.3, 0.38, 0.42)},
	# --- School Lane
	{"id": "school", "name": "Schoolhouse", "rect": Rect2i(80, 15, 7, 6), "door": Vector2i(83, 20), "room": Vector2i(20, 13), "kind": "school",
		"open": [450, 1020], "wall": Color(0.78, 0.74, 0.66), "roof": Color(0.3, 0.36, 0.48)},
	{"id": "reeve", "name": "Reeve's House", "rect": Rect2i(100, 15, 7, 6), "door": Vector2i(103, 20), "room": Vector2i(18, 12), "kind": "home",
		"open": [480, 1140], "wall": Color(0.7, 0.64, 0.52), "roof": Color(0.42, 0.32, 0.26)},
	# --- Main Street and Smithy Row
	{"id": "lumber", "name": "Reeve Lumber Yard", "rect": Rect2i(120, 45, 8, 6), "door": Vector2i(123, 50), "room": Vector2i(20, 13), "kind": "work",
		"open": [420, 1080], "wall": Color(0.6, 0.46, 0.3), "roof": Color(0.36, 0.3, 0.24)},
	{"id": "post", "name": "Post Station", "rect": Rect2i(174, 46, 6, 6), "door": Vector2i(177, 51), "room": Vector2i(16, 11), "kind": "office",
		"open": [480, 1020], "wall": Color(0.7, 0.3, 0.26), "roof": Color(0.26, 0.28, 0.3)},
	{"id": "watch", "name": "Watch House", "rect": Rect2i(186, 47, 5, 5), "door": Vector2i(188, 51), "room": Vector2i(14, 11), "kind": "home",
		"open": [1080, 1380], "wall": Color(0.5, 0.48, 0.44), "roof": Color(0.26, 0.24, 0.22)},
	# --- Mill Green, Riverside, the Eastwood
	{"id": "boarding", "name": "Green Boarding House", "rect": Rect2i(99, 62, 7, 6), "door": Vector2i(102, 67), "room": Vector2i(20, 13), "kind": "home",
		"open": [480, 1260], "wall": Color(0.62, 0.7, 0.62), "roof": Color(0.3, 0.3, 0.34)},
	{"id": "boathouse", "name": "Halloway Boathouse", "rect": Rect2i(63, 80, 6, 5), "door": Vector2i(66, 84), "room": Vector2i(16, 11), "kind": "home",
		"open": [480, 1200], "wall": Color(0.46, 0.56, 0.62), "roof": Color(0.3, 0.26, 0.22)},
	{"id": "ashby", "name": "Ashby Cottage", "rect": Rect2i(124, 109, 6, 5), "door": Vector2i(127, 113), "room": Vector2i(14, 11), "kind": "home",
		"open": [480, 1140], "wall": Color(0.56, 0.5, 0.36), "roof": Color(0.36, 0.44, 0.26)},
]

## Who sleeps in which room (villager id -> room id). Saffi sleeps in her
## wagon; bought-out villagers move to the boarding house (see Data.MOVED).
const HOME_OF := {
	"maren": "farmer", "pip": "surgery", "cal": "rancher", "junie": "junie", "ines": "tailor", "teo": "cook",
	"hob": "cook", "sela": "cook", "greta": "smith", "ansel": "lumber", "otto": "reeve", "tamsin": "reeve",
	"tobin": "rook", "corin": "rook", "wren": "boathouse", "moss": "boathouse", "nell": "school", "saffi": "",
	"lucan": "cook", "dessa": "apothecary", "pryor": "surgery", "ashby": "ashby", "bram": "bram", "thorne": "lodge",
	"lyle": "post", "joss": "watch",
}

static func by_id(id: String) -> Dictionary:
	for b in BUILDINGS:
		if b["id"] == id:
			return b
	return {}

static func by_door(door: Vector2i) -> Dictionary:
	for b in BUILDINGS:
		if b["door"] == door:
			return b
	return {}

## True when visitors may walk into room `id` at `minutes`.
static func is_open(id: String, minutes: int) -> bool:
	var o: Array = by_id(id).get("open", [])
	return o.is_empty() or (minutes >= int(o[0]) and minutes < int(o[1]))
