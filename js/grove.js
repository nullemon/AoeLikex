// Which picture each tree has, so that a wood looks grown: old trees and thickets inside, young ones and bamboo at the edge, one kind standing together here and another there,
// and by houses, roads, fields and water the trees that people keep there. Only for the eye: the rules, the tiles and the saves know nothing of it.
// Pictures: js/trees.js, { name: { kind, size: 'tall'|'mid'|'young'|'low'|'dead'|'log', where: [...], block, left, rare } }; until a kind has one, another stands in for it.
import { TREES } from './trees.js';

const OLD = [['sal', 'tall'], ['banyan', 'tall'], ['palmyra', 'tall'], ['mango', 'mid'], ['sal', 'mid'], ['banyan', 'tall'], ['bamboo', 'mid'], ['bamboo', 'young'], ['peepal', 'tall'], ['neem', 'mid'], ['palash', 'mid'], ['date', 'mid'], ['coconut', 'tall'], ['ashoka', 'mid'], ['palash', 'mid']];
// The old fifteen pictures first, so that numbers written elsewhere stay true; then the new ones.
export const PICS = [...OLD.map((_, k) => 'tree' + k), ...Object.keys(TREES)];
const FACTS = [...OLD.map(([kind, size]) => ({ kind, size, where: [], block: 1 })), ...Object.values(TREES)];
const NEW = new Set(FACTS.slice(OLD.length).filter((q) => q.block).map((q) => q.kind)); // kinds that have new pictures: the old ones of the same kind rest
const PALMS = new Set(['palmyra', 'date', 'coconut', 'areca']);
export const NAMES = FACTS.map(({ kind, size }) => ({ date: 'Wild Date Palm', palmyra: 'Palmyra Palm', coconut: 'Coconut Palm', areca: 'Areca Palm', bamboo: 'Bamboo', banana: 'Banana', chir: 'Chir Pine', deadtree: 'Dead Tree', hollow: 'Old Hollow Tree', vines: 'Old Tree with Vines', sapling: 'Young Tree', ber: 'Ber Bush' })[kind] || `${size === 'young' ? 'Young ' : ''}${kind[0].toUpperCase()}${kind.slice(1)} Tree`);
export const fallsLeft = (k) => (k < OLD.length ? [3, 4, 5, 7, 9, 13, 14].includes(k) : !!FACTS[k].left);

// Pipal, banyan and khejri are holy to many: nobody cuts them. They are never wood; each stands alone by a well, a village, a road or a field (js/flora.js, sacred).
export const holyOnes = (kind) => Object.keys(TREES).filter((n) => TREES[n].kind === kind);

// Who stands in for a kind without a picture.
const FOR = { teak: 'sal', semal: 'sal', tamarind: 'neem', babul: 'neem', ber: 'date', arjuna: 'neem', jamun: 'mango', jackfruit: 'mango', kadamba: 'ashoka', shisham: 'ashoka', amaltas: 'palash', areca: 'coconut', banana: 'mango', deodar: 'sal', chir: 'sal', hollow: 'neem', vines: 'sal', sapling: 'neem', deadtree: 'neem' };

