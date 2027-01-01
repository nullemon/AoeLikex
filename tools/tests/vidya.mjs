// The Vidyapitha and its studies (js/vidya.js). Run through the short queue, each part under 90 seconds:
//   node tools/tests/vidya.mjs                       the rules: every study changes exactly what it says; 15 at once, the 16th refused; own clocks; calling off; saving; the building lost; not in the campaign
//   node tools/tests/vidya.mjs rival <level> <seed> [seconds]   the computer builds it and studies, a few at a time, and still raises soldiers
//   node tools/tests/vidya.mjs gain <seed> <seconds> none|A|B   one match, computer against computer, in which nobody, only A or only B may build it; python3 tools/tests/vidya_gain.py sets them side by side
//   BASE=<folder of the game before the Vidyapitha> node tools/tests/vidya.mjs same <seed> [seconds]   a match in which nobody builds it goes exactly as it did before
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js'; import { UNITS, BUILDINGS, BUILD_MENU, reachOf, hpOf } from '../../js/data.js';
import { learn, force, health, range, IMPROVEMENTS } from '../../js/improve.js'; import { feeOf } from '../../js/market.js';
import { STUDIES, ROWS, MOST, begin, drop, stateOf, running, timeOf, sight, plate, breach, stride, reload, drill, raise, reap, sturdy, slits, mending, heavy, leads } from '../../js/vidya.js';

let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (yes || !more ? '' : '  ' + more)); if (!yes) bad++; }, end = () => { console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0); };
const [part = 'rules', ...args] = process.argv.slice(2), near = (a, b) => Math.abs(a - b) < 1e-9;
const fresh = (o = {}) => { const g = new Game({ seed: 3, size: 100, difficulty: 'standard', ...o }), p = g.players[0], s = g.map.starts[0]; for (const r in p.res) p.res[r] = 50000; p.age = 4; return { g, p, s, run: (t) => { for (let i = 0; i < Math.round(t * 30); i++) g.tick(1 / 30); } }; };
const house = (g, s, o = 0) => g.addBuilding('vidya', o, Math.round(s.x) - 12, Math.round(s.y) + 8, true);

// Everything a study could touch, as numbers: for every soldier and villager, every building, and the side as a whole.
const TRAINED = Object.keys(UNITS).filter((k) => UNITS[k].cls && Object.values(BUILDINGS).some((b) => (b.trains || []).includes(k)));
function measure(p) {
  const m = {};
  for (const k of TRAINED) { const d = UNITS[k]; Object.assign(m, { [`reach ${k}`]: range(p, d), [`sight ${k}`]: sight(p, d), [`far sight ${k}`]: sight(p, d, true), [`armour ${k}`]: plate(p, d), [`force ${k}`]: force(p, d), [`breach ${k}`]: breach(p, d), [`health ${k}`]: health(p, d), [`speed ${k}`]: stride(p, d), [`reload ${k}`]: reload(p, d) }); }
  for (const k in BUILDINGS) { const d = BUILDINGS[k]; Object.assign(m, { [`strength ${k}`]: sturdy(p, d), [`shoots ${k}`]: slits(p, k), [`sees ${k}`]: sight(p, d, true) }); }
  Object.assign(m, { drill: drill(p), raise: raise(p), reap: reap(p), fee: feeOf(p), 'mending at home': mending(p, true), 'mending away': mending(p, false) });
  for (const k of TRAINED) if (heavy(UNITS[k])) m[`ahead ${k}`] = leads(p, UNITS[k]) ? 2 : 1;
  for (const k in STUDIES) m[`time ${k}`] = timeOf(p, k);
  return m;
}
const of = (test) => TRAINED.filter((k) => test(UNITS[k])), arrows = of((d) => d.projectile === 'arrow'), cls = (...c) => of((d) => c.includes(d.cls));
const each = (word, list, v) => Object.fromEntries(list.map((k) => [`${word} ${k}`, v]));
// What each study may change, and to what: [by adding] or by multiplying. Anything else that moves is a fault.
const SAYS = {
  reach1: { ...each('reach', arrows, [1]), ...each('sight', arrows, [1]), ...each('far sight', arrows, [1]) },
  reach2: { ...each('reach', arrows, [1]), ...each('sight', arrows, [1]), ...each('far sight', arrows, [1]) },
  ranks: each('armour', cls('inf'), [1]),
  volley: each('reload', ['matchlockman'], 0.85),
  physician: each('health', ['villager'], 40 / 30),
  surgeons: { 'mending away': [0.003] },
  herbs: { 'mending at home': 2, 'mending away': 2 },
  horsecare: each('health', cls('cav', 'chariot'), 1.1),
  elephantcare: each('speed', cls('elephant'), 1.1),
  drums: each('sees', Object.keys(BUILDINGS).filter((k) => BUILDINGS[k].atk || BUILDINGS[k].watch), [3]),
  scouts: each('far sight', cls('cav'), [3]),
  measures: { fee: [-5] },
  muster: { drill: 1.15 },
  roads: each('speed', cls('villager', 'inf', 'archer'), 1.12),
  ghati: Object.fromEntries(Object.keys(STUDIES).filter((k) => k !== 'ghati').map((k) => [`time ${k}`, 0.85])),
  geometry: { raise: 1.25 },
  calendar: { reap: 1.15 },
  lead: each('ahead', of(heavy), 2),
  siege: each('breach', of((d) => d.cls === 'gun' && d.projectile), 1.15),
  fort: each('strength', Object.keys(BUILDINGS).filter((k) => BUILDINGS[k].line || BUILDINGS[k].door || ['tower', 'fort'].includes(k)), 1.2),
  slits: each('shoots', ['tower', 'town', 'fort'], [1]),
  mail: each('armour', cls('cav'), [1]),
  founding: each('force', ['matchlockman', 'cannon', 'owncamelgun'], 1.1),
};

