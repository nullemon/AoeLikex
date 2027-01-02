// The rival's army through a whole match, dealt as the menu deals it (chance chooses land, kingdoms and character unless WAY is set; limit 200).
//   node tools/tests/army.mjs <easy|standard|hard> <player> <size 161|188|219> <seed ...>      (MINUTES=60, EVERY=5, WAY=even, LIMIT=200, JSON=<file>: one line of numbers for each match)
// player: idle, newcomer, ordinary, able, good (levels_play.mjs: they march), or settler / slowsettler: an ordinary or a newcomer who builds a town and an army and never marches, as many people play;
// late: the ordinary one who marches for the first time at minute 50.
// Every EVERY minutes: soldiers+villagers=people (age) of both sides, and what held the rival's army back in the minutes between (a look every 2 s, in per cent):
//   men: it has as many soldiers as it allows itself; people: as many people as it allows itself; tired: it raises nobody by rule; houses: no room; dear: it could, but has not the goods; free: it was raising or had just raised somebody
import { appendFileSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { rivalsOf } from '../../js/ai.js'; import { ASK, deal } from '../../js/single.js'; import { Person, KINDS } from './levels_play.mjs';
KINDS.settler = { ...KINDS.ordinary, firstAttack: 1e9, last: 1e9 }; KINDS.slowsettler = { ...KINDS.newcomer, firstAttack: 1e9, last: 1e9 }; KINDS.late = { ...KINDS.ordinary, firstAttack: 3000, last: 3000 };
const [level, kind, size, ...seeds] = process.argv.slice(2), T = 60 * +(process.env.MINUTES || 60), EVERY = 60 * +(process.env.EVERY || 5), min = (s) => (s ? (s / 60).toFixed(1) : '-');
const soldier = (e) => e.type !== 'villager' && !e.def.boat && !e.def.heals && !e.def.caravan;
for (const seed of seeds.map(Number)) {
  const ask = ASK(); ask.limit = +(process.env.LIMIT || 200); if (process.env.WAY) ask.foes[0].way = process.env.WAY; const lot = deal(ask, 1, seed * 7919 + 13, null), g = new Game({ seed: seed * 7919 + 13, size: +size, difficulty: level, age: 1, place: lot.place, rules: lot.rules });
  const ai = rivalsOf(g), me = kind === 'idle' ? null : new Person(g, kind), rows = [], marches = []; let n = 0, next = EVERY, last = 0, why = {}, fault = '', made = [0, 0]; const t0 = Date.now(), seen = new Set(g.ents.map((e) => e.id));
  const count = () => { const c = [[0, 0], [0, 0]]; for (const e of g.active) if (!e.dead && e.kind === 'unit' && e.owner >= 0) { if (e.type === 'villager') c[e.owner][1]++; else if (soldier(e)) c[e.owner][0]++; if (!seen.has(e.id)) { seen.add(e.id); if (soldier(e)) made[e.owner]++; } } return c; };
  const look = (c) => {
    const p = g.players[1], men = c[1][0], a = ai, most = (a.soft ? a.soft.army + a.answers(0.7) : (a.target() ? a.waveMost : a.wave) + a.cfg.spare + (a.great && a.cfg.more || 0) + a.ward('men')), makers = g.active.filter((b) => b.owner === 1 && b.kind === 'building' && b.built && !b.dead && b.def.trains && b.type !== 'town' && !b.def.wharf && !b.def.cares);
    const k = a.tired ? 'tired' : men >= most ? 'men' : p.pop >= a.people ? 'people' : p.pop >= p.popCap ? 'houses' : makers.some((b) => b.queue.length) || g.time < (a.nextMan || 0) ? 'free' : makers.length ? 'dear' : 'no yard'; why[k] = (why[k] || 0) + 1; return most;
  };
  try { while (g.time < T && !g.over) {
    g.tick(1 / 20); if (me) me.update(1 / 20); ai.update(1 / 20); g.events.length = 0;
    if (ai.attackers.size && ai.lastAttack !== last) { last = ai.lastAttack; marches.push(`${Math.round(g.time / 60)}:${ai.attackers.size}`); }
    if (++n % 40) continue; const c = count(), most = look(c);
    if (g.time >= next || g.over) { const sum = Object.values(why).reduce((a, b) => a + b, 0); rows.push({ t: Math.round(g.time / 60), men: [c[0][0], c[1][0]], vills: [c[0][1], c[1][1]], pop: g.players.map((p) => p.pop), age: g.players.map((p) => p.age), made: [...made], lost: [g.stats[0].lost, g.stats[1].lost], most, people: Math.round(ai.people), cap: g.players[1].popCap, goods: Object.values(g.players[1].res).map(Math.round), why: Object.fromEntries(Object.entries(why).map(([k, v]) => [k, Math.round(v / sum * 100)])) }); why = {}; next += EVERY; }
  } } catch (e) { fault = ' FAULT ' + e.stack.split('\n').slice(0, 4).join(' | '); }
  const res = g.over === 'victory' ? 'player won' : g.over === 'defeat' ? 'player lost' : 'open', head = `${level} ${kind} size ${size} seed ${seed} ${lot.place} ${lot.rules.ways[1]}: ${res} ${min(g.time)}; killed ${g.stats[0].killed} lost ${g.stats[0].lost} razed ${g.stats[0].razed} houses lost ${g.stats[1].razed}; new towns ${g.again || 0}; marches ${marches.join(' ')}; ${((Date.now() - t0) / 1000).toFixed(0)} s${fault}`;
  console.log([head, ...(process.env.QUIET ? [] : rows.map((r) => `  ${String(r.t).padStart(3)} min | player ${r.men[0]}+${r.vills[0]}=${r.pop[0]} (${r.age[0]}) | rival ${r.men[1]}+${r.vills[1]}=${r.pop[1]} (${r.age[1]}) | raised ${r.made.join(':')} lost ${r.lost.join(':')} | may have ${r.most} men, ${r.people} people, houses ${r.cap} | goods ${r.goods} | ${Object.entries(r.why).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}%`).join(' ')}`))].join('\n'));
  if (process.env.JSON) appendFileSync(process.env.JSON, JSON.stringify({ level, kind, size: +size, seed, land: lot.place, way: lot.rules.ways[1], res, end: +min(g.time), rows, marches, stats: g.stats.slice(0, 2).map((s) => [s.killed, s.lost, s.razed]) }) + '\n');
}
