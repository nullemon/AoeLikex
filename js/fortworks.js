// The great gun of Bijapur and Ahmadnagar, and the water engine that puts out fires: how the one shoots, how both are seen and heard.
// What they rest on: docs/weapons.md. Pictures: tools/blender/fortworks.py. Open matches only.
import { freshImage } from './fresh.js';
import { TILE_W, TILE_H } from './data.js';
import { BEAM, has } from './improve.js';

const HW = TILE_W / 2, HH = TILE_H / 2, TURN = Math.PI / 4;
// near: whoever stands closer than this from its middle is under the gun and safe from it; turn: seconds for an eighth of a circle
export const GUN = { near: 3.6, turn: 1.1, far: 1.36, up: 1.83, lies: 1 };
const worth = (v) => (v.def.cls === 'gun' ? 5 : v.def.cls === 'elephant' ? 3 : v.def.cls === 'villager' ? 0.4 : 1);

// Whom it aims at: the one with most soldiers and machines round him. Buildings never, and so no temple either.
function mark(game, b) {
  const far = b.def.range + b.size / 2, all = []; let best = null, most = 0;
  game.forUnitsNear(b.x, b.y, far + b.def.splash + 1, (v) => { if (v.owner !== b.owner && v.owner >= 0 && !v.dead && !v.fled) all.push(v); });
  for (const v of all) {
    const d = Math.hypot(v.x - b.x, v.y - b.y); if (d > far || d < GUN.near) continue;
    let n = worth(v) * (v.id === b.aim ? 1.5 : 1); for (const q of all) if (q !== v && Math.hypot(q.x - v.x, q.y - v.y) < b.def.splash * 0.68) n += worth(q) * 0.5; // it does not swing to and fro
    if (n > most || (n === most && best && v.id < best.id)) { most = n; best = v; }
  }
  return best;
}
// b.dir: where it looks, as for people (1: towards the viewer); b.aim: at whom
export function serve(game, b, dt) {
  b.dir ??= GUN.lies; b.cooldown -= dt; b.lookT = (b.lookT || 0) - dt;
  if (b.lookT <= 0) { b.lookT = 0.5; const t = mark(game, b); b.aim = t ? t.id : 0; }
  const t = b.aim && game.byId.get(b.aim); if (!t || t.dead || t.fled) return;
  const want = (Math.round(Math.atan2(t.y - b.y, t.x - b.x) / TURN) + 8) % 8, off = (want - b.dir + 8) % 8;
  if (off) { b.turnT = (b.turnT ?? GUN.turn) - dt; if (b.turnT <= 0) { b.turnT = GUN.turn; b.dir = (b.dir + (off <= 4 ? 1 : 7)) % 8; } return; }
  b.turnT = GUN.turn; const d = Math.hypot(t.x - b.x, t.y - b.y);
  if (b.cooldown > 0 || d < GUN.near || d > b.def.range + b.size / 2) return;
  game.shoot(b, t, b.def); b.cooldown = b.def.cooldown;
}
// Where the ball leaves its mouth, in tiles: [x, y, how high]
export const muzzle = (b) => { const a = (b.dir ?? GUN.lies) * TURN; return [b.x + Math.cos(a) * GUN.far, b.y + Math.sin(a) * GUN.far, GUN.up]; };
// Its shot is heard over the whole land: near by from its place, far off as a dull blow from nowhere in particular.
export function roar(audio, x, y) {
  const [h, v, near] = audio.ear ? audio.ear(x, y) : [0, 0, 1], here = Math.exp(-Math.max(0, Math.hypot(h, v) - 0.75) * 1.9) * near;
  if (here > 0.3) audio.play('greatgun', x, y); else audio.play('greatgun', undefined, undefined, 0.3);
}

