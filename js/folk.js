// The people of a town in a battle: they fetch water, sit before their houses, sell and buy, stand and talk. When fighting comes near they go inside.
// Only for the eye, like js/life.js: the rules never hear of them, nothing here writes to the game, is saved or draws from its random numbers. So nobody can
// choose them, attack them or hurt them, and a battle runs the same with or without them. They live in the towns of battles that ask for it with
// folk: true, round the houses that take no part (e.fled), and by the tents of every camp that takes no part. Their pictures are those of the villagers, in cloth of other colours; goods and pot: tools/blender/folkthings.py.
import { TILE_W, TILE_H } from './data.js';
import { T_WATER, T_FORD } from './map.js';
import { HEARTH } from './camps.js';
import { fire, smoke } from './fx.js';

const HW = TILE_W / 2, HH = TILE_H / 2, PACE = 0.95, HASTE = 2.4;
const any = (a, b) => a + Math.random() * (b - a), pick = (a) => a[Math.floor(Math.random() * a.length)];
const NEAR8 = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
const WARES = ['wares1', 'wares2', 'wares3'];

export class Folk {
  constructor(renderer, life) { this.R = renderer; this.life = life; this.guests = []; this.all = []; this.goods = []; }
  free(x, y, edge = 0.2) { return this.life.free(x, y, edge) && !this.goods.some((s) => Math.hypot(s.x - x, s.y - y) < 0.55); }

