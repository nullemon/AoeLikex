// node tools/tests/tallgrass.mjs: the tall grass (js/tallgrass.js). Does it stand in the same places every time and never on water, a road, a field, a tree,
// a well or a house; do feet lay it flat and does it rise again; does a saved game bring the trail back and an older one still open; and does it leave the game itself untouched?
globalThis.fetch ||= () => Promise.reject(new Error('no'));
const { Game } = await import('../../js/game.js'), { AI } = await import('../../js/ai.js'), { freeze, thaw } = await import('../../js/save.js'), { summon } = await import('../../js/campaigns.js');
const { tallGrass, meadow, Trodden, TallGrass, PASSES, RISE, MOST, HALF, DOWN, FINE } = await import('../../js/tallgrass.js'), { groundFields, within } = await import('../../js/ground.js'), { flora } = await import('../../js/flora.js');
const { T_GRASS } = await import('../../js/map.js');
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok  ' : 'BAD ', what, more); };
const strip = (s) => { const o = JSON.parse(s); delete o.at; delete o.luck; delete o.match; return o; }, same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const apart = (x, y, [x0, y0, x1, y1]) => { const dx = x1 - x0, dy = y1 - y0, t = Math.max(0, Math.min(1, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(x - x0 - dx * t, y - y0 - dy * t); };

// ---- where it stands
await summon('kalinga'); await summon('hydaspes');
const lands = [['an invented land', () => new Game({ seed: 3, size: 100 }), true], ['the Ganges', () => new Game({ seed: 5, size: 120, place: 'ganges' }), true], ['the Punjab', () => new Game({ seed: 5, size: 100, place: 'punjab' }), true],
  ['Mewar, dry hills', () => new Game({ seed: 5, size: 100, place: 'mewar' }), false], ['Kalinga', () => new Game({ mission: 'kalinga' }), true], ['the Hydaspes', () => new Game({ mission: 'hydaspes' }), true]];
let meadowGame = null;
for (const [name, make, much] of lands) {
  const g = make(), h = make(), G = tallGrass(g.map), H = tallGrass(h.map), map = g.map, N = map.size, F = groundFields(map), fl = flora(map);
  ok(`${name}: the same clumps every time`, G.n === H.n && same([...G.x], [...H.x]) && same([...G.y], [...H.y]) && same([...G.kind], [...H.kind]) && same([...G.pick], [...H.pick]), `${G.n} clumps`);
  ok(`${name}: ${much ? 'has stands of it' : 'has little, only by the water'}`, much ? G.n > 400 : G.n < 200);
  const node = new Set(map.nodes.map((o) => o.j * N + o.i)); let water = 0, bare = 0, road = 0, field = 0, tree = 0, mark = 0, house = 0, order = 0, out = 0, town = 0;
  const blds = g.ents.filter((e) => e.kind === 'building');
  for (let c = 0; c < G.n; c++) {
    const x = G.x[c], y = G.y[c], k = Math.floor(y) * N + Math.floor(x);
    if (map.terrain[k] !== T_GRASS) (F.wet[k] ? water++ : bare++);
    if (!map.inside(Math.floor(x), Math.floor(y)) || (map.steep && map.steep[k])) out++;
    if (F.roads.some((r) => apart(x, y, r) < 1.3)) road++;
    if (fl.fields.some((f) => within(f, x, y) > -0.5)) field++;
    if (node.has(k)) tree++;
    if (fl.marks.some((m) => Math.hypot(m.x - x, m.y - y) < 1.4)) mark++;
    if (map.land.kind && map.land.kind(x - map.off, y - map.off) !== '.') town++;
    if (c && G.sy[c] < G.sy[c - 1]) order++;
  }
  ok(`${name}: none in water, on bare earth, on rock or beyond the edge`, !water && !bare && !out, `${water} ${bare} ${out}`);
  ok(`${name}: none on a road or in a field`, !road && !field, `${road} ${field}`);
  ok(`${name}: none on a tree, a rock, a well, a cart, a resting cow or a holy tree`, !tree && !mark, `${tree} ${mark}`);
  ok(`${name}: none on the ground of a town, a field or a forest of the real map`, !town, `${town}`);
  ok(`${name}: sorted from the back to the front`, !order);
  // what is drawn: nothing where the player knows a house, and nothing given away about houses he has not seen
  const t = new TallGrass({}); t.fit(g); for (const b of blds) if (b.owner !== 0) delete b.seen; t.cover(g);
  for (let c = 0; c < G.n; c++) if (!t.hid[c] && blds.some((b) => b.owner === 0 && G.x[c] > b.tx - 0.3 && G.y[c] > b.ty - 0.3 && G.x[c] < b.tx + (b.w || b.size) + 0.3 && G.y[c] < b.ty + (b.h || b.size) + 0.3)) house++;
  let told = 0; for (let c = 0; c < G.n; c++) if (t.hid[c] && !blds.some((b) => b.owner === 0 && Math.hypot(Math.max(b.tx - G.x[c], 0, G.x[c] - b.tx - (b.w || b.size)), Math.max(b.ty - G.y[c], 0, G.y[c] - b.ty - (b.h || b.size))) < 4.6)) told++;
  ok(`${name}: none drawn in or against the player's houses and walls`, !house, `${house}`); ok(`${name}: houses the player has not seen leave no gap in it`, !told, `${told}`);
  if (name === 'the Ganges') meadowGame = make;
}
ok('no tall grass in a land of snow', (() => { const g = new Game({ seed: 3, size: 72 }); delete g.map.meadow; g.map.land.woods = 'snow'; const n = meadow(g.map).tiles.reduce((a, b) => a + b, 0); return n === 0; })());

// ---- feet lay it flat, and it rises again
const spot = (g) => { const G = tallGrass(g.map), M = meadow(g.map), N = g.map.size; for (let c = 0; c < G.n; c++) { const i = Math.floor(G.x[c]), j = Math.floor(G.y[c]); let all = true; for (let b = -2; b <= 2 && all; b++) for (let a = -3; a <= 3; a++) if (!M.tiles[(j + b) * N + i + a]) { all = false; break; } if (all) return { x: i + 0.5, y: j + 0.5 }; } return null; };
const walkers = (cls, x, y) => ({ kind: 'unit', def: { cls }, x: x - 2, y, px: x - 2, py: y });
const cross = (trod, e, x, now) => { for (e.x = e.px = x - 2; e.x < x + 2;) { e.px = e.x; e.x += 0.05; trod.step({ ents: [e], time: now }); } }; // one walk of four tiles straight through
{
  const g = meadowGame(), at = spot(g), T = new Trodden(g.map); ok('there is a meadow to walk through', !!at);
  const man = walkers('inf', at.x, at.y); let n = 0, half = 0; while (T.level(at.x, at.y, 0) < DOWN && n < 99) { cross(T, man, at.x, 0); n++; if (!half && T.level(at.x, at.y, 0) >= HALF) half = n; }
  ok(`flat after ${PASSES} men on foot, not sooner`, n >= PASSES - 1 && n <= PASSES + 1, `${n} passes, half down after ${half}`);
  ok('one man leaves it standing', (() => { const U = new Trodden(g.map); cross(U, man, at.x, 0); return U.level(at.x, at.y, 0) < HALF; })());
  const count = (cls) => { const U = new Trodden(g.map), e = walkers(cls, at.x, at.y); let k = 0; while (U.level(at.x, at.y, 0) < DOWN && k < 99) { cross(U, e, at.x, 0); k++; } return k; };
  const horse = count('cav'), tusker = count('elephant'); ok('horses and elephants lay it flat sooner', horse < n && tusker < horse && horse <= 4 && tusker <= 2, `${horse} horses, ${tusker} elephants`);
  ok('the trail is a lane: three quarters of a tile beside it the grass stands', T.level(at.x, at.y + 0.75, 0) === 0 && T.level(at.x, at.y - 0.75, 0) === 0);
  { const U = new Trodden(g.map), V = new Trodden(g.map); cross(U, walkers('elephant', at.x, at.y), at.x, 0); cross(V, walkers('cav', at.x, at.y), at.x, 0);
    ok('an elephant treads a broader lane than a horse, and still no blot', U.level(at.x, at.y + 0.7, 0) > 0.3 && V.level(at.x, at.y + 0.7, 0) < 0.05 && U.level(at.x, at.y + 1.25, 0) === 0, `${U.level(at.x, at.y + 0.7, 0).toFixed(2)} against ${V.level(at.x, at.y + 0.7, 0).toFixed(2)}`);
    const W = new Trodden(g.map), e = walkers('cav', at.x, at.y), ways = []; for (const [dx, dy] of [[1, -1], [-1, 1], [-1, -1], [1, 1]]) { for (let k = 0; k < 20; k++) { e.px = at.x - dx * 0.02; e.py = at.y - dy * 0.02; e.x = at.x + dx * 0.02; e.y = at.y + dy * 0.02; W.step({ ents: [e], time: 0 }); } ways.push(W.wayAt(at.x, at.y)); }
    ok('the grass lies the way the feet went: right, left, away, near', ways.join() === '0,1,2,3', ways.join());
    const again = new Trodden(g.map); again.load(W.save(0), 0); ok('and that is kept in a saved game', again.wayAt(at.x, at.y) === 3 && Math.abs(again.level(at.x, at.y, 0) - W.level(at.x, at.y, 0)) < 0.02); }
  const v0 = T.level(at.x, at.y, 0); ok('still flat a minute later... half way up... and standing again', T.level(at.x, at.y, 20) >= DOWN - 0.1 && T.level(at.x, at.y, RISE * 0.5) < DOWN && T.level(at.x, at.y, RISE * 0.5) > 0 && T.level(at.x, at.y, RISE * v0 + 1) === 0, `${v0.toFixed(2)} ${T.level(at.x, at.y, RISE * 0.5).toFixed(2)}`);
  for (let k = 0; k < 200; k++) cross(T, walkers('elephant', at.x, at.y), at.x, 0);
  ok(`an army's trail lies for ${Math.round(RISE * (MOST - DOWN) / 60)} minutes and no longer than ${Math.round(RISE * MOST / 60)}`, Math.abs(T.level(at.x, at.y, 0) - MOST) < 0.3 && T.level(at.x, at.y, RISE * MOST + 1) === 0);
  const still = walkers('inf', at.x, at.y + 4); still.x = still.px = at.x; for (let k = 0; k < 500; k++) T.step({ ents: [still], time: 0 }); ok('who stands still treads nothing down', T.level(at.x, at.y + 4, 0) === 0);
  const U = new Trodden(g.map), road = { kind: 'unit', def: { cls: 'cav' }, x: 0, y: 0, px: 0, py: 0 }, N = g.map.size, M = meadow(g.map); let off = null; for (let k = N * 3; k < N * N && !off; k++) if (!M.tiles[k] && !M.tiles[k + 1] && k % N > 2 && k % N < N - 3) off = [k % N + 0.5, Math.floor(k / N) + 0.5];
  for (let k = 0; k < 50; k++) { road.px = off[0]; road.py = off[1]; road.x = off[0] + 0.05; road.y = off[1]; U.step({ ents: [road], time: 0 }); } ok('nothing is remembered where no tall grass can stand', !U.v || U.save(0) === undefined);
}

// ---- in a real match: soldiers ordered through a meadow leave a trail; saving and loading
{
  const g = meadowGame(), at = spot(g), men = []; for (let k = 0; k < 12; k++) men.push(g.addUnit(k < 6 ? 'horseman' : 'spearman', 0, at.x - 3 + (k % 3) * 0.6, at.y - 1 + Math.floor(k / 3) * 0.6));
  g.cmdMove(men, at.x + 3, at.y); for (let n = 0; n < 30 * 12; n++) { g.tick(1 / 30); g.events.length = 0; }
  let v = 0, px = at.x, py = at.y; for (let b = -8; b <= 8; b++) for (let a = -4; a <= 4; a++) { const q = g.trod.level(at.x + a / 4, at.y + b / 4, g.time); if (q > v) { v = q; px = at.x + a / 4; py = at.y + b / 4; } } at.x = px; at.y = py; // where their lane runs
  ok('twelve soldiers who march through leave a trail', v >= HALF, v.toFixed(2));
  const text = freeze(g, null), s = JSON.parse(text); ok('the trail is in the saved game, as whole numbers', Array.isArray(s.grass) && s.grass[0] === g.map.size * FINE && s.grass.every(Number.isInteger), `${s.grass ? (s.grass.length - 1) / 2 : 0} points, ${JSON.stringify(s.grass || []).length} letters`);
  const back = thaw(text).game, w = back.trod.level(at.x, at.y, back.time); ok('and comes back when it is opened', Math.abs(v - w) < 0.02, `${v.toFixed(3)} ${w.toFixed(3)}`);
  ok('saved again it is the same', same(strip(freeze(back, null)).grass, strip(text).grass));
  ok('it rises after loading as it would have', Math.abs(back.trod.level(at.x, at.y, back.time + 30) - g.trod.level(at.x, at.y, g.time + 30)) < 0.02);
  delete s.grass; const old = thaw(JSON.stringify(s)).game; ok('a game saved before there was tall grass opens, its grass standing', old.trod.level(at.x, at.y, old.time) === 0 && old.ents.length === back.ents.length);
  s.grass = [77, 5, 100]; ok('a trail that does not fit the land is left out', thaw(JSON.stringify(s)).game.trod.level(at.x, at.y, 0) === 0);
  s.grass = 'x'; ok('and a broken one too', thaw(JSON.stringify(s)).game.trod.level(at.x, at.y, 0) === 0);
  ok('a fresh match has nothing of it in its saved game', !('grass' in JSON.parse(freeze(new Game({ seed: 2, size: 72 }), null))));
}

// ---- only for the eye: the same match with and without it ends up the same, to the last number
for (const [name, make, secs] of [['an open match against the computer', () => new Game({ seed: 11, size: 100, place: 'ganges' }), 150], ['the battle of Kalinga', () => new Game({ mission: 'kalinga' }), 60]]) {
  const run = (off) => { const g = make(), ai = new AI(g, 1); if (off) g.trod.step = () => {}; const s = g.map.starts[0], men = []; for (let k = 0; k < 10; k++) men.push(g.addUnit('horseman', 0, s.x + 4 + k % 5, s.y + 5 + Math.floor(k / 5))); g.cmdMove(men, g.map.starts[1].x, g.map.starts[1].y, true);
    for (let n = 0; n < secs * 30; n++) { g.tick(1 / 30); ai.update(1 / 30); g.events.length = 0; } const o = strip(freeze(g, ai)); const grass = o.grass; delete o.grass; return [JSON.stringify(o), grass, g]; };
  const [a, ga, g] = run(false), [b, gb] = run(true);
  ok(`${name}: with and without tall grass the same game`, a === b, `${a.length} letters`); ok(`${name}: and feet were counted meanwhile`, !!ga && !gb, `${ga ? (ga.length - 1) / 2 : 0} points`);
  ok(`${name}: nobody is hurt, slowed or hidden by it`, g.ents.every((e) => e.kind !== 'unit' || (e.def.speed > 0 && e.hp > 0)));
}

// ---- how long it takes
{
  const g = meadowGame(), at = spot(g), men = []; for (let k = 0; k < 400; k++) men.push({ kind: 'unit', def: { cls: k % 2 ? 'cav' : 'inf' }, x: at.x - 3 + (k % 20) * 0.3, y: at.y - 1 + Math.floor(k / 20) * 0.1, px: 0, py: 0 });
  const T = new Trodden(g.map), t0 = performance.now(); for (let n = 0; n < 300; n++) { for (const e of men) { e.px = e.x; e.x += 0.02; } T.step({ ents: men, time: n / 30 }); } const ms = (performance.now() - t0) / 300;
  ok('400 soldiers walking in it cost next to nothing in a step of the game', ms < 1, `${ms.toFixed(3)} ms a step`);
}
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
