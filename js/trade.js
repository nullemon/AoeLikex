// CARAVANS AND REST HOUSES, in open matches only (docs/buildings/caravan.md, docs/buildings/sarai.md).
// A caravan goes from its market to a rest house or another market and home again, and brings gold: the longer the way, the more. No one ever strikes it. When enemy soldiers reach it, they take the goods, the oxen are unhitched and run off unhurt, and the driver walks home.
// A rest house (sarai) stands in the middle of the land from the first moment and belongs to nobody, and nobody can harm it. The side that alone keeps soldiers beside it gets a little gold.
//   inns(game)               sets the rest houses down
//   step(game, dt)           both, once in every step of the match
//   carts(game, u, o, dt)    the order { t: 'trade', from, to, home, load }
//   rob(game, u, o, dt)      the order { t: 'rob', id, x, y, resume, auto }
//   route(game, list, b)     the player sends caravans to a rest house or a market; what stands in the way, in words, or null
import { UNITS, BUILDINGS } from './data.js';

export const LEAST = 12, HOLD = { near: 6.5, gold: 5, every: 10 }; // so many steps apart at least; the ground round a rest house that counts, and what it brings: 30 gold a minute
export const isMart = (g, owner, b) => b && !b.dead && b.kind === 'building' && b.built && (b.def.inn || (b.def.trades && !g.foe(owner, b.owner)));
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), own = (g, u, id) => { const b = g.byId.get(id); return b && !b.dead && b.def.trades && b.owner === u.owner ? b : null; };
export const worth = (a, b) => { const d = far(a, b); return Math.round(d * 0.5 * (1 + d / 150)); }; // gold for one whole journey
const fighter = (v) => v.def.atk > 0 && v.def.cls !== 'villager' && !v.def.walls && !v.def.boat;

