// node tools/tests/ages.mjs: what each age of the open match opens, what waits for a later one, that nothing is locked in the battles beyond what always was, and the prices
// node tools/tests/ages.mjs rival [way] [difficulty] [land] [seed] [until age]: the computer with this character on both sides until both have come to that age (3): no error, nobody stands still, elephants only from the Kila Age on
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { UNITS, BUILDINGS, BUILD_MENU, AGES, ageOf } from '../../js/data.js'; import { STUDIES, stateOf } from '../../js/vidya.js'; import { offers, IMPROVEMENTS } from '../../js/improve.js';
import { summon } from '../../js/campaigns.js'; import { LANDS_OF } from '../../js/single.js';
const [mode, ...rest] = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (yes ? '' : '  ' + more)); if (!yes) bad++; }, end = () => { console.log(bad ? bad + ' bad' : 'all well'); process.exit(bad ? 1 : 0); };

if (mode === 'rival') {
  const [way = 'even', difficulty = 'hard', land = 'godavari', seed = 3, until = 3] = rest, names = LANDS_OF[land][1].slice(0, 2).map((k) => k.name), t0 = Date.now();
  const g = new Game({ seed: +seed, size: 161, difficulty, age: 1, place: land, rules: { limit: 200, rich: false, names, flags: [], ways: [way, way] } }), a = [new AI(g, 0), new AI(g, 1)];
  const at = [{}, {}], first = [{}, {}], seen = new Set(), last = [0, 0], still = [0, 0], idle = [0, 0]; let early = '';
  while (!g.over && Date.now() - t0 < 100000 && !(g.players[0].age >= +until && g.players[1].age >= +until && g.time > Math.max(at[0][until], at[1][until]) + 240)) {
    g.tick(1 / 20); for (const x of a) x.update(1 / 20);
    for (const e of g.events) if (e.type === 'age') { at[e.owner][e.age] = Math.round(g.time); last[e.owner] = g.time; } g.events.length = 0;
    for (const e of g.ents) if (e.owner >= 0 && !seen.has(e.id)) { seen.add(e.id); if (g.time < 1) continue; last[e.owner] = g.time; first[e.owner][e.type] ??= Math.round(g.time); if (ageOf(e.def) > g.players[e.owner].age) early = `${e.type} in age ${g.players[e.owner].age}`; }
    for (const o of [0, 1]) if (g.time - last[o] > still[o]) { still[o] = g.time - last[o]; idle[o] = Math.round(g.time); }
  }
  for (const o of [0, 1]) console.log(`${way} ${difficulty} ${land} ${names[o]}: ages ${JSON.stringify(at[o])}, first`, ['barracks', 'range', 'stable', 'market', 'vidya', 'tower', 'siegeyard', 'elephantpen', 'swordsman', 'horseman', 'thrower', 'elephant'].map((k) => k + ' ' + (first[o][k] ?? '-')).join(', '), `; longest pause ${Math.round(still[o])} s, at ${idle[o]}`);
  ok(`${way}: nothing before its age`, !early, early); ok(`${way}: both came to age ${until} by ${Math.round(g.time)} s`, g.over || g.players.slice(0, 2).every((p) => p.age >= +until)); if (difficulty === 'hard') ok(`${way}: nobody stood still for four minutes`, Math.max(...still) < 240); end(); // a kingdom that saves for an age raises nobody for a while; Easy and Medium keep a small army on purpose (soft, follow): a pause between two men says nothing there
}

// ---- who belongs to which age
const WANT = {
  1: ['house', 'farm', 'mill', 'storehouse', 'dock', 'lookout', 'barracks', 'range', 'stable', 'town', 'fence', 'fence_gate_x', 'spearman', 'archer', 'javelin', 'scout', 'chariot'],
  2: ['ram', 'market', 'tower', 'wall', 'gate_x', 'gate_y', 'vidya', 'siegeyard', 'smithy', 'swordsman', 'horseman', 'longbowman', 'mahashila', 'rathamusala', 'thrower'],
  3: ['fort', 'arogya', 'vaidya', 'elephantpen', 'elephant', 'guardsman', 'rajput', 'cholaguard', 'khandait', 'wonder'],
  4: ['warelephant', 'matchlockman', 'pattabaz', 'savar', 'cannon', 'malik', 'ownmavala', 'ownmaratha', 'ownafghan', 'ownmalwa', 'owngujarat', 'ownmewati', 'owncamelgun'],
}, STUDY = { 2: 'physician drums ghati reach1 ranks horsecare scouts measures geometry calendar', 3: 'reach2 surgeons elephantcare siege fort roads lead', 4: 'herbs volley muster slits mail founding' };
for (const n in WANT) for (const k of WANT[n]) { const d = BUILDINGS[k] || UNITS[k]; if (!d) { console.log('     there is no', k); continue; } if (ageOf(d) !== +n) ok(`${k} belongs to age ${n}`, false, 'it is ' + ageOf(d)); }
for (const n in STUDY) for (const k of STUDY[n].split(' ')) if (STUDIES[k].age !== +n) ok(`study ${k} belongs to age ${n}`, false);
ok('every study is in the list, and needs nothing of a later age', Object.values(STUDY).join(' ').split(' ').length === Object.keys(STUDIES).length && Object.values(STUDIES).every((s) => !s.needs || STUDIES[s.needs].age <= s.age));
ok('every age opens something', [2, 3, 4].every((n) => BUILD_MENU.some((k) => ageOf(BUILDINGS[k]) === n) && Object.values(STUDIES).some((s) => s.age === n)));
for (const [n, d] of Object.entries(AGES)) if (d.desc) { const says = d.desc.split('New: ')[1]; for (const k of Object.keys(UNITS).filter((q) => says.replace(/\.$/, '').split(', ').includes(UNITS[q].name) && !UNITS[q].hero && Object.values(BUILDINGS).some((b) => (b.trains || []).includes(q)))) ok(`the text of the ${d.name} speaks true of ${UNITS[k].name}`, ageOf(UNITS[k]) === +n); }

