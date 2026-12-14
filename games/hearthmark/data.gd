extends RefCounted
## Hearthmark game data. All names are placeholders for Alex to change.

const TILE := 32
const DAY_START := 360          # 6:00 AM, in game minutes
const DAY_END := 1560           # 2:00 AM next day
const SHOP_OPEN := 540          # 9:00 AM
const SHOP_CLOSE := 1080        # 6:00 PM
const SECONDS_PER_MINUTE := 0.5 # one game hour = 30 real seconds
const SEASON_DAYS := 21
const SEASONS := ["Spring", "Summer", "Autumn", "Winter"]
const MAX_ENERGY := 100
const HOTBAR := 14

const TRADES := {
	"farmer": "Farmer",
	"rancher": "Rancher",
	"tailor": "Tailor",
	"cook": "Cook",
	"smith": "Smith",
}

# kind: tool, seed, good, food
const ITEMS := {
	"hoe": {"name": "Hoe", "kind": "tool", "color": Color(0.55, 0.4, 0.25)},
	"can": {"name": "Watering Can", "kind": "tool", "color": Color(0.35, 0.55, 0.75)},
	"wheat_seeds": {"name": "Wheat Seeds", "kind": "seed", "crop": "wheat", "base": 10, "color": Color(0.85, 0.75, 0.45)},
	"cotton_seeds": {"name": "Cotton Seeds", "kind": "seed", "crop": "cotton", "base": 15, "color": Color(0.9, 0.9, 0.8)},
	"wheat": {"name": "Wheat", "kind": "good", "base": 28, "trade": "farmer", "color": Color(0.93, 0.8, 0.35)},
	"cotton": {"name": "Cotton", "kind": "good", "base": 34, "trade": "farmer", "color": Color(0.97, 0.97, 0.95)},
	"leather": {"name": "Leather", "kind": "good", "base": 60, "trade": "rancher", "color": Color(0.55, 0.32, 0.18)},
	"shirt": {"name": "Cotton Shirt", "kind": "good", "base": 150, "trade": "tailor", "color": Color(0.75, 0.85, 0.95)},
	"gloves": {"name": "Work Gloves", "kind": "good", "base": 140, "trade": "tailor", "color": Color(0.7, 0.5, 0.3)},
	"hat": {"name": "Wide-Brim Hat", "kind": "good", "base": 190, "trade": "tailor", "color": Color(0.6, 0.45, 0.3)},
	"boots": {"name": "Leather Boots", "kind": "good", "base": 230, "trade": "tailor", "color": Color(0.4, 0.25, 0.15)},
	"bread": {"name": "Crusty Bread", "kind": "food", "energy": 25, "base": 30, "trade": "cook", "color": Color(0.8, 0.6, 0.35)},
	"stew": {"name": "Hearty Stew", "kind": "food", "energy": 45, "base": 50, "trade": "cook", "color": Color(0.7, 0.35, 0.2)},
}

const CROPS := {
	"wheat": {"days": 4, "yield": "wheat", "color": Color(0.9, 0.78, 0.3)},
	"cotton": {"days": 6, "yield": "cotton", "color": Color(0.98, 0.98, 0.95)},
}

# Sewing bench recipes. Non-tailors take twice as long.
const RECIPES := [
	{"id": "shirt", "needs": {"cotton": 3}, "minutes": 60},
	{"id": "gloves", "needs": {"cotton": 1, "leather": 1}, "minutes": 60},
	{"id": "hat", "needs": {"cotton": 2, "leather": 1}, "minutes": 70},
	{"id": "boots", "needs": {"leather": 2}, "minutes": 90},
]

const PRICE_TIERS := [0.85, 1.0, 1.2, 1.45]
const PRICE_TIER_NAMES := ["Low", "Fair", "High", "Steep"]

const PERKS := {
	"green_thumb": {"path": "farmer", "name": "Green Thumb", "cost": 1, "text": "Crops grow one day faster."},
	"strong_back": {"path": "farmer", "name": "Strong Back", "cost": 1, "text": "Farm work costs less energy."},
	"bumper_crop": {"path": "farmer", "name": "Bumper Crop", "cost": 2, "text": "25% chance of a double harvest."},
	"quick_stitch": {"path": "tailor", "name": "Quick Stitch", "cost": 1, "text": "Sewing takes half the time."},
	"fine_seams": {"path": "tailor", "name": "Fine Seams", "cost": 1, "text": "Clothes you make sell for 25% more."},
	"thrifty_cuts": {"path": "tailor", "name": "Thrifty Cuts", "cost": 2, "text": "20% chance to save a material."},
}

