import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js'; await summon('hydaspes');
import { AI } from '../../js/ai.js';
import { freeze, thaw } from '../../js/save.js';
const [diff, seed, smart] = process.argv.slice(2);
let g = new Game({ seed: +seed, difficulty: diff, mission: 'hydaspes' });
g.difficulty = 'standard'; const a = new AI(g, 0); a.cfg = { ...a.cfg, firstAttack: 1e9, raid: 0 }; g.difficulty = diff;
const cnt = (o) => { const c = {}; g.ents.filter((e) => e.owner === o && !e.dead).forEach((e) => { c[e.type] = (c[e.type] || 0) + 1; }); return JSON.stringify(c); };
console.log('start', cnt(0), g.players[0].pop, g.players[0].popCap);
let n = 0; const home = { ...g.map.starts[0] };
while (g.time < 1500 && !g.over) { g.tick(1 / 30); if (smart !== '0') { a.update(1 / 30); const P = g.ents.find((e) => e.type === 'porus'); if (P && P.order && (Math.hypot(P.x - home.x, P.y - home.y) > 15 || P.hp < 300)) g.cmdMove([P], home.x + 2, home.y + 3, false); } for (const e of g.events) if (e.type === 'say') console.log(Math.round(g.time), e.text.slice(0, 60)); g.events.length = 0;
  if (g.time > 160 + n * 160) { n++; console.log(diff, seed, Math.round(g.time), g.mission.tasks(g).join(' | '), cnt(1)); }
  if (n === 2 && !globalThis.saved) { globalThis.saved = freeze(g, null); const t = thaw(saved).game, again = freeze(t, null), strip = (s) => { const o = JSON.parse(s); delete o.at; delete o.luck; return JSON.stringify(o); };
    console.log('save', saved.length, 'same after loading:', strip(saved) === strip(again), 'blocked same:', t.map.block.every((v, i) => v === g.map.block[i]), 'terrain same:', t.map.terrain.every((v, i) => v === g.map.terrain[i])); for (let i = 0; i < 900; i++) t.tick(1 / 30); } }
console.log('END', diff, seed, smart, g.over, Math.round(g.time), g.task.end, JSON.stringify(g.stats), cnt(0));