export function inns(g) {
  if (g.mission || g.map.land.own || BUILDINGS.sarai.unseen) return; const M = g.map, S = M.starts, [a, b] = S.length > 2 ? [S[0], S[2] || S[1]] : S, c = { x: S.reduce((n, s) => n + s.x, 0) / S.length, y: S.reduce((n, s) => n + s.y, 0) / S.length };
  const L = far(a, b) || 1, ux = (b.x - a.x) / L, uy = (b.y - a.y) / L, side = Math.min(L * 0.3, 20);
  for (const w of [1, -1]) { // one on each side of the middle, each a little nearer to another kingdom, and as far from it as the other from the first
    const x = c.x - uy * side * w - ux * 5 * w, y = c.y + ux * side * w - uy * 5 * w; let best = null, low = 1e9;
    for (let j = -11; j <= 11; j++) for (let i = -11; i <= 11; i++) {
      const tx = Math.round(x) + i, ty = Math.round(y) + j, d = Math.hypot(i, j); if (d >= low || d > 11 || !M.areaFree(tx - 2, ty - 2, 7)) continue;
      if (Math.min(...S.map((s) => Math.hypot(s.x - tx, s.y - ty))) < 17) continue; low = d; best = [tx, ty];
    }
    if (best) g.addBuilding('sarai', -1, best[0], best[1], true);
  }
}
// Where a new caravan goes by itself: the way that brings most for the time, among the places its people have seen.
function best(g, owner, m) {
  let to = null, top = 0; for (const b of g.active) if (b !== m && isMart(g, owner, b) && (owner || b.owner === 0 || b.seen)) { const d = far(m, b); if (d < LEAST) continue; const n = worth(m, b) / (d + 6) - (d > 75 ? 1 : 0); if (n > top) { top = n; to = b; } } return to;
}
export function begin(g, u, m) { const to = (m.route && isMart(g, u.owner, g.byId.get(m.route)) && g.byId.get(m.route)) || best(g, u.owner, m); if (to) { u.order = { t: 'trade', from: m.id, to: to.id, home: 0, load: 0 }; u.path = null; } else if (!u.owner) g.events.push({ type: 'say', text: 'Your caravan waits: it knows no other market and no rest house far enough away. Look for one in the middle of the land.', bad: false }); return !!to; }
const homeOf = (g, u, b) => g.active.filter((m) => m.def.trades && m.kind === 'building' && m.owner === u.owner && m.built && !m.dead && (!b || (m !== b && far(m, b) >= LEAST))).sort((p, q) => far(p, u) - far(q, u))[0];
export function route(g, list, b) {
  if (!isMart(g, 0, b)) return 'A caravan goes to a market or a rest house';
  const m = homeOf(g, list[0], b); if (!m) return g.hasMarket(list[0].owner) ? 'That is too near your market. A caravan earns only on a longer way' : 'A caravan needs a market of your own';
  for (const u of list) { const o = u.order, load = o && o.t === 'trade' ? o.load : 0, from = homeOf(g, u, b); u.order = { t: 'trade', from: from.id, to: b.id, home: load ? 1 : 0, load }; u.path = null; } return null;
}
export function carts(g, u, o, dt) {
  let m = own(g, u, o.from), b = g.byId.get(o.to); if (!m) { m = homeOf(g, u); if (!m) { u.order = null; u.path = null; return; } o.from = m.id; u.path = null; }
  if (!isMart(g, u.owner, b)) { if (o.load) o.home = 1; else { b = best(g, u.owner, m); if (!b) { u.order = null; u.path = null; return; } o.to = b.id; u.path = null; } }
  if (o.wait > 0) { o.wait -= dt; g.setAnim(u, 'idle'); return; } // loading and unloading
  const goal = o.home ? m : b;
  if (g.dist(u, goal) > 0.9) { const end = g.walk(u, dt, g.rect(goal)); if (!(end && g.dist(u, goal) < 1.8)) return; }
  u.path = null; o.wait = 2;
  if (o.home) { const p = g.players[u.owner]; if (o.load) { p.res.iron += o.load; if (p.got) p.got.iron += o.load; if (!u.owner) g.events.push({ type: 'caravan', x: u.x, y: u.y, n: o.load }); u.brought = (u.brought || 0) + o.load; } o.load = 0; o.home = 0; } else { o.load = worth(m, goal); o.home = 1; }
}
// The goods are gone, the oxen run off, and the driver is a villager again.
function strip(g, u, by) {
  const o = u.order || {}, n = 15 + (o.load || 0), p = g.players[by.owner], [x, y] = [u.x, u.y]; p.res.iron += n; if (p.got) p.got.iron += n;
  u.dead = true; g.players[u.owner].pop -= u.def.pop; g.events.push({ type: 'unhitch', x, y, dir: u.dir });
  const v = g.addUnit('villager', u.owner, x, y), m = homeOf(g, u); if (m) g.cmdMove([v], m.x + 2.5, m.y + 2.5, false);
  if (u.owner === 0) g.events.push({ type: 'say', text: 'Enemy soldiers have taken the goods of a caravan. The oxen ran off unhurt, and the driver is walking home. Send guards along the road.', bad: true }, { type: 'land', x, y });
  else if (by.owner === 0) g.events.push({ type: 'say', text: `Your men have taken the goods of a caravan: ${n} gold. The oxen ran off unhurt.`, bad: false });
}
export function rob(g, u, o, dt) {
  const v = g.byId.get(o.id), end = () => { u.order = o.resume || null; u.path = null; };
  if (!v || v.dead || v.type !== 'caravan' || (o.auto && Math.hypot(u.x - o.x, u.y - o.y) > 12)) { end(); return; }
  if ((o.look = (o.look || 0) - dt) <= 0) { o.look = 0.6; u.path = null; } g.walk(u, dt, { x: v.x, y: v.y });
}
export function step(g, dt) {
  if (g.mission || (g.tradeT = (g.tradeT || 0) - dt) > 0) return; g.tradeT = 0.4;
  for (const u of g.active) {
    if (u.dead) continue;
    if (u.type === 'caravan' && u.kind === 'unit') {
      let by = null, n = 0; const idle = [];
      g.forUnitsNear(u.x, u.y, 6, (v) => { if (by || v.dead || v.fled || v.housed || !g.foe(v.owner, u.owner) || v.owner < 0 || !fighter(v)) return; const d = Math.hypot(v.x - u.x, v.y - u.y); if (d < 1.7) by = v; else if (d < 6) { if (v.order && v.order.t === 'rob') n++; else if ((!v.order || v.order.t === 'amove') && !v.firm) idle.push(v); } });
      if (by) strip(g, u, by); else for (const v of idle.slice(0, Math.max(0, 2 - n))) { v.order = { t: 'rob', id: u.id, x: v.x, y: v.y, resume: v.order || undefined, auto: 1 }; v.path = null; }
    } else if (u.def.inn) {
      const near = new Set(); g.forUnitsNear(u.x, u.y, HOLD.near + 1, (v) => { if (!v.dead && !v.fled && !v.housed && v.owner >= 0 && fighter(v) && Math.hypot(v.x - u.x, v.y - u.y) <= HOLD.near) near.add(v.owner); });
      const all = [...near], one = all.length && all.every((o) => !g.foe(o, all[0])) ? (all.includes(u.keeper) ? u.keeper : all[0]) : -1;
      if (one !== (u.keeper ?? -1)) { const was = u.keeper ?? -1; u.keeper = one; u.kept = u.since = 0; if (was === 0 && u.ours) { u.ours = false; g.events.push({ type: 'say', text: one > 0 ? `Soldiers of ${g.players[one].realm} hold the rest house now.` : 'You no longer hold the rest house.', bad: true, x: u.x, y: u.y }); } }
      if (one === 0 && !u.ours && (u.since = (u.since || 0) + 0.4) > 5 && !(g.time < (u.said || 0))) { u.said = g.time + 60; u.ours = true; g.events.push({ type: 'say', text: `Your men hold the rest house. It brings ${HOLD.gold * 60 / HOLD.every} gold a minute as long as they alone stand beside it.`, bad: false }); } // who only walks past hears nothing of it
      if (one >= 0 && (u.kept = (u.kept || 0) + 0.4) >= HOLD.every) { u.kept -= HOLD.every; const p = g.players[one]; p.res.iron += HOLD.gold; if (p.got) p.got.iron += HOLD.gold; }
    }
  }
}

