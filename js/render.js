// Draws the world: terrain, sprites, fog of war, selection marks and the minimap.
import { TILE_W, TILE_H, PLAYERS, MAP_SIZE, BUILDINGS, UNITS } from './data.js';
import { LOOK } from './looks.js';
import { paintGround, wearGround, groundDensity } from './ground.js';
import { fire, smoke, burst } from './fx.js';
import { COLLAPSE, RUIN_FADE, RUIN_GONE, BONES_FADE, BONES_GONE, OLD_FADE, OLD_GONE } from './sprites.js';
import { T_GRASS, T_DIRT, T_WATER, T_FORD } from './map.js';

const HW = TILE_W / 2, HH = TILE_H / 2;
const UP = 39.2; // logical pixels per tile-unit of height

export function toScreen(x, y) { return [(x - y) * HW, (x + y) * HH]; }
export function toWorld(sx, sy) { return [(sy / HH + sx / HW) / 2, (sy / HH - sx / HW) / 2]; }

export const ZOOM_MIN = 0.4, ZOOM_MAX = 3;

export class Renderer {
  constructor(canvas, minimap, sprites) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d', { alpha: false });
    this.mini = minimap;
    this.mctx = minimap.getContext('2d');
    this.sprites = sprites;
    this.cam = { x: 0, y: 0, zoom: 1 };
    this.vw = 1; this.vh = 1; this.dpr = 1;
    this.fog = document.createElement('canvas');
    this.fog.width = this.fog.height = MAP_SIZE;
    this.fogCtx = this.fog.getContext('2d');
    this.fogVersion = -1;
    this.miniBase = document.createElement('canvas');
    this.miniBase.width = this.miniBase.height = MAP_SIZE;
    this.miniT = 0;
    this.effects = [];
    this.stains = []; // drops of blood left on the ground
    this.pings = [];
    this.resize();
  }

  resize() {
    const r = this.canvas.getBoundingClientRect();
    this.dpr = LOOK.pixel ? 1 / LOOK.pixel : Math.min(window.devicePixelRatio || 1, 2);
    this.canvas.style.imageRendering = LOOK.pixel ? 'pixelated' : '';
    this.canvas.style.filter = LOOK.filter || '';
    this.vw = Math.max(1, r.width); this.vh = Math.max(1, r.height);
    this.canvas.width = Math.round(this.vw * this.dpr);
    this.canvas.height = Math.round(this.vh * this.dpr);
    const mr = this.mini.getBoundingClientRect();
    this.mw = Math.max(1, mr.width); this.mh = Math.max(1, mr.height);
    this.mini.width = Math.round(this.mw * this.dpr);
    this.mini.height = Math.round(this.mh * this.dpr);
  }

  // Centre the visible part of the map (above the bottom panel) on a tile.
  centerOn(x, y) {
    [this.cam.x, this.cam.y] = toScreen(x, y);
    this.cam.y += (this.padBottom || 0) / 2 / this.cam.zoom;
  }
  clampCam() {
    const [wx, wy] = toWorld(this.cam.x, this.cam.y);
    const cx = Math.max(0, Math.min(MAP_SIZE, wx)), cy = Math.max(0, Math.min(MAP_SIZE, wy));
    if (cx !== wx || cy !== wy) [this.cam.x, this.cam.y] = toScreen(cx, cy);
  }
  // canvas (CSS px) -> world tile coordinates
  pick(px, py) {
    const z = this.cam.zoom;
    return toWorld((px - this.vw / 2) / z + this.cam.x, (py - this.vh / 2) / z + this.cam.y);
  }
  project(x, y) {
    const [sx, sy] = toScreen(x, y), z = this.cam.zoom;
    return [(sx - this.cam.x) * z + this.vw / 2, (sy - this.cam.y) * z + this.vh / 2];
  }
  zoomAt(px, py, factor) {
    const [wx, wy] = this.pick(px, py);
    this.cam.zoom = Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, this.cam.zoom * factor));
    const [sx, sy] = toScreen(wx, wy), z = this.cam.zoom;
    this.cam.x = sx - (px - this.vw / 2) / z;
    this.cam.y = sy - (py - this.vh / 2) / z;
  }

  homeZoom() { return Math.min(1.15, Math.max(0.7, this.vw / 1100)); }
  // Glide to a closer or wider view, keeping the middle of the visible map in place. steps: +1 closer, -1 wider, 0 back to normal.
  zoomStep(steps) {
    const from = this.zoomTo || this.cam.zoom, to = steps ? from * 1.35 ** steps : this.homeZoom();
    this.zoomTo = Math.max(ZOOM_MIN, Math.min(ZOOM_MAX, to));
  }
  glideZoom(dt) {
    if (!this.zoomTo) return;
    const f = this.zoomTo / this.cam.zoom, near = Math.abs(f - 1) < 0.004;
    this.zoomAt(this.vw / 2, (this.vh - (this.padBottom || 0)) / 2, near ? f : f ** Math.min(1, dt * 11));
    if (near) this.zoomTo = null;
  }

  // A wound: drops fly off, fall and stay on the ground for a while.
  bleed(x, y, n) {
    for (let k = 0; k < n && this.stains.length < 240; k++) {
      const a = Math.random() * 7, r = 4 + Math.random() * 13;
      this.stains.push({ x, y, dx: Math.cos(a) * r, dy: Math.sin(a) * r * 0.5, up: 10 + Math.random() * 12, s: Math.random() < 0.35 ? 2 : 1, t: 0 });
    }
  }
  addEffect(e) { this.effects.push({ ...e, t: 0 }); }
  ping(x, y, color) { this.pings.push({ x, y, color, t: 0 }); }

  draw(game, view, alpha, dt) {
    const ctx = this.ctx, z = this.cam.zoom, dpr = this.dpr, map = game.map, N = map.size;
    this.glideZoom(dt);
    this.clampCam();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = 'rgb(8,10,8)';
    ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    const ox = dpr * (this.vw / 2 - this.cam.x * z), oy = dpr * (this.vh / 2 - this.cam.y * z), k = dpr * z;
    ctx.setTransform(k, 0, 0, k, ox, oy);
    this.k = k; this.ox = ox; this.oy = oy;
    ctx.imageSmoothingQuality = 'medium';
    ctx.imageSmoothingEnabled = !LOOK.pixel;

    // visible tile range
    const left = this.cam.x - this.vw / 2 / z, right = this.cam.x + this.vw / 2 / z;
    const top = this.cam.y - this.vh / 2 / z, bottom = this.cam.y + this.vh / 2 / z;
    const sMin = Math.floor(top / HH) - 2, sMax = Math.ceil(bottom / HH) + 2;
    const dMin = Math.floor(left / HW) - 2, dMax = Math.ceil(right / HW) + 2;
    this.drawWater(ctx, map, game.time, left, right, top, bottom);
    this.wear(game);
    this.drawTerrain(ctx, map, left, right, top, bottom);
    // glints drift over open water
    const explored = game.players[0].explored;
    for (let s = sMin; s <= sMax; s++) for (let d = dMin + ((dMin + s) & 1); d <= dMax; d += 2) {
      const i = (s + d) >> 1, j = (s - d) >> 1;
      if (i < 0 || j < 0 || i >= N || j >= N) continue;
      const idx = j * N + i, h = (idx * 7919) % 997, ph = (game.time * 0.35 + h / 997) % 1;
      if (map.terrain[idx] < T_WATER || !explored[idx] || ph > 0.45) continue;
      ctx.fillStyle = 'rgba(205,230,238,' + (0.4 * Math.sin((ph / 0.45) * Math.PI)).toFixed(2) + ')';
      const gx = Math.round((i - j) * HW - 14 + (h % 23) + ph * 5), gy = Math.round((i + j + 1) * HH - 6 + (h % 11));
      ctx.fillRect(gx, gy, 5 + (h % 5), 1); ctx.fillRect(gx + 3, gy + 1, 4, 1);
    }

    // collect what is on screen
    const list = [], ground = [];
    const mx = 140, my = 200;
    for (const e of game.ents) {
      if (e.dead) continue;
      let x = e.x, y = e.y;
      if (e.kind === 'unit') { x = e.px + (e.x - e.px) * alpha; y = e.py + (e.y - e.py) * alpha; }
      const sx = (x - y) * HW, sy = (x + y) * HH;
      if (sx < left - mx || sx > right + mx || sy < top - 60 || sy > bottom + my) continue;
      if (!game.shown(e)) continue;
      e.sx = sx; e.sy = sy;
      if (e.kind === 'building' && e.def.walkable) ground.push(e); else list.push(e);
    }
    const heaps = [];
    for (const r of game.ruins) {
      const [sx, sy] = toScreen(r.x, r.y);
      if (r.t >= RUIN_GONE || sx < left - mx * 2 || sx > right + mx * 2 || sy < top - 120 || sy > bottom + my * 1.5 || !game.visibleAt(r.x, r.y)) continue;
      r.sx = sx; r.sy = sy; (r.t < COLLAPSE ? list : heaps).push(r);
    }
    list.sort((a, b) => a.sy - b.sy);

    // ground layer: farms, corpses, selection rings, markers
    for (const e of ground) this.drawBuilding(ctx, e, view);
    for (const r of heaps) this.drawRuin(ctx, r);
    this.drawBlood(ctx, game, dt, false);
    for (const c of game.corpses) {
      const bones = this.sprites.decays(c.type), fade = bones ? BONES_FADE : OLD_FADE, gone = bones ? BONES_GONE : OLD_GONE;
      if (c.t >= gone || !game.visibleAt(c.x, c.y)) continue;
      const f = this.sprites.unitFrame(c.type, c.owner, c.dir, 'die', c.t);
      const [sx, sy] = toScreen(c.x, c.y);
      if (sx < left - mx || sx > right + mx || sy < top - 60 || sy > bottom + my) continue;
      ctx.globalAlpha = c.t > fade ? 1 - (c.t - fade) / (gone - fade) : 1;
      if (!bones) {
        const p = this.sprites.bloodPool(), g = Math.min(1, Math.max(0, c.t - 0.3) / 2) * UNITS[c.type].radius * 3.2;
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(p, sx - 20 * g, sy - 10 * g, 40 * g, 20 * g);
        ctx.imageSmoothingEnabled = !LOOK.pixel;
      }
      this.blit(ctx, f, sx, sy);
      ctx.globalAlpha = 1;
    }
    for (const e of list) if (view.selected.has(e.id)) this.ring(ctx, e, e.owner === 0 ? '#ffffff' : e.owner < 0 ? '#ffe9a8' : '#ff5a4d');
    if (view.hover && !view.selected.has(view.hover.id) && view.hover.sx !== undefined) this.ring(ctx, view.hover, 'rgba(255,255,255,0.45)');
    for (const m of view.markers) {
      const [sx, sy] = toScreen(m.x, m.y), p = m.t / 0.6;
      ctx.strokeStyle = m.color; ctx.globalAlpha = 1 - p; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(sx, sy, 6 + 14 * (1 - p), 3 + 7 * (1 - p), 0, 0, 7); ctx.stroke();
      ctx.globalAlpha = 1;
    }
    // rally flags of selected buildings
    for (const e of list) {
      if (e.kind === 'building' && e.owner === 0 && e.rally && view.selected.has(e.id)) {
        const [rx, ry] = toScreen(e.rally.x, e.rally.y);
        ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.setLineDash([4, 4]); ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(e.sx, e.sy); ctx.lineTo(rx, ry); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = '#3b2a1a'; ctx.fillRect(rx - 1, ry - 26, 2, 26);
        ctx.fillStyle = PLAYERS[0].color; ctx.beginPath(); ctx.moveTo(rx + 1, ry - 26); ctx.lineTo(rx + 15, ry - 21); ctx.lineTo(rx + 1, ry - 16); ctx.fill();
      }
    }

    // placement ghost under sprites
    if (view.placing) this.drawGhost(ctx, game, view.placing);

    // ground under buildings and cast shadows, for the looks that use them
    if (LOOK.apron) for (const e of list) {
      if (e.kind !== 'building') continue;
      const r = e.size * HW * 1.25, [cr, cg, cb] = LOOK.apron;
      ctx.save(); ctx.translate(e.sx, e.sy); ctx.scale(1, 0.5);
      const g = ctx.createRadialGradient(0, 0, r * 0.45, 0, 0, r);
      g.addColorStop(0, `rgba(${cr},${cg},${cb},0.9)`); g.addColorStop(1, `rgba(${cr},${cg},${cb},0)`);
      ctx.fillStyle = g; ctx.fillRect(-r, -r, r * 2, r * 2); ctx.restore();
    }
    if (LOOK.shadow) {
      ctx.globalAlpha = LOOK.shadow;
      for (const e of list) {
        if (e.kind === 'unit' || e.kind === 'ruin' || (e.kind === 'building' && !e.built)) continue;
        const f = e.kind === 'building' ? this.sprites.building(e.type, e.owner, e.id) : this.sprites.node(e);
        if (f.pixel) continue; // its shadow is part of the sprite
        const base = e.kind === 'building' ? f.sh - e.size * 16 : f.ay; // sprite row that touches the ground
        ctx.save();
        ctx.translate(e.sx, e.sy + (base - f.ay) / 2);
        ctx.transform(1, 0, LOOK.long ? -1.5 : -0.8, LOOK.long ? 0.3 : 0.42, 0, 0);
        ctx.drawImage(this.sprites.shade(f.file), 0, 0, f.sw, base, -f.ax / 2, -base / 2, f.sw / 2, base / 2);
        ctx.restore();
      }
      ctx.globalAlpha = 1;
    }

    // sprites in depth order
    for (const e of list) {
      if (e.kind === 'unit') {
        const f = this.sprites.unitFrame(e.type, e.owner, e.dir, e.anim, e.animT, e.def.speed);
        this.blit(ctx, f, e.sx, e.sy);
        if (e.carry && e.carry.n >= 1) {
          ctx.fillStyle = { food: '#e0902a', wood: '#7a5230', stone: '#a9a59c', iron: '#5d6670' }[e.carry.res];
          ctx.beginPath(); ctx.arc(e.sx + 7, e.sy - 22, 3.5, 0, 7); ctx.fill();
          ctx.strokeStyle = 'rgba(0,0,0,0.5)'; ctx.lineWidth = 0.8; ctx.stroke();
        }
      } else if (e.kind === 'building') this.drawBuilding(ctx, e, view);
      else if (e.kind === 'ruin') this.drawRuin(ctx, e);
      else this.blit(ctx, this.sprites.node(e), e.sx, e.sy);
    }

    for (const r of heaps) this.drawEmbers(ctx, r);
    this.drawBlood(ctx, game, 0, true);

    // projectiles
    ctx.lineCap = 'round';
    for (const p of game.projectiles) {
      if (!game.visibleAt(p.x, p.y)) continue;
      const [sx, sy] = toScreen(p.x, p.y);
      const k2 = Math.min(1, p.t / p.dur + 0.06);
      const bx = p.sx + (p.tx - p.sx) * k2, by = p.sy + (p.ty - p.sy) * k2;
      const [ex, ey] = toScreen(bx, by);
      const y0 = sy - p.z * UP, ang = Math.atan2(ey - sy - (Math.cos(Math.min(1, p.t / p.dur) * Math.PI) * 6), ex - sx);
      ctx.strokeStyle = '#3a2a1a'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(sx - Math.cos(ang) * 9, y0 - Math.sin(ang) * 9); ctx.lineTo(sx, y0); ctx.stroke();
      ctx.strokeStyle = '#d8d4c8'; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(sx - Math.cos(ang) * 2, y0 - Math.sin(ang) * 2); ctx.lineTo(sx, y0); ctx.stroke();
    }

    // effects: dust, sparks
    for (const f of this.effects) {
      f.t += dt;
      const [sx, sy] = toScreen(f.x, f.y), p = f.t / f.life;
      if (p >= 1) continue;
      if (f.type === 'dust') {
        burst(ctx, sx, sy, f.r, p, f.x);
      } else if (f.type === 'spark') {
        ctx.strokeStyle = 'rgba(255,240,200,' + (1 - p) + ')'; ctx.lineWidth = 1.2;
        for (let n = 0; n < 5; n++) {
          const a = n * 1.3 + f.x, r0 = 2 + p * 5, r1 = 4 + p * 10;
          ctx.beginPath(); ctx.moveTo(sx + Math.cos(a) * r0, sy - 18 + Math.sin(a) * r0); ctx.lineTo(sx + Math.cos(a) * r1, sy - 18 + Math.sin(a) * r1); ctx.stroke();
        }
      }
    }
    this.effects = this.effects.filter((f) => f.t < f.life);

    // light and atmosphere of the chosen look
    if (LOOK.light) {
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
      const W = this.canvas.width, H = this.canvas.height;
      const g = ctx.createRadialGradient(W * 0.38, H * 0.3, 0, W * 0.5, H * 0.5, Math.hypot(W, H) * 0.62);
      g.addColorStop(0, LOOK.light[0]); g.addColorStop(1, LOOK.light[1]);
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    }

    // fog of war: one small image stretched over the whole map
    if (this.fogVersion !== game.fogVersion) this.updateFog(game);
    ctx.save();
    ctx.transform(HW, HH, -HW, HH, 0, 0);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(this.fog, 0, 0);
    ctx.restore();

    // health bars over the fog
    for (const e of list) {
      if (e.kind === 'node' || e.kind === 'ruin') continue;
      const sel = view.selected.has(e.id);
      if (!sel && !(e.hp < e.maxHp && e.lastHit && game.time - e.lastHit < 5) && !(e.kind === 'building' && !e.built)) continue;
      const w = e.kind === 'building' ? 26 + e.size * 8 : 22 + e.def.radius * 20;
      const h = e.kind === 'building' ? (e.built && !e.def.walkable ? this.sprites.tallness(e) + 6 : 20 + e.size * 20) : this.sprites.unitTop(e.type);
      const x = e.sx - w / 2, y = e.sy - h, p = Math.max(0, e.hp / e.maxHp);
      ctx.fillStyle = 'rgba(0,0,0,0.65)'; ctx.fillRect(x - 1, y - 1, w + 2, 5);
      ctx.fillStyle = p > 0.6 ? '#5fd04a' : p > 0.3 ? '#e6c229' : '#e0452f';
      ctx.fillRect(x, y, w * p, 3);
    }

    // screen-space overlays
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (view.box) {
      const b = view.box;
      ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1; ctx.fillStyle = 'rgba(255,255,255,0.12)';
      ctx.fillRect(b.x0, b.y0, b.x1 - b.x0, b.y1 - b.y0);
      ctx.strokeRect(b.x0 + 0.5, b.y0 + 0.5, b.x1 - b.x0, b.y1 - b.y0);
    }

    this.miniT -= dt;
    if (this.miniT <= 0) { this.miniT = 0.2; this.drawMinimap(game); }
  }

  // A hard-edged mask, one map pixel larger than the piece: anti-aliased edges would leave faint lines between the pieces.
  diamond(H, m, low) {
    const at = low ? 'maskLow' : 'mask', d = groundDensity(low), w = (H * 2 + m * 2) * d, h = (H + m * 2) * d;
    if (this[at]) return this[at];
    const c = this[at] = document.createElement('canvas'), x = c.getContext('2d');
    c.width = w; c.height = h;
    for (let y = 0; y < h; y++) { const r = Math.round(Math.max(0, (H / 2 + 1) * d - Math.abs(y + 0.5 - h / 2)) * 2); x.fillRect(w / 2 - r, y, r * 2, 1); }
    return c;
  }

  // Two layers of ripples slide along the river at different speeds, under the painted land.
  drawWater(ctx, map, time, left, right, top, bottom) {
    const N = map.size, img = this.sprites.raw['../ground/water.png'];
    if (this.riverMap !== map) { // the river's strip of the map, so that nothing is drawn where there is no water
      let lo = Infinity, hi = -Infinity;
      for (let k = 0; k < N * N; k++) if (map.terrain[k] >= T_WATER) { const s = k % N + Math.floor(k / N); lo = Math.min(lo, s); hi = Math.max(hi, s); }
      this.riverMap = map; this.river = [(lo - 1) * HH, (hi + 3) * HH];
    }
    top = Math.max(top, this.river[0]); bottom = Math.min(bottom, this.river[1]);
    if (top >= bottom) return;
    if (!this.waterFill) this.waterFill = ctx.createPattern(img, 'repeat');
    ctx.save();
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(N * HW, N * HH); ctx.lineTo(0, 2 * N * HH); ctx.lineTo(-N * HW, N * HH); ctx.closePath(); ctx.clip();
    for (const [vx, dy, a] of [[11, 0, 1], [-5, 97, 0.45]]) {
      const d = groundDensity(false), x = Math.round(time * vx * d) % img.width, y = Math.round((dy + Math.sin(time * 0.7 + dy) * 1.5) * d);
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = this.waterFill; ctx.scale(1 / d, 1 / d); ctx.translate(x, y);
      ctx.fillRect(left * d - x - 1, top * d - y - 1, (right - left) * d + 2, (bottom - top) * d + 2); ctx.restore();
    }
    ctx.restore();
  }

  // Bare earth spreads around the player's buildings; only the pieces it touches are painted again.
  wear(game) {
    const mine = game.ents.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead && !e.def.walkable), key = mine.map((e) => e.id).join();
    if (this.wornMap === game.map && this.wornKey === key) return;
    this.wornMap = game.map; this.wornKey = key;
    for (const [i, j] of wearGround(game.map, mine)) if (this.chunks && this.chunkMap === game.map) {
      for (const a of [-1, 1]) for (const b of [-1, 1]) for (const m of [this.chunks, this.lows]) m.delete(((j + b) >> 3) * 64 + ((i + a) >> 3));
    }
  }

  // Land and water are painted once into 8x8-tile pieces and reused every frame.
  drawTerrain(ctx, map, left, right, top, bottom) {
    const C = 8, N = map.size, W = C * TILE_W, H = C * TILE_H;
    if (this.chunkMap !== map) { this.chunks = new Map(); this.lows = new Map(); this.chunkMap = map; }
    this.chunkTick = (this.chunkTick || 0) + 1;
    const fine = this.k >= 0.7, was = ctx.imageSmoothingEnabled, M = 4;
    const paint = (ci, cj, low) => {
      const cx = (ci - cj) * C * HW, cy = (ci + cj) * C * HH, d = groundDensity(low), c = document.createElement('canvas'), x = c.getContext('2d');
      c.width = (W + 2 * M) * d; c.height = (H + 2 * M) * d;
      paintGround(x, map, cx - W / 2 - M, cy - M, W + 2 * M, H + 2 * M, ci, cj, C, this.sprites, low);
      x.globalCompositeOperation = 'destination-in';
      x.drawImage(this.diamond(H, M, low), 0, 0);
      const ch = { c, used: this.chunkTick };
      (low ? this.lows : this.chunks).set(cj * 64 + ci, ch);
      return ch;
    };
    // A coarse copy of the whole map is made bit by bit, so zooming out or jumping never has to wait.
    // Full detail replaces it where the player looks closely, one piece per frame.
    let spare = 1, seenN = 0, ahead = null, coarse = null;
    ctx.imageSmoothingEnabled = this.smooth(groundDensity(!fine));
    for (let cj = 0; cj * C < N; cj++) for (let ci = 0; ci * C < N; ci++) {
      const cx = (ci - cj) * C * HW, cy = (ci + cj) * C * HH, key = cj * 64 + ci;
      let ch = this.chunks.get(key), low = this.lows.get(key);
      if (cx + W / 2 < left || cx - W / 2 > right || cy + H < top || cy > bottom) {
        if (!low) coarse = [ci, cj];
        if (fine && !ch && cx + W > left && cx - W < right && cy + H * 1.5 > top && cy - H / 2 < bottom) ahead = [ci, cj];
        continue;
      }
      seenN++;
      if (fine && !ch && (!low || spare)) { if (low) spare--; ch = paint(ci, cj, false); }
      if (!fine && !low) low = paint(ci, cj, true);
      const use = fine ? ch || low : low;
      use.used = this.chunkTick;
      ctx.drawImage(use.c, cx - W / 2 - M, cy - M, W + 2 * M, H + 2 * M);
    }
    if (spare && this.chunkTick % 3 === 0) { if (ahead && this.chunkTick % 2) paint(...ahead, false); else if (coarse) paint(...coarse, true); }
    while (this.chunks.size > Math.max(30, seenN + 14)) {
      let oldK = null, old = Infinity;
      for (const [kk, v] of this.chunks) if (v.used < old) { old = v.used; oldK = kk; }
      this.chunks.delete(oldK);
    }
    ctx.imageSmoothingEnabled = was;
  }

  // Drops still in the air are drawn over the units, landed ones under them.
  drawBlood(ctx, game, dt, air) {
    for (const b of this.stains) {
      b.t += dt;
      const p = Math.min(1, b.t / 0.35);
      if ((p < 1) !== air || !game.visibleAt(b.x, b.y)) continue;
      const [sx, sy] = toScreen(b.x, b.y);
      ctx.globalAlpha = b.t > 14 ? Math.max(0, 1 - (b.t - 14) / 6) : 1;
      ctx.fillStyle = air ? '#b8160f' : b.t > 6 ? '#5a120c' : '#8c0f0b';
      ctx.fillRect(Math.round(sx + b.dx * p), Math.round(sy + b.dy * p - (1 - p) * 26 - Math.sin(p * Math.PI) * b.up), air ? b.s : b.s * 2, b.s);
    }
    ctx.globalAlpha = 1;
    if (!air) this.stains = this.stains.filter((b) => b.t < 20);
  }

  // Blend pixels when they do not land evenly on the screen; keep them crisp when shown at their own size or much enlarged.
  smooth(dens) { const r = this.k / dens; return r < 2.5 && Math.abs(r - Math.round(r)) > 0.01 || r < 0.99; }

  blit(ctx, f, sx, sy) {
    if (f.pixel) { // f.pixel sprite pixels per map pixel, placed on the screen's own grid
      const x = (Math.round(sx * this.k + this.ox) - this.ox) / this.k, y = (Math.round(sy * this.k + this.oy) - this.oy) / this.k;
      const was = ctx.imageSmoothingEnabled;
      ctx.imageSmoothingEnabled = this.smooth(f.pixel);
      ctx.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, x - f.ax / f.pixel, y - f.ay / f.pixel, f.sw / f.pixel, f.sh / f.pixel);
      ctx.imageSmoothingEnabled = was;
      return;
    }
    if (f.flip) {
      ctx.save();
      ctx.translate(sx, sy); ctx.scale(-1, 1);
      ctx.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, -f.ax / 2, -f.ay / 2, f.sw / 2, f.sh / 2);
      ctx.restore();
    } else ctx.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, sx - f.ax / 2, sy - f.ay / 2, f.sw / 2, f.sh / 2);
  }

  ring(ctx, e, color) {
    ctx.strokeStyle = color; ctx.lineWidth = 1.5;
    if (e.kind === 'unit') {
      const r = e.def.radius * 44;
      ctx.beginPath(); ctx.ellipse(e.sx, e.sy, r, r / 2, 0, 0, 7); ctx.stroke();
    } else {
      const s = (e.size || 1) / 2;
      ctx.beginPath();
      ctx.moveTo(e.sx, e.sy - s * TILE_H); ctx.lineTo(e.sx + s * TILE_W, e.sy);
      ctx.lineTo(e.sx, e.sy + s * TILE_H); ctx.lineTo(e.sx - s * TILE_W, e.sy);
      ctx.closePath(); ctx.stroke();
    }
  }

  drawBuilding(ctx, e, view) {
    const sp = this.sprites;
    if (!e.built) {
      this.blit(ctx, sp.building('foundation' + e.size, e.owner), e.sx, e.sy);
      if (e.progress > 0.08 && !e.def.walkable) {
        const f = sp.building(e.type, e.owner, e.id), cut = Math.round(f.sh * (1 - e.progress));
        const q = f.pixel ? 1 / f.pixel : 0.5;
        ctx.globalAlpha = 0.92;
        ctx.imageSmoothingEnabled = f.pixel ? this.smooth(f.pixel) : !LOOK.pixel;
        ctx.drawImage(f.img, 0, cut, f.sw, f.sh - cut, e.sx - f.ax * q, e.sy - f.ay * q + cut * q, f.sw * q, (f.sh - cut) * q);
        ctx.imageSmoothingEnabled = !LOOK.pixel;
        ctx.globalAlpha = 1;
      }
      return;
    }
    this.blit(ctx, sp.building(e.type, e.owner, e.id), e.sx, e.sy);
    const hurt = e.hp / e.maxHp;
    if (hurt < 0.7 && !e.def.walkable) { // smoke first, then flames that spread and grow
      const t = performance.now() / 1000, high = this.sprites.tallness(e), wide = e.size * 13, n = hurt < 0.2 ? 5 : hurt < 0.35 ? 4 : hurt < 0.5 ? 2 : 1;
      for (let k = 0; k < n; k++) {
        const s = e.id * 7 + k * 3, x = e.sx + Math.sin(s * 2.4) * wide, y = e.sy - high * (0.62 - 0.3 * Math.abs(Math.sin(s * 1.7))) + 4, big = (0.7 + 0.35 * Math.abs(Math.sin(s))) * (1.75 - hurt * 1.1);
        smoke(ctx, x, y - 8, big, t, s, hurt < 0.5 ? 1 : 0.65);
        if (hurt < 0.55) fire(ctx, x, y, big, t, s);
      }
    }
  }

  drawRuin(ctx, r) {
    const f = this.sprites.ruin(r);
    if (!f) return;
    ctx.globalAlpha = r.t > RUIN_FADE ? Math.max(0, 1 - (r.t - RUIN_FADE) / (RUIN_GONE - RUIN_FADE)) : 1;
    this.blit(ctx, f, r.sx, r.sy);
    ctx.globalAlpha = 1;
  }

  // The heap burns out, then only smoulders.
  drawEmbers(ctx, r) {
    const t = performance.now() / 1000, n = 1 + r.size;
    for (let k = 0; k < n; k++) {
      const s = r.look * 5 + k * 3, x = r.sx + Math.sin(s * 2.4) * r.size * 17, y = r.sy + Math.sin(s * 1.3) * r.size * 7 - 3, left = 1 - r.t / (10 + 8 * Math.abs(Math.sin(s)));
      if (r.t < 28) smoke(ctx, x, y - 4, 0.8, t, s, 0.75 * (1 - r.t / 28), r.t < 14 ? 'smoke' : 'ash');
      if (left > 0) fire(ctx, x, y, 0.35 + 0.65 * left, t, s);
    }
  }

  drawGhost(ctx, game, pl) {
    const size = BUILDINGS[pl.type].size;
    const [sx, sy] = toScreen(pl.tx + size / 2, pl.ty + size / 2);
    const s = size / 2;
    ctx.fillStyle = pl.ok ? 'rgba(90,220,90,0.28)' : 'rgba(230,60,50,0.38)';
    ctx.strokeStyle = pl.ok ? '#7dff7d' : '#ff6a5a'; ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(sx, sy - s * TILE_H); ctx.lineTo(sx + s * TILE_W, sy); ctx.lineTo(sx, sy + s * TILE_H); ctx.lineTo(sx - s * TILE_W, sy);
    ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.globalAlpha = 0.65;
    this.blit(ctx, this.sprites.building(pl.type, 0), sx, sy);
    ctx.globalAlpha = 1;
  }

  updateFog(game) {
    this.fogVersion = game.fogVersion;
    const N = MAP_SIZE, p = game.players[0];
    const id = this.fogCtx.createImageData(N, N), d = id.data;
    const a = new Float32Array(N * N);
    for (let n = 0; n < N * N; n++) a[n] = p.visible[n] ? 0 : p.explored[n] ? 105 : 255;
    // soften the edge: average each tile with its neighbours
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      let sum = 0, cnt = 0;
      for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) {
        const ii = i + x, jj = j + y;
        if (ii < 0 || jj < 0 || ii >= N || jj >= N) continue;
        const w = x === 0 && y === 0 ? 4 : x === 0 || y === 0 ? 2 : 1;
        sum += a[jj * N + ii] * w; cnt += w;
      }
      const n = (j * N + i) * 4;
      d[n] = 8; d[n + 1] = 10; d[n + 2] = 8; d[n + 3] = sum / cnt;
    }
    this.fogCtx.putImageData(id, 0, 0);
  }

  // ---------------------------------------------------------------- minimap
  miniScale() { return Math.min(this.mw / (2 * MAP_SIZE), this.mh / MAP_SIZE); }
  drawMinimap(game) {
    const ctx = this.mctx, N = MAP_SIZE, map = game.map, p = game.players[0];
    const bctx = this.miniBase.getContext('2d');
    const id = bctx.createImageData(N, N), d = id.data;
    const col = { [T_GRASS]: [112, 148, 62], [T_DIRT]: [206, 172, 112], [T_WATER]: [38, 118, 178], [T_FORD]: [122, 186, 198] };
    const nodeCol = { tree: [42, 88, 36], berry: [240, 150, 40], stone: [226, 222, 210], iron: [94, 60, 78] };
    for (let n = 0; n < N * N; n++) {
      const t = map.terrain[n];
      let c = col[t], f = t === T_WATER ? 1 : 0.94 + (map.variant[n] % 8) * 0.017; // a little unevenness, as in painted land
      if (!p.explored[n]) { c = [58, 46, 32]; f = (n + Math.floor(n / N)) % 2 ? 1 : 0.92; }
      else {
        const occ = map.occ[n];
        if (occ) { const e = game.byId.get(occ); if (e && e.kind === 'node') c = nodeCol[e.type]; }
        if (!p.visible[n]) f *= 0.68;
      }
      d[n * 4] = c[0] * f; d[n * 4 + 1] = c[1] * f; d[n * 4 + 2] = c[2] * f; d[n * 4 + 3] = 255;
    }
    bctx.putImageData(id, 0, 0);
    const k = this.miniScale(), dpr = this.dpr, cx = this.mw / 2, top = (this.mh - N * k) / 2;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.mini.width, this.mini.height);
    ctx.setTransform(dpr * k, (dpr * k) / 2, -dpr * k, (dpr * k) / 2, dpr * cx, dpr * top);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(this.miniBase, 0, 0);
    const edge = 0.7 / k; // a dark edge parts the marks from the land
    for (const pass of ['building', 'unit']) for (const e of game.ents) {
      if (e.kind !== pass || e.dead || e.owner < 0 || !game.shown(e)) continue;
      const own = PLAYERS[e.owner], r = pass === 'unit' ? Math.max(0.9, 1.1 / k) : 0;
      const [x, y, w] = r ? [e.x - r, e.y - r, 2 * r] : [e.tx, e.ty, e.size];
      ctx.fillStyle = '#160e08'; ctx.fillRect(x - edge, y - edge, w + 2 * edge, w + 2 * edge);
      ctx.fillStyle = r ? own.light : own.color; ctx.fillRect(x, y, w, w);
    }
    // camera outline
    const c0 = this.pick(0, 0), c1 = this.pick(this.vw, 0), c2 = this.pick(this.vw, this.vh), c3 = this.pick(0, this.vh);
    ctx.beginPath(); ctx.moveTo(c0[0], c0[1]); ctx.lineTo(c1[0], c1[1]); ctx.lineTo(c2[0], c2[1]); ctx.lineTo(c3[0], c3[1]); ctx.closePath();
    ctx.strokeStyle = 'rgba(20,12,6,0.7)'; ctx.lineWidth = 2.6 / k; ctx.stroke();
    ctx.strokeStyle = '#fff3cf'; ctx.lineWidth = 1.2 / k; ctx.stroke();
    for (const pg of this.pings) {
      pg.t += 0.2;
      ctx.strokeStyle = pg.color; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(pg.x, pg.y, 2 + ((pg.t * 4) % 6), 0, 7); ctx.stroke();
    }
    this.pings = this.pings.filter((pg) => pg.t < 4);
  }
  // minimap CSS px -> world tile coordinates
  miniPick(px, py) {
    const k = this.miniScale(), u = (px - this.mw / 2) / k, v = (py - (this.mh - MAP_SIZE * k) / 2) / (k / 2);
    return [(v + u) / 2, (v - u) / 2];
  }
}
