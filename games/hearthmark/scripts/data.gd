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
	"sword": {"name": "Sword", "kind": "tool", "color": Color(0.7, 0.72, 0.78)},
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
	# --- tier 2: made from other goods at the stations you place in your homes
	"corn_seeds": {"name": "Corn Seeds", "kind": "seed", "crop": "corn", "base": 20, "color": Color(0.95, 0.85, 0.3)},
	"pumpkin_seeds": {"name": "Pumpkin Seeds", "kind": "seed", "crop": "pumpkin", "base": 40, "color": Color(0.95, 0.6, 0.2)},
	"corn": {"name": "Corn", "kind": "good", "base": 38, "trade": "farmer", "color": Color(0.98, 0.85, 0.25)},
	"pumpkin": {"name": "Pumpkin", "kind": "good", "base": 120, "trade": "farmer", "color": Color(0.95, 0.55, 0.15)},
	"flour": {"name": "Flour", "kind": "good", "base": 110, "trade": "farmer", "color": Color(0.98, 0.96, 0.9)},
	"butter": {"name": "Butter", "kind": "good", "base": 120, "trade": "rancher", "color": Color(1.0, 0.92, 0.55)},
	"cloth": {"name": "Linen Cloth", "kind": "good", "base": 140, "trade": "tailor", "color": Color(0.9, 0.88, 0.8)},
	"wool_cloth": {"name": "Woollen Cloth", "kind": "good", "base": 125, "trade": "tailor", "color": Color(0.6, 0.55, 0.5)},
	"fine_dress": {"name": "Fine Dress", "kind": "good", "base": 520, "trade": "tailor", "color": Color(0.7, 0.35, 0.55)},
	"tailored_coat": {"name": "Tailored Coat", "kind": "good", "base": 480, "trade": "tailor", "color": Color(0.3, 0.32, 0.45)},
	"aged_cheese": {"name": "Aged Cheese", "kind": "food", "grit": 30, "base": 220, "trade": "cook", "color": Color(0.9, 0.7, 0.25)},
	"pumpkin_soup": {"name": "Pumpkin Soup", "kind": "food", "grit": 45, "base": 210, "trade": "cook", "color": Color(0.95, 0.55, 0.2)},
	"potato_pie": {"name": "Potato Pie", "kind": "food", "grit": 60, "base": 400, "trade": "cook", "color": Color(0.8, 0.6, 0.3)},
	"butter_cake": {"name": "Butter Cake", "kind": "food", "grit": 45, "base": 500, "trade": "cook", "color": Color(0.98, 0.88, 0.65)},
	"cornbread": {"name": "Cornbread", "kind": "food", "grit": 35, "base": 290, "trade": "cook", "color": Color(0.95, 0.78, 0.35)},
	"steel_bar": {"name": "Steel Bar", "kind": "good", "base": 260, "trade": "smith", "color": Color(0.75, 0.78, 0.82)},
	"steel_knife": {"name": "Steel Knife", "kind": "good", "base": 440, "trade": "smith", "color": Color(0.8, 0.82, 0.86)},
	"steel_lantern": {"name": "Steel Lantern", "kind": "good", "base": 440, "trade": "smith", "color": Color(0.95, 0.8, 0.4)},
	# --- found in the Old Town delves
	"hollow_dust": {"name": "Hollow Dust", "kind": "good", "base": 45, "color": Color(0.45, 0.6, 0.6)},
	"old_coin": {"name": "Old Town Coin", "kind": "good", "base": 150, "color": Color(0.9, 0.75, 0.3)},
	# --- made at the forge for the Old Town (instead of bombs)
	"ribbon": {"name": "Hearth Ribbon", "kind": "keepsake", "base": 0, "color": Color(0.8, 0.27, 0.24)},
	"pact_ring": {"name": "Pact Ring", "kind": "keepsake", "base": 0, "color": Color(0.9, 0.75, 0.3)},
	"wedge": {"name": "Splitting Wedge", "kind": "good", "base": 60, "trade": "smith", "color": Color(0.6, 0.62, 0.68)},
	"flare": {"name": "Flare Lantern", "kind": "good", "base": 55, "trade": "smith", "color": Color(1.0, 0.7, 0.3)},
	# --- station kits: place them in a home or on land you own
	"mill": {"name": "Hand Mill", "kind": "station", "price": 800, "color": Color(0.6, 0.55, 0.5)},
	"loom": {"name": "Loom", "kind": "station", "price": 900, "color": Color(0.6, 0.42, 0.25)},
	"churn": {"name": "Butter Churn", "kind": "station", "price": 600, "color": Color(0.7, 0.55, 0.35)},
	"cellar": {"name": "Cheese Cellar", "kind": "station", "price": 1000, "color": Color(0.45, 0.35, 0.3)},
	"oven": {"name": "Brick Oven", "kind": "station", "price": 1100, "color": Color(0.7, 0.35, 0.25)},
	"smelter": {"name": "Smelter", "kind": "station", "price": 1200, "color": Color(0.35, 0.33, 0.35)},
	# --- furniture: decorate your homes
	"chair": {"name": "Wooden Chair", "kind": "furniture", "price": 60, "color": Color(0.6, 0.42, 0.25)},
	"table": {"name": "Oak Table", "kind": "furniture", "price": 120, "color": Color(0.55, 0.38, 0.22)},
	"plant": {"name": "Potted Fern", "kind": "furniture", "price": 50, "color": Color(0.3, 0.6, 0.3)},
	"bookshelf": {"name": "Bookshelf", "kind": "furniture", "price": 180, "color": Color(0.45, 0.3, 0.18)},
	"rug": {"name": "Woven Rug", "kind": "furniture", "price": 90, "color": Color(0.6, 0.25, 0.25)},
	"painting": {"name": "Painting of the Valley", "kind": "furniture", "price": 150, "color": Color(0.4, 0.55, 0.75)},
	"lamp": {"name": "Standing Lamp", "kind": "furniture", "price": 110, "color": Color(0.95, 0.85, 0.5)},
	"flowerbox": {"name": "Flower Box", "kind": "furniture", "price": 70, "color": Color(0.85, 0.4, 0.5)},
	"chest": {"name": "Storage Chest", "kind": "furniture", "price": 150, "color": Color(0.55, 0.36, 0.2)},
}