// The woods of each country. in: the heart of a wood; edge: its border; alone: single trees; hill: on crags; water: by rivers and ponds. The number says how much of it there is.
const W = (text) => text.split(' ').map((q) => { const [kind, n] = q.split(':'); return [kind, +(n || 1)]; });
const COUNTRY = {
  sal: { in: W('sal:9 vines:1 semal:1 jamun:1 hollow:.4'), edge: W('sal:3 bamboo:4 palash:3 sapling:2 amaltas:1'), alone: W('sal:2 palash:2 neem:1 deadtree:.4'), hill: W('sal:5 bamboo:2 semal:1'), water: W('arjuna:3 jamun:2 bamboo:2 date:1') },
  mixed: { in: W('jamun:3 mango:3 tamarind:1 vines:1 neem:2 sal:3 hollow:.5'), edge: W('shisham:3 bamboo:3 palash:2 sapling:2 neem:2'), alone: W('neem:3 tamarind:1 amaltas:1 semal:1'), hill: W('sal:3 semal:2 neem:1'), water: W('arjuna:3 jamun:2 kadamba:1 date:1 bamboo:2') },
  dry: { in: W('neem:4 babul:4 palash:2 hollow:.4'), edge: W('babul:4 ber:5 palash:1 date:3'), alone: W('ber:1 babul:4 neem:3 palmyra:2 deadtree:.6'), hill: W('babul:3 ber:2 neem:1 deadtree:.5'), water: W('date:3 arjuna:2 palmyra:1 neem:1') },
  grove: { in: W('mango:7 jackfruit:2 jamun:2'), edge: W('mango:3 neem:2 sapling:2 bamboo:2 ashoka:1'), alone: W('mango:3 neem:2 tamarind:1'), hill: W('mango:2 neem:2'), water: W('mango:2 jamun:2 coconut:1 banana:1') },
  hills: { in: W('neem:3 teak:4 semal:1 palash:1 jamun:1 hollow:.5'), edge: W('palash:1.5 babul:3 bamboo:2 ber:2 sapling:1'), alone: W('neem:2 babul:3 palash:.7 ber:2 deadtree:.5'), hill: W('teak:4 palash:1 semal:1 babul:2 deadtree:.4'), water: W('arjuna:3 jamun:1 date:3 neem:1') },
  south: { in: W('jackfruit:2 mango:3 tamarind:3 bamboo:1 neem:2'), edge: W('palmyra:4 bamboo:2 banana:2 coconut:2 areca:2'), alone: W('palmyra:4 coconut:2 tamarind:2 neem:1'), hill: W('teak:3 bamboo:2 tamarind:1'), water: W('coconut:4 areca:2 banana:2 arjuna:1') },
  ganga: { in: W('mango:3 jamun:2 jackfruit:1 bamboo:2 semal:1.5 shisham:2 kadamba:1'), edge: W('bamboo:4 mango:2 shisham:3 date:1 sapling:1'), alone: W('palmyra:2 neem:2 jamun:1 semal:1 mango:2'), hill: W('sal:2 neem:1'), water: W('arjuna:2 bamboo:2 kadamba:1 date:2 jamun:1') },
  aravalli: { in: W('babul:3 palash:2 neem:3 hollow:.4'), edge: W('babul:5 ber:4 date:1 palash:2'), alone: W('babul:5 ber:2 neem:2 deadtree:.7'), hill: W('babul:3 palash:1.5 ber:2 semal:1 deadtree:.6'), water: W('date:4 arjuna:2 neem:1') },
  coast: { in: W('mango:3 jackfruit:2 tamarind:1 neem:1 jamun:2'), edge: W('coconut:3 palmyra:4 bamboo:2 areca:1 date:1'), alone: W('palmyra:4 coconut:3 tamarind:1 date:1'), hill: W('sal:3 bamboo:1'), water: W('coconut:4 date:2 arjuna:1 palmyra:1') },
  plains: { in: W('shisham:5 neem:2 jamun:1 babul:2'), edge: W('babul:4 shisham:2 ber:2 date:1 sapling:1'), alone: W('babul:3 neem:2 shisham:3 date:1'), hill: W('babul:2 ber:2 palash:1'), water: W('shisham:3 date:3 arjuna:1 jamun:1') },
  sahyadri: { in: W('teak:6 jamun:2 vines:2 jackfruit:1 semal:1 hollow:.4'), edge: W('bamboo:4 teak:2 palash:1 sapling:2 amaltas:1'), alone: W('teak:2 mango:1 semal:2 jamun:1 deadtree:.4'), hill: W('teak:5 bamboo:2 semal:1 jamun:1'), water: W('arjuna:2 jamun:2 bamboo:2 mango:1') },
  deccan: { in: W('neem:3 teak:2 tamarind:2 babul:2 hollow:.4'), edge: W('babul:4 palash:2 ber:2 date:2 sapling:1'), alone: W('babul:3 neem:3 tamarind:2 palash:1 deadtree:.4'), hill: W('teak:2 palash:2 babul:2'), water: W('arjuna:2 date:3 tamarind:1') },
  snow: { in: W('deodar:6 chir:3'), edge: W('chir:5 sapling:1 deodar:1'), alone: W('chir:3 deadtree:.4'), hill: W('deodar:4 chir:4'), water: W('shisham:2 chir:1') },
};
COUNTRY.river = COUNTRY.mixed;
// What people plant, whatever the country: by the hall, along a road, on the edge of a field.
const KEPT = { village: W('neem:4 mango:4 tamarind:1.5 banana:2 ashoka:1 coconut:2 jackfruit:1'), road: W('tamarind:3 neem:4 shisham:2 amaltas:.7'), field: W('babul:5 palmyra:2 ber:1 neem:1') };
const BARE = { village: W('neem:5 babul:1 ber:1 date:2 tamarind:1.5'), road: W('neem:3 tamarind:1 babul:1.5'), field: W('babul:6 ber:3 date:1') }; // where little rain falls
const ARID = new Set(['dry', 'hills', 'aravalli', 'plains', 'deccan']);
const SIZES = { in: { tall: 6, mid: 3, young: 0.6, low: 0.3, dead: 0.5 }, edge: { tall: 1, mid: 3, young: 4, low: 3, dead: 0.4 }, hill: { tall: 3, mid: 3, young: 2, low: 1, dead: 1 } }, ANY = { tall: 3, mid: 3, young: 1.5, low: 1, dead: 1 };
const MOST = 20; // pictures one map uses at the most, so that no more need be fetched

