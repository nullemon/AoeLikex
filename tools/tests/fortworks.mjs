// node tools/tests/fortworks.mjs: the great gun and the water engine (js/fortworks.js): who may build it, one for each side, it turns, spares buildings and whoever stands close, and is saved.
import { Game } from '../../js/game.js'; import { freeze, thaw } from '../../js/save.js'; import { learn } from '../../js/improve.js'; import { BUILDINGS } from '../../js/data.js'; import { barred, boast } from '../../js/kingdoms.js';
let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) bad++; };
const start = (place) => { const g = new Game({ seed: 3, size: 128, difficulty: 'standard', place, age: 4 }); for (const p of g.players) for (const r in p.res) p.res[r] = 5000; return g; }, run = (g, t) => { for (let i = 0; i < t * 30; i++) g.tick(1 / 30); };
const PLACE = 'godavari';
const other = start(null); ok('not for Mewar and Amber', !!barred(other, 0, 'malik') && !!barred(other, 1, 'malik') && /no Malik/.test(other.placeBuilding(0, 'malik', 60, 60)));
const g = start(PLACE), s = g.map.starts[0]; ok('Ahmadnagar against Bijapur', g.players.map((p) => p.realm).join() === 'Ahmadnagar,Bijapur' && !barred(g, 0, 'malik') && !barred(g, 1, 'malik') && /great gun/.test(boast('Bijapur')));
let at = null; for (let r = 7; r < 22 && !at; r++) for (let a = 0; a < 40 && !at; a++) { const x = Math.round(s.x + Math.cos(a / 6.3) * r), y = Math.round(s.y + Math.sin(a / 6.3) * r); if (g.map.areaFree(x - 5, y - 5, 13) && g.canPlace(0, 'malik', x, y)) at = [x, y]; }
const b0 = g.placeBuilding(0, 'malik', ...at); ok('it is placed and paid', b0.type === 'malik' && g.players[0].res.iron === 4650); ok('only one', /already/.test(g.placeBuilding(0, 'malik', at[0] + 5, at[1])));
b0.dead = true; g.stand(b0, false); g.ents = g.ents.filter((e) => e !== b0); const b = g.addBuilding('malik', 0, ...at, true); let shots = 0, last = 0; const gaps = [];
const tick = (t) => { for (let i = 0; i < t * 30; i++) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'shoot' && e.sound === 'greatgun') { shots++; if (last) gaps.push(g.time - last); last = g.time; } g.events.length = 0; } };
const put = (n, a, d, type = 'swordsman') => Array.from({ length: n }, (_, k) => { const u = g.addUnit(type, 1, b.x + Math.cos(a) * d + (k % 4) * 0.45, b.y + Math.sin(a) * d + Math.floor(k / 4) * 0.45); u.firm = true; return u; });
b.dir = 1; const close = put(1, 0.8, 2.6); tick(6); ok('nobody is hit who stands close', !shots); close.forEach((u) => g.kill(u));
const troop = put(12, Math.PI * 1.25, 9), hp = () => troop.reduce((n, u) => n + Math.max(0, u.dead ? 0 : u.hp), 0), was = hp(), from = b.dir; tick(3); ok('it turns before it shoots', b.dir !== from && !shots); tick(4); ok('then it shoots', shots === 1); console.log('     one shot into twelve: lost', Math.round(was - hp()), 'of', was, 'dead', troop.filter((u) => u.dead).length);
ok('several are hit', troop.filter((u) => u.dead || u.hp < u.maxHp).length >= 4);
const text = freeze(g, null), h = thaw(text).game, c = h.ents.find((e) => e.type === 'malik'); ok('saved and loaded', c && c.dir === b.dir && Math.abs(c.cooldown - b.cooldown) < 0.01);
for (const u of put(12, Math.PI * 1.25, 9)) u.hp = u.maxHp = 5000; tick(60); ok('it loads for eighteen seconds', gaps.length >= 2 && gaps.every((q) => q > 17.5 && q < 24)); 
for (const u of g.ents) if (u.owner === 1 && u.kind === 'unit') g.kill(u); shots = 0; const hall = g.addBuilding('house', 1, Math.round(b.x) + 7, Math.round(b.y), true), hh = hall.hp; tick(25); ok('no building is a target', !shots && hall.hp === hh);
const w = g.ents.find((e) => e.type === 'town' && e.owner === 0); learn(g, 0, 'waterengine'); w.hp = w.maxHp * 0.4; w.lastHit = g.time; tick(5); ok('the engine waits while there is fighting', !w.wet); tick(7); ok('then it works', w.wet); tick(40); ok('and is gone when the fire is out', !w.wet && w.hp <= w.maxHp * 0.73);
ok('costs', BUILDINGS.malik.cost.iron > 300); console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
