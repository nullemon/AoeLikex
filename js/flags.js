// The flags of the royal houses: at the mast of the Royal Hall, and over kings and princes in battle. They come on top of the side's colour, never in its place.
// Pictures: tools/blender/flags.py. What is known of each flag, and what is our own design: docs/flags.md.
// Whatever is missing is simply not drawn. Nothing here changes the game.
import { stamped } from './fresh.js';
import { royalTent } from './sprites.js';
import { PLAYERS, TILE_W } from './data.js';

const BASE = 'assets/flags/', PIXEL = 2, PACE = 8; // sprite pixels per map pixel; pictures a second
let list = null; // key -> { name, mark, age, frames, foot, big }
const sheets = {}, keys = {};

const ready = typeof fetch === 'function' && typeof Image !== 'undefined'
  ? fetch(stamped(BASE + 'flags.json')).then((r) => (r.ok ? r.json() : {})).catch(() => ({})).then((all) => { list = all; for (const k in all) if (all[k].name) keys[plain(all[k].name)] = k; return all; })
  : Promise.resolve({});
function plain(name) { return String(name).toLowerCase().replace(/[^a-z]/g, '').replace(/s$/, ''); } // "Pauravas" is "Paurava"

function sheet(file) {
  let i = sheets[file];
  if (!i) { i = sheets[file] = new Image(); i.src = stamped(BASE + file + '.webp'); }
  return i.complete && i.naturalWidth ? i : null;
}

// Whose flag does this side fly? A battle names them in "flags"; without that, the name of the side decides.
export function flagOf(game, owner) {
  if (!list || owner < 0) return null;
  const m = game.mission, key = m && m.flags && m.flags[owner];
  if (key) return list[key] ? key : null;
  if (game.rules && game.rules.flags) return list[game.rules.flags[owner]] ? game.rules.flags[owner] : null; // Single Player
  return keys[plain(m ? (m.names || [])[owner] : (PLAYERS[owner] || {}).name)] || null;
}

// For story screens and lists: { name, mark: 'known' | 'coins' | 'ours', src, crop: [x, y, w, h] } or null. The large picture is one still.
export const portrait = (key) => ready.then((all) => (all[key] && all[key].big ? { name: all[key].name, mark: all[key].mark, src: stamped(BASE + key + '_big.webp'), crop: all[key].big.slice(0, 4) } : null));

const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)');
function cloth(key, t) {
  const m = list[key], img = m && m.frames && sheet(key);
  if (!img) return null;
  const f = m.frames[still && still.matches ? 0 : Math.floor(t * PACE) % m.frames.length];
  return { img, sx: f[0], sy: f[1], sw: f[2], sh: f[3], ax: f[4], ay: f[5], pixel: PIXEL };
}
function pole(name) {
  const m = list[name], img = m && sheet(name), f = m && m.frames[0];
  return img && { img, sx: 0, sy: 0, sw: f[2], sh: f[3], ax: f[4], ay: f[5], pixel: PIXEL, top: m.top / PIXEL };
}

// The mast stands at the right hand corner of the hall's plot. size: tiles along one side of the plot.
export function atHall(R, ctx, game, e, t) {
  const tent = royalTent(e), key = flagOf(game, e.owner), f = key && cloth(key, t + e.id), p = f && pole(tent ? 'staff' : 'pole');
  if (!p) return;
  const x = e.plan ? e.sx + 2 * TILE_W - 8 : e.sx + e.size * TILE_W / 2 - 8, y = e.plan ? e.sy + TILE_W / 2 + 2 : e.sy + 2; // with a court: at the back corner of the right wing
  if (tent) { ctx.strokeStyle = 'rgba(52,38,22,0.8)'; ctx.lineWidth = 0.8; ctx.beginPath(); for (const [dx, dy] of [[-24, 6], [22, -5]]) { ctx.moveTo(x, y - p.top * 0.8); ctx.lineTo(x + dx, y + dy); } ctx.stroke(); }
  R.blit(ctx, p, x, y); R.blit(ctx, f, x, y - p.top);
}

// On a gate of the dark hill forts (style 5): a short staff on the bastion at the far end. It comes down when the gate is badly broken.
const SHORT = 88; // sprite pixels of the staff that are used
export function atGate(R, ctx, game, e, t) {
  const key = e.style === 5 && e.hp > e.maxHp / 3 && flagOf(game, e.owner), f = key && cloth(key, t + e.id), p = f && pole('staff');
  if (!p) return;
  const x = e.sx + (e.w > e.h ? -45 : 45), y = e.sy - 124; // the top of the bastion (tools/blender/basalt_gate.py: TW)
  R.blit(ctx, { ...p, sh: SHORT, ay: SHORT - 1 }, x, y); R.blit(ctx, f, x, y - (SHORT - 3) / PIXEL);
}
