// Sound: small files, varied in pitch so no two swings are the same.
const Sound = (() => {
  let ac, master, amb, ready = false, buf = {}, vol = 0.8, ambSrc = null, moan = 0, last = {}, gaps = {};
  const SETS = { pick: 6, crit: 2, far: 3, break: 3, chain: 3, guard: 3, moan: 4, drip: 3, rock: 3, wing: 2 }, ONE = ['unchain', 'toll', 'drop0', 'drop1', 'drop2', 'tap', 'death', 'rise', 'amb', 'smelt', 'coins', 'boom', 'level'];
  const files = () => [...Object.entries(SETS).flatMap(([k, n]) => Array.from({ length: n }, (_, i) => k + i)), ...ONE];
  function start(v) {
    if (ac) { ac.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
    try { if (navigator.audioSession) navigator.audioSession.type = 'ambient'; } catch (e) { }
    ac = new A({ latencyHint: 'interactive' }); const c = ac.createDynamicsCompressor(); c.threshold.value = -14; c.ratio.value = 5; c.attack.value = .003; c.release.value = .18; master = ac.createGain(); master.gain.value = vol * vol; master.connect(c).connect(ac.destination); ac.resume();
    files().forEach(async n => { try { const r = await fetch(`snd/${n}.mp3?v=${v}`); const b = await r.arrayBuffer(); buf[n] = await new Promise((y, z) => ac.decodeAudioData(b, y, z)); if (n === 'amb') loop(); } catch (e) { } });
  }
  function loop() { if (!buf.amb || ambSrc) return; amb = ac.createGain(); amb.gain.value = 0; ambSrc = ac.createBufferSource(); ambSrc.buffer = buf.amb; ambSrc.loop = true; ambSrc.loopStart = .06; ambSrc.loopEnd = buf.amb.duration - .06; ambSrc.connect(amb).connect(master); ambSrc.start(); amb.gain.setTargetAtTime(.42, ac.currentTime, 2.5); }
  function play(k, o) {
    if (!ac || ac.state !== 'running' || vol <= 0) return; o = o || {}; let n = k; if (SETS[k]) { let i = Math.floor(Math.random() * SETS[k]); if (i === last[k]) i = (i + 1) % SETS[k]; last[k] = i; n = k + i; }
    const b = buf[n]; if (!b) return; const q = (o.gap || 0), nt = ac.currentTime; if (q) { if (nt - (gaps[k] || -9) < q) return; gaps[k] = nt; } const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.playbackRate.value = (o.rate || 1) * (1 + (Math.random() - .5) * (o.vary == null ? .1 : o.vary)); g.gain.value = o.g == null ? 1 : o.g; let t = g; if (ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, o.pan || 0)); g.connect(p); t = p; } s.connect(g); t.connect(master); s.start(ac.currentTime + (o.at || 0));
  }
  const duck = (x, t) => { if (amb) amb.gain.setTargetAtTime(.42 * x, ac.currentTime, t || .4); };
  function idle(dt) { if (!ac) return; moan -= dt; if (moan <= 0) { moan = 14 + Math.random() * 30; if (Math.random() < .55) play('drip', { g: .5, pan: Math.random() * 1.6 - .8 }); else play('moan', { g: .16 + Math.random() * .2, pan: Math.random() * 1.6 - .8, vary: .25 }); } }
  return { start, play, duck, idle, set(v) { vol = v; if (master) master.gain.setTargetAtTime(v * v, ac.currentTime, .05); }, pause() { ac && ac.suspend(); }, resume() { ac && ac.resume(); }, files };
})();
