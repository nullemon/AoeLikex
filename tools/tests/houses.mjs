// node tools/tests/houses.mjs: every kind of soldier has a house of its own: who trains what in which age, the Siege Yard, the kingdoms' own soldiers, older saved games, battles.
// node tools/tests/houses.mjs fights [kind ...]: the own soldiers against the common ones, for the same worth of goods
// node tools/tests/houses.mjs ai <age> <seconds> [land] [seed] [difficulty] [name name]: computer against computer; siege yards built, engines and own soldiers raised (PLAIN=1: the open match without the choices of Single Player; WAYS=horse,elephant: characters)
// node tools/tests/houses.mjs table: house, age and soldiers as a table
import { readFileSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { UNITS, BUILDINGS, BUILD_MENU } from '../../js/data.js'; import { KINGDOMS, barred } from '../../js/kingdoms.js';
import { LANDS_OF, allOf } from '../../js/single.js'; import { REALMS } from '../../js/data.js'; import { offers } from '../../js/improve.js'; import { freeze, thaw } from '../../js/save.js'; import { summon } from '../../js/campaigns.js';
const [mode, ...rest] = process.argv.slice(2), HOUSES = ['barracks', 'range', 'stable', 'elephantpen', 'siegeyard']; let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) bad++; };
const pics = JSON.parse(readFileSync(new URL('../../assets/sprites/manifest.json', import.meta.url))).units, OWN = Object.keys(UNITS).filter((k) => UNITS[k].own && !UNITS[k].boat);
for (const k of OWN) UNITS[k].unseen = !pics[k] && !(UNITS[k].lent && pics[UNITS[k].art]); // as js/sprites.js does in the browser
const rulesOf = (names, ways = [null, 'even']) => ({ limit: 200, rich: false, names, flags: [], ways }), start = (age, names, more = {}) => new Game({ seed: 7, size: 161, difficulty: 'standard', age, rules: rulesOf(names), ...more });
const spot = (g, size, x, y) => { for (let r = 5; r < 50; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r && g.map.areaFree(Math.round(x) + i - 1, Math.round(y) + j - 1, size + 2)) return [Math.round(x) + i, Math.round(y) + j]; };
const put = (g, type, o) => { const s = g.map.starts[o]; return g.addBuilding(type, o, ...spot(g, BUILDINGS[type].size, s.x, s.y), true); };

if (mode === 'ai') {
  const [age, T, land = 'godavari', seed = 3, difficulty = 'standard', ...names] = rest, two = names.length ? names : LANDS_OF[land][age].slice(0, 2).map((k) => k.name);
  const g = new Game({ seed: +seed, size: 161, difficulty, age: +age, place: land, rules: process.env.PLAIN ? null : rulesOf(two, process.env.WAYS ? process.env.WAYS.split(',') : ['even', 'even']) }), a = [new AI(g, 0), new AI(g, 1)], yard = [0, 0], came = [{}, {}], seen = new Set(); let t0 = Date.now();
  while (g.time < +T && !g.over && Date.now() - t0 < 92000) { g.tick(1 / 30); for (const x of a) x.update(1 / 30); g.events.length = 0; for (const e of g.ents) if (!seen.has(e.id)) { if (e.kind === 'unit') { seen.add(e.id); came[e.owner][e.type] = (came[e.owner][e.type] || 0) + 1; } else if (e.type === 'siegeyard' && e.built) { seen.add(e.id); yard[e.owner] ||= Math.round(g.time); } else if (e.kind === 'node') seen.add(e.id); } }
  console.log(`began in age ${age}, ${land}, ${g.players.slice(0, 2).map((p) => p.realm).join(' against ')}, ${difficulty}: game time ${g.time | 0} s, over ${g.over}, ages now ${g.players.map((p) => p.age)}, siege yard built at ${yard}`); for (const o of [0, 1]) console.log('  ' + g.players[o].realm + ': ' + Object.entries(came[o]).map(([k, n]) => k + ' ' + n).join(', '));
  process.exit(0);
}
if (mode === 'table') { for (const h of HOUSES) for (const age of [1, 2, 3, 4]) console.log(h, age, (BUILDINGS[h].trains || []).filter((t) => (UNITS[t].age || 1) <= age && age <= (UNITS[t].until || 4)).map((t) => UNITS[t].name + (UNITS[t].own ? ' (' + Object.keys(KINGDOMS).filter((n) => KINGDOMS[n].includes(t)).join(', ') + ')' : '')).join('; ')); process.exit(0); }

