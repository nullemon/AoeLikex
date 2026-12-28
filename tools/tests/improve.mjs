// node tools/tests/improve.mjs: the improvements (js/improve.js) are paid, take their time, work once for the whole side, can be saved, and are not in the campaign.
import { BUILDINGS } from '../../js/data.js'; import { homeOf } from '../../js/improve.js'; import { Game } from '../../js/game.js'; import { IMPROVEMENTS, offers, learn, load, pace, force, health, range } from '../../js/improve.js'; import { UNITS } from '../../js/data.js';
let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) bad++; }, near = (a, b) => Math.abs(a - b) < 1e-6;
const g = new Game({ seed: 3, size: 100, difficulty: 'standard' }), p = g.players[0], s = g.map.starts[0], run = (t) => { for (let i = 0; i < t * 30; i++) g.tick(1 / 30); };
for (const r in p.res) p.res[r] = 5000; p.age = 4;
const spot = {}; let n = 0; for (const at of new Set(Object.values(IMPROVEMENTS).map((m) => m.at))) spot[at] = g.addBuilding(at, 0, Math.round(s.x) - 12 + (n % 3) * 6, Math.round(s.y) + 8 + 6 * Math.floor(n++ / 3), true);
for (const k in IMPROVEMENTS) IMPROVEMENTS[k].unseen = false; // those that wait for their pictures as well
for (const k in IMPROVEMENTS) { const q = IMPROVEMENTS[k].after, all = []; for (let a = q; a; a = IMPROVEMENTS[a].after) all.push(a); if (q) ok(`${k} waits for the step before it`, !offers(g, spot[IMPROVEMENTS[k].at]).includes(k)); p.known = all; ok(`${k} is offered in its building`, offers(g, spot[IMPROVEMENTS[k].at]).includes(k)); p.known = []; } p.known = ['helmets'];
p.age = 1; ok('in the first age only plough, in the mill, and axe', offers(g, spot.mill).join() === 'plough' && offers(g, spot.storehouse).join() === 'axe' && !offers(g, spot.smithy).length && !!g.cmdTrain(spot.smithy, 'wootz')); p.age = 4;
const man = g.addUnit('spearman', 0, s.x, s.y), hp = man.maxHp, food = p.res.food;
ok('it can be bought', !g.cmdTrain(spot.smithy, 'coat')); ok('it is paid', p.res.food === food - 200);
ok('not offered a second time meanwhile', !offers(g, spot.smithy).includes('coat')); run(48); ok('not known before its time', !(p.known || []).includes('coat'));
run(4); ok('known after its time', p.known.includes('coat')); ok('those who are there gain health', man.maxHp === Math.round(hp * 1.15)); ok('new ones too', g.addUnit('spearman', 0, s.x, s.y).maxHp === man.maxHp);
ok('the other side does not', g.addUnit('spearman', 1, s.x + 30, s.y).maxHp === UNITS.spearman.hp); ok('not twice', !!g.cmdTrain(spot.smithy, 'coat'));
for (const k in IMPROVEMENTS) learn(g, 0, k); const cls = (c) => Object.values(UNITS).find((d) => d.cls === c && d.projectile !== 'arrow');
const E = 1.15 * 1.08 * 1.08; ok('they work', near(load(p, 10), 12) && near(pace(p, 'wood'), 1.15) && near(pace(p, 'iron'), 1.15) && near(force(p, cls('inf')), E) && near(force(p, cls('cav')), 1.15) && near(force(p, Object.values(UNITS).find((d) => d.projectile === 'arrow' && d.cls === 'archer')), E) && near(health(p, cls('elephant')), 1.15) && near(range(p, cls('gun')), cls('gun').range * 1.1));
ok('villagers do not fight better', force(p, UNITS.villager) === 1 && health(p, UNITS.villager) === 1); ok('nothing left to buy', Object.values(spot).every((b) => !offers(g, b).length));
// before the pictures of the smithy are there (js/standins.js) everything is as it was: the four old steps in their old houses, nothing new
p.known = []; BUILDINGS.smithy.unseen = true; for (const k in IMPROVEMENTS) if (IMPROVEMENTS[k].pic) IMPROVEMENTS[k].unseen = true; const old = { barracks: ['wootz', 'coat'], range: ['strings'], stable: ['stirrups'] }, spare = {};
for (const h in old) { spare[h] = g.addBuilding(h, 0, Math.round(s.x) + 14, Math.round(s.y) - 14 + 5 * Object.keys(spare).length, true); ok(`without a smithy: ${old[h].join(' and ')} in the house ${h}`, offers(g, spare[h]).join() === old[h].join()); }
ok('and nobody builds a smithy', typeof g.placeBuilding(0, 'smithy', Math.round(s.x) + 9, Math.round(s.y) + 9, []) === 'string'); BUILDINGS.smithy.unseen = false; ok('with a smithy they are there only', Object.values(spare).every((b) => !offers(g, b).length) && homeOf(g, 'wootz') === 'smithy');
p.known = []; g.mission = {}; ok('in the campaign the smith is not to be had, and wootz is made in the barracks', homeOf(g, 'wootz') === 'barracks' && typeof g.placeBuilding(0, 'smithy', 5, 5, []) === 'string'); ok('nothing in the campaign', Object.values(spot).every((b) => !offers(g, b).length));
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
