// Every number and every name. Change the game here.
const TUNE = {
  title: 'Gravedeep',
  ores: [ // [ore, ingot, glow colour, shape]
    ['Ashstone', 'Ash ingot', [.62, .60, .56], 0], ['Grave Iron', 'Grave iron', [.52, .30, .20], 0], ['Saltbone', 'Bone ingot', [.85, .77, .58], 2],
    ['Witchsilver', 'Witchsilver', [.45, .62, .70], 1], ['Bloodglass', 'Bloodglass', [.80, .10, .08], 1], ['Plague Copper', 'Plague copper', [.24, .56, .36], 0],
    ['Tombgold', 'Tombgold', [.90, .62, .16], 0], ['Nightshard', 'Nightshard', [.36, .20, .70], 1], ['Marrowite', 'Marrowite', [.90, .50, .42], 2],
    ['Hollow Steel', 'Hollow steel', [.34, .44, .62], 0], ['Emberheart', 'Emberheart', [1, .38, .06], 1], ['Godrot', 'Godrot', [.64, .80, .16], 2],
  ],
  regions: [{ to: 12, name: 'The Ash Crypts' }, { to: 24, name: 'The Bone Warrens' }, { to: 36, name: 'The Bleeding Deep' }],
  depth: { max: 36, clears: d => 4 + 2 * d, nodes: 9, next: .4 },
  rock: { hp: 6, hpGrow: 1.95, coin: 2, coinGrow: 1.30, xp: 3, xpGrow: 1.27, smelt: i => 5 + i },
  pick: { perSec: 3, reach: .27, crit: .03, critX: 2.5 },
  level: { need: 90, grow: 1.215, cap: 30, perObelisk: 5 },
  gild: { chance: .02, x: 5 },
  bury: { level: 20, base: 14, grow: 1.09 },
  away: { hours: 12, rate: .5, min: 60 },
  obelisk: { hp: 3000, hpGrow: 4.2, armour: 10, armourGrow: 2.2, secs: 30, wait: n => Math.min(900, 120 + 90 * n), rubies: n => 60 + 20 * n },
  // bought with coin and ingots, lost when you are buried. lv = your level when it opens
  temper: {
    edge: { name: 'Whet the pick', lv: 1, max: 160, text: 'More damage with every swing.' },
    reach: { name: 'Longer haft', lv: 3, max: 15, each: .07, text: 'Your swing reaches 7% wider.' },
    true: { name: 'Steady hand', lv: 6, max: 15, each: .02, text: '2% more swings strike true.' },
    smelt: { name: 'Hotter crucible', lv: 9, max: 15, each: .03, text: '3% more smelts give double.' },
    seam: { name: 'Rich seams', lv: 12, max: 15, each: .02, text: '2% more rocks give triple ore.' },
    pots: { name: 'Finer powder', lv: 15, max: 15, each: .25, text: 'Rites do 25% more damage.' },
    coin: { name: 'Corpse tax', lv: 18, max: 15, each: .10, text: 'Ore sells for 10% more.' },
    might: { name: 'Dead man’s arm', lv: 22, max: 15, each: .12, text: '12% more pick damage.' },
    haste: { name: 'Fever', lv: 26, max: 15, each: .03, text: 'You swing 3% faster.' },
    cruel: { name: 'Cruelty', lv: 31, max: 15, each: .10, text: 'True strikes hit 10% harder.' },
    wing: { name: 'Fed familiars', lv: 36, max: 15, each: .12, text: 'Familiars do 12% more damage.' },
    pierce: { name: 'Stone-eater', lv: 42, max: 15, each: .02, text: 'Obelisk armor counts for 2% less.' },
  },
  // charges refill on their own, and survive burial
  rites: {
    pot: { name: 'Firepot', wait: 25, cap: 10, dmg: 6, text: 'Burns every rock on the floor.' },
    chain: { name: 'Chain of fire', wait: 60, cap: 6, dmg: 4, text: 'Five fires, one after another.' },
    plenty: { name: 'Rite of plenty', wait: 110, cap: 6, dmg: 0, rubies: 60, ob: 1, text: 'Every rock on the floor gives double ore.' },
    memory: { name: 'Rite of memory', wait: 120, cap: 6, dmg: 0, rubies: 90, ob: 2, text: 'Every rock on the floor gives triple experience.' },
    echo: { name: 'Rite of echoes', wait: 200, cap: 4, dmg: 0, rubies: 160, ob: 4, text: 'The next two rites cost nothing.' },
    jar: { name: 'Soul jar', wait: 240, cap: 4, dmg: 0, rubies: 240, ob: 5, text: 'Refills three other rites.' },
  },
  familiar: {
    slots: [{ lv: 5 }, { ob: 2, dust: 60 }, { rubies: 250 }],
    up: { // paid in bone dust
      bite: { name: 'Bite', max: 20, each: .15, base: 4, grow: 1.5, text: 'Each does 15% more damage.' },
      span: { name: 'Wingspan', max: 12, each: .08, base: 6, grow: 1.6, text: 'Strikes 8% wider.' },
      speed: { name: 'Swiftness', max: 12, each: .08, base: 6, grow: 1.6, text: 'Flies 8% faster.' },
      peck: { name: 'Frenzy', max: 12, each: .08, base: 8, grow: 1.6, text: 'Strikes 8% more often.' },
    },
    dmg: .35, perSec: 2, reach: .24, move: .9,
    masks: {
      bare: { name: 'Bare skull', dust: 0, ob: 0, text: 'It digs.', tint: [1, .96, .86] },
      pyre: { name: 'Pyre mask', dust: 80, ob: 2, text: 'Throws a firepot whenever you hold a full store.', tint: [1.3, .55, .28] },
      miser: { name: 'Miser’s mask', dust: 200, ob: 4, text: 'Drops 15% of a rock’s worth in coin.', tint: [1.3, 1.0, .40] },
      plague: { name: 'Plague mask', dust: 400, ob: 6, text: 'Performs a random rite every 40 seconds.', tint: [.55, 1.05, .60] },
    },
  },
  dust: { base: 40, grow: 1.004 }, // coin for one bone dust
  relics: {
    nail: { name: 'Gravedigger’s Nail', rarity: 'common', w: 26, each: .03, gives: 'pick damage' },
    coin: { name: 'Soot-Stained Coin', rarity: 'common', w: 22, each: .03, gives: 'ore price' },
    shackle: { name: 'Rusted Shackle', rarity: 'rare', w: 17, each: .05, gives: 'familiar damage' },
    candle: { name: 'Widow’s Candle', rarity: 'rare', w: 15, each: .04, gives: 'experience' },
    tooth: { name: 'Tooth of the Warden', rarity: 'epic', w: 12, each: .08, gives: 'damage to obelisks' },
    idol: { name: 'Bleeding Idol', rarity: 'legend', w: 8, each: .10, gives: 'pick, familiar and rite damage' },
  },
  draughts: {
    broth: { name: 'Black broth', secs: 180, text: 'Pick damage doubled.', tint: [.75, .10, .06] },
    honey: { name: 'Grave honey', secs: 300, text: 'Experience doubled.', tint: [.95, .62, .12] },
    eye: { name: 'Crow’s eye', secs: 240, text: '25% more swings strike true.', tint: [.35, .55, .95] },
    tithe: { name: 'Pauper’s tithe', secs: 300, text: 'Ore gives double.', tint: [.35, .75, .30] },
  },
  meter: { cask: 60, caskGrow: 1.05, reli: 400, reliGrow: 1.07 }, // rocks' worth of damage to fill
  bowl: { wait: 600, bank: 2, rubies: [8, 15], relic: .15 },
  // bought with embers, kept forever
  heirlooms: {
    0: { ob: 0, cost: 10, list: { hand: ['The Sexton’s Hand', .12, 30, 'pick damage'], tongue: ['Usurer’s Tongue', .12, 15, 'ore price'], book: ['Book of Names', .10, 25, 'experience'], lung: ['Bellows Lung', .02, 15, 'chance to smelt for free'], ring: ['Widow’s Ring', .08, 12, 'reach'], ash: ['Urn of Ash', .25, 25, 'rite damage'], bell: ['Cracked Bell', -.04, 15, 'obelisk wait'] } },
    1: { ob: 3, cost: 60, list: { crown: ['Paper Crown', .25, 30, 'pick damage'], hood: ['Falconer’s Hood', .20, 25, 'familiar damage'], purse: ['Hanged Man’s Purse', .10, 20, 'embers'], awl: ['Cobbler’s Awl', -.03, 15, 'obelisk armor'], lamp: ['Drowned Lamp', .01, 10, 'gilded floors'], glass: ['Hourglass of Teeth', .05, 12, 'rite refill speed'] } },
  },
  // bought with rubies, kept forever
  forge: {
    fpick: { name: 'Blessed iron', base: 25, grow: 1.35, max: 25, each: .06, ob: 0, text: '6% more pick damage.' },
    fpot: { name: 'Black powder', base: 20, grow: 1.3, max: 20, each: .4, ob: 1, text: 'Rites do 40% more damage.' },
    fchain: { name: 'Longer chain', base: 30, grow: 1.4, max: 10, each: 1, ob: 2, text: 'One more fire in every chain.' },
    fplenty: { name: 'Deeper plenty', base: 40, grow: 1.45, max: 10, each: 1, ob: 3, text: 'Plenty gives one more helping.' },
    fcask: { name: 'Bigger caskets', base: 35, grow: 1.6, max: 5, each: 1, ob: 1, text: 'One more draught in each casket.' },
    fbowl: { name: 'Beggar’s luck', base: 40, grow: 1.5, max: 10, each: 30, ob: 2, text: 'The bowl fills 30 seconds sooner.' },
  },
};
if (typeof module !== 'undefined') module.exports = TUNE;
