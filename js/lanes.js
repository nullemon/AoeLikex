// A lane between two houses. A house set wall to wall with another looks squeezed into it, and nobody can walk between them (the owner, 28 December: "when we make two houses side by side - how can we avoid this").
// So the picture under the mouse moves aside by itself, one tile or two, until a tile is free all round. Where there is no room for that it stays where it was asked for: a full town may still be built close.
// The computer's towns keep their lanes in js/ai.js (site) and js/towns.js.
import { BUILDINGS } from './data.js';

const TIGHT = new Set(['farm', 'ricefield', 'tower', 'lookout']);      // fields lie together, towers stand in a wall
export const close = (type) => { const d = BUILDINGS[type]; return !d || !!(d.line || d.door || d.wharf) || TIGHT.has(type); };

// Does a house of this kind, with its corner on tx, ty, touch another one, even at the corner?
export function touches(game, type, tx, ty) {
  const def = BUILDINGS[type], w = def.w || def.size, h = def.plan ? def.plan.length : def.h || def.size, map = game.map;
  for (let j = ty - 1; j <= ty + h; j++) for (let i = tx - 1; i <= tx + w; i++) {
    if ((i >= tx && i < tx + w && j >= ty && j < ty + h) || !map.inside(i, j)) continue;
    const e = game.byId.get(map.occ[map.idx(i, j)]); if (e && e.kind === 'building' && !e.dead && !close(e.type)) return true;
  }
  return false;
}

// x, y: the corner under the mouse, not rounded. Returns the tile [tx, ty] where the house is shown.
export function beside(game, type, x, y) {
  const tx = Math.round(x), ty = Math.round(y);
  return close(type) ? [tx, ty] : aside(x, y, (i, j) => game.canPlace(0, type, i, j), (i, j) => touches(game, type, i, j));
}
// The same for whoever asks with his own rules, as the Map Builder does (js/mapmaker.js). fits(i, j): may it stand there; near(i, j): would it touch another house.
export function aside(x, y, fits, near) {
  const tx = Math.round(x), ty = Math.round(y); if (!fits(tx, ty) || !near(tx, ty)) return [tx, ty];
  let best = null, low = 1e9;
  for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) {
    const d = Math.hypot(tx + i - x, ty + j - y); if (d < low && d < 2.6 && fits(tx + i, ty + j) && !near(tx + i, ty + j)) { low = d; best = [tx + i, ty + j]; }
  }
  return best || [tx, ty];
}

// Several Rice Fields round a mill at one stroke: up to n places [tx, ty], the nearest first, that touch neither each other nor anything else, and no more than there is wood for (one at the least).
export function fieldsRound(game, mill, n, type = 'farm') {
  const z = BUILDINGS[type].size, cost = game.costFor(0, type), rich = Math.min(...Object.keys(cost).map((k) => Math.floor(game.players[0].res[k] / cost[k]))), most = Math.max(1, Math.min(n, rich, 8)), at = [], out = [], mx = mill.tx + mill.size / 2, my = mill.ty + mill.size / 2;
  for (let j = -z - 4; j <= mill.size + 4; j++) for (let i = -z - 4; i <= mill.size + 4; i++) { const x = mill.tx + i, y = mill.ty + j; at.push([Math.hypot(x + z / 2 - mx, y + z / 2 - my), x, y]); }
  for (const [, x, y] of at.sort((a, b) => a[0] - b[0])) { if (out.length >= most) break; if (out.every(([a, b]) => Math.abs(a - x) >= z || Math.abs(b - y) >= z) && game.canPlace(0, type, x, y)) out.push([x, y]); }
  return out;
}
// Who builds which: to each place the nearest who is still free; whoever is left over helps.
export function share(places, crew) {
  const left = [...crew], out = places.map(() => []); for (let k = 0; left.length; k = (k + 1) % places.length) { const [x, y] = places[k]; left.sort((a, b) => Math.hypot(a.x - x, a.y - y) - Math.hypot(b.x - x, b.y - y)); out[k].push(left.shift()); } return out;
}