// ---- an open match, age by age
BUILDINGS.fort.unseen = false; // as in the game, once its pictures are there (js/sprites.js)
const start = (age) => { const g = new Game({ seed: 5, size: 161, difficulty: 'standard', age }); g.revealAll?.(); return g; }, rich = (g) => { for (const r in g.players[0].res) g.players[0].res[r] = 90000; }, HOUSES = ['barracks', 'range', 'stable', 'elephantpen', 'siegeyard'];
const spot = (g, type) => { const s = g.map.starts[0]; for (let r = 6; r < 60; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r && g.canPlace(0, type, Math.round(s.x) + i, Math.round(s.y) + j)) return [Math.round(s.x) + i, Math.round(s.y) + j]; };
const build = (g, type) => { const at = spot(g, type); return g.placeBuilding(0, type, ...(at || [9, 9])); };
for (const age of [1, 2, 3, 4]) {
  const g = start(age); rich(g); g.players[0].popCap = 200; const wrong = [];
  for (const k of [...BUILD_MENU].reverse()) { if (['malik', 'dock', 'vidya', 'town'].includes(k)) continue; const r = build(g, k), shut = typeof r === 'string'; if (shut !== (ageOf(BUILDINGS[k]) > age) || (shut && !/^Needs the /.test(r))) wrong.push(k + ': ' + (shut ? r : 'built')); }
  ok(`who begins in the ${AGES[age].name} may build all up to it and nothing later`, !wrong.length, wrong.join('; '));
  for (const h of HOUSES) { const b = g.addBuilding(h, 0, ...spot(g, h), true), can = g.trains(b), shut = g.shut(b), all = b.def.trains.filter((t) => !UNITS[t].own && !(UNITS[t].until < age)); if (can.length + shut.length !== all.length || can.some((t) => shut.includes(t))) ok(`${h}: open and shut are the whole list`, false, can + ' | ' + shut); for (const t of shut) if (!/^Needs the /.test(g.cmdTrain(b, t))) ok(`${t} is refused`, false); }
}
{ const g = start(1); rich(g); g.addBuilding('barracks', 0, ...spot(g, 'barracks'), true); ok('a barracks alone does not bring the Nagar Age', !g.readyToAdvance(0)); g.addBuilding('range', 0, ...spot(g, 'range'), true); ok('with an archery yard it does', g.readyToAdvance(0) && !g.cmdTrain(g.ents.find((e) => e.type === 'town' && e.owner === 0), 'age2')); }
{ const g = start(1); rich(g); const b = g.addBuilding('elephantpen', 0, ...spot(g, 'elephantpen'), true); b.queue.push({ type: 'elephant', t: 0 }); g.players[0].popCap = 60; for (let t = 0; t < 60 * 30; t++) g.tick(1 / 30); ok('an older save finishes the elephant it had begun', g.ents.some((e) => e.type === 'elephant' && e.owner === 0)); const w = g.addBuilding('wall', 0, ...spot(g, 'wall'), true); ok('and keeps walls that stand', !w.dead); ok('improvements of the next age are named for the menu', offers(g, g.addBuilding('smithy', 0, ...spot(g, 'smithy'), true), true).includes('wootz')); }

// ---- the battles: as before the ages were set in order
for (const [id, trains] of [['hydaspes', { elephantpen: 'elephant', barracks: 'spearman,swordsman', stable: 'scout,horseman,chariot' }], ['kalinga', { elephantpen: 'elephant,warelephant', barracks: 'spearman,swordsman,guardsman', stable: 'scout,horseman,chariot' }]]) {
  await summon(id); const g = new Game({ seed: 1, mission: id }), said = []; rich(g); for (const h in trains) { const got = g.trains({ type: h, def: BUILDINGS[h], owner: 0 }).join(); if (got !== trains[h]) said.push(h + ': ' + got); if (g.shut({ type: h, def: BUILDINGS[h], owner: 0 }).length) said.push(h + ' shows locks'); }
  for (const k of ['market', 'tower', 'wall', 'gate_x', 'elephantpen']) { const r = g.placeBuilding(0, k, 1, 1); if (/^Opens/.test(r)) said.push(k + ': ' + r); }
  ok(`${id}: nothing is locked that was not`, !said.length, said.join('; '));
}

// ---- prices
const sum = (d) => Object.values(d.cost).reduce((a, v) => a + v, 0), P = (k) => sum(UNITS[k]);
ok('an elephant costs two and a half to three horsemen', P('elephant') / P('horseman') >= 2.5 && P('elephant') / P('horseman') <= 3, P('elephant') / P('horseman'));
ok('dearer from age to age in each house', [['spearman', 'swordsman', 'guardsman'], ['archer', 'longbowman'], ['scout', 'horseman', 'rajput', 'savar'], ['elephant', 'warelephant'], ['thrower', 'cannon']].every((r) => r.every((k, n) => !n || P(k) > P(r[n - 1]))));
ok('people eat, engines are of wood', HOUSES.flatMap((h) => BUILDINGS[h].trains).every((k) => UNITS[k].cost.food && (UNITS[k].cls !== 'gun' || UNITS[k].cost.wood >= 100)));
ok('studies grow dearer', [2, 3, 4].map((n) => { const l = Object.values(STUDIES).filter((s) => s.age === n); return l.reduce((a, s) => a + sum(s), 0) / l.length; }).every((v, n, l) => !n || v > l[n - 1]));
end();
