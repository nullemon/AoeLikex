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
