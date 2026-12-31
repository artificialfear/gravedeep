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

## The deep (floors 37 to 60)
- Keepers live in core.js (`keeperOf`, `barred`, `keeping`) and are one rock with `boss` set. Numbers and names are `T.keeper`. `s.kmax` is the best keeper ever beaten (kept forever), `s.bot` is floor 60's keeper beaten this life.
- Rock health past ore 11 is multiplied by `rock.deep` per ore. It decides the pacing: at 1.3 a steady player reaches floor 60 in about 70 hours, at 1.6 they stall at 57. Only `keeper.lifts` heirlooms get higher limits, because Cobbler's Awl, Cracked Bell and Bellows Lung break past their caps.
- Sheets now: ores and nodes 20 across, small 25, skill 31, fam 5 rows, keepers 8 (112 x 120, from the gaoler and warden passes). style.css sizes must match. Floors 12 to 19 are at the end of tools/pixfloors.py.

## Things that turn up
- `sackman`, `sackHit`, `shrines` in core.js; numbers in `T.sack` and `T.shrine`. Both live on `w` (never saved) and only start while `hand` is set. The blessing is `s.shr` and is read through `shr(s, k)`; `away()` clears it first.
- Keeper attacks: `T.keeper.moves` per keeper, built by `blow()`, judged by `struck(aim, point)`. A test proves each one leaves a safe place close by. Add a new kind in `blow`, `struck`, `warning` (main.js) and the hints list.
- Weather is the `WX` table in main.js. small.png is 27 across.

## Overnight, December 31, 2026
- `T.familiar.led` is the bonus for rocks in the finger's ring. `led` in `step` is the set of those rocks; keepers are left out. Away time has no finger, so it is unchanged
- `C.advice(s, n)` tries every affordable purchase on a copy of the save and returns the gains against obelisk n. `helps()` in main.js draws it
- `won()`, `#depth` and `helps()` all use the `.oc` card. Reuse it for any new full-screen question
