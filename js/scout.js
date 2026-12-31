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

// ------------------------------------------------------------ the computer's scout, open matches
// Soon after the start somebody of the rival goes to look: first his one spearman, and as soon as a stable stands a scout on his horse. He goes round the other town at a safe distance and wherever people work outside it. What he sees his kingdom knows (look in js/ai.js),
// and that is where its riders and armies go. He strikes nobody, keeps away from soldiers and towers, and rides home and rests when he has seen all. Asked in every turn of its thinking.
const ROUND = 9, NEAR = 21, WIDE = 32; // places on one ride round; tiles from the hall, on the first ride and on the second
export function spy(ai, army, blds, war) {
  const g = ai.g, me = ai.owner, s = g.map.starts[me], o = g.map.starts[ai.foe]; if (g.time < ai.cfg.spyAt || ai.noSpy || ai.tired) return;
  let u = g.byId.get(ai.spy); if (u && u.dead) u = null;
  if (ai.spy && !u) { ai.spy = 0; ai.spyT = g.time + ai.cfg.spyRest * (1 + (ai.fell = (ai.fell || 0) + 1) / 2); } // the longer the more seldom
  if (!u || !u.def.scouts) { const v = army.find((a) => a.def.scouts); if (v && !(g.time < ai.spyT)) { if (u) g.cmdMove([u], s.x, s.y + 6, false); u = v; ai.spy = u.id; ai.leg = 0; }
    else if (!v && !war && !(g.time < ai.spyT)) { const b = blds.find((e) => e.built && !e.queue?.length && e.def.trains && g.trains(e).includes('scout')); if (b && g.players[me].res.food > 160) g.cmdTrain(b, 'scout'); } }
  if (!u && !ai.sent0 && army.length) { ai.sent0 = 1; u = army.find((a) => !a.def.walls && a.def.cls !== 'gun' && a.def.cls !== 'elephant'); if (u) { ai.spy = u.id; ai.leg = 0; } }
  if (!u) return; const q = u.order;
  // who could strike him: soldiers he sees, and towers and halls that shoot
  const foes = []; g.forUnitsNear(u.x, u.y, u.def.los, (v) => { if (g.foe(v.owner, me) && !v.dead && !v.fled && v.def.atk > 0 && v.type !== 'villager' && Math.hypot(v.x - u.x, v.y - u.y) < Math.max(5, v.def.range + 3)) foes.push(v); });
  for (const b of g.active) if (b.kind === 'building' && b.def.atk && b.built && !b.dead && ai.mem[b.id] && g.foe(b.owner, me) && Math.hypot(b.x - u.x, b.y - u.y) < b.def.range + (b.size || 2) / 2 + 2) foes.push(b);
  const hit = g.time - (u.lastHit ?? -99) < 1.5; if (q && q.flight && !hit) return;
  if (foes.length || hit) {
    const x = foes.length ? foes.reduce((n, e) => n + e.x, 0) / foes.length : o.x, y = foes.length ? foes.reduce((n, e) => n + e.y, 0) / foes.length : o.y, d = Math.hypot(u.x - x, u.y - y) || 1;
    if (hit || !q || q.auto || Math.hypot(q.x - x, q.y - y) < d + 2) { const p = g.map.nearestPassable(Math.floor(u.x + (u.x - x) / d * 11), Math.floor(u.y + (u.y - y) / d * 11), 8); ai.shy = 7; if (hit && (!u.def.scouts || u.hp < u.maxHp * 0.6)) ai.leg = 99; /* chased on foot, or badly hurt: home */ if (p) { send(g, u, p[0] + 0.5, p[1] + 0.5); if (u.order) u.order.flight = 1; return; } }
  }
  if (q && !q.auto && q.t === 'move') return; if (g.time < (ai.spyRest || 0)) return;
  const leg = ai.leg || 0, foot = !u.def.scouts, dx = u.x - o.x, dy = u.y - o.y, r0 = leg < ROUND ? NEAR : WIDE;
  if (leg >= (foot ? ROUND : 2 * ROUND)) {
    const ill = u.hp < u.maxHp * 0.6; ai.leg = 0; if (foot) { ai.spy = 0; g.cmdMove([u], s.x, s.y + 6, false); return; }
    ai.spyRest = g.time + (ill ? 120 : 60); const k = ill ? 0.06 : 0.2; send(g, u, s.x + (o.x - s.x) * k, s.y + (o.y - s.y) * k); return; // a rest before his own town; hurt, he heals at home
  }
  // From where he is one step further round the town, never across it. After a flight in a wider bow.
  const far = Math.hypot(dx, dy) > r0 + 14, a = Math.atan2(dy, dx) + (far ? 0 : 2 * Math.PI / ROUND), r = r0 + (ai.shy || 0), N = g.map.size, at = (v) => Math.max(3, Math.min(N - 4, Math.floor(v))), p = g.map.nearestPassable(at(o.x + Math.cos(a) * r), at(o.y + Math.sin(a) * r), 6); ai.leg = leg + 1; ai.shy = Math.max(0, (ai.shy || 0) - 3);
  if (!p) return; if (!leg) { g.map.findPath(u.x, u.y, { x: p[0] + 0.5, y: p[1] + 0.5 }, me); if (!g.map.reached && (ai.lost0 = (ai.lost0 || 0) + 1) > 3) { ai.noSpy = 1; ai.spy = 0; return; } } // water all round: nobody can go there
  send(g, u, p[0] + 0.5, p[1] + 0.5);
}
