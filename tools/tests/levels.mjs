// node tools/tests/levels.mjs: the three levels of an open match (js/levels.js). Easy gives the player more; Medium and Hard give nothing, and both sides start alike;
// a saved game keeps its level, a game saved before the levels gave anything still loads; the battles of the campaign get nothing; the words on the screen.
import { readFileSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js'; import { START_RES, BUILDINGS, NODES } from '../../js/data.js';
import { START, GIFT, LEVEL_NAME, LEVEL_SAYS, giftOf } from '../../js/levels.js'; import { summon } from '../../js/campaigns.js'; import { learn } from '../../js/improve.js';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more ? '  (' + more + ')' : '')); if (!yes) bad++; };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), sum = (a) => a.reduce((x, y) => x + y, 0);
const near = (g, o, type, d) => g.ents.filter((e) => e.kind === 'node' && e.type === type && far(e, g.map.starts[o]) < d);
const seen = (g, e) => g.players[0].visible[Math.floor(e.y) * g.map.size + Math.floor(e.x)] === 1;

for (const place of [null, 'ganges', 'mewar', 'kaveri', 'punjab']) for (const seed of [1, 2, 3, 4]) {
  const at = `${place || 'old land'} seed ${seed}`, E = new Game({ seed, size: 188, difficulty: 'easy', place }), M = new Game({ seed, size: 188, difficulty: 'standard', place }), H = new Game({ seed, size: 188, difficulty: 'hard', place }), G = GIFT.easy;
  const res = (g, o) => JSON.stringify(g.players[o].res), vill = (g, o) => g.ents.filter((e) => e.owner === o && e.type === 'villager').length;
  const gold = (g) => near(g, 0, 'iron', G.near), stone = (g) => near(g, 0, 'stone', G.near), all = (g) => g.ents.filter((e) => e.kind === 'node').length, rocks = (g) => g.ents.filter((e) => e.kind === 'node' && e.type !== 'tree').length;
  // the trees that would hide the two new rocks were never there (js/levels.js line 28), and no other is missing or new
  const trees = (g) => g.ents.filter((e) => e.type === 'tree'), key = (e) => e.x + ' ' + e.y, gone = (E, M) => { const e = new Set(trees(E).map(key)), m = new Set(trees(M).map(key)), fresh = [...gold(E), ...stone(E)].filter((r) => ![...gold(M), ...stone(M)].some((q) => key(q) === key(r))); return trees(E).every((t) => m.has(key(t))) && trees(M).every((t) => e.has(key(t)) || fresh.some((r) => far(t, r) < 5) || M.map.starts.some((q) => [14, 20].some((r) => far(t, q) < r && far(t, q) > r - 3))); /* or at the edge of the wood near a hall, taken so that both sides have as much (even in js/levels.js) */ };
  const fine = [
    ['stock', res(E, 0) === JSON.stringify(G.stock) && res(E, 1) === JSON.stringify(START_RES) && res(M, 0) === JSON.stringify(START_RES) && res(H, 0) === res(H, 1)],
    ['villagers', vill(E, 0) === START.hands + G.hands && [vill(E, 1), vill(M, 0), vill(H, 0), vill(M, 1)].every((n) => n === START.hands)],
    ['one more rock of each', gold(E).length === gold(M).length + 1 && stone(E).length === stone(M).length + 1 && rocks(E) === rocks(M) + 2 && all(H) === all(M) && gone(E, M)],
    ['rocks hold half as much again', gold(E).every((e) => e.amount === NODES.iron.amount * G.rich) && stone(E).every((e) => e.amount === NODES.stone.amount * G.rich) && gold(M).every((e) => e.amount === NODES.iron.amount)],
    ['a gold and a stone rock in sight at once, within 10 tiles', gold(E).some((e) => seen(E, e) && far(e, E.map.starts[0]) <= 10) && stone(E).some((e) => seen(E, e) && far(e, E.map.starts[0]) <= 10)],
    ['fruit is richer', sum(near(E, 0, 'berry', G.near).map((e) => e.amount)) === G.rich * sum(near(M, 0, 'berry', G.near).map((e) => e.amount))],
    ['deer near the hall', E.ents.filter((e) => e.kind === 'beast' && e.def.family === 'deer' && far(e, E.map.starts[0]) < 14).length >= 4],
    ['the rival gets nothing', near(E, 1, 'iron', 40).every((e) => e.amount === NODES.iron.amount) && sum(near(E, 1, 'iron', 40).map((e) => e.amount)) === sum(near(M, 1, 'iron', 40).map((e) => e.amount))],
    ['nobody stands in a rock', E.ents.filter((e) => e.kind === 'unit').every((u) => E.map.passableAt(u.x, u.y, u.owner))],
    ['the way out of the town is open', (E.map.findPath(E.map.starts[0].x + 4, E.map.starts[0].y + 4, { x: E.map.starts[1].x + 4, y: E.map.starts[1].y + 4 }), E.map.reached)],
  ].filter(([, yes]) => !yes).map(([w]) => w);
  ok(`${at}: Easy gives what it says, Medium and Hard nothing`, !fine.length, fine.join('; '));
}
{ // fields
  const E = new Game({ seed: 2, size: 100, difficulty: 'easy' }), M = new Game({ seed: 2, size: 100, difficulty: 'standard' }), put = (g, o) => { const s = g.map.starts[o]; for (let r = 6; r < 30; r++) for (let a = 0; a < 40; a++) { const x = Math.round(s.x + Math.cos(a) * r), y = Math.round(s.y + Math.sin(a) * r); if (g.map.areaFree(x, y, 3)) return g.addBuilding('farm', o, x, y, true); } };
  const f = put(E, 0), f1 = put(E, 1), m = put(M, 0); ok('Easy: a field of the player holds a quarter more, the rival\'s and Medium\'s the usual', f.amount === BUILDINGS.farm.food * GIFT.easy.field && f1.amount === BUILDINGS.farm.food && m.amount === BUILDINGS.farm.food, `${f.amount}, ${f1.amount}, ${m.amount}`);
  E.players[0].res.wood = 500; f.amount = 0; E.exhaust(f); ok('sown again it holds as much', f.amount === BUILDINGS.farm.food * GIFT.easy.field && !f.dead && E.players[0].res.wood === 440);
  f.amount = 100; learn(E, 0, 'plough'); ok('the Iron Ploughshare adds its 15 % once', f.amount === 115, String(f.amount)); f.amount = 0; E.exhaust(f); ok('and to every new sowing', f.amount === Math.round(BUILDINGS.farm.food * 1.15 * GIFT.easy.field), String(f.amount));
  ok('the words of the field say that it is sown again', /sown again/.test(BUILDINGS.farm.desc) && /sown again/.test(BUILDINGS.farm.brief) && !/used up/.test(BUILDINGS.farm.desc + BUILDINGS.farm.brief));
}
{ // saved games
  for (const d of ['easy', 'standard', 'hard']) {
    const g = new Game({ seed: 5, size: 100, difficulty: d, place: 'ganges' }), ai = new AI(g, 1); for (let i = 0; i < 600; i++) { g.tick(1 / 30); ai.update(1 / 30); g.events.length = 0; }
    const text = freeze(g, ai), b = thaw(text).game; ok(`${d}: a saved game keeps its level, its goods and its rocks`, b.difficulty === d && JSON.stringify(b.players[0].res) === JSON.stringify(g.players[0].res) && b.ents.length === g.ents.filter((e) => !e.dead).length && (b.players[0].field || 1) === ((GIFT[d] || {}).field || 1) && sum(near(b, 0, 'iron', 15).map((e) => e.amount)) === sum(near(g, 0, 'iron', 15).map((e) => e.amount)));
    const old = JSON.parse(text); for (const p of old.players) delete p.field; ok(`${d}: loaded twice it is the same`, (() => { const strip = (t) => { const o = JSON.parse(t); delete o.luck; delete o.at; delete o.match; return JSON.stringify(o); }; return strip(freeze(thaw(text).game, null)) === strip(freeze(thaw(JSON.stringify(old)).game, null)); })());
  }
  const old = new Game({ seed: 5, size: 100, difficulty: 'easy', place: 'ganges' }); old.players[0].res = { ...START_RES }; // as an Easy game saved before the levels gave anything: plain stock
  const o = JSON.parse(freeze(old, null)); delete o.difficulty; const back = thaw(JSON.stringify(o)).game; ok('a save without a level loads as Medium', back.difficulty === 'standard' && !back.players[0].field && !giftOf(back));
}
{ // battles of the campaign: nothing of this
  const { RULES } = await import('../../js/levels.js'); await summon('hydaspes'); const e = new Game({ seed: 1, difficulty: 'easy', mission: 'hydaspes' }), m = new Game({ seed: 1, difficulty: 'standard', mission: 'hydaspes' });
  ok('a battle on Easy gets none of the gifts of an open match', !giftOf(e) && !e.players[0].field && e.ents.filter((x) => x.kind === 'node').length === m.ents.filter((x) => x.kind === 'node').length && e.ents.filter((x) => x.owner === 0).length === m.ents.filter((x) => x.owner === 0).length + RULES.easy.hands); // only the hands of the start kit
}
{ // the general rule for battles that begin with a start kit
  const { RULES, stockOf, quietOf, forceOf, rulesOf } = await import('../../js/levels.js'), g = (difficulty) => ({ difficulty }), base = { food: 300, wood: 200, stone: 0 };
  ok('start kit: Medium is the battle as it is written', JSON.stringify(stockOf(g('standard'), base)) === JSON.stringify(base) && quietOf(g('standard'), 240) === 240 && forceOf(g('standard'), 12) === 12 && rulesOf({}) === RULES.standard);
  ok('start kit: Easy more goods, a longer quiet time, a smaller enemy', stockOf(g('easy'), base).food === 450 && stockOf(g('easy'), base).wood === 300 && quietOf(g('easy'), 240) > 300 && forceOf(g('easy'), 12) === 9 && RULES.easy.hands > 0);
  ok('start kit: Hard fewer goods, a shorter quiet time, a larger enemy', stockOf(g('hard'), base).food === 240 && stockOf(g('hard'), base).wood === 160 && quietOf(g('hard'), 240) === 180 && forceOf(g('hard'), 12) === 14 && forceOf(g('easy'), 1) === 1);
}
{ // words
  const page = readFileSync(new URL('../../index.html', import.meta.url), 'utf8'), main = readFileSync(new URL('../../js/main.js', import.meta.url), 'utf8'), how = readFileSync(new URL('../../docs/writing/how-to-play.md', import.meta.url), 'utf8');
  ok('the three buttons read Easy, Medium, Hard, and the keys stay', ['easy', 'standard', 'hard'].every((k) => new RegExp(`data-diff="${k}"[^>]*>.*?<span>${LEVEL_NAME[k]}</span>`).test(page)) && !/>Standard</.test(page));
  ok('each level has one line for the open match and one for a battle', Object.keys(LEVEL_NAME).every((k) => LEVEL_SAYS[k].length === 2 && LEVEL_SAYS[k].every((t) => t.length > 12 && t.length < 75 && !/iron|standard/i.test(t))));
  ok('the first screen has the place for it, and the page of wins says medium', /id="foe-says"/.test(page) && /LEVEL_NAME\[k\]\.toLowerCase\(\)/.test(main));
  ok('how to play tells of the three levels and of fields', /\*\*Easy\b/.test(how) && /\*\*Medium\b/.test(how) && /\*\*Hard\b/.test(how) && /sown again/.test(how) && !/Standard/.test(how));
}
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