if (part === 'rules') {
  ok(`${Object.keys(STUDIES).length} studies in ${ROWS.length} rows, none under the name of an improvement`, Object.keys(STUDIES).length >= 20 && Object.keys(STUDIES).every((k) => !IMPROVEMENTS[k] && ROWS.some((r) => r.key === STUDIES[k].row) && STUDIES[k].time >= 30 && STUDIES[k].time <= 150));
  ok('the building is in the list of what villagers build', BUILD_MENU.includes('vidya') && BUILDINGS.vidya.studies);
  for (const k in STUDIES) { // every study alone, on a side that knows what it needs
    const { g, p } = fresh(); if (STUDIES[k].needs) learn(g, 0, STUDIES[k].needs);
    const was = measure(p); learn(g, 0, k); const now = measure(p), moved = Object.keys(now).filter((q) => !near(now[q], was[q])), want = SAYS[k] || {};
    const wrong = [...moved.filter((q) => !(q in want)).map((q) => `${q} moved`), ...Object.keys(want).filter((q) => !near(now[q], Array.isArray(want[q]) ? was[q] + want[q][0] : was[q] * want[q])).map((q) => `${q}: ${was[q]} became ${now[q]}`)];
    ok(`${k} (${STUDIES[k].name}) changes ${Object.keys(want).length} things and nothing else`, !wrong.length && Object.keys(want).length > 0, wrong.slice(0, 4).join('; '));
    ok(`${k}: the other side has nothing of it`, Object.keys(measure(g.players[1])).every((q) => near(measure(g.players[1])[q], measure({})[q])));
  }
  { // the owner's example, in the game itself: an archer shoots at what stands at the edge of his reach
    const { g, p, s, run } = fresh(), a = g.addUnit('archer', 0, s.x + 6, s.y + 14), far = (d) => { const t = g.addUnit('elephant', 1, a.x + d, a.y); t.hp = t.maxHp = 9000; a.firm = 1; const h = t.hp; run(5); const hit = t.hp < h; g.kill(t); run(0.2); return hit; };
    ok('an archer reaches 6 tiles at first', near(range(p, UNITS.archer), 6) && far(6.6) && !far(7.9));
    learn(g, 0, 'reach1'); ok('7 after Long Draw: he hits at 7.6, not at 8.9', near(range(p, UNITS.archer), 7) && far(7.6) && !far(8.9));
    learn(g, 0, 'reach2'); ok('8 after Master Bowmen: he hits at 8.6, not at 9.9', near(range(p, UNITS.archer), 8) && far(8.6) && !far(9.9));
    ok('a tower of the same age still reaches as far or farther', reachOf('tower', 3) + 1 >= 8 && reachOf('tower', 2) + 0 >= 7);
  }
  { // in the game: health, walls, armour
    const { g, p, s } = fresh(), v = g.addUnit('villager', 0, s.x + 5, s.y + 12), h = g.addUnit('horseman', 0, s.x + 6, s.y + 12), w = g.addBuilding('tower', 0, Math.round(s.x) + 9, Math.round(s.y) + 12, true), hp = w.maxHp;
    learn(g, 0, 'physician'); learn(g, 0, 'horsecare'); learn(g, 0, 'fort');
    ok('villagers who are there have 40 health, horsemen a tenth more, a tower that stands 20% more', v.maxHp === 40 && h.maxHp === Math.round(75 * 1.1) && w.maxHp === Math.round(hp * 1.2));
    ok('a tower built afterwards too', g.addBuilding('tower', 0, Math.round(s.x) + 13, Math.round(s.y) + 12, true).maxHp === Math.round(hpOf('tower', 4) * 1.2));
    const foe = g.addUnit('spearman', 1, s.x + 20, s.y + 20), me = g.addUnit('swordsman', 0, s.x + 21, s.y + 20); let was = me.hp; g.damage(foe.def, 1, foe, me); const first = was - me.hp;
    learn(g, 0, 'ranks'); was = me.hp; g.damage(foe.def, 1, foe, me); ok('Closed Ranks: a blow takes 1 less', near(first - (was - me.hp), 1));
  }
  { // many at once
    const { g, p, s, run } = fresh(), b = house(g, s), all = Object.keys(STUDIES).filter((k) => !STUDIES[k].needs), paid = { ...p.res }; let n = 0, said = '';
    for (const k of all) { const e = begin(g, b, k); if (e) { said ||= e; break; } n++; }
    ok(`${MOST} studies begin, one after the other, at the same moment`, n === MOST && b.studies.length === MOST);
    ok('the next one is refused, and the player is told why', /15 studies are running/.test(said), said); ok('and it costs nothing', Object.keys(paid).every((r) => p.res[r] === paid[r] - b.studies.reduce((a, q) => a + (STUDIES[q.type].cost[r] || 0), 0)));
    ok('the same study cannot run twice', /already/.test(begin(g, b, b.studies[0].type) || ''));
    const k0 = b.studies[0].type, back = p.res.food + p.res.wood + p.res.stone + p.res.iron; drop(g, b, k0);
    ok('one that is called off gives its cost back and makes room', p.res.food + p.res.wood + p.res.stone + p.res.iron === back + Object.values(STUDIES[k0].cost).reduce((a, c) => a + c, 0) && b.studies.length === MOST - 1 && stateOf(g, 0, k0).state === 'free');
    const times = b.studies.map((q) => [q.type, timeOf(p, q.type)]).sort((a, c) => a[1] - c[1]), done = {}; let t = 0;
    while (b.studies.length && t < 400) { run(1); t++; for (const [k] of times) if (!done[k] && p.known?.includes(k)) done[k] = t; }
    ok('each runs on its own clock: all are known after the longest, not after the sum', times.every(([k, need]) => done[k] >= need * 0.84 - 1 && done[k] <= need + 1.5) && t < 160, JSON.stringify(done));
    ok('the Water Clock shortens those that were still running', done.roads < STUDIES.roads.time - 5 || !done.ghati);
    ok('what is known is not offered again', times.every(([k]) => stateOf(g, 0, k).state === 'done' && /already/.test(begin(g, b, k))));
    p.age = 2; ok('a study of a later age waits', stateOf(g, 0, 'slits').state === 'age' && !!begin(g, b, 'mail')); p.age = 4;
    ok('one that needs another waits for it', stateOf(g, 0, 'herbs').state === (p.known.includes('surgeons') ? 'free' : 'needs'));
  }
  { // saved in the middle of its studies
    const { g, p, s, run } = fresh(), b = house(g, s); begin(g, b, 'roads'); begin(g, b, 'reach1'); run(40); learn(g, 0, 'drums');
    const again = thaw(freeze(g, null)).game, q = again.players[0], c = again.ents.find((e) => e.type === 'vidya');
    ok('a saved match keeps what runs and what is known', c && c.studies.length === 2 && near(Math.round(c.studies[0].t), 40) && q.known.includes('drums') && stateOf(again, 0, 'roads').state === 'runs');
    for (let i = 0; i < 30 * 25; i++) again.tick(1 / 30); ok('and goes on from there', q.known.includes('reach1') && !q.known.includes('roads') && near(range(q, UNITS.archer), 7));
  }
  { // the building is lost
    const { g, p, s, run } = fresh(), b = house(g, s); begin(g, b, 'ghati'); run(31); begin(g, b, 'roads'); begin(g, b, 'muster'); run(20); const res = { ...p.res };
    g.kill(b); run(200);
    ok('when the building falls, what was running stops and its cost comes back', !p.known.includes('roads') && !p.known.includes('muster') && p.res.wood === res.wood + 150 && p.res.stone === res.stone + 150 && p.res.food === res.food + STUDIES.muster.cost.food && p.res.iron === res.iron + STUDIES.muster.cost.iron);
    ok('what was finished stays', p.known.includes('ghati') && near(timeOf(p, 'roads'), 150 * 0.85));
    const free = []; for (let j = -9; j < 9; j++) for (let i = -9; i < 9; i++) if (g.canPlace(0, 'vidya', Math.round(s.x) + i, Math.round(s.y) + j)) free.push([Math.round(s.x) + i, Math.round(s.y) + j]);
    ok('a new one can be built, and only one', free.length && typeof g.placeBuilding(0, 'vidya', ...free[0]) === 'object' && /already/.test(g.placeBuilding(0, 'vidya', Math.round(s.x) - 6, Math.round(s.y) + 4)));
  }
  { // not in the battles
    const { g, s } = fresh(); g.mission = { id: 'x' }; const b = g.addBuilding('vidya', 0, Math.round(s.x) - 12, Math.round(s.y) + 8, true);
    ok('nothing of it in a battle of the campaign', !!begin(g, b, 'ghati') && /battle/.test(g.placeBuilding(0, 'vidya', Math.round(s.x) - 18, Math.round(s.y) + 8)));
  }
  end();
}

