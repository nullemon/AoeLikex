// Single Player (js/single.js, js/rivals.js). Run from the root of the game:
//   node tools/tests/single.mjs                                              the quick checks, about a minute: lists, dice, limits, stores, saving
//   node tools/tests/single.mjs play <level> <way|even> <limit> <land> <seed ...>   the newcomer of levels_play.mjs against one character     (KIND=ordinary SIZE=188 MINUTES=60 AGE=1 RICH=)
//   node tools/tests/single.mjs idle <level> <way|even> <limit> <land> <seed ...>   nobody gives an order: it must never be won
//   node tools/tests/single.mjs grow <level> <way|even> <limit> <land> <seed ...>   two computers: people every five minutes, and why they stop growing
//   node tools/tests/single.mjs own                                           two and four kingdoms on a map of the player's own
//   node tools/tests/single.mjs speed <limit> [size]                          how long a step takes with both kingdoms full, groups of 60 on the move, and in a great fight
//   node tools/tests/single_course.mjs <folder of a game> <seconds> <part> <parts>   the course of all battles as numbers: the same before and after means nothing changed
import { Game } from '../../js/game.js'; import { AI, rivalsOf } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js';
import { UNITS, START_RES } from '../../js/data.js'; import { NAMES, REGIONS } from '../../js/regions.js';
import { ASK, LIMITS, MOST, mostOn, LANDS_OF, STORES, PART, kingdomsOf, landsFor, tidy, deal } from '../../js/single.js'; import { WAYS, manner } from '../../js/rivals.js';
const [mode, ...rest] = process.argv.slice(2), size = +(process.env.SIZE || 188), min = (s) => (s / 60).toFixed(1); let bad = 0;
const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) { bad++; process.exitCode = 1; } };
const rulesOf = (land, limit, ways, more = {}) => ({ limit: +limit, rich: false, names: LANDS_OF[land][more.age || 1].slice(0, ways.length + 1).map((k) => k.name), flags: [], ways: [null, ...ways], ...more });
const count = (g, o) => { let v = 0, s = 0; for (const e of g.ents) if (e.owner === o && !e.dead) { const add = (u) => (u.type === 'villager' ? v++ : s++); if (e.kind === 'unit') add(e); for (const u of e.guests || []) add(u); } return [v, s]; };

