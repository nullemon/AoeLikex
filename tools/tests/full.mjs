// node tools/tests/full.mjs <battle> <who,...> <level> <seed ...>: is a battle fought fully? One line for each game. BIG=1 tells the words of the battle too.
// who: good (the practice player's best plan, quick hand), slow (one order every 6 seconds, carried out 2 seconds later), idle (no order at all), rush (everybody rides at the enemy's leader), <plan> or slow:<plan>
// fought: enemies who took or gave a blow, of all who came. first: the named enemies and when each was first hit.
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { readdirSync } from 'fs'; import * as simple from './hand_plans.mjs';
const [id, whos, level = 'standard', ...seeds] = process.argv.slice(2), here = new URL('.', import.meta.url), books = []; for (const f of readdirSync(here)) if (f.endsWith('_play.mjs') && f !== 'levels_play.mjs') { try { const m = await import(new URL(f, here)); if (m.PLAY && m.PLAY[id]) books.push(m); } catch {} }
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), book = books[0], clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`; await summon(id);
const rush = (g, me) => { const foes = g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled), head = foes.find((u) => u.def.hero) || foes[0]; if (head) g.cmdMove(me.filter((u) => !u.def.unarmed), head.x, head.y, false), g.cmdAttack(me.filter((u) => !u.def.unarmed && far(u, head) < 14), head); };
for (const who of whos.split(',')) for (const seed of seeds) {
  const slow = who.startsWith('slow'), plan = who === 'good' ? book.GOOD[id][0] : slow ? who.split(':')[1] || (simple.GOOD[id] || book.GOOD[id])[0] : who, PLAY = slow && simple.PLAY[id] && (simple.GOOD[id] || []).includes(plan) ? simple.PLAY : book && book.PLAY;
  const g = new Game({ seed: +seed, difficulty: level, mission: id }), given = new Map(), log = [], met = new Set(), all = new Map(), queue = []; let next = slow ? 8 : 0;
  while (!g.over && g.time < 2700) {
    g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push(`${clock(g.time)} ${e.text}`); g.events.length = 0;
    for (const u of g.ents) if (u.kind === 'unit' && u.owner === 1 && !all.has(u.id)) all.set(u.id, { u, hp: u.hp, t: g.time }); if (Math.round(g.time * 30) % 6 === 0) for (const [k, q] of all) if (!met.has(k) && (q.u.lastHit || q.u.hp < q.hp - 0.01 || q.u.dead || (q.u.cool || q.u.cd || 0) > 0 && q.u.order && q.u.order.t === 'attack')) { met.add(k); q.met = g.time; }
    while (queue.length && queue[0].t <= g.time) queue.shift().f();
    if (who === 'idle' || g.time < next) continue; const me = g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0);
    if (who === 'rush') { next = g.time + 3; rush(g, me); continue; } if (!slow) { next = g.time + 1; PLAY[id](g, plan, me); continue; }
    next = g.time + 6; const out = [], m = g.cmdMove, a = g.cmdAttack, act = g.mission.act; let button = 0;
    g.cmdMove = (us, x, y, f) => { for (const u of us) out.push({ u, x, y, f: !!f }); }; g.cmdAttack = (us, t) => { for (const u of us) out.push({ u, x: t.x, y: t.y, f: true, at: t }); }; g.mission = Object.create(g.mission); g.mission.act = (gg, key) => { button ||= key; }; const own = g.mission;
    try { PLAY[id](g, plan, me); } finally { g.cmdMove = m; g.cmdAttack = a; delete own.act; }
    if (button) { queue.push({ t: g.time + 2, f: () => { if (g.mission.acts && g.mission.acts(g).some((q) => q.key === button)) g.mission.act(g, button); } }); continue; }
    const cl = []; for (const w of out) { if (w.u.dead) continue; const hero = !!w.u.def.hero, c = cl.find((c) => c.f === w.f && c.hero === hero && !hero && far(c, w) < 7 && Math.hypot(c.ux - w.u.x, c.uy - w.u.y) < 13); if (c) c.us.push(w.u); else cl.push({ us: [w.u], x: w.x, y: w.y, f: w.f, at: w.at, hero, ux: w.u.x, uy: w.u.y, weak: w.u.hp < w.u.maxHp * 0.6 }); }
    const s = (c) => (c.hero && c.weak ? 1000 : 0) + (c.hero ? 6 : 0) + c.us.length, pick = cl.filter((c) => { const q = given.get(c.us[0].id + (c.f ? 'f' : 'm')); return !(q && g.time - q.t < 18 && far(q, c) < 5); }).sort((p, q) => s(q) - s(p))[0]; if (!pick) continue;
    for (const u of pick.us) given.set(u.id + (pick.f ? 'f' : 'm'), { x: pick.x, y: pick.y, t: g.time });
    queue.push({ t: g.time + 2, f: () => { const us = pick.us.filter((u) => !u.dead && !u.fled); if (us.length) pick.at && !pick.at.dead && us.length === 1 ? g.cmdAttack(us, pick.at) : g.cmdMove(us, pick.x, pick.y, pick.f); } });
  }
  const heads = [...all.values()].filter((q) => q.u.def.hero).map((q) => `${q.u.type} ${q.met ? clock(q.met) : 'NOT HIT'}`), left = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead).length, waves = {}; for (const [k, q] of all) { const w = waves[Math.round(q.t)] ||= [0, 0]; w[1]++; if (met.has(k)) w[0]++; }
  console.log(`${id} ${level} ${who} ${seed} -> ${g.over || 'NO END'} ${g.task.end || ''} ${clock(g.time)}${g.task.village ? ` (battle ${clock(g.time - (g.task.village.t0 ?? g.time))})` : ""} own left ${left}, fell ${g.stats[0].lost}/${g.stats[1].lost}, fought ${met.size}/${all.size} | ${heads.join(', ')}${process.env.BIG ? ' | ' + Object.entries(waves).map(([t, [a, b]]) => `${clock(+t)}: ${a}/${b}`).join(' ') : ''}`); if (process.env.BIG) console.log('   ' + log.join('\n   '));
}