const rand = (a, b) => a + Math.random() * (b - a), now = () => performance.now() / 1000, still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)'), UP = 39.2;
const flares = []; let quake = -9; // muzzle flashes { x, y, z, at }; when the view was last shaken
const cloud = (bits, x, y, alpha, how, more) => { if (bits.puffs.length < 260) bits.puffs.push({ x, y, v: Math.floor(Math.random() * 2), t: 0, life: 1, alpha, how, big: true, vx: 0, vy: 0, ...more }); }; // rare enough to go beyond what js/bits.js allows itself
// Large clouds: the dust pictures of tools/blender/flames.py (dustA), for powder smoke in white and grey. They run on the time of the game.
const billows = [], sheets = {}, TONES = { white: [1.12, 1.12, 1.1], grey: [0.78, 0.77, 0.76], pale: [1.02, 0.9, 0.72] }; let clock = 0;
function billow(x, y, more) { if (billows.length < 220) billows.push({ x, y, z: 0, vx: 0, vy: 0, vz: 0, at: clock, k: Math.floor(Math.random() * 4), ...more }); }
function sheet(R, tone) {
  const e = R.sprites.man.effects && R.sprites.man.effects.dustA; if (!e) return null;
  if (!sheets.dust) { sheets.dust = { ...e }; freshImage('assets/sprites/' + e.file).then((img) => { sheets.dust.img = img; }, () => { /* without it */ }); }
  const s = sheets.dust; if (!s.img || tone === 'dust') return s;
  if (!sheets[tone]) {
    const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = s.img.width; c.height = s.img.height; x.drawImage(s.img, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height), t = TONES[tone]; for (let i = 0; i < d.data.length; i += 4) { const l = 95 + (d.data[i] * 0.4 + d.data[i + 1] * 0.45 + d.data[i + 2] * 0.15) * 0.85; for (let j = 0; j < 3; j++) d.data[i + j] = Math.min(255, l * t[j]); }
    x.putImageData(d, 0, 0); sheets[tone] = { ...s, img: c };
  }
  return sheets[tone];
}
function drift(R, game, out) {
  clock = game.time; sheet(R, 'dust');
  for (let i = billows.length - 1; i >= 0; i--) {
    const o = billows[i], t = clock - o.at; if (t < 0 || t >= o.life) { billows.splice(i, 1); continue; }
    const go = (1 - Math.exp(-2.4 * t)) / 2.4, x = o.x + o.vx * go + t * 0.12, y = o.y + o.vy * go - t * 0.12, z = Math.max(0, o.z + o.vz * go + t * 0.08), u = t / o.life; if (!game.visibleAt(x, y)) continue; // the wind takes it along
    out.push({ sx: 0, sy: (x + y) * HH + 6, paint: (ctx) => {
      const s = sheet(R, o.tone); if (!s || !s.img) return; const i = Math.min(s.n - 1, Math.floor(1 + u * (s.n - 2))), q = o.size * (0.8 + 0.7 * u) / s.pixel, m = o.k % 2 ? -1 : 1;
      ctx.save(); ctx.translate((x - y) * HW, (x + y) * HH - z * UP); ctx.scale(m, 1); ctx.globalAlpha = Math.min(1, t * 6) * Math.min(0.92, (1 - u) * 2); ctx.drawImage(s.img, (i % s.cols) * s.w, Math.floor(i / s.cols) * s.h, s.w, s.h, -s.ax * q, -s.ay * q, s.w * q, s.h * q); ctx.restore();
    } });
  }
}
// The shot: a flash, a cloud as large as the bastion that drifts and thins for three or four seconds, dust driven from its foot, and the view trembles.
export function blast(bits, b) {
  const a = (b.dir ?? GUN.lies) * TURN, cx = Math.cos(a), cy = Math.sin(a), [x, y, z] = muzzle(b);
  flares.push({ x: x + cx * 0.3, y: y + cy * 0.3, z, at: clock }); if (flares.length > 4) flares.shift();
  for (let k = 0; k < 40; k++) { // driven out at first, then it hangs and thins; what leaves the mouth last stays nearest to it
    const v = rand(0.05, 1) * 5.6, s = rand(-1, 1) * (0.4 + v * 0.26), h = rand(-0.5, 1.2);
    billow(x + cx * 0.35, y + cy * 0.35, { z: z + h * 0.3, vz: h * 1.5, vx: cx * v - cy * s, vy: cy * v + cx * s, life: rand(2.4, 4.3), size: rand(1.05, 2), tone: k % 4 ? 'white' : 'grey' });
  }
  for (let k = 0; k < 20; k++) { const q = (k + Math.random()) / 20 * Math.PI * 2, r = b.size / 2 + 0.25; billow(b.x + Math.cos(q) * r, b.y + Math.sin(q) * r, { z: 0.05, vx: Math.cos(q) * 2.2, vy: Math.sin(q) * 2.2, vz: 0.3, life: rand(1.4, 2.4), size: rand(0.8, 1.2), tone: 'pale' }); }
  for (const d of [0, 1.5, 3]) bits.shakes.push({ x: b.x + cx * d, y: b.y + cy * d, t: 0, life: 0.35 });
  const { left, right, top, bottom } = bits.view(), sx = (b.x - b.y) * HW, sy = (b.x + b.y) * HH; if (sx > left && sx < right && sy > top && sy < bottom && !(still && still.matches)) quake = now();
}
// Where the ball strikes: earth and stones fly up out of a wide hole.
export function struck(bits, p, a) {
  const x = p.tx, y = p.ty; bits.spray(['clod', 'pebble', 'clod', 'turf', 'stone'], 46, x, y, 0.1, a, 2.1, Math.PI);
  for (let k = 0; k < 14; k++) { const q = Math.random() * 6.3, v = rand(0.2, 2); billow(x, y, { z: rand(0, 0.4), vz: rand(0.2, 1.5), vx: Math.cos(q) * v, vy: Math.sin(q) * v, life: rand(0.9, 2), size: rand(0.8, 1.4), tone: k % 3 ? 'pale' : 'grey' }); }
  for (let k = 0; k < 4; k++) bits.track('crack', x + rand(-0.6, 0.6), y + rand(-0.6, 0.6), k % 2, 16);
  bits.shakes.push({ x, y, t: 0, life: 0.35 }, { x: x + 1, y: y + 1, t: 0, life: 0.3 });
}
// How far the whole view is off its place just now, in map pixels; hardly more than two, and only for a moment. Nothing for those who asked their device for less movement.
export function tremble() { const t = now() - quake; if (t > 0.45) return [0, 0]; const k = 2.4 * (1 - t / 0.45) ** 2; return [Math.sin(t * 71) * k * 0.6, Math.sin(t * 93 + 1) * k]; }
function flare(ctx, f) {
  const t = clock - f.at, x = (f.x - f.y) * HW, y = (f.x + f.y) * HH - f.z * UP, k = 1 - t / 0.35, was = ctx.globalCompositeOperation; if (k <= 0) return;
  ctx.globalCompositeOperation = 'lighter'; const g = ctx.createRadialGradient(x, y, 2, x, y, 95); g.addColorStop(0, `rgba(255,236,170,${0.95 * k})`); g.addColorStop(0.25, `rgba(255,170,60,${0.6 * k})`); g.addColorStop(1, 'rgba(255,110,20,0)'); ctx.fillStyle = g; ctx.fillRect(x - 95, y - 95, 190, 190);
  ctx.globalCompositeOperation = was;
}

