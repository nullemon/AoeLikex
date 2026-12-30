// The balance of open matches, dealt as the menu deals them: chance chooses land, kingdoms and the opponent's character, limit 200, the middle size (js/single.js deal). levels_play.mjs alone plays without
// these rules, as only very old saves do.   node tools/tests/balance.mjs <easy|standard|hard> <idle|newcomer|ordinary|able|good> <seed ...>   (MINUTES=80, LOUD=1, WAY=raider ..., ONLINE=1: the new things whose pictures are still missing do not exist)
// new towns: when a prince founded another town after the rival's had fallen (js/again.js); the first of these is when the rival's own town fell.
import { Game } from '../../js/game.js'; import { rivalsOf } from '../../js/ai.js'; import { ASK, deal } from '../../js/single.js'; import { Person } from './levels_play.mjs'; import { UNITS, BUILDINGS } from '../../js/data.js';
import { IMPROVEMENTS } from '../../js/improve.js';
if (process.env.ONLINE) { for (const k of ['smithy', 'arogya', 'sarai', 'fence', 'fort']) if (BUILDINGS[k]) BUILDINGS[k].unseen = true; for (const k of ['javelin', 'vaidya', 'ram', 'caravan']) if (UNITS[k]) UNITS[k].unseen = true; for (const m of Object.values(IMPROVEMENTS)) if (m.pic) m.unseen = true; }
const [level, kind, ...seeds] = process.argv.slice(2), T = 60 * +(process.env.MINUTES || 80), min = (s) => (s ? (s / 60).toFixed(1) : '-');
for (const seed of seeds.map(Number)) {
  const ask = ASK(); if (process.env.WAY) ask.foes[0].way = process.env.WAY; const lot = deal(ask, 1, seed * 7919 + 13, null), g = new Game({ seed: seed * 7919 + 13, size: 188, difficulty: level, age: 1, place: lot.place, rules: lot.rules });
  const ai = rivalsOf(g), me = kind === 'idle' ? null : new Person(g, kind), t0 = Date.now(), ages = [{}, {}], hurt = [0, 0], most = [0, 0], marches = [], fell = []; let n = 0, last = 0, fault = '';
  try { while (g.time < T && !g.over) {
    g.tick(1 / 20); if (me) me.update(1 / 20); ai.update(1 / 20); for (const e of g.events) if (e.type === 'age') ages[e.owner][e.age] = g.time; else if (e.type === 'say' && e.text.startsWith('The old town has fallen')) fell.push(min(g.time)); g.events.length = 0;
    if (ai.attackers.size && ai.lastAttack !== last) { last = ai.lastAttack; marches.push(`${Math.round(g.time / 60)}:${ai.attackers.size}`); }
    if (++n % 40) continue; const c = [[0, 0], [0, 0]]; for (const e of g.ents) if (!e.dead && e.kind === 'unit' && e.owner >= 0) c[e.owner][e.type === 'villager' ? 0 : 1]++;
    for (const o of [0, 1]) { most[o] = Math.max(most[o], c[o][1]); if (!hurt[o] && g.ents.some((e) => e.owner === o && e.kind === 'building' && e.lastHit)) hurt[o] = g.time; }
    if (process.env.LOUD && n % 4800 === 0) console.log(`  ${Math.round(g.time / 60)} min: people ${c[0]} : ${c[1]}; age ${g.players.map((p) => p.age).join(':')}; goods ${[0, 1].map((o) => Object.values(g.players[o].res).map(Math.round)).join(' : ')}; buildings ${[0, 1].map((o) => g.ents.filter((e) => e.kind === 'building' && e.owner === o && !e.dead && !e.def.passive && e.type !== 'farm').length).join(':')}; killed ${g.stats[0].killed} lost ${g.stats[0].lost} razed ${g.stats[0].razed}`);
  } } catch (e) { fault = ' FAULT ' + e.stack.split('\n').slice(0, 3).join(' | '); }
  const res = g.over === 'victory' ? 'won ' : g.over === 'defeat' ? 'lost' : 'open';
  console.log(`${level} ${kind} ${seed} ${lot.place} ${lot.rules.ways[1]}: ${res} ${min(g.time)}; ages ${[2, 3, 4].map((a) => min(ages[0][a])).join(' ')} : ${[2, 3, 4].map((a) => min(ages[1][a])).join(' ')}; hurt ${min(hurt[0])} : ${min(hurt[1])}; new towns ${fell.join(' ') || '-'}; soldiers ${most.join(':')}; killed ${g.stats[0].killed} lost ${g.stats[0].lost} razed ${g.stats[0].razed}; marches ${marches.join(' ')}; ${((Date.now() - t0) / 1000).toFixed(0)} s${fault}`);
}
