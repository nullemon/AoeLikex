// node tools/tests/skandagupta_carts.mjs: the grain carts of "The Grain of the Empire" are ox carts, and oxen are never harmed. This plays the battle through with every practice player
// and looks at every cart thirty times a second: it must never lose a point of health, never die, never disappear, never be the aim of anybody's order, and always be untouchable.
// One run leaves loaded carts alone on the road on purpose: the Hunas must take the sacks, and the cart and its oxen must still stand there at the end.
import { Game } from '../../js/game.js';
import { MISSIONS } from '../../js/campaigns.js';
import * as skanda from '../../js/missions/skandagupta.js';
import { PLAY } from './skandagupta_play.mjs';
import { men } from './pulakeshin_play.mjs';
MISSIONS.granaries ||= { id: 'granaries', title: 'granaries', ...skanda.granaries };

let bad = 0, robbedAll = 0; const check = (ok, text) => { console.log(ok ? 'ok  ' : 'BAD ', text); if (!ok) bad++; };
for (const [mode, difficulty, seed] of [['carts', 'standard', 1], ['carts', 'hard', 2], ['chase', 'standard', 1], ['hold', 'standard', 1], ['idle', 'standard', 1], ['alone', 'hard', 1], ['alone', 'hard', 2], ['alone', 'hard', 3]]) {
  const g = new Game({ seed, difficulty, mission: 'granaries' }), seen = new Map(), folk = new Set(), faults = []; let n = 0, left = 0;
  while (!g.over && g.time < 900) {
    g.tick(1 / 30); g.events.length = 0;
    const carts = g.ents.filter((e) => e.type === 'supplycart'); for (const c of carts) seen.set(c.id, c);
    for (const c of seen.values()) { // also those that are no longer in the list
      if (c.dead || !g.ents.includes(c)) faults.push(`${Math.round(g.time)} cart ${c.id} is dead or gone`);
      if (c.hp < c.maxHp) faults.push(`${Math.round(g.time)} cart ${c.id} has ${c.hp} of ${c.maxHp}`);
      if (!c.fled) faults.push(`${Math.round(g.time)} cart ${c.id} can be struck`);
    }
    for (const u of g.ents) if (u.kind === 'unit' && u.owner === 1 && u.order && seen.has(u.order.id)) faults.push(`${Math.round(g.time)} ${u.type} aims at cart ${u.order.id}`);
    for (const a of g.projectiles || []) if (a.owner === 1 && seen.has(a.id)) faults.push(`${Math.round(g.time)} something flies at a cart`);
    for (const v of g.ents) if (v.type === 'villager' && v.owner === 0) { folk.add(v.id); if (v.dead || v.hp < v.maxHp || !v.fled) faults.push(`${Math.round(g.time)} villager ${v.id} is harmed or can be struck`); } // the villagers of the town are unarmed people: the same rule
    for (const u of g.ents) if (u.kind === 'unit' && u.owner === 1 && u.order && folk.has(u.order.id)) faults.push(`${Math.round(g.time)} ${u.type} aims at villager ${u.order.id}`);
    for (const a of g.projectiles || []) if (a.owner === 1 && folk.has(a.id)) faults.push(`${Math.round(g.time)} something flies at a villager`);
    if (faults.length > 5) break;
    // alone: the good plan until two carts are loaded, then everybody goes home and leaves them on the road
    if (mode === 'alone' && !left && carts.length >= 2) left = g.time;
    if (++n % 45 === 0) { if (!left) PLAY.granaries(g, mode === 'alone' ? 'carts' : mode, men(g, 0)); else { const us = men(g, 0).filter((u) => Math.hypot(u.x - skanda.FORT.x, u.y - skanda.FORT.y) > 6 && (!u.order || u.order.t !== 'move')); if (us.length) g.cmdMove(us, skanda.FORT.x, skanda.FORT.y, false); } }
  }
  const robbed = [...seen.values()].filter((c) => c.parked === 2).length;
  check(!faults.length, `${mode} ${difficulty} ${seed}: ${seen.size} carts, none struck, none dead; ${folk.size} villagers, none harmed, none aimed at (${g.over || 'no end'} ${g.task.end || ''} at ${Math.round(g.time)} s)${faults.length ? ': ' + faults.slice(0, 3).join('; ') : ''}`);
  if (mode === 'alone') robbedAll += robbed; else if (mode === 'carts') check(seen.size > 0, `${mode} ${difficulty} ${seed}: carts were on the road`);
}
check(robbedAll > 0, `left alone on the road, ${robbedAll} carts lost their sacks to the Hunas, and every one of them still stands there unharmed`);
console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
