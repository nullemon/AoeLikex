// node tools/tests/newstart.mjs [start <first> <last>|shelter|hall|battles <first> <last>]: with what an open match begins (js/levels.js START), who goes into halls, towers and houses and comes out
// when they fall, and a new Royal Hall for a kingdom that has lost everything. start: every region, size and side, from region <first> to <last> (0 to 8), about five seconds a land.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js'; import { BUILDINGS, NEW_HALL } from '../../js/data.js'; import { NAMES } from '../../js/regions.js'; import { GIFT } from '../../js/levels.js';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more ? '  (' + more + ')' : '')); if (!yes) bad++; };
const [part = 'all', first = 0, last = 0] = process.argv.slice(2), run = (g, t, each) => { for (let k = 0; k < t * 30 && !g.over; k++) { g.tick(1 / 30); if (each) each(g); g.events.length = 0; } };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), of = (g, o, type) => g.ents.filter((e) => e.owner === o && !e.dead && (!type || e.type === type)), men = (g, o) => of(g, o).filter((e) => e.kind === 'unit');
const spotFor = (g, size, x, y) => { for (let r = 0; r < 40; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r && g.map.areaFree(Math.round(x) + i - 2, Math.round(y) + j - 2, size + 4)) return [Math.round(x) + i, Math.round(y) + j]; throw new Error('no room'); };
const put = (g, type, o, x, y) => { const [i, j] = spotFor(g, BUILDINGS[type].size, x, y); return g.addBuilding(type, o, i, j, true); };

