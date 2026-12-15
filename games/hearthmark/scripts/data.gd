extends RefCounted
## ---------------------------------------------------------------------------
## Hearthmark content tables.
##
## Everything a designer tunes lives here: items, crops, animals, recipes,
## skills, villagers and market events. No game logic. All names are
## placeholders for Alex to rename.
##
## Use from other scripts with:  const Data = preload("res://scripts/data.gd")
## ---------------------------------------------------------------------------

# --- Time and world ---------------------------------------------------------
const TILE := 32                 # pixels per map tile
const DAY_START := 360           # 6:00 AM, in game minutes after midnight
const DAY_END := 1560            # 2:00 AM the next morning (you collapse)
const SHOP_OPEN := 540           # 9:00 AM
const SHOP_CLOSE := 1080         # 6:00 PM
const SECONDS_PER_MINUTE := 0.5  # real seconds per game minute (1 hour = 30 s)
const SEASON_DAYS := 21
const SEASONS := ["Spring", "Summer", "Autumn", "Winter"]
const MAX_GRIT := 100            # "grit" is the lantern that work burns down
const HOTBAR := 14               # inventory slots, all shown on the hotbar
const START_COINS := 300

# --- The five trades ----------------------------------------------------------
# Order here is the order on the start screen. Farmer is deliberately last.
const TRADES := {
	"tailor": "Tailor",
	"cook": "Cook",
	"smith": "Smith",
	"rancher": "Rancher",
	"farmer": "Farmer",
}

# What each trade starts with. "tools" are tool levels (0 = not owned).
const START_KITS := {
	"tailor":  {"items": [["cotton", 9], ["leather", 3], ["wool", 2]], "tools": {}, "animals": []},
	"cook":    {"items": [["wheat", 8], ["milk", 4], ["potato", 6]], "tools": {}, "animals": []},
	"smith":   {"items": [["pickaxe", 1], ["iron_ore", 6], ["coal", 3]], "tools": {"pickaxe": 1}, "animals": []},
	"rancher": {"items": [["wheat", 12]], "tools": {}, "animals": ["cow", "cow", "sheep", "sheep"]},
	"farmer":  {"items": [["hoe", 1], ["can", 1], ["wheat_seeds", 12], ["cotton_seeds", 9], ["potato_seeds", 6]], "tools": {"hoe": 1, "can": 1}, "animals": []},
}

