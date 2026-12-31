// The second set of sounds and how it is played: weight, distance, room for the few nearest blows, feet and hooves (31 December 2026). The owner heard both that day: "new is better". What was measured: docs/sound-table.md.
// The old set is still there: open the game with ?sound=old. For everybody: write 'old' in the next line.
const USUAL = 'new';
const asked = (() => { try { return new URLSearchParams(location.search).get('sound') || localStorage.getItem('aoi-sounds'); } catch (e) { return null; } })();
export const NEW = (asked === 'new' || asked === 'old' ? asked : USUAL) === 'new';
import { strength, partOf } from './volume.js';
import { TAKES2 } from './takes2.js';

// What differs from LEVEL in js/audio.js, and what is new (dB on the same scale).
export const LEVEL2 = {
  volley: { db: -20, gap: 420, kind: 'fight', same: 2 }, // a whole row of bows at once
  tread: { db: -29.5, gap: 170, kind: 'feet', same: 3 }, gallop: { db: -32, gap: 900, kind: 'feet', same: 3 }, march: { db: -40, gap: 1300, kind: 'feet', same: 2 }, // an elephant's foot, horses that run, many men who walk
  place: { db: -25, gap: 60, kind: 'sign' }, bringwood: { db: -33, gap: 200, kind: 'work', same: 2 }, bringstone: { db: -33, gap: 200, kind: 'work', same: 2 }, bringfood: { db: -34, gap: 200, kind: 'work', same: 2 }, bringiron: { db: -34, gap: 200, kind: 'work', same: 2 },
  ageup: { db: -18, gap: 3000, kind: 'sign', same: 1 }, triumph: { db: -17, gap: 3000, kind: 'sign', same: 1 }, wounded: { db: -19, gap: 1500, kind: 'sign', same: 1 },
  cannon: { db: -11.5, same: 3 }, greatgun: { db: -10.5, gap: 300, kind: 'big', same: 2, of: 'cannon', deep: 0.7 }, collapse: { db: -13.5, same: 2 }, elephantfall: { db: -14.5, same: 2 }, ram: { db: -18.5 }, ballstone: { db: -16 }, tusk: { db: -19 }, stab: { db: -24 }, chop: { db: -28 }, built: { db: -20, same: 1 },
  gate_open: { db: -27.5, gap: 700, kind: 'sign', same: 2 }, gate_close: { db: -25.5, gap: 700, kind: 'sign', same: 2 },
  sword: { db: -20.5, same: 4 }, arrowhit: { db: -26, same: 4 }, shoot: { db: -27, gap: 45, same: 4 }, cut: { db: -24, same: 4 },
};
export const BEDS2 = { battle: { db: -41, slow: 1.4, wide: 0.012 } }; // iron, wood and hooves of a great fight, dull and far; it swells with the blows that find no room of their own
const MOST2 = { fight: 7, work: 5, big: 5, wild: 3, beast: 2, sign: 5, feet: 5 }, ALL2 = 28;
const HEAVY = { cannon: 0.45, greatgun: 0.35, collapse: 0.45, elephantfall: 0.55, ballstone: 0.6, ram: 0.6, treefall: 0.8, gunfall: 0.7, beamfall: 0.6, matchlock: 0.72, volley: 0.8 }; // to what the blows step back while it strikes
const FRONT = { alarm: 2.4, wounded: 1.3, ageup: 2.4, triumph: 2.6, lookout: 1.2 }; // for how many seconds all else steps back
const TELL = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches, db = (v) => 10 ** (v / 20);

