// The things beside the buildings (js/yardlife.js): outside the walls, always the same, never tall behind a neighbour's roof, and every picture is there.
import fs from 'fs'; import { keeps, clear } from '../../js/yardlife.js'; import { BUILDINGS } from '../../js/data.js';
let bad = 0; const ok = (t, v, m = '') => { console.log(v ? 'ok  ' : 'BAD ', t, m); if (!v) bad++; };
const D = JSON.parse(fs.readFileSync(new URL('../../assets/sprites/manifest.json', import.meta.url))).decor; let n = 0, inside = 0, none = new Set(), odd = 0, far = 0;
for (const type in BUILDINGS) for (let q = 0; q < 60; q++) for (const age of [1, 2, 3, 4]) {
  const size = BUILDINGS[type].size, e = { type, tx: q * 7 % 90, ty: q * 13 % 80, size, w: size, h: size }, a = keeps(e, age), b = keeps({ ...e }, age); if (JSON.stringify(a) !== JSON.stringify(b)) odd++;
  for (const [name, x, y] of a) { n++; if (!D[name]) none.add(name); if (x > e.tx && x < e.tx + size && y > e.ty && y < e.ty + size) inside++; if (x < e.tx - 1 || y < e.ty - 1 || x > e.tx + size + 1 || y > e.ty + size + 1) far++; }
}
ok('something stands there', n > 1000, n); ok('nothing inside the walls', !inside, inside); ok('nothing far away', !far, far); ok('always the same', !odd, odd); ok('every picture is there', !none.size, [...none].join());
const h = { type: 'house', tx: 10, ty: 10, size: 2, w: 2, h: 2 }; ok('hay away behind a roof', !clear(h, 'haystack', 12.5, 10.5, (i, j) => i === 13 && j === 12)); ok('pots may stay', clear(h, 'pots', 12.5, 10.5, () => true)); ok('hay on open ground', clear(h, 'haystack', 12.5, 10.5, () => false));
console.log(bad ? bad + ' faults' : 'all well'); process.exit(bad ? 1 : 0);