# --- Items ------------------------------------------------------------------
# kind: tool | seed | good | food.  base: market price in coins.
# trade: which trade normally makes it (used by the hidden livelihood system).
const ITEMS := {
	# tools
	"hoe": {"name": "Hoe", "kind": "tool", "color": Color(0.55, 0.4, 0.25)},
	"can": {"name": "Watering Can", "kind": "tool", "color": Color(0.35, 0.55, 0.75)},
	"pickaxe": {"name": "Pickaxe", "kind": "tool", "color": Color(0.5, 0.5, 0.55)},
	# seeds
	"wheat_seeds": {"name": "Wheat Seeds", "kind": "seed", "crop": "wheat", "base": 10, "color": Color(0.85, 0.75, 0.45)},
	"cotton_seeds": {"name": "Cotton Seeds", "kind": "seed", "crop": "cotton", "base": 15, "color": Color(0.95, 0.95, 0.88)},
	"potato_seeds": {"name": "Seed Potatoes", "kind": "seed", "crop": "potato", "base": 12, "color": Color(0.7, 0.55, 0.35)},
	# farmer goods
	"wheat": {"name": "Wheat", "kind": "good", "base": 28, "trade": "farmer", "color": Color(0.93, 0.8, 0.35)},
	"cotton": {"name": "Cotton", "kind": "good", "base": 34, "trade": "farmer", "color": Color(0.97, 0.97, 0.95)},
	"potato": {"name": "Potato", "kind": "good", "base": 26, "trade": "farmer", "color": Color(0.75, 0.58, 0.36)},
	# rancher goods
	"milk": {"name": "Milk", "kind": "good", "base": 30, "trade": "rancher", "color": Color(0.96, 0.96, 1.0)},
	"wool": {"name": "Wool", "kind": "good", "base": 45, "trade": "rancher", "color": Color(0.92, 0.9, 0.84)},
	"rawhide": {"name": "Rawhide", "kind": "good", "base": 35, "trade": "rancher", "color": Color(0.7, 0.5, 0.35)},
	"leather": {"name": "Leather", "kind": "good", "base": 60, "trade": "rancher", "color": Color(0.55, 0.32, 0.18)},
	# tailor goods
	"shirt": {"name": "Cotton Shirt", "kind": "good", "base": 150, "trade": "tailor", "color": Color(0.75, 0.85, 0.95)},
	"gloves": {"name": "Work Gloves", "kind": "good", "base": 140, "trade": "tailor", "color": Color(0.7, 0.5, 0.3)},
	"hat": {"name": "Wide-Brim Hat", "kind": "good", "base": 190, "trade": "tailor", "color": Color(0.6, 0.45, 0.3)},
	"boots": {"name": "Leather Boots", "kind": "good", "base": 230, "trade": "tailor", "color": Color(0.4, 0.25, 0.15)},
	"coat": {"name": "Wool Coat", "kind": "good", "base": 260, "trade": "tailor", "color": Color(0.45, 0.5, 0.6)},
	# cook goods (food restores grit when eaten)
	"bread": {"name": "Crusty Bread", "kind": "food", "grit": 25, "base": 70, "trade": "cook", "color": Color(0.8, 0.6, 0.35)},
	"porridge": {"name": "Milk Porridge", "kind": "food", "grit": 30, "base": 75, "trade": "cook", "color": Color(0.95, 0.9, 0.75)},
	"cheese": {"name": "Farmhouse Cheese", "kind": "food", "grit": 20, "base": 95, "trade": "cook", "color": Color(0.98, 0.85, 0.4)},
	"stew": {"name": "Hearty Stew", "kind": "food", "grit": 50, "base": 110, "trade": "cook", "color": Color(0.7, 0.35, 0.2)},
	# smith goods
	"iron_ore": {"name": "Iron Ore", "kind": "good", "base": 22, "trade": "smith", "color": Color(0.55, 0.42, 0.38)},
	"coal": {"name": "Coal", "kind": "good", "base": 18, "trade": "smith", "color": Color(0.15, 0.15, 0.17)},
	"iron_bar": {"name": "Iron Bar", "kind": "good", "base": 75, "trade": "smith", "color": Color(0.6, 0.62, 0.66)},
	"needles": {"name": "Sewing Needles", "kind": "good", "base": 110, "trade": "smith", "color": Color(0.8, 0.82, 0.86)},
	"horseshoes": {"name": "Horseshoes", "kind": "good", "base": 120, "trade": "smith", "color": Color(0.45, 0.45, 0.5)},
	"cookpot": {"name": "Cast Cookpot", "kind": "good", "base": 210, "trade": "smith", "color": Color(0.25, 0.25, 0.28)},
}

# --- Crops (Farmer) -----------------------------------------------------------
const CROPS := {
	"wheat": {"days": 4, "yield": "wheat", "amount": [1, 2], "color": Color(0.9, 0.78, 0.3)},
	"cotton": {"days": 6, "yield": "cotton", "amount": [1, 2], "color": Color(0.98, 0.98, 0.95)},
	"potato": {"days": 5, "yield": "potato", "amount": [2, 3], "color": Color(0.75, 0.58, 0.36)},
}

# --- Animals (Rancher) --------------------------------------------------------
# Each morning a fed animal makes its product. "every" = days between products.
const ANIMALS := {
	"cow": {"name": "Cow", "price": 420, "product": "milk", "every": 1, "extra": "rawhide", "extra_every": 4},
	"sheep": {"name": "Sheep", "price": 320, "product": "wool", "every": 2, "extra": "", "extra_every": 0},
}
const ANIMAL_NAMES := ["Clover", "Biscuit", "Maple", "Juniper", "Pudding", "Thistle", "Hazel", "Bramble"]

# --- Crafting -------------------------------------------------------------------
# station: where it's made. trade: whose skill it is (other trades take twice as long).
const STATIONS := {
	"bench": {"name": "Sewing bench", "trade": "tailor"},
	"stove": {"name": "Kitchen stove", "trade": "cook"},
	"forge": {"name": "Forge and anvil", "trade": "smith"},
	"rack": {"name": "Tanning rack", "trade": "rancher"},
}
const RECIPES := [
	{"id": "shirt", "station": "bench", "needs": {"cotton": 3}, "minutes": 60},
	{"id": "gloves", "station": "bench", "needs": {"cotton": 1, "leather": 1}, "minutes": 60},
	{"id": "hat", "station": "bench", "needs": {"cotton": 2, "leather": 1}, "minutes": 70},
	{"id": "boots", "station": "bench", "needs": {"leather": 2}, "minutes": 90},
	{"id": "coat", "station": "bench", "needs": {"wool": 3, "cotton": 1}, "minutes": 100},
	{"id": "bread", "station": "stove", "needs": {"wheat": 2}, "minutes": 40},
	{"id": "porridge", "station": "stove", "needs": {"wheat": 1, "milk": 1}, "minutes": 30},
	{"id": "cheese", "station": "stove", "needs": {"milk": 2}, "minutes": 60},
	{"id": "stew", "station": "stove", "needs": {"potato": 2, "milk": 1}, "minutes": 60},
	{"id": "iron_bar", "station": "forge", "needs": {"iron_ore": 2, "coal": 1}, "minutes": 40},
	{"id": "needles", "station": "forge", "needs": {"iron_bar": 1}, "minutes": 40},
	{"id": "horseshoes", "station": "forge", "needs": {"iron_bar": 1}, "minutes": 50},
	{"id": "cookpot", "station": "forge", "needs": {"iron_bar": 2}, "minutes": 80},
	{"id": "leather", "station": "rack", "needs": {"rawhide": 1}, "minutes": 45},
]

