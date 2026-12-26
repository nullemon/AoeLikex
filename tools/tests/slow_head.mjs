// node tools/tests/slow_head.mjs <robot file> <battle> <plan> <level> <seeds…>: a slow player without a browser. The plan is asked every PACE seconds, its wishes are gathered into groups, and one group gets its order. For quick tuning; slow_hand.cjs has the last word.
import { Game } from '../../js/game.js';
import { MISSIONS } from '../../js/campaigns.js';
import { readdirSync } from 'fs';
const [robot, id, mode, level, ...seeds] = process.argv.slice(2), PACE = +(process.env.PACE || 3.5), { PLAY } = await import(`./${robot}`), dir = new URL('../../js/missions/', import.meta.url);
if (!MISSIONS[id]) for (const f of readdirSync(dir)) if (f.endsWith('.js')) { const m = await import(new URL(f, dir)); if (m[id] && m[id].setup) { MISSIONS[id] = { id, title: id, ...m[id] }; break; } }
for (const seed of seeds) {
  const g = new Game({ seed: +seed, difficulty: level, mission: id }), given = new Map(), log = [], where = {}; let next = 6, seen = new Map();
  while (!g.over && g.time < 1500) {
    g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0;
    if (process.env.DEATHS) { const now = new Map(); for (const u of g.ents) if (u.kind === 'unit' && u.owner === 0 && !u.dead) now.set(u.id, [u.x, u.y, g.task.phase, g.task.C && Math.round(Math.hypot(u.x - g.task.C.x, u.y - g.task.C.y)), g.time - (u.lastHit || 0) < 1 ? 'hit' : '', u.order ? u.order.t + (u.order.auto ? '*' : '') : 'idle']); for (const [k, v] of seen) if (!now.has(k)) { const q = `${v[2]} ${v[3] === undefined ? '' : `d${Math.floor(v[3] / 3) * 3}`} ${v[5]}`; where[q] = (where[q] || 0) + 1; } seen = now; }
    if (g.time < next) continue; next = g.time + PACE;
    const out = [], m = g.cmdMove, a = g.cmdAttack; g.cmdMove = (us, x, y, f) => { for (const u of us) out.push({ u, x, y, f: !!f }); }; g.cmdAttack = (us, t) => { for (const u of us) out.push({ u, x: t.x, y: t.y, f: true, at: t }); };
    try { PLAY[id](g, mode, g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0)); } finally { g.cmdMove = m; g.cmdAttack = a; }
    const cl = []; for (const w of out) { if (w.u.dead) continue; const hero = !!w.u.def.hero, c = cl.find((c) => c.f === w.f && c.hero === hero && !hero && Math.hypot(c.x - w.x, c.y - w.y) < 7 && Math.hypot(c.ux - w.u.x, c.uy - w.u.y) < 13); if (c) c.us.push(w.u); else cl.push({ us: [w.u], x: w.x, y: w.y, f: w.f, at: w.at, hero, ux: w.u.x, uy: w.u.y, weak: w.u.hp < w.u.maxHp * 0.6 }); }
    const s = (c) => (c.hero && c.weak ? 1000 : 0) + (c.hero ? 6 : 0) + c.us.length, pick = cl.filter((c) => { const q = given.get(c.us[0].id + (c.f ? 'f' : 'm')); return !(q && g.time - q.t < 14 && Math.hypot(q.x - c.x, q.y - c.y) < 5); }).sort((p, q) => s(q) - s(p))[0];
    if (!pick) continue; for (const u of pick.us) given.set(u.id + (pick.f ? 'f' : 'm'), { x: pick.x, y: pick.y, t: g.time });
    if (pick.at && pick.us.length === 1) g.cmdAttack(pick.us, pick.at); else g.cmdMove(pick.us, pick.x, pick.y, pick.f);
  }
  console.log(id, level, mode, seed, '->', g.over || 'NO END', g.task.end || '', `${Math.floor(g.time / 60)}:${String(Math.round(g.time % 60)).padStart(2, '0')}`, `lost ${g.stats[0].lost}/${g.stats[1].lost}`);
  if (process.env.TALK) console.log(log.join('\n')); if (process.env.DEATHS) console.log(Object.entries(where).sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, v]) => `${k}: ${v}`).join(' | '));
}
