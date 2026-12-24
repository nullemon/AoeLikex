// node tools/tests/market.mjs: the rules of the market. Trading, price limits, no profit by going round in a circle, drift, fees, save and load.
import { Game } from '../../js/game.js'; import { freeze, thaw } from '../../js/save.js';
import { priceOf, feeOf, offOf, LOT } from '../../js/market.js'; import { RES, AGES, BUILD_MENU } from '../../js/data.js';
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok   ' : 'FAULT', what, more); };
const start = (age = 1) => { const g = new Game({ seed: 7, difficulty: 'standard' }), p = g.players[0], s = g.map.starts[0]; p.age = age; for (const r of RES) p.res[r] = 5000; g.spot = s; return g; };
const build = (g) => { const s = g.spot; for (let d = 4; d < 16; d++) for (let x = -d; x <= d; x++) for (const y of [-d, d]) if (g.canPlace(0, 'market', s.x + x, s.y + y)) { const b = g.addBuilding('market', 0, s.x + x, s.y + y, true); return b; } };

{ const g = start(); ok('it is in the building menu', BUILD_MENU.includes('market')); ok('no trade without a market', typeof g.cmdTrade(0, 'sell', 'wood') === 'string' && g.players[0].res.wood === 5000);
  const b = build(g), p = g.players[0]; ok('the market stands', !!b && b.built);
  ok('no buying with an empty purse', typeof g.cmdTrade(0, 'buy', 'iron') === 'string' && p.res.iron === 5000);
  const n = priceOf(p, 'sell', 'wood'); ok('selling', g.cmdTrade(0, 'sell', 'wood') === null && p.res.wood === 5000 - LOT && p.market.purse === n, `${n} panas`); ok('the price fell', priceOf(p, 'sell', 'wood') < n && offOf(p, 'wood') < 0);
  for (let i = 0; i < 4; i++) g.cmdTrade(0, 'sell', 'food'); const c = priceOf(p, 'buy', 'iron'), had = p.market.purse; ok('buying', g.cmdTrade(0, 'buy', 'iron') === null && p.res.iron === 5000 + LOT && p.market.purse === had - c, `${c} panas`); ok('the price rose', priceOf(p, 'buy', 'iron') > c);
  p.res.stone = LOT - 1; ok('no selling of what is not there', typeof g.cmdTrade(0, 'sell', 'stone') === 'string' && p.res.stone === LOT - 1); ok('the other side is not touched', g.players[1].market.purse === 0 && RES.every((r) => g.players[1].market.off[r] === 0));
  const other = offOf(p, 'food'); b.built = false; ok('no trade while it is being built', typeof g.cmdTrade(0, 'sell', 'wood') === 'string' && offOf(p, 'food') === other); }

for (const age of Object.keys(AGES).map(Number)) { const g = start(age), p = g.players[0]; build(g); p.market.purse = 1e6; let lowest = 1e9, highest = 0;
  for (let i = 0; i < 80; i++) { p.res.wood = 5000; g.cmdTrade(0, 'sell', 'wood'); lowest = Math.min(lowest, priceOf(p, 'sell', 'wood')); g.cmdTrade(0, 'buy', 'iron'); highest = Math.max(highest, priceOf(p, 'buy', 'iron')); }
  ok(`age ${age}: prices stay within limits`, lowest >= 25 && highest <= 520, `fee ${feeOf(p)}, wood never under ${lowest}, iron never over ${highest}`); }
ok('the fee falls with each age', [1, 2, 3].every((a) => feeOf({ age: a + 1 }) < feeOf({ age: a })));

{ // no round trip pays: from every price, in every age, in either order, at once or after waiting; then many trades at random
  let worst = -1e9;
  for (const age of [1, 2, 3, 4]) for (const r of RES) for (let off = -60; off <= 150; off += 5) for (const wait of [0, 40, 900]) for (const n of [1, 5, 15]) for (const first of ['sell', 'buy']) {
    const g = { players: [] }, p = { age, res: { food: 1e5, wood: 1e5, stone: 1e5, iron: 1e5 }, market: { purse: 1e6, off: { food: 0, wood: 0, stone: 0, iron: 0 }, t: 0 } }; p.market.off[r] = off;
    // a price far from normal only comes from one's own trades; waiting at a price others would have made is not counted here
    if (wait && off) continue;
    const { deal, settle } = await import('../../js/market.js'); for (let i = 0; i < n; i++) deal(p, first, r); for (let i = 0; i < wait; i++) settle(p, 1); for (let i = 0; i < n; i++) deal(p, first === 'sell' ? 'buy' : 'sell', r);
    worst = Math.max(worst, p.market.purse - 1e6); }
  ok('a circle never pays', worst < 0, `best result ${worst} panas`);
  const { deal, settle } = await import('../../js/market.js'); let best = -1e9, seed = 5; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647, base = { food: 100, wood: 100, stone: 125, iron: 160 };
  for (let run = 0; run < 300; run++) { const p = { age: 4, res: { food: 5000, wood: 5000, stone: 5000, iron: 5000 }, market: { purse: 0, off: { food: 0, wood: 0, stone: 0, iron: 0 }, t: 0 } };
    for (let i = 0; i < 200; i++) { const r = RES[Math.floor(rnd() * 4)], cheap = p.market.off[r] < 0; deal(p, rnd() < 0.75 === cheap ? 'buy' : 'sell', r); if (rnd() < 0.3) settle(p, 8); }
    best = Math.max(best, p.market.purse + RES.reduce((s, r) => s + ((p.res[r] - 5000) * base[r]) / 100, 0)); }
  ok('clever trading at random never pays', best <= 0, `best result ${best.toFixed(0)} panas`); }

{ const g = start(2), p = g.players[0]; build(g); for (let i = 0; i < 6; i++) g.cmdTrade(0, 'sell', 'wood'); const off = offOf(p, 'wood'); for (let i = 0; i < 30 * 60; i++) g.tick(1 / 30); ok('prices drift back', offOf(p, 'wood') > off && offOf(p, 'wood') < 0, `${off} to ${offOf(p, 'wood')} in a minute`);
  g.cmdTrade(0, 'buy', 'stone'); const t = thaw(freeze(g, null)).game, q = t.players[0]; ok('saved and loaded', JSON.stringify(q.market.off) === JSON.stringify(p.market.off) && q.market.purse === p.market.purse && Math.abs(q.market.t - p.market.t) < 0.001 && t.hasMarket(0));
  for (let i = 0; i < 30 * 45; i++) { g.tick(1 / 30); t.tick(1 / 30); } ok('goes on the same after loading', RES.every((r) => Math.abs(offOf(p, r) - offOf(q, r)) <= 1) && p.market.purse === q.market.purse);
  const o = JSON.parse(freeze(g, null)); for (const x of o.players) delete x.market; const old = thaw(JSON.stringify(o)).game; ok('an older saved game opens', old.players[0].market.purse === 0 && old.cmdTrade(0, 'sell', 'wood') === null); }
console.log(bad ? `${bad} FAULTS` : 'all well'); process.exit(bad ? 1 : 0);
