# Hearthmark (test build 6: real pixel art, stand-in sound)

A store-centred life sim made in **Godot 4.3** (free, open source). All art is
drawn in code for now, so the project has no image files yet.

## Opening the project

1. Download Godot 4.3 (standard build) from godotengine.org.
2. In Godot's project manager choose **Import** and pick `project.godot` in this folder.
3. Press **F5** to play.

## Code map

Every script sits in `scripts/` and starts with a comment block that explains it.

| File | What it does | Edit it when you want to... |
|---|---|---|
| `data.gd` | Content tables: trades, items, crops, animals, recipes, perks, villagers, events | change prices, add an item, recipe or villager, rename anything |
| `game_state.gd` | The saved game (one Dictionary, `s`) and its rules: inventory, market, grit, skills, crafting jobs, the night | change how days, prices, grit or skills work |
| `actions.gd` | Everything a player can do: till, plant, mine, tend animals, craft, buy, sell, stock shelves, sleep | add a new thing players can do |
| `screens.gd` | Every dialog: title, trade choice, villagers, shops, crafting, shelves, skills, help, co-op | change any menu or the text on it |
| `main.gd` | Builds the scene, reads input, moves the player and camera, runs the clock and customers, connects everything | change controls, movement or the camera |
| `world.gd` | The town map (110 x 80 tiles of 32 px), each trade's property and workplace, and the shop interior | move buildings, roads, fences, props |
| `art.gd` | All placeholder drawing (people, animals, trees, rocks, icons, buildings) | improve the placeholder look |
| `actors.gd` | Things that move: people, customers, animals | change how villagers or animals behave |
| `overlay.gd` | Map things that change: soil and crops, quarry rocks, shelf goods, tents | change how crops or shelves look |
| `hud.gd` | Clock, coins, grit lantern, hotbar, prompts, co-op roster, messages | change the on-screen display |
| `menu.gd` | The one dialog-box widget every screen uses | change how menus look or navigate |
| `net.gd` | Online co-op (ENet, host-authoritative, up to 4 players) | change networking |
| `lights.gd` | Evening and night lights: street lamps, windows, your grit lantern | change how night looks |
| `fx.gd` | Little effects: dirt, splashes, sparkles, floating "+2 Wheat" words | add juice to an action |
| `sfx.gd` | Sound effects, music and ambience (real files in `sound/` replace stand-ins in `sound/stand-in/`) | add or swap a sound |
| `delve.gd` | The Old Town under the well: random floors, Hollows and rust-moths, ore rocks, lore shopfronts | change combat, monsters or floors |

**Rule of thumb:** screens never change the save directly. A button calls
`game.do(action, args)`. The host runs the action in `actions.gd` and in co-op
sends the new state to everyone. Adding a feature usually means one function
in `actions.gd`, one line in `actions.perform()`, and a button in `screens.gd`.

## Properties and buy-outs

Each trade owns a property (`Data.PROPERTIES`). You start owning your own
trade's property; its door opens into your shop. Workplaces (forge, bench,
stove, tanning rack, fields, pasture) only work on property the store owns
(`gs.owns(trade)`). Buying out a villager (`actions.buy_out`) costs coins and
3 hearts; they move to `Data.MOVED`, and once `HOMELESS_AT` trades are owned
they camp in the riverside tents.

## Homes, stations and furniture

Every owned property is a home. The room is shared, but what's in it depends
on the home (`gs.s["placed"][home]`). Station kits (mill, loom, churn, cellar,
oven, smelter) and furniture come from Otto the carpenter; select one and press
X / Space to place it in an owned home, or outdoors on owned land
(`Data.PROPERTIES[trade]["land"]`).

## Friends, seasons and festivals

Gifts once a day per villager (`Data.GIFT_POINTS`, each villager's loves and
likes). Heart scenes at 4 and 8 hearts (`Data.HEART_EVENTS`). Crops only grow
in their seasons and wither when the season turns. Day 13 of each season is a
festival (`Data.FESTIVALS`): villagers gather at the Pact Stone and prices move.

## The Old Town delves

