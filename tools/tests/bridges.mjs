// Bridges (js/bridges.js): who crosses, which boats pass, where they stand on open maps, that nothing changes as long as there are no pictures, saves, and how the computer uses them.
//   node tools/tests/bridges.mjs [land|cross|boats|build|save|rival|war]
import assert from 'node:assert/strict';
import { Game } from '../../js/game.js';
import { AI } from '../../js/ai.js';
import { UNITS } from '../../js/data.js';
import { freeze, thaw } from '../../js/save.js';
import { NAMES } from '../../js/regions.js';
import { waters } from '../../js/dock.js';
import { unseen, lay, fit, middle, landings, tilesOf, lift, mine, under, kindFor, WIDE, LIFT } from '../../js/bridges.js';

const STEP = 1 / 30, run = (g, s, each) => { for (let n = 0; n < s * 30; n++) { g.tick(STEP); if (each) each(); } };
const seen = (on) => { unseen.wood = unseen.stone = !on; };
const open = (o = {}) => { const g = new Game({ seed: 1, size: 161, place: 'odisha', ...o }); for (const p of g.players) for (const r in p.res) p.res[r] = 5000; g.players[0].explored.fill(1); return g; };
const empty = (g) => { for (const e of g.ents) if (e.kind === 'unit' || e.kind === 'beast') { e.dead = true; g.byId.delete(e.id); } g.ents = g.ents.filter((e) => !e.dead); };
const signs = (g) => Buffer.from(g.map.terrain).toString('base64') + g.map.nodes.map((n) => n.type + n.i + ',' + n.j).join(' ');

