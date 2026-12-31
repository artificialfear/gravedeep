// The rules, with no screen and no sound. Positions are in floor units: x -1..1, y -1.45..1.45
(function (root) {
  const T = typeof TUNE !== 'undefined' ? TUNE : require('./tune.js'), N = T.ores.length, VER = 1, YH = 1.12;
  const CK = {}; for (const k of ['pots', 'chains', 'rites', 'trues', 'savage', 'drinks', 'ingots', 'bowls', 'gilded', 'floors', 'hands', 'swift', 'pure', 'spare', 'coin', 'gone', 'grave', 'kept', 'dodged', 'sacks', 'shrines']) CK[k] = 0; const SK = T.skills.tree, sigilsFor = ob => { let k = 0; for (let i = 0; i < ob; i++) k += T.skills.sigils(i); return k; };
  const keys = Object.keys, zero = o => Object.fromEntries(keys(o).map(k => [k, 0])), HL = Object.assign({}, T.heirlooms[0].list, T.heirlooms[1].list), HID = keys(HL), tierOf = h => h in T.heirlooms[0].list ? 0 : 1;
  const sum = a => a.reduce((x, y) => x + y, 0);

  function fresh() {
    return { v: VER, t: 0, born: 0, lv: 1, xp: 0, coin: 0, rubies: 0, dust: 0, embers: 0, ore: Array(N).fill(0), bar: Array(N).fill(0), temper: zero(T.temper), depth: 1, open: 1, clears: 0, auto: true,
      ob: 0, echo: 0, echoTo: 0, obHp: 0, obWait: 0, rites: Object.fromEntries(keys(T.rites).map(k => [k, { n: k === 'pot' ? 5 : k === 'chain' ? 2 : 0, w: 0, own: !T.rites[k].rubies }])), free: 0,
      slots: 0, mask: ['bare', 'bare', 'bare', 'bare'], masks: { bare: 1 }, fam: zero(T.familiar.up), relics: zero(T.relics), drink: zero(T.draughts), buff: zero(T.draughts), heir: {}, forge: zero(T.forge), cask: 0, reli: 0, caskN: 0, reliN: 0, caskGot: 0, reliGot: 0, bowl: 0, bowlN: 1, sigils: 0, shards: 0, tree: {}, count: zero(CK), life: { t: 0, rites: 0 }, oaths: {}, marks: 0, mk: zero(T.marks), tens: 0, autoRite: 'pot', buried: 0, shr: { k: '', t: 0 }, kmax: 0, bot: false, best: 1, bestLv: 1, broken: 0, dustGot: 0 };
  }
  // things that only live while the page is open
  const live = () => ({ rocks: [], next: 0, gild: 0, plenty: 0, mem: 0, cd: 0, chain: [], fams: [], fight: null, plagueT: 0, autoT: 0, id: 0, numb: 0, sw: 0, carry: null, sack: null, sackAt: 0, shrine: null, shrineAt: 0 });

  // ---- what each thing is worth
  const tp = (s, k) => s.temper[k] * (T.temper[k].each || 0), rl = (s, k) => s.relics[k] * T.relics[k].each, hr = (s, k) => (s.heir[k] || 0) * HL[k][1], sk = (s, k) => s.tree[k] ? 1 : 0, mk = (s, k) => s.mk[k] * T.marks[k].each, most = (s, k, n) => { if (n > s.count[k]) s.count[k] = n; }, fg = (s, k) => s.forge[k] * T.forge[k].each, on = (s, k) => s.buff[k] > 0;
  const edge = l => (l + 1) * (l + 2) / 2 * Math.pow(1.035, l);
  const held = s => sum(Object.values(s.relics)), hoardX = s => .005 * held(s);
  const shr = (s, k) => s.shr.t > 0 && s.shr.k === k ? T.shrine.list[k].x : 1;
  const lvX = s => 1 + T.level.each * (s.lv - 1), pickDmg = s => edge(s.temper.edge) * lvX(s) * (1 + tp(s, 'might')) * (1 + rl(s, 'nail')) * (1 + rl(s, 'idol')) * (1 + hr(s, 'hand')) * (1 + hr(s, 'crown')) * (1 + fg(s, 'fpick')) * (1 + .2 * sk(s, 'wake') + .4 * sk(s, 'arm')) * (1 + sk(s, 'hoard') * hoardX(s)) * (1 + sk(s, 'ruin')) * (1 + .1 * sk(s, 'grudge') * s.kmax) * (1 + mk(s, 'keen')) * (on(s, 'broth') ? 2 : 1) * shr(s, 'whet');
  const rate = s => T.pick.perSec * (1 + tp(s, 'haste')) * shr(s, 'heart'), critC = s => Math.min(1, T.pick.crit + tp(s, 'true') + .05 * sk(s, 'vein') + (on(s, 'eye') ? .25 : 0)), critX = s => T.pick.critX + tp(s, 'cruel') + .3 * sk(s, 'vein'), reach = s => T.pick.reach * (1 + tp(s, 'reach')) * (1 + hr(s, 'ring')) * (1 + .15 * sk(s, 'arm'));
  // one swing's luck: 0 plain, 1 true, 2 savage, 3 to the bone
  const strike = (s, rnd) => { let k = 0, x = 1; if (rnd() < critC(s)) { k = 1; x = critX(s); if (sk(s, 'deep') && rnd() < .15) { k = 2; x *= 3; if (sk(s, 'ruinous') && rnd() < .20) { k = 3; x *= 3; } } } return { k, x }; };
  const riteX = s => (1 + tp(s, 'pots')) * (1 + hr(s, 'ash')) * (1 + fg(s, 'fpot')) * (1 + .25 * sk(s, 'blast')) * (1 + mk(s, 'flame')) * (1 + rl(s, 'idol'));
  const riteDmg = (s, k) => pickDmg(s) * T.rites[k].dmg * riteX(s);
  const famDmg = s => pickDmg(s) * T.familiar.dmg * (1 + s.fam.bite * T.familiar.up.bite.each) * (1 + tp(s, 'wing')) * (1 + rl(s, 'shackle')) * (1 + hr(s, 'hood')) * (1 + .5 * sk(s, 'flock')) * (1 + .25 * sk(s, 'murder') * Math.max(0, s.slots - 1)) * (1 + mk(s, 'claw')), famRate = s => T.familiar.perSec * (1 + s.fam.peck * .08) * (1 + .2 * sk(s, 'flock')) * shr(s, 'wing'), famReach = s => T.familiar.reach * (1 + s.fam.span * .08), famMove = s => T.familiar.move * (1 + s.fam.speed * .08);
  const price = (s, i) => T.rock.coin * Math.pow(T.rock.coinGrow, i * 2) * (1 + tp(s, 'coin')) * (1 + rl(s, 'coin')) * (1 + hr(s, 'tongue')) * (1 + .2 * sk(s, 'haste'));
  const rockHp = i => T.rock.hp * Math.pow(T.rock.hpGrow, i * 3) * Math.pow(T.rock.deep, Math.max(0, i - T.rock.from)), rockXp = i => T.rock.xp * Math.pow(T.rock.xpGrow, i * 3), xpX = s => (1 + rl(s, 'candle')) * (1 + hr(s, 'book')) * (on(s, 'honey') ? 2 : 1) * shr(s, 'voice');
  const need = l => Math.floor(T.level.need * Math.pow(T.level.grow, l - 1)), cap = s => T.level.cap + T.level.perObelisk * s.ob, clearsFor = (d, s) => Math.ceil(T.depth.clears(d) * (s && sk(s, 'haste') ? .9 : 1)), region = d => T.regions.findIndex(r => d <= r.to);
  const mixOf = d => { const i = Math.min(N - 1, Math.floor((d - 1) / 3)), p = (d - 1) % 3; return { i, chance: i ? [.25, .6, 1][p] : 1 }; };
  const gildC = s => T.gild.chance + hr(s, 'lamp'), smeltCost = (i, s) => Math.ceil(T.rock.smelt(i) * (s && sk(s, 'crowd') ? .9 : 1) - 1e-9), gildX = s => sk(s, 'gilt') ? 10 : T.gild.x, floorX = (s, w) => w.gild === 2 ? 50 : w.gild ? gildX(s) : 1, riteCap = (s, k) => T.rites[k].cap + 5 * sk(s, 'store'), bowlBank = s => T.bowl.bank + sk(s, 'full'), heirMax = (s, h) => HL[h][2] + 3 * sk(s, 'loose') + (T.keeper.lifts.includes(h) ? T.keeper.heir * s.kmax : 0), forgeMax = (s, k) => T.forge[k].max + 3 * sk(s, 'loose'), awayMax = s => sk(s, 'awake') ? 24 : T.away.hours, nodes = s => T.depth.nodes + 2 * sk(s, 'crowd');
  const canBury = s => s.lv >= T.bury.level, embersNow = s => canBury(s) ? Math.floor(T.bury.base * Math.pow(T.bury.grow, s.lv - T.bury.level) * (1 + hr(s, 'purse')) * (1 + mk(s, 'tomb')) * (1 + T.echo.ember * s.echo)) : 0;
  const obHpOf = n => T.obelisk.hp * Math.pow(T.obelisk.hpGrow, n) * T.obelisk.temper(n) * (1 + Math.min(n, 3) * 1.1), obArm = (s, n = s.ob) => T.obelisk.armour * Math.pow(T.obelisk.armourGrow, n) * T.obelisk.temper(n) * (1 + Math.min(n, 3) * 1.1) * (1 - tp(s, 'pierce')) * (1 + hr(s, 'awl')) * (1 - .15 * sk(s, 'rot')), obX = s => 1 + rl(s, 'tooth'), obWaitOf = s => T.obelisk.wait(s.ob) * (1 + hr(s, 'bell'));
  const refill = s => 1 + hr(s, 'glass') + .1 * sk(s, 'store'), caskNeed = s => T.meter.cask * Math.pow(T.meter.caskGrow, s.caskGot), reliNeed = s => T.meter.reli * Math.pow(T.meter.reliGrow, s.reliGot), bowlWait = s => T.bowl.wait - fg(s, 'fbowl') - 60 * sk(s, 'full');

  // ---- costs
  function temperCost(s, k) {
    const l = s.temper[k]; if (k === 'edge') { const E = T.temper.edge, i = l < E.slow ? Math.floor(l / 9) : Math.min(N - 1, Math.floor(E.slow / 9 + (l - E.slow) / E.per)), r = l < E.slow ? l - i * 9 : l - E.slow - (i - E.slow / 9) * E.per; return { i, bars: Math.ceil((2 + r * 1.6) * (i > N - 2 && r > E.per ? Math.pow(1.12, r - E.per) : 1)), coin: 0 }; }
    const o = keys(T.temper).indexOf(k), i = Math.min(N - 1, Math.floor(o * .55 + l / 3.2)); return { i, bars: 3 + l * 2, coin: Math.ceil(12 * Math.pow(1.9, o * .8) * Math.pow(1.34, l)) };
  }
  const shown = (s, k) => Math.max(s.lv, 0) >= T.temper[k].lv;
  // one level each from the top of the list, round and round, until nothing more can be paid for. the pick always goes first
  function temperAll(s) { let n = 0, go = true; while (go) { go = false; for (const k in T.temper) if (temper(s, k)) { n++; go = true; } } return n; }
  const temperCan = s => temperAll({ ...s, bar: { ...s.bar }, temper: { ...s.temper } });
  function temper(s, k) { const c = temperCost(s, k); if (!shown(s, k) || s.temper[k] >= T.temper[k].max || s.bar[c.i] < c.bars || s.coin < c.coin) return false; s.bar[c.i] -= c.bars; s.coin -= c.coin; s.temper[k]++; return true; }
  function smelt(s, i, n, rnd) {
    rnd = rnd || Math.random; const c = smeltCost(i, s), k = Math.min(n, Math.floor(s.ore[i] / c + 1e-9)); if (k < 1) return 0; let made = 0, used = 0; const free = hr(s, 'lung'), two = tp(s, 'smelt') + .1 * sk(s, 'heat');
    if (k > 400) { made = Math.round(k * (1 + two)); used = Math.ceil(k * (1 - free)); } else for (let q = 0; q < k; q++) { made += rnd() < two ? 2 : 1; if (rnd() >= free) used++; }
    s.ore[i] = Math.max(0, s.ore[i] - used * c); s.bar[i] += made; s.count.ingots += made; return made;
  }
  function sell(s, i, n) { const k = Math.min(n, Math.floor(s.ore[i])); if (k < 1) return 0; const c = k * price(s, i); s.ore[i] -= k; s.coin += c; most(s, 'coin', s.coin); return c; }
  // coin turns to dust, and each speck costs a little more than the last in this life
  const dustPrice = s => T.dust.base * Math.pow(T.dust.grow, s.dustGot);
  function grind(s, n) { let k = 0; while (k < n && k < 1e5) { const c = dustPrice(s); if (s.coin < c) break; s.coin -= c; s.dust++; s.dustGot++; k++; } return k; }
  const famCost = (s, k) => Math.ceil(T.familiar.up[k].base * Math.pow(T.familiar.up[k].grow, s.fam[k]));
  function famUp(s, k) { const c = famCost(s, k); if (!s.slots || s.fam[k] >= T.familiar.up[k].max || s.dust < c) return false; s.dust -= c; s.fam[k]++; return true; }
  const slotNext = s => T.familiar.slots[s.slots] || (s.slots === 3 && sk(s, 'mouth') ? {} : null), slotOk = s => { const q = slotNext(s); return !!q && (!q.lv || s.bestLv >= q.lv) && (!q.ob || s.ob >= q.ob) && (q.dust || 0) <= s.dust && (q.rubies || 0) <= s.rubies; };
  function famSlot(s) { const q = slotNext(s); if (!slotOk(s)) return false; s.dust -= q.dust || 0; s.rubies -= q.rubies || 0; s.slots++; return true; }
  // bought once, worn by as many as like, and every wearer adds its own share
  const worn = (s, m) => { let n = 0; for (let j = 0; j < s.slots; j++) if (s.mask[j] === m) n++; return n; };
  // put one more on, or take one off. buying one puts it on a bare head, if there is one
  function wear(s, m) { const i = s.mask.slice(0, s.slots).indexOf('bare'); if (i < 0 || m === 'bare' || !s.masks[m]) return false; s.mask[i] = m; return true; }
  function doff(s, m) { const i = s.mask.slice(0, s.slots).lastIndexOf(m); if (i < 0 || m === 'bare') return false; s.mask[i] = 'bare'; return true; }
  function buyMask(s, m) { const M = T.familiar.masks[m]; if (s.masks[m] || s.ob < M.ob || s.dust < M.dust) return false; s.dust -= M.dust; s.masks[m] = 1; wear(s, m); return true; }
  function mask(s, i, m) { const M = T.familiar.masks[m]; if (!s.masks[m]) { if (s.ob < M.ob || s.dust < M.dust) return false; s.dust -= M.dust; s.masks[m] = 1; } s.mask[i] = m; return true; }
  const forgeCost = (s, k) => Math.ceil(T.forge[k].base * Math.pow(T.forge[k].grow, s.forge[k]));
  function forge(s, k) { const c = forgeCost(s, k); if (s.ob < T.forge[k].ob || s.forge[k] >= forgeMax(s, k) || s.rubies < c) return false; s.rubies -= c; s.forge[k]++; return true; }
  function learn(s, k) { const r = T.rites[k]; if (s.rites[k].own || s.ob < r.ob || s.rubies < r.rubies) return false; s.rubies -= r.rubies; s.rites[k].own = true; s.rites[k].n = 2; return true; }
  // heirlooms: the first of a tier is always the pick; the rest come in a random order, each twice the price
  const tierOwned = (s, t) => keys(T.heirlooms[t].list).filter(h => s.heir[h]).length, heirNew = (s, t) => T.heirlooms[t].cost * Math.pow(2, tierOwned(s, t)), heirUp = (s, h) => Math.ceil(T.heirlooms[tierOf(h)].cost * .4 * Math.pow(1.28, s.heir[h] || 0));
  function unearth(s, t, rnd) { const L = keys(T.heirlooms[t].list), rest = L.filter(h => !s.heir[h]), c = heirNew(s, t); if (!rest.length || s.embers < c || s.ob < T.heirlooms[t].ob) return null; s.embers -= c; const h = s.heir[L[0]] ? rest[Math.floor((rnd || Math.random)() * rest.length)] : L[0]; s.heir[h] = 1; return h; }
  function heir(s, h) { const c = heirUp(s, h); if (!s.heir[h] || s.heir[h] >= heirMax(s, h) || s.embers < c) return false; s.embers -= c; s.heir[h]++; return true; }

  // ---- skills
  const skillOpen = (s, k) => s.ob >= Math.max(T.skills.ob, SK[k].ob || 0) && (!SK[k].up.length || SK[k].up.some(u => s.tree[u]));
  function carve(s, k) { if (!SK[k] || s.tree[k] || !skillOpen(s, k) || s.sigils < SK[k].cost) return false; s.sigils -= SK[k].cost; s.tree[k] = 1; return true; }
  function shard(s, n) { s.shards += n; let g = 0; while (s.shards >= T.skills.shards) { s.shards -= T.skills.shards; s.sigils++; g++; } return g; }
  function buySigil(s) { if (s.ob < T.skills.ob || s.rubies < T.skills.rubies) return false; s.rubies -= T.skills.rubies; s.sigils++; return true; }

  // ---- oaths: goals that pay marks, and what marks buy
  const OA = T.oaths.list, tally = (s, k) => k === 'relics' ? held(s) : k === 'heirs' ? keys(s.heir).length : k in CK ? s.count[k] : s[k];
  const oathsOpen = s => s.ob < T.oaths.ob ? [] : OA.filter(o => !s.oaths[o[0]]).slice(0, T.oaths.open), oathDone = (s, o) => tally(s, o[3]) >= o[4];
  function keep(s, id) { const o = oathsOpen(s).find(o => o[0] === id); if (!o || !oathDone(s, o)) return 0; s.oaths[id] = 1; s.marks += o[5]; return o[5]; }
  const markCost = (s, k) => Math.ceil(T.marks[k].base * Math.pow(T.marks[k].grow, s.mk[k]));
  function mark(s, k) { const c = markCost(s, k); if (s.ob < T.oaths.ob || s.mk[k] >= T.marks[k].max || s.marks < c) return false; s.marks -= c; s.mk[k]++; return true; }

  // ---- caskets, relics, the bowl
  function pull(s, n, rnd) { const got = {}; for (let q = 0; q < n; q++) { let x = (rnd || Math.random)() * sum(keys(T.relics).map(k => T.relics[k].w)); for (const k of keys(T.relics)) { x -= T.relics[k].w; if (x <= 0) { s.relics[k]++; got[k] = (got[k] || 0) + 1; break; } } } return got; }
  function openReli(s, rnd) { const n = s.reliN; s.reliN = 0; return n ? pull(s, n, rnd) : null; }
  function openCask(s, rnd) { const n = s.caskN; if (!n) return null; s.caskN = 0; const got = {}, K = keys(T.draughts); for (let i = 0; i < n * (1 + s.forge.fcask); i++) { const k = K[Math.floor((rnd || Math.random)() * K.length)]; s.drink[k]++; got[k] = (got[k] || 0) + 1; } return got; }
  function drink(s, k) { if (!s.drink[k]) return false; s.drink[k]--; s.count.drinks++; s.buff[k] += T.draughts[k].secs * (1 + mk(s, 'brew')); return true; }
  function bowl(s, rnd) { rnd = rnd || Math.random; if (s.bowlN < 1) return null; s.bowlN--; s.count.bowls++; const [a, b] = T.bowl.rubies, r = Math.round(a + rnd() * (b - a)) + s.ob + 3 * sk(s, 'kind'); s.rubies += r; s.caskN++; const rel = rnd() < T.bowl.relic + .1 * sk(s, 'kind'), sh = 1 + (rnd() < .5 ? 1 : 0), sig = shard(s, sh); if (rel) s.reliN++; return { rubies: r, shards: sh, sigils: sig, cask: 1, reli: rel ? 1 : 0 }; }
  function meters(s, d, i, out) { const w = d / rockHp(i); s.cask += w; s.reli += w; if (s.cask >= caskNeed(s)) { s.cask = 0; s.caskGot++; s.caskN++; out.push({ t: 'cask' }); } if (s.reli >= reliNeed(s)) { s.reli = 0; s.reliGot++; s.reliN++; out.push({ t: 'reli' }); } }

  // ---- keepers: every third floor of the deep ends with one. floors done, it stands in the way until it is beaten, once a life
  const keeperOf = d => d > T.keeper.from && d % 3 === 0 ? (d - T.keeper.from) / 3 : 0, keeperHp = d => rockHp(mixOf(d).i) * T.keeper.hp, topped = s => s.open >= T.depth.max && s.bot, barred = s => s.depth === s.open && !s.bot && keeperOf(s.open) > 0 && s.clears >= clearsFor(s.open, s);
  // one blow: a list of places that burn when the time is up. `struck` says whether a point is in one
  const struck = (a, p) => a.Z.some(z => z.k === 'safe' ? Math.hypot(p.x - z.x, p.y - z.y) > z.r : z.k === 'half' ? (p.x < z.x ? -1 : 1) === z.side : Math.hypot(p.x - z.x, p.y - z.y) < z.r);
  function blow(q, k, h, rnd) {
    const R = T.keeper.r, a = { k, hand: true, x: h.x, y: h.y, at: T.keeper.warn, of: 0, Z: [] };
    if (k === 'safe') { let x, y, n = 0; do { x = -.42 + rnd() * .84; y = -.62 + rnd() * 1.24; } while (n++ < 40 && Math.hypot(x - h.x, y - h.y) < .5); a.Z = [{ k, x, y, r: .34 }]; a.x = x; a.y = y; a.at = 1.8; }
    else if (k === 'half') { a.Z = [{ k, x: 0, side: h.x < 0 ? -1 : 1 }]; a.at = 1.5; }
    else if (k === 'stars') { a.Z = [{ k: 'ring', x: h.x, y: h.y, r: .30 }]; for (let i = 0; i < 4; i++) { let x, y, n = 0; do { x = -.62 + rnd() * 1.24; y = -.75 + rnd() * 1.5; } while (n++ < 30 && a.Z.some(z => Math.hypot(z.x - x, z.y - y) < .5)); a.Z.push({ k: 'ring', x, y, r: .30 }); } a.at = 1.5; }
    else { a.Z = [{ k: 'ring', x: h.x, y: h.y, r: k === 'trio' ? .36 : R }]; if (k === 'trio') a.at = q.more === 2 ? 1.15 : .85; }
    a.of = a.at; return a;
  }
  function keeping(s, w, q, dt, hand, out, rnd) {
    const K_ = T.keeper, M = K_.moves[q.boss - 1], P = M.filter(m => m !== 'leech'); q.open = Math.max(0, (q.open || 0) - dt);
    if (q.aim) {
      q.aim.at -= dt; if (q.aim.at > 0) return; const a = q.aim, on_ = !!hand && struck(a, hand); q.aim = null; q.wait = K_.wait;
      if (a.k === 'trio' && a.hand && q.more > 0 && hand && !on_) { q.more--; q.aim = blow(q, 'trio', hand, rnd); } else q.more = 0;
      if (on_) { w.numb = K_.numb * (sk(s, 'salt') ? .5 : 1); w.cd = 0; if (M.includes('leech')) q.hp = Math.min(q.max, q.hp + q.max * K_.leech); } else if (a.hand) { if (!q.aim) { s.count.dodged++; if (hand) q.open = K_.openFor; } } else for (const f of w.fams) if (Math.hypot(f.x - a.x, f.y - a.y) < K_.r + .2) f.out = K_.down;
      out.push({ t: 'slam', x: a.x, y: a.y, Z: a.Z, hit: on_, miss: a.hand && !on_ && !q.aim, open: q.open > 0, drank: on_ && M.includes('leech') }); if (q.aim) out.push({ t: 'aim', k: 'trio' }); return;
    }
    q.wait -= dt; if (q.wait > 0) return; if (hand) { const k = P[(q.turn = (q.turn == null ? -1 : q.turn) + 1) % P.length]; q.more = k === 'trio' ? 2 : 0; q.aim = blow(q, k, hand, rnd); } else q.aim = { k: 'ring', x: q.x, y: q.y, hand: false, at: K_.warn, of: K_.warn, Z: [{ k: 'ring', x: q.x, y: q.y, r: K_.r }] }; out.push({ t: 'aim', k: q.aim.k });
  }

  // ---- what turns up. both only come while a finger is down, so nothing is missed by looking away
  const between = (a, rnd) => a[0] + rnd() * (a[1] - a[0]);
  function sackman(s, w, dt, hand, rnd, out) {
    const K_ = T.sack; if (!w.sack) {
      if (s.best < K_.from) return; if (!w.sackAt) w.sackAt = between(K_.wait, rnd); if ((w.sackT = (w.sackT || 0) + dt) < w.sackAt || !hand || w.rocks[0].boss || w.shrine) return;
      const side = rnd() < .5 ? -1 : 1, h = pickDmg(s) * rate(s) * K_.secs; w.sackT = 0; w.sackAt = 0; w.sack = { x: side * 1.15, y: -.4 + rnd() * .8, tx: side * .4, ty: -.4 + rnd() * .8, hp: h, max: h, t: K_.stay, rest: 0, face: -side, stole: 0 }; out.push({ t: 'sack' }); return;
    }
    const q = w.sack; q.t -= dt; if (q.rest > 0 && q.t > 0) { q.rest -= dt; return; } const dx = q.tx - q.x, dy = q.ty - q.y, D = Math.hypot(dx, dy), m = K_.speed * dt * (q.t <= 0 ? 1.5 : 1); if (Math.abs(dx) > .02) q.face = dx > 0 ? 1 : -1;
    if (D > m) { q.x += dx / D * m; q.y += dy / D * m; return; } if (Math.abs(q.x) > 1.1 && q.t <= 0) { w.sack = null; out.push({ t: 'sackgone' }); return; }
    if (q.t <= 0) { q.tx = q.x < 0 ? -1.2 : 1.2; q.ty = q.y; return; } q.rest = .18 + rnd() * .3; let b = null, far = -1; for (let i = 0; i < 3; i++) { const x = -.62 + rnd() * 1.24, y = -.72 + rnd() * 1.44, e = hand ? Math.hypot(x - hand.x, y - hand.y) : rnd(); if (e > far) { far = e; b = [x, y]; } } [q.tx, q.ty] = b;
  }
  function sackHit(s, w, d, c, rnd, out) {
    const q = w.sack, K_ = T.sack, i = mixOf(s.depth).i; q.hp -= d; const few = price(s, i) * K_.coin * .05; s.coin += few; out.push({ t: 'sackhit', x: q.x, y: q.y, d, crit: c }); if (q.hp > 0) return; w.sack = null; s.count.sacks++;
    const g = { coin: price(s, i) * K_.coin, ore: K_.ore, i, rubies: K_.rubies(s.depth), cask: rnd() < K_.cask ? 1 : 0, reli: rnd() < K_.reli ? 1 : 0, shard: rnd() < K_.shard ? 1 : 0 }; s.coin += g.coin; s.ore[i] += g.ore; s.rubies += g.rubies; s.caskN += g.cask; s.reliN += g.reli; if (g.shard) shard(s, 1); out.push({ t: 'sacked', x: q.x, y: q.y, ...g });
  }
  function shrines(s, w, dt, hand, rnd, out) {
    const K_ = T.shrine; if (s.shr.t > 0 && (s.shr.t -= dt) <= 0) { s.shr.t = 0; out.push({ t: 'shrineend', k: s.shr.k }); }
    if (!w.shrine) { if (s.best < K_.from) return; if (!w.shrineAt) w.shrineAt = between(K_.wait, rnd); if ((w.shrineT = (w.shrineT || 0) + dt) < w.shrineAt || !hand || w.rocks[0].boss || w.sack || s.shr.t > 0) return; const L = keys(K_.list).filter(k => k !== 'wing' || s.slots); let x, y, n = 0; do { x = -.55 + rnd() * 1.1; y = -.6 + rnd() * 1.2; } while (n++ < 30 && Math.hypot(x - hand.x, y - hand.y) < .5); w.shrineT = w.shrineAt = 0; w.shrine = { x, y, k: L[Math.floor(rnd() * L.length)], t: K_.stay, held: 0, born: 0 }; out.push({ t: 'shrine', k: w.shrine.k, x, y }); return; }
    const q = w.shrine; q.born += dt; q.t -= dt; q.held = hand && Math.hypot(hand.x - q.x, hand.y - q.y) < .2 ? q.held + dt : 0; if (q.held > .3) { s.shr = { k: q.k, t: K_.secs }; s.count.shrines++; w.shrine = null; out.push({ t: 'blessed', k: q.k, x: q.x, y: q.y }); } else if (q.t <= 0) { w.shrine = null; out.push({ t: 'shrinegone' }); }
  }

  // ---- the floor
  function spawn(s, w, rnd) {
    const m = mixOf(s.depth), had = [w.plenty, w.mem]; w.rocks = []; w.plenty = 1; w.mem = 1; w.gild = 0; if (sk(s, 'linger') && !w.carry && (had[0] > 1 || had[1] > 1)) { w.carry = had; [w.plenty, w.mem] = had; } else w.carry = null;
    if (barred(s)) { const h = keeperHp(s.depth); w.rocks.push({ id: ++w.id, x: 0, y: .12, i: m.i, hp: h, max: h, flip: 1, rich: 1, born: 0, boss: keeperOf(s.depth), wait: 4, aim: null }); return; }
    w.gild = sk(s, 'hallow') && rnd() < .01 ? 2 : rnd() < gildC(s) ? 1 : 0;
    for (let q = 0; q < nodes(s); q++) { let x, y, tries = 0; do { x = -.70 + rnd() * 1.38; y = -YH + rnd() * 2 * YH; } while (tries++ < 40 && w.rocks.some(r => Math.hypot(r.x - x, r.y - y) < .33)); const i = rnd() < m.chance ? m.i : m.i - 1, h = rockHp(i); w.rocks.push({ id: ++w.id, x, y, i, hp: h, max: h, flip: rnd() < .5 ? -1 : 1, rich: rnd() < tp(s, 'seam') ? 3 : 1, born: 0 }); }
  }
  // the ores a floor holds, the more common first
  const oresAt = d => { const m = mixOf(d); return m.chance >= 1 ? [m.i] : m.chance >= .5 ? [m.i, m.i - 1] : [m.i - 1, m.i]; };
  // the floor to go back to when the next pick upgrade needs ore this floor no longer has, or 0
  const backTo = s => { const c = temperCost(s, 'edge'), m = mixOf(s.depth); return s.temper.edge < T.temper.edge.max && c.i < (m.chance < 1 ? m.i - 1 : m.i) && s.bar[c.i] + Math.floor(s.ore[c.i] / smeltCost(c.i, s)) < c.bars ? c.i * 3 + 3 : 0; };
  function go(s, w, d) { if (d < 1 || d > s.open) return false; s.depth = d; w.rocks = []; w.next = .2; w.chain = []; return true; }
  function gainXp(s, x, out) { if (s.lv >= cap(s)) { s.xp = 0; return; } s.xp += x; while (s.xp >= need(s.lv) && s.lv < cap(s)) { s.xp -= need(s.lv); s.lv++; const a = keys(T.temper).find(k => T.temper[k].lv === s.lv && s.lv > 1); out.push({ t: 'level', lv: s.lv, temper: a, fam: s.lv === T.familiar.slots[0].lv && !s.slots }); if (s.lv % T.level.ten === 0) s.caskN++; s.bestLv = Math.max(s.bestLv, s.lv); } if (s.lv >= cap(s)) s.xp = 0; }
  function payout(s, w, r, out, by) {
    if (r.boss) { const k = r.boss, first = k > s.kmax, n = T.keeper.ore * (on(s, 'tithe') ? 2 : 1), ru = first ? T.keeper.rubies(k) : T.keeper.again(k); s.count.kept++; if (first) { s.kmax = k; s.reliN += 2; } s.ore[r.i] += n; s.broken++; s.rubies += ru; s.caskN++; w.numb = 0; gainXp(s, rockXp(r.i) * xpX(s) * T.keeper.hp, out); out.push({ t: 'kept', k, first, r, n, rubies: ru, reli: first ? 2 : 0 }); return; }
    const n = r.rich * floorX(s, w) * w.plenty * (on(s, 'tithe') ? 2 : 1) * shr(s, 'hand'); s.ore[r.i] += n; s.broken++; const xp = rockXp(r.i) * xpX(s) * w.mem; gainXp(s, xp, out); let c = 0; const mi = worn(s, 'miser'); if (mi) { c = price(s, r.i) * n * .15 * mi; s.coin += c; } out.push({ t: 'break', r, n, by, coin: c }); }
  function hurt(s, w, r, d, out, by, crit) { if (r.hp <= 0) return; if (r.boss && sk(s, 'salt')) d *= 1.5; if (r.boss && r.open > 0) d *= T.keeper.openX; meters(s, Math.min(d, r.hp), r.i, out); r.hp -= d; { const h = r.boss ? 0 : worn(s, 'hangman'); if (h && r.hp > 0 && r.hp <= r.max * h * T.familiar.masks.hangman.each) r.hp = 0; } out.push({ t: 'hit', r, d, crit, by }); if (r.hp <= 0) payout(s, w, r, out, by); }
  function perform(s, w, k, out, freebie, mask) {
    const q = s.rites[k]; if (!q.own || w.fight) return false; if (!freebie) { if (q.n < 1) return false; if (s.free > 0 && k !== 'echo') s.free--; else if (!(sk(s, 'twin') && Math.random() < .15)) q.n--; }
    s.count.rites++; if (k === 'pot') s.count.pots++; if (k === 'chain') s.count.chains++; if (!freebie && !mask) s.life.rites++; out.push({ t: 'rite', k }); const R = T.rites[k];
    if (k === 'pot' || k === 'worms') w.chain.push({ k, at: .28 }); else if (k === 'chain') for (let j = 0; j < 5 + s.forge.fchain; j++) w.chain.push({ k: 'chain', at: .28 + j * .5 });
    else if (k === 'plenty') w.plenty += 1 + s.forge.fplenty; else if (k === 'memory') w.mem += 2; else if (k === 'echo') s.free += 2;
    else if (k === 'jar') { const o = keys(T.rites).filter(x => x !== 'jar' && s.rites[x].own); for (let j = 0; j < 3; j++) { const x = o[Math.floor(Math.random() * o.length)]; s.rites[x].n = Math.min(riteCap(s, x), s.rites[x].n + 1); } }
    return true;
  }
  // hand: {x,y} while held, null when not
  function step(s, w, dt, hand, rnd) {
    const out = []; rnd = rnd || Math.random; s.t0 = 0; s.life.t += dt; { const n = Math.floor(s.bestLv / T.level.ten); if (s.tens < n) { let r = 0, k = 0; while (s.tens < n) { s.tens++; k++; r += s.tens * T.level.ten; } s.rubies += r; s.reliN += k; out.push({ t: 'ten', lv: n * T.level.ten, rubies: r, reli: k, first: true }); } } if (hand) w.touch = true;
    for (const k in s.buff) if (s.buff[k] > 0) s.buff[k] = Math.max(0, s.buff[k] - dt);
    for (const k in s.rites) { const q = s.rites[k], R = T.rites[k]; if (q.own && q.n < riteCap(s, k)) { q.w += dt * refill(s); if (q.w >= R.wait) { q.w = 0; q.n++; } } }
    if (s.obWait > 0) { s.obWait -= dt; if (s.obWait <= 0) { s.obWait = 0; out.push({ t: 'obready' }); } }
    if (s.bowlN < bowlBank(s)) { s.bowl += dt; if (s.bowl >= bowlWait(s)) { s.bowl = 0; s.bowlN++; out.push({ t: 'bowl' }); } }
    w.cd = Math.max(w.cd - dt, hand ? -.1 : 0);
    if (w.fight) { // the obelisk: thirty seconds, pick only
      const f = w.fight; f.t -= dt; const arm = obArm(s, f.n); while (hand && w.cd <= 0 && f.t > 0 && s.obHp > 0) { w.cd += again(s, w) ? 0 : 1 / rate(s); const b = Math.max(0, pickDmg(s) * obX(s) - arm), c = strike(s, rnd), d = b * c.x; if (b > 0 && c.k) { s.count.trues++; if (c.k > 1) s.count.savage++; } s.obHp -= d; f.did += d; out.push({ t: 'obhit', d, crit: b > 0 ? c.k : 0 }); }
      if (f.echo && (s.obHp <= 0 || f.t <= 0)) { const win = s.obHp <= 0, max = obHpOf(f.n); s.obHp = 0; w.fight = null; if (!win) { out.push({ t: 'obend', did: f.did, max, echo: true }); return out; } s.echo++; const g = echoPay(s.echo); s.rubies += g.rubies; s.caskN += g.cask; out.push({ t: 'obdown', n: s.echo, echo: true, ...g }); return out; }
      if (s.obHp <= 0) { const sg = T.skills.sigils(s.ob); s.sigils += sg; s.ob++; s.obHp = 0; s.obWait = 0; const r = T.obelisk.rubies(s.ob); s.rubies += r; s.reliN += 2; s.caskN += 2; most(s, 'spare', f.t); w.fight = null; out.push({ t: 'obdown', n: s.ob, rubies: r, sigils: sg }); } else if (f.t <= 0) { s.obHp = 0; s.obWait = obWaitOf(s); w.fight = null; out.push({ t: 'obend', did: f.did, max: obHpOf(f.n) }); }
      return out;
    }
    if (w.next > 0) { w.next -= dt; if (w.next <= 0) { spawn(s, w, rnd); out.push({ t: 'floor', gild: w.gild }); } return out; }
    if (!w.rocks.length) { w.next = .01; return out; }
    sackman(s, w, dt, hand, rnd, out); shrines(s, w, dt, hand, rnd, out);
    const near = (x, y, r) => w.rocks.filter(o => o.hp > 0 && Math.hypot(o.x - x, o.y - y) < r + (o.boss ? .34 : .10));
    w.numb = Math.max(0, w.numb - dt); { const q = w.rocks[0]; if (q.boss && q.hp > 0) keeping(s, w, q, dt, hand, out, rnd); } while (hand && w.cd <= 0 && !w.numb) { w.cd += again(s, w) ? 0 : 1 / rate(s); const c_ = strike(s, rnd), c = c_.k, d = pickDmg(s) * c_.x, L = near(hand.x, hand.y, reach(s)), zk = w.sack && Math.hypot(w.sack.x - hand.x, w.sack.y - hand.y) < reach(s) + .12 ? 1 : 0; if (c && L.length) { s.count.trues++; if (c > 1) s.count.savage++; } out.push({ t: 'swing', crit: c, n: L.length + zk }); if (zk) sackHit(s, w, d, c, rnd, out); for (const r of L) hurt(s, w, r, d, out, 'pick', c); }
    for (const c of w.chain) { c.at -= dt; if (c.at <= 0) { const eat = T.rites[c.k].eat, d = eat ? 0 : riteDmg(s, c.k), L = w.rocks.filter(r => r.hp > 0); out.push({ t: 'boom', k: c.k }); if (!eat && sk(s, 'blood') && rnd() < .05) { s.rubies++; out.push({ t: 'ruby' }); } for (const r of L) hurt(s, w, r, eat ? r.hp * (r.boss ? T.rites[c.k].eatK : eat) : d, out, 'rite'); } } w.chain = w.chain.filter(c => c.at > 0);
    while (w.fams.length < s.slots) w.fams.push({ x: -.6 + .6 * w.fams.length, y: -.8, cd: rnd(), to: 0, face: 1 }); w.fams.length = s.slots;
    // the finger leads the flock: they hunt what is in its ring first, and hit it harder
    const led = new Set(hand && !w.numb ? near(hand.x, hand.y, reach(s)).map(o => o.id) : []);
    w.fams.forEach((f, j) => {
      let r = w.rocks.find(o => o.id === f.to && o.hp > 0); if (r && led.size && !led.has(r.id)) r = null; if (!r) { const taken = w.fams.map(o => o.to), L = w.rocks.filter(o => o.hp > 0 && (!led.size || led.has(o.id))).sort((a, b) => Math.hypot(a.x - f.x, a.y - f.y) + (taken.includes(a.id) ? 1 : 0) - Math.hypot(b.x - f.x, b.y - f.y) - (taken.includes(b.id) ? 1 : 0)); r = L[0]; f.to = r ? r.id : 0; }
      if (f.out > 0) { f.out -= dt; return; } f.cd -= dt; if (!r) return; const ax = r.boss ? r.x + [-.34, .34, -.2, .2][j] : r.x, ay = r.boss ? r.y + [.12, .12, -.2, -.2][j] : r.y + .16, dx = ax - f.x, dy = ay - f.y, D = Math.hypot(dx, dy), m = famMove(s) * dt; if (Math.abs(dx) > .03) f.face = dx > 0 ? 1 : -1; if (D > m) { f.x += dx / D * m; f.y += dy / D * m; } else { f.x = ax; f.y = ay; }
      if (D < famReach(s) && f.cd <= 0) { f.cd = 1 / famRate(s); out.push({ t: 'peck', j, x: r.x, y: r.y }); const d = famDmg(s); for (const o of near(r.x, r.y, famReach(s) * .7)) hurt(s, w, o, led.has(o.id) && !o.boss ? d * T.familiar.led : d, out, 'fam'); }
    });
    if (sk(s, 'auto') && s.autoRite) { w.autoT += dt; const q = s.rites[s.autoRite]; if (w.autoT >= 1.5 && !w.chain.length && w.rocks.some(r => r.hp > 0) && q && q.own && (q.n >= 1 || s.free > 0)) { w.autoT = 0; perform(s, w, s.autoRite, out); } }
    const py = worn(s, 'pyre'), pl = worn(s, 'plague'); if (py && s.rites.pot.n >= riteCap(s, 'pot')) for (let j = 0; j < py; j++) perform(s, w, 'pot', out, j > 0, true);
    if (pl) { w.plagueT += dt * pl; if (w.plagueT >= 40) { w.plagueT = 0; const L = keys(T.rites).filter(k => s.rites[k].own); perform(s, w, L[Math.floor(rnd() * L.length)], out, true); } }
    if (w.rocks.every(r => r.hp <= 0)) { const won = !!w.rocks[0].boss;
      w.next = T.depth.next; w.chain = w.chain.slice(); s.count.floors++; if (w.gild) s.count.gilded++; w.streak = w.touch ? 0 : (w.streak || 0) + 1; w.touch = false; most(s, 'hands', w.streak); out.push({ t: 'clear' });
      if (s.depth === s.open) { if (!won) s.clears++; if (won && s.open >= T.depth.max) s.bot = true; else if (s.clears >= clearsFor(s.depth, s) && s.open < T.depth.max && (won || !keeperOf(s.open))) { s.open++; if (s.life.t <= T.oaths.swift) most(s, 'swift', s.open); if (!s.life.rites) most(s, 'pure', s.open); const first = s.open > s.best; s.best = Math.max(s.best, s.open); out.push({ t: 'open', d: s.open, first }); s.clears = 0; if (s.auto) s.depth = s.open; else s.clears = 0; } }
    }
    return out;
  }
  // the second hand: every fourth swing is followed at once by another
  const again = (s, w) => sk(s, 'second') && ++w.sw % 5 === 4;
  const obSecs = s => T.obelisk.secs + mk(s, 'breath');
  // about what a full fight does, holding the whole time
  const deep = s => 1 + (sk(s, 'deep') ? .15 * (sk(s, 'ruinous') ? 3 * 1.4 - 1 : 2) : 0), fightDmg = (s, n = s.ob) => Math.max(0, pickDmg(s) * obX(s) - obArm(s, n)) * Math.floor(rate(s) * obSecs(s) * (sk(s, 'second') ? 1.25 : 1)) * (1 + critC(s) * (critX(s) * deep(s) - 1));
  // echoes: what you beat in earlier lives comes back after a burial, weakest first, each once a life, for a little
  const echoes = s => Math.max(0, s.echoTo - s.echo), echoPay = n => ({ rubies: Math.round(T.obelisk.rubies(n) * T.echo.rubies), cask: n % T.echo.cask ? 0 : 1 });
  function fight(s, w, echo) { if (w.fight || (echo ? !echoes(s) : s.obWait > 0)) return false; const n = echo ? s.echo : s.ob; s.obHp = obHpOf(n); w.fight = { t: obSecs(s), did: 0, n, echo: !!echo }; w.chain = []; w.cd = .3; return true; }

  function bury(s, w) {
    if (!canBury(s) || w && w.fight) return 0; const e = embersNow(s); s.embers += e; most(s, 'grave', e); s.buried++; s.echo = 0; s.echoTo = s.ob; s.life = { t: 0, rites: 0 }; s.lv = 1; s.xp = 0; s.coin = 0; s.dustGot = 0; s.ore.fill(0); s.bar.fill(0); s.temper = zero(T.temper); s.depth = s.open = 1; s.clears = 0; s.bot = false; if (sk(s, 'shallow')) { s.temper.edge = 9; s.depth = s.open = 4; } if (sk(s, 'pit')) { s.temper.edge = 36; s.depth = s.open = 13; } if (w) { w.rocks = []; w.next = .3; w.chain = []; } return e;
  }

  // ---- while you were away: familiars alone, on the floor you left them
  function away(s, sec, rnd) { s.shr.t = 0;
    rnd = rnd || Math.random; const got = { sec, ore: {}, relics: 0, casks: 0, floors: 0, capped: sec > awayMax(s) * 3600 }; if (sec < T.away.min) return got; const out = [];
    for (const k in s.rites) { const q = s.rites[k]; if (q.own) q.n = Math.min(riteCap(s, k), q.n + Math.floor(sec * refill(s) / T.rites[k].wait)); } for (const k in s.buff) s.buff[k] = Math.max(0, s.buff[k] - sec); s.obWait = Math.max(0, s.obWait - sec); s.bowlN = Math.min(bowlBank(s), s.bowlN + Math.floor(sec / bowlWait(s)));
    got.bowl = s.bowlN; most(s, 'gone', sec / 3600); got.from = got.to = s.depth; got.lv0 = s.lv; got.first = []; if (!s.slots) return got;
    // with auto on they dig down too, until a floor would take them too long
    const D = famDmg(s) * famRate(s) * s.slots * 1.25, g = 1 + gildC(s) * (gildX(s) - 1) + .01 * 49 * sk(s, 'hallow'), add = (i, n) => { n = Math.floor(n); if (n > 0) { s.ore[i] += n; got.ore[i] = (got.ore[i] || 0) + n; } };
    const one = d => { const m = mixOf(d), hp = m.i ? rockHp(m.i) * m.chance + rockHp(m.i - 1) * (1 - m.chance) : rockHp(0); return Math.max(1.6, nodes(s) * (Math.max(hp, famDmg(s)) / D + .35 / famMove(s) / s.slots)); };
    let left = Math.min(sec, awayMax(s) * 3600) * (sk(s, 'awake') ? 1 : T.away.rate), n = 0; const home = s.depth; let dig = s.auto && s.depth === s.open;
    if (s.auto && one(home) > T.away.slow) { let d = home; while (d > 1 && one(d) > T.away.slow) d--; s.depth = got.at = d; dig = false; } // too hard for them: they go where they can work
    for (let go_ = true; go_;) {
      const d = s.depth, m = mixOf(d), top = dig && d === s.open && !topped(s), need_ = top ? Math.max(1, clearsFor(d, s) - s.clears) : Infinity, k = Math.min(Math.floor(left / one(d)), need_), r = k * nodes(s); left -= k * one(d); got.floors += k; n += r; add(m.i, r * m.chance * g); if (m.i) add(m.i - 1, r * (1 - m.chance) * g);
      gainXp(s, r * rockXp(m.i) * m.chance * (1 + rl(s, 'candle')) * (1 + hr(s, 'book')), out); go_ = k === need_; if (top) s.clears += k;
      if (go_ && keeperOf(s.open)) { got.barred = keeperOf(s.open); dig = false; } else if (go_) { s.open++; s.clears = 0; if (s.open > s.best) { s.best = s.open; if (mixOf(s.open).i !== mixOf(s.open - 1).i) got.first.push(mixOf(s.open).i); } got.to = s.open; if (one(s.open) <= T.away.slow) s.depth = s.open; }
    }
    if (got.at) s.depth = home; else if (dig) s.depth = s.open; s.count.floors += got.floors; got.levels = s.lv - got.lv0; got.casks = Math.min(20, Math.floor(sec / 3600 * .5)); got.relics = Math.min(8, Math.floor(sec / 3600 * .2)); s.caskN += got.casks; s.reliN += got.relics; s.broken += n; return got;
  }

  // ---- saves
  const num = (x, d, lo, hi) => typeof x === 'number' && isFinite(x) ? Math.min(Math.max(x, lo), hi) : d;
  function load(o) {
    if (!o || typeof o !== 'object' || !(o.v >= 1) || o.v > VER) return null; const s = fresh(), int = (x, d, lo, hi) => Math.floor(num(x, d, lo, hi));
    for (const k of ['t', 'born', 'xp', 'coin', 'rubies', 'dust', 'embers', 'obHp', 'obWait', 'cask', 'reli', 'caskN', 'reliN', 'caskGot', 'reliGot', 'bowl', 'buried', 'broken', 'dustGot', 'clears', 'free']) s[k] = num(o[k], s[k], 0, 1e300);
    s.ob = int(o.ob, 0, 0, 500); s.echoTo = int(o.echoTo, s.buried ? s.ob : 0, 0, s.ob); s.echo = int(o.echo, 0, 0, s.echoTo); s.sigils = int(o.sigils, sigilsFor(s.ob), 0, 1e9); s.shards = int(o.shards, 0, 0, 9); for (const k in SK) if (o.tree && o.tree[k]) s.tree[k] = 1; s.autoRite = T.rites[o.autoRite] ? o.autoRite : o.autoRite === null ? null : 'pot'; s.bowlN = int(o.bowlN, 1, 0, bowlBank(s)); s.lv = int(o.lv, 1, 1, cap(s)); s.bestLv = Math.max(s.lv, int(o.bestLv, 1, 1, 1e5)); s.open = int(o.open, 1, 1, T.depth.max); s.depth = int(o.depth, 1, 1, s.open); s.best = Math.max(s.open, int(o.best, 1, 1, T.depth.max)); s.auto = o.auto !== false; if (o.shr && T.shrine.list[o.shr.k]) s.shr = { k: o.shr.k, t: num(o.shr.t, 0, 0, T.shrine.secs) }; s.kmax = int(o.kmax, 0, 0, T.keeper.names.length); s.bot = !!o.bot && s.open >= T.depth.max; s.slots = int(o.slots, 0, 0, 3 + sk(s, 'mouth')); s.obHp = 0;
    for (const k of ['ore', 'bar']) if (Array.isArray(o[k])) for (let i = 0; i < N; i++) s[k][i] = num(o[k][i], 0, 0, 1e300);
    const take = (k, src, max) => { for (const q in s[k]) s[k][q] = int(o[k] && o[k][q], 0, 0, max ? max(q) : 1e9); }; take('temper', 0, q => T.temper[q].max); take('fam', 0, q => T.familiar.up[q].max); take('forge', 0, q => forgeMax(s, q)); take('relics'); take('drink'); take('mk', 0, q => T.marks[q].max); s.marks = int(o.marks, 0, 0, 1e9); s.tens = int(o.tens, 0, 0, 1e4); for (const q in CK) s.count[q] = num(o.count && o.count[q], 0, 0, 1e300); for (const q of OA) if (o.oaths && o.oaths[q[0]]) s.oaths[q[0]] = 1; s.life = o.life ? { t: num(o.life.t, 1e9, 0, 1e12), rites: int(o.life.rites, 1, 0, 1e9) } : { t: 1e9, rites: 1 }; for (const q in s.buff) s.buff[q] = num(o.buff && o.buff[q], 0, 0, 1e7);
    for (const h of HID) if (o.heir && o.heir[h] > 0) s.heir[h] = int(o.heir[h], 1, 1, heirMax(s, h)); for (const m in T.familiar.masks) if (o.masks && o.masks[m]) s.masks[m] = 1; if (Array.isArray(o.mask)) for (let i = 0; i < 4; i++) if (s.masks[o.mask[i]] && T.familiar.masks[o.mask[i]]) s.mask[i] = o.mask[i];
    for (const k in s.rites) { const q = o.rites && o.rites[k]; if (q) s.rites[k] = { n: int(q.n, 0, 0, riteCap(s, k)), w: num(q.w, 0, 0, 1e4), own: !!q.own || !T.rites[k].rubies }; } return s;
  }
  const hash = j => { let h = 7; for (let i = 0; i < j.length; i++) h = (h * 31 + j.charCodeAt(i)) >>> 0; return h.toString(36); };
  const pack = s => { const j = JSON.stringify(s); return 'GD1.' + btoa(j).replace(/=+$/, '') + '.' + hash(j); };
  function unpack(c) { try { const m = String(c).replace(/\s+/g, '').match(/^GD1\.([A-Za-z0-9+/]+)\.([a-z0-9]+)$/); if (!m) return null; const j = atob(m[1]); return hash(j) === m[2] ? load(JSON.parse(j)) : null; } catch (e) { return null; } }
  const UU = ['', 'K', 'M', 'B', 'T', 'Qa', 'Qi', 'Sx', 'Sp', 'Oc', 'No', 'Dc'];
  function fmt(x) { if (x < 1000) return x < 10 && x % 1 > .05 && x % 1 < .95 ? x.toFixed(1) : String(Math.floor(x + 1e-6)); let e = Math.floor(Math.log10(x) / 3 + 1e-9), m = x / Math.pow(10, e * 3); if (m >= 999.5) { m /= 1000; e++; } return e < UU.length ? (m < 10 ? m.toFixed(2) : m < 100 ? m.toFixed(1) : m.toFixed(0)) + UU[e] : x.toExponential(2).replace('e+', 'e'); }

  // what you could buy this minute that would hurt obelisk n more, best first. tries each one on a copy, never on the save
  function advice(s, n) {
    const cp = () => JSON.parse(JSON.stringify(s)), hit = q => { const f = fightDmg(q, n); return f > 0 ? f : 0; }, raw = q => pickDmg(q) * obX(q), was = hit(s), out = [];
    const go_ = (tab, kind, k, f) => { const q = cp(); if (f(q) === false) return; const a = hit(q), x = was > 0 ? a / was : raw(q) / raw(s); if (x > 1.004) out.push({ tab, kind, k, x, ok: a >= obHpOf(n) }); };
    go_('temper', 'all', '', q => temperAll(q) > 0); for (const k in T.forge) go_('forge', 'forge', k, q => forge(q, k)); for (const k of HID) go_('grave', 'heir', k, q => heir(q, k)); for (const k in T.marks) go_('oaths', 'mark', k, q => mark(q, k)); for (const k in SK) go_('skills', 'skill', k, q => carve(q, k)); for (const k in T.draughts) if (!on(s, k)) go_('relics', 'drink', k, q => drink(q, k)); if (s.lv < cap(s)) go_('', 'level', '', q => { q.lv++; });
    return out.sort((a, b) => b.x - a.x);
  }
  root.Core = { advice, struck, shr, keeperOf, keeperHp, barred, topped, temperAll, temperCan, held, hoardX, echoes, echoPay, wear, doff, buyMask, worn, lvX, OA, tally, oathsOpen, oathDone, keep, mark, markCost, obSecs, refill, SK, sk, carve, skillOpen, buySigil, shard, sigilsFor, strike, riteCap, bowlBank, heirMax, forgeMax, awayMax, slotNext, slotOk, floorX, T, N, HL, HID, tierOf, fresh, live, step, fight, bury, away, go, backTo, oresAt, spawn, perform, temper, temperCost, shown, smelt, sell, smeltCost, price, grind, dustPrice, famCost, famUp, famSlot, mask, forge, forgeCost, learn, unearth, heir, heirNew, heirUp, tierOwned, openReli, openCask, drink, bowl, bowlWait, load, pack, unpack, fmt, need, cap, clearsFor, region, mixOf, canBury, embersNow, obHpOf, fightDmg, obArm, obX, pickDmg, rate, critC, critX, reach, riteDmg, famDmg, famRate, rockHp, caskNeed, reliNeed, gildC, hr, rl, YH };
  if (typeof module !== 'undefined') module.exports = root.Core;
})(typeof window !== 'undefined' ? window : globalThis);