  // ---------------------------------------------------------------- who lives here
  begin(game) {
    this.game = game; this.guests = []; this.all = []; this.goods = []; this.t = 0; this.tick = 0; this.n = 0; this.fires = []; const M = game.mission; if (!M) return;
    const map = game.map, homes = game.ents.filter((e) => e.kind === 'building' && e.fled && e.built && !e.dead && !e.def.line && (e.type === 'camp' || (M.folk && ['house', 'market', 'storehouse'].includes(e.type))));
    this.wells = []; const N = map.size, wet = (i, j) => map.inside(i, j) && (map.terrain[j * N + i] === T_WATER || map.terrain[j * N + i] === T_FORD);
    for (const s of this.life.solid || []) if (s.m && s.m.name === 'well') this.wells.push([s.x, s.y, 1.05]);
    this.camp(game);
    for (const e of homes) {
      const h = Math.imul(e.tx * 73 + e.ty * 179 + 5, 2654435761) >>> 8, r = e.size / 2, front = [[0.2, r + 0.45], [r + 0.45, 0.2]]; // the two sides one sees
      const by = (n) => { for (let k = 0; k < 14; k++) { const [a, b] = front[(n + k) % 2], x = e.x + a + (a < 1 ? any(-r, r) : 0), y = e.y + b + (b < 1 ? any(-r, r) : 0); if (this.free(x, y)) return [x, y]; } return null; };
      const one = (what, at, more) => at && this.all.push({ what, home: e, x: at[0], y: at[1], at, dir: 0, an: 'idle', t: any(0, 9), next: any(4, 14), type: this.n % 5 < 3 === (what === 'water') ? 'villagerw' : 'villager', owner: 10 + (h + this.n * 3) % 6, id: 0, n: this.n++, ...more });
      if (e.type === 'market') { // three who sell, with their goods before them, and people who look at them
        for (let k = 0, made = 0; k < 120 && made < 3; k++) {
          const a = any(0, 6.28), d = r + any(0.7, 2.2 + k / 60), x = e.x + Math.cos(a) * d, y = e.y + Math.sin(a) * d;
          if (!this.free(x, y, 0.45) || !this.free(x + 0.55, y + 0.55, 0.3) || !this.free(x + 1.25, y + 0.1)) continue;
          this.goods.push({ x: x + 0.52, y: y + 0.52, name: WARES[made++ % 3] }); one('sell', [x, y], { sits: true, look: [1, 1] }); one('talk', [x + 1.25, y + 0.1], { look: [-1, 0.3], patron: true });
        }
      } else if (e.type === 'camp') { // by the cooking fire, if there is one
        const f = this.fires.find((q) => q.e === e), at = f && [[0.62, 0.1], [0.1, 0.62], [0.6, 0.6]].map(([a, b]) => [f.x + a, f.y + b]).find((q) => this.free(...q, 0.1));
        if (at) one('sit', at, { sits: true, look: [f.x - at[0], f.y - at[1]] }); else if (h % 2) one('sit', by(0), { sits: true }); if (h % 3 === 0) one('talk', by(1));
      } else {
        const well = this.source(e, wet, map); if (well && h % 3 === 0) one('water', by(0), { well, stage: 0 });
        if (h % 5 < 3) one('sit', by(h & 1), { sits: h % 5 < 2 }); if (h % 4 === 1) { const q = by(1); if (q) { one('talk', q, { look: [1, -1] }); if (this.free(q[0] + 0.62, q[1] - 0.62)) one('talk', [q[0] + 0.62, q[1] - 0.62], { look: [-1, 1] }); } }
        if (h % 7 === 2) one('stroll', by(0));
      }
    }
    this.hamlets(game);
    for (const c of this.all) { c.id = c.n * 3 + (c.sits ? 2 : c.what === 'sit' ? 1 : 0); if (c.look) this.face(c, ...c.look); else if (c.what === 'sit') this.face(c, c.x - c.home.x, c.y - c.home.y); } // the number says how he rests (js/sprites.js): on his heels, on his stick, upright
  }
  // The people of the little villages of the wide country (js/bigland.js, far.huts): one or two by most huts, who sit, or walk slowly about near home.
  // A hut is scenery and no thing of the match, so their home is only a place; one of these moves only while he is on the screen (c.seen, sights()).
  hamlets(game) {
    const map = game.map, huts = map.core && map.land.far && map.land.far.huts; if (!huts) return;
    for (const [x, y] of huts) {
      const tx = x + map.off, ty = y + map.off, e = { x: tx + 1, y: ty + 1, size: 2, tx, ty, owner: 0, hp: 1, maxHp: 1 }, h = Math.imul(tx * 73 + ty * 179 + 5, 2654435761) >>> 8;
      const by = (n) => { for (let k = 0; k < 14; k++) { const b = (n + k) % 2, at = b ? [e.x + 1.45, e.y + any(-1, 1)] : [e.x + any(-1, 1), e.y + 1.45]; if (this.free(...at)) return at; } return null; };
      const one = (what, at, more) => at && this.all.push({ what, home: e, x: at[0], y: at[1], at, dir: 0, an: 'idle', t: any(0, 9), next: any(2, 9), type: this.n % 2 ? 'villagerw' : 'villager', owner: 10 + (h + this.n * 3) % 6, id: 0, n: this.n++, hut: true, seen: -9, ...more });
      if (h % 4 < 3) one('amble', by(h & 1)); if (h % 5 === 0) one('sit', by(1), { sits: true });
    }
  }
  // The hearths before the tents, and what lies about in a camp: a pot over a fire, spears in a rack, bales.
  camp(game) {
    const S = this.R.sprites, tents = game.ents.filter((e) => e.type === 'camp' && e.built && !e.dead), things = ['campfire', 'campspears', 'campbales'].filter((n) => S.man.decor[n]);
    for (const e of tents) { const L = S.looks('camp', e.style || S.ages[e.owner] || 1), p = HEARTH[L[(e.look ?? e.id) % L.length]]; if (p) { const a = p[0] / 2 / HW, b = p[1] / 2 / HH; this.fires.push({ e, x: e.x + (a + b) / 2, y: e.y + (b - a) / 2, n: e.id }); } }
    tents.forEach((e, k) => { if (!things.length || k % 2) return; const name = things[(k / 2) % things.length], r = e.size / 2 + 0.8; for (const [a, b] of [[r, -0.6], [-0.6, r], [r, r], [-r, 0.6], [0.6, -r]]) if (this.free(e.x + a, e.y + b, 0.4)) { this.goods.push({ x: e.x + a, y: e.y + b, name, e }); if (name === 'campfire') this.fires.push({ e, x: e.x + a, y: e.y + b, n: k, pot: true }); return; } });
  }
  // Where they fetch water: the nearest well, or the bank of the river.
  source(e, wet, map) {
    let best = null, d = 16; for (const [x, y, r] of this.wells) { const q = Math.hypot(x - e.x, y - e.y); if (q < d) { for (let k = 0; k < 8; k++) { const a = k * 0.785 + 0.6, p = [x + Math.cos(a) * r, y + Math.sin(a) * r]; if (this.life.free(...p, 0.1)) { d = q; best = p; break; } } } }
    for (let r = 2; r < 14 && r < d; r++) for (let k = 0; k < 24; k++) { const a = k * Math.PI / 12, i = Math.floor(e.x + Math.cos(a) * r), j = Math.floor(e.y + Math.sin(a) * r); if (wet(i, j)) { for (const [p, q] of NEAR8) if (this.life.free(i + p + 0.5, j + q + 0.5)) return [i + p + 0.5, j + q + 0.5]; } }
    return best;
  }

