// How the computer walls its town: a rectangle of ramparts that leans on woods, water, rocks and the edge of the land, with gates where its people walk.
// Only the plan and the work on it. The pieces cost and take as long as the player's; js/ai.js decides when to begin.
import { BUILDINGS, costOf } from './data.js';
import { T_WATER, T_FORD } from './map.js';

const WING = 5; // so many pieces of wall go up on either side together with a gate
const NEXT = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const TXEN = [...NEXT].reverse();
const ROUND = [...NEXT, [1, 1], [1, -1], [-1, 1], [-1, -1]];

export class Rampart {
  constructor(game, owner, crew) {
    this.g = game; this.owner = owner; this.crew = crew;
    this.ring = null; // { x0, y0, x1, y1, gates: [[type, tx, ty]] }: the tiles of the rampart and where it opens
    this.t = 0; this.tryT = 0; this.short = 0; // short: how much stone and wood the work still asks for
    this.shut = false; // the rampart is complete
  }
  get roomy() { const t = this.g.map.land.towns; return !!t && !t[this.owner].old; } // js/towns.js
  save() { return { ring: this.ring, t: this.t, tryT: this.tryT, short: this.short, shut: this.shut }; }
  restore(o) { if (o) Object.assign(this, o); this.keep = null; }

  // ---------------------------------------------------------------- the lie of the land
  // Closed by nature: water, trees, ore, wells, and what lies beyond the edge. Buildings of either side do not count as a wall.
  // The missing pieces on both sides of a gate: a gate never stands alone in the grass.
  wings(gate, lack) { const [a, , , b] = this.tilesOf(gate); return lack.filter(([i, j]) => Math.min(Math.abs(i - a[0]) + Math.abs(j - a[1]), Math.abs(i - b[0]) + Math.abs(j - b[1])) <= WING); }
  nature(i, j) {
    const map = this.g.map;
    if (!map.inside(i, j)) return true;
    const k = map.idx(i, j);
    return (map.terrain[k] === T_WATER && !(map.deck && map.deck[k])) || (map.block[k] > 0 && map.side[k] === 0);
  }
  // The same for the whole land at once, 1 where it is closed: made anew only when something was set up or fell.
  wild() {
    const map = this.g.map, n = map.size * map.size, was = map.wild; if (was && was.at === map.changed) return was.tiles;
    const { terrain, block, side, out } = map, tiles = was ? was.tiles : new Uint8Array(n);
    for (let k = 0; k < n; k++) tiles[k] = out[k] || (terrain[k] === T_WATER && !(map.deck && map.deck[k])) || (block[k] > 0 && side[k] === 0) ? 1 : 0;
    map.wild = { tiles, at: map.changed }; return tiles;
  }
  // Every tile that can be walked to from the start. shut: 1 for each closed tile. People go round corners only where both sides are free, so straight steps are enough.
  flood(from, shut) {
    const N = this.g.map.size, seen = new Uint8Array(N * N), list = this.g.map._row ??= new Int32Array(N * N); let n = 0, end = 1;
    list[0] = from[1] * N + from[0]; seen[list[0]] = 1;
    while (n < end) {
      const k = list[n++], i = k % N;
      if (i < N - 1 && !seen[k + 1] && !shut[k + 1]) { seen[k + 1] = 1; list[end++] = k + 1; } if (i > 0 && !seen[k - 1] && !shut[k - 1]) { seen[k - 1] = 1; list[end++] = k - 1; }
      if (k + N < N * N && !seen[k + N] && !shut[k + N]) { seen[k + N] = 1; list[end++] = k + N; } if (k >= N && !seen[k - N] && !shut[k - N]) { seen[k - N] = 1; list[end++] = k - N; }
    }
    return seen;
  }
  on(r, i, j) { return ((i === r.x0 || i === r.x1) && j >= r.y0 && j <= r.y1) || ((j === r.y0 || j === r.y1) && i >= r.x0 && i <= r.x1); }
  rim(r) {
    const out = [];
    for (let i = r.x0; i < r.x1; i++) out.push([i, r.y0]);
    for (let j = r.y0; j < r.y1; j++) out.push([r.x1, j]);
    for (let i = r.x1; i > r.x0; i--) out.push([i, r.y1]);
    for (let j = r.y1; j > r.y0; j--) out.push([r.x0, j]);
    return out;
  }
  // The tiles of the rim that part the town from the enemy's land. Where nature already does it, nothing is needed.
  needed(r) {
    const g = this.g, N = g.map.size, me = g.map.starts[this.owner], foe = g.map.starts[g.rival(this.owner)], shut = this.wild().slice(); for (const [i, j] of this.rim(r)) if (i >= 0 && j >= 0 && i < N && j < N) shut[j * N + i] = 1;
    const inner = this.flood([me.x, me.y], shut), outer = this.flood([foe.x, foe.y], shut), next = (set, i, j) => ROUND.some(([a, b]) => { const x = i + a, y = j + b; return x >= 0 && y >= 0 && x < N && y < N && set[y * N + x]; });
    return this.rim(r).filter(([i, j]) => !this.nature(i, j) && next(inner, i, j) && next(outer, i, j));
  }