# --- Crops (Farmer) -----------------------------------------------------------
const CROPS := {
	# seasons: 0 Spring, 1 Summer, 2 Autumn, 3 Winter. Out-of-season crops wither when the season turns.
	"wheat": {"days": 4, "yield": "wheat", "amount": [1, 2], "seasons": [0, 1, 2], "color": Color(0.9, 0.78, 0.3)},
	"cotton": {"days": 6, "yield": "cotton", "amount": [1, 2], "seasons": [0, 1], "color": Color(0.98, 0.98, 0.95)},
	"potato": {"days": 5, "yield": "potato", "amount": [2, 3], "seasons": [0, 2], "color": Color(0.75, 0.58, 0.36)},
	"corn": {"days": 7, "yield": "corn", "amount": [2, 3], "seasons": [1], "color": Color(0.98, 0.85, 0.25)},
	"pumpkin": {"days": 9, "yield": "pumpkin", "amount": [1, 1], "seasons": [2], "color": Color(0.95, 0.55, 0.15)},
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
	# placeable stations (bought as kits from Otto the carpenter)
	"mill": {"name": "Hand mill", "trade": "farmer"},
	"loom": {"name": "Loom", "trade": "tailor"},
	"churn": {"name": "Butter churn", "trade": "rancher"},
	"cellar": {"name": "Cheese cellar", "trade": "cook"},
	"oven": {"name": "Brick oven", "trade": "cook"},
	"smelter": {"name": "Smelter", "trade": "smith"},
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
	{"id": "pumpkin_soup", "station": "stove", "needs": {"pumpkin": 1, "milk": 1}, "minutes": 50},
	# tier 2
	{"id": "flour", "station": "mill", "needs": {"wheat": 3}, "minutes": 30},
	{"id": "cloth", "station": "loom", "needs": {"cotton": 3}, "minutes": 50},
	{"id": "wool_cloth", "station": "loom", "needs": {"wool": 2}, "minutes": 50},
	{"id": "fine_dress", "station": "bench", "needs": {"cloth": 2, "needles": 1}, "minutes": 120},
	{"id": "tailored_coat", "station": "bench", "needs": {"wool_cloth": 2, "leather": 1}, "minutes": 120},
	{"id": "butter", "station": "churn", "needs": {"milk": 3}, "minutes": 40},
	{"id": "aged_cheese", "station": "cellar", "needs": {"cheese": 1}, "minutes": 720},
	{"id": "potato_pie", "station": "oven", "needs": {"flour": 1, "potato": 2, "butter": 1}, "minutes": 90},
	{"id": "butter_cake", "station": "oven", "needs": {"flour": 2, "butter": 1, "milk": 1}, "minutes": 90},
	{"id": "cornbread", "station": "oven", "needs": {"corn": 3, "butter": 1}, "minutes": 60},
	{"id": "steel_bar", "station": "smelter", "needs": {"iron_bar": 2, "coal": 2}, "minutes": 90},
	{"id": "steel_knife", "station": "forge", "needs": {"steel_bar": 1, "leather": 1}, "minutes": 90},
	{"id": "steel_lantern", "station": "forge", "needs": {"steel_bar": 1, "iron_bar": 1}, "minutes": 80},
	{"id": "ribbon", "station": "bench", "needs": {"cloth": 1}, "minutes": 30},
	{"id": "pact_ring", "station": "forge", "needs": {"steel_bar": 1, "old_coin": 1}, "minutes": 120},
	{"id": "wedge", "station": "forge", "needs": {"iron_bar": 1}, "minutes": 30},
	{"id": "flare", "station": "forge", "needs": {"coal": 1, "cloth": 1}, "minutes": 30},
]

