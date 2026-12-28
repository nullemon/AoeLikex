// node tools/tests/bigsiege.mjs: the great siege machines (js/bigsiege.js), with made-up sizes of pictures: twelve of them and forty men through a gate, over a ford and through a village; room, rows, turning, narrow lanes, the Siege Yard, who strikes them, saved games.
import { Game } from '../../js/game.js'; import { UNITS, BUILDINGS } from '../../js/data.js'; import { bigsiege, stands, way } from '../../js/bigsiege.js'; import { freeze, thaw } from '../../js/save.js'; import { T_WATER, T_FORD } from '../../js/map.js'; import * as orders from '../../js/orders.js';
import { readFileSync } from 'node:fs';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more !== '' ? '  (' + more + ')' : '')); if (!yes) bad++; };
const pic = (w, h) => ({ pixel: 2, dirs: [0, 1, 2, 3, 4, 5, 6, 7], anims: { idle: [0, 1] }, frames: Array(8).fill([0, 0, w, h, w / 2, h - 30, 0]) });
const NEW = { units: { stonethrower: pic(330, 310), mahashila: pic(320, 280), rathamusala: pic(300, 260), siegegun: pic(270, 170), ram: pic(280, 210), cannon: pic(221, 158) } }, KINDS = ['thrower', 'mahashila', 'rathamusala', 'siegegun', 'ram'], far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const sizes = () => JSON.stringify(Object.entries(UNITS).map(([k, d]) => [k, d.radius, d.space, d.great, d.hub]));

// 1. the sizes come with the pictures
{ const before = sizes(), man = JSON.parse(readFileSync(new URL('../../assets/sprites/manifest.json', import.meta.url))), had = !!man.units.siegegun; bigsiege(man);
  if (!had && stands(man.units.stonethrower)[0] < 290) ok('with the old pictures nothing changes', sizes() === before);
  bigsiege(NEW); ok('with the new ones the machines grow', KINDS.every((k) => UNITS[k].great && UNITS[k].radius >= 1), KINDS.map((k) => k + ' ' + UNITS[k].radius).join(', ')); ok('the cannon stays as it is, nobody else grows', !UNITS.cannon.great && !UNITS.elephant.great && !UNITS.camelgun?.great);
  bigsiege({ units: { cannon: pic(221, 158) } }); ok('and without the pictures they are small again', sizes() === before); ok('a siege gun with the cannon’s picture is no larger than a cannon', UNITS.siegegun.radius === UNITS.cannon.radius); bigsiege(NEW); }
if (process.env.SMALL) bigsiege({ units: {} });

// A bare field of 90 by 50 tiles in an open match. Whatever grew there is gone.
function field(age = 4) {
  const g = new Game({ seed: 3, size: 128, difficulty: 'standard', age }), m = g.map, N = m.size, c = N >> 1, x0 = c - 45, y0 = c - 25; for (const p of g.players) { p.popCap = 200; for (const r in p.res) p.res[r] = 5000; }
  for (const e of [...g.ents]) if (e.kind !== 'unit' && e.x > x0 - 3 && e.x < x0 + 93 && e.y > y0 - 3 && e.y < y0 + 53) { if (e.kind === 'building' || e.kind === 'node') g.stand(e, false); e.dead = true; g.byId.delete(e.id); }
  g.ents = g.ents.filter((e) => !e.dead && e.kind !== 'unit'); for (let j = 0; j < 50; j++) for (let i = 0; i < 90; i++) { const k = (y0 + j) * N + x0 + i; m.terrain[k] = 0; m.block[k] = m.occ[k] = m.side[k] = 0; } m.deep = null; m.shifted();
  g.checkVictory = () => {}; const at = (x, y) => [x0 + x, y0 + y]; return { g, m, at, x0, y0, wet: (x, y, t) => { m.terrain[(y0 + y) * N + x0 + x] = t; } };
}
const run = (g, t, each = () => false) => { for (let k = 0; k < t * 30; k++) { g.tick(1 / 30); if (each(k)) return k / 30; } return t; };
// the deepest two machines have been inside each other, in parts of what they may
const inside = (list) => { let low = 9; for (const a of list) for (const b of list) if (a.id < b.id && !a.dead && !b.dead) low = Math.min(low, far(a, b) / (a.def.radius + b.def.radius)); return low; };
const host = (F, x, y) => { const big = [], men = []; for (let k = 0; k < 12; k++) big.push(F.g.addUnit(KINDS[k % 5], 0, ...F.at(x + (k % 3) * 3.2, y + Math.floor(k / 3) * 3.2))); for (let k = 0; k < 40; k++) men.push(F.g.addUnit(['spearman', 'archer', 'swordsman', 'horseman'][k % 4], 0, ...F.at(x + 11 + (k % 5), y + Math.floor(k / 5) * 1.3))); return { big, men, all: [...big, ...men] }; };