// ---- the computer
// Caravans once the town stands, more of them when the gold rocks near it are empty; and a few soldiers at the nearest rest house, never those it needs at home.
const MANY = { easy: [1, 2], standard: [2, 4], hard: [3, 6] }, POST = { easy: 0, standard: 2, hard: 4 }, FROM = { easy: 1500, standard: 900, hard: 600 };
export function merchants(ai, blds, units, keep, p, busy) {
  const g = ai.g, m = blds.find((b) => b.def.trades && b.built), lvl = MANY[g.difficulty] ? g.difficulty : 'standard'; if (!m || busy || g.time < FROM[lvl] || !g.trains(m).includes('caravan') || m.queue.length) return;
  const have = units.filter((u) => u.type === 'caravan').length, cost = UNITS.caravan.cost; if (have >= MANY[lvl][ai.gone('iron') ? 1 : 0] || g.time < (ai.robbed || 0) || !best(g, ai.owner, m)) return;
  if (have < (ai.carts || 0)) ai.robbed = g.time + 120; ai.carts = have; if (g.time < (ai.robbed || 0)) return; // it has lost one: the road is not safe
  if (Object.entries(cost).every(([r, c]) => p.res[r] - (keep[r] || 0) >= c + 60) && !g.cmdTrain(m, 'caravan')) ai.carts = have + 1;
}
export function pickets(ai, army, busy) {
  const g = ai.g, lvl = MANY[g.difficulty] ? g.difficulty : 'standard', n = POST[lvl], s = g.map.starts[ai.owner]; ai.posts = new Set([...(ai.posts || [])].filter((id) => g.byId.has(id)));
  if (!n || ai.final || busy) { ai.posts.clear(); return; }
  const inn = g.active.filter((b) => b.def.inn).sort((a, b) => far(a, s) - far(b, s))[0]; if (!inn) return;
  if (ai.posts.size < (ai.sentOut || 0) * 0.6) { ai.sentOut = 0; ai.postT = g.time + 300; for (const id of ai.posts) { const u = g.byId.get(id); if (u) g.cmdMove([u], s.x, s.y, true); } ai.posts.clear(); } // driven off: not again for five minutes
  if (!ai.posts.size && g.time > FROM[lvl] && g.time > (ai.postT || 0) && army.length >= n + 8) { const men = army.filter((u) => !ai.attackers.has(u.id) && !ai.raiders.has(u.id) && !u.def.walls && u.def.cls !== 'gun' && u.def.cls !== 'elephant' && !u.order).sort((a, b) => far(a, inn) - far(b, inn)).slice(0, n); if (men.length === n) { for (const u of men) ai.posts.add(u.id); ai.sentOut = n; } }
  const away = [...ai.posts].map((id) => g.byId.get(id)).filter((u) => u && !u.order && far(u, inn) > 5); if (away.length) g.cmdMove(away, inn.x + Math.sign(s.x - inn.x) * 2.8, inn.y + Math.sign(s.y - inn.y) * 2.8, true);
}
