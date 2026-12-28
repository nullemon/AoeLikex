// What is seen of the shoals of the open match, and the word to a fishing boat. The rules: js/dock.js.
import { sheetOf } from './fx.js';
import { cmdFish } from './dock.js';

// A shoal: its own picture (effects/shoal, and shoal_low when little is left), eight in a round. Until it is there fish break the water here and there: small rings of the sheet watersplash, fewer as it empties.
export function shoal(R, ctx, e, time) {
  const full = e.amount / e.def.amount, m = (full < 0.3 && sheetOf('shoal_low')) || sheetOf('shoal');
  if (m) { const k = Math.floor(time * 5 + e.id) % m.n, q = 1 / m.pixel; ctx.drawImage(m.img, (k % m.cols) * m.w, Math.floor(k / m.cols) * m.h, m.w, m.h, Math.round(e.sx - m.ax * q), Math.round(e.sy - m.ay * q), m.w * q, m.h * q); return; }
  const s = sheetOf('watersplash'); if (!s) return; const most = 2 + Math.round(full * 5), q = 0.34 / s.pixel;
  for (let k = 0; k < most; k++) { const t = time * 0.55 + k * 0.37 + e.id * 0.19, turn = Math.floor(t), i = Math.floor((t - turn) * 22); if (i >= s.n) continue; const a = (turn * 2.4 + k * 1.7 + e.id) % 6.283, r = 12 + ((turn * 7 + k * 5) % 11) * 1.6; ctx.globalAlpha = 0.85; ctx.drawImage(s.img, (i % s.cols) * s.w, Math.floor(i / s.cols) * s.h, s.w, s.h, Math.round(e.sx + Math.cos(a) * r - s.ax * q), Math.round(e.sy + Math.sin(a) * r * 0.5 - s.ay * q), s.w * q, s.h * q); }
  ctx.globalAlpha = 1;
}
// Fishing boats are sent to a shoal, or with their catch to the yard. True when nobody else was meant; the rest hear their own order.
export function fishWord(input, units, ent) {
  const g = input.game, boats = units.filter((u) => u.def.fishes); if (!ent || !boats.length || boats.length < units.length) return false;
  if (ent.def.wet) { cmdFish(g, boats, ent); return true; }
  if (ent.owner === 0 && ent.def.wharf && ent.built) { for (const u of boats) { u.order = { t: 'fish', id: u.order && u.order.t === 'fish' ? u.order.id : 0, x: u.x, y: u.y, home: 1 }; u.path = null; } return true; }
  return false;
}