// 2. twelve machines and forty men: a gate, a ford, a village; as a crowd and in a formation
const LONG = +process.env.LONG || 400;
function pass(name, build, kind) {
  const F = field(), { g, at } = F; build(F); const H = host(F, 5, 19); g.tick(1 / 30); const [tx, ty] = at(66, 25); if (kind) orders.march(g, H.all, tx, ty, { kind }); else g.cmdMove(H.all, tx, ty);
  let low = 9, deep = 0, n = 0, close = 0, looks = 0; const t = run(g, LONG, (k) => { if (k % 5) return false; { const q = inside(H.big); looks++; if (q < 0.8) close++; if (q < low) low = q; } for (const b of H.big) for (const u of H.men) { n++; if (far(b, u) < b.def.radius * 0.6) deep++; } return H.all.every((u) => !u.order && !u.path); });
  const over = H.all.filter((u) => u.x < at(41, 0)[0]);
  ok(`${name}${kind ? ' in ' + kind : ''}: all are through`, !over.length, over.length ? over.length + ' left: ' + over.slice(0, 6).map((u) => `${u.type} ${(u.x - F.x0).toFixed(1)},${(u.y - F.y0).toFixed(1)} ${u.order?.t}`).join('; ') : t.toFixed(0) + ' s');
  ok('   and have come to rest', t < LONG, t.toFixed(0) + ' s'); ok('   no two machines inside each other on the way', low > 0.6 && close < looks * 0.03, `${low.toFixed(2)}, closer than 0.8 in ${close} of ${looks} looks`); ok('   no man under a machine', deep < n * 0.004, `${deep} of ${n}`);
  ok('   at the goal they stand apart', inside(H.big) > 0.9, inside(H.big).toFixed(2)); ok('   each with room round it, no wheel in a wall', H.big.every((u) => g.map.room(Math.floor(u.x), Math.floor(u.y), 0) === 2)); return H;
}
const gate = (F) => { const { g, x0, y0 } = F; g.addBuilding('gate_y', 0, x0 + 32, y0 + 23, true); for (let y = 0; y < 50; y++) if (y < 23 || y > 26) g.addBuilding('wall', 0, x0 + 32, y0 + y, true); };
const ford = (F) => { for (let y = 0; y < 50; y++) for (let x = 30; x < 35; x++) F.wet(x, y, y >= 23 && y < 28 ? T_FORD : T_WATER); F.m.deep = null; F.m.shifted(); };
const village = (F) => { const { g, x0, y0 } = F; for (let i = 0; i < 4; i++) for (let j = 0; j < 12; j++) { const s = BUILDINGS.house.size; g.addBuilding('house', 0, x0 + 24 + i * (s + (i === 1 ? 3 : 1)), y0 + j * (s + 1) + (j > 6 ? 2 : 0), true); } };
const only = process.argv[2]; if (!only || only === 'big') for (const [n, b] of [['gate', gate], ['ford', ford], ['village', village]].filter((q) => !process.argv[3] || q[0] === process.argv[3])) for (const k of n === 'gate' ? [null, 'line', 'column'] : n === 'ford' ? [null, 'line'] : [null, 'column']) pass(n, b, k);
if (only === 'big') { console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0); }


