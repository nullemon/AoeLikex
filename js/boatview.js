// How boats look: the wake behind them, a boat that goes down, its men in the water, and the ring round a chosen one. js/render.js asks for it; how boats behave is in js/boats.js.
import { UNITS } from './data.js';
import { toScreen } from './render.js';
import { off, swam } from './boats.js';
import { sheetOf } from './fx.js';

const SINK = 2.4, REST = 0.8, PACE = 0.75, DRIFT = 44; // seconds until a boat is under water, and until its last ripples are gone; tiles a second of a swimmer; seconds for which its planks drift
const last = new WeakMap(); // where each boat was in the picture before, how fast it went and how much water it has left behind

// Under everything that floats: two arms from the bow and the churned strip astern. It comes and goes with the speed.
export function wakes(R, ctx, game, list, dt) {
  const small = sheetOf('boatwake'), large = sheetOf('boatwake_big') || small; drops(R, ctx, game);
  for (const e of list) {
    if (e.kind !== 'unit' || !(e.def.boat || e.swim)) continue;
    let q = last.get(e); if (!q) last.set(e, (q = { x: e.x, y: e.y, t: game.time, v: 0, way: 0 }));
    const gone = game.time - q.t, went = Math.hypot(e.x - q.x, e.y - q.y);
    if (gone > 0.08) { q.v += ((went > 2 ? 0 : went / gone) - q.v) * Math.min(1, gone * 2.2); q.way += went; q.x = e.x; q.y = e.y; q.t = game.time; }
    const s = e.def.long > 5.2 ? large : small; if (!s || !e.def.boat || q.v < 0.25) continue;
    const f = s.frames[e.dir * s.per + (Math.floor((q.way / 3.2) * s.per) % s.per)], p = s.pixel;
    ctx.globalAlpha = Math.min(1, (q.v - 0.2) / 1.2); R.blit(ctx, { img: s.img, pixel: p, sx: f[0], sy: f[1], sw: f[2], sh: f[3], ax: f[4], ay: f[5] }, e.sx, e.sy); ctx.globalAlpha = 1;
  }
}

// The boat itself. With men on board it shows them (the sheet <type>_laden, where there is one). Coming round to another direction it never jumps: where the pictures between the
// eight directions exist (<type>_h, for the boats most used) the one between is shown for a moment; where not, the new picture comes up through the old one.
const TURN = 0.26, between = (a, b) => ((b - a + 8) % 8 === 1 ? a : (a - b + 8) % 8 === 1 ? b : -1);
export function hull(R, ctx, game, e) { // rocking after a shot: js/moments.js
  const w = R.more.lean(e); if (!w) return afloat(R, ctx, game, e);
  ctx.save(); ctx.translate(e.sx + w.x, e.sy + w.y); ctx.transform(1, w.pitch, w.roll, 1, 0, 0); ctx.translate(-e.sx, -e.sy); const f = afloat(R, ctx, game, e); ctx.restore(); return f;
}
function afloat(R, ctx, game, e) {
  const S = R.sprites, U = S.man.units, plain = e.anim === 'walk' || e.anim === 'idle', ready = e.hp < e.maxHp * 0.7 && U[e.type + '_lost'] && S.there(e.type + '_lost') /* have it ready */, own = U[e.type + '_laden'] || U[e.type + '_hurt'] || !e.def.art ? e.type : e.def.art, more = (k) => plain && U[own + k] && S.there(own + k) && own + k;
  const hurt = e.hp < e.maxHp / 2 && more('_hurt'), laden = !hurt && ((e.guests && e.guests.length) || (e.carry && e.carry.n >= e.def.holds / 2)) && more('_laden'), kin = own, face = hurt || laden || e.type; // under half its health: torn sail, broken boards (<type>_hurt, where there is one)
  let q = last.get(e); if (!q) last.set(e, (q = { x: e.x, y: e.y, t: game.time, v: 0, way: 0 })); if (q.dir === undefined) q.dir = e.dir;
  if (q.dir !== e.dir) { q.from = q.dir; q.dir = e.dir; q.at = game.time; }
  const pic = (type, dir) => S.unitFrame(type, e.owner, dir, e.anim, e.animT, game.speedOf(e), e, game.time), since = q.from === undefined ? 9 : game.time - q.at, f = pic(face, e.dir);
  if (since >= 0 && since < TURN && plain) {
    const k = between(q.from, e.dir), mid = !laden && !hurt && k >= 0 && U[kin + '_h'] && S.there(kin + '_h') && pic(kin + '_h', k);
    if (mid) { R.blit(ctx, mid, e.sx, e.sy); return f; }
    const old = pic(face, q.from), p = since / TURN; if (old) { R.blit(ctx, old, e.sx, e.sy); ctx.globalAlpha = p * p * (3 - 2 * p); R.blit(ctx, f, e.sx, e.sy); ctx.globalAlpha = 1; return f; }
  }
  R.blit(ctx, f, e.sx, e.sy); return f;
}

