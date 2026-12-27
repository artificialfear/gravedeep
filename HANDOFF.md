# Gravedeep (working title): handoff

Made for Mat's brother, who wanted the way Idle Obelisk Miner plays with a dark Diablo 2 look. The mechanics follow that game's; every name, picture, sound, line of text and number is our own. Keep it that way. Dark Obelisk (repo dark-obelisk) is a separate, finished-for-now game: leave it alone.

- `tune.js` all numbers and names. The title is its first line (also in index.html, manifest, README; saves use the `gravedeep` prefix)
- `core.js` rules, no screen. `main.js` screen and input: draws on a grid about 180 pixels wide, scaled up by a whole number. `sound.js` playback
- Art: pixel art since December 27, 2026 (Mat's brother wanted it closer to the original's style). `tools/pixart.py` draws everything into art/. Ores, wings, the pick and small icons are reduced from sculpted passes: compile tools/figs.cpp with `g++ -O3 -ffast-math -march=native -pthread`, run it with argument 1, output in /tmp/bake. Obelisks, floors, chests, skulls and the title are drawn in pixart.py itself. If pick size changes, copy the printed tips into TIPS in main.js
- The earlier painted 3D look is at the git tag `painted-look`
- Before a push: `node tests/rules.js`, `node tests/play.js`, `python3 tools/stamp.py`
- `node tests/pace.js HOURS HOLD` simulates a player

How it maps: ore to ingots (bars), Temper (upgrades), rites (bombs), familiars and masks (drones and suits), caskets and reliquaries (chests), beggar's bowl (freebie pack), Forge (workshop), burial and embers and heirlooms (prestige, points, artifacts).

Not built: skill tree, challenges, contracts, cards, pets, veins and statues, stargazing, archaeology, fishing, later worlds.