// The desk, behind Audio.wire: great things have a way of their own, past the presses of the blows, so that ten swords do not squeeze a cannon; signals go past both; hall gives back a little of everything, as open ground and walls do.
export function desk(a, c, mix, press, gain, back) {
  a.crowd = gain(1, a.fx); a.great = gain(1, press(gain(back(-6, 2) * db(6.6), a.roof), -6, 2, 6, 0.015, 0.25)); /* 0.42 is the share of the common way */ a.great.gain.value = 0.42; a.front = gain(db(4.6), mix); a.told = 0; a.lately = {}; a.heard2 = 0; a.voices2 = []; a.bows = [];
  if (TELL) return; // a telephone does without
  const n = Math.floor(c.sampleRate * 1.1), b = c.createBuffer(2, n, c.sampleRate);
  for (let s = 0; s < 2; s++) { const d = b.getChannelData(s); let y = 0, z = 0; for (let i = 0; i < n; i++) { const t = i / c.sampleRate, k = 0.42 * Math.exp(-t * 2.2) + 0.03; y += k * (Math.random() * 2 - 1 - y); z += 0.018 * (y - z); d[i] = (y - z) * Math.exp(-t / 0.19) * Math.min(1, t / 0.012); } }
  const h = c.createConvolver(); h.buffer = b; h.connect(gain(db(4.6) * 0.9, mix)); a.hall = h;
}
const dip = (p, to, now, hold, away, full = 1) => { p.cancelScheduledValues(now); p.setTargetAtTime(to * full, now, 0.012); p.setTargetAtTime(full, now + hold, away); };

// One of the takes that was not heard lately: the last half of them stay out.
function choose(a, n) {
  const all = a.takes[n] || [], there = all.map((_, k) => k).filter((k) => all[k]); if (there.length < 2) return undefined; const old = a.lately[n] ||= [], free = there.filter((k) => !old.includes(k)), some = free.length ? free : there.filter((k) => k !== old[old.length - 1]);
  const k = some[Math.floor(Math.random() * some.length)]; old.push(k); while (old.length > Math.max(1, Math.floor(there.length / 2))) old.shift(); return k;
}

