# Gravedeep (working title): handoff

Made for Mat's brother, who wanted the way Idle Obelisk Miner plays with a dark Diablo 2 look. The mechanics follow that game's; every name, picture, sound, line of text and number is our own. Keep it that way. Dark Obelisk (repo dark-obelisk) is a separate, finished-for-now game: leave it alone.

- `tune.js` all numbers and names. The title is its first line (also in index.html, manifest, README; saves use the `gravedeep` prefix)
- `core.js` rules, no screen. `gl.js` lighting. `main.js` screen and input. `sound.js` playback
- Art: compile tools/figs.cpp and tools/floor.cpp with `g++ -O3 -ffast-math -march=native -pthread`, run `gfigs 1` and `gfloor 512 0 2` (then 1 and 2), then `python3 tools/pack.py`
- Before a push: `node tests/rules.js`, `node tests/play.js`, `python3 tools/stamp.py`
- `node tests/pace.js HOURS HOLD` simulates a player

How it maps: ore to ingots (bars), Temper (upgrades), rites (bombs), familiars and masks (drones and suits), caskets and reliquaries (chests), beggar's bowl (freebie pack), Forge (workshop), burial and embers and heirlooms (prestige, points, artifacts).

Not built: skill tree, challenges, contracts, cards, pets, veins and statues, stargazing, archaeology, fishing, later worlds.
