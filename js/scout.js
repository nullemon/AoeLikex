// The scout who rides by himself (button Auto, the owner's wish of 27 December): he looks for dark country, never far into the arrows of somebody he has seen, and comes home when all has been seen.
// u.roams: he does so. Any order of the player's ends it. Rules only.
const CELL = 18, cell = (x, y) => Math.floor(x / CELL) + ',' + Math.floor(y / CELL); // where the land itself is known from the start, as in most battles, he rides to every part of it once: u.rode, squares of so many tiles
const LOOK = 6, TRIES = 70; // tiles round a place that he would see from there; places he thinks about at a time

export function roam(g, units, on) { for (const u of units) if (u.def.scouts) { u.roams = on ? 1 : 0; u.homing = 0; if (on) { u.order = null; u.rode = {}; u.shun = []; } u.path = null; } }
export const roams = (units) => units.length > 0 && units.every((u) => u.roams);

// Once a second for everybody who rides so.
export function ride(g) {
  for (const u of g.active) {
    if (!u.roams || u.dead) continue; (u.rode ||= {})[cell(u.x, u.y)] = 1; const o = u.order; if (o && !o.scout) { if (o.auto) { u.order = null; u.path = null; } else { u.roams = 0; continue; } } // the player has sent him somewhere himself
    const bad = known(g, u).filter((e) => Math.hypot(e.x - u.x, e.y - u.y) < 10), hurt = bad.length > 0 && (g.time - (u.lastHit ?? -99) < 1.5 || !(o && o.flight) && bad.some((e) => { const d = Math.hypot(e.x - u.x, e.y - u.y); return d < 9 && (!o || Math.hypot(e.x - o.x, e.y - o.y) < d || d < 6); })); if (o && !hurt) continue; if (hurt && u.aim) { u.shun.push(u.aim); u.aim = null; }
    const to = hurt ? away(g, u) : next(g, u); // hurt: he is struck, or rides towards somebody who could
    if (!to) { const hall = g.active.find((e) => e.owner === u.owner && !e.dead && !e.fled && (e.type === 'town' || e.type === 'camp')); if (u.homing || !hall) { u.roams = 0; if (!u.owner) g.events.push({ type: 'say', text: 'The scout has ridden round the whole land and is back.', x: u.x, y: u.y }); continue; } u.homing = 1; send(g, u, hall.x, hall.y + 5); continue; }
    send(g, u, to.x, to.y); if (hurt && u.order) u.order.flight = 1;
  }
}
function send(g, u, x, y) { g.cmdMove([u], x, y, false); if (u.order) u.order.scout = 1; }
const known = (g, u) => g.active.filter((e) => e.owner > 0 && g.foe(u.owner, e.owner) && !e.dead && !e.fled && (e.kind === 'building' ? e.seen && (e.def.atk > 0 || e.type === 'tower') : e.kind === 'unit' && e.type !== 'villager' && e.def.atk && g.visibleAt(e.x, e.y)));
function away(g, u) {
  const near = known(g, u).filter((e) => Math.hypot(e.x - u.x, e.y - u.y) < 12); if (!near.length) return next(g, u);
  const x = near.reduce((s, e) => s + e.x, 0) / near.length, y = near.reduce((s, e) => s + e.y, 0) / near.length, d = Math.hypot(u.x - x, u.y - y) || 1, p = g.map.nearestPassable(Math.floor(u.x + (u.x - x) / d * 12), Math.floor(u.y + (u.y - y) / d * 12), 8); return p && { x: p[0] + 0.5, y: p[1] + 0.5 };
}
function next(g, u) {
  const map = g.map, N = map.size, seen = g.players[u.owner].explored, bad = known(g, u), shun = (u.shun ||= []); let best = null, top = 0;
  if (u.aim) { if (u.aim[2] ? !u.rode[cell(u.aim[0], u.aim[1])] : !seen[u.aim[1] * N + u.aim[0]]) { shun.push(u.aim); if (shun.length > 40) shun.shift(); } u.aim = null; } // he could not get there: beyond a river or a wall
  for (let k = 0, n = 0; k < TRIES * 6 && n < TRIES; k++) {
    const x = Math.floor(g.rnd() * N), y = Math.floor(g.rnd() * N); if (!map.inside(x, y) || !map.passable(x, y, u.owner) || seen[y * N + x]) continue; n++; let dark = 0, all = 0;
    for (let b = -LOOK; b <= LOOK; b += 2) for (let a = -LOOK; a <= LOOK; a += 2) if (map.inside(x + a, y + b)) { all++; if (!seen[(y + b) * N + x + a]) dark++; }
    if (dark < 5 || shun.some((s) => Math.hypot(s[0] - x, s[1] - y) < 9) || bad.some((e) => Math.hypot(e.x - x, e.y - y) < 13)) continue;
    const v = 1000 + dark * 1.5 - Math.hypot(x - u.x, y - u.y); if (v > top) { top = v; best = { x: x + 0.5, y: y + 0.5, at: [x, y] }; }
  }
  if (!best) for (let k = 0, n = 0; k < TRIES * 6 && n < TRIES; k++) { // nothing dark is left: a part of the land where he has not been
    const x = Math.floor(g.rnd() * N), y = Math.floor(g.rnd() * N); if (!map.inside(x, y) || !map.passable(x, y, u.owner) || u.rode[cell(x, y)]) continue; n++;
    if (shun.some((s) => Math.hypot(s[0] - x, s[1] - y) < 9) || bad.some((e) => Math.hypot(e.x - x, e.y - y) < 13)) continue;
    const v = 1000 - Math.hypot(x - u.x, y - u.y); if (v > top) { top = v; best = { x: x + 0.5, y: y + 0.5, at: [x, y, 1] }; }
  }
  if (best) u.aim = best.at; return best;
}