The old well in the square leads down to the Old Town: 12 buried streets
(`Data.STREETS`). The first visit gives you your great-aunt's sword. Each
street runs left to right through rubble and Hollows. Some far ends are blocked
(`Data.GATES`) until a trade opens them with goods: leather, iron bars, cloth,
stew and wheat. Relight a street's lantern with coal and the well can take you
straight there. The smith makes splitting wedges (crack a line of rubble) and
flare lanterns (stun monsters, show hidden ore) at the forge. Monsters run
locally on each player's machine; loot and progress go through `game.do()`.
Knocked out = wake at home, minus up to 10% of coins (max 200).

## Depth (walking behind things)

Trees, buildings and tall props are separate nodes (`world.gd` Standing) in
one y-sorted layer with every person, so whoever stands lower on screen is
drawn in front. Trees you're behind fade (`main.gd` fade_cover).

## Requests, courting, chests

Help wanted (`Data.REQUEST_WANTS`, `gs.new_requests`), courting and marriage
(`Data.ROMANCEABLE`, `actions.romance_gift`), storage chests (`s["chests"]`,
`actions.chest_put / chest_take`).

## Sound

`python3 tools/standin_sound/make_standin_sound.py` (needs numpy and ffmpeg)
makes every stand-in sound, tune and ambience loop.

## Art

All art is pixel art at 16 px per map tile, shown at 2x, in one shared
palette (cool purple shadows, warm highlights, outlines tinted by the colour
they touch). The game's art lives in `art/` and is made by
`python3 tools/art/make_art.py` (needs Pillow). Each part of the art has its
own module in `tools/art/` (characters in `people.py` + `cast.py`, grass,
dirt and paving in `ground.py`, buildings in `buildings2.py` built from the
kit in `house.py` (walls, roofs, windows, doors, chimneys), and so on; see the
top of `make_art.py`). `python3 tools/art/buildings2.py <name>` previews one
building at 5x in /tmp. `art/art_list.json` lists every piece, its size and layout.

People are sheets of 6 x 4 frames of 20 x 36 px (rows: down, left, right, up;
columns: stand, step, stand, step, then two breathing-idle frames; feet on
row 34). `art.gd` plays columns 0-3 when walking and 4-5 when standing, and
the talk box shows the front idle as a portrait. Characters are paper dolls:
a body (`w` slim woman, `wc` curvy woman, `m` man, `mb` broad man, `c`
child), a hair style (`hair_lib.py`), a beard, and clothes built from a few
words (sleeve length, neckline, jeans/skirt/shorts, skirt length, jacket,
hoodie, corset, legwear, pattern) plus hats and extras from `wear_lib.py`,
each in any colour, so a new villager is one line in `cast.py`.

To hand-edit a picture, put your copy in `art/custom/` with the same name:
`make_art.py` copies those over its own output last. `art/stand-in/` (the old
placeholders) is only used for a file that's missing from `art/`.
UI frames (`ui_*.png`) are saved at 2x and drawn 1:1 as 9-slice boxes.
The font is Pixelify Sans (`fonts/`, SIL Open Font License).

## Online co-op

Desktop builds only (browsers can't use ENet). The host opens the pause menu
and chooses **Open store to co-op**. Partners choose **Join a friend's store**
and type the host's address. Partners in different homes install
[Tailscale](https://tailscale.com) (free) on both computers and use the
host's `100.x.x.x` address, so nobody has to change router settings. Port: 24680 (UDP).

## Tests

```
godot --headless --path . --script res://tools/smoke_test.gd           # plays every trade
godot --headless --path . --script res://tools/net_test.gd -- host     # then, in a second terminal:
godot --headless --path . --script res://tools/net_test.gd -- partner
```

## Builds

```
godot --headless --path . --export-release "Web" build/web/index.html
godot --headless --path . --export-release "Windows" build/windows/Hearthmark.exe
godot --headless --path . --export-release "macOS" build/mac/Hearthmark.zip
```

The published browser test ships the wasm gzipped and base64-encoded because
of hosting limits; the loader page is in `web-loader/` (project files copy).
The Mac build is unsigned: right-click the app and choose Open the first time.
