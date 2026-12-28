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

// Only the leader of a side has a flag over him; the others keep their light and their name. Who leads: the highest rank there is on that side now.
// Several of the same rank all lead, but where they stand close together only the first of them (rank, strength, age) shows it.
const RANK = { shivaji: 4, shivajirides: 4, pratap: 4, sanga: 4, sangascars: 4, hammira: 4, prithviraj: 4, samudragupta: 4, chandragupta: 4, chandraguptaking: 4, seleucus: 4, bhaddasala: 2, krishnadevaraya: 4, mahmudbahmani: 4, yusufadil: 3, rautaraya: 3, krishnadevarayafoot: 4, virabhadra: 3, ismailadil: 4, figueiredo: 2, pulakeshin: 4, naiki: 4, bajirao: 4, durgavati: 4, chandbibi: 4, porus: 4, ashoka: 4, alexander: 4, kalingaking: 4,
  muizz: 4, harsha: 4, mangalesha: 4, nizam: 4, bazbahadur: 4, alauddin: 4, ibrahimlodi: 4, mahmudkhalji: 4, babur: 4, achyuta: 3, nagasena: 3, ganapati: 3, chhatrasal: 3, murad: 3, ulughkhan: 3, nagarjuna: 2, alha: 2, bangash: 2, birnarayan: 2, khanofkara: 2,
  amarsingh: 2, mansingh: 2, surjanhada: 2, jaimal: 2, tanaji: 2, rustamzaman: 2, kartalabkhan: 2, virama: 2, nusratkhan: 2, humayun: 2, rahim: 2 }, CLOSE = 3, APART = 3.6; // tiles; two numbers, so that a flag does not flicker
const led = new WeakMap(); // game -> { at, show }
export function leads(game, e) {
  let L = led.get(game);
  if (!L || L.at !== game.time) {
    const old = L ? L.show : new Set(), show = new Set(), rank = (u) => RANK[u.type] || 1, top = {}, all = game.ents.filter((u) => u.kind === 'unit' && u.def.hero && !u.dead && !u.housed);
    for (const u of all) top[u.owner] = Math.max(top[u.owner] || 0, rank(u));
    const kept = [];
    for (const u of all.filter((q) => rank(q) === top[q.owner]).sort((a, b) => b.maxHp - a.maxHp || a.id - b.id))
      if (!kept.some((q) => q.owner === u.owner && Math.hypot(q.x - u.x, q.y - u.y) < (old.has(u.id) || !L ? CLOSE : APART))) { kept.push(u); show.add(u.id); }
    led.set(game, L = { at: game.time, show });
  }
  return L.show.has(e.id);
}

// Over a king, a prince or a commander, behind his back: the staff goes down behind him or his beast. Returns false when there is no picture yet.
export function atHero(R, ctx, game, e, t, tall) {
  const key = flagOf(game, e.owner), f = key && cloth(key, t + e.id * 0.37), p = f && pole('staff');
  if (!p) return false;
  const top = e.sy - tall - 24, x = e.sx - 7, long = Math.min(p.sh, Math.round((tall * 0.62 + 24) * PIXEL)); // the staff ends behind his back, not on the ground
  R.blit(ctx, { ...p, sh: long, ay: 0 }, x, top + 12); R.blit(ctx, f, x, top);
  return true;
}