// In place of Audio.sound. S: the workshop's sounds, L: the levels.
export function sound(a, name, x, y, soft, take, S, LEVELS) {
  const s = S[name] || {}, L = LEVELS[name], kind = L.kind || s.kind, wild = kind === 'wild', c = a.ctx, now = c.currentTime, mine = strength(a.vol[partOf(name, kind)]), n = L.of || name; if (!mine) return; a.want(name);
  if (a.gone[n]) { if (a.gone[n] === true) { a.gone[n] = 1; a.back(n, Math.floor(Math.random() * a.countOf(n))).then(() => { delete a.gone[n]; a.sound(name, x, y, soft); }, () => { a.gone[n] = true; }); } return; }
  if (name === 'shoot') { // many bows in the same breath are one volley
    a.bows = a.bows.filter((b) => now - b[0] < 0.25); a.bows.push([now, x, y]); if (now - (a.last.volley ?? -9) < 0.22) { a.heard2 += 0.5; return; }
    if (a.bows.length >= 4) { const m = [1, 2].map((k) => a.bows.reduce((q, b) => q + (b[k] ?? 0), 0) / a.bows.length); a.bows = []; a.sound('volley', x === undefined ? undefined : m[0], x === undefined ? undefined : m[1], soft); return; }
  }
  if (now - (a.last[name] ?? -9) < (L.gap || s.gap) / 1000 * (0.7 + Math.random() * 0.6)) { if (kind === 'fight') a.heard2 += 0.6; return; }
  let vol = soft, pan = 0, off = 0, side = 0;
  if (x !== undefined && a.ear) {
    const [h, v, near] = a.ear(x, y), d = Math.hypot(h, v); off = Math.max(0, d - 0.75);
    vol *= Math.exp(-off * (L.carry || (wild ? 3 : kind === 'big' ? 1.3 : 1.9))) * (wild ? near * near : near) * (kind === 'fight' ? 1 - 0.3 * Math.min(1, d) : 1); pan = Math.max(-0.8, Math.min(0.8, h * 0.7)); side = 1 - near; if (!Number.isFinite(vol + pan)) return;
    if (L.db + 20 * Math.log10(vol) < (wild ? -54 : -50)) return;
  } else if (soft < 0.5) off = 1; // far away, without a place
  vol *= name === 'alarm' ? 1 : 0.84 + Math.random() * 0.32;
  const live = (k) => (a.on[k] = (a.on[k] || []).filter((e) => e > now)), on = live(kind), same = live('=' + name), all = live('*'), loud = L.db + 20 * Math.log10(vol);
  a.voices2 = a.voices2.filter((q) => q.end > now); const fights = a.voices2;
  if (same.length >= (L.same || 3) || (all.length >= ALL2 && kind !== 'sign') || (kind !== 'fight' && on.length >= MOST2[kind])) { if (kind === 'fight') a.heard2 += 1; return; }
  if (kind === 'fight' && fights.length >= MOST2.fight) { // the nearest and strongest few are heard; the others are the bed of the battle
    const weak = fights.reduce((p, q) => (q.loud < p.loud ? q : p)); a.heard2 += 1; if (loud < weak.loud + 2) return; weak.g.gain.cancelScheduledValues(now); weak.g.gain.setTargetAtTime(0, now, 0.018); a.voices2 = fights.filter((q) => q !== weak);
  }
  const k2 = take ?? choose(a, n); let t = a.pick(name, k2); const real = !!t; if (real && TAKES2[n] && TAKES2[n][k2]) t.gain = db(L.db - TAKES2[n][k2][0]); // as loud as it is meant to be: the desk has room above its files
  if (!t) { if (!s.make || (wild && a.countOf(name) && a.asked[name] !== 2)) return; const m = a.tape(name); t = { b: m[Math.floor(Math.random() * m.length)], gain: s.vol }; }
  if (kind === 'fight') a.heard2 += 0.5; vol /= Math.sqrt(1 + (kind === 'fight' ? Math.max(0, on.length - 2) * 0.35 : on.length * 0.4) + (kind === 'work' || wild ? live('fight').length * 0.8 : 0)); a.last[name] = now; let many = 0; if (HEAVY[name] < 0.7) { const B = a.battery ||= { n: 0, t: now }; B.n *= Math.exp(-(now - B.t) / 3.5); B.t = now; many = B.n; B.n += 1; vol /= 1 + 0.3 * Math.min(4, many); } /* a battery: the first shot in full, those that follow a step back, until it has been quiet for some seconds */ vol *= mine;
  const wide = kind === 'sign' ? 0.01 : kind === 'big' ? 0.05 : wild || kind === 'beast' ? 0.04 : 0.06, rate = () => (L.deep || 1) * (name === 'alarm' || name === 'ageup' || name === 'triumph' || name === 'built' ? 1 : 1 - wide + Math.random() * 2 * wide);
  const to = wild ? a.wild : name === 'alarm' ? a.out : kind === 'sign' ? a.front : kind === 'big' || kind === 'beast' || name === 'matchlock' || name === 'volley' ? a.great : a.crowd; let out = to;
  if (name.startsWith('thunder')) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = -3; f.frequency.value = 160 + 700 * soft * soft; f.connect(to); out = f; } // as the owner chose it
  else {
    if (c.createStereoPanner && pan) { out = c.createStereoPanner(); out.pan.value = pan; out.connect(to); }
    const cut = 17000 * Math.exp(-off * 1.7) * (1 - 0.55 * side); if (cut < 10000 && name !== 'alarm') { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = -3; f.frequency.value = Math.max(260, cut); f.connect(out); out = f; } // the air takes the bright part of what is far
  }
  const again = L.more && real ? L.more[0] + Math.floor(Math.random() * (L.more[1] - L.more[0] + 1)) : 0, tone = rate(), late = kind === 'big' ? Math.min(0.6, off * 0.3) : 0, own = c.createGain(); own.connect(out); let at = now + late, end = now;
  if (a.hall && !wild && kind !== 'sign' && !name.startsWith('thunder')) { const w = c.createGain(); w.gain.value = Math.min(0.9, (kind === 'big' ? 0.22 : 0.13) + 0.45 * off + 0.12 * side); own.connect(w); w.connect(a.hall); }
  for (let i = 0; i <= again; i++) {
    if (i) { t = a.pick(name); at += L.more[2] * (0.9 + Math.random() * 0.25); }
    const b = c.createBufferSource(), g = c.createGain(), r = i ? tone * (0.99 + Math.random() * 0.02) : tone; b.buffer = t.b; b.playbackRate.value = r; g.gain.value = t.gain * vol * (i ? 0.9 : 1); b.connect(g); g.connect(own); b.start(at); end = at + t.b.duration / r;
  }
  if (HEAVY[name] && off < 1) { const k = 1 - (1 - HEAVY[name]) * Math.min(1, vol / mine) / (1 + 0.6 * many); if (now > a.told) dip(a.crowd.gain, k, now + late, 0.10, 0.16); if (a.shaken) a.shaken(k, late); }
  if (FRONT[name]) { a.told = now + FRONT[name]; dip(a.crowd.gain, 0.32, now, FRONT[name], 0.35); dip(a.great.gain, 0.4, now, FRONT[name], 0.35, 0.42); }
  if (kind === 'fight') a.voices2.push({ end: now + Math.min(t.b.duration, 0.5), loud, g: own });
  on.push(wild ? end : now + Math.min(t.b.duration, 0.45)); same.push(kind === 'fight' ? Math.min(end, now + 0.5) : end); all.push(end); if (real) a.spare(n); if (a.heard) a.heard(name, vol, pan, real);
}

