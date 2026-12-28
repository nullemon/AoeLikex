// What people keep beside their buildings, so that a town looks lived in: pots, firewood and plants at the houses, bales and baskets at the market, hay at the stable, spears at the barracks.
// Only for the eye: nothing stands in anybody's way, nothing can be chosen. The same building always has the same things. js/render.js asks for them.
// Each: how many, and out of what. More in later ages, when a town is richer.
const KEEPS = {
  house: [['banana', 'banana', 'pots', 'pots', 'woodpile', 'bed', 'bed', 'flowerA', 'flowerB', ''], [1, 2, 2, 3]],
  market: [['wares1', 'wares2', 'wares3', 'wares1', 'wares3', 'pots'], [3, 4, 5, 6]],
  storehouse: [['woodpile', 'pots', 'wares2', 'campbales'], [1, 2, 2, 3]],
  mill: [['haystack', 'pots', 'pots', 'bed'], [1, 2, 2, 2]],
  barracks: [['campspears', 'pots', 'woodpile'], [1, 2, 2, 2]], range: [['campspears', 'haystack', 'pots'], [1, 2, 2, 2]],
  stable: [['haystack', 'pots', 'woodpile'], [1, 2, 2, 2]], elephantpen: [['haystack', 'banana', 'pots'], [2, 2, 3, 3]],
  siegeyard: [['woodpile', 'log1', 'pots'], [1, 2, 2, 3]],
  vidya: [['flowerA', 'bed', 'flowerB', 'banana'], [2, 2, 3, 4]], sabha: [['flowerA', 'flowerB', 'banana', 'lamp'], [2, 3, 4, 5]],
};
const BIG = { haystack: 0.62, campspears: 0.5, bed: 0.42, campbales: 0.4, banana: 0.34 }; // how far from the wall its middle is, in tiles; anything else 0.3
const TALL = new Set(['haystack', 'campspears', 'banana', 'lamp']);
// Right behind a neighbour's roof a tall thing would seem to stand on it: then it is left away. occ: is the tile built on?
export const clear = (e, name, x, y, occ) => !TALL.has(name) || [[1, 0], [0, 1], [1, 1], [2, 0], [0, 2], [2, 1], [1, 2], [2, 2]].every(([a, b]) => { const i = Math.floor(x) + a, j = Math.floor(y) + b; return (i >= e.tx && i < e.tx + (e.w || e.size) && j >= e.ty && j < e.ty + (e.h || e.size)) || !occ(i, j); });
const cache = new WeakMap();
export function keeps(e, age) { // [[name, x, y], ...]
  const k = KEEPS[e.type]; if (!k || e.pitched) return [];
  const had = cache.get(e); if (had && had.age === age) return had.out;
  let h = Math.imul(e.tx * 73 + e.ty * 179 + 11, 2654435761) >>> 0; const luck = () => ((h = Math.imul(h ^ (h >>> 15), 2246822519) >>> 0) >>> 8) / 16777216;
  const [what, many] = k, out = [], w = e.w || e.size, d = e.h || e.size, spots = [];
  // Along the two walls that face us, near the corners, so that the door stays free; and at the two side corners.
  for (const t of [0.16, 0.34, 0.86]) spots.push([1, t * d], [0, t * w]); spots.push([2, 0.2], [3, 0.2]);
  let from = Math.floor(luck() * what.length);
  for (let n = many[Math.min(3, Math.max(0, age - 1))]; n > 0 && spots.length; n--) {
    const [side, t] = spots.splice(Math.floor(luck() * spots.length), 1)[0], name = what[from++ % what.length]; if (!name) continue;
    const off = (BIG[name] || 0.3) + luck() * 0.12;
    out.push([name, e.tx + [t, w + off, -off, w - t][side], e.ty + [d + off, t, d - t, -off][side]]);
  }
  cache.set(e, { age, out }); return out;
}