# Tool upgrades: bought from Greta, or forged yourself from iron bars.
const UPGRADES := [
	{"tool": "hoe", "level": 2, "name": "Iron Hoe (tills 3 tiles)", "price": 450, "bars": 3},
	{"tool": "can", "level": 2, "name": "Iron Can (waters 3 tiles)", "price": 350, "bars": 3},
	{"tool": "pickaxe", "level": 2, "name": "Steel Pickaxe (more ore)", "price": 500, "bars": 3},
]
const BASIC_TOOLS := {"hoe": 120, "can": 90, "pickaxe": 150}

# --- Shop -------------------------------------------------------------------------
const SHELVES := 6
const PRICE_TIERS := [0.85, 1.0, 1.2, 1.45]
const PRICE_TIER_NAMES := ["Low", "Fair", "High", "Steep"]

# --- Skills ------------------------------------------------------------------------
# You earn a skill point each time a trade levels up (every 100 xp, max level 10).
const PERKS := {
	"green_thumb": {"trade": "farmer", "name": "Green Thumb", "cost": 1, "text": "Crops grow one day faster."},
	"strong_back": {"trade": "farmer", "name": "Strong Back", "cost": 1, "text": "Farm work burns less grit."},
	"bumper_crop": {"trade": "farmer", "name": "Bumper Crop", "cost": 2, "text": "25% chance of a double harvest."},
	"gentle_hands": {"trade": "rancher", "name": "Gentle Hands", "cost": 1, "text": "Happy animals sometimes give double."},
	"good_grazing": {"trade": "rancher", "name": "Good Grazing", "cost": 2, "text": "Unfed animals still produce most days."},
	"quick_stitch": {"trade": "tailor", "name": "Quick Stitch", "cost": 1, "text": "Sewing takes half the time."},
	"fine_seams": {"trade": "tailor", "name": "Fine Seams", "cost": 1, "text": "Clothes you make sell for 25% more."},
	"thrifty_cuts": {"trade": "tailor", "name": "Thrifty Cuts", "cost": 2, "text": "20% chance to save a material."},
	"hearty_portions": {"trade": "cook", "name": "Hearty Portions", "cost": 1, "text": "Food you eat gives 50% more grit."},
	"batch_cooking": {"trade": "cook", "name": "Batch Cooking", "cost": 2, "text": "25% chance to cook an extra dish."},
	"strong_swing": {"trade": "smith", "name": "Strong Swing", "cost": 1, "text": "Mining gives an extra ore."},
	"hot_forge": {"trade": "smith", "name": "Hot Forge", "cost": 2, "text": "Forge jobs take half the time."},
}

