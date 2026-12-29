// node tools/tests/deliver.mjs: villagers with wood, food, stone or gold sent with a right click to the Royal Hall or the Fort bring it to that very building, also when a storehouse is nearer and also when it is damaged, and go back to their work.
const none = new Proxy(function () {}, { get: (_, k) => (k === Symbol.toPrimitive ? () => 0 : none), apply: () => none, construct: () => none, set: () => true }); globalThis.document ??= none; globalThis.addEventListener ??= () => {}; globalThis.matchMedia ??= () => ({ matches: false, addEventListener() {} });
const { Game } = await import('../../js/game.js'), { Input } = await import('../../js/input.js');
let bad = 0; const ok = (w, y, m = '') => { if (!y) bad++; console.log(y ? 'ok  ' : 'BAD ', w, m); };
const g = new Game({ seed: 5 }), t = g.ents.find((e) => e.type === 'town' && e.owner === 0), P = g.players[0]; P.age = 3;
const I = Object.create(Input.prototype); Object.assign(I, { shift: false, app: { game: g, view: { selected: new Set(), markers: [] }, ui: { toast() {} }, audio: { play() {} }, cries: { answer() {} }, renderer: { pick: () => [0, 0] } } });
const spot = (type, r0) => { for (let r = r0; r < 30; r++) for (let k = 0; k < 40; k++) { const x = Math.floor(t.x + Math.cos(k / 6.3) * r), y = Math.floor(t.y + Math.sin(k / 6.3) * r); if (g.canPlace(0, type, x, y, true)) return g.addBuilding(type, 0, x, y, true); } };
const fort = spot('fort', 12), store = spot('storehouse', 5), vs = g.ents.filter((u) => u.type === 'villager' && u.owner === 0 && !u.dead).slice(0, 4), run = (s) => { for (let n = 0; n < s * 20; n++) { g.tick(0.05); g.events.length = 0; } };
for (const [name, b] of [['Royal Hall', t], ['Fort', fort]]) for (const hurt of [0, 1]) for (const [k, res] of ['wood', 'food', 'stone', 'iron'].entries()) {
  const v = vs[k], node = g.ents.filter((n) => n.kind === 'node' && n.res === res && !n.dead).sort((a, q) => Math.hypot(a.x - t.x, a.y - t.y) - Math.hypot(q.x - t.x, q.y - t.y))[0], p = g.map.nearestPassable(Math.floor(store.x), Math.floor(store.y + 2), 6);
  v.x = p[0] + 0.5; v.y = p[1] + 0.5; v.path = null; g.cmdGather([v], node); v.carry = { res, n: 7 }; b.hp = hurt ? b.maxHp - 60 : b.maxHp; I.view.selected = new Set([v.id]); const had = P.res[res]; let where = null;
  I.command(0, 0, b); for (let n = 0; n < 20 * 60 && !where; n++) { const was = v.carry; g.tick(0.05); g.events.length = 0; if (was && !v.carry) where = [g.dist(v, b), g.dist(v, store)]; }
  ok(`${name}${hurt ? ', damaged' : ''}: ${res}`, where && where[0] < 1 && P.res[res] >= had + 7 && v.order && v.order.t === (hurt ? 'build' : 'gather'), `${where && where.map((x) => x.toFixed(1))} then ${v.order && v.order.t}`); g.cmdStop([v]);
}
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
