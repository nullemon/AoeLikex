// The row of everything in training and study (js/works.js, C1): what it lists, in which order, how far it is, and nothing of the enemy's.   node tools/tests/works.mjs
import { Game } from '../../js/game.js'; import { running } from '../../js/works.js'; import { begin } from '../../js/vidya.js';
let bad = 0; const ok = (t, x) => { console.log(x ? 'ok  ' : 'BAD ', t); if (!x) bad++; };
const g = new Game({ seed: 1, size: 144, difficulty: 'standard' }), s = g.map.starts[0], t = g.map.starts[1], put = (type, o, c, n = 4) => { for (let r = 7; r < 34; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r && g.map.areaFree(Math.round(c.x) + i - 1, Math.round(c.y) + j - 1, n + 2)) return g.addBuilding(type, o, Math.round(c.x) + i, Math.round(c.y) + j, true); };
ok('nothing at the start', running(g).length === 0);
for (const p of g.players) for (const r in p.res) p.res[r] = 9000; g.enterAge(0, 3); g.enterAge(1, 3); const b = put('barracks', 0, s), v = put('vidya', 0, s), e = put('barracks', 1, t), hall = g.ents.find((x) => x.type === 'town' && x.owner === 0);
g.cmdTrain(e, 'spearman'); ok('what the enemy trains is not told', running(g).length === 0);
g.cmdTrain(b, 'spearman'); g.cmdTrain(b, 'spearman'); g.cmdTrain(hall, 'villager'); const err = begin(g, v, 'calendar'); ok('a study begins ' + (err || ''), !err);
let w = running(g); ok('three buildings at work', w.length === 3); ok('the study stands first, the men behind it', w[0].kind === 'study' && w[0].id === v.id && w[1].kind === 'unit');
const men = () => running(g).find((x) => x.id === b.id); ok('one more waits behind the first', men().more === 1); const l = men().left; for (let i = 0; i < 60; i++) g.tick(1 / 20); const m = men(); ok('it goes on: ' + l.toFixed(1) + ' then ' + m.left.toFixed(1) + ' s', m.part > 0 && Math.abs(l - m.left - 3) < 0.2);
g.cmdCancel(b, 0); g.cmdCancel(b, 0); ok('called off: gone from the row', !men()); const plain = JSON.stringify(running(g)); ok('only plain data', JSON.parse(plain).length === 2);
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