# Tool upgrades: bought from Greta, or forged yourself from iron bars.
const UPGRADES := [
	{"tool": "hoe", "level": 2, "name": "Iron Hoe (tills 3 tiles)", "price": 450, "bars": 3},
	{"tool": "can", "level": 2, "name": "Iron Can (waters 3 tiles)", "price": 350, "bars": 3},
	{"tool": "pickaxe", "level": 2, "name": "Steel Pickaxe (more ore)", "price": 500, "bars": 3},
	{"tool": "sword", "level": 2, "name": "Steel Sword (hits twice as hard)", "price": 900, "bars": 3},
]
const BASIC_TOOLS := {"hoe": 120, "can": 90, "pickaxe": 150, "sword": 300}
const SWORD_POWER := [0, 12, 24]   # damage by sword level

# --- Shop -------------------------------------------------------------------------
const SHELVES := 6
const CHEST_SLOTS := 24   # different goods a storage chest holds (any amount of each)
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
		"loves": ["pumpkin", "butter_cake"], "likes": ["bread", "potato_pie", "corn"], "birthday": [0, 9],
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
		"loves": ["aged_cheese", "steel_knife"], "likes": ["horseshoes", "stew", "leather"], "birthday": [1, 4],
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
		"loves": ["fine_dress", "cloth"], "likes": ["needles", "wool", "hat"], "birthday": [2, 16],
		"name": "Ines Varga", "trade": "tailor", "tile": Vector2i(83, 30),
		"body": Color(0.55, 0.3, 0.5), "hat": Color(0.2, 0.15, 0.2), "hair": Color(0.2, 0.15, 0.15),
		"role": "Tailor and cobbler",
		"sells": [["shirt", 185], ["gloves", 170], ["boots", 280], ["ribbon", 200]],
		"buys": [["cotton", 38], ["leather", 64], ["wool", 50], ["needles", 100]],
		"lines": [
			"A stitch either holds or it doesn't. Mine hold.",
			"Bring me good cotton and I'll pay a fair price for it.",
			"Teo dreams of his own shop. He'll need steadier hands first.",
		],
	},
	"hob": {
		"loves": ["aged_cheese", "pumpkin"], "likes": ["butter", "flour", "cookpot"], "birthday": [3, 7],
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
		"loves": ["steel_bar", "steel_lantern"], "likes": ["coal", "iron_bar", "stew"], "birthday": [1, 18],
		"name": "Greta Strand", "trade": "smith", "tile": Vector2i(73, 30),
		"body": Color(0.35, 0.35, 0.4), "hat": Color(0.15, 0.15, 0.15), "hair": Color(0.85, 0.75, 0.5),
		"role": "Smith",
		"sells": [["iron_bar", 85], ["needles", 130], ["horseshoes", 140], ["pact_ring", 1500]],
		"buys": [["iron_ore", 20], ["coal", 16]],
		"lines": [
			"Bring coin and I'll make your tools worth holding.",
			"The good ore is all deep under the town. Nobody goes down there anymore.",
			"Ansel works the bellows. He talks too much, so I let him.",
		],
	},
	"saffi": {
		"loves": ["tailored_coat", "steel_lantern"], "likes": ["boots", "cheese", "potato_pie"], "birthday": [2, 3],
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
		"loves": ["potato_pie", "butter_cake"], "likes": ["bread", "hat", "cloth"], "birthday": [0, 20],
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
	"otto": {
		"loves": ["steel_knife", "butter_cake"], "likes": ["iron_bar", "table", "cornbread"], "birthday": [3, 14],
		"name": "Otto Reeve", "trade": "", "tile": Vector2i(70, 15),
		"body": Color(0.5, 0.45, 0.3), "hat": Color(0.35, 0.3, 0.2), "hair": Color(0.6, 0.6, 0.6),
		"role": "Carpenter and town reeve",
		"sells": [["chair", 60], ["table", 120], ["plant", 50], ["bookshelf", 180], ["rug", 90], ["painting", 150], ["lamp", 110], ["flowerbox", 70], ["chest", 150],
			["mill", 800], ["loom", 900], ["churn", 600], ["cellar", 1000], ["oven", 1100], ["smelter", 1200]],
		"buys": [],
		"lines": [
			"A house isn't a home till there's something of yours in it. I can help with that.",
			"I keep the town ledger too. Every deed in Kettle Crossing crosses my desk.",
			"The founders built the square in a ring. Five doors and a sixth that faces nowhere.",
		],
	},
}

