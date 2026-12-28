# Gravedeep: handoff

Made for Mat's brother, who wanted the way Idle Obelisk Miner plays with a dark Diablo 2 look. The mechanics follow that game's; every name, picture, sound, line of text and number is our own. Keep it that way. Dark Obelisk (repo dark-obelisk) is a separate, finished-for-now game: leave it alone.

- `tune.js` all numbers and names. The title is its first line (also in index.html, manifest, README; it was Idle Death for one night, December 27, 2026, then went back)
- `core.js` rules, no screen. `main.js` screen and input: draws on a grid about 180 pixels wide, scaled up by a whole number. `sound.js` playback
- Art: pixel art since December 27, 2026 (Mat's brother wanted it closer to the original's style). `tools/pixart.py` draws everything into art/. Ores, wings, the pick and small icons are reduced from sculpted passes: compile tools/figs.cpp with `g++ -O3 -ffast-math -march=native -pthread`, run it with argument 1, output in /tmp/bake. Obelisks, floors, chests, skulls and the title are drawn in pixart.py itself. There is no pickaxe on screen (removed at Mat's request, it took too much space): the dashed ring shows where the swing lands and brightens on a hit
- Floors: one per ore, `floor0`-`floor11` in ore order, picked by `mixOf(depth).i`. 0, 2 and 10 are drawn in pixart.py, the rest in tools/pixfloors.py (runs alone, needs no baked passes). `glow3/7/10/11` are the seams that pulse. Obelisk fights always use floor 10
- The earlier painted 3D look is at commit `fa9904c`
- Before a push: `node tests/rules.js`, `node tests/play.js`, `python3 tools/stamp.py`
- stamp.py also gives every picture named in style.css its own version, so phones never mix old icons with new code
- `node tests/pace.js HOURS HOLD` simulates a player

How it maps: ore to ingots (bars), Temper (upgrades), rites (bombs), familiars and masks (drones and suits), caskets and reliquaries (chests), beggar's bowl (freebie pack), Forge (workshop), burial and embers and heirlooms (prestige, points, artifacts).

Skill tree: all in `skills` in tune.js (place, cost, what opens it, text); effects are the `sk(s, 'key')` calls in core.js; icons are `sk_` in pixart.py, one per skill, in tune.js order. Changing a `text` number means changing core.js too. Pacing over 9 simulated players: obelisk 5 at about 23 minutes, 7 at about 95, 8 at about 155, first burial about 64. `obelisk.temper` in tune.js offsets the 2% a level. All 25 skills cost 173 sigils; the simulated player had 12 after 10 hours and 21 after 30.

Obelisks heal fully after a failed attempt (Mat's call); `fightDmg` in core.js estimates a full fight and drives the button, the hint and the fight screen.

Hold for info: `TIP` in main.js has one entry per kind of thing (rite, temper, relic...). A button is matched by its `data-a`, `data-k`, `data-p` or id; anything else needs `data-tip="kind key"`. A new system needs a new entry, and play.js fails if a panel button has none.

Oaths (the original's challenges): `oaths.list` and `marks` in tune.js. An oath counts either a field of the save or something in `s.count`; add new counters to CK in core.js. `s.life` holds what only counts for the current life. Obelisk fights: `obelisk()` in main.js draws from a damaged copy (`ruin`), then from `blocks` as it falls. `away()` in core.js digs down floor by floor when Auto is on; floors slower than `away.slow` seconds are skipped.

The buried screen: `bury()` puts the words, `pyre()` paints the graveyard and runs the fire (heat rises off a mask of the letters). `s.count.grave` is the most embers from one burial.

Upgrade rows come from `ug()` in main.js; icons are `art/ups.png`, drawn by tools/pixups.py (needs no baked passes) in the order of `UPS`. A new temper, forge, heirloom, familiar or mark upgrade needs an icon at its place in that list. Tabs remember what you have seen in `ui.seen`.

Not built: contracts, cards, pets, veins and statues, stargazing, archaeology, fishing, later worlds.
