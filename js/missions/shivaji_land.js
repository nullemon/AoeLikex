// What the battles of Shivaji have in common: used by shivaji.js and the other files of the campaign.
import { O } from './kit.js';
import { spot, far } from './pratap_land.js';

export const NAMES = ['Marathas', 'Bijapur'], FLAGS = ['maratha', 'bijapur'];
export const begin = (g, task) => { g.task = task; for (const p of g.players) { p.age = 4; p.popCap = 90; for (const k in p.res) p.res[k] = 0; } };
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
// Along a road, point by point (line: places of the 72-tile square), fighting whoever is met on it. Each man remembers in leg how far he has come.
export const march = (g, units, line, fight = true) => {
  for (const u of units) {
    if (u.dead || u.fled) continue; u.leg ??= 0; while (u.leg < line.length - 1 && far(u, tiles(line[u.leg])) < 3.2) { u.leg++; if (u.order && (u.order.t === 'move' || u.order.t === 'amove')) u.order = null; }
    if (!u.order) { const at = tiles(line[u.leg]); if (far(u, at) > 1.6) g.cmdMove([u], at.x, at.y, fight); }
  }
};
