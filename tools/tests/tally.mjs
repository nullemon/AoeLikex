// Is what the page of statistics says true? Two computer players fight an open match; everything is counted a second time from outside, by watching the game, and compared.
// Then the match is saved, opened and played on, and an older save without numbers is opened. node tools/tests/tally.mjs [seconds of game time, 900] [seeds, 1]
import { Game } from '../../js/game.js';
import { AI } from '../../js/ai.js';
import { freeze, thaw } from '../../js/save.js';
import { sum, soldier } from '../../js/tally.js';

const LONG = +process.argv[2] || 900, SEEDS = +process.argv[3] || 1; let bad = 0, spent = 0;
const is = (what, a, b) => { const x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) { bad++; console.log(`FAIL ${what}: told ${x}, seen ${y}`); } };
const sorted = (o) => Object.fromEntries(Object.entries(o).filter((e) => e[1] && e[0] !== 'caravan').sort()); // a caravan that goes home for good is not lost
for (let seed = 1; seed <= SEEDS; seed++) {
  let g = new Game({ seed, size: 100, difficulty: 'hard', age: 2 }), ais = [new AI(g, 0), new AI(g, 1)];
  const born = () => ({ came: {}, lost: {}, gone: {}, raised: {}, got: { food: 0, wood: 0, stone: 0, iron: 0 }, army: 0, folk: 0, fields: 0 }), S = [born(), born()], plus = (o, k) => { o[k] = (o[k] || 0) + 1; };
  const all = () => g.ents.flatMap((e) => [e, ...(e.guests || [])]).filter((e) => e.kind === 'unit' || e.kind === 'building'), known = new Map(), bare = (e) => e.def.line || e.def.door || e.type === 'wall' || e.def.passive;
  const look = (first) => {
    const now = new Set(); for (const e of all()) { if (e.dead) continue; now.add(e.id); const k = known.get(e.id); if (!k) { known.set(e.id, { e, built: e.built }); if (e.kind === 'unit') plus(S[e.owner].came, e.type); } else if (e.kind === 'building' && e.built && !k.built) { k.built = true; if (e.type === 'farm') S[e.owner].fields++; else if (!bare(e)) plus(S[e.owner].raised, e.type); } }
    for (const [id, k] of known) if (!now.has(id)) { known.delete(id); if (k.e.def.caravan && k.e.hp > 0) continue; /* robbed, not killed: the oxen run off and the driver walks home (js/trade.js) */ if (k.e.kind === 'unit') plus(S[k.e.owner].lost, k.e.type); else if (k.e.type !== 'farm' && !bare(k.e)) plus(S[k.e.owner].gone, k.e.type); }
  };
  const compare = (name) => {
    look(); g.tally.sides.forEach((s, n) => { for (const k of ['came', 'lost', 'gone', 'raised']) is(`${name} side ${n} ${k}`, sorted(s[k]), sorted(S[n][k])); is(`${name} side ${n} fields`, s.fields, S[n].fields); is(`${name} side ${n} army at most`, s.army, S[n].army); is(`${name} side ${n} villagers at most`, s.folk, S[n].folk);
      is(`${name} side ${n} age`, s.ages.at(-1)[0], g.players[n].age); is(`${name} side ${n} learned`, s.learned.map((q) => q[0]), g.players[n].known || []);
      const T = g.tally.sides[1 - n]; for (const k in s.lost) if ((T.beat[k] || 0) > s.lost[k]) is('more beaten than lost: ' + k, T.beat[k], s.lost[k]); if (s.people.length > 180) is('too many marks', s.people.length, 180); });
  };
  const run = (until) => { while (g.time < until && !g.over) { const due = g.checkT - 1 / 30 <= 0; const t0 = performance.now(); g.tick(1 / 30); spent += performance.now() - t0; if (due) g.tally.sides.forEach((s, n) => { const L = all().filter((e) => e.kind === 'unit' && e.owner === n && !e.dead); S[n].army = Math.max(S[n].army, L.filter((u) => soldier(u) && !u.fled).length); S[n].folk = Math.max(S[n].folk, L.filter((u) => u.def.cls === 'villager').length); }); look(); for (const a of ais) a.update(1 / 30); g.events.length = 0; } };
  look(); run(LONG / 2); compare('first half');
  const text = freeze(g, ais[1]), back = thaw(text); is('saved and opened', back.game.tally, JSON.parse(text).tally);
  const old = JSON.parse(text); delete old.tally; const o = thaw(JSON.stringify(old)).game; is('older save: counted from', Math.round(o.tally.from), Math.round(g.time)); is('older save: age', o.tally.sides[0].ages[0][0], g.players[0].age); for (let k = 0; k < 60; k++) o.tick(1 / 30);
  run(LONG); compare('second half');
  console.log(`seed ${seed}: ${Math.round(g.time)} s, ${g.over || 'not over'}; the numbers take ${Math.round(JSON.stringify(g.tally).length / 1024)} KB of the save`);
  g.tally.sides.forEach((s, n) => console.log(`  side ${n}: came ${sum(s.came)}, lost ${sum(s.lost)}, beat ${sum(s.beat)}, raised ${sum(s.raised)}, razed ${sum(s.razed)}, learned ${s.learned.length}, age ${s.ages.at(-1)}, army ${s.army}, marks ${s.people.length}`));
}
console.log(bad ? `${bad} WRONG` : 'all numbers true'); process.exit(bad ? 1 : 0);