// One open match, computer against computer. learns: which of the two may build the Vidyapitha.
// from: a match laid aside by the part 'gain' (the saved game, what the two computers remember, the log), to go on with.
function match(seed, T, difficulty, learns = [true, true], G = Game, A = AI, from = null) {
  const g = from ? thaw(from.text).game : new G({ seed, size: 100, difficulty }), a = [new A(g, 0), new A(g, 1)], most = [0, 0], log = from ? from.log : [];
  if (from) a.forEach((x, o) => x.restore(from.ai[o]));
  a.forEach((x, o) => { if (!learns[o]) x.cfg = { ...x.cfg, learnAt: 1e9 }; });
  while (g.time < T && !g.over) { g.tick(1 / 30); for (const x of a) x.update(1 / 30); for (const o of [0, 1]) most[o] = Math.max(most[o], g.ents.filter((e) => e.owner === o && !e.dead && e.studies).reduce((n, e) => n + e.studies.length, 0)); for (const e of g.events) if (e.type === 'learned' && STUDIES[e.what]) log.push(`${Math.round(g.time)}s ${e.owner ? 'B' : 'A'} ${e.what}`); g.events.length = 0; }
  const side = (o) => ({ got: Math.round(Object.values(g.players[o].got).reduce((x, y) => x + y, 0)), age: g.players[o].age, pop: g.players[o].pop, army: g.ents.filter((e) => e.kind === 'unit' && e.owner === o && !e.dead && e.type !== 'villager').length, raised: g.stats[o].raised || 0, killed: g.stats[o].killed, razed: g.stats[o].razed,
    house: g.ents.some((e) => e.type === 'vidya' && e.owner === o && !e.dead), known: (g.players[o].known || []).filter((k) => STUDIES[k]), gains: (g.players[o].known || []).filter((k) => IMPROVEMENTS[k]).length });
  return { g, a, sides: [side(0), side(1)], most, log, over: g.over, time: Math.round(g.time), mark: JSON.stringify([g.players.map((p) => [p.res, p.pop, p.age, p.got]), g.ents.filter((e) => !e.dead).length, g.ents.filter((e) => e.kind === 'unit' && !e.dead).reduce((x, e) => x + e.x * 3 + e.y * 7 + e.hp, 0)]) };
}