// ---------------------------------------------------------------- the water engine
const pumps = new WeakMap(); // building -> { x, y, turned, at }
// A place on the ground before one of the two walls one sees, so that its jet meets that wall.
function place(game, b) {
  const map = game.map, h = b.size / 2, free = (x, y) => [[0, 0], [0.35, 0.35], [-0.35, -0.35]].every(([p, q]) => { const i = Math.floor(x + p), j = Math.floor(y + q); return map.inside(i, j) && map.terrain[j * map.size + i] < 2 && !map.occ[j * map.size + i]; });
  const hidden = (x, y) => [1, 2, 3].some((k) => { const i = Math.floor(x + k), j = Math.floor(y + k); return map.inside(i, j) && map.occ[j * map.size + i]; }); let last = null; // something before it would cover it
  for (const s of [0, -0.8, 0.8, -1.6, 1.6]) if (Math.abs(s) < h) for (const turned of [false, true]) {
    const x = turned ? b.x + h + 0.66 : b.x - 0.8 + s, y = turned ? b.y - 0.8 + s : b.y + h + 0.66; if (!free(x, y)) continue;
    const p = { x, y, turned }; if (!hidden(x, y)) return p; last ||= p;
  }
  return last;
}
// ---------------------------------------------------------------- the falling beam
const fell = new WeakMap();
// The beam before gate b, for one strip of the gate's picture (js/render.js, drawStrip): f is that picture, x0 to x1 the strip in its own pixels.
export function hangs(R, ctx, b, f, x0, x1, first, last) {
  const game = R.game; if (!game || !has(game.players[b.owner], 'beam') || game.mission) return;
  const ago = b.beamAt ? BEAM.rest - (b.beamAt - game.time) : 99, down = ago < BEAM.rest, m = R.sprites.building((!down ? 'beamup' : ago < 0.12 ? 'beammid' : 'beamdown') + (b.w > b.h ? '_x' : '_y'), b.owner); if (!m.img) return;
  if (down && first && fell.get(b) !== b.beamAt) { // seen for the first time: it strikes the ground
    fell.set(b, b.beamAt); if (ago < 1 && R.bits) { R.bits.hear('beamfall', b.x, b.y); const x = b.w > b.h; for (let k = 0; k < 9; k++) { const q = k / 8 * 1.8 - 0.9; billow(b.x + (x ? q : 0.65), b.y + (x ? 0.65 : q), { z: 0.05, vx: rand(-0.3, 0.3) + (x ? 0 : 0.8), vy: rand(-0.3, 0.3) + (x ? 0.8 : 0), vz: 0.2, life: rand(0.7, 1.3), size: rand(0.4, 0.7), tone: 'pale' }); } }
  }
  const a = first ? 0 : Math.max(0, Math.round(x0 - f.ax + m.ax)), z = last ? m.sw : Math.min(m.sw, Math.round(x1 - f.ax + m.ax)); if (z > a) R.blit(ctx, { ...m, sx: m.sx + a, sw: z - a, ax: m.ax - a }, b.sx, b.sy);
}

