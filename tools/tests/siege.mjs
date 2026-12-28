// node tools/tests/siege.mjs: what breaks walls in the open match, who rides down the engines, and the word of advice
import { Game } from '../../js/game.js'; import { UNITS, BUILDINGS } from '../../js/data.js'; import { hacking, mayTrain } from '../../js/kingdoms.js'; import { freeze, thaw } from '../../js/save.js';
import { summon } from '../../js/campaigns.js'; await summon('haldighati');
let bad = 0; const ok = (what, yes) => { console.log((yes ? 'ok   ' : 'BAD  ') + what); if (!yes) bad++; };
const start = (place, age, mission) => new Game({ seed: 7, size: 120, difficulty: 'standard', place, age, mission });
const loss = (g, by, on) => { const s = g.map.starts[0], u = g.addUnit(by, 1, s.x + 6, s.y + 6), t = g.addUnit(on, 0, s.x + 7, s.y + 6), was = t.hp; g.damage(u.def, 1, u, t); const d = was - t.hp; g.kill(u); g.kill(t); return d; };
const g = start('godavari', 4), m = start(null, undefined, 'haldighati');
for (const r of ['horseman', 'rajput']) { const d = UNITS[r]; ok(`${r} hits engines half as hard again in an open match`, Math.abs(loss(g, r, 'thrower') - (d.atk * 1.5 - 2)) < 0.01); ok(`${r} as ever in a battle`, Math.abs(loss(m, r, 'cannon') - (d.atk - 1)) < 0.01); }
ok('the Savar twice as hard, as before', Math.abs(loss(g, 'savar', 'cannon') - (UNITS.savar.atk * 2 - 1)) < 0.01);
ok('swords on walls as before', UNITS.swordsman.bonus.building === 1.5);
const s = g.map.starts[0]; let at = null; for (let r = 8; r < 30 && !at; r++) for (let a = 0; a < 60 && !at; a++) { const x = Math.round(s.x + Math.cos(a / 9.5) * r), y = Math.round(s.y + Math.sin(a / 9.5) * r); if (g.map.areaFree(x - 4, y - 4, 9)) at = [x, y]; }
const gate = g.addBuilding('gate_x', 1, ...at, true); const men = Array.from({ length: 5 }, (_, k) => g.addUnit('swordsman', 0, at[0] + 0.4 + k * 0.7, at[1] + 1.8)); g.cmdAttack ? g.cmdAttack(men, gate) : 0;
let since = 0; for (let i = 0; i < 30 * 20 && since < 10; i++) { g.tick(1 / 30); g.events.length = 0; since = hacking(g) ? since + 1 / 30 : 0; }
ok('five swordsmen at a gate: advice after ten seconds', since >= 10 && !gate.dead); console.log('     the gate stands at', Math.round(gate.hp), 'of', gate.maxHp);
const e = g.addUnit('elephant', 0, at[0], at[1] + 5); ok('not when he has an elephant', !hacking(g)); g.kill(e); men[0].dead = true; ok('not for four men', !hacking(g)); men[0].dead = false;
g.stats[0].advised = true; ok('said once, also after loading', thaw(freeze(g)).game.stats[0].advised === true);
for (const [place, age, want] of [['ganges', 2, true], ['kaveri', 2, false]]) { const q = start(place, age); UNITS.mahashila.unseen = false; ok(`${q.players[0].realm} ${want ? 'has' : 'has not'} the Mahashilakantaka, and the Stone Thrower ${want ? 'has not' : 'has'}`, mayTrain(q, 0, 'mahashila') === want && mayTrain(q, 0, 'thrower') === !want); UNITS.mahashila.unseen = true; ok('without its pictures everybody has the Stone Thrower', mayTrain(q, 0, 'thrower') && !mayTrain(q, 0, 'mahashila')); }
for (const k of ['elephant', 'thrower', 'cannon', 'mahashila']) ok(`${UNITS[k].name}: its text begins with what it is for`, UNITS[k].desc.startsWith('Breaks walls'));
{ // the cart with maces against swordsmen, and riders against it
  const q = start('ganges', 2), s = q.map.starts[0]; for (const u of [...q.ents]) if (u.kind === 'unit' && !u.dead) q.kill(u); /* nobody else joins in */ const fight = (own, foes) => { const A = own.map(([t, n]) => Array.from({ length: n }, (_, k) => q.addUnit(t, 0, s.x + 8 + k * 0.7, s.y + 8))).flat(), B = foes.map(([t, n]) => Array.from({ length: n }, (_, k) => q.addUnit(t, 1, s.x + 8 + k * 0.7, s.y + 11))).flat(); q.cmdAttack(A, B[0]); q.cmdAttack(B, A[0]); for (let i = 0; i < 30 * 90 && A.some((u) => !u.dead) && B.some((u) => !u.dead); i++) { q.tick(1 / 30); q.events.length = 0; } const r = [A, B].map((x) => x.filter((u) => !u.dead).length); for (const u of [...A, ...B]) if (!u.dead) q.kill(u); return r; };
  const a = fight([['rathamusala', 1]], [['spearman', 4]]), b = fight([['rathamusala', 1]], [['horseman', 4]]); console.log('     one cart against four spearmen:', a.join(' to '), '; against four horsemen:', b.join(' to ')); ok('the cart beats four spearmen', a[0] === 1 && !a[1]); ok('four horsemen bring it down', !b[0] && b[1] > 0);
}
{ // nobody without a weapon strikes: every unit is told to attack; one without a number for atk walks there instead, and health stays a number whatever happens
  const q = start('ganges', 2), s = q.map.starts[0], bare = [], wrong = [];
  for (const [type, d] of Object.entries(UNITS).sort((x, y) => (x[1].atk > 0) - (y[1].atk > 0))) { // those without a weapon first, while no arrow of another is in the air
    const armed = typeof d.atk === 'number' && d.atk > 0; if (!armed) bare.push(type); if (d.atk !== undefined && !Number.isFinite(d.atk)) wrong.push(type + ': atk is not a number');
    const u = q.addUnit(type, 0, s.x + 8, s.y + 8), t = q.addUnit('swordsman', 1, s.x + 9, s.y + 8); if (!u) continue; q.cmdAttack([u], t); if (!armed && u.order && u.order.t === 'attack') wrong.push(type + ': took the order to attack');
    u.order = { t: 'attack', id: t.id }; let blows = 0; for (let i = 0; i < 91; i++) { if (i < 90) q.tick(1 / 30); else q.damage(d, 0, u, t); blows += q.events.filter((e) => e.type === 'bleed' && e.from === u.id).length; q.events.length = 0; } // also when a battle gives him the order behind the game's back
    if (!Number.isFinite(t.hp) || !Number.isFinite(u.hp)) wrong.push(type + ': health is not a number'); if (!armed && blows) wrong.push(type + ': struck without a weapon');
    for (const e of [u, t]) if (!e.dead) q.kill(e);
  }
  console.log('     without a weapon:', bare.join(', ')); for (const w of wrong) console.log('     ' + w); ok('a unit without a weapon that is told to attack walks there; health stays a number', !wrong.length);
}
console.log(bad ? bad + ' bad' : 'all well'); process.exit(bad ? 1 : 0);
