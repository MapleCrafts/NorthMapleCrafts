# Hearthmark (base game, placeholder art)

Godot 4.3 project. All art is drawn in code for now (no image files).

- `data.gd`: items, crops, recipes, perks, villagers, events. Placeholder names.
- `world.gd`: the Kettle Crossing map (110 x 80 tiles of 32 px) and the store interior.
- `main.gd`: game state, player, customers, shop, menus, input (keyboard, mouse, Xbox controller).

Web build: `godot --headless --export-release "Web" build/web/index.html` (single-threaded web template).
The published test build ships the wasm gzipped and base64-encoded because of hosting limits; see the project files copy for the loader page.

All game state lives in one Dictionary (`state`) so it can be saved as JSON and, later, synced for online co-op.
