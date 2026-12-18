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
const HOTBAR := 12               # the first row of the pack, shown on the hotbar (keys 1-0, -, =)
const INV_SIZE := 36             # the whole pack: 3 rows of 12 (press I or Tab to open it)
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

# What each trade starts with: enough to fill the shelves on day one (the
# farmer and rancher get last season's stores, since crops and herds take days). "tools" are tool levels (0 = not owned).
const START_KITS := {
	"tailor":  {"items": [["cotton", 9], ["leather", 3], ["wool", 2]], "tools": {}, "animals": []},
	"cook":    {"items": [["wheat", 8], ["milk", 4], ["potato", 6]], "tools": {}, "animals": []},
	"smith":   {"items": [["pickaxe", 1], ["iron_ore", 10], ["coal", 5]], "tools": {"pickaxe": 1}, "animals": []},
	"rancher": {"items": [["wheat", 12], ["milk", 4], ["rawhide", 3], ["wool", 2]], "tools": {}, "animals": ["cow", "cow", "sheep", "sheep"]},
	"farmer":  {"items": [["hoe", 1], ["can", 1], ["wheat_seeds", 12], ["cotton_seeds", 9], ["potato_seeds", 6], ["wheat", 6], ["potato", 6]], "tools": {"hoe": 1, "can": 1}, "animals": []},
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
	# --- the 45 crops added Dec 18 (crop list doc); seeds from Maren, Saffi, Granny Ashby or far places
	"barley": {"name": "Barley", "kind": "good", "base": 28, "trade": "farmer", "color": Color(0.85, 0.75, 0.44)},
	"barley_seeds": {"name": "Barley Seed", "kind": "seed", "crop": "barley", "base": 15, "color": Color(0.85, 0.75, 0.44)},
	"oats": {"name": "Oats", "kind": "good", "base": 26, "trade": "farmer", "color": Color(0.88, 0.82, 0.56)},
	"oats_seeds": {"name": "Oat Seed", "kind": "seed", "crop": "oats", "base": 14, "color": Color(0.88, 0.82, 0.56)},
	"rye": {"name": "Rye", "kind": "good", "base": 32, "trade": "farmer", "color": Color(0.69, 0.56, 0.38)},
	"rye_seeds": {"name": "Rye Seed", "kind": "seed", "crop": "rye", "base": 17, "color": Color(0.69, 0.56, 0.38)},
	"buckwheat": {"name": "Buckwheat", "kind": "good", "base": 22, "trade": "farmer", "color": Color(0.63, 0.48, 0.35)},
	"buckwheat_seeds": {"name": "Buckwheat Seed", "kind": "seed", "crop": "buckwheat", "base": 12, "color": Color(0.63, 0.48, 0.35)},
	"rice": {"name": "Rice", "kind": "good", "base": 48, "trade": "farmer", "color": Color(0.94, 0.93, 0.85)},
	"rice_seeds": {"name": "Rice Seedlings", "kind": "seed", "crop": "rice", "base": 42, "color": Color(0.94, 0.93, 0.85)},
	"flax": {"name": "Flax", "kind": "good", "base": 45, "trade": "farmer", "color": Color(0.54, 0.66, 0.85)},
	"flax_seeds": {"name": "Flax Seed", "kind": "seed", "crop": "flax", "base": 24, "color": Color(0.54, 0.66, 0.85)},
	"hemp": {"name": "Hemp", "kind": "good", "base": 50, "trade": "farmer", "color": Color(0.42, 0.60, 0.29)},
	"hemp_seeds": {"name": "Hemp Seed", "kind": "seed", "crop": "hemp", "base": 26, "color": Color(0.42, 0.60, 0.29)},
	"indigo": {"name": "Indigo", "kind": "good", "base": 70, "trade": "farmer", "color": Color(0.23, 0.29, 0.60)},
	"indigo_seeds": {"name": "Indigo Seed", "kind": "seed", "crop": "indigo", "base": 24, "color": Color(0.23, 0.29, 0.60)},
	"madder": {"name": "Madder Root", "kind": "good", "base": 75, "trade": "farmer", "color": Color(0.69, 0.20, 0.16)},
	"madder_seeds": {"name": "Madder Seed", "kind": "seed", "crop": "madder", "base": 39, "color": Color(0.69, 0.20, 0.16)},
	"weld": {"name": "Weld", "kind": "good", "base": 40, "trade": "farmer", "color": Color(0.91, 0.82, 0.25)},
	"weld_seeds": {"name": "Weld Seed", "kind": "seed", "crop": "weld", "base": 21, "color": Color(0.91, 0.82, 0.25)},
	"woad": {"name": "Woad", "kind": "good", "base": 45, "trade": "farmer", "color": Color(0.29, 0.42, 0.63)},
	"woad_seeds": {"name": "Woad Seed", "kind": "seed", "crop": "woad", "base": 24, "color": Color(0.29, 0.42, 0.63)},
	"alfalfa": {"name": "Alfalfa Hay", "kind": "good", "base": 18, "trade": "farmer", "color": Color(0.54, 0.69, 0.31)},
	"alfalfa_seeds": {"name": "Alfalfa Seed", "kind": "seed", "crop": "alfalfa", "base": 31, "color": Color(0.54, 0.69, 0.31)},
	"clover": {"name": "Clover", "kind": "good", "base": 12, "trade": "farmer", "color": Color(0.78, 0.44, 0.63)},
	"clover_seeds": {"name": "Clover Seed", "kind": "seed", "crop": "clover", "base": 10, "color": Color(0.78, 0.44, 0.63)},
	"mangel": {"name": "Mangel", "kind": "good", "base": 20, "trade": "farmer", "color": Color(0.78, 0.42, 0.35)},
	"mangel_seeds": {"name": "Mangel Seed", "kind": "seed", "crop": "mangel", "base": 10, "color": Color(0.78, 0.42, 0.35)},
	"field_peas": {"name": "Field Peas", "kind": "good", "base": 16, "trade": "farmer", "color": Color(0.60, 0.72, 0.38)},
	"field_peas_seeds": {"name": "Field Pea Seed", "kind": "seed", "crop": "field_peas", "base": 14, "color": Color(0.60, 0.72, 0.38)},
	"carrot": {"name": "Carrot", "kind": "food", "grit": 8, "base": 24, "trade": "farmer", "color": Color(0.91, 0.50, 0.16)},
	"carrot_seeds": {"name": "Carrot Seed", "kind": "seed", "crop": "carrot", "base": 13, "color": Color(0.91, 0.50, 0.16)},
	"onion": {"name": "Onion", "kind": "good", "base": 28, "trade": "farmer", "color": Color(0.85, 0.66, 0.41)},
	"onion_seeds": {"name": "Onion Sets", "kind": "seed", "crop": "onion", "base": 15, "color": Color(0.85, 0.66, 0.41)},
	"garlic": {"name": "Garlic", "kind": "good", "base": 40, "trade": "farmer", "color": Color(0.93, 0.89, 0.83)},
	"garlic_seeds": {"name": "Garlic Cloves", "kind": "seed", "crop": "garlic", "base": 21, "color": Color(0.93, 0.89, 0.83)},
	"cabbage": {"name": "Cabbage", "kind": "good", "base": 34, "trade": "farmer", "color": Color(0.54, 0.75, 0.38)},
	"cabbage_seeds": {"name": "Cabbage Seed", "kind": "seed", "crop": "cabbage", "base": 12, "color": Color(0.54, 0.75, 0.38)},
	"kale": {"name": "Kale", "kind": "good", "base": 26, "trade": "farmer", "color": Color(0.29, 0.48, 0.29)},
	"kale_seeds": {"name": "Kale Seed", "kind": "seed", "crop": "kale", "base": 27, "color": Color(0.29, 0.48, 0.29)},
	"leek": {"name": "Leek", "kind": "good", "base": 32, "trade": "farmer", "color": Color(0.66, 0.78, 0.50)},
	"leek_seeds": {"name": "Leek Seed", "kind": "seed", "crop": "leek", "base": 17, "color": Color(0.66, 0.78, 0.50)},
	"parsnip": {"name": "Parsnip", "kind": "good", "base": 26, "trade": "farmer", "color": Color(0.93, 0.88, 0.69)},
	"parsnip_seeds": {"name": "Parsnip Seed", "kind": "seed", "crop": "parsnip", "base": 14, "color": Color(0.93, 0.88, 0.69)},
	"beetroot": {"name": "Beetroot", "kind": "good", "base": 28, "trade": "farmer", "color": Color(0.54, 0.16, 0.29)},
	"beetroot_seeds": {"name": "Beet Seed", "kind": "seed", "crop": "beetroot", "base": 15, "color": Color(0.54, 0.16, 0.29)},
	"radish": {"name": "Radish", "kind": "food", "grit": 5, "base": 18, "trade": "farmer", "color": Color(0.88, 0.29, 0.35)},
	"radish_seeds": {"name": "Radish Seed", "kind": "seed", "crop": "radish", "base": 9, "color": Color(0.88, 0.29, 0.35)},
	"peas": {"name": "Garden Peas", "kind": "good", "base": 22, "trade": "farmer", "color": Color(0.48, 0.72, 0.31)},
	"peas_seeds": {"name": "Pea Seed", "kind": "seed", "crop": "peas", "base": 38, "color": Color(0.48, 0.72, 0.31)},
	"green_beans": {"name": "Green Beans", "kind": "good", "base": 24, "trade": "farmer", "color": Color(0.35, 0.63, 0.25)},
	"green_beans_seeds": {"name": "Bean Seed", "kind": "seed", "crop": "green_beans", "base": 42, "color": Color(0.35, 0.63, 0.25)},
	"tomato": {"name": "Tomato", "kind": "food", "grit": 8, "base": 30, "trade": "farmer", "color": Color(0.88, 0.25, 0.16)},
	"tomato_seeds": {"name": "Tomato Seed", "kind": "seed", "crop": "tomato", "base": 31, "color": Color(0.88, 0.25, 0.16)},
	"cucumber": {"name": "Cucumber", "kind": "good", "base": 22, "trade": "farmer", "color": Color(0.35, 0.60, 0.25)},
	"cucumber_seeds": {"name": "Cucumber Seed", "kind": "seed", "crop": "cucumber", "base": 23, "color": Color(0.35, 0.60, 0.25)},
	"squash": {"name": "Squash", "kind": "good", "base": 30, "trade": "farmer", "color": Color(0.91, 0.69, 0.25)},
	"squash_seeds": {"name": "Squash Seed", "kind": "seed", "crop": "squash", "base": 21, "color": Color(0.91, 0.69, 0.25)},
	"sugar_beet": {"name": "Sugar Beet", "kind": "good", "base": 45, "trade": "farmer", "color": Color(0.93, 0.88, 0.78)},
	"sugar_beet_seeds": {"name": "Sugar Beet Seed", "kind": "seed", "crop": "sugar_beet", "base": 24, "color": Color(0.93, 0.88, 0.78)},
	"asparagus": {"name": "Asparagus", "kind": "good", "base": 60, "trade": "farmer", "color": Color(0.48, 0.66, 0.38)},
	"asparagus_seeds": {"name": "Asparagus Crowns", "kind": "seed", "crop": "asparagus", "base": 162, "color": Color(0.48, 0.66, 0.38)},
	"strawberry": {"name": "Strawberry", "kind": "food", "grit": 10, "base": 40, "trade": "farmer", "color": Color(0.88, 0.19, 0.23)},
	"strawberry_seeds": {"name": "Strawberry Runners", "kind": "seed", "crop": "strawberry", "base": 56, "color": Color(0.88, 0.19, 0.23)},
	"rhubarb": {"name": "Rhubarb", "kind": "good", "base": 45, "trade": "farmer", "color": Color(0.82, 0.29, 0.42)},
	"rhubarb_seeds": {"name": "Rhubarb Crown", "kind": "seed", "crop": "rhubarb", "base": 122, "color": Color(0.82, 0.29, 0.42)},
	"melon": {"name": "Melon", "kind": "food", "grit": 20, "base": 120, "trade": "farmer", "color": Color(0.60, 0.82, 0.44)},
	"melon_seeds": {"name": "Melon Seed", "kind": "seed", "crop": "melon", "base": 42, "color": Color(0.60, 0.82, 0.44)},
	"blueberry": {"name": "Blueberries", "kind": "food", "grit": 8, "base": 35, "trade": "farmer", "color": Color(0.29, 0.35, 0.69)},
	"blueberry_seeds": {"name": "Blueberry Bush", "kind": "seed", "crop": "blueberry", "base": 158, "color": Color(0.29, 0.35, 0.69)},
	"raspberry": {"name": "Raspberries", "kind": "food", "grit": 8, "base": 38, "trade": "farmer", "color": Color(0.82, 0.23, 0.35)},
	"raspberry_seeds": {"name": "Raspberry Canes", "kind": "seed", "crop": "raspberry", "base": 171, "color": Color(0.82, 0.23, 0.35)},
	"grapes": {"name": "Grapes", "kind": "food", "grit": 10, "base": 55, "trade": "farmer", "color": Color(0.48, 0.23, 0.54)},
	"grapes_seeds": {"name": "Grape Vine", "kind": "seed", "crop": "grapes", "base": 248, "color": Color(0.48, 0.23, 0.54)},
	"lingonberry": {"name": "Lingonberries", "kind": "food", "grit": 8, "base": 50, "trade": "farmer", "color": Color(0.75, 0.16, 0.23)},
	"lingonberry_seeds": {"name": "Lingonberry Bush", "kind": "seed", "crop": "lingonberry", "base": 225, "color": Color(0.75, 0.16, 0.23)},
	"sunflower": {"name": "Sunflower", "kind": "good", "base": 40, "trade": "farmer", "color": Color(0.94, 0.75, 0.13)},
	"sunflower_seeds": {"name": "Sunflower Seed", "kind": "seed", "crop": "sunflower", "base": 14, "color": Color(0.94, 0.75, 0.13)},
	"rapeseed": {"name": "Rapeseed", "kind": "good", "base": 42, "trade": "farmer", "color": Color(0.91, 0.88, 0.25)},
	"rapeseed_seeds": {"name": "Rapeseed", "kind": "seed", "crop": "rapeseed", "base": 22, "color": Color(0.91, 0.88, 0.25)},
	"hops": {"name": "Hops", "kind": "good", "base": 50, "trade": "farmer", "color": Color(0.66, 0.82, 0.44)},
	"hops_seeds": {"name": "Hop Rhizome", "kind": "seed", "crop": "hops", "base": 225, "color": Color(0.66, 0.82, 0.44)},
	"lavender": {"name": "Lavender", "kind": "good", "base": 55, "trade": "farmer", "color": Color(0.60, 0.48, 0.82)},
	"lavender_seeds": {"name": "Lavender Cutting", "kind": "seed", "crop": "lavender", "base": 148, "color": Color(0.60, 0.48, 0.82)},
	"chamomile": {"name": "Chamomile", "kind": "good", "base": 35, "trade": "farmer", "color": Color(0.94, 0.94, 0.75)},
	"chamomile_seeds": {"name": "Chamomile Seed", "kind": "seed", "crop": "chamomile", "base": 37, "color": Color(0.94, 0.94, 0.75)},
	"tea": {"name": "Tea Leaves", "kind": "good", "base": 80, "trade": "farmer", "color": Color(0.29, 0.48, 0.23)},
	"tea_seeds": {"name": "Tea Bush", "kind": "seed", "crop": "tea", "base": 216, "color": Color(0.29, 0.48, 0.23)},
	"saffron": {"name": "Saffron", "kind": "good", "base": 300, "trade": "farmer", "color": Color(0.88, 0.29, 0.10)},
	"saffron_seeds": {"name": "Saffron Corms", "kind": "seed", "crop": "saffron", "base": 105, "color": Color(0.88, 0.29, 0.10)},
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
	# the two rarest ores, deep under the Old Town (Alex, Dec 17)
	"strayheart_ore": {"name": "Strayheart Ore", "kind": "good", "base": 260, "trade": "smith", "color": Color(0.35, 0.8, 0.78),
		"desc": "Matter from another star's system, caught in the world's heart while it was still molten. Far heavier than it looks."},
	"coldstar_shard": {"name": "Coldstar Shard", "kind": "good", "base": 950, "trade": "smith", "color": Color(0.88, 0.94, 1.0),
		"desc": "A sliver of a dead white dwarf star, long gone cold. A thimbleful outweighs an anvil."},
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
	# --- Dec 18 additions. regrow = days between later harvests (0 = replant); perennial = stays in the ground all year.
	# source = who sells the seed; a place name = seeds come from there once it opens.
	"barley": {"days": 4, "yield": "barley", "amount": [1, 2], "seasons": [0, 2], "color": Color(0.85, 0.75, 0.44), "regrow": 0, "perennial": false, "source": "maren"},
	"oats": {"days": 5, "yield": "oats", "amount": [1, 2], "seasons": [0, 2], "color": Color(0.88, 0.82, 0.56), "regrow": 0, "perennial": false, "source": "maren"},
	"rye": {"days": 6, "yield": "rye", "amount": [1, 2], "seasons": [2, 3], "color": Color(0.69, 0.56, 0.38), "regrow": 0, "perennial": false, "source": "Frostcap"},
	"buckwheat": {"days": 3, "yield": "buckwheat", "amount": [1, 2], "seasons": [1], "color": Color(0.63, 0.48, 0.35), "regrow": 0, "perennial": false, "source": "saffi"},
	"rice": {"days": 10, "yield": "rice", "amount": [2, 3], "seasons": [1], "color": Color(0.94, 0.93, 0.85), "regrow": 0, "perennial": false, "source": "Reed Lake"},
	"flax": {"days": 7, "yield": "flax", "amount": [1, 2], "seasons": [0], "color": Color(0.54, 0.66, 0.85), "regrow": 0, "perennial": false, "source": "saffi"},
	"hemp": {"days": 8, "yield": "hemp", "amount": [1, 2], "seasons": [1], "color": Color(0.42, 0.60, 0.29), "regrow": 0, "perennial": false, "source": "saffi"},
	"indigo": {"days": 10, "yield": "indigo", "amount": [1, 1], "seasons": [1], "color": Color(0.23, 0.29, 0.60), "regrow": 0, "perennial": false, "source": "the Isles"},
	"madder": {"days": 12, "yield": "madder", "amount": [1, 2], "seasons": [1, 2], "color": Color(0.69, 0.20, 0.16), "regrow": 0, "perennial": false, "source": "saffi"},
	"weld": {"days": 6, "yield": "weld", "amount": [1, 2], "seasons": [0], "color": Color(0.91, 0.82, 0.25), "regrow": 0, "perennial": false, "source": "maren"},
	"woad": {"days": 8, "yield": "woad", "amount": [1, 2], "seasons": [0, 1], "color": Color(0.29, 0.42, 0.63), "regrow": 0, "perennial": false, "source": "Saltmere Coast"},
	"alfalfa": {"days": 5, "yield": "alfalfa", "amount": [2, 3], "seasons": [0, 1], "color": Color(0.54, 0.69, 0.31), "regrow": 3, "perennial": false, "source": "maren"},
	"clover": {"days": 4, "yield": "clover", "amount": [2, 3], "seasons": [0, 1], "color": Color(0.78, 0.44, 0.63), "regrow": 0, "perennial": false, "source": "maren"},
	"mangel": {"days": 7, "yield": "mangel", "amount": [1, 2], "seasons": [2, 3], "color": Color(0.78, 0.42, 0.35), "regrow": 0, "perennial": false, "source": "saffi"},
	"field_peas": {"days": 5, "yield": "field_peas", "amount": [2, 3], "seasons": [0], "color": Color(0.60, 0.72, 0.38), "regrow": 0, "perennial": false, "source": "maren"},
	"carrot": {"days": 4, "yield": "carrot", "amount": [1, 2], "seasons": [0, 2], "color": Color(0.91, 0.50, 0.16), "regrow": 0, "perennial": false, "source": "maren"},
	"onion": {"days": 6, "yield": "onion", "amount": [1, 2], "seasons": [0], "color": Color(0.85, 0.66, 0.41), "regrow": 0, "perennial": false, "source": "maren"},
	"garlic": {"days": 8, "yield": "garlic", "amount": [1, 2], "seasons": [2], "color": Color(0.93, 0.89, 0.83), "regrow": 0, "perennial": false, "source": "saffi"},
	"cabbage": {"days": 7, "yield": "cabbage", "amount": [1, 1], "seasons": [0, 3], "color": Color(0.54, 0.75, 0.38), "regrow": 0, "perennial": false, "source": "maren"},
	"kale": {"days": 5, "yield": "kale", "amount": [1, 2], "seasons": [3], "color": Color(0.29, 0.48, 0.29), "regrow": 4, "perennial": false, "source": "Frostcap"},
	"leek": {"days": 6, "yield": "leek", "amount": [1, 2], "seasons": [2, 3], "color": Color(0.66, 0.78, 0.50), "regrow": 0, "perennial": false, "source": "saffi"},
	"parsnip": {"days": 4, "yield": "parsnip", "amount": [1, 2], "seasons": [0], "color": Color(0.93, 0.88, 0.69), "regrow": 0, "perennial": false, "source": "maren"},
	"beetroot": {"days": 5, "yield": "beetroot", "amount": [1, 2], "seasons": [1, 2], "color": Color(0.54, 0.16, 0.29), "regrow": 0, "perennial": false, "source": "maren"},
	"radish": {"days": 3, "yield": "radish", "amount": [1, 2], "seasons": [0], "color": Color(0.88, 0.29, 0.35), "regrow": 0, "perennial": false, "source": "maren"},
	"peas": {"days": 6, "yield": "peas", "amount": [2, 3], "seasons": [0], "color": Color(0.48, 0.72, 0.31), "regrow": 3, "perennial": false, "source": "maren"},
	"green_beans": {"days": 7, "yield": "green_beans", "amount": [2, 3], "seasons": [1], "color": Color(0.35, 0.63, 0.25), "regrow": 3, "perennial": false, "source": "saffi"},
	"tomato": {"days": 8, "yield": "tomato", "amount": [1, 2], "seasons": [1], "color": Color(0.88, 0.25, 0.16), "regrow": 3, "perennial": false, "source": "saffi"},
	"cucumber": {"days": 6, "yield": "cucumber", "amount": [1, 2], "seasons": [1], "color": Color(0.35, 0.60, 0.25), "regrow": 3, "perennial": false, "source": "saffi"},
	"squash": {"days": 7, "yield": "squash", "amount": [1, 1], "seasons": [1, 2], "color": Color(0.91, 0.69, 0.25), "regrow": 4, "perennial": false, "source": "saffi"},
	"sugar_beet": {"days": 9, "yield": "sugar_beet", "amount": [1, 2], "seasons": [2], "color": Color(0.93, 0.88, 0.78), "regrow": 0, "perennial": false, "source": "saffi"},
	"asparagus": {"days": 14, "yield": "asparagus", "amount": [1, 2], "seasons": [0], "color": Color(0.48, 0.66, 0.38), "regrow": 3, "perennial": true, "source": "Saltmere Coast"},
	"strawberry": {"days": 8, "yield": "strawberry", "amount": [1, 3], "seasons": [0], "color": Color(0.88, 0.19, 0.23), "regrow": 4, "perennial": false, "source": "saffi"},
	"rhubarb": {"days": 10, "yield": "rhubarb", "amount": [1, 2], "seasons": [0], "color": Color(0.82, 0.29, 0.42), "regrow": 5, "perennial": true, "source": "maren"},
	"melon": {"days": 11, "yield": "melon", "amount": [1, 1], "seasons": [1], "color": Color(0.60, 0.82, 0.44), "regrow": 0, "perennial": false, "source": "the Isles"},
	"blueberry": {"days": 12, "yield": "blueberry", "amount": [2, 3], "seasons": [1], "color": Color(0.29, 0.35, 0.69), "regrow": 4, "perennial": true, "source": "saffi"},
	"raspberry": {"days": 12, "yield": "raspberry", "amount": [2, 3], "seasons": [1, 2], "color": Color(0.82, 0.23, 0.35), "regrow": 4, "perennial": true, "source": "saffi"},
	"grapes": {"days": 14, "yield": "grapes", "amount": [2, 3], "seasons": [2], "color": Color(0.48, 0.23, 0.54), "regrow": 4, "perennial": true, "source": "the Isles"},
	"lingonberry": {"days": 10, "yield": "lingonberry", "amount": [2, 3], "seasons": [2, 3], "color": Color(0.75, 0.16, 0.23), "regrow": 5, "perennial": true, "source": "Frostcap"},
	"sunflower": {"days": 8, "yield": "sunflower", "amount": [1, 1], "seasons": [1], "color": Color(0.94, 0.75, 0.13), "regrow": 0, "perennial": false, "source": "maren"},
	"rapeseed": {"days": 7, "yield": "rapeseed", "amount": [1, 2], "seasons": [0], "color": Color(0.91, 0.88, 0.25), "regrow": 0, "perennial": false, "source": "saffi"},
	"hops": {"days": 14, "yield": "hops", "amount": [2, 3], "seasons": [1, 2], "color": Color(0.66, 0.82, 0.44), "regrow": 5, "perennial": true, "source": "saffi"},
	"lavender": {"days": 12, "yield": "lavender", "amount": [1, 2], "seasons": [1], "color": Color(0.60, 0.48, 0.82), "regrow": 6, "perennial": true, "source": "ashby"},
	"chamomile": {"days": 6, "yield": "chamomile", "amount": [1, 2], "seasons": [0, 1], "color": Color(0.94, 0.94, 0.75), "regrow": 4, "perennial": false, "source": "ashby"},
	"tea": {"days": 14, "yield": "tea", "amount": [1, 2], "seasons": [0, 1], "color": Color(0.29, 0.48, 0.23), "regrow": 5, "perennial": true, "source": "the Isles"},
	"saffron": {"days": 15, "yield": "saffron", "amount": [1, 1], "seasons": [2], "color": Color(0.88, 0.29, 0.10), "regrow": 0, "perennial": false, "source": "the Isles"},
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
## Mining: how many points of damage each rock takes before it breaks, and how
## much a swing does by pickaxe level (1 copper-and-wood, 2 iron). The Smith's
## Strong Swing perk adds 1. Deeper ores are denser: Coldstar is a white dwarf's heart.
const ROCK_HP := {"stone": 3, "coal": 4, "ore": 6, "strayheart": 14, "coldstar": 24}
const PICK_POWER := [0, 1, 2]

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

# --- Trade skills ------------------------------------------------------------------
# Each trade has three skills that level up from the work itself (0-10).
# A skill's unlocks are buildings: station kits Otto sells ("kit") or bigger
# buildings that come in a later build ("later": shown on the skills page as a goal).
const SKILL_XP := [0, 40, 100, 180, 280, 400, 550, 730, 940, 1180, 1450]   # total xp for each level
const SKILLS := {
	"fieldwork": {"trade": "farmer", "name": "Fieldwork", "text": "Tilling, watering, planting, harvesting",
		"unlocks": [[2, "mill", "Hand Mill kit"], [5, "", "Seed shed (later)"], [8, "", "Glasshouse (later)"]]},
	"orchard": {"trade": "farmer", "name": "Orchards & Vines", "text": "Crops that stay and fruit again",
		"unlocks": [[3, "", "Trellis rows (later)"], [6, "", "Cider press (later)"]]},
	"milling": {"trade": "farmer", "name": "Milling", "text": "Grinding grain into flour",
		"unlocks": [[3, "", "Water mill at Mill Green (later)"], [6, "", "Granary (later)"]]},
	"husbandry": {"trade": "rancher", "name": "Husbandry", "text": "Feeding and caring for animals",
		"unlocks": [[3, "", "Bigger pen (later)"], [6, "", "Hay barn (later)"]]},
	"dairy": {"trade": "rancher", "name": "Dairy", "text": "Milking and churning",
		"unlocks": [[2, "churn", "Butter Churn kit"], [5, "", "Dairy house (later)"]]},
	"hides": {"trade": "rancher", "name": "Hides & Wool", "text": "Shearing, tanning leather",
		"unlocks": [[3, "", "Tannery (later)"], [6, "", "Shearing shed (later)"]]},
	"sewing": {"trade": "tailor", "name": "Sewing", "text": "Shirts, boots, coats at the bench",
		"unlocks": [[3, "loom", "Loom kit"], [6, "", "Tailor's workroom (later)"]]},
	"weaving": {"trade": "tailor", "name": "Weaving", "text": "Cloth and wool cloth at the loom",
		"unlocks": [[4, "", "Dye house (later)"], [7, "", "Spinning mill (later)"]]},
	"finery": {"trade": "tailor", "name": "Fine Tailoring", "text": "Dresses, tailored coats, ribbons",
		"unlocks": [[5, "", "Dress shop window (later)"]]},
	"kitchen": {"trade": "cook", "name": "Kitchen", "text": "Stove dishes: bread, stew, soup",
		"unlocks": [[2, "oven", "Brick Oven kit"], [4, "cellar", "Cheese Cellar kit"]]},
	"baking": {"trade": "cook", "name": "Baking", "text": "Pies, cakes, cornbread in the oven",
		"unlocks": [[5, "", "Bakehouse (later)"]]},
	"preserving": {"trade": "cook", "name": "Preserving", "text": "Cheese and aged cheese",
		"unlocks": [[4, "", "Smokehouse (later)"], [7, "", "Root cellar (later)"]]},
	"mining": {"trade": "smith", "name": "Mining", "text": "Quarry rocks and delve ore",
		"unlocks": [[3, "smelter", "Smelter kit"], [6, "", "Quarry hoist (later)"]]},
	"smelting": {"trade": "smith", "name": "Smelting", "text": "Iron bars and steel",
		"unlocks": [[4, "", "Blast furnace (later)"]]},
	"forging": {"trade": "smith", "name": "Forging", "text": "Tools, horseshoes, knives, lanterns",
		"unlocks": [[5, "", "Tool shop (later)"], [8, "", "Trip hammer (later)"]]},
}
## Which skill a station job trains (recipes listed in SKILL_OF_RECIPE win).
const SKILL_OF_STATION := {"bench": "sewing", "loom": "weaving", "rack": "hides", "churn": "dairy",
	"mill": "milling", "stove": "kitchen", "oven": "baking", "cellar": "preserving",
	"forge": "forging", "smelter": "smelting"}
const SKILL_OF_RECIPE := {"iron_bar": "smelting", "cheese": "preserving",
	"fine_dress": "finery", "tailored_coat": "finery", "ribbon": "finery"}

# --- Villagers -----------------------------------------------------------------------
# A villager with a "trade" owns that trade's property until you buy them out.
# sells / buys: [item, price]. buys = "all" means they buy anything at a road price.
const NPCS := {
	"maren": {
		"loves": ["pumpkin", "butter_cake"], "likes": ["bread", "potato_pie", "corn"], "birthday": [0, 9],
		"name": "Maren Ostby", "trade": "farmer", "tile": Vector2i(19, 72),
		"body": Color(0.45, 0.6, 0.3), "hat": Color(0.85, 0.75, 0.45), "hair": Color(0.55, 0.35, 0.2),
		"role": "Farmer of the Ostby fields",
		"sells": [["wheat_seeds", 12], ["cotton_seeds", 18], ["potato_seeds", 14], ["corn_seeds", 23], ["pumpkin_seeds", 46], ["barley_seeds", 17], ["oats_seeds", 16], ["weld_seeds", 24], ["alfalfa_seeds", 36], ["clover_seeds", 12], ["field_peas_seeds", 16], ["carrot_seeds", 15], ["onion_seeds", 17], ["cabbage_seeds", 14], ["parsnip_seeds", 16], ["beetroot_seeds", 17], ["radish_seeds", 10], ["peas_seeds", 44], ["rhubarb_seeds", 140], ["sunflower_seeds", 16], ["wheat", 34], ["cotton", 40], ["potato", 30]],
		"buys": [],
		"lines": [
			"Soil's good this year. Don't let anyone tell you farming is simple work.",
			"Need seed? I keep the best stock in the valley.",
			"My boy Pip keeps talking about the city. I keep talking about the harvest.",
		],
	},
	"cal": {
		"loves": ["aged_cheese", "steel_knife"], "likes": ["horseshoes", "stew", "leather"], "birthday": [1, 4],
		"name": "Cal Whitlock", "trade": "rancher", "tile": Vector2i(36, 41),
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
		"name": "Ines Varga", "trade": "tailor", "tile": Vector2i(111, 52),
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
		"name": "Hob Pennant", "trade": "cook", "tile": Vector2i(63, 48),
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
		"name": "Greta Strand", "trade": "smith", "tile": Vector2i(153, 48),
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
		"name": "Saffi Dune", "trade": "", "tile": Vector2i(184, 55),
		"body": Color(0.8, 0.55, 0.2), "hat": Color(0.6, 0.2, 0.15), "hair": Color(0.15, 0.1, 0.08),
		"role": "Caravan master",
		"sells": [["wheat_seeds", 16], ["cotton_seeds", 25], ["potato_seeds", 20], ["buckwheat_seeds", 14], ["flax_seeds", 28], ["hemp_seeds", 30], ["madder_seeds", 45], ["mangel_seeds", 12], ["garlic_seeds", 24], ["leek_seeds", 20], ["green_beans_seeds", 48], ["tomato_seeds", 36], ["cucumber_seeds", 26], ["squash_seeds", 24], ["sugar_beet_seeds", 28], ["strawberry_seeds", 64], ["blueberry_seeds", 182], ["raspberry_seeds", 197], ["rapeseed_seeds", 25], ["hops_seeds", 259], ["cotton", 55], ["leather", 95], ["milk", 45], ["iron_ore", 35], ["coal", 28], ["bread", 90]],
		"buys": "all",
		"lines": [
			"Caravan's parked for the season. I'll buy anything at a road price.",
			"I've seen a hundred towns. This one has secrets under its boots.",
			"Prices out east are wild this year. Wild means opportunity.",
		],
	},
	"nell": {
		"loves": ["potato_pie", "butter_cake"], "likes": ["bread", "hat", "cloth"], "birthday": [0, 20],
		"name": "Nell Quill", "trade": "", "tile": Vector2i(83, 29),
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
		"name": "Otto Reeve", "trade": "", "tile": Vector2i(104, 30),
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
	# --- the rest of the town: friends, and six more marriage candidates
	"pip": {
		"loves": ["cornbread", "steel_lantern"], "likes": ["bread", "corn", "hat"], "birthday": [0, 5],
		"name": "Pip Ostby", "trade": "", "tile": Vector2i(27, 62),
		"body": Color(0.35, 0.55, 0.30), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Maren's son, works the fields and wants more",
		"sells": [],
		"buys": [],
		"lines": [
			"Mum says the soil is in our blood. I say it's under my nails. Same thing, I guess.",
			"There's a whole world past the river. I've seen exactly none of it.",
			"If you ever need a hand at the fields, I'm cheap. Very cheap. Please.",
		],
	},
	"junie": {
		"loves": ["aged_cheese", "boots"], "likes": ["milk", "leather", "cornbread"], "birthday": [1, 11],
		"name": "Junie Whitlock", "trade": "", "tile": Vector2i(46, 40),
		"body": Color(0.75, 0.30, 0.30), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Cal's daughter, runs the herd",
		"sells": [],
		"buys": [],
		"lines": [
			"The herd likes me more than Dad. Don't tell him. He knows.",
			"I've been up since four. Talk fast or walk with me.",
			"Every calf born on this ranch has a name. I've never forgotten one.",
		],
	},
	"teo": {
		"loves": ["fine_dress", "ribbon"], "likes": ["cloth", "wool_cloth", "needles"], "birthday": [2, 8],
		"name": "Teo Lark", "trade": "", "tile": Vector2i(114, 52),
		"body": Color(0.90, 0.86, 0.75), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Ines's apprentice tailor",
		"sells": [],
		"buys": [],
		"lines": [
			"Ines says my seams wander. I say they explore.",
			"One day I'll have my own shop. Small. Expensive. Perfect.",
			"You can tell everything about a person from their buttons. Yours are fine. Mostly.",
		],
	},
	"sela": {
		"loves": ["butter_cake", "painting"], "likes": ["pumpkin_soup", "bread", "flowerbox"], "birthday": [3, 3],
		"name": "Sela Pennant", "trade": "", "tile": Vector2i(58, 48),
		"body": Color(0.88, 0.70, 0.25), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Hob's wife, runs the Lantern's front room",
		"sells": [],
		"buys": [],
		"lines": [
			"Hob cooks. I make sure people pay for it. It's a good marriage.",
			"Sit down if you like. Nobody's ever too busy for tea at the Lantern.",
			"I hear every bit of gossip in this town eventually. Usually twice.",
		],
	},
	"ansel": {
		"loves": ["stew", "steel_knife"], "likes": ["iron_bar", "cornbread", "potato_pie"], "birthday": [1, 9],
		"name": "Ansel Strand", "trade": "", "tile": Vector2i(157, 51),
		"body": Color(0.66, 0.20, 0.20), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Greta's brother, works the bellows",
		"sells": [],
		"buys": [],
		"lines": [
			"Greta does the hammering. I do the talking. And the bellows. Mostly the talking.",
			"Ever tried to sleep with a forge going all night? Don't.",
			"I'm stronger than I look. Which is saying something, because I look very strong.",
		],
	},
	"tamsin": {
		"loves": ["butter_cake", "plant"], "likes": ["bread", "ribbon", "corn"], "birthday": [0, 15],
		"name": "Tamsin Reeve", "trade": "", "tile": Vector2i(101, 30),
		"body": Color(0.85, 0.45, 0.55), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Otto's granddaughter",
		"sells": [],
		"buys": [],
		"lines": [
			"Grandpa says I ask too many questions. Why does he say that?",
			"I found a beetle that looks like a tiny knight. Want to see? He's in my pocket.",
			"Miss Quill says the Pact Stone is older than the river. That's very old.",
		],
	},
	"lucan": {
		"loves": ["tailored_coat", "pact_ring"], "likes": ["steel_lantern", "aged_cheese", "fine_dress"], "birthday": [2, 19],
		"name": "Lucan Gilt", "trade": "", "tile": Vector2i(92, 50),
		"body": Color(0.95, 0.93, 0.88), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Agent for a city trading company",
		"sells": [],
		"buys": [],
		"lines": [
			"My employers admire this town. Such a charming little market.",
			"Five trades, five families. Rather inefficient, wouldn't you say?",
			"If you ever want to grow, truly grow, my company could make you an offer.",
		],
	},
	"tobin": {
		"loves": ["steel_lantern", "stew"], "likes": ["coal", "iron_ore", "porridge"], "birthday": [3, 18],
		"name": "Tobin Rook", "trade": "", "tile": Vector2i(156, 57),
		"body": Color(0.48, 0.42, 0.32), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Retired delver who worked the old quarry",
		"sells": [],
		"buys": [],
		"lines": [
			"Forty years under this town. My knees remember every one of them.",
			"The streets below aren't empty. Don't let anyone tell you they are.",
			"My grandson draws maps. I tell him where not to go. He goes anyway.",
		],
	},
	"corin": {
		"loves": ["flare", "old_coin"], "likes": ["wedge", "bread", "hat"], "birthday": [1, 16],
		"name": "Corin Rook", "trade": "", "tile": Vector2i(80, 49),
		"body": Color(0.85, 0.80, 0.69), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Tobin's grandson, maps the buried streets",
		"sells": [],
		"buys": [],
		"lines": [
			"I'm mapping the old streets under town, one lantern at a time.",
			"Grandpa won't go down anymore. So I go for both of us.",
			"Found a shop sign down there yesterday. The same mark as your store's.",
		],
	},
	"wren": {
		"loves": ["steel_knife", "tailored_coat"], "likes": ["boots", "cheese", "cornbread"], "birthday": [0, 17],
		"name": "Wren Halloway", "trade": "", "tile": Vector2i(72, 88),
		"body": Color(0.94, 0.92, 0.89), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Keeps the ferry on the Mill River",
		"sells": [],
		"buys": [],
		"lines": [
			"Ferry runs when I say it runs. Today I said maybe.",
			"The river remembers things. It brings them back up in spring.",
			"Moss is my brother. If he's bothering you, I'm sorry. If he's not, give it a minute.",
		],
	},
	"moss": {
		"loves": ["pumpkin", "cornbread"], "likes": ["bread", "corn", "plant"], "birthday": [1, 2],
		"name": "Moss Halloway", "trade": "", "tile": Vector2i(68, 88),
		"body": Color(0.30, 0.48, 0.35), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Wren's little brother",
		"sells": [],
		"buys": [],
		"lines": [
			"Wren says I can drive the ferry when I'm taller. I'm almost taller.",
			"I caught a fish THIS big. Okay, this big. Okay, I saw a fish.",
			"Do you sell frogs? You should sell frogs.",
		],
	},
	"ashby": {
		"loves": ["pumpkin_soup", "wool_cloth"], "likes": ["potato", "plant", "porridge"], "birthday": [2, 11],
		"name": "Granny Ashby", "trade": "", "tile": Vector2i(112, 111),
		"body": Color(0.48, 0.54, 0.35), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Herbalist of the Eastwood",
		"sells": [["lavender_seeds", 170], ["chamomile_seeds", 43]],
		"buys": [],
		"lines": [
			"Everything in the Eastwood is medicine or poison. Mostly it's both.",
			"Your great-aunt bought willow bark from me every autumn. Bad knees. Good woman.",
			"Sit, sit. You're too young to look that tired.",
		],
	},
	"dessa": {
		"loves": ["hollow_dust", "steel_lantern"], "likes": ["ribbon", "aged_cheese", "painting"], "birthday": [3, 10],
		"name": "Dessa Marlow", "trade": "", "tile": Vector2i(95, 50),
		"body": Color(0.23, 0.12, 0.23), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Apothecary on the square",
		"sells": [],
		"buys": [],
		"lines": [
			"Tonics, tinctures, and the occasional regret. What can I get you?",
			"Granny Ashby grows it. I bottle it. We argue about the labels.",
			"Don't touch the black jar. No, the other black jar.",
		],
	},
	"pryor": {
		"loves": ["aged_cheese", "bookshelf"], "likes": ["porridge", "stew", "coat"], "birthday": [0, 12],
		"name": "Doc Pryor", "trade": "", "tile": Vector2i(92, 33),
		"body": Color(0.54, 0.66, 0.78), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Town doctor",
		"sells": [],
		"buys": [],
		"lines": [
			"Eat something warm, sleep a full night, and don't go down the well. That's most of medicine.",
			"I've stitched up half this town. The other half is too stubborn to come in.",
			"Delvers' coughs are getting more common. I'd like to know why.",
		],
	},
	"bram": {
		"loves": ["steel_lantern", "stew"], "likes": ["bread", "cheese", "lamp"], "birthday": [2, 5],
		"name": "Bram Tolliver", "trade": "", "tile": Vector2i(86, 48),
		"body": Color(0.50, 0.35, 0.20), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Fiddler and lamplighter",
		"sells": [],
		"buys": [],
		"lines": [
			"I light the lamps at dusk and play till someone tells me to stop. Nobody ever does.",
			"A town's only as good as its songs. Ours are pretty good.",
			"Come by the Lantern on festival nights. I'll play you something.",
		],
	},
	"thorne": {
		"loves": ["pact_ring", "old_coin"], "likes": ["cloth", "bread", "flowerbox"], "birthday": [3, 1],
		"name": "Ilse Thorne", "trade": "", "tile": Vector2i(86, 55),
		"body": Color(0.88, 0.88, 0.84), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Keeper of the Pact Stone",
		"sells": [],
		"buys": [],
		"lines": [
			"The stone remembers every promise made in this square.",
			"Six houses swore an oath here. The words are worn, but the oath isn't.",
			"Walk soft near the stone. It's older than any of us.",
		],
	},
	"lyle": {
		"loves": ["coat", "steel_knife"], "likes": ["bread", "needles", "table"], "birthday": [1, 20],
		"name": "Lyle Brandt", "trade": "", "tile": Vector2i(190, 54),
		"body": Color(0.24, 0.35, 0.56), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Postmaster on the east road",
		"sells": [],
		"buys": [],
		"lines": [
			"Letters for half the town and none for me. Again.",
			"That city company sends a lot of mail lately. I don't read it. Much.",
			"If it's got a stamp, I'll carry it. If it hasn't, I'll still carry it, but I'll sigh.",
		],
	},
	"joss": {
		"loves": ["stew", "flare"], "likes": ["porridge", "coat", "cornbread"], "birthday": [0, 1],
		"name": "Joss Harrow", "trade": "", "tile": Vector2i(180, 57),
		"body": Color(0.29, 0.29, 0.35), "hat": Color(0.25, 0.2, 0.15), "hair": Color(0.3, 0.2, 0.12),
		"role": "Night watchman",
		"sells": [],
		"buys": [],
		"lines": [
			"I walk the town all night. You'd be surprised who's out at three in the morning.",
			"Lights in the old well again last week. I didn't go look.",
			"Sleep well, shopkeeper. Somebody's awake so you can.",
		],
	},
}

# --- Properties and buy-outs ------------------------------------------------------------
# Every trade has a home on the map. "land" is the yard where you can place
# stations and furniture outdoors once you own it. You start owning your own trade's property
# (your shop's front door is there). To take on another trade you buy out that
# villager: it costs coins AND their friendship. A struggling business sells cheaper.
const PROPERTIES := {
	"tailor": {"name": "Varga Tailoring", "door": Vector2i(111, 50), "owner": "ines", "land": Rect2i(116, 45, 3, 5)},
	"cook": {"name": "The Lantern", "door": Vector2i(61, 46), "owner": "hob", "land": Rect2i(67, 39, 5, 7)},
	"smith": {"name": "Strand Smithy", "door": Vector2i(153, 46), "owner": "greta", "land": Rect2i(148, 48, 10, 3)},
	"rancher": {"name": "Whitlock Ranch", "door": Vector2i(33, 43), "owner": "cal", "land": Rect2i(24, 45, 8, 6)},
	"farmer": {"name": "Ostby Farm", "door": Vector2i(20, 68), "owner": "maren", "land": Rect2i(15, 71, 10, 5)},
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
	"maren": {"tile": Vector2i(60, 50), "role": "Sold the Ostby fields, lodges at the Lantern now", "lines": [
		"You own my fields now. I hope you're kind to the soil. It remembers.",
		"I do odd jobs at the Lantern. Pip says we should leave town. I'm not ready.",
		"The money was good. It won't last forever, but it was good."]},
	"ines": {"tile": Vector2i(100, 47), "role": "Sold Varga Tailoring, lives above the square", "lines": [
		"My eyes were going anyway. Still, it's strange watching someone else run my shop.",
		"Forty years with a needle. Now I count coins and wait.",
		"Teo went to the city. I stayed. One of us was wrong."]},
	"cal": {"tile": Vector2i(176, 55), "role": "Sold Whitlock Ranch, rents a room on the east road", "lines": [
		"Three generations of Whitlocks, and I signed it away in an afternoon.",
		"Junie won't talk about it. Neither will I.",
		"Treat those animals right. They know when you don't."]},
	"hob": {"tile": Vector2i(80, 40), "role": "Sold the Lantern, sleeps at his sister's", "lines": [
		"I still wake at four to knead dough nobody needs from me.",
		"Sela says the money will see us through. Sela is usually right. Usually.",
		"You cook? Then cook well. This town deserves a warm meal."]},
	"greta": {"tile": Vector2i(138, 50), "role": "Sold the smithy, stays with Ansel", "lines": [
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
const TENT_VILLAGE := [Vector2i(101, 107), Vector2i(105, 107), Vector2i(109, 107), Vector2i(103, 111), Vector2i(107, 111)]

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
# Alex chose a Stardew-sized romance cast: twelve marriage candidates, open to
# any player. Everyone else is a friend only. Edit ROMANCEABLE to change it.
# 8 hearts: give a Hearth Ribbon (Ines sells it; or sew one from cloth) to start courting.
# 10 hearts while courting: give a Pact Ring (Greta sells it; or forge steel + an old coin).
# Your spouse lives in your shop's home, works their trade by day, and brings
# something from it most mornings.
const ROMANCEABLE := ["junie", "greta", "nell", "saffi", "wren", "dessa", "pip", "teo", "ansel", "lucan", "corin", "bram"]
const RIBBON_HEARTS := 8
const RING_HEARTS := 10
const SPOUSE_GIFTS := {   # what your spouse brings home: [item, count]
	"maren": ["wheat", 3], "cal": ["milk", 2], "ines": ["cloth", 1], "hob": ["stew", 1],
	"greta": ["iron_bar", 2], "saffi": ["old_coin", 1], "nell": ["bread", 2], "otto": ["coal", 3],
	"junie": ["milk", 2], "wren": ["cheese", 1], "dessa": ["hollow_dust", 1], "pip": ["corn", 3],
	"teo": ["cloth", 1], "ansel": ["coal", 3], "lucan": ["old_coin", 1], "corin": ["iron_ore", 3], "bram": ["bread", 2],
}
const SPOUSE_LINES := [
	"I left the kettle on for you. Don't let it boil dry this time.",
	"Busy day? Come sit for a minute before you go back out.",
	"I keep thinking about the Pact Stone. Six houses, and somehow we ended up sharing one.",
	"The shop smelled like sawdust and coin this morning. I like it.",
	"If you're heading out, take something to eat. I mean it.",
	"Your great-aunt would have liked me. I'm almost sure of it.",
]
const SPOUSE_SPOT := Vector2i(-1, -1)   # unused: your spouse now keeps your shop room (routines.gd)

## "First steps": a short checklist on screen for a new store. It hides once done.
const GOALS := [
	["stock", "Put goods on a shelf in your shop"],
	["make", "Make or plant something"],
	["buy", "Buy supplies from a villager"],
	["sell", "Sell 3 goods to customers"],
	["talk", "Talk to 3 villagers"],
	["board", "Read the market board in the square"],
	["sleep", "Sleep in your bed to end the day"],
]

## The "make" step names your own trade's first job, so day one has a clear start.
const GOAL_MAKE := {"tailor": "Sew a shirt at your bench (3 cotton)", "cook": "Bake bread at your stove (2 wheat)",
	"smith": "Smelt an iron bar at your forge", "rancher": "Tan leather on your rack", "farmer": "Till and plant seeds in your field"}
const GOAL_HINT := {"buy": "Buy supplies from a villager (M: map)"}

const GIFT_POINTS := {"loved": 80, "liked": 45, "neutral": 20}

# Heart scenes: shown once, the first time you talk to someone at that many hearts.
const HEART_EVENTS := {
	"maren": {4: "Maren pulls a dry seed head from her pocket. \"My grandmother's wheat. Older than the bridge. I've kept a jar of it every year since she died. If anything happens to the fields, plant these.\" She presses three seeds into your hand.",
		8: "Maren is quiet for a long time. \"Pip's leaving for the city in spring. I told him to go. A farm can hold a family, or it can hold them back.\" She smiles, tired. \"You've made this town feel less like a trap. Thank you.\""},
	"cal": {4: "Cal shows you a brand iron shaped like a horn. \"The Whitlock mark. It's on the Pact Stone too, you know. Grandad said our family swore to keep the town fed with meat and leather, so long as the store never kept a herd.\"",
		8: "\"Junie's better with the animals than I ever was,\" Cal admits. \"If anything happens to the ranch, she'll be the one who loses most.\" He looks at you hard. \"I trust you. Don't make me wrong about that.\""},
	"ines": {4: "Ines unrolls a faded pattern. \"Your great-aunt's coat. I made it forty years ago. She paid me in coin and never once asked me to teach her. Said a shopkeeper shouldn't know how to sew. Strange woman.\"",
		8: "\"My eyes are going,\" Ines says plainly. \"Teo won't be ready for years. When I stop, Kettle Crossing will have no tailor but whoever's clever enough to buy the name.\" She glances at your store sign and says nothing else."},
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
const FESTIVAL_SPOTS := [Vector2i(82, 49), Vector2i(85, 48), Vector2i(88, 49), Vector2i(90, 52), Vector2i(88, 55), Vector2i(85, 56), Vector2i(82, 55), Vector2i(80, 52)]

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