// ---- the houses
const home = (k) => HOUSES.filter((h) => BUILDINGS[h].trains.includes(k)), fits = { inf: 'barracks', cav: 'stable', chariot: 'stable', elephant: 'elephantpen', gun: 'siegeyard' };
for (const h of HOUSES) for (const k of BUILDINGS[h].trains) { const d = UNITS[k], want = fits[d.cls] || (d.projectile === 'ball' ? (d.pop > 1 ? 'siegeyard' : 'barracks') : 'range'); if (!d || home(k).length !== 1 || h !== want) ok(`${k} is trained in ${home(k)}, should be ${want}`, false); }
ok('every kind has one house, the one where it belongs', !bad); ok('the Siege Yard is in the building menu', BUILD_MENU.includes('siegeyard') && BUILDINGS.siegeyard.age === 2);
// ---- the kingdoms
const names = new Set([1, 2, 3, 4].flatMap((a) => [...allOf(a).map((k) => k.name), ...REALMS[a].slice(2)])), lost = Object.keys(KINGDOMS).filter((k) => !names.has(k)), idle = OWN.filter((k) => !UNITS[k].unseen && !Object.values(KINGDOMS).some((l) => l.includes(k)));
ok('every kingdom of the list stands in an open match ' + lost, !lost.length); ok('every own soldier has a kingdom ' + idle, !idle.length); ok('all of them have their pictures', OWN.every((k) => !UNITS[k].unseen));
ok('no kingdom has more than two of its own beside a great gun', Object.values(KINGDOMS).every((l) => l.filter((k) => UNITS[k]).length <= 2)); ok('no soldiers of invaders among them', !OWN.some((k) => /ghurid|companion|phalan|mongol/.test(k + UNITS[k].art + UNITS[k].name)));
for (const k of OWN) { const d = UNITS[k], b = d.brief || ''; if (!(d.time > 5 && Object.values(d.cost).reduce((x, y) => x + y, 0) > 60 && b.length > 10 && b.length < 53 && d.desc.length < 185)) ok(k + ': cost, time or words', false); }
for (const [n, age] of [['Mewar', 4], ['Ahmadnagar', 4], ['Mughal Empire', 4], ['Magadha', 2], ['Chola', 2]]) { const g = start(age, [n, 'Kosala']); console.log('     ' + n + ', age ' + age + ': ' + HOUSES.map((h) => h + ' [' + g.trains({ type: h, def: BUILDINGS[h], owner: 0 }).join(' ') + ']').join(' ')); }
{ const g = start(1, ['Chola', 'Kosala']), s = g.map.starts[0]; for (const r in g.players[0].res) g.players[0].res[r] = 9000; const at = spot(g, 4, s.x, s.y);
  ok('no Siege Yard in the Gram Age: ' + g.placeBuilding(0, 'siegeyard', ...at, []), typeof g.placeBuilding(0, 'siegeyard', ...at, []) === 'string'); g.enterAge(0, 2); const b = put(g, 'siegeyard', 0); ok('from the Nagar Age on it trains the Stone Thrower', !g.cmdTrain(b, 'thrower') && /no /.test(g.cmdTrain(b, 'mahashila')) && /Opens in the/.test(g.cmdTrain(b, 'cannon')));
  for (let i = 0; i < 30 * 50; i++) { g.tick(1 / 30); g.events.length = 0; } ok('and he comes out', g.ents.some((e) => e.type === 'thrower' && e.owner === 0)); g.enterAge(0, 3); g.enterAge(0, 4); ok('the wheels of the cannon are bought there, the armour with the elephants', offers(g, b).join() === 'carriage' && offers(g, put(g, 'elephantpen', 0)).join() === 'armour'); }
{ // an older saved game: an elephant yard with engines and the wheels in its queue
  const g = start(4, ['Chola', 'Kosala']), b = put(g, 'elephantpen', 0); b.queue.push({ type: 'cannon', t: 0 }, { type: 'thrower', t: 0 }, { type: 'carriage', t: 0 }); g.players[0].popCap = 90; const h = thaw(freeze(g, null)).game; for (let i = 0; i < 30 * 160; i++) { h.tick(1 / 30); h.events.length = 0; }
  ok('an older saved game: what was begun in the elephant yard is finished there', h.ents.some((e) => e.type === 'cannon') && h.ents.some((e) => e.type === 'thrower') && h.players[0].known?.includes('carriage')); }