// Where building b burns, on the screen, from its foot: the places js/render.js puts its fires; the one that goes out next is the one aimed at.
function hearth(R, b, catches) {
  const all = R.sprites.fires(b, b.look ?? b.id) || [[0, -R.sprites.tallness(b) * 0.6, 0.8]], hurt = b.hp / b.maxHp; let n = 0;
  while (n + 1 < Math.min(5, all.length) && catches[n + 1] - hurt > 0.05) n++;
  return { n, x: all[n][0], y: all[n][1] };
}
// Less flame where the water lands. n: which fire of building b
export const doused = (b, n) => { const p = pumps.get(b); return p && p.x !== undefined && p.n === n && p.t > 0.7 ? 0.62 : 1; };
const luck = (n) => { const q = Math.sin(n * 127.1) * 43758.5453; return q - Math.floor(q); };
// The stream from the nozzle (x0, y0) in a low wide arc to the fire (x1, y1): thin and whole at first, then it frays and breaks into drops. u: how far it has come (0 to 1)
function stream(ctx, x0, y0, x1, y1, u, t) {
  const top = Math.min(y0, y1) - 15 - Math.abs(x1 - x0) * 0.06, a = Math.sqrt(y0 - top), b = Math.sqrt(y1 - top), sway = Math.sin(t * 2.3) * 1.5; // a thrown thing: even across, falling faster and faster
  const at = (s) => { const q = s * (a + b) - a; return [x0 + (x1 - x0) * s + sway * s * (1 - s), top + q * q]; };
  const line = (s0, s1, w, c, off = 0) => { const [xa, ya] = at(s0), [xb, yb] = at(s1); ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(xa + off, ya); ctx.lineTo(xb + off, yb); ctx.stroke(); };
  ctx.save(); ctx.lineCap = 'butt';
  const N = 44, whole = 0.5 + 0.05 * Math.sin(t * 9); // from here on it is no longer one piece
  for (let k = 0; k < N * u; k++) {
    const s = k / N, e = (k + 1.08) / N, thin = 1 - s * 0.55, fade = s < whole ? 1 : Math.max(0, 1 - (s - whole) / 0.38); if (!fade) break;
    line(s, e, 4.2 * thin, `rgba(74,116,140,${0.42 * fade})`, 0.7); line(s, e, 2.8 * thin, `rgba(208,234,243,${0.74 * fade})`);
  }
  for (let k = 0; k < 6; k++) { const s = (t * 1.7 + k / 6 + luck(k) * 0.08) % 1; if (s < u - 0.07 && s < 0.8) line(s, s + 0.05 + 0.04 * luck(k + 9), 1.2, `rgba(255,255,255,${0.9 * (1 - s)})`, -0.3); } // light runs along it
  for (let k = 0; k < 64; k++) { // drops, further and further apart, each drawn out the way it flies
    const c = t * 1.15 + luck(k + 20), i = Math.floor(c), q = c - i, s = 0.36 + q * 0.64, r = luck(i * 13 + k), f = (s - 0.3) * 1.45; if (s > u) continue;
    const [x, y] = at(s), [xb, yb] = at(Math.min(1, s + 0.022 + 0.02 * r)), dx = (r - 0.5) * 7 * f, dy = (luck(i * 5 + k * 3) - 0.35) * 7 * f; ctx.strokeStyle = k % 4 ? `rgba(214,236,242,${0.55 + 0.4 * r})` : 'rgba(255,255,255,0.95)'; ctx.lineWidth = 1.1 + 1.1 * luck(k + i);
    ctx.beginPath(); ctx.moveTo(x + dx, y + dy); ctx.lineTo(xb + dx, yb + dy); ctx.stroke();
  }
  if (u >= 1) for (let k = 0; k < 22; k++) { const c = t * 2.4 + luck(k + 40), i = Math.floor(c), q = c - i, e = (luck(i * 7 + k) - 0.5) * 22; ctx.fillStyle = `rgba(232,246,250,${1 - q * 0.8})`; ctx.fillRect(x1 + e * q, y1 - 22 * q * luck(i + k) + 15 * q * q, 1.9 - q * 0.6, 1.9 - q * 0.6); } // the splash
  ctx.restore();
}
// Adds the engines at work to what stands on the land (out: js/render.js, sights); one comes and goes in a puff of dust.
export function engines(R, game, list, out, catches) {
  drift(R, game, out);
  for (const f of flares) if (game.time >= f.at && game.time - f.at < 0.35) out.push({ sx: 0, sy: (f.x + f.y) * HH + 160, paint: (ctx) => flare(ctx, f) });
  for (const b of list) {
    if (b.kind !== 'building') continue;
    let p = pumps.get(b); const wet = b.wet && !b.dead && (b.owner === 0 || game.visibleAt(b.x, b.y)), dust = (q) => R.addEffect({ type: 'dust', x: q.x, y: q.y, life: 0.9, r: 13 });
    if (!wet) { if (p) { if (p.x !== undefined) dust(p); pumps.delete(b); } continue; }
    if (!p) { pumps.set(b, (p = place(game, b) || {})); if (p.x !== undefined) dust(p); p.t = 0; p.at = game.time; p.steam = 0; }
    if (p.x === undefined) continue;
    const dt = Math.max(0, Math.min(0.1, game.time - p.at)); p.at = game.time; p.t += dt;
    const sx = (p.x - p.y) * HW, sy = (p.x + p.y) * HH, f = R.sprites.building('waterengine' + (p.turned ? '_y' : ''), b.owner), h = hearth(R, b, catches); if (!f.img) continue;
    const x1 = b.sx + h.x, y1 = b.sy + h.y - 2; if (p.fx === undefined) { p.fx = x1; p.fy = y1; } const k = 1 - Math.exp(-3 * dt); p.fx += (x1 - p.fx) * k; p.fy += (y1 - p.fy) * k; p.n = Math.hypot(x1 - p.fx, y1 - p.fy) < 6 ? h.n : -1; // from one fire to the next
    out.push({ sx, sy, f }); const u = Math.min(1, (p.t - 0.3) / 0.6), t = game.time;
    if (u > 0) out.push({ sx, sy: Math.max(sy, b.sy) + 0.02, paint: (ctx) => stream(ctx, sx + (p.turned ? -31 : 31), sy - 51, p.fx, p.fy, u, t) });
    p.steam -= dt; if (u >= 1 && p.steam <= 0 && R.bits) { p.steam = 0.13; const s = b.size / 2 + 0.2, q = (p.fx - b.sx) / TILE_W; cloud(R.bits, b.x + s + q + rand(-0.12, 0.12), b.y + s - q + rand(-0.12, 0.12), 0.6, 'water', { z: (b.sy - p.fy + s * TILE_H) / UP, vz: rand(0.5, 1), life: rand(1, 1.7), big: Math.random() < 0.6 }); }
  }
}