# --- Villagers -----------------------------------------------------------------------
# A villager with a "trade" owns that trade's property until you buy them out.
# sells / buys: [item, price]. buys = "all" means they buy anything at a road price.
const NPCS := {
	"maren": {
		"name": "Maren Ostby", "trade": "farmer", "tile": Vector2i(15, 37),
		"body": Color(0.45, 0.6, 0.3), "hat": Color(0.85, 0.75, 0.45), "hair": Color(0.55, 0.35, 0.2),
		"role": "Farmer of the Ostby fields",
		"sells": [["wheat_seeds", 12], ["cotton_seeds", 18], ["potato_seeds", 14], ["wheat", 34], ["cotton", 40], ["potato", 30]],
		"buys": [],
		"lines": [
			"Soil's good this year. Don't let anyone tell you farming is simple work.",
			"Need seed? I keep the best stock in the valley.",
			"My boy Pip keeps talking about the city. I keep talking about the harvest.",
		],
	},
	"cal": {
		"name": "Cal Whitlock", "trade": "rancher", "tile": Vector2i(21, 27),
		"body": Color(0.55, 0.35, 0.25), "hat": Color(0.3, 0.2, 0.12), "hair": Color(0.4, 0.38, 0.35),
		"role": "Rancher, Whitlock Ranch",
		"sells": [["milk", 34], ["wool", 52], ["leather", 70]],
		"buys": [["wheat", 30]],
		"lines": [
			"Three generations of Whitlock cattle. Best hides this side of the river.",
			"Leather's not cheap, but it lasts. Like a good name.",
			"Junie runs the herd most days now. Don't tell her I said she's better at it.",
		],
	},
	"ines": {
		"name": "Ines Varga", "trade": "tailor", "tile": Vector2i(83, 30),
		"body": Color(0.55, 0.3, 0.5), "hat": Color(0.2, 0.15, 0.2), "hair": Color(0.2, 0.15, 0.15),
		"role": "Tailor and cobbler",
		"sells": [["shirt", 185], ["gloves", 170], ["boots", 280]],
		"buys": [["cotton", 38], ["leather", 64], ["wool", 50], ["needles", 100]],
		"lines": [
			"A stitch either holds or it doesn't. Mine hold.",
			"Bring me good cotton and I'll pay a fair price for it.",
			"Teo dreams of his own shop. He'll need steadier hands first.",
		],
	},
	"hob": {
		"name": "Hob Pennant", "trade": "cook", "tile": Vector2i(71, 54),
		"body": Color(0.85, 0.85, 0.8), "hat": Color(0.95, 0.95, 0.95), "hair": Color(0.6, 0.3, 0.15),
		"role": "Cook, keeps the Lantern tavern",
		"sells": [["bread", 60], ["porridge", 65], ["stew", 95]],
		"buys": [["wheat", 32], ["milk", 30], ["potato", 28], ["cookpot", 190]],
		"lines": [
			"Nobody works a long day on an empty stomach. Eat something.",
			"Sela says prices are going up. Sela is usually right.",
			"The Lantern's been here since before the bridge. Maybe before the town.",
		],
	},
	"greta": {
		"name": "Greta Strand", "trade": "smith", "tile": Vector2i(73, 30),
		"body": Color(0.35, 0.35, 0.4), "hat": Color(0.15, 0.15, 0.15), "hair": Color(0.85, 0.75, 0.5),
		"role": "Smith",
		"sells": [["iron_bar", 85], ["needles", 130], ["horseshoes", 140]],
		"buys": [["iron_ore", 20], ["coal", 16]],
		"lines": [
			"Bring coin and I'll make your tools worth holding.",
			"The good ore is all deep under the town. Nobody goes down there anymore.",
			"Ansel works the bellows. He talks too much, so I let him.",
		],
	},
	"saffi": {
		"name": "Saffi Dune", "trade": "", "tile": Vector2i(98, 37),
		"body": Color(0.8, 0.55, 0.2), "hat": Color(0.6, 0.2, 0.15), "hair": Color(0.15, 0.1, 0.08),
		"role": "Caravan master",
		"sells": [["wheat_seeds", 16], ["cotton_seeds", 25], ["potato_seeds", 20], ["cotton", 55], ["leather", 95], ["milk", 45], ["iron_ore", 35], ["coal", 28], ["bread", 90]],
		"buys": "all",
		"lines": [
			"Caravan's parked for the season. I'll buy anything at a road price.",
			"I've seen a hundred towns. This one has secrets under its boots.",
			"Prices out east are wild this year. Wild means opportunity.",
		],
	},
	"nell": {
		"name": "Nell Quill", "trade": "", "tile": Vector2i(48, 38),
		"body": Color(0.3, 0.4, 0.6), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.75, 0.45, 0.25),
		"role": "Schoolteacher and archivist",
		"sells": [],
		"buys": [],
		"lines": [
			"Six houses founded this town. Five kept a trade each. The sixth kept the store.",
			"The old records say one house wanted to be the whole town. They don't say which.",
			"Your great-aunt used to sit by this stone. She never said what she was thinking.",
		],
	},
}

