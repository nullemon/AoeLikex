// What the battles of Shivaji have in common: used by shivaji.js and the other files of the campaign.
import { O, clear, raise } from './kit.js';
import { spot, far, calm } from './pratap_land.js';

export const NAMES = ['Marathas', 'Bijapur'], FLAGS = ['maratha', 'bijapur'];
export const begin = (g, task) => { g.task = task; for (const p of g.players) { p.age = 4; p.popCap = 90; for (const k in p.res) p.res[k] = 0; } };
// On Hard the enemy's soldiers stand a little longer. k: how much more health. Every man gets it once, also those who come later.
export const tough = (g, k) => { if (g.difficulty !== 'hard') return; for (const u of g.active) if (u.kind === 'unit' && u.owner === 1 && !u.dead && !u.tough) { u.tough = 1; u.maxHp = Math.round(u.maxHp * k); u.hp = Math.round(u.hp * k); } };
export const tiles = (at) => spot(...at);
// The wall of a fort along the outline that the land gives (land.plan), with its gates.
export const ramparts = (g, { plan }, owner = 0) => {
  const gap = new Set(), W = plan.wall;
  for (const { at: [x, y], side } of Object.values(plan.gates)) {
    const flat = side === 'n' || side === 's', type = flat ? 'gate_x' : 'gate_y', onWall = (i, j) => W.some(([a, b], k) => { const [c, d] = W[(k + 1) % W.length]; return i >= Math.min(a, c) && i <= Math.max(a, c) && j >= Math.min(b, d) && j <= Math.max(b, d); });
    let best = null; for (let r = 0; r < 5 && !best; r++) for (const d of [r, -r]) for (let s = -5; s <= 5 && !best; s++) { const i = flat ? Math.round(x) + s : Math.round(x) + d, j = flat ? Math.round(y) + d : Math.round(y) + s; if (Math.abs(s) <= 2 + r && [0, 1, 2, 3].every((k) => onWall(flat ? i + k : i, flat ? j : j + k)) && g.canPlace(owner, type, O + i, O + j, true)) best = [i, j]; }
    if (!best) continue; g.addBuilding(type, owner, O + best[0], O + best[1], true); for (let k = 0; k < 4; k++) gap.add(flat ? `${best[0] + k},${best[1]}` : `${best[0]},${best[1] + k}`);
  }
  W.forEach(([a, b], k) => { const [c, d] = W[(k + 1) % W.length], n = Math.max(Math.abs(c - a), Math.abs(d - b)); for (let q = 0; q < n; q++) { const x = a + Math.round((c - a) * q / n), y = b + Math.round((d - b) * q / n); if (!gap.has(`${x},${y}`) && g.canPlace(owner, 'wall', O + x, O + y, true)) g.addBuilding('wall', owner, O + x, O + y, true); } });
};
// The hill forts of the Deccan stand on dark rock and are built of it: walls and gates of dark basalt (style 5: tools/basalt.py, tools/blender/basalt_gate.py; without the pictures the grey stone of the third age).
export const hillstone = (g) => { for (const e of g.active) if (e.kind === 'building' && (e.type === 'wall' || e.type.startsWith('gate_'))) e.style = 5; };
// Who lives in a fort: houses, a granary, a cistern, where nobody fights. list: [type, x, y]. Called at the very end of setup(), so that the soldiers keep their numbers and the battle its course.
export const homes = (g, list, owner = 0) => { for (const [type, x, y] of list) { const b = raise(g, type, owner, O + x, O + y); if (b) Object.assign(calm(b), { style: 2, seen: true }); } }; // on its place, or where a tree of chance stands there, beside it
// A town where people live and nobody fights. rows: [x, y] of the first house, how many across and down, two tiles each; style 2: brick and red tiles. Only a tree on the very spot of a house goes.
export const quarter = (g, rows, markets = [], D = 0) => { // D: how much further in the land has them than they are written
  const all = rows.flatMap(([x, y, a, b]) => Array.from({ length: a * b }, (_, k) => ['house', D + x + (k % a) * 2, D + y + Math.floor(k / a) * 2, 2])).concat(markets.map(([x, y]) => ['market', D + x, D + y, 3]));
  clear(g, (e) => all.some(([, x, y, s]) => e.x > O + x - 0.1 && e.x < O + x + s + 0.1 && e.y > O + y - 0.1 && e.y < O + y + s + 0.1));
  for (const [type, x, y] of all) if (g.canPlace(0, type, O + x, O + y, true)) Object.assign(g.addBuilding(type, 0, O + x, O + y, true), { style: 2, seen: true, fled: true, cooldown: 1e9 });
};
// Along a road, point by point (line: places of the 72-tile square), fighting whoever is met on it. Each man remembers in leg how far he has come.
export const march = (g, units, line, fight = true) => {
  for (const u of units) {
    if (u.dead || u.fled) continue; u.leg ??= 0; while (u.leg < line.length - 1 && far(u, tiles(line[u.leg])) < 3.2) { u.leg++; if (u.order && (u.order.t === 'move' || u.order.t === 'amove')) u.order = null; }
    if (!u.order) { const at = tiles(line[u.leg]); if (far(u, at) > 1.6) g.cmdMove([u], at.x, at.y, fight); }
  }
};
