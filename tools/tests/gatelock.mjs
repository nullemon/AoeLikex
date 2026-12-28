// node tools/tests/gatelock.mjs: a gate can be locked (js/liftgate.js): nobody goes through, nobody is caught under it, it is saved, and the enemy still has to break it.
import { Game } from '../../js/game.js'; import { freeze, thaw } from '../../js/save.js'; import { doorway } from '../../js/liftgate.js';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more ? ': ' + more : '')); if (!yes) bad++; };
const g = new Game({ seed: 3, size: 100, place: 'ganges', difficulty: 'standard' }), s = g.map.starts[0], tick = (t) => { for (let i = 0; i < t * 30; i++) { g.tick(1 / 30); g.events.length = 0; } };
// a closed yard of wall, 10 by 10 tiles, with one gate in its side towards us; the trees and rocks there are taken away first
for (const e of g.ents.filter((q) => q.kind === 'node')) { g.stand(e, false); e.dead = true; } g.ents = g.ents.filter((e) => !e.dead);
const fits = (x, y) => { for (let j = -2; j < 17; j++) for (let i = -2; i < 13; i++) if (!g.map.inside(x + i, y + j) || !g.map.passable(x + i, y + j)) return false; return true; }; let X = 0, Y = 0; for (let r = 5; r < 45 && !X; r++) for (let a = 0; a < 40 && !X; a++) { const x = Math.round(s.x + Math.cos(a / 6.3) * r), y = Math.round(s.y + Math.sin(a / 6.3) * r); if (fits(x, y)) { X = x; Y = y; } }
ok('the ground is free', X > 0);
for (let i = 0; i < 11; i++) { g.addBuilding('wall', 0, X + i, Y, true); if (i < 4 || i > 7) g.addBuilding('wall', 0, X + i, Y + 10, true); if (i && i < 10) { g.addBuilding('wall', 0, X, Y + i, true); g.addBuilding('wall', 0, X + 10, Y + i, true); } }
const gate = g.addBuilding('gate_x', 0, X + 4, Y + 10, true), men = [0, 1, 2, 3, 4, 5].map((k) => g.addUnit(k < 4 ? 'swordsman' : 'horseman', 0, X + 3 + k % 3, Y + 4 + Math.floor(k / 3))), out = () => men.filter((u) => u.y > Y + 11).length, inside = () => men.filter((u) => u.x > X && u.x < X + 10 && u.y > Y && u.y < Y + 10.5).length;
g.cmdMove(men, X + 5, Y + 13); tick(20); ok('unlocked, everybody walks out', out() === 6, `${out()} of 6`);
g.cmdMove(men, X + 5, Y + 5); tick(20); ok('and in again', inside() === 6, `${inside()} of 6`);
ok('it can be locked', g.cmdLock([gate], true) === 1 && gate.locked && g.cmdLock([gate], true) === 0); g.cmdMove(men, X + 5, Y + 13); tick(25); ok('locked, nobody comes out', inside() === 6, `${inside()} of 6 inside`);
ok('nor through the wall of the enemy: he is kept out as before', doorway(gate).every(([i, j]) => !g.map.passable(i, j, 0) && !g.map.passable(i, j, 1)));
const h = thaw(freeze(g, null)).game, q = h.ents.find((e) => e.type === 'gate_x'); ok('saved and loaded it is still locked', q.locked === true && doorway(q).every(([i, j]) => !h.map.passable(i, j, 0)));
ok('unlocked again', g.cmdLock([gate], false) === 1 && !gate.locked); g.cmdMove(men, X + 5, Y + 13); tick(20); ok('they walk out again', out() === 6, `${out()} of 6`);
// locked while they walk through
g.cmdMove(men, X + 5, Y + 4); let under = 0; for (let t = 0; t < 600 && !under; t++) { g.tick(1 / 30); under = men.filter((u) => doorway(gate).some(([i, j]) => Math.floor(u.x) === i && Math.floor(u.y) === j)).length; } g.cmdLock([gate], true);
ok('nobody is caught under it', under > 0 && !men.some((u) => doorway(gate).some(([i, j]) => Math.floor(u.x) === i && Math.floor(u.y) === j)), `${under} stood there`); tick(10); ok('and nobody stands in a wall', men.every((u) => g.map.passable(Math.floor(u.x), Math.floor(u.y), 0))); g.cmdLock([gate], false);
g.cmdMove(men, X + 5, Y + 4); tick(20); ok('afterwards all of them can walk again', inside() === 6, `${inside()} of 6`);
// the enemy breaks a locked gate
g.cmdLock([gate], true); for (const u of men) { u.hp = u.maxHp = 5000; } const foes = Array.from({ length: 8 }, (_, k) => g.addUnit('swordsman', 1, X + 2 + k, Y + 14)); const hp = gate.hp; g.cmdAttack ? g.cmdAttack(foes, gate) : 0; tick(20); ok('the enemy can break it', gate.hp < hp || gate.dead, `${Math.round(hp)} -> ${Math.round(gate.hp)}`);
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