# --- Properties and buy-outs ------------------------------------------------------------
# Every trade has a home on the map. You start owning your own trade's property
# (your shop's front door is there). To take on another trade you buy out that
# villager: it costs coins AND their friendship. A struggling business sells cheaper.
const PROPERTIES := {
	"tailor": {"name": "Varga Tailoring", "door": Vector2i(83, 28), "owner": "ines"},
	"cook": {"name": "The Lantern", "door": Vector2i(69, 52), "owner": "hob"},
	"smith": {"name": "Strand Smithy", "door": Vector2i(73, 28), "owner": "greta"},
	"rancher": {"name": "Whitlock Ranch", "door": Vector2i(12, 18), "owner": "cal"},
	"farmer": {"name": "Ostby Farm", "door": Vector2i(8, 46), "owner": "maren"},
}
const BUYOUT_BASE := 2500      # coins, before the business-health discount
const BUYOUT_HEARTS := 3       # friendship hearts the owner must have with you
const HOMELESS_AT := 3         # once this many trades are owned, bought-out villagers lose their homes
# What comes with each property when you buy it.
const BUYOUT_EXTRAS := {
	"rancher": {"animals": ["cow", "cow"], "items": []},
	"farmer": {"animals": [], "items": [["hoe", 1], ["can", 1], ["wheat_seeds", 10]]},
	"smith": {"animals": [], "items": [["pickaxe", 1], ["coal", 3]]},
	"tailor": {"animals": [], "items": [["cotton", 3]]},
	"cook": {"animals": [], "items": [["wheat", 4]]},
}

# Where a bought-out villager moves, and what they say there.
const MOVED := {
	"maren": {"tile": Vector2i(63, 54), "role": "Sold the Ostby fields, lodges at the Lantern now", "lines": [
		"You own my fields now. I hope you're kind to the soil. It remembers.",
		"I do odd jobs at the Lantern. Pip says we should leave town. I'm not ready.",
		"The money was good. It won't last forever, but it was good."]},
	"ines": {"tile": Vector2i(46, 40), "role": "Sold Varga Tailoring, lives above the square", "lines": [
		"My eyes were going anyway. Still, it's strange watching someone else run my shop.",
		"Forty years with a needle. Now I count coins and wait.",
		"Teo went to the city. I stayed. One of us was wrong."]},
	"cal": {"tile": Vector2i(64, 33), "role": "Sold Whitlock Ranch, rents a room on the east road", "lines": [
		"Three generations of Whitlocks, and I signed it away in an afternoon.",
		"Junie won't talk about it. Neither will I.",
		"Treat those animals right. They know when you don't."]},
	"hob": {"tile": Vector2i(44, 41), "role": "Sold the Lantern, sleeps at his sister's", "lines": [
		"I still wake at four to knead dough nobody needs from me.",
		"Sela says the money will see us through. Sela is usually right. Usually.",
		"You cook? Then cook well. This town deserves a warm meal."]},
	"greta": {"tile": Vector2i(58, 31), "role": "Sold the smithy, stays with Ansel", "lines": [
		"My hands don't know what to do without a hammer in them.",
		"The coin's fine. It's the quiet I can't stand.",
		"Ansel took me in. He talks too much. I let him."]},
}
# What they say once too many trades are gone and they've lost their homes.
const HOMELESS_LINES := [
	"The buy-out money's gone. Turns out a town with no trades left doesn't hire.",
	"We keep each other warm out here. Don't look at me like that.",
	"Funny. Every shop in town has your name over the door now.",
]

# Villagers who have lost their homes camp together in tents by the river.
const TENT_VILLAGE := [Vector2i(92, 47), Vector2i(96, 47), Vector2i(100, 47), Vector2i(94, 51), Vector2i(98, 51)]

# Pen space for animals, and how much a road trader charges over the ranch price.
const MAX_ANIMALS := 8
const ROAD_MARKUP := 1.25

# --- Market events (20% chance each morning) ------------------------------------------
const EVENTS := [
	{"text": "Cold snap! Gloves, boots and coats are in demand.", "items": {"gloves": 0.35, "boots": 0.35, "coat": 0.4}},
	{"text": "A wedding is coming. Shirts, hats and cheese are wanted.", "items": {"shirt": 0.3, "hat": 0.3, "cheese": 0.3}},
	{"text": "The mill is short of grain. Wheat and bread prices are up.", "items": {"wheat": 0.4, "bread": 0.25}},
	{"text": "A caravan dumped cheap cotton in the square.", "items": {"cotton": -0.3}},
	{"text": "The ranchers out east are selling off herds. Leather is cheap.", "items": {"leather": -0.3, "rawhide": -0.25}},
	{"text": "A wagon train is passing through. Horseshoes are wanted.", "items": {"horseshoes": 0.45}},
	{"text": "Harvest festival soon. Stew and porridge are wanted.", "items": {"stew": 0.3, "porridge": 0.3}},
]