for (const id of ['kalinga', 'pataliputra', 'haldighati']) { await summon(id); const g = new Game({ seed: 1, difficulty: 'standard', mission: id }); ok(`no Siege Yard and no own soldiers in a battle but those it names itself (${id})`, barred(g, 0, 'siegeyard') === 'Not in this battle' && !HOUSES.some((h) => g.trains({ type: h, def: BUILDINGS[h], owner: 0 }).some((t) => UNITS[t].own && !Object.values(g.mission.raises || {}).flat().includes(t)))); }
if (mode === 'fights') { //  about the same worth on both sides, on open ground. Of several starts, who has how much left
const worth = (k) => Object.entries(UNITS[k].cost).reduce((s, [r, n]) => s + n * (r === 'iron' ? 1.3 : 1), 0);
function fight(a, b, seed) {
  const g = start(4, ['Chola', 'Kosala'], { seed }), s = g.map.starts[0]; for (const u of [...g.ents]) if (u.kind !== 'building' && !u.dead && u.kind !== 'node') g.kill(u);
  const [x, y] = spot(g, 14, (s.x + g.map.starts[1].x) / 2, (s.y + g.map.starts[1].y) / 2), W = 1500, men = (k, o, dy) => Array.from({ length: Math.round(W / worth(k)) }, (_, n) => g.addUnit(k, o, x + 1 + (n % 12), y + dy + Math.floor(n / 12) * (o ? 1 : -1)));
  const A = men(a, 0, 3), B = men(b, 1, 11), v = (l) => l.filter((u) => !u.dead).reduce((q, u) => q + u.hp / u.maxHp, 0) / l.length; g.cmdMove(A, x + 6, y + 9, true); g.cmdMove(B, x + 6, y + 5, true); for (let i = 0; i < 30 * 90 && v(A) && v(B); i++) { g.tick(1 / 30); g.events.length = 0; } return v(A) - v(B);
}
const mean = (a, b) => [1, 2, 3].reduce((s, n) => s + fight(a, b, n), 0) / 3, foes = ['cholaguard', 'guardsman', 'archer', 'rajput', 'savar', 'matchlockman'];
console.log('     same worth, 1 = wins unhurt, -1 = all lost'.padEnd(52) + foes.map((f) => f.padStart(13)).join(''));
for (const k of rest.length ? rest : ['rajput', 'savar', 'guardsman', 'swordsman', 'matchlockman', ...OWN.filter((q) => (UNITS[q].age || 1) > 2 || q === 'longbowman')]) if (UNITS[k].cls !== 'gun') console.log('     ' + k.padEnd(47) + foes.map((f) => (f === k ? '-' : mean(k, f).toFixed(2)).padStart(13)).join(''));
}
console.log(bad ? bad + ' bad' : 'all well'); process.exit(bad ? 1 : 0);
