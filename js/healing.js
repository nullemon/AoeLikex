// The Vaidya, the physician who walks with the army (docs/buildings/arogya.md). He carries no weapon. Left alone, on the march or beside whom he guards, he looks for the wounded around him, goes to them and makes them well.
//   step(game, u, dt)      what he does by himself; true when he has found somebody
//   tend(game, u, o, dt)   the order { t: 'tend', id, resume, from }
//   cmdTend(game, list, whom)   the player sends him to one of the wounded
//   away(game, u, src)     somebody strikes him: he steps back
//   lead(ai, healers, army, town)   the computer's: they stay behind its army
import { knows } from './vidya.js';

const LEASH = 10, NEAR = 0.55; // so far he goes from his way for the wounded; so close he stands to them, beyond both their bodies
export const heals = (d) => d.heals > 0;
const wounded = (g, u, v, part = 0.97) => v !== u && !v.dead && !v.fled && !v.housed && !v.swim && !v.climb && v.owner === u.owner && v.kind === 'unit' && !v.def.boat && !v.def.machine && v.def.cls !== 'gun' && v.hp < v.maxHp * part;
const rate = (g, u) => u.def.heals * (knows(g.players[u.owner], 'herbs') ? 1.5 : 1);

export function step(g, u, dt) {
  if (g.mission || (u.lookT = (u.lookT || 0) - dt) > 0) return false; u.lookT = 0.5;
  let best = null, low = 2; g.forUnitsNear(u.x, u.y, u.def.los, (v) => {
    if (!wounded(g, u, v, 0.92)) return; const d = Math.hypot(v.x - u.x, v.y - u.y); if (d > u.def.los) return;
    const k = v.hp / v.maxHp + d * 0.03 + (g.time - (v.tended ?? -9) < 1 ? 0.3 : 0); if (k < low) { low = k; best = v; }
  });
  if (!best || (u.firm && Math.hypot(best.x - u.x, best.y - u.y) > 2)) return false;
  u.order = { t: 'tend', id: best.id, resume: u.order || undefined, from: { x: u.x, y: u.y } }; u.path = null; return true;
}
export function tend(g, u, o, dt) {
  const v = g.byId.get(o.id), done = () => { u.order = o.resume || (o.from && !o.told && Math.hypot(u.x - o.from.x, u.y - o.from.y) > 1.5 ? { t: 'move', x: o.from.x, y: o.from.y, auto: true } : null); u.path = null; u.lookT = 0; };
  if (!v || !wounded(g, u, v, 1) || (o.from && !o.told && Math.hypot(v.x - o.from.x, v.y - o.from.y) > LEASH + u.def.los)) { done(); return; }
  const d = Math.hypot(v.x - u.x, v.y - u.y) - v.def.radius - u.def.radius;
  if (d > NEAR + (u.path ? 0 : 0.5)) { const far = u.path && Math.hypot(u.goal.x - v.x, u.goal.y - v.y) > 1.2; g.walk(u, dt, { x: v.x, y: v.y }, far); if (u.short && !u.path?.length) done(); return; }
  u.path = null; g.face(u, v.x - u.x, v.y - u.y); g.setAnim(u, 'guard'); v.hp = Math.min(v.maxHp, v.hp + rate(g, u) * dt); v.tended = g.time;
}
export function cmdTend(g, list, whom) {
  const men = list.filter((u) => heals(u.def) && u !== whom); if (!men.length || g.mission || whom.kind !== 'unit' || !wounded(g, men[0], whom, 1)) return false;
  for (const u of men) { u.order = { t: 'tend', id: whom.id, told: 1 }; u.path = null; } return true;
}
export function away(g, u, src) {
  if (!src || (u.order && u.order.away) || g.time < (u.awayT || 0)) return; u.awayT = g.time + 4;
  const a = Math.atan2(u.y - src.y, u.x - src.x); for (const b of [0, 0.7, -0.7, 1.4, -1.4]) { const x = u.x + Math.cos(a + b) * 6, y = u.y + Math.sin(a + b) * 6; if (g.map.passableAt(x, y, u.owner)) { u.order = { t: 'move', x, y, then: u.order && u.order.t !== 'move' && u.order.t !== 'tend' ? u.order : undefined, away: 1 }; u.path = null; return; } }
}
// They walk behind those who are under way, and stand in the town when nobody is.
export function lead(ai, healers, army, town) {
  const g = ai.g, out = army.filter((u) => ai.attackers.has(u.id)), all = out.length > 2 ? out : null;
  const x = all ? all.reduce((a, u) => a + u.x, 0) / all.length : town.x + 4, y = all ? all.reduce((a, u) => a + u.y, 0) / all.length : town.y + 4;
  const hurt = all ? [] : army.filter((v) => wounded(g, healers[0], v, 0.8) && Math.hypot(v.x - town.x, v.y - town.y) < 40 && g.time - (v.lastHit ?? -99) > 5 && g.time - (v.tended ?? -99) > 2);
  for (const u of healers) if (hurt.length && (!u.order || u.order.t === 'amove')) cmdTend(g, [u], hurt.shift()); // at home they go through the camp
  else if (!u.order || (u.order.t === 'amove' && Math.hypot(u.order.x - x, u.order.y - y) > 7)) if (Math.hypot(u.x - x, u.y - y) > (all ? 5 : 9)) g.cmdMove([u], x, y, true);
}
// How many of them an army of this size wants.
export const wants = (n) => (n < 8 ? 0 : Math.min(4, 1 + Math.floor(n / 14)));