const parts = {
  land() { // online: no picture, no bridge, the same land as ever. With them: a bridge here and there, a ford left, a way from hall to hall
    seen(false); const was = signs(open()), old = open(); assert.equal(old.map.deck, null); assert.deepEqual(old.map.bridges, []); assert.equal(kindFor(4), null);
    seen(true); const g = open(), again = open(); assert.notEqual(signs(g), was); assert.equal(signs(g), signs(again), 'the same seed, the same land'); assert.deepEqual(g.map.bridges, again.map.bridges);
    unseen.stone = true; assert.equal(kindFor(4), 'wood'); assert.equal(kindFor(1), 'wood'); seen(true); assert.equal(kindFor(4), 'stone'); assert.equal(kindFor(2), 'wood');
    let over = 0; for (const place of NAMES) { const age = 1 + NAMES.indexOf(place) % 4, { map } = open({ place, age, seed: 5 }), N = map.size; assert(map.bridges.length, place + ' has none'); assert(map.terrain.includes(3), place + ' has no ford left');
      for (const b of map.bridges) { assert.equal(b[0], age > 2 ? 'stone' : 'wood'); assert.equal(b[4] % 2, 0); for (const [i, j] of tilesOf(b)) assert(map.passable(i, j), `${place}: ${b} is not open at ${i}, ${j}`); const [p, q] = landings(b, 1); for (const e of [p, q]) assert(map.dry(e.x, e.y) && map.passableAt(e.x, e.y), place + ' the landing lies in the water'); map.findPath(p.x, p.y, q); assert(map.reached); }
      const [a, c] = map.starts; map.findPath(a.x + 4, a.y + 4, { x: c.x + 4, y: c.y + 4 }); assert(map.reached, place); if (map.land.way.some(([i, j]) => map.deck[j * N + i])) over++; }
    assert(over >= 4, 'the high road leads over a bridge on some of them: ' + over);
    assert.equal(new Game({ mission: null, seed: 1 }).map.deck, null, 'the invented land has none');
  },
  cross() { // an army with carts, elephants and machines comes over it in good time, nobody walks beside it, nobody stays behind
    seen(true); for (const age of [1, 4]) {
      const g = open({ age }); empty(g); const b = g.map.bridges[0], [p, q] = landings(b, 8), men = [], T = ['spearman', 'archer', 'horseman', 'warelephant', 'cannon', 'ram', 'supplycart', 'villager'].filter((t) => UNITS[t]);
      for (let n = 0; n < 40; n++) { const at = g.map.nearestPassable(Math.floor(p.x) + n % 6 - 3, Math.floor(p.y) - Math.floor(n / 6) + 3, 9); men.push(g.addUnit(T[n % T.length], 0, at[0] + 0.5, at[1] + 0.5)); }
      const N = g.map.size, wet = new Set(); for (let k = 0; k < N * N; k++) if (g.map.terrain[k] === 3) g.map.block[k]++; g.map.shifted(); // no ford to go round by
      g.cmdMove(men, q.x, q.y); let on = 0; run(g, 100, () => { for (const u of men) { const k = Math.floor(u.y) * N + Math.floor(u.x); if (g.map.deck[k]) on = Math.max(on, 1 + men.filter((v) => under(g.map, v.x, v.y)).length); else if (g.map.terrain[k] === 2) wet.add(u.type); } });
      const over = men.filter((u) => Math.hypot(u.x - q.x, u.y - q.y) < Math.hypot(u.x - p.x, u.y - p.y)); assert.equal(over.length, 40, `only ${over.length} of 40 came over ${b}: ${men.filter((u) => !over.includes(u)).map((u) => u.type)}`); assert.equal(wet.size, 0, [...wet].join()); assert(on > 5);
      const m = middle(b); assert.equal(lift(g.map, m.x, m.y), LIFT[b[0]]); assert.equal(lift(g.map, p.x, p.y), 0); assert(WIDE >= 5, 'room for a machine of three tiles');
    }
  },
  boats() { // under one of stone; one of wood stops them, and nobody swims up a pier
    seen(true); for (const kind of ['wood', 'stone']) {
      const g = open({ place: 'ganges', age: 4 }); empty(g); const big = g.map.bridges.filter((b) => b[4] > 12)[0]; assert(big, 'no bridge over the broad river'); lay(g.map, g.map.bridges.map((b) => [kind, ...b.slice(1)]));
      const F = g.map.afloat, m = middle(big), N = g.map.size, [w, h] = big[3] === 'x' ? [0, 1] : [1, 0], find = (s) => { for (let r = 6; r < 14; r++) for (let c = -6; c <= 6; c++) { const x = Math.floor(m.x + w * r * s + h * c), y = Math.floor(m.y + h * r * s + w * c); if (F[y * N + x]) return { x: x + 0.5, y: y + 0.5 }; } return null; }, a = find(-1), c = find(1); assert(a && c);
      const of = waters(g.map).of, one = of[Math.floor(a.y) * N + Math.floor(a.x)] === of[Math.floor(c.y) * N + Math.floor(c.x)]; assert.equal(one, kind === 'stone', kind + ': the water on both sides');
      const u = g.addUnit('gunghurab', 0, a.x, a.y), v = g.addUnit('warboat', 0, a.x, a.y + 1); g.cmdMove([u], c.x, c.y); g.cmdMove([v], c.x, c.y); let below = false; run(g, 60, () => { for (const e of [u, v]) if (under(g.map, e.x, e.y)) below = true; });
      const near = (e) => Math.hypot(e.x - c.x, e.y - c.y) < 7; assert.equal(near(u) && near(v), kind === 'stone', kind); assert.equal(below, kind === 'stone');
      const s = g.addUnit('archer', 0, m.x, m.y); run(g, 3); assert(under(g.map, s.x, s.y), 'a man stands on the bridge'); v.x = v.px = m.x + w * 4; v.y = v.py = m.y + h * 4; v.order = v.path = null; const man = g.addUnit('spearman', 0, a.x, a.y); g.ents = g.ents.filter((e) => e !== man); g.byId.delete(man.id); man.housed = true; v.guests = [man]; v.hp = 0; g.kill(v); run(g, 40); assert(!man.swim && g.map.dry(man.x, man.y), 'he is ashore');
    }
  },
  build() { // nobody builds on it, and it cannot be struck
    seen(true); const g = open({ age: 4 }), b = g.map.bridges[0], m = middle(b); for (const t of ['house', 'wall', 'tower', 'gate_x']) assert(!g.canPlace(0, t, Math.floor(m.x), Math.floor(m.y)), t); assert.match(g.whyNot(0, 'house', Math.floor(m.x), Math.floor(m.y)), /bridge/); assert(!g.ents.some((e) => e.type === 'bridge')); assert.equal(g.map.occ[g.map.idx(Math.floor(m.x), Math.floor(m.y))], 0);
    assert.equal(fit('wood', 0, 0, () => 'dry'), null); assert.equal(fit('wood', 0, 0, () => 'wet'), null); assert.deepEqual(fit('stone', 10, 10, (i) => (i >= 8 && i <= 12 ? 'wet' : 'dry')), ['stone', 7, 8, 'x', 8]); assert.equal(fit('stone', 10, 10, (i) => (i >= 8 && i <= 12 ? 'wet' : i === 14 ? 'no' : 'dry')), null, 'it does not end at a rock');
  },
  save() { // a saved game keeps its bridges, one from before keeps its fords
    seen(true); const g = open(); run(g, 3); const text = freeze(g, new AI(g, 1)), c = thaw(text).game; assert.deepEqual(c.map.bridges, g.map.bridges); assert.equal(signs(c), signs(g));
    seen(false); const d = thaw(text).game; assert.deepEqual(d.map.bridges, g.map.bridges, 'even where the pictures are missing'); assert.equal(signs(d), signs(g));
    const old = open(); run(old, 3); const was = freeze(old, new AI(old, 1)); assert(!was.includes('"bridges"'), 'nothing new in a save without them'); seen(true); const e = thaw(was).game; assert.equal(e.map.deck, null); assert.equal(signs(e), signs(old));
  },
  rival() { // the computer meets an army at the bridge before its town, and sets a watchtower there
    seen(true); let g = null, q = null; for (const place of NAMES) for (const seed of [1, 2, 3]) if (!q) { g = open({ place, seed, difficulty: 'hard' }); q = mine(g, 1).filter((o) => o.d > 16)[0]; } assert(q, 'no bridge near the town of the computer');
    const ai = new AI(g, 1), s = g.map.starts[1], far = landings(q.b, 4).sort((a, b) => Math.hypot(b.x - s.x, b.y - s.y) - Math.hypot(a.x - s.x, a.y - s.y))[0], own = [];
    for (let n = 0; n < 16; n++) own.push(g.addUnit('spearman', 1, s.x + 5 + n % 4, s.y + 5 + (n >> 2))); const tower = ai.outlook({ x: s.x, y: s.y }); assert(tower && Math.hypot(tower[0] - q.at.x, tower[1] - q.at.y) < 9, 'the watchtower stands by the bridge'); assert(!under(g.map, tower[0], tower[1])); g.addBuilding('lookout', 1, tower[0], tower[1], true);
    for (let n = 0; n < 6; n++) { const p = g.map.nearestPassable(Math.floor(far.x) + n % 3, Math.floor(far.y) + (n >> 1), 6); g.addUnit('spearman', 0, p[0] + 0.5, p[1] + 0.5).firm = true; }
    let there = 0; run(g, 40, () => { ai.update(STEP); there = Math.max(there, own.filter((u) => !u.dead && Math.hypot(u.x - q.at.x, u.y - q.at.y) < 14).length); }); assert(there >= 8, `only ${there} of 16 went to the bridge`);
  },
  war() { // a match of the computer against an idle town: its columns come over the bridge
    seen(true); const g = open({ place: 'godavari', difficulty: 'hard', age: 3 }), ai = new AI(g, 1); g.players[1].popCap = 100; const s = g.map.starts[1]; for (let n = 0; n < 24; n++) g.addUnit(n % 3 ? 'swordsman' : 'archer', 1, s.x + 6 + n % 6, s.y + 6 + (n / 6 | 0)); ai.lastAttack = -999; ai.wave = 20;
    let over = new Set(), came = 0; for (let n = 0; n < 30 * 420 && came < 10; n++) { g.time = Math.max(g.time, 900); g.tick(STEP); ai.update(STEP); if (n % 15) continue; came = 0; for (const u of g.ents) if (u.owner === 1 && u.kind === 'unit' && !u.dead) { if (under(g.map, u.x, u.y)) over.add(u.id); if (Math.hypot(u.x - g.map.starts[0].x, u.y - g.map.starts[0].y) < 30) came++; } }
    assert(came >= 10, `only ${came} reached the town`); assert(over.size >= 8, `only ${over.size} went over a bridge`);
  },
};
for (const k of process.argv[2] ? [process.argv[2]] : Object.keys(parts)) { parts[k](); console.log('ok', k); }
