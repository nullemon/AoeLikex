// The Boat Yard (js/dock.js). node tools/tests/dock.mjs [lands|yard|fish|war|save|rival|helm]   without a word: all but lands, rival and helm
import assert from 'node:assert/strict';
import { Game } from '../../js/game.js';
import { AI } from '../../js/ai.js';
import { UNITS, BUILDINGS } from '../../js/data.js';
import { freeze, thaw } from '../../js/save.js';
import { NAMES } from '../../js/regions.js';
import { waters, navigable, banksOf, yardBar, nextShoal, cmdFish, OUT, facing } from '../../js/dock.js';

const STEP = 1 / 30, run = (g, s, each) => { for (let n = 0; n < s * 30; n++) { g.tick(STEP); if (each) each(); } };
const open = (place = 'odisha', o = {}) => { const g = new Game({ seed: 3, size: 161, place, ...o }); for (const p of g.players) for (const r in p.res) p.res[r] = 5000; g.players[0].explored.fill(1); return g; };
const spot = (g, who = 0) => { const s = g.map.starts[who]; return banksOf(g, s, 90).find(([, x, y]) => !yardBar(g, who, x, y)); };
const yard = (g, who = 0) => { const at = spot(g, who); assert(at, 'no plot'); return g.addBuilding('dock', who, at[1], at[2], true); };
const count = (g, f) => g.ents.filter((e) => !e.dead && f(e)).length;

