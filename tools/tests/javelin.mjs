// node tools/tests/javelin.mjs: the javelin thrower: price, who beats whom for the same money, only in open matches, the computer trains him against archers, and he stays away as long as he has no pictures.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { UNITS, BUILDINGS } from '../../js/data.js'; import { freeze, thaw } from '../../js/save.js'; import { summon } from '../../js/campaigns.js';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more ? '  (' + more + ')' : '')); if (!yes) bad++; }, D = UNITS.javelin, sum = (k) => Object.values(UNITS[k].cost).reduce((a, b) => a + b, 0);
const open = (o = {}) => new Game({ seed: 3, size: 100, difficulty: 'standard', ...o });
ok('cheap: food and wood, no gold, less than an archer', !D.cost.iron && !D.cost.stone && sum('javelin') < sum('archer'));
// So many men for about the same money, in the open. Who is left?
function fight(a, b, money = 720) {
  const g = open(); g.ents = g.ents.filter((e) => { if (e.kind === 'unit' || e.kind === 'beast') e.dead = true; return e.kind === 'building'; }); for (const p of g.players) p.age = 4;
  let at = null; for (let y = 20; y < 80 && !at; y++) for (let x = 20; x < 80 && !at; x++) if (g.map.areaFree(x, y, 18) && g.ents.every((e) => Math.hypot(e.x - x - 9, e.y - y - 9) > 22)) at = [x, y];
  if (!at) for (let y = 15; y < 80 && !at; y++) for (let x = 15; x < 80 && !at; x++) if (g.map.areaFree(x, y, 13)) at = [x, y];
  const men = [[], []]; [a, b].forEach((k, o) => { const n = Math.round(money / sum(k)); for (let i = 0; i < n; i++) men[o].push(g.addUnit(k, o, at[0] + 1.5 + o * 9 + Math.floor(i / 8) * (o ? 1 : -1) * 0.7 + 0.5, at[1] + 2 + (i % 8) * 1.1)); });
  for (let t = 0; t < 90 * 30; t++) { if (t % 60 === 0) for (const o of [0, 1]) for (const u of men[o]) if (!u.dead && !u.order) { const f = men[1 - o].filter((v) => !v.dead).sort((p, q) => Math.hypot(p.x - u.x, p.y - u.y) - Math.hypot(q.x - u.x, q.y - u.y))[0]; if (f) g.cmdAttack([u], f); } g.tick(1 / 30); g.events.length = 0; if (men.some((m) => m.every((u) => u.dead))) break; }
  return men.map((m) => m.reduce((s, u) => s + (u.dead ? 0 : u.hp / u.maxHp), 0) / m.length);
}
for (const [foe, wins] of [['archer', true], ['spearman', false], ['swordsman', false], ['horseman', false]]) { const [j, f] = fight('javelin', foe); ok(`for the same money ${wins ? 'he beats' : 'he loses against'} the ${UNITS[foe].name}`, wins ? j > f : f > j, `${Math.round(j * 100)} % left against ${Math.round(f * 100)} %`); }
{ const g = open(), p = g.players[0], s = g.map.starts[0]; for (const r in p.res) p.res[r] = 9000; let b; for (let q = 6; !b; q++) if (g.map.areaFree(s.x + q, s.y + q, 4)) b = g.addBuilding('range', 0, s.x + q, s.y + q, true); p.popCap = 60;
  ok('trained in the archery yard from the first age', g.trains(b).includes('javelin') && !g.cmdTrain(b, 'javelin')); const h = thaw(freeze(g, null)).game; for (let t = 0; t < 20 * 30; t++) h.tick(1 / 30); ok('also over a saved game', h.ents.some((e) => e.type === 'javelin'));
  D.unseen = true; ok('without pictures nobody trains him', !g.trains(b).includes('javelin') && typeof g.cmdTrain(b, 'javelin') === 'string'); D.unseen = false; }
await summon('kalinga'); { const g = new Game({ seed: 1, mission: 'kalinga', difficulty: 'standard' }), b = g.addBuilding('range', 0, 20, 20, true); ok('not in the battles of the campaigns', !g.trains(b).includes('javelin') && typeof g.cmdTrain(b, 'javelin') === 'string'); }
// The computer has seen many archers, or none.
const count = (seen) => { const g = open({ size: 128, age: 2 }), ai = new AI(g, 1); let n = 0; const T = g.cmdTrain.bind(g); g.cmdTrain = (b, k) => { const r = T(b, k); if (!r && b.owner === 1 && k === 'javelin') n++; return r; }; for (const e of g.ents) if (e.owner === 0 && e.type !== 'town') e.dead = true; for (const r in g.players[1].res) g.players[1].res[r] = 4000;
  const s = g.map.starts[0], men = []; for (let i = 0; i < 12; i++) { const u = g.addUnit(seen, 0, s.x + 6 + i % 4, s.y + 6 + (i >> 2)); u.firm = 1; men.push(u); } for (let t = 0; t < 420 * 30; t++) { if (t % 90 === 0) { for (const k in ai.known) delete ai.known[k]; for (const u of men) ai.known[u.id] = seen; } g.tick(1 / 30); ai.update(1 / 30); g.events.length = 0; } return n; };
{ const a = count('archer'), s = count('spearman'); ok('the computer trains him against archers', a >= 4 && a > s * 2, `${a} against archers, ${s} against spears`); }
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
