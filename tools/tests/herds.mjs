// node tools/tests/herds.mjs: deer and sheep. The same for both sides, hunted and led home, saved and loaded, never in a battle, and no order reaches an animal that is protected.
import { readFileSync, existsSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { freeze, thaw } from '../../js/save.js';
import { BEASTS } from '../../js/herds.js'; import { UNITS, BUILDINGS, NODES } from '../../js/data.js'; import { summon } from '../../js/campaigns.js';
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok  ' : 'BAD ', what, more); };
const beasts = (g) => g.ents.filter((e) => e.kind === 'beast' && !e.dead), run = (g, s, f) => { for (let n = 0; n < s * 30 && !(f && f(n)); n++) { g.tick(1 / 30); g.events.length = 0; } };
const strip = (s) => { const o = JSON.parse(s); delete o.at; delete o.luck; delete o.match; return JSON.stringify(o); };

// ---- the same for both sides, reachable, on free ground, on every size of land
for (const size of [72, 100, 130]) for (const seed of [1, 3, 7, 11, 42, 999]) {
  const g = new Game({ seed, size }), N = g.map.size, all = beasts(g), s = g.map.starts, sum = [0, 0]; let twins = 0;
  for (const e of all) { const d = s.map((q) => Math.hypot(q.x - e.x, q.y - e.y)); sum[d[0] < d[1] ? 0 : 1] += e.amount; if (all.some((o) => o.type === e.type && Math.hypot(N - e.x - o.x, N - e.y - o.y) < 1e-6)) twins++; }
  ok(`land ${size} seed ${seed}`, all.length === 28 && twins === all.length && sum[0] === sum[1] && all.every((e) => g.map.passableAt(e.x, e.y)), `${all.length} animals, food ${sum}`);
}
// ---- a match runs the same twice over
const match = (T, seed = 5) => { const g = new Game({ seed, size: 100 }), a = [new AI(g, 0), new AI(g, 1)]; run(g, T, () => { for (const x of a) x.update(1 / 30); }); return g; };
{ const a = match(150), b = match(150); ok('the same match twice', strip(freeze(a, null)) === strip(freeze(b, null))); }

// ---- hunting, and how much food a villager brings home in a minute
const only = (g, v) => { for (const e of g.ents) if (e.kind === 'unit' && e !== v) e.dead = true; g.tick(1 / 30); };
const rate = (what, T, pickNode, store) => {
  const g = new Game({ seed: 3, size: 100 }), v = g.ents.find((e) => e.type === 'villager' && e.owner === 0), t = pickNode(g, v), f0 = g.players[0].res.food;
  if (store) for (let r = 2, done = false; r < 8 && !done; r++) for (let k = 0; k < 16 && !done; k++) { const x = Math.round(t.x + Math.cos(k * 0.393) * r), y = Math.round(t.y + Math.sin(k * 0.393) * r); if (g.canPlace(0, 'storehouse', x, y, true)) { g.addBuilding('storehouse', 0, x, y, true); done = true; } }
  only(g, v); g.cmdGather([v], t); run(g, T); const n = g.players[0].res.food - f0; console.log('     ', what, 'food a minute:', (n / T * 60).toFixed(1)); return n;
};
const close = (g, fit) => { const s = g.map.starts[0]; return g.ents.filter(fit).sort((a, b) => Math.hypot(a.x - s.x, a.y - s.y) - Math.hypot(b.x - s.x, b.y - s.y))[0]; };
ok('fruit', rate('fruit', 180, (g) => close(g, (e) => e.type === 'berry')) > 0);
ok('sheep', rate('sheep near the hall', 180, (g) => close(g, (e) => e.kind === 'beast' && e.def.family === 'sheep')) > 0);
ok('deer', rate('deer, carried to the hall', 240, (g) => close(g, (e) => e.kind === 'beast' && e.def.family === 'deer')) > 0);
ok('deer with a storehouse', rate('deer, storehouse beside them', 240, (g) => close(g, (e) => e.kind === 'beast' && e.def.family === 'deer'), true) > 0);
ok('farm', rate('farm by the hall', 180, (g, v) => { const s = g.map.starts[0]; for (let r = 4; r < 9; r++) for (let k = 0; k < 24; k++) { const x = Math.round(s.x + Math.cos(k * 0.26) * r), y = Math.round(s.y + Math.sin(k * 0.26) * r); if (g.canPlace(0, 'farm', x, y, true)) return g.addBuilding('farm', 0, x, y, true); } }) > 0);

// ---- a far sheep follows the villager home; the other side can win a stray one, but not one that is minded
{
  const g = new Game({ seed: 3, size: 100 }), v = g.ents.find((e) => e.type === 'villager' && e.owner === 0), s = g.map.starts, e = beasts(g).filter((q) => q.def.family === 'sheep').sort((a, b) => Math.hypot(b.x - s[0].x, b.y - s[0].y) - Math.hypot(a.x - s[0].x, a.y - s[0].y)).find((q) => Math.hypot(q.x - s[0].x, q.y - s[0].y) < Math.hypot(q.x - s[1].x, q.y - s[1].y));
  const d0 = Math.hypot(e.x - s[0].x, e.y - s[0].y); only(g, v); g.cmdGather([v], e); run(g, 90, () => e.body);
  ok('a far sheep is led home', e.body && e.of === 0 && Math.hypot(e.x - s[0].x, e.y - s[0].y) < 9, `from ${d0.toFixed(1)} tiles, used at ${Math.hypot(e.x - s[0].x, e.y - s[0].y).toFixed(1)} after ${g.time.toFixed(0)} s`);
  const f = beasts(g).find((q) => q.def.family === 'sheep' && !q.body && q.of < 0 && Math.hypot(q.x - v.x, q.y - v.y) > 12), h = g.addUnit('horseman', 0, f.x + 1, f.y); run(g, 1); ok('found by a horseman', f.of === 0); h.dead = true; run(g, 0.2);
  const k = g.addUnit('horseman', 1, f.x + 1, f.y); run(g, 1); ok('a stray one goes over to the other side', f.of === 1); k.dead = true;
}
// ---- a body spoils slowly
{ const g = new Game({ seed: 3, size: 100 }), e = beasts(g)[0]; for (const u of g.ents) if (u.kind === 'unit') u.dead = true; g.herds.fell(e); run(g, 60); ok('a body spoils', e.amount < e.def.amount && e.amount > e.def.amount * 0.7, `${e.def.amount} to ${e.amount.toFixed(0)} in a minute`); }

// ---- saved in the middle of a hunt and loaded; a save from before there were herds
{
  const g = match(200, 3); g.updateFog(); const t = freeze(g, null), b = thaw(t).game; const rest = (q) => strip(q).replace(/"explored":"[^"]*"/g, ''); // places are saved to a thousandth, so a tile at the very edge of sight may come in sight on loading
  let lost = 0, more = 0; g.players.forEach((p, n) => p.explored.forEach((x, i) => { const y = b.players[n].explored[i]; if (x && !y) lost++; if (!x && y) more++; })); ok('what was explored stays so', !lost && more < 5, `${more} tiles more`);
  ok('saved and loaded', rest(t) === rest(freeze(b, null)), `${beasts(b).length} animals, ${b.ents.filter((e) => e.order && e.order.beast).length} villagers at them`);
  run(b, 60); ok('goes on after loading', b.time > 259);
  const o = JSON.parse(t); o.ents = o.ents.filter((e) => e.kind !== 'beast'); for (const e of o.ents) if (e.order) { delete e.order.beast; if (e.order.then) delete e.order.then.beast; }
  const old = thaw(JSON.stringify(o)); run(old.game, 30); ok('a save without herds still loads', beasts(old.game).length === 0 && old.game.time > 229);
}
// ---- no herds in the battles
for (const m of ['hydaspes', 'kalinga', 'tarain']) { await summon(m); const g = new Game({ seed: 1, mission: m }); ok('no herds on the field of ' + m, beasts(g).filter((e) => !g.map.core || g.map.core[Math.floor(e.y) * g.map.size + Math.floor(e.x)]).length === 0); }

// ---- the protected animals. No order can choose, reach or harm them.
const HOLY = ['cow', 'cow_a', 'cow_b', 'cow_c', 'ox', 'bull', 'buffalo', 'peacock', 'peahen', 'peafowl', 'langur', 'buck', 'doe', 'blackbuck', 'dog', 'egret', 'crow', 'parakeet', 'kite', 'koel', 'dove', 'bulbul', 'goat_a', 'goat_b', 'goat_c', 'hen', 'cock'];
ok('only deer and sheep are food', Object.keys(BEASTS).sort().join() === 'chital,hind,sheep_a,sheep_b' && Object.values(BEASTS).every((b) => /^(chital|hind|sheep_[ab])$/.test(b.sheet)));
ok('no protected animal is a unit, a building, a thing of the map or food', HOLY.every((k) => !UNITS[k] && !BUILDINGS[k] && !NODES[k] && !BEASTS[k]));
{
  const g = match(60), ids = new Set(g.ents.map((e) => e.type)); ok('none of them is a thing of the match', HOLY.every((k) => !ids.has(k)));
  const men = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0), v = men.find((u) => u.type === 'villager'), real = beasts(g).find((e) => !e.body); let sure = true; const no = (what) => { sure = false; ok(what, false); }; g.cmdStop(men);
  for (const kind of HOLY) for (const e of [{ kind }, { kind: 'beast', type: kind, id: 9999, x: v.x + 1, y: v.y, amount: 100, hp: 10, def: { family: 'deer', name: kind } }, { ...real, type: kind }, { ...real }, { kind: 'animal', type: kind, id: real.id, x: v.x, y: v.y, def: {}, res: 'food', amount: 100 }]) {
    g.cmdGather(men, e); g.cmdAttack(men, e);
    if (men.some((u) => u.order)) no('no order on a ' + kind);
    const hp = e.hp, n = e.amount; g.damage({ atk: 99 }, 0, v, { ...e, kind: 'beast' }); g.herds.hit(e, { atk: 99 }, v); if (e.hp !== hp || e.amount !== n || e.body) no('no arrow harms a ' + kind);
    g.herds.work(v, (v.order = { t: 'gather', res: 'food', id: e.id ?? 0, beast: 'deer', x: v.x, y: v.y }), 1 / 30); const t = v.order && g.byId.get(v.order.id); if (t && t.kind === 'beast' && !BEASTS[t.type]) no('no work on a ' + kind);
    g.cmdStop(men);
  }
  ok('no order reaches a protected animal', sure); const w = men.find((u) => u.type !== 'villager'); g.cmdAttack([w], real); ok('soldiers are never sent against any animal', !w.order);
}
{ // the animals for the eye never enter the rules, and what can be clicked is a thing of the match
  const src = (f) => readFileSync(new URL('../../js/' + f, import.meta.url), 'utf8');
  ok('the rules do not know js/life.js', ['game.js', 'ai.js', 'herds.js', 'map.js', 'save.js'].every((f) => !/from '.*life\.js'/.test(src(f))));
  ok('js/life.js does not change the match', !/game\.(cmd\w+|add\w*|kill|damage|ents\.push)\(/.test(src('life.js')) && !/\bents\.push/.test(src('life.js')));
  const pick = src('input.js').match(/entityAt\([\s\S]*?\n  }\n/)[0]; ok('only things of the match can be clicked', /of g\.ents/.test(pick) && !/groups|\.live|\.air/.test(pick));
  const f = new URL('../../assets/sprites/life.json', import.meta.url); if (existsSync(f)) console.log('      sheets there:', Object.keys(JSON.parse(readFileSync(f))).join(' '));
}
console.log(bad ? bad + ' FAILED' : 'all is well'); process.exit(bad ? 1 : 0);
