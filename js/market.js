// The market: goods are changed for one another through their value in panas, the punch-marked silver coin of the Arthashastra.
// Each side has a purse of panas and prices of its own. What it sells grows cheaper, what it buys grows dearer; left alone, prices go back to normal.
// Everything is counted in whole numbers, so a game that was saved goes on exactly as it was.

import { feeLess } from './vidya.js';

export const LOT = 100; // goods in one trade
const VALUE = { food: 100, wood: 100, stone: 125, iron: 160 }; // panas for a lot in quiet times
const FEE = { 1: 25, 2: 20, 3: 15, 4: 10 }; // what the dealers keep, in parts of a hundred: better roads and weights make them cheaper
const STEP = 5, LOW = -60, HIGH = 150, REST = 8; // one trade moves a price by STEP parts of a hundred, never past LOW and HIGH; every REST seconds it goes back by one

export const stall = () => ({ purse: 0, off: { food: 0, wood: 0, stone: 0, iron: 0 }, t: 0 });
export const feeOf = (p) => (FEE[p.age] || FEE[1]) - feeLess(p); // js/vidya.js: weights and measures
const moved = (p, way, r) => Math.max(LOW, Math.min(HIGH, p.market.off[r] + (way === 'sell' ? -STEP : STEP)));

// Panas for a lot, the fee taken off or put on. The price counted is the one after the trade: so nobody gains by selling and buying in a circle.
export function priceOf(p, way, r) {
  const v = VALUE[r] * (100 + moved(p, way, r)), fee = feeOf(p);
  return way === 'sell' ? Math.floor((v * (100 - fee)) / 10000) : Math.ceil((v * (100 + fee)) / 10000);
}
// How far a price is from normal, in parts of a hundred.
export const offOf = (p, r) => p.market.off[r];

export function deal(p, way, r) {
  const n = priceOf(p, way, r), sell = way === 'sell';
  if (sell ? p.res[r] < LOT : p.market.purse < n) return sell ? `Selling needs ${LOT} ${r === 'iron' ? 'gold' : r}` : `You need ${n - p.market.purse} more panas: sell something first`;
  p.res[r] += sell ? -LOT : LOT; p.market.purse += sell ? n : -n; p.market.off[r] = moved(p, way, r);
  return null;
}

export function settle(p, dt) {
  const m = p.market; m.t += dt;
  if (m.t < REST) return;
  m.t -= REST;
  for (const r in m.off) m.off[r] -= Math.sign(m.off[r]);
}
