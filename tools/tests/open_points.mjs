// What was still open of the three test reports (docs/writing/OPEN-POINTS.md), each with its small check. The screen: open_points.cjs.   node tools/tests/open_points.mjs
import fs from 'node:fs'; import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { nextTime } from '../../js/nexttime.js'; import { frieze, had } from '../../js/endpage.js'; import { ORDER, letterOf, byLetter, shown, shut } from '../../js/places.js'; import { covered, free } from '../../js/papers.js'; import { Tidings } from '../../js/tidings.js'; import { BUILDINGS } from '../../js/data.js';
let bad = 0; const ok = (t, x, more = '') => { console.log(x ? 'ok  ' : 'BAD ', t, more); if (!x) bad++; }, log = [];
const run = (g, s, each) => { for (let i = 0; i < s * 20 && !g.over; i++) { g.tick(1 / 20); if (each && i % 20 === 0) each(); for (const e of g.events) if (e.type === 'say') log.push(e.text); g.events.length = 0; } }, lines = (g) => g.mission.tasks(g).map((t) => t.text || t).join(' | ');
const ears = (g) => { const said = [], T = new Tidings({ ui: { news: [], keep() {}, toast: (t) => said.push(t) } }); T.begin(g); return { T, said }; };

{ // the buttons for building: one place and one letter each
  const all = ORDER.map(letterOf).filter(Boolean); ok('no letter twice', new Set(all).size === all.length, all.join('')); ok('a letter leads back to its building', ORDER.every((t) => !letterOf(t) || byLetter(letterOf(t)) === t)); ok('none of the keys with another work', !all.some((k) => 'wasdqxhp'.includes(k)));
  const g = new Game({ seed: 1, size: 144, difficulty: 'standard' }), row = shown(g).join(); let same = true; for (const a of [2, 3, 4]) { g.players[0].age = a; if (shown(g).join() !== row) same = false; } ok('the same row in all four ages', same, row);
  g.players[0].age = 1; ok('what comes later stays in its place and says when', shut(g, 'elephantpen') === 'Needs the Kila Age' && shut(g, 'house') === ''); ok('what has no pictures yet has no place', !shown(g).some((t) => BUILDINGS[t].unseen));
  await summon('haldighati'); const h = new Game({ seed: 1, difficulty: 'standard', mission: 'haldighati' }), here = shown(h).filter((t) => row.split(',').includes(t)).join(); ok('and the same row in a battle', here === row.split(',').filter((t) => shown(h).includes(t)).join() && row.startsWith('house,farm,mill,storehouse,market,vidya,barracks') && here.startsWith('house,farm,mill,storehouse,market,vidya,barracks')); ok('a battle says what it does not have', shut(h, 'wonder') === 'Not in this battle' && shut(h, 'barracks') === '');
}
{ // names and refusals never lie under a message
  const P = [{ left: 400, right: 800, top: 40, bottom: 80 }, { left: 420, right: 780, top: 83, bottom: 120 }]; ok('a name under a message is not written', covered(P, 390, 60, 40) && !covered(P, 340, 60, 40)); ok('a refusal goes below both messages', free(P, 500, 50, 200, 42) === 124 && free(P, 100, 50, 200, 42) === 50 && free(P, 500, 50, 200, 42, 110) === 110);
}
{ // the last page
  const a = frieze([[0, 10, 40, 100], [0, 5, 5, 5]], 4, [{ horse: false, elephant: false }, { horse: true, elephant: true }])[0].map((q) => q.kind).join(); ok('no elephants for a side that had none', a === ',man,man,man', a);
  ok('elephants for a side that had some', frieze([[0, 10, 40, 100]], 4, had([[{ name: 'Elephants' }, { name: 'Chariots' }]]))[0].map((q) => q.kind).join() === ',man,horse,elephant');
}
{ // stores have no end
  const g = new Game({ seed: 7, size: 144, difficulty: 'easy' }), p = g.players[0]; p.res.food = 990; const v = g.ents.filter((e) => e.type === 'villager' && e.owner === 0), f = g.ents.filter((e) => e.kind === 'node' && e.res === 'food').sort((a, b) => g.dist(a, v[0]) - g.dist(b, v[0]))[0]; g.cmdGather(v, f); run(g, 120); ok('food goes on past 999', p.res.food > 1050, p.res.food);
  const { T, said } = ears(g), b = g.addBuilding('barracks', 0, 5, 5, true); T.event(g, { type: 'built', owner: 0, x: b.x, y: b.y, what: 'barracks' }); T.event(g, { type: 'built', owner: 0, x: b.x, y: b.y, what: 'barracks' }); ok('a new Barracks says what it is for, once', said.length === 1 && /Barracks is ready. Click it to train soldiers/.test(said[0]), said.join());
}
{ // Raichur
  await summon('raichur'); log.length = 0; const g = new Game({ seed: 3, difficulty: 'standard', mission: 'raichur' }); run(g, 3); g.mission.act(g, 'village'); run(g, 3); const T = g.task, K = g.ents.find((e) => e.type === 'krishnadevaraya'), risk = () => g.mission.risks(g).filter(Boolean).map((r) => r.text).join(' | ');
  ok('Raichur: how many must live is said', /Men left: \d+. At least 14 must live/.test(risk()), risk()); T.volleys = 1; T.last = 0; T.b[0].held = 0; T.b[0].told = 1;
  run(g, 460, () => { T.cross = Math.min(T.cross, g.time + 45); T.b[0].fired = g.time - 5; K.hp = K.maxHp; for (const u of g.ents) if (u.owner === 0 && u.kind === 'unit') u.hp = u.maxHp; if (T.crossed >= 5) T.stop = 1; });
  ok('Raichur: the last help is said to be the last', log.filter((t) => /Do not wait!/.test(t)).length === 4 && log.filter((t) => /The last of their help/.test(t)).length === 1, JSON.stringify([T.crossed, log.filter((t) => /help|crossing/.test(t))])); ok('Raichur: the panel says so too', /All the help from over the river has come/.test(lines(g)), lines(g));
  const say = (task) => nextTime({ over: 'defeat', time: 1, ents: [], mission: { id: 'raichur' }, task: { end: 'spent', ...task } }); ok('Raichur: the advice follows what happened', /whole line of Bijapur/.test(say({ adv: 5 })) && /train new men/.test(say({ volleys: 4 })) && /only a few men/.test(say({ volleys: 1 })));
}
{ // Haldighati
  const say = (task, ents) => nextTime({ over: 'defeat', time: 1, ents, mission: { id: 'haldighati' }, task: { end: 'fallen', ...task } }); ok('Haldighati: no button is advised that never came', !/press “/i.test(say({}, [])) && /press “/i.test(say({ offer: 1 }, [])) && /press “/i.test(say({}, [{ type: 'jhala', owner: 0 }])));
  const g = new Game({ seed: 1, difficulty: 'standard', mission: 'haldighati' }); run(g, 2); g.mission.act(g, 'village'); run(g, 1); const { T, said } = ears(g); Object.assign(g.players[0].res, { food: 0, wood: 1200, stone: 900, iron: 100 }); g.time = 500; T.army(g); ok('Haldighati: much wood and no food is spoken of in a battle too', said.some((t) => /There is much wood in store, but little food/.test(t)), said.join());
}
{ // Hydaspes
  await summon('hydaspes'); const g = new Game({ seed: 3, difficulty: 'standard', mission: 'hydaspes' }); run(g, 2); g.mission.act(g, 'village'); run(g, 2); const N = g.map.size; ok('Hydaspes: the fords are not in the dark', g.mission.rings(g).every((r) => g.players[0].explored[Math.floor(r.y) * N + Math.floor(r.x)])); ok('Hydaspes: nothing is promised for a wound of King Alexander', !/Alexander is badly/.test(lines(g)));
}
{ // the lines that nobody had looked at
  await summon('raichur'); let g = new Game({ seed: 3, difficulty: 'standard', mission: 'raichur' }); run(g, 2); const guns = g.ents.filter((e) => e.type === 'siegegun' && e.owner === 1); ok('Raichur: all guns are shown, the rear ones too', guns.length > 5 && guns.every((u) => u.known), guns.length);
  await summon('haldighati'); g = new Game({ seed: 1, difficulty: 'standard', mission: 'haldighati' }); run(g, 2); g.mission.act(g, 'village'); run(g, 3); g.task.firm = 0; g.task.beat = g.time + 20; ok('Haldighati: the first halt is not called a rest', /Gather in the pass: not all of them have run/.test(lines(g)) && !/short rest/.test(lines(g)), lines(g));
  await summon('pratapgad'); g = new Game({ seed: 1, difficulty: 'standard', mission: 'pratapgad' }); run(g, 5); const h = g.ents.find((e) => e.type === 'town' && e.owner === 0); let n = 0; for (let y = -20; y < 20; y++) for (let x = -20; x < 20; x++) if (g.map.inside(Math.round(h.x + x), Math.round(h.y + y)) && g.canPlace(0, 'barracks', Math.round(h.x + x), Math.round(h.y + y))) n++; ok('Pratapgad: there is room for a Barracks', n > 60, n);
  g = new Game({ seed: 1, size: 144, difficulty: 'standard' }); g.players[0].age = 3; const words = fs.readFileSync(new URL('../../js/tidings.js', import.meta.url), 'utf8'); ok('the first beaten army already hears of elephants', /foe \? \(!soldiers\.some/.test(words) && /take elephants along: they break buildings/.test(words));
}
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