if (part === 'all' || part === 'start') for (const place of [null, ...NAMES].slice(+first, +last + 1)) for (const size of place ? [161, 188, 219] : [100, 152]) {
  const wrong = [], seen = {};
  for (const [seed, age] of [[1, 1], [2, 1], [3, 2], [4, 4]]) {
    const g = new Game({ seed, size, place, age, herds: false }), both = [];
    [0, 1].forEach((o) => {
      const s = g.map.starts[o], hall = { x: s.x, y: s.y + 0.5 }, say = (w) => wrong.push(`seed ${seed} side ${o}: ${w}`), v = of(g, o, 'villager'), mill = of(g, o, 'mill'), H = of(g, o, 'town')[0], heap = {};
      if (v.length !== 7) say(`${v.length} villagers`); if (mill.length !== 1) say(`${mill.length} mills`); else if (far(mill[0], hall) > 8.6) say('the mill is far');
      if (men(g, o).some((u) => !g.map.passableAt(u.x, u.y, o))) say('somebody stands in a wall');
      for (const type of ['berry', 'stone', 'iron']) {
        const l = g.ents.filter((e) => e.kind === 'node' && e.type === type && far(e, hall) <= 11).sort((a, b) => far(a, hall) - far(b, hall)); heap[type] = l.length; if (l.length < 4) { say(`${l.length} ${type}`); continue; }
        for (const e of [l[0], l[3]]) { let p = v[0], n = 0; for (const q of g.map.findPath(p.x, p.y, g.rect(e), o)) { n += far(p, q); p = q; } if (!g.map.reached || n > 24) say(`${type} is not reached`); }
        if (l.some((e) => H.plan && e.y > H.ty + 6 && e.y < H.ty + 9 && Math.abs(e.x - H.tx - 3) < 2)) say(`${type} before the gate`);
      }
      const o1 = g.map.starts[1 - o]; g.map.findPath(v[0].x, v[0].y, { x: o1.x, y: o1.y + 6 }, o); if (!g.map.reached) say('no way to the other town'); both.push(heap); seen[JSON.stringify(heap)] = 1;
    });
    if (JSON.stringify(g.players[0].res) !== JSON.stringify(g.players[1].res) || both[0].stone < 4 !== both[1].stone < 4) wrong.push('not alike');
  }
  ok(`${place || 'old land'} ${size}: hall, 7 villagers, a mill, fruit, stone and gold within reach, both sides`, !wrong.length, wrong.slice(0, 4).join('; '));
}
if (part === 'all' || part === 'shelter') {
  const start = (o = {}) => { const g = new Game({ seed: 2, size: 161, place: 'ganges', difficulty: 'standard', herds: false, ...o }); return g; };
  for (const o of [0, 1]) for (const [type, room] of [['town', 20], ['tower', 5], ['house', 5]]) for (const how of ['falls', 'falls after loading', 'falls while some step in']) {
    let g = start(), s = g.map.starts[o], b = type === 'town' ? of(g, o, 'town')[0] : put(g, type, o, s.x + 12, s.y), f = g.front(b), all = [];
    for (let k = 0; k < room + 2; k++) { const u = g.addUnit(k % 3 ? 'swordsman' : k % 2 ? 'archer' : 'villager', o, f.x + 0.5 + (k % 4) * 0.4, f.y + 0.5 + Math.floor(k / 4) * 0.4); u.mark = k + 1; u.hp = u.maxHp; all.push(u); }
    const horse = g.addUnit('horseman', o, f.x + 3, f.y + 3); ok2(g.walksIn(horse) === false);
    g.cmdEnter(all, b); const pop = g.players[o].pop;
    if (how === 'falls while some step in') { for (let k = 0; k < 1800 && !(b.guests && b.guests.length >= 2); k++) { g.tick(1 / 30); g.events.length = 0; } } else run(g, 40);
    const n = b.guests ? b.guests.length : 0, full = how === 'falls while some step in' || n === room;
    if (how === 'falls after loading') { g = thaw(freeze(g, null)).game; b = g.byId.get(b.id); }
    const inside = b.guests.map((u) => u.mark), hp = b.guests.map((u) => u.hp).join(); g.kill(b, 1 - o); const out = inside.map((m) => men(g, o).find((u) => u.mark === m)), now = out.every((u) => u && !u.dead && !u.housed && g.byId.get(u.id) === u && g.map.passableAt(u.x, u.y, o) && !(b.guests || []).length);
    const near = Math.max(...out.map((u) => Math.hypot(Math.max(b.tx - u.x, 0, u.x - b.tx - b.size), Math.max(b.ty - u.y, 0, u.y - b.ty - b.size)))), same = out.map((u) => u.hp).join() === hp, spread = new Set(out.map((u) => `${u.x},${u.y}`)).size === out.length;
    run(g, 1); const still = inside.every((m) => men(g, o).filter((u) => u.mark === m).length === 1);
    ok(`${o ? 'the rival\'s' : 'own'} ${type} ${how}: ${n} inside, all out at once, unhurt, on free ground beside it, each on his own spot`, full && now && same && near < 2.5 && spread && still && g.players[o].pop === pop, `${near.toFixed(1)} tiles away at most, people ${pop} and ${g.players[o].pop}`);
  }
  { // the bell, the count, the end of the match
    const g = start(), h = of(g, 0, 'town')[0], s = g.map.starts[0]; for (let k = 0; k < 21; k++) g.addUnit('villager', 0, s.x + 4.5 + (k % 5) * 0.3, s.y + 5.5 + (k % 4) * 0.3);
    g.cmdGather(of(g, 0, 'villager'), g.ents.find((e) => e.type === 'berry')); g.ring(0); run(g, 45); const inH = of(g, 0).filter((b) => b.type === 'house' && b.guests && b.guests.length).length, inside = of(g, 0).reduce((n, b) => n + (b.guests ? b.guests.length : 0), 0);
    ok('the bell fills the hall and then the houses', inside === 28 && h.guests.length === 20 && inH >= 1, `${inside} inside, ${h.guests.length} in the hall, ${inH} houses`);
    for (const u of men(g, 0)) g.kill(u); run(g, 5); ok('nobody is outside, 28 are inside: the match goes on', !g.over && g.players[0].pop === 28);
    g.allClear(0); run(g, 3); ok('all clear: everybody is out and at work again', of(g, 0, 'villager').length === 28 && of(g, 0, 'villager').every((u) => u.order));
  }
  { const g = start(); for (const u of of(g, 0, 'spearman')) g.kill(u); /* the first spearman must not strike himself */ const p = put(g, 'house', 0, g.map.starts[0].x + 12, g.map.starts[0].y), a = [0, 1, 2].map(() => g.addUnit('archer', 0, p.x + 2, p.y + 2)); g.cmdEnter(a, p); run(g, 10); g.addUnit('swordsman', 1, p.x + 3, p.y); g.projectiles.length = 0; const foe = of(g, 1, 'swordsman')[0], hp = foe.hp; run(g, 6); ok('no arrow flies from a house', p.guests.length === 3 && foe.hp === hp); }
  { const g = new Game({ seed: 2, size: 161, place: 'ganges', difficulty: 'standard', herds: false }), b = put(g, 'house', 1, g.map.starts[1].x - 10, g.map.starts[1].y), v = [0, 1, 2].map(() => g.addUnit('villager', 1, b.x + 2, b.y + 2)), ai = new AI(g, 1); g.cmdEnter(v, b); let was = 0; run(g, 60, () => { ai.update(1 / 30); was = Math.max(was, (b.guests || []).length); }); ok('the computer calls its people out of a house again', was === 3 && !b.guests.length); }
}
function ok2(yes) { if (!yes) { bad++; console.log('BAD  a horseman may not go in'); } }
if (part === 'all' || part === 'hall') for (const [hands, res] of [[2, 0], [5, 0], [1, 0]]) { // everything lost but two villagers, nothing in the stores
  const g = new Game({ seed: 3, size: 161, place: 'mewar', difficulty: 'standard', herds: false }), s = g.map.starts[0]; let said = '';
  for (const u of men(g, 0).filter((u) => u.type !== 'villager').concat(of(g, 0, 'villager').slice(hands))) g.kill(u);
  for (const b of of(g, 0).filter((e) => e.kind === 'building')) g.kill(b, 1); for (const e of g.events) if (e.type === 'say') said = e.text; for (const r in g.players[0].res) g.players[0].res[r] = res;
  run(g, 3); const lives = !g.over, v = of(g, 0, 'villager'), at = (type) => g.ents.filter((e) => e.kind === 'node' && e.type === type && !e.dead).filter((e) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([p, q]) => g.map.passable(e.tx + p, e.ty + q))).sort((a, b) => far(a, s) - far(b, s))[0];
  let t0 = 0, built = 0; const want = { wood: 'tree', stone: 'stone' };
  while (g.time < 1500 && !built && !g.over) {
    run(g, 1); const P = g.players[0].res, lack = ['stone', 'wood'].find((r) => P[r] < NEW_HALL[r]);
    if (!t0 && lack) { for (const u of v) { const o = u.order && (u.order.t === 'gather' ? u.order : u.order.then); if (!o || o.res !== lack) g.cmdGather([u], at(want[lack])); } }
    else if (!t0) { const [i, j] = spotFor(g, 6, s.x, s.y + 1), e = g.placeBuilding(0, 'town', i, j, v); if (e && e.type === 'town') t0 = g.time; else throw new Error(e); }
    if (of(g, 0, 'town').some((b) => b.built)) built = g.time;
  }
  ok(`${hands} villagers and empty stores: the match goes on, a new Royal Hall stands`, lives && built && g.players[0].popCap >= 10, `paid at ${Math.round(t0)} s, stands at ${Math.round(built)} s; told: ${said}`);
  if (built) { g.players[0].res.food = 50; ok('and it trains villagers', !g.cmdTrain(of(g, 0, 'town')[0], 'villager')); }
  for (const e of of(g, 0)) g.kill(e); run(g, 2); ok('with nobody and nothing left the match is lost', g.over === 'defeat');
}
// battles: every battle of the campaigns that begins with a hall or a camp and at least HOME.hands villagers has a mill and fruit, stone and gold near it (js/levels.js, homestead),
// and none of it stands on a road, before a gate, on a named place or on somebody's feet. battles 0 22, 23 45, 46 68: a third each, about a minute.
if (part === 'battles') {
  const { CAMPAIGNS, summon } = await import('../../js/campaigns.js'), { HOME, onFoot } = await import('../../js/levels.js'), all = CAMPAIGNS.flatMap((c) => c.chapters.map((h) => h.id)), WITHOUT = ['vellore'], LESS = { ranthambore: 'stone' }; // Vellore: how the camp is fed is the battle itself. Ranthambhor: the fort is so full that no heap of stone finds room; it lies close behind the north wall
  for (const id of all.slice(+first, +(process.argv[4] ?? all.length) + 1)) {
    await summon(id); const g = new Game({ seed: 2, difficulty: 'standard', mission: id }), v = of(g, 0, 'villager').filter((u) => !u.fled), hall = of(g, 0).filter((e) => (e.type === 'town' || e.type === 'camp') && !e.fled).sort((a, b) => (v.length ? far(a, v[0]) - far(b, v[0]) : 0))[0]; if (!hall || v.length < HOME.hands || WITHOUT.includes(id)) continue;
    const L = g.map.land, off = g.map.off, wrong = [], mill = of(g, 0, 'mill')[0], p = g.map.nearestPassable(Math.floor(hall.x), hall.ty + (hall.h || hall.size), 6), steps = onFoot(g.map, p[0], p[1], 30, 0), reach = (e, z) => { for (let k = 0; k < z; k++) for (const [a, b] of [[-1, k], [z, k], [k, -1], [k, z]]) if (steps.has(g.map.idx(e.tx + a, e.ty + b))) return true; return false; };
    if (!mill) wrong.push('no mill'); else {
      if (far(mill, hall) > 15) wrong.push(`mill ${far(mill, hall).toFixed(0)} tiles away`); if (!reach(mill, 2)) wrong.push('no way to the mill');
      for (const w of L.roads || []) { const l = (w.line || w).filter(Array.isArray); l.slice(1).forEach((q, k) => { for (let s = 0; s <= 1; s += 0.02) if (Math.hypot(l[k][0] + (q[0] - l[k][0]) * s + off - mill.x, l[k][1] + (q[1] - l[k][1]) * s + off - mill.y) < 1.4) { wrong.push('mill on a road'); s = 2; } }); }
      if (g.ents.some((e) => e.def && e.def.door && far(e, mill) < 4)) wrong.push('mill before a gate'); for (const [n, q] of Object.entries(L.marks || {})) if (Math.hypot(q[0] + off - mill.x, q[1] + off - mill.y) < 2.2) wrong.push('mill on ' + n);
    }
    for (const type of Object.keys(HOME.goods)) if (LESS[id] !== type && g.ents.filter((e) => e.kind === 'node' && e.type === type && far(e, hall) <= 15.5 && reach(e, 1)).length < 1) wrong.push('no ' + (type === 'iron' ? 'gold' : type) + ' near');
    if (men(g, 0).some((u) => !u.def.boat && !g.map.passableAt(u.x, u.y, u.owner))) wrong.push('somebody stands in a wall');
    ok(`${id}: a mill, fruit, stone and gold near the hall`, !wrong.length, wrong.join(', '));
  }
}
console.log(bad ? `${bad} wrong` : 'all fine'); process.exit(bad ? 1 : 0);
