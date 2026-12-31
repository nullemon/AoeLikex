// node tools/tests/honest.mjs: open matches. The rival knows only what its own people have seen (look, nearest, seek in js/ai.js) and sends somebody to look (spy in js/scout.js); saves keep it, and older saves without it load.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js';
let bad = 0; const ok = (yes, what) => { console.log(yes ? 'ok  ' : 'BAD ', what); if (!yes) bad++; };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
for (const level of ['easy', 'standard', 'hard']) {
  const g = new Game({ seed: 3, size: 161, difficulty: level, place: null, age: 1 }), me = new AI(g, 0), ai = new AI(g, 1), o = g.map.starts[0], saw = new Set(); let near = 1e9, blind = 0, orders = 0, early = 0;
  const old = g.cmdAttack.bind(g); g.cmdAttack = (units, t, ...x) => { if (units[0]?.owner === 1 && t.owner === 0) { orders++; if (!saw.has(t.id)) blind++; } return old(units, t, ...x); };
  me.cfg = { ...me.cfg, spyAt: 0 }; let n = 0;
  while (g.time < 1080 && !g.over) {
    if (n++ % 6 === 0) { const us = g.active.filter((e) => e.owner === 1 && !e.dead); for (const v of g.active) if (v.owner === 0 && !saw.has(v.id) && us.some((u) => far(u, v) < u.def.los + 1 + (v.size || 0) / 2 || (v.def.range && u.lastHit > g.time - 3 && far(u, v) < v.def.range + 3))) saw.add(v.id); }
    g.tick(1 / 30); me.update(1 / 30); ai.update(1 / 30); g.events.length = 0; const u = ai.spy && g.byId.get(ai.spy); if (u) { near = Math.min(near, far(u, o)); if (near < 40 && !early) early = g.time; }
  }
  ok(early > 0 && early < (level === 'easy' ? 700 : 600), `${level}: somebody comes to look, in minute ${(early / 60).toFixed(1)}, up to ${near.toFixed(0)} steps from the hall`);
  ok(!blind, `${level}: ${orders} orders to attack, none at anything that nobody of it had seen`);
  ok(Object.keys(ai.mem).every((id) => saw.has(+id) || !g.byId.has(+id)), `${level}: it remembers ${Object.keys(ai.mem).length} houses and people, each of them seen`);
  const s = thaw(freeze(g, ai)); ok(Object.keys(s.ai.mem).join() === Object.keys(ai.mem).join() && s.ai.spy === ai.spy, `${level}: a save keeps it`);
  const plain = JSON.parse(freeze(g, ai)); for (const k of ['mem', 'spy', 'leg', 'spyRest', 'spyT', 'eyes', 'sought', 'soughtOf', 'told']) if (plain.ai) delete plain.ai[k]; const t = thaw(JSON.stringify(plain)); let fault = ''; try { for (let k = 0; k < 1800; k++) { t.game.tick(1 / 30); t.ai.update(1 / 30); t.game.events.length = 0; } } catch (e) { fault = e.message; } ok(!fault, `${level}: a save without it goes on ${fault}`);
}
{ // what nobody has seen is not found: a house far out in the country, and it is found once the hall has fallen
  const g = new Game({ seed: 3, size: 161, difficulty: 'hard', place: null, age: 1 }), ai = new AI(g, 1), mine = () => g.active.filter((e) => e.owner === 1); ai.look(mine());
  ok(!ai.nearest(g.map.starts[1], (e) => e.kind === 'building'), 'at the start it knows of no house of the player'); for (const e of [...g.active]) if (e.owner === 0 && e.type === 'town') g.kill(e); for (const e of [...g.active]) if (e.owner === 0 && e.kind === 'building' && !e.dead && e.type !== 'mill') g.kill(e); g.time += 10; ai.look(mine());
  ok(!!ai.nearest(g.map.starts[1], (e) => e.kind === 'building'), 'the hall has fallen and one house is left: it is told where it stands'); }
process.exit(bad ? 1 : 0);