// 3. a lane that is too narrow: it goes round; is there no way round, it squeezes through and is never stuck
const row = (F, x, y0, y1, but = []) => { for (let y = y0; y < y1; y++) if (!but.includes(y)) F.g.addBuilding('wall', 1, F.x0 + x, F.y0 + y, true); }, gone = (F, x) => { for (let y = 0; y < 50; y++) for (const i of [x]) F.wet(i, y, T_WATER); F.m.shifted(); };
{ const F = field(), { g, at } = F; for (let y = 0; y < 50; y++) F.wet(32, y, y === 25 || (y > 35 && y < 40) ? T_FORD : T_WATER); F.m.deep = null; F.m.shifted(); const a = g.addUnit('thrower', 0, ...at(24, 25.5)), b = g.addUnit('spearman', 0, ...at(24, 24)); let ya = 0, yb = 0; for (const u of [a, b]) { u.order = { t: 'move', x: at(42, 25)[0], y: at(42, 25)[1] }; } run(g, 90, () => { if (Math.abs(a.x - at(32.5, 0)[0]) < 0.6) ya = a.y - F.y0; if (Math.abs(b.x - at(32.5, 0)[0]) < 0.6) yb = b.y - F.y0; return !a.order && !b.order; });
  ok('a ford of one tile: the machine goes round by the broad one', ya > 35 && a.x > at(40, 0)[0], ya.toFixed(1)); ok('   and a man through it', yb > 24 && yb < 27, yb.toFixed(1)); }
{ const F = field(), { g, at } = F; for (let y = -3; y < 53; y++) F.wet(32, y, y === 25 ? T_FORD : T_WATER); F.m.deep = null; F.m.shifted(); const a = g.addUnit('mahashila', 0, ...at(24, 20)); g.cmdMove([a], ...at(42, 25)); const t = run(g, 90, () => a.x > at(38, 0)[0]); ok('is there no other way it squeezes through', a.x > at(38, 0)[0], t.toFixed(0) + ' s'); }
{ const F = field(), { g, at, x0, y0 } = F; g.addBuilding('fence_gate_y', 0, x0 + 32, y0 + 24, true); for (let y = 0; y < 50; y++) if (y < 24 || y > 26) g.addBuilding('fence', 0, x0 + 32, y0 + y, true); const a = g.addUnit('ram', 0, ...at(24, 20)); g.cmdMove([a], ...at(42, 25)); const t = run(g, 90, () => a.x > at(38, 0)[0]); ok('the small gate of a fence lets it through', a.x > at(38, 0)[0], t.toFixed(0) + ' s'); }
// two that meet in a gate
{ const F = field(), { g, at } = F; gate(F); const a = g.addUnit('thrower', 0, ...at(24, 25)), b = g.addUnit('mahashila', 0, ...at(41, 25)), c = g.addUnit('ram', 0, ...at(33, 25)); g.tick(1 / 30); g.cmdMove([a], ...at(42, 25)); g.cmdMove([b], ...at(22, 25)); let low = 9; const t = run(g, 120, () => { low = Math.min(low, inside([a, b, c])); return a.x > at(39, 0)[0] && b.x < at(26, 0)[0]; }); ok('two that meet in a gate, with a third standing in it, come past each other', t < 120, t.toFixed(0) + ' s'); ok('   and never one through the other', low > 0.6, low.toFixed(2)); }

// 4. round a corner it keeps clear of the wall
{ const F = field(), { g, at, x0, y0 } = F; g.addBuilding('barracks', 0, x0 + 30, y0 + 20, true); const a = g.addUnit('thrower', 0, ...at(28, 30)); g.cmdMove([a], ...at(40, 18)); let near = 9; const S = BUILDINGS.barracks.size; run(g, 60, () => { near = Math.min(near, Math.hypot(Math.max(x0 + 30 - a.x, 0, a.x - x0 - 30 - S), Math.max(y0 + 20 - a.y, 0, a.y - y0 - 20 - S))); return !a.order; }); ok('round the corner of a house it keeps clear of the wall', near > 0.9 && !a.order, near.toFixed(2)); }

// 5. it turns step by step, and fires only when it looks at its target
{ const F = field(), { g, at } = F, a = g.addUnit('thrower', 0, ...at(30, 25)); a.dir = 0; run(g, 0.3); g.cmdMove([a], ...at(20, 25)); let was = a.dir, jump = 0; const seen = new Set([0]); run(g, 3, () => { const d = Math.min((a.dir - was + 8) % 8, (was - a.dir + 8) % 8); jump = Math.max(jump, d); seen.add(a.dir); was = a.dir; return false; }); ok('it turns by eighths', jump === 1 && a.dir === 4 && seen.size === 5, [...seen].join(' '));
  const h = g.addBuilding('house', 1, F.x0 + 30, F.y0 + 24, true); run(g, 2); a.cooldown = 0; g.cmdAttack([a], h); let shot = null; run(g, 20, () => { if (g.projectiles.length) shot = a.dir; return shot !== null; }); ok('and fires when it looks that way', shot === 0 || shot === 1 || shot === 7, String(shot)); }

