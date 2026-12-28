// node tools/tests/fort.mjs : the Fort in an open match. Age, price, how many, room for people, arrows alone and with people inside, how it falls, that it is not in the battles.
import { Game } from '../../js/game.js';
import { BUILDINGS, popOf } from '../../js/data.js';
import { barred, mayTrain } from '../../js/kingdoms.js';
import { summon } from '../../js/campaigns.js';
BUILDINGS.fort.unseen = false; let bad = 0; const ok = (what, v, more = '') => { console.log(v ? '  ok  ' : '  BAD ', what, more); if (!v) bad++; };
const fresh = (age = 3) => { const g = new Game({ seed: 7, difficulty: 'easy', herds: false }); g.ai = null; g.players[0].age = age; g.players[1].age = age; g.players[0].res = { food: 5000, wood: 5000, stone: 5000, iron: 5000 }; return g; };
const spot = (g, near, far = 40) => { for (let r = 6; r < far; r++) for (let a = 0; a < 64; a++) { const x = Math.round(near.x + Math.cos(a / 10.2) * r), y = Math.round(near.y + Math.sin(a / 10.2) * r); if (g.map.inside(x, y) && g.map.inside(x + 7, y + 7) && g.canPlace(0, 'fort', x, y)) return [x, y]; } return null; };
const run = (g, s) => { const e = g.time + s; while (g.time < e && !g.over) { g.tick(1 / 30); g.events.length = 0; } };
let g = fresh(2), hall = g.ents.find((e) => e.type === 'town' && e.owner === 0); g.players[0].explored?.fill?.(1); g.revealAll();
ok('not before the Kila Age', /Kila/.test(g.placeBuilding(0, 'fort', 0, 0) || ''), g.placeBuilding(0, 'fort', 0, 0));
g = fresh(); g.revealAll(); hall = g.ents.find((e) => e.type === 'town' && e.owner === 0); let at = spot(g, hall); ok('there is room near the hall', !!at, String(at));
const was = g.players[0].res.stone, b = g.placeBuilding(0, 'fort', ...at); ok('it can be placed', typeof b === 'object', typeof b === 'string' ? b : ''); ok('650 stone are paid', was - g.players[0].res.stone === 650);
g.kill(b, 0); const n = []; for (let i = 0; i < 4; i++) { at = spot(g, hall, 60); n.push(at ? g.placeBuilding(0, 'fort', ...at) : 'no place'); } ok('three, not four', n.slice(0, 3).every((q) => typeof q === 'object') && /already have 3/.test(n[3]), String(n[3]));
g = fresh(); g.revealAll(); hall = g.ents.find((e) => e.type === 'town' && e.owner === 0); at = spot(g, hall); const room = () => { g.tick(1 / 30); return g.players[0].popCap; }; g.tick(1 / 30); const before = room(), f = g.addBuilding('fort', 0, ...at, true); ok('room for 20 more people', room() === popOf('town', 3) + 20, `${before} -> ${room()}`);
ok('five arrows alone', g.bows(f) === 5, g.bows(f)); const archers = Array.from({ length: 12 }, (_, i) => g.addUnit('archer', 0, f.x + 5 + i % 4, f.y + 5 + (i >> 2))); run(g, 0.2); g.cmdEnter(archers, f); run(g, 40);
ok('twelve archers go in', (f.guests || []).length === 12, (f.guests || []).length); ok('fifteen arrows at most', g.bows(f) === 15, g.bows(f)); g.cmdOut(f); run(g, 1);
g.ents.filter((e) => e.owner === 0 && e.kind === 'unit' && e.type === 'archer').forEach((e) => g.kill(e, 1));
const siege = (type, count, age = 4) => { // from open ground from which the fort can be reached
  const h = fresh(age); h.revealAll(); const t = h.ents.find((e) => e.type === 'town' && e.owner === 0), p = spot(h, t), k = h.addBuilding('fort', 1, ...p, true); k.seen = true; h.tick(1 / 30); const free = [];
  for (let r = 8; r < 24 && free.length < count; r++) for (let a = 0; a < 40 && free.length < count; a++) { const x = k.x + Math.cos(a / 6.4) * r, y = k.y + Math.sin(a / 6.4) * r; if (!h.map.inside(Math.floor(x), Math.floor(y)) || !h.map.passableAt(x, y, 0) || free.some((q) => Math.hypot(q[0] - x, q[1] - y) < 1.6)) continue; h.map.findPath(x, y, h.rect(k), undefined); if (h.map.reached) free.push([x, y]); }
  const men = free.map((q) => h.addUnit(type, 0, ...q)); h.cmdAttack(men, k); let s = 0; while (!k.dead && s < 300 && men.some((m) => !m.dead)) { h.tick(1 / 30); h.events.length = 0; s += 1 / 30; }
  return { n: men.length, fell: k.dead, s: Math.round(s), left: men.filter((m) => !m.dead).length, hp: Math.round(k.hp / k.maxHp * 100) }; };
const say = (r) => `${r.fell ? 'fell' : 'stands at ' + r.hp + '%'} after ${r.s} s, ${r.left} left`; let r;
r = siege('swordsman', 20); console.log('       20 swordsmen:', say(r)); ok('20 swordsmen do not break it', !r.fell);
r = siege('archer', 20); console.log('       20 archers:', say(r)); ok('20 archers do not break it', !r.fell);
r = siege('elephant', 10); console.log('       10 elephants:', say(r)); ok('10 elephants break it', r.fell);
r = siege('cannon', 6); console.log('       6 cannon:', say(r)); ok('6 cannon break it', r.fell);
r = siege('thrower', 6); console.log('       6 stone throwers:', say(r)); ok('6 stone throwers break it', r.fell);
ok('it trains the Royal Guard', g.trains(f).includes('guardsman'), g.trains(f).join(' ')); ok('and no soldier of another kingdom', g.trains(f).every((t) => mayTrain(g, 0, t)));
await summon('khanwa'); const m = new Game({ seed: 1, mission: 'khanwa' }); ok('not in the battles', !!barred(m, 0, 'fort'));
BUILDINGS.fort.unseen = true; ok('not before its pictures are there', !!barred(g, 0, 'fort')); BUILDINGS.fort.unseen = false;
console.log(bad ? bad + ' wrong' : 'all well'); process.exit(bad ? 1 : 0);