# Villagers. "trade" villagers are missing from a run that starts in that trade.
const NPCS := {
	"maren": {
		"name": "Maren Ostby", "trade": "farmer", "tile": Vector2i(15, 37),
		"body": Color(0.45, 0.6, 0.3), "hat": Color(0.85, 0.75, 0.45),
		"role": "Farmer of the Ostby fields",
		"sells": [["wheat_seeds", 12], ["cotton_seeds", 18], ["wheat", 34], ["cotton", 40]],
		"buys": [],
		"lines": [
			"Soil's good this year. Don't let anyone tell you farming is simple work.",
			"Need seed? I keep the best stock in the valley.",
			"My boy Pip keeps talking about the city. I keep talking about the harvest.",
		],
	},
	"cal": {
		"name": "Cal Whitlock", "trade": "rancher", "tile": Vector2i(21, 27),
		"body": Color(0.55, 0.35, 0.25), "hat": Color(0.3, 0.2, 0.12),
		"role": "Rancher, Whitlock Ranch",
		"sells": [["leather", 70]],
		"buys": [["wheat", 30]],
		"lines": [
			"Three generations of Whitlock cattle. Best hides this side of the river.",
			"Leather's not cheap, but it lasts. Like a good name.",
			"Junie runs the herd most days now. Don't tell her I said she's better at it.",
		],
	},
	"ines": {
		"name": "Ines Varga", "trade": "tailor", "tile": Vector2i(83, 30),
		"body": Color(0.55, 0.3, 0.5), "hat": Color(0.2, 0.15, 0.2),
		"role": "Tailor and cobbler",
		"sells": [["shirt", 185], ["gloves", 170], ["boots", 280]],
		"buys": [["cotton", 38], ["leather", 64]],
		"lines": [
			"A stitch either holds or it doesn't. Mine hold.",
			"Bring me good cotton and I'll pay a fair price for it.",
			"Teo dreams of his own shop. He'll need steadier hands first.",
		],
	},
	"hob": {
		"name": "Hob Pennant", "trade": "cook", "tile": Vector2i(71, 54),
		"body": Color(0.85, 0.85, 0.8), "hat": Color(0.95, 0.95, 0.95),
		"role": "Cook, keeps the Lantern tavern",
		"sells": [["bread", 35], ["stew", 60]],
		"buys": [["wheat", 32]],
		"lines": [
			"Nobody works a long day on an empty stomach. Eat something.",
			"Sela says prices are going up. Sela is usually right.",
			"The Lantern's been here since before the bridge. Maybe before the town.",
		],
	},
	"greta": {
		"name": "Greta Strand", "trade": "smith", "tile": Vector2i(73, 30),
		"body": Color(0.35, 0.35, 0.4), "hat": Color(0.15, 0.15, 0.15),
		"role": "Smith",
		"sells": [],
		"buys": [],
		"lines": [
			"Bring coin and I'll make your tools worth holding.",
			"The good ore is all deep under the town. Nobody goes down there anymore.",
			"Ansel works the bellows. He talks too much, so I let him.",
		],
	},
	"saffi": {
		"name": "Saffi Dune", "trade": "", "tile": Vector2i(98, 37),
		"body": Color(0.8, 0.55, 0.2), "hat": Color(0.6, 0.2, 0.15),
		"role": "Caravan master",
		"sells": [["wheat_seeds", 16], ["cotton_seeds", 25], ["cotton", 55], ["leather", 95], ["bread", 45]],
		"buys": "all",
		"lines": [
			"Caravan's parked for the season. I'll buy anything at a road price.",
			"I've seen a hundred towns. This one has secrets under its boots.",
			"Prices out east are wild this year. Wild means opportunity.",
		],
	},
	"nell": {
		"name": "Nell Quill", "trade": "", "tile": Vector2i(48, 38),
		"body": Color(0.3, 0.4, 0.6), "hat": Color(0.25, 0.2, 0.15),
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

# Smith tool upgrades
const UPGRADES := [
	{"tool": "hoe", "level": 2, "name": "Iron Hoe (tills 3 tiles)", "price": 450},
	{"tool": "can", "level": 2, "name": "Iron Can (waters 3 tiles)", "price": 350},
]

const EVENTS := [
	{"text": "Cold snap! Gloves and boots are in demand.", "items": {"gloves": 0.35, "boots": 0.35}},
	{"text": "A wedding is coming. Shirts and hats are wanted.", "items": {"shirt": 0.3, "hat": 0.3}},
	{"text": "The mill is short of grain. Wheat prices are up.", "items": {"wheat": 0.4}},
	{"text": "A caravan dumped cheap cotton in the square.", "items": {"cotton": -0.3}},
	{"text": "Harvest blight in the next valley. Wheat is scarce.", "items": {"wheat": 0.3}},
]

# When you start in a villager's trade, they stay in town but are out of work.
const UNEMPLOYED := {
	"maren": {"tile": Vector2i(63, 54), "role": "Out of work, used to farm the Ostby fields", "lines": [
		"The blight took my fields. Now someone else grows the town's food. That's you, I suppose.",
		"I do odd jobs at the Lantern. Pip says we should leave. I'm not ready.",
		"If you ever need a hand in the yard, I still know my way around a hoe."]},
	"ines": {"tile": Vector2i(46, 40), "role": "Out of work, used to run Varga Tailoring", "lines": [
		"My shop is shuttered. The town buys its shirts from you now.",
		"Forty years with a needle and nobody needs me. Funny how quick that happens.",
		"Teo went to the city. I stayed. One of us was wrong."]},
	"cal": {"tile": Vector2i(64, 33), "role": "Out of work, used to run Whitlock Ranch", "lines": ["The herd's sold. I'm a rancher with no ranch."]},
	"hob": {"tile": Vector2i(44, 41), "role": "Out of work, used to keep the Lantern", "lines": ["The Lantern's dark. I still wake at four to knead dough nobody wants."]},
	"greta": {"tile": Vector2i(58, 31), "role": "Out of work, used to run the smithy", "lines": ["The forge is cold. My hands don't know what to do with themselves."]},
}