// 6. no farther shot with the larger body, and men stand round it and not in it
{ const reach = (k) => { const F = field(), { g, at } = F, a = g.addUnit(k, 0, ...at(20, 25)), h = g.addBuilding('house', 1, F.x0 + 45, F.y0 + 24, true); g.cmdAttack([a], h); run(g, 60, () => g.projectiles.length > 0); return h.tx - a.x; }, big = reach('thrower'); bigsiege({ units: {} }); const small = reach('thrower'); bigsiege(NEW); ok('it shoots as far as before', Math.abs(big - small) < 0.3, `${big.toFixed(1)}, before ${small.toFixed(1)}`); }
{ const F = field(), { g, at } = F, a = g.addUnit('thrower', 1, ...at(40, 25)); a.firm = 1; a.hp = a.maxHp = 1e5; const men = []; for (let k = 0; k < 14; k++) men.push(g.addUnit('swordsman', 0, ...at(30 + (k % 2), 20 + k * 0.7))); g.tick(1 / 30); g.cmdAttack(men, a); let low = 9; run(g, 14, (k) => { if (k > 200) for (const u of men) low = Math.min(low, far(u, a)); return false; }); const hits = men.filter((u) => u.anim === 'attack' || u.anim === 'guard'), sides = new Set(hits.map((u) => Math.round(Math.atan2(u.y - a.y, u.x - a.x) / (Math.PI / 2))));
  ok('those who strike it stand outside its body', low > a.def.radius, low.toFixed(2)); ok('   many at once, on more than one side', hits.length >= 8 && sides.size >= 2, `${hits.length} men, ${sides.size} sides`); }

// 7. out of the Siege Yard: six come out, stand beside each other in the open, the way to the yard stays free
{ const F = field(), { g, at, x0, y0 } = F, y = g.addBuilding('siegeyard', 0, x0 + 30, y0 + 20, true), out = []; for (let k = 0; k < 6; k++) { const u = g.spawn(y, KINDS[k % 5]); out.push(u); run(g, 4); } run(g, 30); ok('six out of the Siege Yard stand free of each other', inside(out) > 0.9, inside(out).toFixed(2)); ok('   and of the house', out.every((u) => g.dist({ x: u.x, y: u.y, kind: 'point' }, y) > 0.5 && F.m.room(Math.floor(u.x), Math.floor(u.y), 0) === 2)); ok('   and have come to rest', out.every((u) => !u.order)); }

// 8. rows of their own
{ const F = field(), H = host(F, 5, 10); for (const [name, at] of [['a crowd', F.g.formation(...F.at(50, 25), H.all)], ['the line', orders.placesAt(F.g, H.all, 'line', ...F.at(50, 25), 0)]]) { const P = H.all.map((u) => ({ u, ...at.get(u) })); let low = 9, foot = 9; for (const p of P) for (const q of P) { if (p === q || !p.u.def.great) continue; const d = far(p, q) / (p.u.def.radius + q.u.def.radius); if (q.u.def.great) low = Math.min(low, d); else foot = Math.min(foot, d); } ok(`in ${name} every machine has its own ground`, P.length === 52 && low >= 1 && foot >= 0.95, `machines ${low.toFixed(2)}, men ${foot.toFixed(2)}`); } }

// 9. saved games: with small machines, opened when they have grown, and the other way about
{ bigsiege({ units: {} }); const F = field(), { g, at } = F, list = []; for (let k = 0; k < 6; k++) list.push(g.addUnit(KINDS[k % 5], 0, ...at(20 + (k % 3) * 1.4, 20 + Math.floor(k / 3) * 1.4))); g.tick(1 / 30); g.cmdMove(list, ...at(40, 25)); run(g, 3); const text = freeze(g, null); bigsiege(NEW); const h = thaw(text).game, own = h.ents.filter((e) => e.def.great); ok('an old save opens and its machines are great', own.length === 6);
  run(h, 75); ok('   they sort themselves out and arrive', own.every((u) => !u.order) && inside(own) > 0.85, inside(own).toFixed(2)); const b = thaw(freeze(h, null)).game; run(b, 2); ok('   and a save with great ones opens', b.ents.filter((e) => e.def.great).length === 6); }

console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