if (!mode) {
  for (const land of NAMES) for (const age of [1, 2, 3, 4]) { const l = kingdomsOf(land, age), t = REGIONS[land].tale[age]; if (l.length < 4 || l[0].name !== t[2] || l[1].name !== t[3] || new Set(l.map((k) => k.name)).size !== l.length || l.some((k) => !k.seat)) ok(`${land} ${age}: four kingdoms at least, the known pair first, no name twice`, false); }
  ok('every land has four to six kingdoms in every age', !bad);
  const seen = new Set(), ways = new Set(); let twice = 0, wrong = 0;
  for (let seed = 1; seed < 3000; seed++) { const n = 1 + seed % 3, ask = { ...ASK(), foes: Array.from({ length: n }, () => ({ name: null, way: null, ally: false })) }, age = 1 + seed % 4, d = deal(ask, age, seed, 'ganges'); seen.add(d.place); d.rules.ways.slice(1).forEach((w) => ways.add(w)); if (new Set(d.rules.names).size !== n + 1) twice++; if (d.place === 'ganges' || !d.rules.names.every((k) => LANDS_OF[d.place][age].some((q) => q.name === k))) wrong++; }
  ok(`chance finds all lands but the last one (${seen.size}) and all characters (${ways.size})`, seen.size === NAMES.length - 1 && ways.size === WAYS.length && !twice && !wrong);
  { const a = ASK(); a.foes = [1, 2, 3].map((n) => ({ name: null, way: null, ally: n < 3 })); tidy(a, 4, mostOn(161)); ok('two opponents at most on the small land, and one of them against you', a.foes.length === 2 && a.foes.some((f) => !f.ally) && mostOn(188) === MOST); }
  { const a = ASK(); a.mine = 'Mewar'; a.foes[0].name = 'Mughal Empire'; tidy(a, 4); let all = true; for (let s = 1; s < 200; s++) { const d = deal(a, 4, s); all &&= d.place === 'mewar' && d.rules.names.join() === 'Mewar,Mughal Empire'; } ok('two chosen kingdoms bring their own land', all); tidy(a, 1); ok('in an age that does not know them they go back to chance', a.mine === null && a.foes[0].name === null); a.land = 'kaveri'; a.mine = 'Chola'; a.foes[0].name = 'Kosala'; tidy(a, 1); ok('nor can a kingdom stand on a far land', a.mine === 'Chola' && a.foes[0].name === null); }
  for (const limit of LIMITS) { const g = new Game({ seed: 3, size: 161, place: 'mewar', age: 1, rules: rulesOf('mewar', limit, ['raider']) }), got = []; for (const a of [1, 2, 3, 4]) { g.players[0].age = a; got.push(g.popMostOf(0)); } ok(`limit ${limit}: ${got.join(', ')} people by age`, got.every((n, i) => n === Math.round((limit * PART[i + 1]) / 5) * 5) && got[3] === limit); }
  { const r = rulesOf('punjab', 200, ['horse'], { rich: true }), g = new Game({ seed: 5, size: 161, place: 'punjab', difficulty: 'standard', rules: r }), ai = new AI(g, 1); ok('rich stores, for both sides', g.players.every((p) => Object.keys(START_RES).every((k) => p.res[k] === START_RES[k] + STORES.rich[k])));
    for (let i = 0; i < 60 * 30; i++) { g.tick(1 / 30); ai.update(1 / 30); g.events.length = 0; } const b = thaw(freeze(g, ai)); ok('saved and opened: limit, names, character', b.game.popMostOf(0) === 100 && b.game.players[1].realm === r.names[1] && b.ai.cfg.first === 'stable' && b.game.ents.length === g.ents.length); }
  ok('without rules the settings stay as they are', JSON.stringify(manner({ a: 1 }, 'standard', null, 0)) === '{"a":1}');
} else if (mode === 'play' || mode === 'idle' || mode === 'grow') {
  const [level, way, limit, land, ...seeds] = rest, { Person } = mode === 'play' ? await import('./levels_play.mjs') : {}, kind = process.env.KIND || 'newcomer', T = 60 * +(process.env.MINUTES || 60), dt = 1 / 20;
  for (const seed of seeds.map(Number)) {
    const age = +(process.env.AGE || 1), rich = !!process.env.RICH, g = new Game({ seed, size, difficulty: level, place: land, age, rules: rulesOf(land, limit, [way], { age, rich }) }), a = [new AI(g, 1), ...(mode === 'play' ? [new Person(g, kind)] : mode === 'grow' ? [new AI(g, 0)] : [])], t0 = Date.now(), line = []; let first = 0, waves = 0, last = 0, most = 0, n = 0; const up = [];
    if (mode === 'play') { // a tree shut in by others: he clicks it three times and then takes another, as anybody would
      const tried = new Map(), shut = new Set(), gather = g.cmdGather, find = g.findNode;
      g.cmdGather = function (us, t, ...r) { if (us[0] && us[0].owner === 0 && t) { const k = us[0].id + ' ' + t.id, n = (tried.get(k) || 0) + 1; tried.set(k, n); if (n > 2 && t.kind === 'node') shut.add(t); } return gather.call(g, us, t, ...r); };
      g.findNode = function (x, y, res, far, who) { if (!who || who.owner !== 0 || !shut.size) return find.call(g, x, y, res, far, who); const was = [...shut].map((t) => [t, t.res]); for (const t of shut) t.res = ''; const got = find.call(g, x, y, res, far, who); for (const [t, r] of was) t.res = r; return got; };
    }
    if (mode === 'grow') a[1].cfg = { ...a[1].cfg, firstAttack: 1e9, last: 1e9, raid: 0, soft: null, nerve: 0.5 }, a[0].cfg = { ...a[0].cfg, firstAttack: 1e9, last: 1e9, raid: 0, soft: null }; // they are left alone to grow
    while (g.time < T && !g.over) {
      g.tick(dt); for (const x of a) x.update(dt); g.events.length = 0;
      if (a[0].attackers.size && a[0].lastAttack !== last) { last = a[0].lastAttack; waves++; const w = {}; for (const id of a[0].attackers) { const t = g.byId.get(id)?.type; w[t] = (w[t] || 0) + 1; } line.push(`${min(g.time)}:${a[0].attackers.size} ${Object.entries(w).map(([t, k]) => `${k} ${t}`).join(', ')}`); }
      while (g.players[1].age > up.length + age) up.push(min(g.time));
      if (!first && n % 20 === 0 && g.ents.some((e) => e.owner === 0 && e.lastHit)) first = g.time;
      if (++n % 6000 === 0 && mode === 'grow') line.push(`${min(g.time)} min ${g.players.map((p, o) => `${p.pop}/${p.popCap}(${g.popMostOf(o)}, wants ${a[1 - o].people}, ${count(g, o)})`).join(' ')}`);
      most = Math.max(most, g.players[1].pop);
      if (process.env.LOUD && n % 6000 === 0) console.log(`  ${way} ${seed} ${min(g.time)} min: villagers and soldiers ${count(g, 0)} against ${count(g, 1)}, lost ${g.stats.map((s) => s.lost)}, razed ${g.stats.map((s) => s.razed)}, ages ${g.players.map((p) => p.age)}`);
    }
    const kinds = {}; for (const e of g.ents) if (e.owner === 1 && e.kind === 'unit' && e.type !== 'villager') kinds[e.type] = (kinds[e.type] || 0) + 1;
    console.log(`${mode} ${level} ${way} ${limit} ${land} seed ${seed}: ${g.over === 'victory' ? 'won' : g.over === 'defeat' ? 'lost' : 'open'}${g.wonderWon ? ' by the Wonder' : ''} at ${min(g.time)} min; ages ${g.players.map((p) => p.age)}${up.length ? `, the rival's at ${up.join(' and ')}` : ''}; people ${g.players.map((p) => p.pop)}, the rival's most ${most}; first struck ${min(first)}; marches ${waves}; ${JSON.stringify(kinds)}; ${line.join(' | ')}; ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
} else if (mode === 'many') { // many <level> <land> <kingdoms> <all|teams|against> <seed ...>: 3 or 4 kingdoms, all led by the computer or (KIND=newcomer) with a practice player as the first, or (KIND=idle) nobody there
  const [level, land, sides, how, ...seeds] = rest, n = +sides, T = 60 * +(process.env.MINUTES || 60), dt = 1 / 20, { rivalsOf } = await import('../../js/ai.js'), kind = process.env.KIND, { Person } = kind ? await import('./levels_play.mjs') : {};
  for (const seed of seeds.map(Number)) {
    const teams = how === 'teams' ? (n === 3 ? [0, 1, 0] : [0, 1, 0, 1]) : how === 'against' ? [0, ...Array(n - 1).fill(1)] : Array.from({ length: n }, (_, i) => i);
    const g = new Game({ seed, size, difficulty: level, place: land, rules: rulesOf(land, process.env.LIMIT || 200, Array.from({ length: n - 1 }, (_, i) => (process.env.WAY || WAYS[(seed + i) % WAYS.length])), { teams }) }), a = [rivalsOf(g), kind === 'idle' ? { update() {} } : kind ? new Person(g, kind) : new AI(g, 0)], t0 = Date.now(), log = [], steps = [], went = {}, was = {}; let q = 0, slips = 0, slow = 0, slowAt = 0; // went: whose marches went against whom
    while (g.time < T && !g.over) { const s0 = performance.now(); g.tick(dt); a[0].update(dt); const took = performance.now() - s0; if (took > slow && q > 200) { slow = took; slowAt = g.time; } steps.push(took); a[1].update(dt);
      for (const x of a[0].all || [a[0]]) if (x.attackers.size && was[x.owner] !== x.lastAttack) { was[x.owner] = x.lastAttack; const k = `${x.owner}>${x.foe}`; went[k] = (went[k] || 0) + 1; }
      for (const e of g.events) if (e.type === 'say' && /has fallen|no more/.test(e.text)) log.push(min(g.time) + ' ' + e.text); g.events.length = 0;
      if (++q % 200 === 0) for (const u of g.ents) if (u.kind === 'unit' && u.order && u.order.t === 'attack') { const t = g.byId.get(u.order.id); if (t && t.owner >= 0 && !g.foe(t.owner, u.owner) && !t.dead) slips++; }
      if (q % 12000 === 0) { const b = thaw(freeze(g, a[0])); if (b.game.players.length !== n || b.ai.all.length !== n - 1 || b.game.ents.length !== g.ents.filter((e) => !e.dead).length) slips += 1000; log.push(`${min(g.time)}: ${g.players.map((p) => p.pop)}`); } }
    console.log(`many ${level} ${land} ${n} ${how} seed ${seed}: ${g.over || 'open'} at ${min(g.time)} min; ways ${g.rules.ways.slice(1)}; ages ${g.players.map((p) => p.age)}; people ${g.players.map((p) => p.pop)}; razed ${g.stats.map((s) => s.razed)}; blows at friends ${slips}; marches ${JSON.stringify(went)}; steps ms: usual ${steps.sort((x, y) => x - y)[steps.length >> 1].toFixed(1)}, one in a thousand ${steps[Math.floor(steps.length * 0.999)].toFixed(1)}, longest ${slow.toFixed(0)} at ${min(slowAt)}; ${log.join(' | ')}; ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
} else if (mode === 'own') { // four kingdoms on a map of the player's own (js/ownmap.js): they work, and a kept match opens again
  const O = await import('../../js/ownmap.js'), from = new Game({ seed: 5, size: 188, place: 'godavari', rules: rulesOf('godavari', 200, ['even', 'even', 'even'], { teams: [0, 1, 2, 3] }) }), map = O.write(O.fromGame(from.map, 'godavari', from.ents));
  for (const sides of [2, 4]) {
    const g = new Game({ seed: 9, ownMap: map, rules: rulesOf('godavari', 200, ['raider', 'builder', 'horse'].slice(0, sides - 1), sides > 2 ? { teams: [0, 0, 1, 1] } : {}) }), ai = rivalsOf(g), run = (h, a, secs) => { for (let i = 0; i < secs * 20; i++) { h.tick(1 / 20); a.update(1 / 20); h.events.length = 0; } };
    ok(`${sides} kingdoms on an own map with ${map.starts.length} halls`, g.sides === sides && g.ents.filter((e) => e.type === 'town').length === sides && g.map.starts.length === 4); run(g, ai, 150);
    ok(`the computer works there: ${g.players.map((p) => p.pop)} people, gathered ${g.players.map((p) => Math.round(p.got.food + p.got.wood))}`, g.players.slice(1).every((p) => p.pop > 5 && p.got.food + p.got.wood > 50));
    const b = thaw(freeze(g, ai)); run(b.game, b.ai, 20); ok('kept and opened, the same map, names and sides', b.game.map.land.own && b.game.sides === sides && b.game.rules.names.join() === g.rules.names.join() && b.game.team.join() === g.team.join());
  }
} else if (mode === 'lands') { // places for three and four kingdoms on every land: apart on foot, room and goods near each hall
  const ages = (rest[0] || '1,4').split(',').map(Number), sizes = (rest[1] || '161,188,219').split(',').map(Number);
  for (const land of NAMES) for (const area of sizes) for (const age of ages) for (const sides of [3, 4]) { if (sides - 1 > mostOn(area)) continue;
    try { const g = new Game({ seed: 7, size: area, place: land, age, rules: rulesOf(land, 200, Array(sides - 1).fill('even'), { age, teams: null }) }), s = g.map.starts, N = g.map.size, len = []; let far = 1e9; for (let a = 0; a < s.length; a++) for (let b = a + 1; b < s.length; b++) { len.push(g.map.land.ways[a + '-' + b].length); far = Math.min(far, Math.hypot(s[a].x - s[b].x, s[a].y - s[b].y)); }
      const near = s.map((p) => { const c = {}; for (const e of g.ents) if (e.kind === 'node' && Math.hypot(e.x - p.x, e.y - p.y) < 20) c[e.res] = (c[e.res] || 0) + 1; return c; }), room = s.map((p) => { let n = 0; for (let j = -24; j <= 24; j++) for (let i = -24; i <= 24; i++) if (i * i + j * j < 576 && g.map.inside(p.x + i, p.y + j) && !g.map.steep?.[g.map.idx(p.x + i, p.y + j)] && g.map.terrain[g.map.idx(p.x + i, p.y + j)] === 0 | 0) n++; return n; });
      const low = Math.min(...near.map((c) => Math.min((c.food || 0) / 9, (c.wood || 0) / 50, (c.stone || 0) / 3, (c.iron || 0) / 3))); ok(`${land} ${area} age ${age}, ${s.length} of ${sides}: halls ${far.toFixed(1)} apart, ways ${len.join(' ')}; ${near.map((c) => [c.food, c.wood, c.stone, c.iron].join('/')).join('  ')}; things ${g.ents.length}`, s.length === sides && g.sides === sides && low >= 1 && far > 59.5); } catch (e) { ok(`${land} ${area} ${age} ${sides}: ${e.message}`, false); }
  }
} else if (mode === 'speed') {
  const limit = +rest[0] || 300, area = +rest[1] || 219, sides = +rest[2] || 2, g = new Game({ seed: 4, size: area, place: 'punjab', age: 4, rules: rulesOf('punjab', limit, Array(sides - 1).fill('even'), { age: 4, ...(sides > 2 ? { teams: Array.from({ length: sides }, (_, i) => i) } : {}) }) }), s = g.map.starts;
  const kinds = ['swordsman', 'spearman', 'archer', 'matchlockman', 'savar', 'elephant'], men = Array.from({ length: sides }, () => []);
  for (let o = 0; o < sides; o++) { let p = g.players[o].pop, k = 0; for (let r = 5; p < limit && r < 40; r++) for (let i = -r; i <= r && p < limit; i++) for (let j = -r; j <= r && p < limit; j++) { if (Math.max(Math.abs(i), Math.abs(j)) !== r || !g.map.passable(s[o].x + i, s[o].y + j)) continue; const t = k++ % 5 < 2 ? 'villager' : kinds[k % 6]; const u = g.addUnit(t, o, s[o].x + i + 0.5, s[o].y + j + 0.5); if (t !== 'villager') men[o].push(u); else { const nd = g.findNode(u.x, u.y, ['wood', 'food', 'stone'][k % 3], 40, u); if (nd) g.cmdGather([u], nd); } p = g.players[o].pop; } }
  const time = (name, secs) => { const all = [], c0 = process.cpuUsage(); for (let i = 0; i < secs * 30; i++) { const t = performance.now(); g.tick(1 / 30); all.push(performance.now() - t); g.events.length = 0; } all.sort((a, b) => a - b); console.log(`${name}: middle ${all[all.length >> 1].toFixed(1)} ms, 95 of 100 under ${all[Math.floor(all.length * 0.95)].toFixed(1)}, worst ${all.at(-1).toFixed(1)}; of the processor alone ${((c = process.cpuUsage(c0)) => (c.user + c.system) / 1000 / all.length)().toFixed(1)} ms a step`); };
  console.log(`people ${g.players.map((p) => p.pop)}, things ${g.ents.length}, land ${area}`);
  time('all at work', 8);
  const order = (list, x, y) => { const t = performance.now(); g.cmdMove(list, x, y, true); console.log(`  an order for ${list.length}: ${(performance.now() - t).toFixed(1)} ms`); };
  for (let o = 0; o < sides; o++) order(men[o].slice(0, 60), s[(o + 1) % sides].x, s[(o + 1) % sides].y); time('one group of 60 of each side on the way', 8);
  const mid = g.map.land.way[g.map.land.way.length >> 1]; for (let o = 0; o < sides; o++) for (let k = 0; k < men[o].length; k += 60) order(men[o].slice(k, k + 60), mid[0], mid[1]); time('all groups on the way to one place', 20);
  for (let o = 0; o < sides; o++) for (const u of men[o]) if (!u.dead) { const p = g.map.nearestPassable(Math.floor(mid[0] + (o % 2 ? 8 : -8) + (u.id % 9)), Math.floor(mid[1] + (o > 1 ? 8 : -8) + (u.id % 11)), 12); if (p) { u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.order = { t: 'amove', x: mid[0], y: mid[1] }; u.path = null; } } time('all in one fight', 20);
  console.log('left', g.players.map((p) => p.pop).join());
}
