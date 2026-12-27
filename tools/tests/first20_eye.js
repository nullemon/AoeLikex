// The strict eye of the first twenty minutes: loaded into the page by tools/tests/first_hand.cjs. Once in a second of the match it writes down what annoys a player; it changes nothing.
export function eye(app) {
  const M = { idle: 0, walk: 0, work: 0, wait: 0, total: 0, close: 0, bunch: 0, room: 0, trips: [], notes: [], many: {}, heaps: [], shown: {}, near: null, told: null }, last = new Map(), g = app.game;
  const clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`, far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const note = (kind, t, text, e) => { M.many[kind] = (M.many[kind] || 0) + 1; if (M.many[kind] <= 12) M.notes.push(`${clock(t)} ${kind}: ${text}${e ? ` [${e.type}#${e.id} at ${e.x.toFixed(1)},${e.y.toFixed(1)}]` : ''}`); };
  const what = (o) => (o ? o.t + (o.res ? ' ' + o.res : '') : 'nothing');
  return { M, look() {
    const t = g.time, own = [], foes = [], hall = g.ents.find((e) => e.owner === 0 && e.type === 'town' && !e.dead), p = g.players[0]; M.total++;
    for (const e of g.ents) if (e.kind === 'unit' && !e.dead && !e.fled) { if (e.owner === 0) own.push(e); else if (g.foe(0, e.owner)) foes.push(e); }
    if (p.pop >= p.popCap) M.room++;
    for (const u of own) {
      const q = last.get(u.id) || { x: u.x, y: u.y, t, still: 0, wait: 0, quiet: 0 }, d = Math.hypot(u.x - q.x, u.y - q.y), v = u.type === 'villager', o = u.order; q.x = u.x; q.y = u.y; last.set(u.id, q);
      if (v) { M.people = (M.people || 0) + 1;
        if (!o) { M.idle++; q.wait++; if (q.wait === 20) note('idle villager', t, 'twenty seconds without work', u); } else { if (q.wait > 0) q.wait = 0; if (u.anim === 'walk') M.walk++; else if (u.anim === 'idle' || u.anim === 'guard') { M.wait++; q.quiet++; if (q.quiet === 8) note('waits with an order', t, what(o), u); } else { M.work++; } if (u.anim !== 'idle' && u.anim !== 'guard') q.quiet = 0; }
        if (o && o.t === 'return') q.trip = (q.trip || 0) + 1; else if (q.trip) { M.trips.push(q.trip); if (q.trip > 25) note('long way home', t, `${q.trip} s to carry one load`, u); q.trip = 0; } }
      if (o && u.anim === 'walk' && d < 0.12) { q.still++; if (q.still === 4) note('walks on the spot', t, what(o), u); } else q.still = 0;
      if (!v && u.def.atk) { // a blow that nobody answers; somebody who runs far after an enemy
        const hit = u.lastHit !== undefined && t - u.lastHit < 1.2, busy = o && o.t === 'attack' || u.anim === 'attack' || u.anim === 'guard'; if (hit && !busy) { q.dumb = (q.dumb || 0) + 1; if (q.dumb === 3) note('struck and does not answer', t, `${what(o)}${u.stay ? ', holds' : ''}`, u); } else if (!hit) q.dumb = 0;
        if (o && o.t === 'attack' && o.auto) { q.from ||= { x: u.x, y: u.y }; const r = far(u, q.from); if (r > 18 && !q.ran) { q.ran = 1; note('runs far after somebody', t, `${r.toFixed(0)} steps from where it saw him`, u); } } else { q.from = null; q.ran = 0; } }
    }
    if (hall) { const out = own.filter((u) => u.type !== 'villager' && u.def.atk && !u.def.scouts && far(u, hall) > 30), first = out.filter((u) => u.lastHit !== undefined && t - u.lastHit < 1.2)[0]; if (first && out.length > 5 && !(t - M.march < 90)) { M.march = t; const d = out.map((u) => far(u, first)).sort((a, b) => a - b); note('army meets the enemy', t, `${out.length} on the march; half of them within ${d[d.length >> 1].toFixed(0)} steps of the first who is struck, the last ${d[d.length - 1].toFixed(0)} behind`); } }
    for (let i = 0; i < own.length; i++) { let n = 0; for (let k = 0; k < own.length; k++) if (k !== i && far(own[i], own[k]) < 0.32) n++; if (n) M.close++; if (n > 3) { M.bunch++; if (M.bunch % 40 === 1) note('heap of people', t, `${n + 1} on one spot`, own[i]); } }
    if (hall) { const at = foes.filter((e) => e.type !== 'villager' && e.def.atk && !e.def.scouts && far(e, hall) < 24); if (at.length > 2 && !M.near) { M.near = t; note('enemy at the town', t, `${at.length} men, the nearest ${Math.min(...at.map((e) => far(e, hall))).toFixed(0)} steps from the hall, seen: ${at.some((e) => g.visibleAt(e.x, e.y))}`); } if (!at.length && M.near && t - M.near > 40) { note('enemy gone', t, `after ${clock(t - M.near)}`); M.near = null; } }
    const box = document.getElementById('toasts'), lines = box ? [...box.children].filter((e) => e.checkVisibility()).length : 0; M.shown[lines] = (M.shown[lines] || 0) + 1;
    if (Math.floor(t) % 60 === 0) M.heaps.push(`${clock(t)} food ${Math.round(p.res.food)} wood ${Math.round(p.res.wood)} stone ${Math.round(p.res.stone)} gold ${Math.round(p.res.iron)} | ${own.filter((u) => u.type === 'villager').length} villagers (${own.filter((u) => u.type === 'villager' && !u.order).length} idle) ${own.filter((u) => u.type !== 'villager').length} soldiers ${p.pop}/${p.popCap} age ${p.age}`);
  }, report() { const n = (x) => `${Math.round(100 * x / Math.max(1, M.people))}%`, t = M.trips.sort((a, b) => a - b); return [...M.notes, 'numbers: ' + JSON.stringify(M.many), `villagers: at work ${n(M.work)}, on the way ${n(M.walk)}, waiting with an order ${n(M.wait)}, without work ${n(M.idle)}`, `loads: half of them under ${t[t.length >> 1]} s, the longest tenth over ${t[Math.floor(t.length * 0.9)]} s, longest ${t[t.length - 1]} s`, `no room for people: ${M.room} of ${M.total} s; lines on the screen at once (lines: seconds): ${JSON.stringify(M.shown)}`, ...M.heaps]; } };
}
