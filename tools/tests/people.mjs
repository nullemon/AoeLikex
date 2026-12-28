// node tools/tests/people.mjs [ai]: how many people a kingdom can hold (by age, by houses, Great Capital), the watchtower that only sees, and build times:
// one worker takes the whole time, n workers are n times as fast, for houses, walls, gates, mending and the wonder. Also saved games and the battles.
// With `ai`: two matches of computer against computer instead (about a minute): houses, limits, watchtowers.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js'; import { learn, offers, IMPROVEMENTS } from '../../js/improve.js';
import { BUILDINGS, BUILD_MENU, POP_AGE, POP_CAP, BATTLE_TIME, popOf } from '../../js/data.js'; import { summon } from '../../js/campaigns.js';
const AIPART = process.argv[2] === 'ai'; let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) bad++; }, about = (a, b, part = 0.06) => Math.abs(a - b) <= Math.abs(b) * part;
const fresh = (o = {}) => new Game({ seed: 3, size: 100, difficulty: 'standard', ...o }), run = (g, t, each) => { for (let i = 0; i < t * 30 && !g.over; i++) { g.tick(1 / 30); if (each) each(); g.events.length = 0; } };
// free ground for a building of this size, near (x, y), with a lane round it
const spotFor = (g, size, x, y) => { for (let r = 0; r < 40; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r && g.map.areaFree(Math.round(x) + i - 1, Math.round(y) + j - 1, size + 2)) return [Math.round(x) + i, Math.round(y) + j]; throw new Error('no room'); };
const put = (g, type, owner, x, y, built = true) => { const [tx, ty] = spotFor(g, BUILDINGS[type].size, x, y); const b = g.addBuilding(type, owner, tx, ty, built); if (built) g.recomputePopCap(owner); return b; };

