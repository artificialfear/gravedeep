// a steady player: holds `hold` of the time, smelts, tempers, fights obelisks, gets buried when stuck
const C = require('../core.js'), T = C.T, K = Object.keys;
function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function manage(s, w, r) {
  while (C.famSlot(s)); if (s.bowlN) C.bowl(s, r); C.openCask(s, r); C.openReli(s, r); for (const k in s.drink) if (s.drink[k] && !s.buff[k]) C.drink(s, k);
  for (let i = 0; i < C.N; i++) { const c = C.temperCost(s, 'edge'); if (i >= c.i - 3) C.smelt(s, i, 1e9, r); if (i < c.i - 1) C.sell(s, i, 1e12); }
  for (let g = 0; g < 80; g++) { let did = C.temper(s, 'edge'); for (const k of K(T.temper)) if (k !== 'edge') { const c = C.temperCost(s, k), e = C.temperCost(s, 'edge'); if (c.i !== e.i || s.bar[c.i] > c.bars * 3) did = C.temper(s, k) || did; } if (!did) break; }
  if (s.slots) { if (s.coin > C.dustPrice(s) * 20) C.grind(s, Math.floor(s.coin * .3 / C.dustPrice(s))); for (const k of K(s.fam)) C.famUp(s, k); for (const m of ['pyre', 'miser', 'plague', 'hangman']) if (!s.masks[m]) C.mask(s, ['pyre', 'miser', 'plague', 'hangman'].indexOf(m), m); }
  for (const o of C.oathsOpen(s)) if (C.keep(s, o[0])) (s.log_ = s.log_ || []).push(o[0]); for (const k of K(T.marks)) C.mark(s, k); for (const k of K(C.SK)) C.carve(s, k); if (s.ob >= 4 && s.rubies > 400) C.buySigil(s); for (const k of K(T.rites)) C.learn(s, k); for (const k of K(T.forge)) C.forge(s, k); for (const t of [0, 1]) while (C.unearth(s, t, r)); for (let g = 0; g < 50; g++) if (!C.HID.map(h => C.heir(s, h)).some(Boolean)) break;
}
function play(hours, hold, seed, cb) {
  const s = C.fresh(), w = C.live(), r = rng(seed), log = []; let t = 0, m = 0, stuck = 0, since = 0; const D = .1, note = (...a) => log.push([(t / 60).toFixed(1), ...a]);
  while (t < hours * 3600) {
    t += D; m += D; since += D; let hand = null; if (w.fight) hand = { x: 0, y: 0 }; else if ((t % 60) / 60 < hold) { const L = w.rocks.filter(o => o.hp > 0); if (L.length) { let b = L[0], v = 0; for (const a of L) { const n = L.filter(o => Math.hypot(o.x - a.x, o.y - a.y) < C.reach(s) + .1).length; if (n > v) { v = n; b = a; } } hand = b; if (b.boss && b.aim && r() < .97 && Math.hypot(b.x + .5 - b.aim.x, b.y - b.aim.y) > T.keeper.r) hand = { x: b.x + .5, y: b.y }; } }
    for (const e of C.step(s, w, D, hand, r)) { if (e.t === 'open') { note('depth', e.d); stuck = 0; } if (e.t === 'kept') note('KEEPER', e.k, e.first ? 'first' : ''); if (e.t === 'obdown' && e.echo) s.ech_ = (s.ech_ || 0) + 1; else if (e.t === 'obdown') note('OBELISK', e.n, 'lv' + s.lv); if (e.t === 'obdown') note('skills', K(s.tree).length, 'sigils', s.sigils); if (e.t === 'level' && [5, 10, 20, 30, 40].includes(e.lv)) note('level', e.lv); }
    if (hold && (t % 60) / 60 < hold) for (const k of ['plenty', 'worms', 'pot', 'chain']) if (s.rites[k].n > 1 && w.rocks.filter(o => o.hp > 0).length > 6 && !w.chain.length) { C.perform(s, w, k, []); break; }
    if (m > 4) { m = 0; manage(s, w, r); if (!w.fight) { const q = C.backTo(s) || (s.depth < s.open && s.bar[C.temperCost(s, 'edge').i] >= C.temperCost(s, 'edge').bars * 3 ? s.open : 0) || (s.depth < s.open && C.mixOf(s.depth).i !== C.temperCost(s, 'edge').i ? s.open : 0); if (q && q !== s.depth) C.go(s, w, Math.min(q, s.open)); } if (!w.fight && !process.env.NOECHO && C.echoes(s) && C.fightDmg(s, s.echo) > C.obHpOf(s.echo) * 1.1) C.fight(s, w, true); if (!s.obWait && !w.fight && C.fightDmg(s) > C.obHpOf(s.ob) * .95) C.fight(s, w); stuck += 4; if (C.canBury(s) && !w.fight && (process.env.QUICK ? s.life.t > +process.env.QUICK * 60 : stuck > 900 || s.lv >= C.cap(s) && stuck > 240)) { note('BURIED lv' + s.lv, 'depth' + s.open, '+' + C.bury(s, w)); stuck = 0; since = 0; } }
  }
  return { s, log };
}
module.exports = { play, rng };
if (require.main === module) { const { s, log } = play(+process.argv[2] || 6, +process.argv[3] || .5, 3); console.log(log.map(a => a.join(' ')).join(' | ')); console.log({ ob: s.ob, buried: s.buried, best: s.best, relics: s.relics, heir: s.heir, fam: s.fam, forge: s.forge, rubies: s.rubies, sigils: s.sigils, skills: K(s.tree).length + '/' + K(C.SK).length, embers: s.embers, oaths: K(s.oaths).length, mk: s.mk, marks: s.marks, count: s.count }); }
