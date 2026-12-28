// node tools/tests/improve.mjs: the improvements (js/improve.js) are paid, take their time, work once for the whole side, can be saved, and are not in the campaign.
import { Game } from '../../js/game.js'; import { IMPROVEMENTS, offers, learn, load, pace, force, health, range } from '../../js/improve.js'; import { UNITS } from '../../js/data.js';
let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) bad++; }, near = (a, b) => Math.abs(a - b) < 1e-6;
const g = new Game({ seed: 3, size: 100, difficulty: 'standard' }), p = g.players[0], s = g.map.starts[0], run = (t) => { for (let i = 0; i < t * 30; i++) g.tick(1 / 30); };
for (const r in p.res) p.res[r] = 5000; p.age = 4;
const spot = {}; let n = 0; for (const at of new Set(Object.values(IMPROVEMENTS).map((m) => m.at))) spot[at] = g.addBuilding(at, 0, Math.round(s.x) - 12 + (n % 3) * 6, Math.round(s.y) + 8 + 6 * Math.floor(n++ / 3), true);
for (const k in IMPROVEMENTS) IMPROVEMENTS[k].unseen = false; // those that wait for their pictures as well
for (const k in IMPROVEMENTS) ok(`${k} is offered in its building`, offers(g, spot[IMPROVEMENTS[k].at]).includes(k));
p.age = 1; ok('in the first age only plough, in the mill, and axe', offers(g, spot.mill).join() === 'plough' && offers(g, spot.storehouse).join() === 'axe' && !offers(g, spot.barracks).length && !!g.cmdTrain(spot.barracks, 'wootz')); p.age = 4;
const man = g.addUnit('spearman', 0, s.x, s.y), hp = man.maxHp, food = p.res.food;
ok('it can be bought', !g.cmdTrain(spot.barracks, 'coat')); ok('it is paid', p.res.food === food - 200);
ok('not offered a second time meanwhile', !offers(g, spot.barracks).includes('coat')); run(48); ok('not known before its time', !(p.known || []).includes('coat'));
run(4); ok('known after its time', p.known.includes('coat')); ok('those who are there gain health', man.maxHp === Math.round(hp * 1.15)); ok('new ones too', g.addUnit('spearman', 0, s.x, s.y).maxHp === man.maxHp);
ok('the other side does not', g.addUnit('spearman', 1, s.x + 30, s.y).maxHp === hp); ok('not twice', !!g.cmdTrain(spot.barracks, 'coat'));
for (const k in IMPROVEMENTS) learn(g, 0, k); const cls = (c) => Object.values(UNITS).find((d) => d.cls === c && d.projectile !== 'arrow');
ok('the ten work', near(load(p, 10), 12) && near(pace(p, 'wood'), 1.15) && near(pace(p, 'iron'), 1.15) && near(force(p, cls('inf')), 1.15) && near(force(p, cls('cav')), 1.15) && near(force(p, Object.values(UNITS).find((d) => d.projectile === 'arrow' && d.cls === 'archer')), 1.15) && near(health(p, cls('elephant')), 1.15) && near(range(p, cls('gun')), cls('gun').range * 1.1));
ok('villagers do not fight better', force(p, UNITS.villager) === 1 && health(p, UNITS.villager) === 1); ok('nothing left to buy', Object.values(spot).every((b) => !offers(g, b).length));
p.known = []; g.mission = {}; ok('nothing in the campaign', Object.values(spot).every((b) => !offers(g, b).length));
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
