// Higher ground (js/highground.js, B4): a quarter harder down from a slope, a quarter weaker up at it; only beside painted hills, only in open matches; the computer uses it.   node tools/tests/highground.mjs
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { high, edge, climb, shoots, sign } from '../../js/highground.js'; import { UNITS } from '../../js/data.js';
let bad = 0; const ok = (t, x) => { console.log(x ? 'ok  ' : 'BAD ', t); if (!x) bad++; };
const g = new Game({ seed: 1, size: 188, place: 'mewar', difficulty: 'standard', age: 2 }), m = g.map, N = m.size; let slopes = 0, wrong = 0; const spots = [];
for (let j = 3; j < N - 3; j++) for (let i = 3; i < N - 3; i++) if (high(m, i + 0.5, j + 0.5)) { slopes++; if (m.steep[j * N + i]) wrong++; if (m.passable(i, j)) spots.push([i + 0.5, j + 0.5]); }
ok(`${slopes} tiles of slope, none on the closed hill`, slopes > 200 && !wrong);
let pair = null; for (const [x, y] of spots) { for (let q = 0; q < 16 && !pair; q++) { const a = x + Math.cos(q / 8 * Math.PI) * 5, b = y + Math.sin(q / 8 * Math.PI) * 5; if (m.passableAt(a, b) && !high(m, a, b) && m.lineClear(x, y, a, b)) pair = [{ x, y }, { x: a, y: b }]; } if (pair) break; }
const [up, low] = pair; ok('down 1.25, up 0.75, level 1', edge(m, up, low) === 1.25 && edge(m, low, up) === 0.75 && edge(m, up, up) === 1);
const hit = (from, to, type, game = g) => { const a = game.addUnit(type, 0, from.x, from.y), b = game.addUnit('elephant', 1, to.x, to.y), h = b.hp; game.damage({ ...UNITS[type], atk: 40 }, 0, a, b); const d = h - b.hp; game.kill(a); game.kill(b); return d; };
const l = hit(low, low, 'archer'), d = hit(up, low, 'archer'), u = hit(low, up, 'archer'); ok(`an arrow: level ${l.toFixed(1)}, down ${d.toFixed(1)}, up ${u.toFixed(1)}`, d > l * 1.2 && u < l * 0.8);
ok('a sword does not care', Math.abs(hit(up, low, 'swordsman') - hit(low, up, 'swordsman')) < 1e-6); ok('nor the stones of an engine', !shoots(UNITS.thrower) && !shoots(UNITS.cannon) && shoots(UNITS.archer) && shoots(UNITS.javelin));
{ // the little arrows in the panel: only when the ground counts
  const a = g.addUnit('archer', 0, up.x, up.y), s = g.addUnit('spearman', 0, up.x, up.y), b = g.addUnit('archer', 0, low.x, low.y), e = g.addUnit('archer', 1, up.x, up.y), w = (u) => { const q = sign(g, u); return q ? q.at + (q.up ? '+' : '-') : ''; };
  ok('the sign: beside the attack of an archer above, beside the armour of a spearman, nothing below', w(a) === 'atk+' && w(s) === 'armor+' && w(b) === ''); ok('an enemy above has it too', w(e) === 'atk+');
  b.order = { t: 'attack', id: e.id }; ok('who shoots uphill is told', w(b) === 'atk-'); g.mission = { tasks: () => [] }; ok('no sign in a battle', !sign(g, a) && !sign(g, b)); g.mission = null; for (const u of [a, s, b, e]) g.kill(u);
}
g.mission = { tasks: () => [] }; ok('in a battle of a campaign nothing changes', Math.abs(hit(up, low, 'archer') - hit(low, up, 'archer')) < 1e-6); g.mission = null;
{ const f = new Game({ seed: 1, size: 188, place: 'ganges', difficulty: 'standard' }); let n = 0; for (let j = 3; j < f.map.size - 3; j++) for (let i = 3; i < f.map.size - 3; i++) if (high(f.map, i, j)) n++; ok('in a flat land there is none', n === 0); }
{ // the computer: an archer who is on his way to an enemy takes his stand on the slope
  const ai = new AI(g, 1); let done = false; for (const [x, y] of spots) { if (done) break; for (let q = 0; q < 16; q++) { const t = { x: x + Math.cos(q / 8 * Math.PI) * 5.5, y: y + Math.sin(q / 8 * Math.PI) * 5.5 }, s = { x: x - Math.cos(q / 8 * Math.PI) * 2.5, y: y - Math.sin(q / 8 * Math.PI) * 2.5 }; if (!m.passableAt(t.x, t.y) || !m.passableAt(s.x, s.y) || high(m, s.x, s.y) || !m.lineClear(s.x, s.y, x, y)) continue; const a = g.addUnit('archer', 1, s.x, s.y), e = g.addUnit('spearman', 0, t.x, t.y); a.order = { t: 'attack', id: e.id, auto: true }; climb(ai, [a]); if (a.order && a.order.t === 'move') { done = high(m, a.order.x, a.order.y); break; } g.kill(a); g.kill(e); } } ok('the computer sends an archer up the slope', done); }
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