if (part === 'rival') {
  const [level = 'standard', seed = 3, T = { easy: 2000, standard: 1500, hard: 1200 }[level]] = args, r = match(+seed, +T, level), most = { easy: 1, standard: 2, hard: 4 }[level];
  for (const o of [0, 1]) console.log(o ? 'B' : 'A', JSON.stringify(r.sides[o]), 'most studies at once', r.most[o]);
  console.log(r.log.join(', '));
  ok(`${level}: the computer builds the Vidyapitha`, r.sides.some((s) => s.house || s.known.length)); ok('it studies', r.sides.some((s) => s.known.length >= 1));
  ok(`never more than ${most} at the same time`, Math.max(...r.most) <= most, String(r.most)); ok('and soldiers are still raised', r.sides.every((s) => s.raised >= 8 || s.army >= 6));
  ok('not all at once: it has not learnt everything', r.sides.every((s) => s.known.length < Object.keys(STUDIES).length));
  if (level === 'easy') ok('on Easy nothing is studied before minute 20', r.log.every((l) => parseInt(l) >= 1200));
  end();
}
if (part === 'gain') { // what the studies bring: the same match with the building for nobody, for A only, for B only. One match for each call (they are long): gain <seed> <seconds> none|A|B prints one line;
  // tools/tests/vidya_gain.py runs them all and sets the lines side by side.
  // With a step and a file the match is played in pieces of so many seconds and laid aside in the file between them (a loaded machine does not finish a whole one in the time a test may take).
  // The dice of a match taken up again are set by the seed and the hour, so the three matches of a seed stay comparable.
  const [seed = 3, T = 1300, who = 'none', step = 0, file = ''] = args, fs = await import('node:fs'), from = file && fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : null;
  const r = match(+seed, +step > 0 ? Math.min(+T, (from ? from.time : 0) + +step) : +T, 'standard', [who === 'A', who === 'B'], Game, AI, from);
  if (file && !r.over && r.g.time < +T - .02) { const s = JSON.parse(freeze(r.g, null)); s.luck = +seed * 1000 + Math.round(r.g.time); fs.writeFileSync(file, JSON.stringify({ time: r.g.time, text: JSON.stringify(s), ai: r.a.map((x) => x.save()), log: r.log })); console.log(JSON.stringify({ more: Math.round(r.g.time) })); process.exit(0); }
  if (file && fs.existsSync(file)) fs.unlinkSync(file);
  console.log(JSON.stringify({ seed: +seed, T: +T, who, over: r.over, sides: r.sides, first: r.log[0] || null }));
  process.exit(0);
}
if (part === 'same') {
  const [seed = 3, T = 900] = args, base = process.env.BASE; BUILDINGS.vidya.unseen = true; // nobody builds it
  const now = match(+seed, +T, 'standard');
  ok('nobody built it', now.sides.every((s) => !s.house && !s.known.length));
  const twice = match(+seed, +T, 'standard'); ok('the same seed gives the same match', now.mark === twice.mark);
  if (base) {
    const old = await import(base + '/js/game.js'), oldAi = await import(base + '/js/ai.js'), was = match(+seed, +T, 'standard', [true, true], old.Game, oldAi.AI);
    ok('and exactly the match of the game before the Vidyapitha: goods, people, ages, every soldier in his place', now.mark === was.mark, `gathered ${now.sides.map((s) => s.got)} against ${was.sides.map((s) => s.got)}, ages ${now.sides.map((s) => s.age)} against ${was.sides.map((s) => s.age)}`);
    for (const o of [0, 1]) ok(`side ${o ? 'B' : 'A'} gathers within 2 in a hundred of before (${now.sides[o].got} and ${was.sides[o].got}), same age`, Math.abs(now.sides[o].got / was.sides[o].got - 1) <= 0.02 && now.sides[o].age === was.sides[o].age);
  } else console.log('note: set BASE to a folder with the game as it was before, to compare with it');
  end();
}