  // ---------------------------------------------------------------- how they go: round the houses, tile by tile
  way(x0, y0, x1, y1) {
    if (this.life.clear(x0, y0, x1, y1)) return [[x1, y1]];
    const W = 44, ox = Math.floor((x0 + x1) / 2) - W / 2, oy = Math.floor((y0 + y1) / 2) - W / 2, key = (i, j) => (j - oy) * W + i - ox, from = new Int32Array(W * W).fill(-1), a = [Math.floor(x0), Math.floor(y0)], b = [Math.floor(x1), Math.floor(y1)];
    const line = [a]; from[key(...a)] = key(...a); let ok = false;
    for (let n = 0; n < line.length && !ok; n++) {
      const [i, j] = line[n];
      for (const [p, q] of NEAR8) {
        const u = i + p, v = j + q; if (u < ox || v < oy || u >= ox + W || v >= oy + W || from[key(u, v)] >= 0) continue; const end = u === b[0] && v === b[1];
        if (!end && !this.life.free(u + 0.5, v + 0.5)) continue; if (p && q && !(this.life.free(i + p + 0.5, j + 0.5, 0.1) && this.life.free(i + 0.5, j + q + 0.5, 0.1))) continue;
        from[key(u, v)] = key(i, j); if (end) { ok = true; break; } line.push([u, v]);
      }
    }
    if (!ok) return null; const out = [[x1, y1]]; for (let k = from[key(...b)]; k !== key(...a); k = from[k]) out.push([k % W + ox + 0.5, Math.floor(k / W) + oy + 0.5]); return out.reverse();
  }
  go(c, x, y, fast) { const w = this.way(c.x, c.y, x, y); if (!w) return false; c.way = w; c.fast = fast; c.an = 'walk'; c.t = 0; return true; }
  face(c, dx, dy) { c.dir = ((Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) % 8) + 8) % 8; }
  rest(c) { c.way = null; c.fast = false; c.an = 'idle'; c.t = 0; }
  inside(c, long) { this.rest(c); c.in = long; c.x = c.at[0]; c.y = c.at[1]; if (c.what === 'water') c.stage = 0; }

  update(dt, game) {
    this.travel(dt);
    if (game !== this.game) { if (!this.life.ready || this.life.game !== game) return; this.begin(game); }
    this.t += dt; if (!this.all.length) return; this.tick -= dt; const look = this.tick <= 0; if (look) this.tick = 0.4;
    const W = this.life.weather, night = game.mission.night ? game.mission.night(game) : 0, rain = W && W.rain > 0.35;
    for (const c of this.all) {
      const camp = c.home.type === 'camp', indoors = rain || (night > 0.25 && !camp); // by night a camp sits round its fires
      if (c.off) { if (!c.way) c.lost = true; } else if (c.home.dead || c.home.hp < c.home.maxHp * 0.97) { // their house is no shelter any more: away with them, far from the fight
        if (c.in > 0) { c.lost = true; continue; } c.off = true; const dx = c.x - c.home.x, dy = c.y - c.home.y, l = Math.hypot(dx, dy) || 1; if (![[1, 0], [0.7, 0.7], [0.7, -0.7], [0, 1], [0, -1]].some(([a, b]) => { const x = c.x + (dx * a - dy * b) / l * 9, y = c.y + (dy * a + dx * b) / l * 9; return this.life.free(x, y) && this.go(c, x, y, true); })) c.lost = true;
      }
      if (c.lost || (c.hut && this.t - c.seen > 1)) continue;
      if (c.in > 0) { c.in -= dt; if (c.in <= 0 && (indoors || this.danger(c, game))) c.in = any(6, 12); continue; }
      if (look && !c.fast && (this.danger(c, game) || (indoors && Math.random() < 0.1))) { if (Math.hypot(c.x - c.at[0], c.y - c.at[1]) < 0.4 || !this.go(c, ...c.at, true)) { this.inside(c, any(18, 30)); continue; } }
      c.t += dt;
      if (c.way) {
        const [x, y] = c.way[0], dx = x - c.x, dy = y - c.y, d = Math.hypot(dx, dy), v = (c.fast ? HASTE : c.hut ? PACE * 0.55 : PACE) * dt; if (d > 0.02) this.face(c, dx, dy);
        if (d > v) { c.x += dx / d * v; c.y += dy / d * v; continue; }
        c.x = x; c.y = y; c.way.shift(); if (c.way.length) continue; const fled = c.fast; this.rest(c); if (fled && !c.off) { this.inside(c, any(18, 30)); continue; }
        if (c.look) this.face(c, ...c.look); if (c.what === 'water') { c.stage++; c.next = c.stage === 1 ? any(3, 6) : any(12, 30); } else c.next = any(5, 16); continue;
      }
      if ((c.next -= dt) > 0) continue; c.next = any(6, 18);
      if (c.what === 'water') { if (c.stage === 0) { if (!this.go(c, ...c.well)) c.what = 'talk'; } else if (c.stage === 1) this.go(c, ...c.at); else this.inside(c, any(8, 25)); } // home with the full pot, and in
      else if (c.what === 'amble') { const x = c.home.x + any(-3.5, 3.5), y = c.home.y + any(-3.5, 3.5); if (Math.random() < 0.35) this.go(c, ...c.at); else if (this.free(x, y, 0.3)) this.go(c, x, y); }
      else if (c.what === 'stroll' || (c.patron && Math.random() < 0.4)) { const o = pick(this.all), p = Math.hypot(o.x - c.x, o.y - c.y) < 12 ? [o.x + any(-1, 1), o.y + any(-1, 1)] : null; const back = c.patron && Math.hypot(c.x - c.at[0], c.y - c.at[1]) > 0.5; if (back) this.go(c, ...c.at); else if (p && this.free(...p)) this.go(c, ...p); }
    }
    if (look) this.all = this.all.filter((c) => !c.lost);
  }
  // Blows or shots near by. In a town of the player also the enemy's soldiers who come this way; elsewhere people know him and fear only the fight.
  danger(c, game) {
    if (this.life.heat(c.x, c.y, 8) > 1) return true; if (c.home.owner) return false; let foe = false;
    game.forUnitsNear(c.x, c.y, 5, (u) => { if (!u.dead && game.foe(0, u.owner) && !u.fled) foe = true; }); return foe;
  }

  // ---------------------------------------------------------------- drawing: they stand among the other sights of the land, so that whoever is in front hides whoever is behind
  // Travellers who only pass (js/alive.js): each goes along his way, a list of places, and is gone at its end. type, owner: his pictures; pace: tiles a second; late: seconds until he sets out; end: called when he is there.
  pass(type, owner, way, pace, late = 0, end = null) { this.guests.push({ type, owner, way, pace, late, end, k: 1, x: way[0].x, y: way[0].y, dir: 0, d: 0, id: 90001 + this.guests.length * 7 }); }
  travel(dt) {
    for (const c of this.guests) {
      if ((c.late -= dt) > 0) continue; let go = c.pace * dt; c.d += go;
      while (go > 0 && c.k < c.way.length) { const q = c.way[c.k], dx = q.x - c.x, dy = q.y - c.y, l = Math.hypot(dx, dy); if (l > 0.05) c.dir = (Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) + 8) % 8; if (l <= go) { c.x = q.x; c.y = q.y; go -= l; c.k++; } else { c.x += dx / l * go; c.y += dy / l * go; go = 0; } }
      if (c.k >= c.way.length && !c.gone) { c.gone = true; if (c.end) c.end(); }
    }
    if (this.guests.some((c) => c.gone)) this.guests = this.guests.filter((c) => !c.gone);
  }
  sights(game, left, right, top, bottom, out) {
    if (game !== this.game || !this.fires) return; const S = this.R.sprites, seen = (o) => { o.sx = (o.x - o.y) * HW; o.sy = (o.x + o.y) * HH; return o.sx > left && o.sx < right && o.sy > top && o.sy < bottom && game.exploredAt(o.x, o.y); }; // as one sees their houses
    for (const f of this.fires) { if (f.e.dead || (this.life.weather && this.life.weather.rain > 0.35) || !seen(f)) continue; const k = f.n * 1.7, up = f.pot ? 6 : 2; out.push({ sx: f.sx, sy: f.sy + 0.5, paint: (ctx) => { smoke(ctx, f.sx, f.sy - up - 8, 0.45, this.t, k, 0.35); fire(ctx, f.sx, f.sy - up, 0.25, this.t, k); } }); }
    for (const s of this.goods) if (seen(s) && !(s.e && s.e.dead)) { const m = S.man.decor[s.name]; if (m) out.push({ sx: s.sx, sy: s.sy, paint: (ctx) => { const img = S.tint(m.file, s.e ? s.e.owner : 0, m.pixel); if (img) this.R.blit(ctx, { img, file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay }, s.sx, s.sy); } }); }
    for (const c of this.guests) { if (c.late > 0 || !seen(c)) continue; const f = S.unitFrame(c.type, c.owner, c.dir, 'walk', c.d, 1, { id: c.id, type: c.type, carry: null }, 99); if (f) out.push({ sx: c.sx, sy: c.sy, paint: (ctx) => this.R.blit(ctx, f, c.sx, c.sy) }); }
    for (const c of this.all) {
      if (!seen(c)) continue; c.seen = this.t; if (c.in > 0) continue; const pot = c.what === 'water' && !c.fast && c.stage < 2 && (c.way || c.stage === 0), u = { id: c.id, type: c.type, carry: pot ? { n: 1, res: 'food' } : null };
      const f = S.unitFrame(c.type, c.owner, c.dir, c.an, c.an === 'idle' ? c.t + 3 : c.t, c.fast ? HASTE : c.hut ? PACE * 0.55 : PACE, u, 99); if (!f) continue;
      out.push({ sx: c.sx, sy: c.sy, paint: (ctx) => { this.R.blit(ctx, f, c.sx, c.sy); if (pot && f.head) this.pot(ctx, S, c, u, f); } });
    }
  }
  pot(ctx, S, c, u, f) {
    const m = S.man.decor.waterpot, img = m && S.raw[m.file]; if (!img) return; const L = S.headLoad({ ...u, owner: c.owner }, f.row); if (!L) return;
    const [dx, dy, front] = f.head, p = f.pixel, x = c.sx + dx / p + (L.sw / 2 - L.ax) / p, y = c.sy + dy / p + (L.sh - L.ay - 6) / p;
    this.R.blit(ctx, { img, file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.w / 2, ay: m.h - 1 }, x, y);
    if (front) { ctx.save(); ctx.beginPath(); ctx.rect(c.sx - 60, c.sy - 90, 120, y - 4 - c.sy + 90); ctx.clip(); this.R.blit(ctx, f, c.sx, c.sy); ctx.restore(); } // his hand is before it
  }
}
