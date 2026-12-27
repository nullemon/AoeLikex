// node tools/tests/aside.mjs: nobody stands inside a finished house or a water tank. 1. At the start of every battle (looked at after two seconds). 2. A soldier, a lord and a guard who were told to wait, or who do nothing, walk off the place where a building is begun, and then wait on.
import { Game } from '../../js/game.js'; import { summon, CAMPAIGNS } from '../../js/campaigns.js';
let bad = 0; const tell = (ok, what) => { if (!ok) bad++; if (!ok || !what.startsWith('start')) console.log(ok ? '  ok   ' : '  FAULT', what); };
const inside = (g) => g.ents.filter((u) => { if (u.kind !== 'unit' || u.dead || u.def.boat || u.up || u.on) return false; const i = Math.floor(u.x), j = Math.floor(u.y), b = g.byId.get(g.map.occ[g.map.idx(i, j)]); return b && b.kind === 'building' && !b.def.walkable && !b.def.door && g.map.block[g.map.idx(i, j)]; });
let n = 0; for (const c of CAMPAIGNS) for (const m of c.chapters) {
  await summon(m.id); const g = new Game({ seed: 1, difficulty: 'standard', mission: m.id }); for (let k = 0; k < 60; k++) { g.tick(1 / 30); g.events.length = 0; } n++;
  const l = inside(g); tell(!l.length, `start ${m.id}: ${l.length} inside a building ${l.slice(0, 3).map((u) => `${u.type} ${u.x} ${u.y}`)}`);
  const halls = g.ents.filter((e) => e.type === 'town' && e.owner === 0 && !e.dead), gold = g.ents.filter((e) => e.kind === 'node' && e.type === 'iron' && halls.some((h) => Math.abs((e.x - e.y) - (h.x - h.y)) < 1 && h.x + h.y - e.x - e.y > 0 && h.x + h.y - e.x - e.y < 11)); if (gold.length) console.log(`         ${m.id}: gold straight behind the hall, it shows over the roof`);
}
tell(true, `${n} battles looked at`);
for (const [what, order] of [['idle', null], ['told to wait', { t: 'wait', left: 60 }]]) {
  await summon('stone'); const g = new Game({ seed: 1, difficulty: 'standard', mission: 'stone' }), men = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.type !== 'villager').slice(0, 4), p = g.players[0]; Object.assign(p.res, { wood: 5000, stone: 5000, food: 5000, iron: 5000 });
  let at = null; for (let j = 60; j < 200 && !at; j++) for (let i = 60; i < 200 && !at; i++) if (g.canPlace(0, 'range', i, j) && g.map.areaFree(i - 2, j - 2, 8)) at = [i, j];
  men.forEach((u, k) => { u.x = at[0] + 0.6 + k % 2; u.y = at[1] + 0.6 + (k >> 1); u.order = order && { ...order }; u.path = null; });
  const b = g.placeBuilding(0, 'range', ...at), was = men.length; for (let k = 0; k < 150; k++) { g.tick(1 / 30); g.events.length = 0; }
  const l = inside(g).filter((u) => men.includes(u)); tell(typeof b === 'object' && was === 4 && !l.length && (!order || men.every((u) => u.order && u.order.t === 'wait')), `${what}: ${l.length} of ${was} still on the building site after 5 s`);
}
console.log(bad ? `${bad} faults` : 'all well'); process.exitCode = bad ? 1 : 0;