const parts = {
  lands() {
    for (const place of process.env.LAND ? process.env.LAND.split(',') : NAMES) for (const size of [161, 188, 219]) {
      const g = new Game({ seed: +process.env.SEED || 5, size, place }), w = waters(g.map).list.map((q) => q.length), near = g.map.starts.map((s) => Math.round((banksOf(g, s, 110)[0] || [NaN])[0])), fish = count(g, (e) => e.def.wet);
      console.log(place.padEnd(13), size, 'waters', (w.join(' ') || 'none').padEnd(32), 'steps to the bank', near.join(' / '), 'shoals', fish);
      assert.equal(navigable(g), w.length > 0); assert.equal(fish > 0, w.length > 0); if (w.length) assert(near.every((n) => n < 60), 'a side is far from the water'); if (g.map.land.broad) assert(Math.max(...near) <= Math.min(...near) * 1.6 || Math.abs(near[0] - near[1]) <= 6, `unequal ways to the water: ${near}`);
      const s = g.map.starts; g.map.findPath(s[0].x + 4, s[0].y + 4, { x: s[1].x + 4, y: s[1].y + 4 }); assert(g.map.reached, 'the sides are cut off from each other');
    }
  },
  yard() {
    const dry = open('mewar'); assert(!navigable(dry)); assert(!dry.canPlace(0, 'dock', 40, 40)); assert.match(dry.whyNot(0, 'dock', 40, 40), /broad enough/); assert.equal(count(dry, (e) => e.def.wet), 0);
    const g = open(), v = g.ents.filter((e) => e.type === 'villager' && e.owner === 0), at = spot(g), s = g.map.starts[0], ages = g.readyToAdvance(0);
    assert(!g.canPlace(0, 'dock', s.x + 8, s.y + 8)); assert.match(g.whyNot(0, 'dock', Math.round(s.x + 8), Math.round(s.y + 8)), /bank|stands|way/);
    for (const u of v) { const q = g.map.nearestPassable(at[1] + 2, at[2] + 2, 9); u.x = q[0] + 0.5; u.y = q[1] + 0.5; }
    const b = g.placeBuilding(0, 'dock', at[1], at[2], v); assert(b); const wood = g.players[0].res.wood; assert.equal(wood, 5000 - BUILDINGS.dock.cost.wood); run(g, 60); assert(b.built, 'not built ' + b.progress);
    const wet = (x, y) => g.map.terrain[g.map.idx(x, y)] === 2 || waters(g.map).of[g.map.idx(x, y)] > 0; const [ox, oy] = OUT[b.look]; assert(wet(Math.floor(b.x + ox * 3.5), Math.floor(b.y + oy * 3.5)), 'it does not look out over the water');
    b.hp = 300; g.cmdBuild(v, b); run(g, 25); assert(b.hp > 300, 'villagers mend it'); assert.equal(g.readyToAdvance(0), ages, 'it does not count for the next age');
    assert.deepEqual(g.trains(b), ['fisher']); g.players[0].age = 4; assert.deepEqual(g.trains(b), ['fisher', 'warboat', 'rivergalbat', 'gunghurab']); assert(UNITS.warboat.age === 2);
    g.cmdTrain(b, 'warboat'); b.hp = 0; g.kill(b); run(g, 1); assert.equal(g.map.block[g.map.idx(at[1], at[2])], 0, 'the place is free again');
  },
  fish() {
    const g = open(), b = yard(g), food = g.players[0].res.food; g.cmdTrain(b, 'fisher'); run(g, 21); const u = g.ents.find((e) => e.type === 'fisher'); assert(u && u.order.t === 'fish', 'it goes to work by itself');
    let seen = 0; run(g, 150, () => { seen = Math.max(seen, u.carry ? u.carry.n : 0); }); const got = g.players[0].res.food - food + UNITS.fisher.cost.food | 0; assert(seen >= 19.9); const rate = (g.players[0].res.food - food) / 150; console.log('  one boat brings', rate.toFixed(2), 'food a second'); assert(rate > 0.25 && rate < 0.75, 'rate ' + rate);
    u.lastHit = g.time; run(g, 25); assert(u.order && u.order.t === 'fish'); // it fled and goes on
    const s = g.byId.get(u.order.id); if (s) s.amount = 0.01; run(g, 90); assert(u.order && u.order.id !== (s && s.id), 'the next shoal');
    for (const e of g.ents) if (e.def.wet) e.amount = 0; u.carry = null; run(g, 5); assert(!u.order, 'it waits when there is none');
    assert(g.ents.filter((e) => e.type === 'villager' && e.owner === 0).every((v) => !v.order || v.order.res !== 'fish')); assert.equal(g.findNode(u.x, u.y, 'food', 60, null)?.def.wet, undefined);
  },
  war() {
    const g = open(), b = yard(g); for (const p of g.players) p.age = 4; for (const p of g.players) p.popCap = 100;
    g.cmdRally(b, b.x + OUT[b.look][0] * 9, b.y + OUT[b.look][1] * 9); for (const k of ['warboat', 'rivergalbat', 'gunghurab']) g.cmdTrain(b, k); run(g, 125); const boats = g.ents.filter((e) => e.def.fleet); assert.equal(boats.length, 3); 
    assert(boats.every((u) => g.map.terrain[g.map.idx(Math.floor(u.x), Math.floor(u.y))] !== 0));
    const [w] = boats.filter((u) => u.type === 'warboat'), h = g.map.starts[0], way = g.map.findPath(h.x + 4, h.y + 4, b, 0), end = way.slice(-1)[0], men = [0, 1, 2].map((k) => g.addUnit('archer', 0, end.x + k * 0.1, end.y));
    g.cmdMove([w], b.x + OUT[b.look][0] * 3, b.y + OUT[b.look][1] * 3); run(g, 12); g.cmdEnter(men, w); run(g, 45); assert.equal((w.guests || []).length, 3, 'archers go on board');
    const on = [end.x, end.y]; g.cmdMove([w], on[0], on[1]); run(g, 25); assert.equal((w.guests || []).length, 0, 'and land');
    const f = g.addUnit('fisher', 1, w.x + 4, w.y); const q = g.map.nearestPassable(Math.floor(w.x + 4), Math.floor(w.y), 12, 101); f.x = q[0] + 0.5; f.y = q[1] + 0.5; const hp = f.hp; run(g, 12); assert(f.hp < hp || f.dead, 'war boats strike an enemy boat'); assert.equal(g.foeFor(f), null);
    w.hp = 100; w.order = null; w.path = null; for (const u of boats) if (u !== w) u.hp = u.maxHp; const y = g.map.nearestPassable(Math.floor(b.x + OUT[b.look][0] * 3), Math.floor(b.y + OUT[b.look][1] * 3), 5, 100); w.x = y[0] + 0.5; w.y = y[1] + 0.5; w.lastHit = -99; run(g, 10); assert(w.hp > 120, 'mended at the yard ' + w.hp);
  },
  save() {
    const g = open('ganges'), b = yard(g); g.cmdTrain(b, 'fisher'); g.cmdTrain(b, 'fisher'); run(g, 45); const c = thaw(freeze(g, new AI(g, 1))).game;
    assert.equal(c.map.land.stamp, g.map.land.stamp); assert.equal(count(c, (e) => e.def.wet), count(g, (e) => e.def.wet)); assert.equal(c.ents.find((e) => e.type === 'dock').look, b.look);
    run(g, 20); run(c, 20); const boats = (q) => q.ents.filter((e) => e.type === 'fisher').map((e) => [e.x.toFixed(1), e.y.toFixed(1), e.order.t]); assert.deepEqual(boats(c), boats(g), 'goes on as it was');
  },
  rival() {
    const g = new Game({ seed: 7, size: 161, place: process.env.LAND || 'odisha', difficulty: 'standard' }), ai = new AI(g, 1); let yardAt = 0, most = 0; while (g.time < 1150 && !g.over) { g.tick(STEP); ai.update(STEP); g.events.length = 0; if (!yardAt && g.ents.some((e) => e.type === 'dock')) yardAt = g.time; }
    most = count(g, (e) => e.type === 'fisher'); console.log('  yard at', Math.round(yardAt), 's, fishing boats', most); assert(yardAt > 600 && most > 0 && most <= 5);
  },
  // A computer of a given age with goods and a town: does it raise a yard, build the war boat of its age, sail it, and come when the yard is struck? AGE=2|3|4 LAND=...
  helm() {
    const age = +process.env.AGE || 2, g = new Game({ seed: 7, size: 161, place: process.env.LAND || 'godavari', age, difficulty: process.env.HOW || 'standard' }), ai = new AI(g, 1), s = g.map.starts[1], p = g.players[1]; for (const r in p.res) p.res[r] = 4000;
    const put = (t, n) => { for (let k = 0; k < n; k++) { const q = g.map.nearestPassable(s.x + 5 + k % 4, s.y + 5 + (k >> 2), 9); g.addUnit(t, 1, q[0] + 0.5, q[1] + 0.5); } }; put('villager', 14); put('spearman', 5); put('archer', 5);
    for (const t of ['barracks', 'house', 'house', 'house', 'house', 'house']) { const at = ai.spot(t, g.ents.find((e) => e.type === 'town' && e.owner === 1)); if (at) g.addBuilding(t, 1, at[0], at[1], true); }
    g.time = 800; const kind = { 2: 'warboat', 3: 'rivergalbat', 4: 'gunghurab' }[age], ships = () => g.active.filter((e) => e.owner === 1 && e.def.fleet && !e.def.fishes && !e.dead), step = (n, f) => { const end = g.time + n; while (g.time < end && !g.over && !(f && f())) { g.tick(STEP); ai.update(STEP); g.events.length = 0; } };
    let sailed = 0; step(330, () => { for (const u of ships()) if (u.order) sailed = 1; return ships().length && sailed; });
    const dock = g.ents.find((e) => e.type === 'dock' && e.owner === 1), land = count(g, (e) => e.owner === 1 && e.kind === 'unit' && e.type !== 'villager' && !e.def.boat); assert(dock && dock.built, 'no yard'); assert(ships().some((u) => u.type === kind), `no ${kind}`); assert(sailed && land >= 8, `soldiers ${land}`);
    const u = ships()[0], w = waters(g.map), t = w.list[w.of[Math.floor(u.y) * g.map.size + Math.floor(u.x)] - 1], q = t.filter((k) => Math.hypot(k % g.map.size - dock.x, Math.floor(k / g.map.size) - dock.y) > 14)[0]; if (q !== undefined) { u.x = q % g.map.size + 0.5; u.y = Math.floor(q / g.map.size) + 0.5; u.order = null; u.path = null; }
    const from = Math.hypot(u.x - dock.x, u.y - dock.y); dock.lastHit = g.time; step(25, () => { dock.lastHit = g.time; return Math.hypot(u.x - dock.x, u.y - dock.y) < 8; }); const to = Math.hypot(u.x - dock.x, u.y - dock.y); console.log(`  ${kind} built, ${land} soldiers on land; yard struck: it came from ${from.toFixed(0)} to ${to.toFixed(0)} tiles`); assert(to < 9 || to < from - 8);
  },
};
const want = process.argv.slice(2); for (const k of want.length ? want : ['yard', 'fish', 'war', 'save']) { const t = Date.now(); parts[k](); console.log(k, 'ok', ((Date.now() - t) / 1000).toFixed(1) + ' s'); }