const WADE = 0.9; // the last seconds of a swimmer: he finds ground and wades out
const man = (R, ctx, owner, dir, t, id, sx, sy, left = 9) => { const m = R.sprites.man.units.swimmer, wade = left < WADE && m && m.anims.land, f = m && R.sprites.unitFrame('swimmer', owner, dir, wade ? 'land' : 'walk', wade ? 1 - left / WADE : t, PACE, { id }); if (f) R.blit(ctx, f, sx, sy); };
// A soldier who swims ashore from a boat that was lost.
export const swimmer = (R, ctx, e, time) => man(R, ctx, e.owner, e.dir, time, e.id, e.sx, e.sy, Math.hypot(e.swim.x - e.x, e.swim.y - e.y) / PACE);

// What is left of a boat: it goes down, and its crew swim to the bank.
export function goingDown(R, ctx, game, c) {
  const [sx, sy] = toScreen(c.x, c.y), junk = sheetOf('flotsam');
  const broken = R.more.lost(ctx, c, sx, sy), from = broken ? 2.9 : SINK - 0.6;
  if (junk && c.t > from && c.t < DRIFT) for (let n = 0, m = UNITS[c.type].long > 5 ? 3 : 2, a = (c.dir * Math.PI) / 4; n < m; n++) { const k = (c.id + n) % junk.n, q = 1 / junk.pixel, go = (n - (m - 1) / 2) * (1.1 + 0.6 * (1 - Math.exp(-c.t / 14))), ox = (Math.cos(a) - Math.sin(a)) * go * 32 + c.t * 0.35, oy = (Math.cos(a) + Math.sin(a)) * go * 16 + (n % 2 ? 5 : -2); ctx.globalAlpha = Math.min(1, (c.t - from) / 1.2, (DRIFT - c.t) / 6); ctx.drawImage(junk.img, (k % junk.cols) * junk.w, Math.floor(k / junk.cols) * junk.h, junk.w, junk.h, Math.round((sx + ox - junk.ax * q) * 2) / 2, Math.round((sy + oy - junk.ay * q + Math.sin(c.t * 1.3 + c.id + n * 2) * 1.2) * 2) / 2, junk.w * q, junk.h * q); ctx.globalAlpha = 1; } // what is left drifts for a while: planks, a mat, shields; nobody
  if (!broken && c.t < SINK + REST) { const f = R.sprites.unitFrame(c.type, c.owner, c.dir, 'die', (Math.min(c.t, SINK) / SINK) * 0.499, undefined, c); ctx.globalAlpha = c.t < SINK ? 1 : 1 - (c.t - SINK) / REST; R.blit(ctx, f, sx, sy); ctx.globalAlpha = 1; }
  if (c.t < SINK + 1.5 && Math.random() < 0.35) { const l = UNITS[c.type].long * 0.8, r = Math.random() - 0.5, a = (c.dir * Math.PI) / 4; R.bits.puff(c.x + Math.cos(a) * l * r, c.y + Math.sin(a) * l * r, 0.6 + Math.random() * 0.4, 'water'); }
  for (let k = 0; c.swim && k < c.swim.length; k++) { const p = swam(c, k, c.t); if (!p || !game.visibleAt(p.x, p.y)) continue; const [x, y] = toScreen(p.x, p.y); man(R, ctx, c.owner, p.dir, c.t, k, x, y, p.left); }
}
export const downFor = 45; // seconds after which nobody is in the water any more

// A long ring round the hull, in steps of whole pixels like the others.
export function hoop(R, ctx, e, color, alpha = 1) {
  const a = (e.dir * Math.PI) / 4, c = Math.cos(a), s = Math.sin(a), l = e.def.long / 2 + 0.25, b = e.def.beam / 2 + 0.3, n = 72;
  ctx.globalAlpha = alpha;
  for (const [tone, dy, w] of [['rgba(12,16,14,0.55)', 1, 2], [color, 0, 1.5]]) {
    ctx.strokeStyle = tone; ctx.lineWidth = w; ctx.beginPath();
    for (let k = 0; k <= n; k++) { const t = (k / n) * 2 * Math.PI, u = Math.cos(t) * l, v = Math.sin(t) * b, x = u * c - v * s, y = u * s + v * c, [ox, oy] = toScreen(x, y), px = Math.round((e.sx + ox) * 2) / 2, py = Math.round((e.sy + oy) * 2) / 2 + dy; if (k) ctx.lineTo(px, py); else ctx.moveTo(px, py); }
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
}
// Is the point x, y (tiles) on the boat? For choosing with the mouse: the hull, or the men and sails above it.
export const touches = (e, x, y, room) => off(e, x, y) < room || off(e, x + 0.45, y + 0.45) < room;

// A ball that strikes the water beside a hull: a column of water, once (effects/watersplash). js/bits.js asks for it.
const falls = [];
export function splash(x, y, time) { if (falls.length < 40) falls.push({ x, y, t: time }); }
function drops(R, ctx, game) {
  const s = sheetOf('watersplash'); if (!s) { falls.length = 0; return; }
  for (let k = falls.length - 1; k >= 0; k--) { const d = falls[k], i = Math.floor((game.time - d.t) * 12); if (i < 0 || i >= s.n) { falls.splice(k, 1); continue; } if (!game.visibleAt(d.x, d.y)) continue; const [x, y] = toScreen(d.x, d.y), q = 1 / s.pixel; ctx.drawImage(s.img, (i % s.cols) * s.w, Math.floor(i / s.cols) * s.h, s.w, s.h, Math.round(x - s.ax * q), Math.round(y - s.ay * q), s.w * q, s.h * q); }
}