# --- Properties and buy-outs ------------------------------------------------------------
# Every trade has a home on the map. "land" is the yard where you can place
# stations and furniture outdoors once you own it. You start owning your own trade's property
# (your shop's front door is there). To take on another trade you buy out that
# villager: it costs coins AND their friendship. A struggling business sells cheaper.
const PROPERTIES := {
	"tailor": {"name": "Varga Tailoring", "door": Vector2i(83, 28), "owner": "ines", "land": Rect2i(80, 31, 9, 3)},
	"cook": {"name": "The Lantern", "door": Vector2i(69, 52), "owner": "hob", "land": Rect2i(75, 45, 8, 8)},
	"smith": {"name": "Strand Smithy", "door": Vector2i(73, 28), "owner": "greta", "land": Rect2i(68, 31, 12, 3)},
	"rancher": {"name": "Whitlock Ranch", "door": Vector2i(12, 18), "owner": "cal", "land": Rect2i(3, 19, 15, 6)},
	"farmer": {"name": "Ostby Farm", "door": Vector2i(8, 46), "owner": "maren", "land": Rect2i(3, 48, 12, 7)},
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

# --- Friendship ---------------------------------------------------------------------
# Gifts: one a day per villager. Loved +80, liked +45, anything else +20.
# On their birthday every gift counts three times.
## "Help wanted" on the market board: what each villager might ask you for.
## Requests make the trades lean on each other (the cook needs flour and milk,
## the tailor wool and leather...). Deliver by talking to them.
const REQUEST_WANTS := {
	"maren": ["iron_bar", "bread", "stew", "shirt", "horseshoes"],
	"cal": ["wheat", "corn", "horseshoes", "gloves", "bread"],
	"ines": ["wool", "leather", "cotton", "bread", "needles"],
	"hob": ["wheat", "milk", "potato", "butter", "flour", "pumpkin"],
	"greta": ["coal", "leather", "stew", "bread", "iron_ore"],
	"otto": ["iron_bar", "cloth", "potato_pie", "coal"],
	"nell": ["bread", "shirt", "cheese", "pumpkin", "hat"],
	"saffi": ["boots", "coat", "cheese", "steel_knife", "wool_cloth"],
}
const REQUESTS_PER_DAY := 2      # new requests each morning (at most 4 open at once)
const REQUEST_DAYS := 3          # days before a request lapses
const REQUEST_BONUS := 1.5       # pays this many times the market price
const REQUEST_FRIENDSHIP := 40   # friendship points for a delivery (25 = one heart)

# --- Courting and marriage ------------------------------------------------------
# DESIGN CHOICE TO CONFIRM: every adult villager can be courted, whatever
# their trade (the open "who is romanceable" question). Edit ROMANCEABLE to change it.
# 8 hearts: give a Hearth Ribbon (Ines sells it; or sew one from cloth) to start courting.
# 10 hearts while courting: give a Pact Ring (Greta sells it; or forge steel + an old coin).
# Your spouse lives in your shop's home, works their trade by day, and brings
# something from it most mornings.
const ROMANCEABLE := ["maren", "cal", "ines", "hob", "greta", "saffi", "nell", "otto"]
const RIBBON_HEARTS := 8
const RING_HEARTS := 10
const SPOUSE_GIFTS := {   # what your spouse brings home: [item, count]
	"maren": ["wheat", 3], "cal": ["milk", 2], "ines": ["cloth", 1], "hob": ["stew", 1],
	"greta": ["iron_bar", 2], "saffi": ["old_coin", 1], "nell": ["bread", 2], "otto": ["coal", 3],
}
const SPOUSE_LINES := [
	"I left the kettle on for you. Don't let it boil dry this time.",
	"Busy day? Come sit for a minute before you go back out.",
	"I keep thinking about the Pact Stone. Six houses, and somehow we ended up sharing one.",
	"The shop smelled like sawdust and coin this morning. I like it.",
	"If you're heading out, take something to eat. I mean it.",
	"Your great-aunt would have liked me. I'm almost sure of it.",
]
const SPOUSE_SPOT := Vector2i(124, 11)   # where your spouse stands in the shop's home

## "First steps": a short checklist on screen for a new store. It hides once done.
const GOALS := [
	["stock", "Put goods on a shelf in your shop"],
	["make", "Make or plant something"],
	["sell", "Sell 3 goods to customers"],
	["talk", "Talk to 3 villagers"],
	["board", "Read the market board in the square"],
	["sleep", "Sleep in your bed to end the day"],
]

const GIFT_POINTS := {"loved": 80, "liked": 45, "neutral": 20}

# Heart scenes: shown once, the first time you talk to someone at that many hearts.
const HEART_EVENTS := {
	"maren": {4: "Maren pulls a dry seed head from her pocket. \"My grandmother's wheat. Older than the bridge. I've kept a jar of it every year since she died. If anything happens to the fields, plant these.\" She presses three seeds into your hand.",
		8: "Maren is quiet for a long time. \"Pip's leaving for the city in spring. I told him to go. A farm can hold a family, or it can hold them back.\" She smiles, tired. \"You've made this town feel less like a trap. Thank you.\""},
	"cal": {4: "Cal shows you a brand iron shaped like a horn. \"The Whitlock mark. It's on the Pact Stone too, you know. Grandad said our family swore to keep the town fed with meat and leather, so long as the store never kept a herd.\"",
		8: "\"Junie's better with the animals than I ever was,\" Cal admits. \"If anything happens to the ranch, she'll be the one who loses most.\" He looks at you hard. \"I trust you. Don't make me wrong about that.\""},
	"ines": {4: "Ines unrolls a faded pattern. \"Your great-aunt's coat. I made it forty years ago. She paid me in coin and never once asked me to teach her. Said a shopkeeper shouldn't know how to sew. Strange woman.\"",
		8: "\"My eyes are going,\" Ines says plainly. \"Teo won't come back for the shop. When I stop, Kettle Crossing will have no tailor but whoever's clever enough to buy the name.\" She glances at your store sign and says nothing else."},
	"hob": {4: "Hob sets a bowl in front of you. \"The Lantern's founding stew. Every keeper adds one thing and never tells. Mine's the rosemary.\" He winks. \"The first keeper's was ash from a hearth that isn't in this town anymore.\"",
		8: "\"Sela and I nearly sold up last winter,\" Hob says. \"A man from the city offered good money. Said he'd keep the name on the door.\" He shakes his head. \"A name on a door isn't a tavern. Remember that.\""},
	"greta": {4: "Greta rolls up her sleeve to show an old burn scar. \"The old well. I went down once, years back. There are streets down there. Shopfronts. And a mark on every door, the same one that's over yours.\"",
		8: "Greta hands you a small iron key, black with age. \"Found it in the Old Town. Never found the lock.\" She closes your hand over it. \"You'll go down there one day. When you do, don't trust anything that's still open for business.\""},
	"saffi": {4: "Saffi spreads a map across the wagon. \"Every town on the road has a general store. In the old ones the store owns everything and nobody else makes a thing. I've seen it. Very tidy. Very quiet.\"",
		8: "\"I'll tell you why I keep coming back here,\" Saffi says. \"This is the last town on the road where five families still make what they sell. If that changes, I won't stop here anymore. There'd be nothing left to trade with.\""},
	"nell": {4: "Nell slides an old ledger across her desk. \"The founding records. Six houses signed the Pact. Five swore to make. The sixth swore to sell and never make, so no house could ever own the whole town.\" She taps a name that's been scratched out.",
		8: "\"I found the sixth name,\" Nell whispers. \"Under the scratching. It's Hearthmark. Your family.\" She looks at you for a long moment. \"Your great-aunt kept the oath her whole life. I think she was afraid of what happens if someone doesn't.\""},
	"otto": {4: "Otto unrolls the town plan. \"See these empty plots in the middle of town? That's where the old store stood before your family moved it. Nobody's been allowed to build there since. The deed says it waits for the sixth house.\"",
		8: "\"Every deed you've bought crosses my desk,\" Otto says carefully. \"I don't judge. But I've been reeve long enough to know what a town looks like when one name is on every door. I'd hate to write that ledger.\""},
}

# --- Festivals: day 13 of each season. Villagers gather in Crossing Square,
# customers come twice as often, chats count double, and some prices jump.
const FESTIVAL_DAY := 13
const FESTIVALS := {
	0: {"name": "Planting Fair", "text": "It's the Planting Fair! Everyone's in Crossing Square. Seeds and bread sell well today.", "items": {"wheat_seeds": 0.4, "bread": 0.4, "cotton_seeds": 0.3}},
	1: {"name": "Lantern Night", "text": "It's Lantern Night! The town gathers in the square. Lanterns, hats and cornbread are wanted.", "items": {"steel_lantern": 0.5, "hat": 0.4, "cornbread": 0.4}},
	2: {"name": "Harvest Supper", "text": "It's the Harvest Supper! Everyone's in the square. Pies, soup and pumpkins sell well today.", "items": {"potato_pie": 0.5, "pumpkin_soup": 0.4, "pumpkin": 0.4}},
	3: {"name": "Long Night Market", "text": "It's the Long Night Market! The square is full. Coats, cake and aged cheese are wanted.", "items": {"tailored_coat": 0.5, "butter_cake": 0.4, "aged_cheese": 0.4, "coat": 0.4}},
}
# Where villagers stand during a festival (a ring around the Pact Stone).
const FESTIVAL_SPOTS := [Vector2i(47, 33), Vector2i(50, 32), Vector2i(53, 33), Vector2i(55, 36), Vector2i(53, 39), Vector2i(50, 40), Vector2i(47, 39), Vector2i(45, 36)]

# --- The Old Town: the first Hearthmark, buried under the well -------------------
# Twelve buried streets in a row. Some streets end in a blocked way through that
# only a trade can open (the "key" is goods). Street lanterns, once relit with
# coal, let you climb straight down to that street from the well.
const STREETS := ["Well Steps", "Chandler Row", "Market Row", "Coopers' Lane", "Weavers' Lane", "Drapers' Court",
	"Bakers' Row", "Hearth Square", "Granary Walk", "Seed Vault Lane", "Founders' Way", "The First Hearthmark"]
const GATES := {   # street number -> the blocked way at its far end
	2: {"name": "A caved-in stair", "text": "The stair down has slumped. Leather straps could lash the old beams back in place.", "item": "leather", "n": 4, "trade": "rancher"},
	4: {"name": "A rusted iron gate", "text": "The hinges have rusted away. A smith could hang it again with new iron.", "item": "iron_bar", "n": 2, "trade": "smith"},
	6: {"name": "A deep drop", "text": "The street just stops. Far below, the cobbles carry on. You'd need a long cloth rope.", "item": "cloth", "n": 3, "trade": "tailor"},
	8: {"name": "The Hearth Shrine", "text": "A cold hearth with a bowl in front of it. The carving says: \"Feed the hearth and it will let you pass.\"", "item": "stew", "n": 1, "trade": "cook"},
	10: {"name": "The seed vault door", "text": "A round door with a grain-scale lock. One pan of the scale is empty, waiting.", "item": "wheat", "n": 10, "trade": "farmer"},
}
const LANTERN_COST := 1     # coal to relight a street lantern
const WEDGE_REACH := 5      # rocks a splitting wedge cracks in a line
const FLARE_SECONDS := 5.0