// ---------------------------------------------------------------- people
if (!AIPART) {
  const g = fresh(), p = g.players[0], s = g.map.starts[0];
  ok('the ages hold 100, 125, 150 and 200 people, the Great Capital 250', [1, 2, 3, 4].map((a) => POP_AGE[a]).join() === '100,125,150,200' && POP_CAP === 250);
  ok('a new kingdom has only the room of its hall', p.popCap === popOf('town', 1) && g.popMostOf(0) === 100);
  const cap = p.popCap, h = put(g, 'house', 0, s.x + 8, s.y + 8); ok('a house gives room', p.popCap === cap + popOf('house', 1));
  h.dead = true; g.recomputePopCap(0); ok('and takes it along when it falls', p.popCap === cap);
  let n = 0; while (p.popCap < 100 && n < 40) { put(g, 'house', 0, s.x + 8, s.y + 8); n++; }
  ok(`${n} houses fill the Gram Age (20 to 25 must find room in a town)`, p.popCap === 100 && n === Math.ceil((100 - popOf('town', 1)) / popOf('house', 1)));
  for (let k = 0; k < 8; k++) put(g, 'house', 0, s.x + 8, s.y + 8); ok('more houses do not lift the limit of the age', p.popCap === 100);
  for (const a of [2, 3, 4]) { g.enterAge(0, a); ok(`age ${a} lifts it to ${POP_AGE[a]} at once`, g.popMostOf(0) === POP_AGE[a] && p.popCap === POP_AGE[a]); }
  ok('the other side is not lifted with it', g.popMostOf(1) === 100);
  const hall = g.ents.find((e) => e.type === 'town' && e.owner === 0); ok('the Great Capital is offered in the Royal Hall of the Shahi Age', offers(g, hall).includes('capital') && IMPROVEMENTS.capital.age === 4);
  g.players[1].age = 3; ok('not before', !offers(g, g.ents.find((e) => e.type === 'town' && e.owner === 1)).includes('capital')); g.players[1].age = 1;
  for (const r in p.res) p.res[r] = 9000; ok('it can be bought', !g.cmdTrain(hall, 'capital')); run(g, IMPROVEMENTS.capital.time - 3); ok('it takes its time', g.popMostOf(0) === 200); run(g, 5);
  ok('then the kingdom holds 250, with houses enough', g.popMostOf(0) === 250 && p.popCap === Math.min(250, popOf('town', 4) + (n + 8) * popOf('house', 4)));
  ok(`${Math.ceil((250 - popOf('town', 4)) / popOf('house', 4))} houses give all 250`, p.popCap === 250 && Math.ceil((250 - popOf('town', 4)) / popOf('house', 4)) <= 25);
  // nobody is born beyond the room
  p.pop = 250; const before = g.ents.length; g.cmdTrain(hall, 'villager'); run(g, 40); ok('no villager beyond the limit', g.ents.length === before && hall.popBlocked === true);
  // saved and loaded
  p.pop = g.ents.filter((e) => e.owner === 0 && e.kind === 'unit').reduce((a, u) => a + u.def.pop, 0);
  const back = thaw(freeze(g, null)).game; ok('a saved game keeps age, capital and room', back.players[0].popCap === 250 && back.popMostOf(0) === 250 && back.players[0].age === 4);
  const old = JSON.parse(freeze(g, null)); old.players[0].popCap = 120; delete old.players[0].known; const o2 = thaw(JSON.stringify(old)).game; ok('an older save (limit 120, no capital) loads, with the limit of its age', o2.players[0].popCap === 200 && o2.popMostOf(0) === 200);
}
// ---------------------------------------------------------------- battles keep their own numbers
if (!AIPART) {
  const id = 'hydaspes'; await summon(id); const g = new Game({ seed: 1, difficulty: 'standard', mission: id });
  ok(`a battle (${id}) keeps its own limit`, g.popMostOf(0) === (g.mission.most || 60) && g.popMost === g.popMostOf(0));
  ok('and the build times it was made with', g.timeOf({ type: 'house', def: BUILDINGS.house }) === BATTLE_TIME.house && g.timeOf({ type: 'tower', def: BUILDINGS.tower }) === 35 && g.timeOf({ type: 'wall', def: BUILDINGS.wall }) === BUILDINGS.wall.time);
}
// ---------------------------------------------------------------- build times: one worker the whole time, n workers n times as fast
if (!AIPART) {
  const timeFor = (type, n, mend = false) => {
    const g = fresh(), s = g.map.starts[0], p = g.players[0]; p.age = Math.max(p.age, BUILDINGS[type].age || 1); for (const r in p.res) p.res[r] = 9000;
    const b = put(g, type, 0, s.x + 9, s.y + 9, mend); if (mend) b.hp = b.maxHp * 0.5;
    const men = []; for (let k = 0; k < n; k++) men.push(g.addUnit('villager', 0, b.tx - 0.6, b.ty + 0.3 + k * 0.45));
    g.cmdBuild(men, b); let t0 = -1, part0 = 0, t1 = -1; const part = () => (mend ? b.hp / b.maxHp : b.progress);
    run(g, 2000, () => { if (t1 >= 0) return; const at = g.workers(b); if (t0 < 0 && at === n) { t0 = g.time; part0 = part(); } if (t0 >= 0 && (mend ? b.hp >= b.maxHp : b.built)) { t1 = g.time; g.over = 'done'; } });
    return { took: (t1 - t0) / (1 - part0) * (mend ? 0.5 : 1), left: g.timeLeft };
  };
  for (const type of ['house', 'lookout', 'barracks', 'tower', 'wall', 'gate_x', 'town']) {
    const T = BUILDINGS[type].time, one = timeFor(type, 1).took, four = timeFor(type, 4).took;
    ok(`${type}: one worker ${one.toFixed(1)} s (should be ${T}), four workers ${four.toFixed(1)} s (should be ${T / 4})`, about(one, T) && about(four, T / 4, 0.1));
  }
  const W = BUILDINGS.wonder.time, w8 = timeFor('wonder', 8).took; ok(`wonder: eight workers ${w8.toFixed(0)} s (should be ${W / 8}), so one alone ${W} s`, about(w8, W / 8, 0.08));
  const m1 = timeFor('barracks', 1, true).took, m3 = timeFor('barracks', 3, true).took, M = BUILDINGS.barracks.time * 1.5 * 0.5;
  ok(`mending half a barracks: one worker ${m1.toFixed(1)} s (should be ${M}), three ${m3.toFixed(1)} s (should be ${M / 3})`, about(m1, M) && about(m3, M / 3, 0.1));
  ok('times for one worker: house 16 s, barracks 35, archer tower 35, hall 90, watchtower 10', BUILDINGS.house.time === 16 && BUILDINGS.barracks.time === 35 && BUILDINGS.tower.time === 35 && BUILDINGS.town.time === 90 && BUILDINGS.lookout.time === 10 && BUILDINGS.wonder.time >= 600);
  // what the panel says
  const g = fresh(), s = g.map.starts[0], b = put(g, 'house', 0, s.x + 9, s.y + 9, false), men = [0, 1, 2].map((k) => g.addUnit('villager', 0, b.tx - 0.6, b.ty + 0.3 + k * 0.5));
  ok('nobody at work: no time can be told', g.workers(b) === 0 && g.timeLeft(b) === Infinity); g.cmdBuild(men, b); run(g, 5);
  ok(`three at work: ${g.timeLeft(b).toFixed(1)} s left of a house after 5 s`, g.workers(b) === 3 && g.timeLeft(b) < BUILDINGS.house.time / 3 && g.timeLeft(b) > BUILDINGS.house.time / 3 - 5.5);
}
// ---------------------------------------------------------------- the watchtower
if (!AIPART) {
  const L = BUILDINGS.lookout;
  ok('the watchtower: one tile, sees 12 to 13, cheap, quick, weak, no weapon', L.size === 1 && L.los >= 12 && L.los <= 13 && L.cost.wood <= 30 && Object.keys(L.cost).length === 1 && L.time <= 12 && L.hp <= 150 && !L.atk && !L.range && !L.room);
  ok('the tower that shoots is called Archer Tower and is still `tower`', BUILDINGS.tower.name === 'Archer Tower' && BUILDINGS.tower.atk > 0 && L.name === 'Watchtower');
  ok('both are in the build menu', BUILD_MENU.includes('lookout') && BUILD_MENU.includes('tower'));
  const g = fresh(), s = g.map.starts[0], o = g.map.starts[1], mid = { x: (s.x + o.x) / 2, y: (s.y + o.y) / 2 }, b = put(g, 'lookout', 0, mid.x, mid.y), seen = [];
  const each = () => { for (const e of g.events) if (e.type === 'sighted') seen.push({ ...e, t: g.time }); };
  run(g, 3, each); ok('nobody near: it says nothing', !seen.length);
  const v = g.addUnit('villager', 1, b.x + 6, b.y); v.order = null; run(g, 2, each); ok('an enemy villager is nobody to warn of', !seen.length); v.dead = true;
  const far = b.def.los + b.size / 2, foe = g.addUnit('spearman', 1, b.x + far + 4, b.y); foe.firm = true; run(g, 2, each); ok('a soldier outside its sight: nothing', !seen.length);
  const hp0 = foe.hp; g.cmdMove([foe], b.x + far - 3, b.y, false); run(g, 12, each);
  ok('a soldier comes into sight: it tells its owner once, with the place', seen.length === 1 && seen[0].owner === 0 && Math.hypot(seen[0].x - b.x, seen[0].y - b.y) <= far + 0.5 && seen[0].n === 1);
  run(g, 60, each); ok('while he stays in sight it does not call again', seen.length === 1); ok('and it never shoots', foe.hp === hp0 && !g.projectiles.length && foe.lastHit === undefined);
  foe.x = b.x + far + 12; foe.order = null; foe.path = null; run(g, 20, each); foe.x = b.x + 5; run(g, 2, each); ok('back after a short while: still quiet', seen.length === 1);
  foe.x = b.x + far + 12; run(g, 45, each); foe.x = b.x + 5; run(g, 2, each); ok('back after a long calm: it calls again', seen.length === 2);
  // soldiers go for other things first
  const g2 = fresh(), s2 = g2.map.starts[0], c = { x: (s2.x + g2.map.starts[1].x) / 2, y: (s2.y + g2.map.starts[1].y) / 2 }, lk = put(g2, 'lookout', 0, c.x, c.y), hs = put(g2, 'house', 0, c.x + 5, c.y), man = g2.addUnit('swordsman', 1, lk.x + 1.5, lk.y + 0.2);
  ok('a soldier beside a watchtower and a house further off picks the house', g2.findEnemyNear(man, man.def.los) === hs); hs.dead = true; ok('and the watchtower when nothing else is there', g2.findEnemyNear(man, man.def.los) === lk);
  // a kingdom of watchtowers alone is beaten
  const g3 = fresh(); for (const e of g3.ents) if (e.owner === 1 && e.kind !== 'node') e.dead = true; g3.ents = g3.ents.filter((e) => !e.dead); g3.players[1].pop = 0; g3.again = 3; /* without a new town: js/again.js */ put(g3, 'lookout', 1, g3.map.starts[1].x, g3.map.starts[1].y); g3.checkVictory(); ok('watchtowers alone do not keep a kingdom alive', g3.over === 'victory');
}
// ---------------------------------------------------------------- the computer: houses for its people, a watchtower at the edge of its town
if (AIPART) {
  for (const [diff, T, least] of [['standard', 900, 30], ['hard', 1300, 62]]) {
    const g = fresh({ difficulty: diff, seed: 5, place: 'ganges' }), a = [new AI(g, 0), new AI(g, 1)], most = [0, 0], towers = [new Map(), new Map()]; let over = 0, n = 0;
    run(g, T, () => {
      for (const x of a) x.update(1 / 30); for (const p of g.players) if (p.pop > g.popMostOf(p.id)) over++;
      if (++n % 60) return; // what each side had at its best: a town that is being pulled down proves nothing
      for (const p of g.players) most[p.id] = Math.max(most[p.id], p.popCap);
      for (const e of g.ents) if (e.type === 'lookout' && e.built && e.owner >= 0) towers[e.owner].set(e.id, Math.hypot(e.x - g.map.starts[e.owner].x, e.y - g.map.starts[e.owner].y) | 0);
    });
    console.log(`     ${diff}, ${T} s: people`, g.players.map((p) => p.pop + '/' + p.popCap).join(' and '), 'most room', most.join(' and '), 'watchtowers, tiles from the hall', towers.map((t) => [...t.values()].join(' ')).join(' and '));
    ok(`${diff}: nobody ever has more people than the age holds`, !over);
    ok(`${diff}: both build houses (room at least ${least})`, most.every((m) => m >= least));
    ok(`${diff}: each sets one or two watchtowers at the edge of its town`, towers.every((t) => t.size >= 1 && t.size <= 3 && [...t.values()].every((d) => d >= 8 && d <= 26)));
  }
}
if (!AIPART) { // the fourth resource is called gold for the player; its key stays `iron`, so that saved games load
  const { RES_LABEL, NODES, UNITS } = await import('../../js/data.js'); const g = new Game({ size: 64, seed: 2 }), p = g.players[0], t = g.ents.find((e) => e.owner === 0 && e.type === 'town');
  p.res = { food: 9000, wood: 9000, stone: 9000, iron: 0 }; p.age = 2; const need = 'swordsman', b = g.addBuilding('barracks', 0, Math.round(t.x) + 7, Math.round(t.y) + 7, true), said = g.cmdTrain(b, need);
  ok('gold: the fourth resource is called Gold, the rock Gold Rock', RES_LABEL.iron === 'Gold' && NODES.iron.name === 'Gold Rock' && 'iron' in p.res);
  ok('gold: "Not enough gold" (' + need + ': ' + said + ')', said === 'Not enough gold');
  ok('gold: nothing a player reads names iron as what he gathers', !/\biron\b/i.test(UNITS.villager.desc + BUILDINGS.storehouse.desc + IMPROVEMENTS.chisels.does + IMPROVEMENTS.chisels.short));
}
if (!AIPART) { // no shown text names the key `iron` as a resource: the selling message, and no sentence in the interface puts a raw key into its words
  const { deal } = await import('../../js/market.js'), { readFileSync } = await import('node:fs'), g = new Game({ size: 64, seed: 2 }), p = g.players[0]; p.res.iron = 0; const said = deal(p, 'sell', 'iron');
  ok('gold: the market says "' + said + '"', /gold/.test(said) && !/iron/.test(said));
  const raw = []; for (const f of ['ui', 'main', 'game', 'market', 'input', 'improve', 'towns']) { const src = readFileSync(new URL(`../../js/${f}.js`, import.meta.url), 'utf8'); for (const m of src.matchAll(/[A-Za-z0-9}] \$\{(?:[A-Za-z.]*\.)?(?:res|r|miss)\}|'(?:Not enough|Carrying) ' \+ (?:[a-z.]*\.)?(?:res|r|miss)\b/g)) raw.push(f + ': ' + m[0]); }
  const words = []; for (const f of ['ui', 'main', 'game', 'market', 'input']) { const src = readFileSync(new URL(`../../js/${f}.js`, import.meta.url), 'utf8'); for (const m of src.matchAll(/'[^'\n]*\b(?:the|of|more|enough|no) iron\b[^'\n]*'/gi)) words.push(f + ': ' + m[0].slice(0, 50)); }
  ok('gold: no notice speaks of iron as what is gathered (' + (words.join('; ') || 'none') + ')', !words.length);
  ok('gold: no sentence puts the key of a resource into its words (' + (raw.join('; ') || 'none') + ')', !raw.length);
}
if (!AIPART) { // a wood with fruit in front of it, open only from behind: whoever is sent to a tree that is closed in walks round and takes the nearest free one, and nobody gives up
  for (const hands of [1, 4]) {
    const g = new Game({ size: 100, seed: 2, herds: false }), M = g.map, s = M.starts[0], X = Math.round(s.x) + 9, Y = Math.round(s.y) + 9; let gave = 0;
    for (const e of g.ents) if (e.kind === 'node' && e.x > X - 5 && e.x < X + 16 && e.y > Y - 5 && e.y < Y + 16) g.kill(e); g.ents = g.ents.filter((e) => !e.dead);
    for (let j = -4; j < 15; j++) for (let i = -4; i < 15; i++) { const k = M.idx(X + i, Y + j); M.terrain[k] = 0; M.block[k] = 0; g.players[0].explored[k] = 1; }
    for (let j = 0; j < 11; j++) for (let i = 0; i < 9; i++) g.addNode(i === 0 || j === 0 || j === 10 ? 'berry' : 'tree', X + i, Y + j);
    const mid = g.ents.find((e) => e.type === 'tree' && e.tx === X + 1 && e.ty === Y + 5), v = Array.from({ length: hands }, (_, k) => g.addUnit('villager', 0, X - 1.5, Y + 4 + k * 0.7)), done = new Set();
    g.cmdGather(v, mid); for (let k = 0; k < 60 * 30; k++) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'idles') gave++; g.events.length = 0; for (const u of v) if (u.carry && u.carry.res === 'wood' && u.carry.n > 0) done.add(u.id); }
    ok(`a tree closed in by fruit and other trees: ${done.size} of ${hands} cut a free one within 60 s, ${gave} gave up`, done.size === hands && !gave);
  }
}
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