const mix = (a, b, c) => { let h = Math.imul(a * 374761393 + b * 668265263 + c * 1442695041, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// Every tree stands a little beside the middle of its tile, in whole pixels of the picture, so that no row is as if ruled. [right, down] in pixels of the map
export const aside = (i, j) => [Math.round((mix(i, j, 71) - 0.5) * 11), Math.round((mix(i, j, 72) - 0.5) * 5)];

// map: with its nodes; was: what js/flora.js chose until now. Gives { tree: number in PICS per tile, under: [{ k, i, j, x, y }], used: [names] }
export function grow(map, was, seed) {
  const N = map.size, L = map.land, n = N * N, wood = new Uint8Array(n), tree = Uint8Array.from(was), trees = map.nodes.filter((o) => o.type === 'tree'), under = [];
  for (const o of trees) wood[o.j * N + o.i] = 1;
  const at = (f, i, j) => (map.inside(i, j) ? f[j * N + i] : 0), wet = (i, j) => map.inside(i, j) && (map.terrain[j * N + i] === 2 || map.terrain[j * N + i] === 3);
  const count = (i, j, r) => { let c = 0; for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) if (a || b) c += at(wood, i + a, j + b); return c; };
  // ground along the roads and round the fields
  const near = new Uint8Array(n), mark = (x, y, r, v) => { for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const i = Math.floor(x) + a, j = Math.floor(y) + b; if (map.inside(i, j)) near[j * N + i] = v; } };
  for (const line of [...(L.roads || []), ...(L.highways || [])].map((r) => r.line || r)) for (let q = 1; q < line.length; q++) { const [a, b] = line[q - 1], [c, d] = line[q], l = Math.hypot(c - a, d - b); for (let s = 0; s <= l; s++) { const x = a + ((c - a) * s) / (l || 1), y = b + ((d - b) * s) / (l || 1); if (Number.isFinite(x) && Number.isFinite(y)) mark(x + (L.open ? 0 : map.off), y + (L.open ? 0 : map.off), 2, 1); } }
  for (const [x, y, w, h] of L.plots || []) for (let q = -1; q <= w; q++) for (let p = -1; p <= h; p++) mark(x + map.off + q, y + map.off + p, 1, 2);

  const home = COUNTRY[L.woods] ? L.woods : null, g = (i, j) => mix(Math.floor(i / 16), Math.floor(j / 16), seed + 5), mixes = ['sal', 'mixed', 'dry', 'grove', 'sal', 'mixed'];
  // One kind keeps together: the land is divided into uneven patches, and each has its lot.
  const patch = (i, j) => { let best = 9e9, lot = 0; const a = Math.floor(i / 5), b = Math.floor(j / 5); for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { const x = (a + p + mix(a + p, b + q, seed)) * 5, y = (b + q + mix(a + p, b + q, seed + 1)) * 5, d = (x - i) ** 2 + (y - j) ** 2; if (d < best) { best = d; lot = mix(a + p, b + q, seed + 2); } } return lot; };
  const draw = (list, v) => { let sum = 0; for (const [, w] of list) sum += w; v *= sum; for (const [k, w] of list) { v -= w; if (v < 0) return k; } return list[list.length - 1][0]; };
  const has = new Set(FACTS.filter((q) => q.block && q.kind).map((q) => q.kind)), real = (k) => { for (let t = 0; t < 4 && !has.has(k); t++) k = FOR[k] || 'neem'; return k === 'coconut' && L.inland ? 'palmyra' : k === 'areca' && L.inland ? 'palmyra' : k; };
  const plan = [], use = new Map();
  for (const o of trees) {
    const { i, j } = o, k = j * N + i;
    const set = home || mixes[Math.floor(g(i, j) * mixes.length)], C = COUNTRY[set], close = count(i, j, 1), wide = count(i, j, 2), hall = Math.min(...map.starts.map((s) => Math.hypot(s.x - i, s.y - j))), kept = ARID.has(set) ? BARE : KEPT;
    let water = false; for (let b = -2; b <= 2 && !water; b++) for (let a = -2; a <= 2; a++) if (wet(i + a, j + b)) { water = true; break; }
    const zone = close >= 7 && wide >= 17 ? 'in' : map.steep && map.steep[k] ? 'hill' : water ? 'water' : close <= 3 && near[k] === 2 ? 'field' : close <= 3 && near[k] === 1 ? 'road' : hall < 15 && wide < 14 ? 'village' : close <= 2 ? 'alone' : 'edge';
    const own = mix(i, j, seed + 3), kind = real(draw(kept[zone] || C[zone], own < 0.74 ? patch(i, j) : mix(i, j, seed + 4)));
    plan.push([o, kind, zone]); use.set(kind, (use.get(kind) || 0) + 1);
  }
  // The pictures of this map: one of each kind that grows here, then more of those that are seen most.
  const rank = [...use.keys()].sort((a, b) => use.get(b) - use.get(a) || (a < b ? -1 : 1)), kinds = rank.slice(0, 11), pool = {};
  for (const kind of kinds) { const all = FACTS.map((q, k) => k).filter((k) => FACTS[k].kind === kind && FACTS[k].block && (k >= OLD.length || !NEW.has(kind))), first = Math.floor(mix(seed, all.length, kind.length) * all.length); pool[kind] = { all: all.map((_, q) => all[(q + first) % all.length]).sort((a, b) => (FACTS[a].rare || 0) - (FACTS[b].rare || 0)), n: 1 }; }
  for (let left = MOST - 3 - kinds.length; left > 0; left--) { let best = null, most = 0; for (const kind of kinds) { const p = pool[kind], v = use.get(kind) / (p.n * p.n); if (p.n < p.all.length && v > most) { most = v; best = p; } } if (!best) break; best.n++; }
  const set = new Uint8Array(n);
  for (const [{ i, j }, wish, zone] of plan) {
    const kind = pool[wish] ? wish : kinds[Math.floor(mix(i, j, seed + 6) * Math.min(4, kinds.length))], p = pool[kind], pics = p.all.slice(0, p.n), S = SIZES[zone] || ANY; let best = pics[0], top = -1;
    for (const k of pics) { // not the same one beside itself, nor right behind itself on the screen
      let v = (S[FACTS[k].size] ?? 1) * (0.4 + mix(i * 31 + k, j, seed + 7)) * (FACTS[k].rare ? 0.3 : 1);
      for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) if ((a || b) && map.inside(i + a, j + b) && set[(j + b) * N + i + a] === k + 1) v *= Math.max(Math.abs(a), Math.abs(b)) === 1 ? 0.12 : 0.5;
      if (v > top) { top = v; best = k; }
    }
    tree[j * N + i] = best; set[j * N + i] = best + 1;
  }
  // Ferns, bushes and fallen trunks at the feet of the trees, where one can see them: before the front row, and here and there inside.
  const low = FACTS.map((q, k) => k).filter((k) => !FACTS[k].block), some = low.length > 3 ? low.map((k) => [mix(k, seed, 3), k]).sort((a, b) => a[0] - b[0]).slice(0, 3).map((q) => q[1]) : low;
  if (some.length) for (const [{ i, j }, , zone] of plan) {
    if (zone === 'village' || zone === 'road' || zone === 'field' || zone === 'alone') continue; const front = !at(wood, i + 1, j + 1) || !at(wood, i + 1, j) || !at(wood, i, j + 1);
    if (mix(i, j, seed + 8) > (front ? 0.34 : 0.08)) continue; const k = some[Math.floor(mix(i, j, seed + 9) * some.length)], log = FACTS[k].size === 'log'; if (log && mix(i, j, seed + 10) > 0.2) continue;
    under.push({ k, i, j, x: i + 0.62 + mix(i, j, seed + 11) * 0.34, y: j + 0.62 + mix(i, j, seed + 12) * 0.34 });
  }
  under.sort((a, b) => a.x + a.y - b.x - b.y);
  return { tree, under, used: [...new Set([...plan.map(([o]) => tree[o.j * N + o.i]), ...under.map((u) => u.k)])].map((k) => PICS[k]) };
}

// Where people stand at the start, no crown hides them: the trees up to three tiles before them (towards the viewer) become young or thin ones that this land has anyway.
// (No palms: their leaves hang just where a rider's head is.)
const THIN = new Set(['deadtree', 'babul', 'ber']);
export function clearView(wood, map, people) {
  if (wood.cleared) return; wood.cleared = true;
  const N = map.size, slim = [...new Set(map.nodes.filter((o) => o.type === 'tree').map((o) => wood.tree[o.j * N + o.i]))].filter((k) => FACTS[k].size === 'young' || THIN.has(FACTS[k].kind)); if (!slim.length) return;
  const own = new Set(map.nodes.filter((o) => o.type === 'tree').map((o) => o.j * N + o.i));
  for (const u of people) for (let b = 0; b <= 3; b++) for (let a = 0; a <= 3; a++) {
    const i = Math.floor(u.x) + a, j = Math.floor(u.y) + b, k = j * N + i; if (!map.inside(i, j) || !own.has(k) || slim.includes(wood.tree[k])) continue;
    wood.tree[k] = slim[Math.floor(mix(i, j, 91) * slim.length)];
  }
}