  // ---------------------------------------------------------------- the plan
  plan(town, blds) {
    const g = this.g, map = g.map, N = map.size;
    if (Math.hypot(town.x - map.starts[this.owner].x, town.y - map.starts[this.owner].y) > 6) return false; // a town founded elsewhere stays open
    // everything of the town near the hall lies inside, with a lane along the wall
    let bx0, by0, bx1, by1; const box = (less) => { bx0 = town.tx; by0 = town.ty; bx1 = town.tx + 4; by1 = town.ty + 4; for (const b of blds) {
      const d = Math.max(Math.abs(b.x - town.x), Math.abs(b.y - town.y));
      if (b.def.passive || b.def.lowly || d > (b.type === 'storehouse' ? 9 : b.def.walkable ? 11 : this.roomy ? 27 : 15) - less) continue;
      bx0 = Math.min(bx0, b.tx); by0 = Math.min(by0, b.ty); bx1 = Math.max(bx1, b.tx + b.size); by1 = Math.max(by1, b.ty + b.size);
    } };
    box(0);
    // how many pieces, and how many tiles that cannot be built on, lie before each tile of a row or column
    const open = [new Uint16Array(N * (N + 1)), new Uint16Array(N * (N + 1))], bad = [new Uint16Array(N * (N + 1)), new Uint16Array(N * (N + 1))], W = N + 1, wild = this.wild(), lo = Math.max(0, Math.min(bx0, by0) - 11), hi = Math.min(N, Math.max(bx1, by1) + 11); // counted only round the town
    for (let q = lo; q < hi; q++) for (let p = lo; p < hi; p++) for (let s = 0; s < 2; s++) {
      const i = s ? q : p, j = s ? p : q, k = j * N + i, at = q * W + p, free = !wild[k];
      open[s][at + 1] = open[s][at] + (free ? 1 : 0);
      bad[s][at + 1] = bad[s][at] + (free && (map.terrain[k] === T_FORD || (map.deck && map.deck[k]) || map.side[k] || map.occ[k]) ? 1 : 0);
    }
    const lim = (v) => Math.max(0, Math.min(N - 1, v)), sum = (t, s, q, a, b) => t[s][q * W + b + 1] - t[s][q * W + a], picks = [], most = this.roomy ? 54 : 38;
    for (const less of [0, 2, 4, 6]) { if (less) box(less); // the town has grown so wide that no line round it is free: closer to the hall then, and the houses farthest out stay outside
    for (let w = 2; w <= 9; w++) for (let n = 2; n <= 9; n++) for (let e = 2; e <= 9; e++) for (let s = 2; s <= 9; s++) {
      const r = { x0: lim(bx0 - w), y0: lim(by0 - n), x1: lim(bx1 - 1 + e), y1: lim(by1 - 1 + s) };
      if (r.x1 - r.x0 > most || r.y1 - r.y0 > most) continue;
      if (sum(bad, 0, r.y0, r.x0, r.x1) + sum(bad, 0, r.y1, r.x0, r.x1) + sum(bad, 1, r.x0, r.y0, r.y1) + sum(bad, 1, r.x1, r.y0, r.y1)) continue;
      const cost = sum(open, 0, r.y0, r.x0, r.x1) + sum(open, 0, r.y1, r.x0, r.x1) + sum(open, 1, r.x0, r.y0, r.y1) + sum(open, 1, r.x1, r.y0, r.y1);
      picks.push([cost - 0.35 * (w + n + e + s), r]); // a little room to grow is worth a few pieces
    }
    if (picks.length) break; }
    picks.sort((a, b) => a[0] - b[0]);
    this.draft = picks.filter((q, n) => n < 60 && n % 6 === 0).map((q) => q[1]); // neighbours in the list are almost the same
    return true;
  }
  // The next of the plans is looked at; the first good one is taken. One at a time, so that the game never halts for it.
  choose(town) {
    const r = this.draft[0]; if (!r) { this.draft = this.went = null; return; }
    if (!this.went) { this.went = this.ways(town); return; } // the ways at one moment, the gates at the next
    this.draft.shift(); const ways = this.went; this.went = null;
    if (this.rim(r).some(([i, j]) => { const k = this.g.map.idx(i, j); return !this.nature(i, j) && (this.g.map.side[k] || this.g.map.occ[k]); })) return; // somebody has built there since
    r.gates = this.gates(r, ways);
    if (r.gates && this.sound(r, ways)) { this.ring = r; this.keep = null; this.draft = null; }
  }
  // Where the people go: from the hall to all goods around, to the storehouses outside and to the enemy. A tree of shortest ways, walked backwards.
  ways(town) {
    const g = this.g, map = g.map, N = map.size, me = map.starts[this.owner], foe = map.starts[g.rival(this.owner)], back = new Int32Array(N * N).fill(-1), start = me.y * N + me.x, list = map._row ??= new Int32Array(N * N), own = this.owner + 1, wild = this.wild(), { block, side } = map; let end = 1;
    back[start] = start; list[0] = start;
    const free = (x, y, k) => !wild[k] && (!block[k] || (side[k] & 7) !== own || (x >= town.tx && x < town.tx + 4 && y >= town.ty && y < town.ty + 4));
    for (let n = 0; n < end; n++) {
      const k = list[n], i = k % N, j = (k - i) / N;
      for (let m = 0, way = n % 2 ? NEXT : TXEN; m < 4; m++) { const x = i + way[m][0], y = j + way[m][1], q = y * N + x; if (x < 0 || y < 0 || x >= N || y >= N || back[q] >= 0 || !free(x, y, q)) continue; back[q] = k; list[end++] = q; }
    }
    const ends = [], to = (i, j, weight) => { for (const [a, b] of [[0, 0], ...ROUND]) { const x = i + a, y = j + b; if (map.inside(x, y) && back[y * N + x] >= 0) { ends.push([y * N + x, weight]); return; } } };
    for (const e of g.ents) {
      if (e.dead) continue;
      const d = Math.hypot(e.x - town.x, e.y - town.y);
      if (e.kind === 'node' && !e.def.wet && d < 30) to(e.tx, e.ty, (e.res === 'wood' ? 0.4 : 3) * (d < 18 ? 1 : 0.4));
      else if (e.kind === 'building' && e.owner === this.owner && (e.type === 'storehouse' || e.type === 'mill')) to(e.tx, e.ty, 20);
    }
    to(foe.x + 4, foe.y + 4, 40);
    return { back, ends, start };
  }
  gates(r, { back, ends, start }) {
    const map = this.g.map, N = map.size, votes = new Map(), out = [];
    for (const [end, weight] of ends) {
      let k = end, cross = -1;
      while (k !== start) { if (this.on(r, k % N, Math.floor(k / N))) cross = k; k = back[k]; } // the crossing nearest to the hall
      if (cross >= 0) votes.set(cross, (votes.get(cross) || 0) + weight);
    }
    const spots = [], fit = (i, j, a, b) => { // two free tiles before and behind the opening
      for (let d = -2; d <= 2; d++) { const x = i + b * d, y = j + a * d; if (this.nature(x, y) || (map.block[map.idx(x, y)] && d)) return false; }
      return true;
    };
    for (const y of [r.y0, r.y1]) for (let i = r.x0 + 1; i + 4 <= r.x1; i++) if (map.areaFree(i, y, 1) && map.areaFree(i + 3, y, 1) && map.areaFree(i + 1, y, 1) && map.areaFree(i + 2, y, 1) && fit(i + 1, y, 1, 0) && fit(i + 2, y, 1, 0)) spots.push(['gate_x', i, y, i + 2, y]);
    for (const x of [r.x0, r.x1]) for (let j = r.y0 + 1; j + 4 <= r.y1; j++) if (map.areaFree(x, j, 1) && map.areaFree(x, j + 3, 1) && map.areaFree(x, j + 1, 1) && map.areaFree(x, j + 2, 1) && fit(x, j + 1, 0, 1) && fit(x, j + 2, 0, 1)) spots.push(['gate_y', x, j, x, j + 2]);
    while (out.length < 4 && spots.length) {
      let best = null, most = 0;
      for (const s of spots) {
        if (out.some((o) => Math.hypot(o[3] - s[3], o[4] - s[4]) < 11)) continue;
        let n = 0;
        for (const [k, w] of votes) { const d = Math.hypot((k % N) - s[3], Math.floor(k / N) - s[4]); if (d < 13) n += w / (1 + d * 0.35); }
        if (n > most) { most = n; best = s; }
      }
      if (!best || (out.length >= 2 && most < 8)) break;
      out.push(best);
      for (const k of votes.keys()) if (Math.hypot((k % N) - best[3], Math.floor(k / N) - best[4]) < 9) votes.delete(k);
    }
    return out.length ? out.map((s) => s.slice(0, 3)) : null;
  }
  doors(r) { return r.gates.flatMap(([type, x, y]) => BUILDINGS[type].door.map((d) => (type === 'gate_x' ? [x + d, y] : [x, y + d]))); }
  tilesOf([type, x, y]) { return [0, 1, 2, 3].map((d) => (type === 'gate_x' ? [x + d, y] : [x, y + d])); }
  // Would everybody still get out? The goods around the town, its storehouses and its people have to be within reach through the gates.
  sound(r, { ends }) {
    const g = this.g, N = g.map.size, me = g.map.starts[this.owner], key = (i, j) => j * N + i, wall = new Set(this.needed(r).map(([i, j]) => key(i, j)));
    for (const gate of r.gates) for (const [i, j] of this.tilesOf(gate)) wall.add(key(i, j));
    for (const [i, j] of this.doors(r)) wall.delete(key(i, j));
    const shut = this.wild().slice(); for (const k of wall) shut[k] = 1; const seen = this.flood([me.x, me.y], shut);
    let all = 0, lost = 0;
    for (const [k, w] of ends) { all += w; if (!seen[k]) lost += w; }
    if (lost > all * 0.08) return false;
    return !g.active.some((e) => e.owner === this.owner && !e.dead && !e.def.passive && !e.def.lowly && !seen[key(Math.floor(e.x), Math.floor(e.y))] && !this.on(r, Math.floor(e.x), Math.floor(e.y)));
  }