// Two or three times a second (js/around.js): feet, hooves, what is brought home, and the bed of the battle. seen: is it in view; near: how close the view is.
export class Tramp {
  constructor() { this.was = new Map(); this.t = 0; this.horses = this.men = 0; this.bed = 0; this.long = 0; }
  update(a, g, step, seen, near) {
    this.t += step; let herd = 0; const now = new Map(), run = [], walk = [], say = (name, x, y, soft, wait = 0) => (wait ? setTimeout(() => a.play(name, x, y, soft), wait * 1000) : a.play(name, x, y, soft));
    for (const e of g.ents) {
      if (e.dead || e.kind !== 'unit' || e.def.boat) continue; const own = e.owner === 0 && e.type === 'villager', cls = e.def.cls, foot = cls === 'elephant' || cls === 'cav' || cls === 'chariot' || cls === 'inf' || cls === 'archer'; if (!own && !foot) continue;
      const p = this.was.get(e.id), q = { x: e.x, y: e.y, way: p ? p.way : Math.random(), load: e.carry && e.carry.n ? e.carry.res : null }; now.set(e.id, q); if (!p) continue;
      if (own) { if (p.load && !q.load && seen(e) && g.ents.some((b) => b.kind === 'building' && b.owner === 0 && b.built && b.def.dropsite && Math.hypot(b.x - e.x, b.y - e.y) < (b.size || 3) * 0.75 + 1.4)) say({ wood: 'bringwood', stone: 'bringstone', iron: 'bringiron', gold: 'bringiron' }[p.load] || 'bringfood', e.x, e.y, 1); continue; }
      const d = Math.hypot(e.x - p.x, e.y - p.y); if (d < 0.05 || d > 6 || !seen(e)) continue;
      if (cls === 'elephant') { herd++; q.way += d / 0.75; if (q.way >= 1) { q.way %= 1; say('tread', e.x, e.y, this.worn ?? 1, Math.random() * step * 0.9); } } else if (cls === 'cav' || cls === 'chariot') run.push(e); else walk.push(e);
    }
    this.was = now; const mid = (L) => [L.reduce((s, e) => s + e.x, 0) / L.length, L.reduce((s, e) => s + e.y, 0) / L.length];
    // A long ride must not tire the ear: the first strides are heard in full, then hooves and feet sink within half a minute to a quarter and come at longer intervals; a fight or a rest of some seconds brings them back.
    const moves = run.length || walk.length > 6 || herd; this.long = moves && (a.heard2 || 0) < 4 ? Math.min(40, this.long + step) : Math.max(0, this.long - step * 4); const worn = 0.25 + 0.75 * Math.exp(-Math.max(0, this.long - 5) / 9), rest = 2.2 * (1 - worn); this.worn = worn;
    if (run.length && this.t > this.horses) { say('gallop', ...mid(run), Math.min(1, 0.4 + run.length * 0.07) * worn); if (run.length > 7 && worn > 0.7) { const e = run[Math.floor(Math.random() * run.length)]; say('gallop', e.x, e.y, 0.7, 0.7); } this.horses = this.t + 1.5 + Math.random() * 0.2 + rest; }
    if (walk.length > 6 && this.t > this.men) { say('march', ...mid(walk), Math.min(1, 0.35 + walk.length / 60) * worn); this.men = this.t + 1.7 + Math.random() * 0.2 + rest; }
    a.heard2 = (a.heard2 || 0) * Math.exp(-step / 1.6); this.bed = Math.min(1, Math.max(0, a.heard2 - 3) / 16); a.place({ battle: this.bed < 0.04 ? 0 : near * this.bed });
  }
}
