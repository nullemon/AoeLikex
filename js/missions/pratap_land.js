// What the battles of Maharana Pratap have in common: the shape of the hills, and small helpers. Used by pratap.js and pratap_sieges.js.
import { O, raise, mine, say, soldiers, leave } from './kit.js';

export const FORCE = { easy: 0.7, standard: 1, hard: 1.12 }, force = (g) => FORCE[g.difficulty] || 1;
export const many = (g, n) => Math.max(1, Math.round(n * force(g)));
export const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), spot = (x, y) => ({ x: O + x, y: O + y });
export const slant = (s, d) => [(s + d) / 2, (s - d) / 2]; // s: down the screen, d: to the right
export const NAMES = ['Mewar', 'Mughals'], FLAGS = ['mewar', 'mughal'];

// ---------------------------------------------------------------- the land. Places are those of the 72-tile square, without O
export const hash = (i, j) => { let h = Math.imul(i * 374761393 + j * 668265263, 1274126177); h ^= h >>> 15; return ((Math.imul(h, 1103515245) ^ (h >>> 13)) >>> 0) / 4294967296; };
export const bump = (x, y, wide) => { // soft hills of chance, 0 to 1
  x /= wide; y /= wide; const i = Math.floor(x), j = Math.floor(y), u = (x - i) ** 2 * (3 - 2 * (x - i)), v = (y - j) ** 2 * (3 - 2 * (y - j));
  return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v;
};
export const off = (x, y, row) => { // how far from a row of points joined by straight lines
  let best = 1e9;
  for (let k = 1; k < row.length; k++) { const [a, b] = row[k - 1], [c, d] = row[k], t = Math.max(0, Math.min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2))); best = Math.min(best, Math.hypot(x - a - (c - a) * t, y - b - (d - b) * t)); }
  return best;
};
// A hillside: out is how many tiles one is beyond the open ground. Its foot is a closed edge of trees and crags; higher up it is thinner, and nobody gets there.
export const hillside = (out, rnd, crags = 0.12) => (out <= 0 ? null : out < 2.3 ? (rnd() < crags ? 'stone' : 'tree') : rnd() < (out < 7 ? 0.46 : 0.2) ? 'tree' : rnd() < 0.03 ? 'stone' : null);

export const begin = (g, task) => {
  g.task = task;
  for (const p of g.players) { p.age = 3; p.popCap = 60; for (const k in p.res) p.res[k] = 0; }
};
// Land the men of Mewar have known since they were children: it is on the map from the start, though not who stands on it now.
export const know = (g, open) => { const N = g.map.size, seen = g.players[0].explored; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (g.map.inside(i, j) && (g.map.core || /* on the wide lands the hills of the old field too: dark, they lay like a black wedge in a known country */ open(i + 0.5 - O, j + 0.5 - O) < 3.5)) seen[j * N + i] = 1; };
export const mapped = (g) => { for (const b of g.active) if (b.kind === 'building') b.seen = true; }; // where their houses and walls are, any herdsman can tell
export const cheer = (g, part) => { for (const u of soldiers(g, 0)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * part); }; // rest and food
export const wounded = (g) => { // those who outlived the battle in truth do not die in it here: they are led away
  for (const u of mine(g, 0)) if (u.fled && u.def.hero && u.type !== 'pratap' && u.type !== 'amarsingh') { if (!u.gone) { u.gone = g.time + 4; say(g, `${u.def.name} is wounded and is led away.`); } else if (g.time > u.gone) leave(g, u); }
};
export const ping = (g, at) => g.events.push({ type: 'land', x: at.x, y: at.y });
export const near = (g, o, at, r) => soldiers(g, o).filter((u) => far(u, at) < r);
export const calm = (b) => { if (b) { b.fled = true; b.cooldown = 1e9; } return b; }; // people who do not fight live here: nobody attacks it, nobody shoots from it
export const beacon = (g, x, y) => { const b = raise(g, 'beacon', 1, Math.floor(O + x), Math.floor(O + y)); b.fled = true; return b; }; // fled: nobody can harm it
export const go = (g, units, at) => { for (const u of units) if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - at.x, u.order.y - at.y) > 4) g.cmdMove([u], at.x, at.y, false); };

// Trees on closed ground stand in groups, with bare rock and ledges between them. For grow: country.with({ grow: groves(country) })
export const groves = (country) => function (x, y, rnd) {
  const it = country.grow.call(this, x, y, rnd); return it === 'tree' && country.shut(x, y) && bump(x + 37, y + 11, 4.2) < 0.52 ? null : it;
};