  // New buildings keep off the line of the wall, the lane beside it and the ground before the gates.
  bars(tx, ty, size) {
    const r = this.ring;
    if (!r) return false;
    if (!this.keep) {
      const N = this.g.map.size, k = this.keep = new Set(), add = (i, j) => k.add(j * N + i);
      for (const [i, j] of this.rim(r)) for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) add(i + a, j + b);
      for (const [i, j] of this.doors(r)) for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++) add(i + a, j + b);
    }
    for (let j = ty; j < ty + size; j++) for (let i = tx; i < tx + size; i++) if (this.keep.has(j * this.g.map.size + i)) return true;
    return false;
  }
  inside(x, y) { const r = this.ring; return !!r && x > r.x0 && x < r.x1 + 1 && y > r.y0 && y < r.y1 + 1; }

  // ---------------------------------------------------------------- the work
  // keep: goods that are meant for something else. calm: no enemy is at the walls.
  update(town, blds, vills, keep, calm) {
    const g = this.g, me = this.owner;
    if (g.time < this.t) return;
    this.t = g.time + 3;
    if (!this.ring) {
      if (this.draft) { this.t = g.time + 1; this.choose(town); return; }
      if (g.time < this.tryT || !calm) return;
      this.tryT = g.time + 45;
      if (this.plan(town, blds)) this.t = g.time + 1;
      return;
    }
    const mine = blds.filter((b) => b.def.passive && !b.def.sacred), res = g.players[me].res, age = g.players[me].age;
    const pays = (cost) => Object.keys(cost).every((r) => res[r] - (keep[r] || 0) >= cost[r]);
    const doors = new Set(this.ring.gates.flatMap((q) => this.tilesOf(q)).map(([i, j]) => j * g.map.size + i)), one = costOf('wall', age), holes = () => this.needed(this.ring).filter(([i, j]) => !doors.has(j * g.map.size + i) && !g.wallAt(i, j, me)); // trees are felled and walls broken, so the gaps are looked for again each time
    let gaps = holes(), going = mine.filter((b) => !b.built).length;
    // the gates come first, each with a piece of wall on both sides, and no row is closed before people can pass through them
    let open = 0, missing = 0;
    for (const gate of this.ring.gates) {
      const b = mine.find((e) => e.def.door && e.tx === gate[1] && e.ty === gate[2]);
      if (b) { if (b.built) open++; else missing++; continue; }
      missing++;
      if (!calm || (!open && this.shut)) continue;
      const wings = this.wings(gate, gaps), all = { ...costOf(gate[0], age) }; for (const r in one) all[r] = (all[r] || 0) + one[r] * wings.length;
      if (!pays(all)) continue;
      const made = g.placeBuilding(me, gate[0], gate[1], gate[2], []); if (!made.id) continue;
      mine.push(made);
      for (const [i, j] of wings) { const w = g.placeBuilding(me, 'wall', i, j, []); if (w.id) { mine.push(w); going++; } }
      gaps = holes();
    }
    this.short = missing || gaps.length ? gaps.length * (one.stone || 0) + missing * 60 : 0;
    this.shut = !gaps.length && !missing;
    const few = !missing && gaps.length <= 6; // a hole of a few pieces does not wait until the next age is paid
    // Where the stone is missing but wood lies there, a bamboo fence closes the gap for now; when there is stone again the wall is laid over it.
    const cane = !g.mission && !BUILDINGS.fence.unseen && res.wood - (keep.wood || 0) > 150, soft = pays(one) && !gaps.length ? mine.filter((b) => b.type === 'fence' && b.built && !b.dead).slice(0, 4) : [];
    for (const b of soft) { if (going >= 10 || !pays(one)) break; const made = g.placeBuilding(me, 'wall', b.tx, b.ty, []); if (made.id) { mine.push(made); going++; } }
    if (calm && gaps.length && (!missing || open >= 2)) for (const [i, j] of gaps) {
      const stone = pays(one) || (few && Object.keys(one).every((r) => res[r] >= one[r])); if (going >= 10 || !(stone || cane)) break;
      const made = g.placeBuilding(me, stone ? 'wall' : 'fence', i, j, []);
      if (made.id) { mine.push(made); going++; }
    }
    this.free(vills);
    // a few villagers build and mend; each goes on to the next piece by himself
    if (!calm) return;
    const work = mine.filter((b) => !b.dead && (!b.built || (b.hp < b.maxHp * 0.8 && g.time - (b.lastHit || -99) > 12)));
    let hands = vills.filter((v) => v.order && v.order.t === 'build' && g.byId.get(v.order.id)?.def.passive && !g.byId.get(v.order.id).def.sacred).length;
    const most = Math.min(this.crew, Math.ceil(vills.length / 6), work.length);
    for (; hands < most; hands++) {
      const b = work[Math.floor((hands * work.length) / most)]; let best = null, bd = 75; // in a wide town the far side of the wall is a long walk from every field
      for (const v of vills) { if (v.order && (v.order.t !== 'gather' || (v.carry && v.carry.n > 5))) continue; const d = Math.hypot(v.x - b.x, v.y - b.y) + (v.order ? 4 : 0); if (d < bd) { bd = d; best = v; } }
      if (!best) break;
      g.cmdBuild([best], b);
    }
  }
  // Whoever is shut in or out without a gate is let through: the piece of wall beside him that lets him reach the town comes down again.
  free(vills) {
    const g = this.g, map = g.map, N = map.size, me = map.starts[this.owner], own = this.owner;
    const shut = new Uint8Array(N * N); for (let k = 0; k < N * N; k++) if ((map.side[k] & 7) !== own + 1 && (map.block[k] > 0 || (map.terrain[k] === T_WATER && !(map.deck && map.deck[k]))) && (!map.pals || !map.passable(k % N, (k / N) | 0, own))) shut[k] = 1;
    for (const b of g.active) if (b.owner === own && b.def.line && b.kind === 'building' && !b.dead) for (let y = 0; y < (b.h || b.size); y++) for (let x = 0; x < (b.w || b.size); x++) shut[(b.ty + y) * N + b.tx + x] = 1;
    const seen = this.flood([me.x, me.y], shut);
    for (const v of vills) {
      const i = Math.floor(v.x), j = Math.floor(v.y);
      if (seen[j * N + i] || ROUND.some(([a, b]) => map.inside(i + a, j + b) && seen[(j + b) * N + i + a])) { v.lost = 0; continue; }
      if ((v.lost = (v.lost || 0) + 1) < 3) continue;
      const cell = this.flood([i, j], Uint8Array.from(shut, (_, k) => (map.passable(k % N, (k / N) | 0, own) ? 0 : 1)));
      let best = null, bd = 1e9;
      for (const [x, y] of this.rim(this.ring)) {
        const w = g.wallAt(x, y, own, true);
        if (!w || !NEXT.some(([a, b]) => cell[(y + b) * N + x + a]) || !NEXT.some(([a, b]) => seen[(y + b) * N + x + a])) continue;
        const d = Math.hypot(x - v.x, y - v.y);
        if (d < bd) { bd = d; best = w; }
      }
      if (best) { g.kill(best); v.lost = 0; }
      return;
    }
  }
}
