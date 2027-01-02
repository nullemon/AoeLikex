// Draws the world: terrain, sprites, fog of war, selection marks and the minimap.
import { papers, covered, free } from './papers.js';
import { TILE_W, TILE_H, PLAYERS, MAP_SIZE, BUILDINGS, UNITS, faceOf, reachOf, resWord } from './data.js';
import { LOOK } from './looks.js';
import { groundWork, wearGround, groundDensity, ROUGH, AWAY, raised, rockOf, FLAT } from './ground.js';
import { freshImage } from './fresh.js';
import { EYES, seen as hue, sign } from './eyes.js';
import { LEAN } from './sheets.js';
import { drawSurface, drawShore } from './water.js';
import { drawTide } from './tide.js';
import { TREES } from './trees.js';
import { flora } from './flora.js';
import { PICS } from './grove.js';
import { LiftGates } from './liftgate.js'; import { engines, doused, tremble, hangs } from './fortworks.js';
import { wakes, sheets, swimmer, goingDown, downFor, hull } from './boatview.js'; import { raise, rails, rail, decks } from './bridgeview.js'; import { lift } from './bridges.js';
import { shoal } from './dockview.js';
import { fire, smoke, burst, cloud, plume, holeFire } from './fx.js';
import { Bits } from './bits.js';
import { charging } from './charge.js';
import { Using } from './using.js';
import { Behind } from './behind.js';
import { Weathering } from './weathering.js';
import { hang } from './cloths.js';
import { Hearth } from './hearth.js';
import { atHall, atGate } from './flags.js';
import { shines, groundLight, rimLight, hidden, shineThrough } from './glow.js';
import { TowerMen } from './towermen.js';
import { courtOf, depthOf, inCourt, sideOf } from './court.js';
import { wallShade, Apart } from './wallshade.js';
import { WALLFALL, masonry } from './marks.js';
import { COLLAPSE, RUIN_FADE, RUIN_GONE, ROT_BONES, BONES_FADE, BONES_GONE, OLD_FADE, OLD_GONE, kindOf, royalTent } from './sprites.js';
import { T_GRASS, T_DIRT, T_WATER, T_FORD } from './map.js'; import { TallGrass } from './tallgrass.js';
import { wardsOf } from './orders.js';

const CATCH = [0.58, 0.49, 0.38, 0.29, 0.19]; // the part of its health at which each fire on a building catches
const HW = TILE_W / 2, HH = TILE_H / 2;

export function toScreen(x, y) { return [(x - y) * HW, (x + y) * HH]; }
export function toWorld(sx, sy) { return [(sy / HH + sx / HW) / 2, (sy / HH - sx / HW) / 2]; }

// The pictures kept ready (put()) are finished bitmaps: a canvas as the source of a picture costs the browser more each time it is shown. ?ready=canvas in the address: as before, for comparing.
const BITMAPS = typeof OffscreenCanvas !== 'undefined' && typeof OffscreenCanvas.prototype.transferToImageBitmap === 'function' && !(typeof location !== 'undefined' && /[?&]ready=canvas\b/.test(location.search));
const OLD = typeof location !== 'undefined' && /[?&]draw=old\b/.test(location.search); // ?draw=old in the address, for comparing: no pictures kept ready (put()), no single picture while the zoom moves (rigid())
let card; // is this a strong graphics card? Asked once, of a small drawing surface that is given back at once
const strong = () => { if (card === undefined) { card = false; try { const c = document.createElement('canvas'), gl = c.getContext('webgl'), x = gl && gl.getExtension('WEBGL_debug_renderer_info'), name = gl ? String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)) : ''; card = /nvidia|geforce|quadro|radeon (rx|pro)|apple m\d/i.test(name); gl?.getExtension('WEBGL_lose_context')?.loseContext(); } catch { /* then it counts as a weak one */ } } return card; };
const KEEP = typeof location !== 'undefined' && /[?&]draw=kept\b/.test(location.search); // ?draw=kept: pictures kept ready from the first moment, for comparing; without it only where the graphics are slow (judge())
export const ZOOM_MIN = 0.4, ZOOM_MAX = 3;
const WIDEST = 24; // tiles from the left to the right edge of the window at the farthest zoom, a quarter of a small land, about as in the great games of this kind (the owner, 27 December: 41 were too many)

const COARSE = 230; // a phone keeps no more coarse pieces of the ground than this (126 MB): a wide land has nearly 400

import { slits } from './vidya.js';
import { keeps, clear } from './yardlife.js';
const LAMP = { x: 1.42, y: 2.55, z: 36 }; // the braziers at the gate of a royal tent court: tiles from its middle, and map pixels up (tools/blender/tents.py)

const RUNS = 1.25; // tiles a second: whoever is faster runs, whoever is slower walks (stride)
export class Renderer {
  constructor(canvas, minimap, sprites) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d', { alpha: false });
    this.mini = minimap;
    this.mctx = minimap.getContext('2d');
    this.sprites = sprites;
    this.N = MAP_SIZE; // tiles along one side of the land being drawn
    this.cam = { x: 0, y: 0, zoom: 1 };
    this.grip = 1; // how firmly the world sits on whole screen pixels: 1 at rest and while gliding, 0 while the zoom changes (origin())
    this.vw = 1; this.vh = 1; this.dpr = 1;
    this.fog = document.createElement('canvas');
    this.fog.width = this.fog.height = MAP_SIZE + 4; // two tiles of black all round, so that no light line is left at the edge of the land
    this.fogCtx = this.fog.getContext('2d');
    this.fogVersion = -1;
    this.miniBase = document.createElement('canvas');
    this.miniBase.width = this.miniBase.height = MAP_SIZE;
    this.miniT = 0;
    this.effects = [];
    this.using = new Using(this, sprites); // trees felled, rock broken, fields reaped
    this.weathering = new Weathering(this, sprites); // moss and algae on what has stood a while
    this.hearth = new Hearth(this, sprites); // lantern light indoors while it rains
    this.burning = new Map(); // where the fires of a hurt building are, for its ruin
    this.behind = new Behind(this); // the outline of chosen people behind trees and houses
    this.men = new TowerMen(sprites); // the archers on the archer towers
    this.lifts = new LiftGates(this); // the gates that are drawn up
    this.tall = new TallGrass(this); // tall grass that parts and is trodden down
    this.apart = new Apart(); this.bits = new Bits(this, sprites); // arrows, chips, blood, rings, flags and other small things
    this.pings = [];
    this.resize();
  }

  // The land of another match can have another size.
  fit(game) {
    if (this.land !== game.map) { this.far = false; this.pings.length = this.effects.length = 0; this.burning.clear(); this.fogVersion = -1; } this.land = game.map; // called for every frame, but only another land wipes away marks, dust and fires of the match before
    if (this.N === game.map.size) return;
    this.N = game.map.size;
    this.fog.width = this.fog.height = this.N + 4;
    this.miniBase.width = this.miniBase.height = this.N;
    this.fogVersion = -1; this.told = null; this.miniT = 0; this.miniData = null;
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
    if (this.land) { const least = this.zoomMin(); if (this.cam.zoom < least) { this.cam.zoom = least; this.zoomTo = null; } } // a window that grew in a battle: the view comes as near as the farthest zoom allows
  }

  // Centre the visible part of the map (between the lintel and the panel) on a tile.
  centerOn(x, y) {
    [this.cam.x, this.cam.y] = toScreen(x, y);
    this.cam.y += ((this.padBottom || 0) - (this.padTop || 0)) / 2 / this.cam.zoom;
  }
  // The view stops at the edge of the land, which lies upright on the screen; nothing beyond it is ever shown.
  clampCam() {
    if (!this.land) return;
    const { W, H, size } = this.land, z = this.cam.zoom, x = W * HW - this.vw / 2 / z, up = (this.vh / 2 - (this.padTop || 0)) / z, down = (this.vh / 2 - (this.padBottom || 0)) / z;
    const lo = (size - H) * HH + up, hi = (size + H) * HH - down;
    this.cam.x = x > 0 ? Math.max(-x, Math.min(x, this.cam.x)) : 0;
    this.cam.y = hi > lo ? Math.max(lo, Math.min(hi, this.cam.y)) : (lo + hi) / 2;
  }
  // Farthest zoom: the land always fills the window.
  zoomMin() {
    if (!this.land) return ZOOM_MIN;
    return Math.max(ZOOM_MIN, this.vw / (2 * this.land.W * HW), this.far ? 0 : this.vw / (WIDEST * TILE_W), // never more of the land at once (far: whoever builds a map may see more)
      (this.vh - (this.padTop || 0) - (this.padBottom || 0)) / (2 * this.land.H * HH));
  }
  // canvas (CSS px) -> world tile coordinates
  pick(px, py) {
    const z = this.cam.zoom, [ox, oy] = this.origin();
    return toWorld((px - ox) / z, (py - oy) / z);
  }
  project(x, y) {
    const [sx, sy] = toScreen(x, y), z = this.cam.zoom, [ox, oy] = this.origin();
    return [sx * z + ox, sy * z + oy];
  }
  // ONE PLACE FOR THE WHOLE WORLD. Where the map pixel (0, 0) lies on the canvas, in CSS pixels. At rest and while the view glides it is a whole pixel of the screen:
  // the ground, every house, wall, tree and man are then moved by the same whole step, and nothing shifts against its neighbour. While the zoom changes (grip < 1)
  // nothing is set on whole pixels, neither the world nor a single picture in it (see blit): the picture grows and shrinks as one piece.
  origin() {
    const z = this.cam.zoom, d = this.dpr;
    return [this.held(d * (this.vw / 2 - this.cam.x * z)) / d, this.held(d * (this.vh / 2 - this.cam.y * z)) / d];
  }
  held(v) { const g = this.grip; return g >= 1 ? Math.round(v) : g <= 0 ? v : v + (Math.round(v) - v) * g; }
  // A place in map pixels, set on the screen's grid as firmly as the moment allows. o: this.ox or this.oy
  onGrid(v, o) { return (this.held(v * this.k + o) - o) / this.k; }
  zoomAt(px, py, factor) {
    const z0 = this.cam.zoom, wx = (px - this.vw / 2) / z0 + this.cam.x, wy = (py - this.vh / 2) / z0 + this.cam.y; // the map pixel under the pointer stays under it
    const z = this.cam.zoom = Math.max(this.zoomMin(), Math.min(ZOOM_MAX, z0 * factor));
    this.cam.x = wx - (px - this.vw / 2) / z;
    this.cam.y = wy - (py - this.vh / 2) / z;
  }
  // The wheel: the zoom glides to where the wheel has been turned to, in real time, and the place under the pointer stays where it is.
  zoomBy(px, py, factor) {
    const from = this.zoomTo || this.cam.zoom;
    this.zoomTo = Math.max(this.zoomMin(), Math.min(ZOOM_MAX, from * factor)); this.zoomAround = [px, py];
    if (Math.abs(this.zoomTo / this.cam.zoom - 1) < 1e-4) this.zoomTo = null;
  }

  homeZoom() { return Math.max(0.7, Math.min(1.15, this.vw / 1100), this.vw / (23 * TILE_W)); } // 20 to 23 tiles across
  // The first look at a battle: so far out that the army and the nearest goal are seen together. If the goal is too far for that, the army is seen, and the view leans towards the goal.
  opening(g, king, zoom) {
    const own = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && (!king || Math.hypot(e.x - king.x, e.y - king.y) < 14)); if (!own.length) return;
    const at = king || own[0], far = (p) => Math.hypot(p.x - at.x, p.y - at.y); let goals = []; try { goals = g.mission.rings ? g.mission.rings(g).filter((q) => Number.isFinite(q.x) && far(q) > 2) : []; } catch (e) { /* its places are not known before the first moment */ }
    if (!goals.length) goals = g.ents.filter((e) => e.owner === 1 && !e.dead && e.kind === 'building'); if (!goals.length) goals = g.ents.filter((e) => e.owner === 1 && !e.dead && e.kind === 'unit' && g.shown(e)); const near = goals.sort((a, b) => far(a) - far(b))[0], seen = (p) => g.players[0].explored[Math.floor(p.y) * g.map.size + Math.floor(p.x)], goal = near && seen(near) ? near : null; // a goal in unknown land would only draw the picture into the dark
    if (near && !goal) own.push(...g.ents.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead && !e.fled && far(e) < 24)); // then the town is seen with the army
    const box = (list) => { const p = list.map((e) => toScreen(e.x, e.y)); return [Math.min(...p.map((q) => q[0])) - 70, Math.min(...p.map((q) => q[1])) - 70, Math.max(...p.map((q) => q[0])) + 70, Math.max(...p.map((q) => q[1])) + 50]; };
    const A = box(own), B = goal ? box([...own, goal]) : A, high = this.vh - (this.padTop || 0) - (this.padBottom || 0), home = this.homeZoom();
    if (zoom) this.cam.zoom = Math.max(this.zoomMin(), home * 0.62, Math.min(home * 0.86, this.vw / (B[2] - B[0]), high / (B[3] - B[1])));
    const z = this.cam.zoom, hw = this.vw / 2 / z, hh = high / 2 / z, keep = (lo, hi, half, want) => (hi - lo > half * 2 ? (lo + hi) / 2 : Math.max(hi - half, Math.min(lo + half, want)));
    this.cam.x = keep(A[0], A[2], hw, (B[0] + B[2]) / 2); this.cam.y = keep(A[1], A[3], hh, (B[1] + B[3]) / 2) + ((this.padBottom || 0) - (this.padTop || 0)) / 2 / z;
  }
  // Glide to a closer or wider view, keeping the middle of the visible map in place. steps: +1 closer, -1 wider, 0 back to normal.
  zoomStep(steps) {
    const from = this.zoomTo || this.cam.zoom, to = steps ? from * 1.35 ** steps : this.homeZoom();
    this.zoomTo = Math.max(this.zoomMin(), Math.min(ZOOM_MAX, to)); this.zoomAround = null;
  }
  // Show the player some places, one after another, and come back. Any touch, key or movement of the view ends it at once. places: [{ x, y }] in tiles
  tour(places, stay) { // stay: the view does not go back to where it was
    places = (places || []).filter((p) => Number.isFinite(p.x) && Number.isFinite(p.y)); if (!places.length) return; // a place that is none would leave the picture black and break every sound after it
    const home = { x: this.cam.x, y: this.cam.y }, stops = places.map((p) => { const [x, y] = toScreen(p.x, p.y); return { x, y: y + ((this.padBottom || 0) - (this.padTop || 0)) / 2 / this.cam.zoom, at: p }; });
    this.way = { stops: stay ? stops : [...stops, home], n: 0, t: 0, from: home, x: this.cam.x, y: this.cam.y, ping: true };
    const stop = () => { this.way = null; for (const k of ['pointerdown', 'keydown', 'wheel']) removeEventListener(k, stop, true); }; for (const k of ['pointerdown', 'keydown', 'wheel']) addEventListener(k, stop, true);
  }
  // A battle that opens on the village, while the army stands outside the picture: first the army for two seconds, then over to the village, where the view would have begun. Gives the army's place, or null when it is seen from the village anyway.
  armyAway(g) {
    const men = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && !e.housed && !e.keeps && !e.def.unarmed && e.type !== 'villager' && !e.def.fishes && !e.def.caravan); if (men.length < 3) return null;
    let best = null, most = 0; for (const m of men) { const n = men.filter((e) => Math.hypot(e.x - m.x, e.y - m.y) < 8).length + (m.def.hero ? 0.5 : 0); if (n > most) { most = n; best = m; } }
    const near = men.filter((e) => Math.hypot(e.x - best.x, e.y - best.y) < 8), seen = near.filter((e) => { const [x, y] = this.project(e.x, e.y); return x > 30 && x < this.vw - 30 && y > (this.padTop || 0) + 30 && y < this.vh - (this.padBottom || 0) - 20; }).length;
    return seen * 3 > near.length ? null : { x: near.reduce((s, e) => s + e.x, 0) / near.length, y: near.reduce((s, e) => s + e.y, 0) / near.length };
  }
  // The view stands over the army already (js/main.js). A key, a click, a finger or the wheel ends it at once: then the village is there. A press on the land does nothing more than that, for the land under it is another one now.
  fromArmy(at, home) {
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, w = this.way = { stops: [{ x: this.cam.x, y: this.cam.y, at }, home], n: 0, t: 1.1, from: { x: this.cam.x, y: this.cam.y }, x: this.cam.x, y: this.cam.y, ping: true, stay: 2, leap: calm }, kinds = ['pointerdown', 'keydown', 'wheel'];
    const stop = (e) => {
      for (const k of kinds) removeEventListener(k, stop, true); if (this.way !== w) return; this.way = null; this.cam.x = home.x; this.cam.y = home.y; this.clampCam();
      if (e.type === 'pointerdown' ? e.target === this.canvas : ['Escape', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); e.stopImmediatePropagation(); }
    };
    for (const k of kinds) addEventListener(k, stop, true);
  }
  travel(dt) {
    const w = this.way, GO = 1.1, STAY = (w && w.stay) || 1; if (!w) return;
    if (Math.abs(this.cam.x - w.x) + Math.abs(this.cam.y - w.y) > 1) { this.way = null; return; } // the player moves the view himself
    w.t += Math.min(dt, 0.1); const s = w.stops[w.n], k = w.leap ? 1 : Math.min(1, w.t / GO), e = k * k * (3 - 2 * k);
    this.cam.x = w.from.x + (s.x - w.from.x) * e; this.cam.y = w.from.y + (s.y - w.from.y) * e; this.clampCam(); w.x = this.cam.x; w.y = this.cam.y;
    if (s.at && k === 1 && w.ping) { w.ping = false; this.ping(s.at.x, s.at.y, '#ffd23c'); }
    if (w.t > GO + (s.at ? STAY : 0)) { w.n++; w.t = 0; w.ping = true; w.from = { x: this.cam.x, y: this.cam.y }; if (w.n >= w.stops.length) this.way = null; }
  }
  glideZoom(dt) {
    if (!this.zoomTo) return;
    const f = this.zoomTo / this.cam.zoom, near = Math.abs(f - 1) < 0.004, [px, py] = this.zoomAround || [this.vw / 2, (this.vh - (this.padBottom || 0) + (this.padTop || 0)) / 2];
    this.zoomAt(px, py, near ? f : f ** (1 - Math.exp(-dt * 13))); // by the clock, not by the frame: a slow frame goes as far as two quick ones
    if (near) this.zoomTo = null;
  }

  // ONE RIGID PICTURE WHILE THE ZOOM MOVES. Drawn piece by piece at a new size in every frame, each wall, house and tree is made smaller in its own way each time:
  // the fine lines of bricks and roofs shimmer through the whole zoom. So while the zoom moves, the map with all that is on it is drawn exactly as at rest, crisp and
  // on whole pixels, at the zoom at which the movement began (z), on a sheet of its own; and the sheet is set on the screen as a whole, larger or smaller. Nothing in it
  // can move against anything else. The men and animals are drawn on it anew in every frame, at their true places. What lies over the map (rain, fog, bars over the men,
  // the frame of a choice) is drawn after it as ever. When the zoom rests, the map is drawn crisp at the new size, and the last picture of the sheet fades over it.
  // Zooming far out, the sheet would have to be very large: past `far` it begins anew at the size reached (which shows once, as a change of sharpness).
  rigid(z, turning, dt) {
    let r = this.rig;
    const sky = this.weather; this.rains = !!sky && (sky.rain > 0 || !!(sky.drops && sky.drops.length)); if (this.rains) return (this.rig = null); // the rain is final: while it falls, every frame is drawn as it always was
    if (LEAN || OLD || this.loose) return (this.rig = null); // small devices keep the short way (their memory is too small for a second picture); loose: for comparing (tools/tests/solid.cjs)
    if (!turning) { if (!r) return null; r.on = false; r.fade += dt > 0 ? dt / 0.1 : 1; if (r.fade >= 1 || !r.k) { this.rig = null; return null; } return r; }
    if (this.zoomWas === undefined) return null;
    const far = this.weak ? 0.66 : 0.5, begun = !r || !r.on; let anew = begun;
    if (begun) { const c = (this.rigC ||= document.createElement('canvas')); r = this.rig = { c, g: c.getContext('2d', { alpha: false }), z: this.zoomWas, ground: this.rigG || null, k: 0 }; }
    if (z / r.z < far || z / r.z > 2) { r.z = z; anew = true; } // (the sheet is as small again as it can be: a large one would show a wide piece of the land at once, whose ground is not painted yet)
    // The sheet takes the size it will need at the end of this movement, and grows in few large steps: every new size is a new sheet and two for its ground, which halted the picture for up to a second.
    const need = 1 / Math.min(1, Math.max(far, Math.min(z, this.zoomTo || z) / r.z)), by = 1 / [1, 1.25, 1.52, 2].find((q) => q >= need - 1e-6 || q === 2), W = Math.ceil((this.canvas.width / by + 6) / 128) * 128, H = Math.ceil((this.canvas.height / by + 6) / 128) * 128;
    if (anew ? r.c.width !== W || r.c.height !== H : r.c.width < W || r.c.height < H) { r.c.width = anew ? W : Math.max(W, r.c.width); r.c.height = anew ? H : Math.max(H, r.c.height); }
    r.on = true; r.fade = 0; return r;
  }

  // HOW A FIGURE WALKS, for the eye only. Its step follows the way it has really covered on the screen (d, in tiles), so that feet neither slide when he is held up
  // nor run on the spot; whoever is kept from walking for a moment stands (moved: when he last got on). It turns through the directions one after the other, and a
  // direction that changes by one step and back again within a tenth of a second (round a corner, pushed in a crowd) is not shown at all. By the clock of the game:
  // nothing of it moves while the game is paused.
  gaits = new WeakMap();
  gait(game, e) {
    const now = game.time, x = e.sx, y = e.sy; let q = this.gaits.get(e);
    if (!q || now < q.at || now - q.at > 1) this.gaits.set(e, (q = { x, y, d: 0, dir: e.dir, want: e.dir, since: now, turned: now, moved: now }));
    const l = Math.hypot((x - q.x) / TILE_W, (y - q.y) / TILE_H) * 1.4142, past = now - q.at; if (l < 1.2) { q.d += l; this.stride(e, q, l, past); } q.x = x; q.y = y; q.at = now; // on the screen a tile is TILE_W wide and TILE_H high
    if (Math.hypot(e.x - e.px, e.y - e.py) * 30 > game.speedOf(e) * 0.2) q.moved = now;
    if (e.dir !== q.dir) {
      if (e.anim === 'attack' || e.swing) q.dir = q.want = e.dir; // a blow goes where it is aimed
      else {
        if (e.dir !== q.want) { q.want = e.dir; q.since = now; }
        const turn = ((e.dir - q.dir + 12) % 8) - 4;
        if (Math.abs(turn) === 1) { if (now - q.since >= 0.1) q.dir = e.dir; } else if (now - q.turned >= 0.04) { q.dir = (q.dir + (turn < 0 ? -1 : 1) + 8) % 8; q.turned = now; }
      }
    } else q.want = e.dir;
    return q;
  }

  // A man on foot with a true walk and a true run (`march` and `run` in his sheet, tools/blender/gaits.py) goes by his real speed: from about 60 in a hundred of a soldier's full speed he runs. Both rounds begin as the
  // left foot comes down, and he changes from one to the other only as a foot comes down: so no leg jumps; with wheels (once: 1) only as the round begins, where the spokes lie alike in both. at: how far through the round, 0 to 1.
  stride(e, q, l, past) {
    const m = this.sprites.man.units[faceOf(e)], pace = m && m.anims.march && m.pace, S = this.sprites.steps; if (!pace) { S.delete(e); return; }
    const runs = m.anims.run ? pace.at || RUNS : Infinity; // an elephant only walks; a horse trots, and gallops from pace.at on
    const walks = m.anims.amble ? pace.slow : 0; // and some horses have a true walk as well, below pace.slow (`amble`: tools/blender/gaits_mounted.py)
    let s = S.get(e); const v = Math.hypot(e.x - e.px, e.y - e.py) * 30; if (!s) S.set(e, (s = { at: (e.id * 0.618) % 1, run: v > runs, slow: v < walks, v, still: true }));
    s.v += (v - s.v) * Math.min(1, past / 0.15); const load = m.anims.haulrun && !m.anims.haulmarch && e.carry && e.carry.n >= 1, run = load || s.v > (s.run ? runs - 0.12 : runs + 0.12); if (e.anim !== 'walk') { s.still = true; return; } // with a load on the head there is only the light trot
    if (s.still) { s.run = load || v > runs; s.slow = v < walks; s.v = v; s.still = false; }
    const part = pace.once || 2, was = Math.floor(s.at * part), g = s.run ? 'run' : s.slow ? 'amble' : 'march'; s.at += pace.rush && charging(e) ? l * pace.rush / 8 : l * pace[g] / m.anims[g][1]; if (Math.floor(s.at * part) !== was) { s.run = run; s.slow = s.v < walks + (s.slow ? 0.1 : -0.1); } s.at %= 1;
  }

  harm = new WeakMap(); // damaged buildings: how each looked when last drawn
  sites = new WeakMap(); // buildings on their way up or being mended: what was last drawn
  addEffect(e) { this.effects.push({ ...e, t: 0 }); }
  // A mark on the small map. stay: seconds; one that stays longer than the usual four blinks, larger, so that the place a message speaks of is found (js/ui.js toast).
  ping(x, y, color, stay = 4) { const old = stay > 4 && this.pings.find((q) => q.stay > 4 && Math.hypot(q.x - x, q.y - y) < 2); if (old) { old.t = 0; old.color = color; return; } this.pings.push({ x, y, color, t: 0, stay }); }

  // The royal umbrella over whoever carries it now (js/missions/pratap.js), swaying a little as he rides.
  umbrella(ctx, e, t) {
    const m = this.sprites.man.decor.umbrella, img = m && this.sprites.raw[m.file], y = e.sy - this.sprites.unitTop(e.type);
    if (!img) return;
    this.blit(ctx, { img: this.sprites.tint(m.file, e.owner, m.pixel), pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay }, e.sx + (e.anim === 'walk' ? Math.round(Math.sin(t * 7 + e.id)) : 0), y + 12);
  }
  // Torches, hearths and beacons in a dark battle: each lights a round of ground, a little unsteadily. all: [{ x, y, r }] in tiles
  lights(ctx, all, dark, t) {
    ctx.save(); ctx.globalCompositeOperation = 'overlay';
    all.forEach((l, n) => {
      const [x, y] = toScreen(l.x, l.y), r = 1.35 * l.r * HW * (1 + 0.04 * Math.sin(t * 9 + n * 2.3) + 0.03 * Math.sin(t * 17 + n));
      ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.6);
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, `rgba(255,190,90,${0.7 * dark})`); g.addColorStop(0.5, `rgba(255,160,70,${0.3 * dark})`); g.addColorStop(1, 'rgba(255,140,60,0)');
      ctx.fillStyle = g; ctx.fillRect(-r, -r, 2 * r, 2 * r); ctx.restore();
    });
    ctx.restore();
  }
  // Are pictures kept ready at the size of the screen (put())? On weak graphics they double the pictures a second, on strong ones they cost some (measured on both cards of one laptop,
  // 27 December 2026). So it is tried out: where the game goes slower than 36 pictures a second while the view does not zoom, they are kept, and if that helps nothing, no longer.
  // Most laptops draw with weak graphics, and there the kept pictures bring 17 up to 55 a second; a strong card loses a little by them and stays far above 60. So they are kept from
  // the first moment, unless the card says that it is a strong one; then it is tried out as described, and a trial that said no is made again half a minute later (the view may have moved meanwhile).
  judge(dt, zooming) {
    if (LEAN || OLD) return; if (KEEP || this.weak || !strong()) { this.ready = this.judged = true; return; } if (!(dt > 0) || dt > 0.5) return;
    if (this.judged) { if (this.ready || (this.again = (this.again || 0) + dt) < 30) return; this.again = 0; this.judged = false; this.trial = null; }
    const q = (this.trial ||= { n: 0, t: 0, was: 0, wait: 0.6 }); if (zooming) { q.n = q.t = 0; return; } if (q.wait > 0) { q.wait -= dt; return; }
    q.n++; q.t += dt; if (q.t < 0.8) return; const mean = q.t / q.n; q.n = q.t = 0;
    // One stutter (another program, two hundred men at once) says nothing: it has to be slow three times running, and it has to be slow again when the kept pictures are taken away.
    if (!q.with) { q.slow = mean > 0.028 ? (q.slow || 0) + 1 : 0; if (q.slow < 3) return; q.was = mean; q.with = 1; this.ready = true; q.wait = 1; }
    else if (q.with === 1) { this.ready = false; q.wait = 0.5; if (mean < q.was * 0.9) { q.kept = mean; q.with = 2; } else { this.judged = true; this.small = this.smallK = null; } }
    else if (mean > 0.028) { this.judged = true; this.ready = q.kept < mean * 0.9; if (!this.ready) this.small = this.smallK = null; }
    else { q.with = q.slow = 0; q.wait = 3; this.small = this.smallK = null; } // it is quick without them after all
  }
  draw(game, view, alpha, dt) {
    if (this.lent) { const q = this.lent; this.ctx = q.ctx; this.canvas = q.canvas; this.vw = q.vw; this.vh = q.vh; this.cam.zoom = q.z; this.sheet = q.sheet; this.rig = this.lent = null; } // an error in the middle of the last frame: never go on drawing on the sheet instead of the screen
    let ctx = this.ctx; const dpr = this.dpr, map = game.map;
    this.game = game; this.fit(game);
    this.town.begin(game); this.sprites.ages = game.players.map((p) => p.age); this.sprites.attend(game); this.sprites.trees = flora(map).tree; this.sprites.across = map.size; this.sprites.crag = map.land && map.land.crag;
    this.glideZoom(dt); this.travel(dt); this.sprites.spent = 0;
    this.clampCam();
    let z = this.cam.zoom; // after the glide: the zoom and the place of the view belong to the same moment
    // While the zoom changes, nothing holds on to whole screen pixels; a moment after it has come to rest everything does again (without a jerk: over a tenth of a second).
    const turning = z !== this.zoomWas || !!this.zoomTo, rig = this.rigid(z, turning, dt), real = rig && rig.on ? { ctx, canvas: this.canvas, vw: this.vw, vh: this.vh, z, sheet: this.sheet } : null;
    this.grip = turning ? 0 : rig || this.grip >= 1 || !(dt > 0) ? 1 : Math.min(1, (this.grip ?? 1) + dt / 0.1); this.zoomWas = z; // (after a zoom without the sheet, the whole pixels are taken up again over a tenth of a second)
    if (real) { this.lent = real; this.ctx = ctx = rig.g; this.canvas = rig.c; this.vw = rig.c.width / dpr; this.vh = rig.c.height / dpr; this.cam.zoom = z = rig.z; this.grip = 1; this.sheet = rig.ground; } // see rigid(): the map is drawn as it stood when the zoom began
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = 'rgb(8,10,8)';
    ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    const [jx, jy] = tremble(); let ox = this.held(dpr * (this.vw / 2 - this.cam.x * z)) + Math.round(jx * dpr), oy = this.held(dpr * (this.vh / 2 - this.cam.y * z)) + Math.round(jy * dpr), k = dpr * z;
    ctx.setTransform(k, 0, 0, k, ox, oy);
    this.k = k; this.ox = ox; this.oy = oy;
    ctx.imageSmoothingQuality = 'medium'; this.lessen = 0; // milliseconds spent in this frame on pictures kept ready: put(), lesser()
    this.judge(dt, turning || this.grip < 1);
    if (!this.weak && !LEAN && !OLD) { this.slowly = turning && dt > 0.035 ? (this.slowly || 0) + 1 : 0; if (this.slowly > 15) this.weak = true; } // weak graphics, found out while zooming; for the rest of the visit
    ctx.imageSmoothingEnabled = !LOOK.pixel;

    // visible part of the map
    const seenW = real ? real.vw / real.z + 4 : this.vw / z, seenH = real ? real.vh / real.z + 4 : this.vh / z; // on the larger sheet of a zoom only what the screen will show of it
    let left = this.cam.x - seenW / 2, right = this.cam.x + seenW / 2;
    let top = this.cam.y - seenH / 2, bottom = this.cam.y + seenH / 2;
    drawSurface(ctx, this.sprites.raw['../ground/water.png'], map, game.time, left, right, top, bottom);
    this.wear(game);
    this.drawTerrain(ctx, map, left, right, top, bottom, dt);
    drawShore(ctx, this.sprites.raw['../ground/rapids.png'], map, game.time, k, ox, oy, this.shores);
    drawTide(ctx, this.sprites.raw['../ground/water.png'], game, k, ox, oy);
    const weather = this.weather; if (weather) weather.under(ctx, game, left, right, top, bottom); // cloud shadows, wet earth, puddles, splashes

    this.weathering.update(game);

    // collect what is on screen
    const list = [], ground = [];
    const mx = 140, my = 200;
    for (const e of game.ents) {
      if (e.dead || e.housed) continue;
      let x = e.x, y = e.y;
      if (e.kind === 'unit' || e.kind === 'beast') { x = e.px + (e.x - e.px) * alpha; y = e.py + (e.y - e.py) * alpha; }
      const sx = (x - y) * HW, sy = (x + y) * HH;
      if (sx < left - mx || sx > right + mx || sy < top - 60 || sy > bottom + my) continue;
      if (!game.shown(e)) continue;
      e.sx = sx; e.sy = e.z = sy; // z: the order things are drawn in
      if (e.kind === 'node' && game.map.steep) e.sy -= raised(game.map, e); // trees on a hill stand as high as the hill is painted
      const o = e.kind === 'unit' && this.life && this.life.aside(e, x, y, dt); if (o) { e.sx += (o.x - o.y) * HW; e.sy = e.z = sy + (o.x + o.y) * HH; } // round a well, a cart, a cow
      if (e.plan) e.z = depthOf(e); else if (e.kind === 'unit') e.yard = courtOf(game, x, y); // the Royal Hall with its court: js/court.js
      if (e.kind === 'building' && e.def.walkable) ground.push(e); else list.push(e);
      if (e.type === 'town' && e.kind === 'building' && e.built) list.push({ kind: 'mast', e, sx, z: Math.max(e.z + 0.01, e.sy + (e.plan ? TILE_W / 2 + 2 : 2)) }); // the flag stands before whoever is behind its foot
      if (e.kind === 'building' && e.def.door && e.built) { // a gate is long: it is drawn in strips, one for each tile
        const open = this.gateOpen(game, e);
        for (let n = 0; n < Math.max(e.w, e.h); n++) list.push({ kind: 'strip', e, n, open, sx, z: (e.tx + e.ty + n + 1) * HH });
      } else if (e.kind === 'unit' && map.inside(Math.floor(x), Math.floor(y)) && map.side[map.idx(Math.floor(x), Math.floor(y))] > 8) { // in the gateway: behind the front of the gate
        const g = game.byId.get(map.occ[map.idx(Math.floor(x), Math.floor(y))]);
        if (g) e.z = (g.tx + g.ty + 1) * HH - 0.5;
      }
    }
    const heaps = [];
    for (const r of game.ruins) {
      const [sx, sy] = toScreen(r.x, r.y);
      if (r.t >= RUIN_GONE || sx < left - mx * 2 || sx > right + mx * 2 || sy < top - 120 || sy > bottom + my * 1.5 || !(r.seen ||= game.visibleAt(r.x, r.y))) continue; // once seen it stays, until it is overgrown
      r.sx = sx; r.sy = r.z = sy; if (masonry(r) && r.t >= WALLFALL) r.z = sy - HH + 1; // a heap of stone lies before the wall it leans on, and behind whoever climbs over it
      (r.t < COLLAPSE || masonry(r) ? list : heaps).push(r); if (masonry(r) && this.feats.spills(r)) list.push({ kind: 'ruin', heap: r, x: r.x, y: r.y, sx, sy, z: sy + HH + 0.5 });
    }
    for (const b of list) if (b.plan && b.kind === 'building') for (const e of list) if (e.kind === 'unit' || e.kind === 'beast') { const at = sideOf(b, (e.z / HH + e.sx / HW) / 2, (e.z / HH - e.sx / HW) / 2); if (at === 'wing' && e.kind === 'unit') e.yard = b; else if (at === 'behind' && e.z >= b.z) e.z = b.z - 0.01; } // nobody is drawn over the roof of a wing behind which he stands
    list.sort((a, b) => a.z - b.z); raise(map, list); // js/bridgeview.js
    this.tall.begin(game, list, left, right, top, bottom, dt);

    // ground layer: farms, corpses, selection rings, markers
    for (const e of ground) this.drawBuilding(ctx, e, view);
    for (const r of heaps) this.drawRuin(ctx, r);
    this.bits.update(game, list, alpha, dt, view); this.feats.update(game, list, alpha); this.more.update(game, list); this.town.update();
    wallShade(ctx, list, (e) => this.wallLook(game, e), (e) => e.style || this.town.old(e) || this.sprites.ages[e.owner] || 1);
    this.apart.ground(this, ctx, list);
    this.town.ground(ctx, game, list); this.bits.ground(ctx, game); this.feats.ground(ctx, game); this.more.ground(ctx, game);
    this.using.leavings(ctx, game, left - mx, right + mx, top - 60, bottom + my); this.tall.shadows(ctx);
    if (this.life) this.life.shadows(ctx, game);
    const aged = this.crowded(game); for (const e of list) if (e.def && e.def.wet) shoal(this, ctx, e, game.time); wakes(this, ctx, game, list); const box = [left, right, top, bottom]; decks(this, ctx, map, list, box, (e) => this.bits.load(ctx, e, hull(this, ctx, game, e)));
    for (const c of game.corpses) {
      if (UNITS[c.type].boat) { if (c.t < downFor && game.visibleAt(c.x, c.y)) goingDown(this, ctx, game, c); continue; }
      const m = game.map, r = UNITS[c.type].radius > 0.5 ? 0.9 : 0, wet = [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]].some(([a, b]) => { const i = Math.floor(c.x + a), j = Math.floor(c.y + b); return m.inside(i, j) && (m.floor(m.idx(i, j)) === T_WATER || m.floor(m.idx(i, j)) === T_FORD); }), bones = !wet && this.sprites.decays(c.type), A = this.sprites.man.units[c.type]?.anims, carried = !!A?.hurt && A.die?.[0] === A.hurt[0], fade = bones ? BONES_FADE : carried ? 0.5 : OLD_FADE, gone = bones ? BONES_GONE : carried ? 1.6 : OLD_GONE; // carried: a hero has no picture of a fall, only of the blow; he fades away at once and does not stand there over his blood
      const t = c.t + (aged.get(c) || 0);
      if (t >= gone || !game.visibleAt(c.x, c.y)) continue;
      const f = this.sprites.unitFrame(faceOf(c), c.owner, c.dir, 'die', wet ? Math.min(c.t, 0.79) : t, undefined, c); // in the river nobody turns to earth and bones: the water takes him (an elephant already when it falls on the bank: half of it lies in the river)
      const [sx, foot] = toScreen(c.x, c.y), sy = foot - lift(map, c.x, c.y), engine = UNITS[c.type].cls === 'gun', wreck = engine && !game.mission && (UNITS[c.type].lob || UNITS[c.type].front); // a machine does not bleed, and one of wood is gone in its dust
      if (sx < left - mx || sx > right + mx || sy < top - 60 || sy > bottom + my || (wreck && c.t > 0.9)) continue;
      ctx.globalAlpha = wreck ? 1 - c.t / 0.9 : t > fade ? 1 - (t - fade) / (gone - fade) : 1;
      if (!bones && !carried && !wet && !engine) {
        const p = this.sprites.bloodPool(), g = Math.min(1, Math.max(0, c.t - 0.3) / 2) * UNITS[c.type].radius * 2.2, whole = ctx.globalAlpha;
        ctx.globalAlpha = whole * Math.max(0.3, 0.9 - 0.06 * t);
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(p, sx - 20 * g, sy - 10 * g, 40 * g, 20 * g); ctx.globalAlpha = whole;
        ctx.imageSmoothingEnabled = !LOOK.pixel;
      }
      this.blit(ctx, f, sx, sy);
      ctx.globalAlpha = 1;
    }
    groundLight(this, ctx, list, game.time);
    for (const e of list) if (view.selected.has(e.id)) this.ring(ctx, e, e.owner === 0 ? '#ffffff' : e.owner < 0 ? '#ffe9a8' : '#ff5a4d');
    if (EYES.on) for (const e of list) if (e.kind === 'unit' && !e.dead && !e.fled && !view.selected.has(e.id) && game.foe(0, e.owner)) this.ring(ctx, e, '#ff5a4d', 0.95); // clear colours: every enemy stands in a ring, so that nobody is known by his cloth alone
    if (view.hover && !view.selected.has(view.hover.id) && view.hover.sx !== undefined) { const foe = game.foe(0, view.hover.owner) && !view.hover.fled && (view.hover.kind === 'unit' || view.hover.kind === 'building'); this.ring(ctx, view.hover, foe ? '#ff5a4d' : '#ffffff', foe ? 1 : 0.45); } // an enemy under the pointer stands in a red ring: in some battles both sides wear the same cloth
    for (const m of view.markers) {
      this.bits.mark(ctx, m, list);
    }
    // whom or what the chosen soldiers guard: a quiet golden ring; the front that is being drawn with the right button: a white dot for every man
    if (view.selected.size) { const men = []; for (const id of view.selected) { const e = game.byId.get(id); if (e && e.kind === 'unit' && e.owner === 0 && e.order) men.push(e); }
      if (men.length) for (const w of wardsOf(game, men)) { if (w.spot) this.bits.reach(ctx, w.x, w.y, 0.8, false); else if (w.sx !== undefined && list.includes(w)) this.ring(ctx, w, '#ffc94a', 0.85); } }
    if (view.front) { const f = this.bits.dot(false); for (const s of view.front.spots) this.bits.put(ctx, f, s.x, s.y); }
    // how far the chosen towers shoot, and the one about to be placed
    for (const e of list) if (e.kind === 'building' && e.built && e.def.atk && !e.dead && view.selected.has(e.id)) this.bits.reach(ctx, e.x, e.y, reachOf(e.type, game.players[e.owner].age) + slits(game.players[e.owner], e.type) + e.size / 2, e.owner !== 0);
    if (view.placing && BUILDINGS[view.placing.type].atk) { const p = view.placing, h = BUILDINGS[p.type].size / 2; this.bits.reach(ctx, p.tx + h, p.ty + h, reachOf(p.type, game.players[0].age) + h, !p.ok); }
    if (game.mission && game.mission.rings) for (const q of game.mission.rings(game)) this.bits.goal(ctx, q.x, q.y, q.r, q.bad); // a circle a battle wants seen, such as how far the voice of the king carries
    // the way to the rally flags of selected buildings
    for (const e of list) if (e.kind === 'building' && e.owner === 0 && e.rally && view.selected.has(e.id)) { let [x, y] = [e.sx, e.sy]; for (const p of [...(e.rally.via || []), e.rally]) { const [a, b] = toScreen(p.x, p.y); this.bits.trail(ctx, x, y, a, b); if (p !== e.rally) this.bits.reach(ctx, p.x, p.y, 0.5, false); [x, y] = [a, b]; } }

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
        if (e.kind === 'unit' || e.kind === 'beast' || e.kind === 'ruin' || e.kind === 'strip' || e.kind === 'mast' || (e.kind === 'building' && !e.built)) continue;
        const f = e.kind === 'building' ? this.sprites.building(kindOf(e), e.owner, e.id) : this.sprites.node(e);
        if (!f || f.pixel) continue; // its shadow is part of the sprite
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
    this.old = []; const sights = this.sights(game, list, left - 90, right + 90, top - 20, bottom + 110); let seen = 0, burnt = 0; const wait = []; // heroes with people in front of them
    heaps.sort((a, b) => a.z - b.z); if (rails(map, list, box)) list.sort((a, b) => a.z - b.z);
    for (const e of list) {
      while (seen < sights.length && sights[seen].sy <= e.z) { this.tall.upTo(ctx, sights[seen].sy); this.sight(ctx, sights[seen++], game.time); }
      while (burnt < heaps.length && heaps[burnt].z <= e.z) this.drawEmbers(ctx, heaps[burnt++]); // the fire of a ruin stays behind the house in front of it
      shineThrough(this, ctx, wait, e.z, game.time);
      this.bits.upTo(ctx, e.z); this.tall.upTo(ctx, e.z);
      if (e.kind === 'unit' && e.swim) swimmer(this, ctx, e, game.time);
      else if (e.kind === 'rail') rail(this, ctx, e);
      else if (e.kind === 'unit' && e.beneath && map.deck && e.def.boat) continue; // under a bridge: drawn already
      else if (e.kind === 'unit' && e.def.boat) this.bits.load(ctx, e, hull(this, ctx, game, e)); // js/boatview.js
      else if (e.kind === 'unit') {
        const q = this.gait(game, e), walks = e.anim === 'walk', rests = walks && game.time - q.moved > 0.35; // looks only: the rules know nothing of it
        const eyes = this.town.looks(e); if (eyes) { e.sx += eyes.sx; e.sy += eyes.sy; this.sprites.steps.delete(e); } // he stops and looks: js/town.js
        const rolls = e.type === 'siegegun' && this.more.rollHome(e, q, game.time); // js/moments.js
        this.sprites.frugal = !!q.f; // a picture not yet made may wait a frame, if he has one from the frame before
        const f = q.f = (eyes && eyes.on && this.sprites.unitFrame(faceOf(e), e.owner, eyes.dir, eyes.steps ? 'walk' : 'idle', eyes.steps ? eyes.d : game.time - eyes.from, 1, e, game.time)) || this.sprites.unitFrame(faceOf(e), e.owner, q.dir, rolls && !walks && e.anim !== 'attack' ? 'walk' : rests ? 'idle' : e.anim, rolls && !walks && e.anim !== 'attack' ? q.roll.d : rests ? game.time - q.moved : walks ? q.d : e.animT, walks || rolls ? 1 : game.speedOf(e), e, game.time) || q.f || this.sprites.meanwhile(faceOf(e), e.owner); this.sprites.frugal = false;
        if (!f) { const r = e.def.radius; ctx.fillStyle = 'rgba(18,12,8,0.34)'; ctx.beginPath(); ctx.ellipse(e.sx, e.sy, 10 + r * 24, 5 + r * 12, 0, 0, 7); ctx.fill(); } // no picture of him or of anybody like him yet: only a shadow
        if (shines(e)) { rimLight(this, ctx, e, f, game.time); if (hidden(list, e)) wait.push({ e, f }); }
        this.blit(ctx, e.yard ? inCourt(this.sprites, f, e.sx, e.sy, e.z, e.yard, e.yard.style || this.town.old(e.yard) || this.sprites.ages[e.yard.owner] || 1) : f, e.sx, e.sy);
        this.bits.load(ctx, e, f); this.feats.man(ctx, e, f); this.more.man(ctx, e, f);
        if (e.umbrella) this.umbrella(ctx, e, game.time);
        if (e.blaze) this.ablaze(ctx, e); // a machine of wood that has been set on fire
      } else if (e.kind === 'building') { this.drawBuilding(ctx, e, view); this.bits.inWall(ctx, e); if (e.blaze) this.ablaze(ctx, e);  }
      else if (e.kind === 'mast') atHall(this, ctx, game, e.e, game.time + (weather ? weather.flap : 0));
      else if (e.kind === 'strip') { const old = this.town.old(e.e), now = this.sprites.ages[e.e.owner]; if (old) this.sprites.ages[e.e.owner] = old; this.drawStrip(ctx, e); if (old) this.sprites.ages[e.e.owner] = now; }
      else if (e.kind === 'ruin') this.drawRuin(ctx, e);
      else if (e.kind === 'beast') { const f = this.life && this.life.picture(e, alpha); if (f) this.blit(ctx, f, e.sx, e.sy); } // deer and sheep: js/herds.js
      else if (e.def.wet) continue; // a shoal lies under everything that floats: js/dockview.js
      else if (!this.using.draw(ctx, e, game.time)) this.blit(ctx, weather ? weather.tree(this.sprites.node(e), e) : this.sprites.node(e), e.sx, e.sy);
    }

    while (seen < sights.length) { this.tall.upTo(ctx, sights[seen].sy); this.sight(ctx, sights[seen++], game.time); }
    shineThrough(this, ctx, wait, Infinity, game.time);
    this.bits.upTo(ctx, Infinity); this.tall.upTo(ctx, Infinity);
    this.behind.draw(ctx, map.deck ? list.filter((e) => e.kind !== 'rail') : list, view, game.time);
    while (burnt < heaps.length) this.drawEmbers(ctx, heaps[burnt++]);
    if (view.placing && view.placing.many) for (const [tx, ty] of view.placing.many) this.bits.ghost(ctx, game, { ...view.placing, tx, ty }, BUILDINGS[view.placing.type].size); // several fields round a mill
    else if (view.placing) this.bits.ghost(ctx, game, view.placing, BUILDINGS[view.placing.type].size); // over trees and houses, so that one always sees what one is about to do

    this.feats.glow(ctx, game); this.bits.flying(ctx, game);
    if (this.life) this.life.flying(ctx, game);

    // effects: dust
    for (const f of this.effects) {
      f.t += dt;
      const [sx, sy] = toScreen(f.x, f.y), p = f.t / f.life;
      if (p >= 1) continue;
      if (f.type === 'dust') {
        burst(ctx, sx, sy, f.r, p, f.x);
      } else if (f.type === 'cloud') cloud(ctx, sx, sy, f.r, p, f.tone, f.alpha);
    }
    this.effects = this.effects.filter((f) => f.t < f.life);

    if (rig) { // the map and all that stands and goes on it is drawn: now it is set on the screen as ONE picture, at the size the zoom has at this moment
      if (real) {
        rig.k = k; rig.ox = ox; rig.oy = oy; rig.ground = this.rigG = this.sheet;
        this.ctx = ctx = real.ctx; this.canvas = real.canvas; this.vw = real.vw; this.vh = real.vh; this.cam.zoom = z = real.z; this.sheet = real.sheet; this.grip = 0; this.lent = null;
        k = dpr * z; ox = dpr * (this.vw / 2 - this.cam.x * z) + Math.round(jx * dpr); oy = dpr * (this.vh / 2 - this.cam.y * z) + Math.round(jy * dpr); this.k = k; this.ox = ox; this.oy = oy;
        left = this.cam.x - this.vw / 2 / z; right = this.cam.x + this.vw / 2 / z; top = this.cam.y - this.vh / 2 / z; bottom = this.cam.y + this.vh / 2 / z;
        ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = 'rgb(8,10,8)'; ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        if (weather && weather.view) weather.view = [left, right, top, bottom]; // the rain falls on what the screen shows, as thick as ever
      }
      if (rig.k) { // (when the zoom has just come to rest, the crisp picture is already there, and the last one of the zoom fades away over it in a tenth of a second)
        const by = k / rig.k; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = real ? 1 : 1 - rig.fade; ctx.imageSmoothingEnabled = !LOOK.pixel; ctx.imageSmoothingQuality = 'low'; // 'low': plainly blended, the same at every size (the others change their way of making a picture smaller at certain sizes, which shows as a jump)
        ctx.drawImage(rig.c, ox - rig.ox * by, oy - rig.oy * by, rig.c.width * by, rig.c.height * by); ctx.restore();
      }
      ctx.setTransform(k, 0, 0, k, ox, oy);
    }
    if (weather) weather.over(ctx, game, list); // the rain, which keeps off the people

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
    ctx.drawImage(this.fog, -2, -2);
    ctx.restore();

    if (game.mission && game.mission.dust) for (const q of game.mission.dust(game)) { // an army on the march, seen by its dust; out of sight it rises at that side of the picture
      const [sx, sy] = toScreen(q.x, q.y), x = Math.max(left + 70 / z, Math.min(right - 70 / z, sx)), y = Math.max(top + (this.vh < 500 ? 105 : 130) / z, Math.min(bottom - 130 / z - (this.padBottom || 0) / z, sy));
      plume(ctx, x, y, q.big, game.time, q.x, x === sx && y === sy ? 1.4 : 0.7 / Math.min(1, z));
    }
    const dark = game.mission && game.mission.night ? game.mission.night(game) : 0;
    if (dark > 0) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha = dark * 0.72; ctx.fillStyle = '#36498c'; ctx.fillRect(0, 0, this.canvas.width, this.canvas.height); ctx.restore(); }
    if (dark > 0) { // the battle's torches, and the two lamps at the gate of a royal tent court
      const all = game.mission.lights ? [...game.mission.lights(game)] : [], court = game.task?.foe && game.byId.get(game.task.foe.hall);
      const lit = court && !court.dead && court.seen && royalTent(court);
      if (lit) for (const side of [-LAMP.x, LAMP.x]) all.push({ x: court.x + side, y: court.y + LAMP.y, r: 2.2 });
      if (all.length) this.lights(ctx, all, dark, game.time);
      if (lit) for (const [k, side] of [-LAMP.x, LAMP.x].entries()) { const x = court.x + side, y = court.y + LAMP.y; fire(ctx, (x - y) * TILE_W / 2, (x + y) * TILE_H / 2 - LAMP.z, 0.4, game.time, k * 3 + 1); }
    }

    if (game.mission && game.mission.signs) for (const q of game.mission.signs(game)) {
      let [sx, sy] = toScreen(q.x, q.y); if (q.edge) { sx = Math.max(left + 40 / z, Math.min(right - 40 / z, sx)); sy = Math.max(top + (this.vh < 500 ? 105 : 240) / z, Math.min(bottom - (30 + (this.padBottom || 0)) / z, sy)); }
      this.bits.sign(ctx, q.art, sx, sy - (q.small ? 34 : 40), (q.small ? 24 : 46) / Math.min(1, z), q.grey);
    } // small pictures over places, seen through the fog too

    // health bars over the fog; in a great host only those of the wounded, so that one sees the men and who is hurt (the rings show who is chosen)
    const host = view.selected.size > 24;
    for (const e of list) {
      if (e.kind === 'node' || e.kind === 'beast' || e.kind === 'ruin' || e.kind === 'strip' || e.kind === 'mast') continue;
      const sel = view.selected.has(e.id);
      if (!sel && !(e.hp < e.maxHp && e.lastHit && game.time - e.lastHit < 5) && !(e.kind === 'building' && !e.built)) continue;
      if (host && sel && e.kind === 'unit' && e.hp >= e.maxHp && e.breath === undefined) continue;
      const w = e.kind === 'building' ? 26 + e.size * 8 : 22 + e.def.radius * (e.def.great ? 32 : 20);
      const h = e.kind === 'building' ? (e.built && !e.def.walkable ? this.sprites.tallness(e) + 6 : 20 + e.size * 20) : this.sprites.unitTop(e.type);
      const y = e.sy - h, p = Math.max(0, e.hp / e.maxHp);
      if (e.owner !== 0 && !game.exploredAt(...toWorld(e.sx, y))) continue; // its top is still in the dark
      this.bits.bar(ctx, e.sx, y, w, p);
      if (e.breath !== undefined && e.owner === 0) this.bits.bar(ctx, e.sx, y + 5, w * 0.7, e.breath / 100); // how fresh he still is, where a battle counts it
    }

    // screen-space overlays
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (!((this.aimT = (this.aimT || 0) + 1) % 10) || !this.papers) this.papers = papers(); // no name under the text of the goals, of a message or of a leader (js/papers.js)
    if (game.mission && game.mission.rings) for (const q of game.mission.rings(game)) if (q.name) { const [x, y] = this.project(q.x, q.y), top = y - q.r * 1.414 * HH * z - 13; if (x > 0 && x < this.vw && y > 0 && !covered(this.papers, x, top, 6 + q.name.length * 4.6 * this.wordy)) this.word(ctx, q.name, x, y - q.r * 1.414 * HH * z - 13, 16 * this.wordy, 4 * this.wordy, q.bad, 4, this.vw - 4); } // the name a battle gives a place, over its ring
    if (view.placing && view.placing.plan && view.placing.a) this.priceTag(ctx, game, view.placing);
    else if (view.placing && !view.placing.plan && this.refusal(game, view.placing)) { const p = view.placing, d = BUILDINGS[p.type]; this.tag(ctx, game, this.refusal(game, p), [], p.tx + (d.w || d.size) / 2, p.ty + (d.h || d.size) / 2, true); }
    if (view.name) this.word(ctx, view.name, view.nameX, view.nameY - 20 * this.wordy, 15 * this.wordy, 4 * this.wordy, false, 4, this.vw - 4); // under a resting mouse: what this is (js/tidings.js)
    if (view.box) {
      const b = view.box;
      this.bits.frame(ctx, Math.round(Math.min(b.x0, b.x1)), Math.round(Math.min(b.y0, b.y1)), Math.round(Math.abs(b.x1 - b.x0)), Math.round(Math.abs(b.y1 - b.y0)));
    }

    this.miniT -= dt; this.miniRows(game, Math.ceil(this.N * Math.max(dt, 0.001) / 0.19));
    if (this.miniT <= 0) { this.miniT = 0.2; this.drawMinimap(game, view); }
  }

  // A hard-edged mask, one map pixel larger than the piece: anti-aliased edges would leave faint lines between the pieces.
  diamond(H, m, low) {
    const rough = low === ROUGH, at = rough ? 'maskRough' : low ? 'maskLow' : 'mask', d = groundDensity(low), w = (H * 2 + m * 2) * d, h = (H + m * 2) * d;
    if (this[at]) return this[at];
    const c = this[at] = document.createElement('canvas'), x = c.getContext('2d');
    c.width = w; c.height = h;
    for (let y = 0; y < h; y++) { const r = Math.round(Math.max(0, (H / 2 + (rough ? 8 : 1)) * d - Math.abs(y + 0.5 - h / 2)) * 2); x.fillRect(w / 2 - r, y, r * 2, 1); }
    return c;
  }

  // Wells, carts, resting cattle and the like on screen, and what people keep beside their houses. Nothing is drawn where something was built since.
  sights(game, list, left, right, top, bottom) {
    const map = game.map, N = map.size, out = [];
    const add = (what, x, y, still) => {
      const name = game.mission && game.mission.sight ? game.mission.sight(game, what) : what, m = this.sprites.man.decor[name], p = m ? m.pixel || 1 : 1; // a battle may show it otherwise now: the torn rope
      const sx = (x - y) * HW, sy = (x + y) * HH, i = Math.floor(x), j = Math.floor(y);
      if (sx + (m ? (m.w - m.ax) / p : 0) > left && sx - (m ? m.ax / p : 0) < right && sy + (m ? (m.h - m.ay) / p : 0) > top && sy - (m ? m.ay / p : 0) < bottom && map.inside(i, j) && !map.occ[j * N + i]) out.push({ name, sx, sy, still, own: x * 7.3 + y * 3.1 });
    };
    for (const m of flora(map).marks) if (m.name === 'hut') { // a village house of the wide country (js/bigland.js): scenery, nobody's, two tiles wide
      const sx = (m.x - m.y) * HW, sy = (m.x + m.y) * HH; if (sx < left || sx > right || sy < top || sy > bottom || !game.exploredAt(m.x, m.y)) continue;
      const f = this.sprites.building('house', 10 + m.look % 6, Math.floor(m.look / 6), 1); if (f && f.img) out.push({ sx, sy, f });
    } else if (!FLAT.has(m.name) && game.exploredAt(m.x, m.y) && !(this.life && this.life.takes(m.name))) add(m.name, m.x, m.y, m.still);
    for (const e of list) if (e.kind === 'building' && e.built && !e.pitched && e.owner >= 0) for (const [name, a, b] of keeps(e, game.players[e.owner]?.age || 1)) // js/yardlife.js
      if (map.inside(Math.floor(a), Math.floor(b)) && map.terrain[Math.floor(b) * N + Math.floor(a)] < T_WATER && clear(e, name, a, b, (i, j) => map.inside(i, j) && map.occ[j * N + i])) add(name, a, b, true);
    for (const [what, x, y] of game.task?.foe?.dress || []) if (game.exploredAt(x, y)) {
      add(what, x, y, true); // what stands about in the enemy's camp (js/missions/foecamp.js)
      if (what.startsWith('cookplace')) { const a = x - 0.46, b = y + 0.22, sx = (a - b) * HW, sy = (a + b) * HH; if (sx > left && sx < right && sy > top && sy < bottom) out.push({ sx, sy: sy + 1, paint: (ctx) => fire(ctx, sx, sy, 0.4, performance.now() / 1000, Math.round(x * 7 + y * 13)) }); } // the flame under the pots
    }
    for (const u of flora(map).under) { // at the feet of a tree, as long as it stands
      const sx = (u.x - u.y) * HW, sy = (u.x + u.y) * HH; if (sx < left || sx > right || sy < top || sy > bottom || !map.occ[u.j * N + u.i]) continue;
      const m = this.sprites.man.nodes[PICS[u.k]], img = m && this.sprites.raw[m.file]; if (img) out.push({ sx, sy, f: { img, file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay, cut: (TREES[PICS[u.k]] || {}).cut } });
    }
    engines(this, game, list, out, CATCH); this.feats.sights(game, out); this.more.sights(game, out); sheets(game, left, right, top, bottom, out); this.town.sights(game, out);
    if (this.life) this.life.sights(game, left, right, top, bottom, out);
    if (this.folk) this.folk.sights(game, left, right, top, bottom, out);
    return out.sort((a, b) => a.sy - b.sy);
  }
  sight(ctx, s, time) {
    if (s.paint) { s.paint(ctx); return; } // js/fortworks.js
    if (s.f) { this.blit(ctx, s.f, s.sx, s.sy - (s.up || 0)); return; } // an animal: js/life.js
    const all = this.sprites.man.decor, turn = !s.still && Math.floor(time / 2.6 + s.own) % 4 === 0, m = (turn && all[s.name + '_b']) || all[s.name] || this.sprites.man.nodes[s.name];
    if (!m || !this.sprites.raw[m.file]) return; const f = { img: this.sprites.raw[m.file], file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay, cut: (TREES[s.name] || {}).cut };
    const tree = m === this.sprites.man.nodes[s.name]; if (tree) this.old.push({ kind: 'sight', f, sx: s.sx, sy: s.sy, z: s.sy }); // js/behind.js
    this.blit(ctx, this.weather ? this.weather.tree(f, { type: tree || s.name === 'banana' ? 'tree' : '', id: 0, x: s.own, y: 0, sx: tree ? s.sx : 0, sy: s.sy }) : f, s.sx, s.sy);
  }

  // Bare earth, tracks and paving spread around the buildings the player knows of; only the pieces they touch are painted again.
  wear(game) {
    const known = game.ents.filter((e) => e.kind === 'building' && (e.owner === 0 || e.seen) && !e.dead && !e.def.walkable && !e.def.passive); for (const y of game.yards) known.push({ ...y, def: {} }); const key = known.map((e) => e.id + (e.type === 'town' && e.built ? 'a' + (e.age || game.players[e.owner].age) : '')).join();
    if (this.wornMap === game.map && this.wornKey === key) return;
    this.wornMap = game.map; this.wornKey = key;
    for (const [i, j] of wearGround(game.map, known, (b) => b.age || game.players[b.owner].age)) if (this.chunks && this.chunkMap === game.map) {
      for (const a of [-1, 1]) for (const b of [-1, 1]) for (const m of [this.chunks, this.lows, this.roughs]) { const ch = m.get(((j + b) >> 3) * 64 + ((i + a) >> 3)); if (ch) ch.old = true; }
    }
    this.job = null; // a piece half painted begins anew
  }

  // Behind the lamp, before the first picture: the ground in the view is painted piece after piece, by the second thread and by this one side by side, and then for a second
  // what the first zoom out will want to see. Called for every picture of the browser. Gives [ready, all] of the pieces in the view, or null once everything is there.
  lay(game, view) {
    if (this.laying !== game) { this.laying = game; this.patient = {}; this.draw(game, view, 1, 0); return [0, this.patient.all]; } // draw() writes down what is wanted, see drawTerrain()
    const p = this.patient; if (!p) return null;
    const t = performance.now(); let asked = false;
    for (;;) {
      if (p.ready === p.all) p.end ||= performance.now() + 900;
      const go = !p.end || performance.now() < p.end;
      if (!p.away && go && p.todo.length) p.away = p.begin(...p.todo.shift(), 'long');
      if (!p.here && go && p.todo.length) p.here = p.begin(...p.todo.shift(), false);
      if (!p.away && !p.here) { this.patient = null; return null; }
      if (p.away && !asked) { if (p.step(p.away)) { p.away = null; p.ready++; continue; } asked = p.away.away; } // asked: the second thread is at it, nothing to do before the next picture
      if (p.here && p.step(p.here)) { p.here = null; p.ready++; }
      if ((asked && !p.here && !(go && p.todo.length)) || performance.now() - t > 120) return [Math.min(p.ready, p.all), p.all];
    }
  }

  // Land and water are painted once into 8x8-tile pieces and reused every frame.
  drawTerrain(ctx, map, left, right, top, bottom, dt = 0) {
    const C = 8, N = map.size, W = C * TILE_W, H = C * TILE_H;
    if (this.chunkMap !== map) { this.chunks = new Map(); this.lows = new Map(); this.roughs = new Map(); this.chunkMap = map;
      const rock = rockOf(map, freshImage); if (rock) rock.then((come) => { if (come && this.chunkMap === map) for (const m of [this.chunks, this.lows, this.roughs]) for (const ch of m.values()) ch.old = true; this.job = null; }); // the rock of this country has arrived
      this.beyond = new Set(); // pieces with no tile of the land in them: painted only if the view really reaches one
      for (let cj = 0; map.out && cj * C < N; cj++) for (let ci = 0; ci * C < N; ci++) { let land = false; for (let j = cj * C; j < Math.min(N, cj * C + C) && !land; j++) for (let i = ci * C; i < Math.min(N, ci * C + C); i++) if (!map.out[j * N + i]) { land = true; break; } if (!land) this.beyond.add(cj * 64 + ci); }
    }
    this.chunkTick = (this.chunkTick || 0) + 1;
    const fine = Math.max(this.k, this.dpr * (this.zoomTo || 0)) > 1.01, was = ctx.imageSmoothingEnabled, M = 4; // on the way in, the fine pieces are begun at once, not when the zoom passes the mark
    // Painting a piece takes several frames' worth of time (each of its points is reckoned), so it is done as a work that can be laid down and taken up again.
    const begin = (ci, cj, low, away) => { // away: a second thread may reckon it (js/ground.js)
      const cx = (ci - cj) * C * HW, cy = (ci + cj) * C * HH, d = groundDensity(low), c = BITMAPS ? new OffscreenCanvas((W + 2 * M) * d, (H + 2 * M) * d) : document.createElement('canvas'), x = c.getContext('2d');
      if (!BITMAPS) { c.width = (W + 2 * M) * d; c.height = (H + 2 * M) * d; }
      return { ci, cj, low, c, x, map, go: groundWork(x, map, cx - W / 2 - M, cy - M, W + 2 * M, H + 2 * M, ci, cj, C, this.sprites, low, away) };
    };
    const step = (job) => { // true: the piece is finished
      const q = job.go.next(); job.away = q.value === AWAY; if (!q.done) return false;
      job.x.globalCompositeOperation = 'destination-in';
      job.x.drawImage(this.diamond(H, M, job.low), 0, 0);
      (job.low === ROUGH ? this.roughs : job.low ? this.lows : this.chunks).set(job.cj * 64 + job.ci, { c: BITMAPS ? job.c.transferToImageBitmap() : job.c /* a canvas also keeps a list of all that was ever painted on it: a tenth of a megabyte for each piece, and a wide land has seven hundred */, rough: job.low === ROUGH, foam: q.value, used: this.chunkTick, n: (this.painted = (this.painted || 0) + 1) }); // n: which painting this is, for the sheet of the ground below
      if (job.low === true) this.roughs.delete(job.cj * 64 + job.ci); // the rough one has done its work
      job.done = true; return true;
    };
    const paint = (ci, cj, low) => { const job = begin(ci, cj, low); while (!step(job)); if (this.job && this.job.ci === ci && this.job.cj === cj && this.job.low === low) this.job = null; return (low === ROUGH ? this.roughs : low ? this.lows : this.chunks).get(cj * 64 + ci); };
    // A coarse copy of the map is made bit by bit, the nearest pieces first, so that zooming out or jumping never has to wait. Full detail replaces it where the player
    // looks closely. Nothing of that is ever waited for (many pieces at once held the first zoom out up for half a second): where neither is there yet, a rough little picture
    // of the piece (ROUGH, an eighth of the detail, painted in a small part of the time) stands in, blurred, until its turn comes.
    const wide = LEAN ? 0.65 : 1; // how far outside the view pieces are made ready
    let seenN = 0, nearN = 0, want = null, best = Infinity, far = null, farthest = 0; const sight = [], calm = this.patient, first = !calm && !this.chunks.size && !this.lows.size, soon = [], mx = (left + right) / 2, my = (top + bottom) / 2;
    const ask = (rank, ci, cj, low, away) => { const v = rank * 1e6 + away; if (v < best) { best = v; want = [ci, cj, low]; } }; // which piece is wanted most: by rank, then the nearest to the middle of the view
    this.shores = []; let uses = []; const under = [];
    ctx.imageSmoothingEnabled = this.blend(groundDensity(!fine));
    ctx.save(); ctx.setTransform(this.k, 0, 0, this.k, this.ox, this.oy); // the same place as everything that stands on it (whole screen pixels at rest: origin())
    for (let cj = 0; cj * C < N; cj++) for (let ci = 0; ci * C < N; ci++) {
      const cx = (ci - cj) * C * HW, cy = (ci + cj) * C * HH, key = cj * 64 + ci;
      if (this.beyond.has(key) && Math.max(0, left - cx, cx - right) / (W / 2 + 2 * M) + Math.max(0, top - cy - H / 2, cy + H / 2 - bottom) / (H / 2 + 2 * M) >= 1) continue;
      let ch = this.chunks.get(key), low = this.lows.get(key), rough = this.roughs.get(key);
      const away = Math.hypot(cx - mx, (cy + H / 2 - my) * 1.8);
      if (low && away > farthest) { farthest = away; far = key; }
      if (cx + W / 2 < left || cx - W / 2 > right || cy + H < top || cy > bottom) {
        const near = away < (right - left) * 1.2;
        if (!low && (!rough || rough.old)) ask(near ? 2 : away < (right - left) * 2.4 ? 2.5 : 5, ci, cj, ROUGH, away);
        if (!low || low.old) ask(near ? 3 : 6, ci, cj, true, away);
        if (first || calm) soon.push([away, ci, cj, near]);
        if (fine && cx + W * wide > left && cx - W * wide < right && cy + H * (0.5 + wide) > top && cy + H * (0.5 - wide) < bottom) { nearN++; if (!ch || ch.old) ask(4, ci, cj, false, away); if (ch) ch.used = Math.max(ch.used, this.chunkTick - 1); }
        continue;
      }
      seenN++;
      if (calm) { sight.push([away, ci, cj]); continue; } // behind the lamp: lay()
      if (first) { if (fine) ch = paint(ci, cj, false); else low = paint(ci, cj, true); } // before the first picture: the player is still waiting anyway
      else if (!low && !ch && !rough) rough = paint(ci, cj, ROUGH);
      if (!low && !ch) ask(0, ci, cj, true, away);
      if (fine && (!ch || ch.old)) ask(1, ci, cj, false, away); // an outdated piece is shown until its turn comes
      if (!low || low.old) ask(fine ? 3 : 1, ci, cj, true, away);
      const use = fine ? ch || low || rough : low || ch || rough;
      use.used = this.chunkTick;
      (use.rough ? under : uses).push(use, cx - W / 2 - M, cy - M, key);
      if (use.foam && this.k > 0.4) this.shores.push([use.foam, cx - W / 2 - M, cy - M, groundDensity(use === low)]);
    }
    if (under.length) uses = under.concat(uses); // the rough ones reach a little under their neighbours
    if (this.grip >= 1 && !LEAN && !this.pieceByPiece) this.groundSheet(ctx, map, uses, W + 2 * M, H + 2 * M);
    else { this.sheet = null; const soft = ctx.imageSmoothingEnabled; for (let i = 0; i < uses.length; i += 4) { ctx.imageSmoothingEnabled = soft || uses[i].rough; ctx.drawImage(uses[i].c, uses[i + 1], uses[i + 2], W + 2 * M, H + 2 * M); } }
    ctx.restore();
    // The painting goes on for a few thousandths of a second in every frame, longer where frames take long; never more than one piece is finished in a frame.
    const MOST = LEAN ? COARSE : 400, began = performance.now(), ms = Math.min(20, Math.max(3, dt * (best < 1e6 ? 500 : this.grip >= 1 ? 300 : 200))); // MOST: so many coarse pieces are kept, the nearest (400: 220 MB, a land of 160 by 160 tiles)
    if (first) { soon.sort((a, b) => a[0] - b[0]); for (const kind of [ROUGH, true]) for (const [, ci, cj, near] of soon) { if (kind !== ROUGH && !near) continue; if (performance.now() - began > (kind === ROUGH ? 400 : 800)) break; paint(ci, cj, kind); } } // while the match is still being set up: what the first zoom out will want to see
    if (calm) { // first what is in sight, then round it the rough little pictures and the coarse ones, then the rough ones further away
      const near = (l) => l.sort((a, b) => a[0] - b[0]);
      calm.todo = [...near(sight).map((q) => [q[1], q[2], !fine]), ...[ROUGH, true].flatMap((kind) => near(soon).filter((q) => q[3]).map((q) => [q[1], q[2], kind])), ...soon.filter((q) => !q[3]).map((q) => [q[1], q[2], ROUGH])];
      calm.all = sight.length; calm.ready = 0; calm.begin = begin; calm.step = step; this.job = null; ctx.imageSmoothingEnabled = was; return;
    }
    if (want && best >= 6e6 && this.lows.size >= MOST && best - 6e6 > farthest - W) want = null; // all that is near is there
    if (this.job && (this.job.map !== map || (want && best < 2e6 && !(want[0] === this.job.ci && want[1] === this.job.cj && want[2] === this.job.low) && !(this.job.rank < 2)))) this.job = null; // something in the middle of the picture is wanted more
    // The far parts of the land have time: a piece is a new picture for the graphics card as well, and one in every frame made even black, empty land slow for half a minute after the start and after every jump.
    if (!this.job && best >= 5e6 && dt > 0 && (this.rest = (this.rest || 0) + dt) < 0.12) want = null; else this.rest = 0;
    if (!this.job && want) { this.job = begin(...want, dt > 0); this.job.rank = Math.floor(best / 1e6); }
    if (this.job) { while (!step(this.job)) if (dt > 0 && (this.job.away || performance.now() - began > ms)) break; if (this.job.done) this.job = null; }
    if (this.lows.size > MOST && far !== null) this.lows.delete(far);
    while (this.chunks.size > Math.max(LEAN ? 0 : 20, seenN + nearN + (LEAN ? 1 : 6))) { // room for all pieces round the view as well: with less, they pushed each other out and were painted again and again, even while nothing moved
      let oldK = null, old = Infinity;
      for (const [kk, v] of this.chunks) if (v.used < old) { old = v.used; oldK = kk; }
      this.chunks.delete(oldK);
    }
    ctx.imageSmoothingEnabled = was;
  }

  // THE GROUND AS ONE PICTURE. While the zoom rests, the ground of the screen is kept as one sheet of the screen's size. A view that glides moves by whole screen
  // pixels (origin()), so the sheet is moved by the same pixels and only the strip that came into view is painted, and the place of a piece that was painted
  // anew. The picture is the same, pixel for pixel, as when all pieces are drawn every frame, which cost most of a frame on a computer without a graphics card.
  // uses: [piece, map x, map y, key, ...] in the order they are drawn; w, h: the size of a piece in map pixels.
  groundSheet(ctx, map, uses, w, h) {
    const k = this.k, ox = this.ox, oy = this.oy, CW = this.canvas.width, CH = this.canvas.height, soft = ctx.imageSmoothingEnabled; let s = this.sheet, rects = null;
    if (!s || s.a.width !== CW || s.a.height !== CH) { const mk = () => { const c = document.createElement('canvas'); c.width = CW; c.height = CH; return c; }; s = this.sheet = { a: mk(), b: mk(), baked: new Map() }; rects = [[0, 0, CW, CH]]; }
    const dx = ox - s.ox, dy = oy - s.oy;
    if (rects || s.k !== k || s.map !== map || s.soft !== soft || Math.abs(dx) > CW * 0.6 || Math.abs(dy) > CH * 0.6) { rects = [[0, 0, CW, CH]]; s.baked.clear(); }
    else {
      rects = [];
      if (dx || dy) { // the sheet goes with the view
        const g = s.b.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'copy'; g.drawImage(s.a, dx, dy); g.globalCompositeOperation = 'source-over'; [s.a, s.b] = [s.b, s.a];
        if (dx > 0) rects.push([0, 0, dx, CH]); else if (dx < 0) rects.push([CW + dx, 0, -dx, CH]);
        if (dy > 0) rects.push([0, 0, CW, dy]); else if (dy < 0) rects.push([0, CH + dy, CW, -dy]);
      }
      for (let i = 0; i < uses.length; i += 4) { const was = s.baked.get(uses[i + 3]); if (was !== uses[i].n) { const x0 = Math.max(0, Math.floor(uses[i + 1] * k + ox)), y0 = Math.max(0, Math.floor(uses[i + 2] * k + oy)), x1 = Math.min(CW, Math.ceil((uses[i + 1] + w) * k + ox)), y1 = Math.min(CH, Math.ceil((uses[i + 2] + h) * k + oy)); if (x1 > x0 && y1 > y0) rects.push([x0, y0, x1 - x0, y1 - y0]); } } // painted anew, or just come into view (its corner may reach past the strip)
    }
    s.k = k; s.ox = ox; s.oy = oy; s.map = map; s.soft = soft; s.baked.clear(); for (let i = 0; i < uses.length; i += 4) s.baked.set(uses[i + 3], uses[i].n);
    const g = s.a.getContext('2d'); g.imageSmoothingEnabled = soft; g.imageSmoothingQuality = ctx.imageSmoothingQuality;
    for (const [x, y, rw, rh] of rects) {
      g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(x, y, rw, rh); g.beginPath(); g.rect(x, y, rw, rh); g.clip(); g.setTransform(k, 0, 0, k, ox, oy);
      for (let i = 0; i < uses.length; i += 4) { const ux = uses[i + 1] * k + ox, uy = uses[i + 2] * k + oy; if (ux < x + rw && uy < y + rh && ux + w * k > x && uy + h * k > y) { g.imageSmoothingEnabled = soft || uses[i].rough; g.drawImage(uses[i].c, uses[i + 1], uses[i + 2], w, h); } }
      g.restore();
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(s.a, 0, 0);
  }

  // Blend pixels when they do not land evenly on the screen; keep them crisp when shown at their own size or much enlarged.
  smooth(dens) { const r = this.k / dens; return r < 2.5 && Math.abs(r - Math.round(r)) > 0.01 || r < 0.99; }
  // The map's own pictures (ground, houses, walls, trees, people) are always blended while the zoom moves: else the whole map turned hard for one frame each time the zoom
  // passed an even size (twice, once), and soft again. At such a size, at rest, every picture lies on whole pixels (origin, blit), where blended and crisp are the same
  // picture: nothing jumps when the zoom comes to rest. The rain keeps to smooth() above in every frame: it is final (js/weather.js).
  blend(dens) { return this.grip < 1 ? this.k / dens < 2.5 : this.smooth(dens); }

  // PICTURES READY AT THE SIZE OF THE SCREEN. To show a picture smaller than it is, softly ('medium'), the browser lets the graphics card make smaller copies of it, for every
  // picture in every frame: on ordinary laptops the game went at 11 to 19 pictures a second instead of 100 (measured on Intel graphics). While the zoom rests a picture is always
  // shown at the same size and the same fraction of a screen pixel (blit sets it on the grid), so it is made small once, in just that way, and then only copied: what is seen is
  // the same. Few are made in one frame, the others are drawn as before until their turn comes. All are made anew when the zoom changes.
  // img.turn: which state of a canvas that is painted anew (js/weather.js, trees in the wind); below 0: painted anew all the time, never kept (js/court.js).
  put(ctx, img, sx, sy, sw, sh, dx, dy, dw, dh) {
    const k = this.k, m = this.ready && !(img.turn < 0) && this.grip >= 1 && ctx === this.ctx && ctx.imageSmoothingEnabled && dw * k < sw && ctx.getTransform();
    const off = (u, v) => Math.abs(u - v) > 1e-3; // (the canvas keeps its numbers less exactly than k: 0.7 comes back as 0.69999999)
    if (!m || off(m.a, k) || off(m.d, k) || m.b || m.c || off(m.e, this.ox) || off(m.f, this.oy)) { ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh); return; } // only what lies plainly on the map and is made smaller
    const X = dx * k + this.ox, Y = dy * k + this.oy, x0 = Math.floor(X + 1e-6), y0 = Math.floor(Y + 1e-6), fx = Math.max(0, X - x0), fy = Math.max(0, Y - y0), W = dw * k, H = dh * k;
    if (this.smallK !== k || this.smallPx > 24e6) { this.smallK = k; this.small = new WeakMap(); this.smallPx = 0; }
    let all = this.small.get(img); if (!all || all.turn !== img.turn) { all = new Map(); all.turn = img.turn; this.small.set(img, all); }
    const key = sx + ',' + Math.round(sy * 64) + ',' + sw + ',' + Math.round(sh * 64) + ',' + Math.round(fx * 256) + ',' + Math.round(fy * 256) + ',' + Math.round(H * 16); let c = all.get(key);
    if (!c) {
      if (this.lessen > (this.lent ? 1.2 : 4)) { // while the zoom moves only a few in a frame: hundreds of new pictures at once halted the graphics card
         ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh); return; }
      const t = performance.now(), cw = Math.max(1, Math.ceil(fx + W - 1e-6)), ch = Math.max(1, Math.ceil(fy + H - 1e-6)); c = BITMAPS ? new OffscreenCanvas(cw, ch) : document.createElement('canvas'); c.width = cw; c.height = ch; this.smallPx += c.width * c.height;
      const g = c.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = ctx.imageSmoothingQuality; g.drawImage(img, sx, sy, sw, sh, fx, fy, W, H); if (BITMAPS) c = c.transferToImageBitmap(); all.set(key, c); this.lessen += Math.max(0.08, performance.now() - t);
    }
    ctx.imageSmoothingEnabled = false; ctx.drawImage(c, (x0 - this.ox) / k, (y0 - this.oy) / k, c.width / k, c.height / k); ctx.imageSmoothingEnabled = true;
  }
  // HALF-SIZE PICTURES, only for weak graphics (weak, see draw()) and only while the zoom moves, when nothing can be kept ready at the size of the screen: with 'low' the card makes no
  // copies, but a picture shown at less than half its size then leaves points out and shimmers. So the half (and the quarter) of what is seen from far off is kept, made once.
  lesser(f, level) {
    const img = f.img, W = img.naturalWidth || img.width, H = img.naturalHeight || img.height; let sx = f.sx || 0, sy = f.sy || 0, sw = f.sw, sh = f.sh;
    if (f.cut || W * H <= sw * sh * 4) { sx = sy = 0; sw = W; sh = H; } // a picture of its own; from a large sheet only what is shown
    const x = Math.max(0, Math.floor(sx / 4) * 4), y = Math.max(0, Math.floor(sy / 4) * 4), w = Math.min(W, Math.ceil((sx + sw) / 4) * 4) - x, h = Math.min(H, Math.ceil((sy + sh) / 4) * 4) - y; if (w < 4 || h < 4) return null;
    if (!this.less || this.lessPx > 24e6) { this.less = new WeakMap(); this.lessPx = 0; }
    let all = this.less.get(img); if (!all || all.turn !== img.turn) { all = new Map(); all.turn = img.turn; this.less.set(img, all); }
    const key = x + y * 16384 + ',' + w + ',' + h; let q = all.get(key);
    if (!q) { if (this.lessen > 4) return null; q = []; all.set(key, q); }
    for (let n = q.length; n < level; n++) {
      if (this.lessen > 4) return null; const t = performance.now(), from = n ? q[n - 1].c : img, c = document.createElement('canvas'), by = 2 << n; c.width = Math.ceil(w / by); c.height = Math.ceil(h / by); const g = c.getContext('2d'); g.imageSmoothingQuality = 'low';
      if (n) g.drawImage(from, 0, 0, w / 2, h / 2, 0, 0, w / 4, h / 4); else g.drawImage(from, x, y, w, h, 0, 0, w / 2, h / 2);
      q.push({ c, x, y, by }); this.lessPx += c.width * c.height; this.lessen += Math.max(0.1, performance.now() - t);
    }
    return q[level - 1];
  }

  blit(ctx, f, sx, sy) {
    if (!f || !f.img) return;
    if (f.pixel) { // f.pixel sprite pixels per map pixel, placed on the screen's own grid
      const x = this.onGrid(sx, this.ox), y = this.onGrid(sy, this.oy);
      const was = ctx.imageSmoothingEnabled;
      ctx.imageSmoothingEnabled = this.blend(f.pixel);
      const p = f.pixel, l = x - f.ax / p, t = y - f.ay / p, r = this.k / p;
      if (this.weak && this.grip < 1 && ctx === this.ctx && ctx.imageSmoothingEnabled && r < 1) { // weak graphics, and the zoom moves
        const q = r < 0.5 && !(f.img.turn < 0) ? this.lesser(f, r > 0.25 ? 1 : 2) : null, by = q ? q.by : 1, X = q ? q.x : 0, Y = q ? q.y : 0, img = q ? q.c : f.img; if (q || r >= 0.5) ctx.imageSmoothingQuality = 'low';
        if (f.cut) { const [at, a, b, c, d] = f.cut, m = this.onGrid(t + at / p, this.oy), h = (m - t) * p; ctx.drawImage(img, a / by, 0, (b - a) / by, h / by, l + a / p, t, (b - a) / p, m - t); ctx.drawImage(img, c / by, h / by, (d - c) / by, (f.sh - h) / by, l + c / p, m, (d - c) / p, (f.sh - h) / p); }
        else ctx.drawImage(img, (f.sx - X) / by, (f.sy - Y) / by, f.sw / by, f.sh / by, l, t, f.sw / p, f.sh / p);
        ctx.imageSmoothingQuality = 'medium';
      } else if (f.cut) { // a tree: the crown, and below it the foot with the shadow, without the empty corners between (js/trees.js). The two meet on a line of the screen, so that no seam shows
        const [at, a, b, c, d] = f.cut, m = this.onGrid(t + at / p, this.oy), h = (m - t) * p;
        this.put(ctx, f.img, a, 0, b - a, h, l + a / p, t, (b - a) / p, m - t); this.put(ctx, f.img, c, h, d - c, f.sh - h, l + c / p, m, (d - c) / p, (f.sh - h) / p);
      } else this.put(ctx, f.img, f.sx, f.sy, f.sw, f.sh, l, t, f.sw / p, f.sh / p);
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

  ring(ctx, e, color, alpha) { this.bits.ring(ctx, e, color, alpha); }

  // How the neighbours of a piece of wall stand, which decides its picture (see sprites.js).
  joins(game, i, j, owner, more) {
    let m = 0;
    for (const [bit, x, y] of [[1, i - 1, j], [2, i + 1, j], [4, i, j - 1], [8, i, j + 1]]) if (game.wallAt(x, y, owner) || (more && more.has(y * this.N + x))) m |= bit;
    return m;
  }
  // A wall that stops in open ground runs out in steps (+16): it has one neighbour, and before its free end is no building (at the corners neither: there the next wall
  // stands aslant), no water, no rock face (a single boulder holds nothing) and not the edge of the land.
  wallLook(game, e) {
    const m = this.joins(game, e.tx, e.ty, e.owner, e.style === 7 ? null : this.feats.held()); if (e.style === 7) return m + 16 * ((e.tx * 7 + e.ty * 11 + ((e.tx * e.ty) >> 2)) % 3); // the barrier of felled trees has three pictures of every piece
    if (!e.built || !(m === 1 || m === 2 || m === 4 || m === 8)) return m;
    const map = game.map, X = (m === 1) - (m === 2), Y = (m === 4) - (m === 8), at = (a, b) => [e.tx + X * a + Y * b, e.ty + Y * a + X * b]; // a: tiles ahead, b: to the side
    const built = ([i, j]) => { const o = map.inside(i, j) && map.occ[map.idx(i, j)] && game.byId.get(map.occ[map.idx(i, j)]); return o && o.kind === 'building' && !o.dead; }, rock = ([i, j]) => !map.inside(i, j) || (map.steep && map.steep[map.idx(i, j)]);
    const held = !map.inside(...at(1, 0)) || map.terrain[map.idx(...at(1, 0))] === T_WATER || [0, 1, -1].some((b) => built(at(1, b))) || [[1, 0], [1, 1], [1, -1], [2, 0]].every(([a, b]) => rock(at(a, b)));
    return held ? m : m + 16;
  }
  // The gate is up while somebody of its own side is near, unless it is locked.
  gateOpen(game, e) {
    if (e.locked) return false; if (e.ajar) return true; let near = false;
    game.forUnitsNear(e.x, e.y, 2.6, (u) => { if (u.owner === e.owner && !u.dead && Math.abs(u.x - e.x) < 2.6 && Math.abs(u.y - e.y) < 2.6) near = true; });
    return near;
  }
  drawStrip(ctx, s) {
    const e = s.e, f = this.suffered(e, 0, s.open) || this.sprites.building(e.type + (s.open ? '_open' : ''), e.owner, 0, e.style), p = f.pixel, alongX = e.w > e.h, N = Math.max(e.w, e.h), q = alongX ? s.n - (N + 1) / 2 : (N - 1) / 2 - s.n; // left edge, in half tiles from the middle
    const first = alongX ? s.n === 0 : s.n === N - 1, last = alongX ? s.n === N - 1 : s.n === 0;
    const x0 = first ? 0 : Math.max(0, Math.round(f.ax + q * HW * p)), x1 = last ? f.sw : Math.min(f.sw, Math.round(f.ax + (q + 1) * HW * p) + 1);
    if (x1 > x0) { this.blit(ctx, { ...f, sx: x0, sw: x1 - x0, ax: f.ax - x0 }, e.sx, e.sy); this.weathering.draw(ctx, e, 0, f, s.open, [first ? 0 : x0, last ? Infinity : x1]); if (this.weather) this.weather.soak(ctx, { ...f, sx: x0, sw: x1 - x0, ax: f.ax - x0 }, e.sx, e.sy); hang(this, ctx, e, 0, f, { open: s.open, strip: [first ? 0 : x0, last ? Infinity : x1] }); }
    hangs(this, ctx, e, f, x0, x1, first, last); if (x1 > x0) this.feats.wall(ctx, e, f, { open: s.open, x0, x1 });
    if (s.n !== N - 1) return;
    if (this.weather) this.weather.shed(ctx, e, f);
    if (this.game) atGate(this, ctx, this.game, e, this.game.time + (this.weather ? this.weather.flap || 0 : 0));
    if (e.hp < e.maxHp) this.mending(ctx, e, performance.now() / 1000);
    this.burn(ctx, e); if (e.locked && e.owner === 0) this.lifts.sign(ctx, e, f.ay / f.pixel);
  }

  drawBuilding(ctx, e, view) { if (this.town.unveil(ctx, e, view) || (this.town.waves.length && this.town.turn(ctx, e, view))) return; this.house(ctx, e, view); this.town.runs(ctx, e); } // a scaffold that comes down, a new age that comes over it: js/town.js
  house(ctx, e, view) {
    const sp = this.sprites, look = e.def.line && this.game ? (e.look = this.wallLook(this.game, e)) : e.def.turns ? (e.look = e.dir ?? 1) : e.look ?? e.id;
    if (e.def.door && e.built) return; // in strips
    const now = performance.now() / 1000; let w = this.sites.get(e);
    if (!e.built) {
      this.town.building(e); if (e.type === 'farm' && this.using.field(ctx, e, true)) return; // a field that is being laid out: bare earth, never beams and bricks
      const n = sp.riseStage(e, look);
      if (n >= 0) { // the next stage comes up out of a puff of dust
        if (!w) this.sites.set(e, (w = { n, was: n, t: 0 }));
        if (n !== w.n) { w.was = w.n; w.n = n; w.t = now; this.puff(e); }
        const p = Math.min(1, (now - w.t) / 0.4), f = sp.rise(e, look, n), old = p < 1 && sp.rise(e, look, w.was);
        if (old) this.blit(ctx, old, e.sx, e.sy);
        ctx.globalAlpha = p; this.blit(ctx, f, e.sx, e.sy); ctx.globalAlpha = 1;
        return;
      }
      this.blit(ctx, sp.building('foundation' + (e.w ? (e.w > e.h ? 'x' : 'y') : e.size), e.owner), e.sx, e.sy);
      if (e.progress > 0.08 && !e.def.walkable) {
        const f = sp.building(e.type, e.owner, look, e.style), cut = Math.round(f.sh * (1 - e.progress));
        const q = f.pixel ? 1 / f.pixel : 0.5;
        ctx.globalAlpha = 0.92;
        ctx.imageSmoothingEnabled = f.pixel ? this.blend(f.pixel) : !LOOK.pixel;
        if (f.img) ctx.drawImage(f.img, f.sx, f.sy + cut, f.sw, f.sh - cut, e.sx - f.ax * q, e.sy - f.ay * q + cut * q, f.sw * q, (f.sh - cut) * q);
        ctx.imageSmoothingEnabled = !LOOK.pixel;
        ctx.globalAlpha = 1;
      }
      return;
    }
    if (e.type === 'farm' && this.using.field(ctx, e)) { this.scorch(ctx, e); return; }
    if (w && !w.done) { w.done = now; if (!(w.n >= 0 && this.town.finished(e, () => sp.rise(e, look, w.n)))) this.puff(e); else if (this.town.unveil(ctx, e, view)) return; } // the scaffolding comes down: js/town.js
    const pic = (e.type !== 'farm' && this.suffered(e, look)) || (e.pitched && sp.building(kindOf(e), e.owner, look, e.style)) || sp.building(e.lit && sp.man.buildings[e.type + '_lit'] ? e.type + '_lit' : e.dry && sp.man.buildings[e.type + '_dry'] ? e.type + '_dry' : e.type, e.owner, look, e.style);
    this.blit(ctx, e.def.line || e.def.walkable || !this.game ? pic : this.apart.solid(this.game, e, pic, now), e.sx, e.sy);
    if (e.type !== 'farm') { if (pic.img) this.weathering.draw(ctx, e, look, pic); if (this.weather) this.weather.soak(ctx, pic, e.sx, e.sy); hang(this, ctx, e, look, pic); if (this.weather) this.weather.shed(ctx, e, pic); this.hearth.draw(ctx, e, look, this.weather); } // wet by the rain, which runs off the eaves
    if (e.lit) { const t = now, top = this.sprites.tallness(e) * 0.72; smoke(ctx, e.sx, e.sy - top - 10, 1.5, t, e.id, 1); smoke(ctx, e.sx + 4, e.sy - top - 34, 1.9, t, e.id + 5, 0.8); fire(ctx, e.sx, e.sy - top, 1.35, t, e.id); } // a beacon that burns
    if (e.smokes) { const t = now; for (let n = 0; n < 1 + e.smokes * 5; n++) smoke(ctx, e.sx + 20 + n * n * 1.5, e.sy + 4 - n * 32, 1.3 + n * 0.55, t, e.id + n * 3, 1 - n * 0.12); } // the hearth of a camp: the longer it stands, the further its smoke is seen
    if (e.type === 'farm') { this.scorch(ctx, e); return; }
    const f = this.changing(e, now) && sp.building(kindOf(e), e.owner, look, e.style), was = this.harm.get(e); // the look it had a moment ago fades
    if (f) { const old = (was.was && sp.hurt(e, look, was.was)) || f; ctx.globalAlpha = 1 - (now - was.at) / 0.35; this.blit(ctx, old, e.sx, e.sy); hang(this, ctx, e, look, old, { bad: was.was }); ctx.globalAlpha = 1; }
    if (w && w.n >= 0 && !this.town.busy(e) && now - w.done < 0.45) {
      const f = sp.rise(e, look, w.n);
      if (f) { ctx.globalAlpha = 1 - (now - w.done) / 0.45; this.blit(ctx, f, e.sx, e.sy); ctx.globalAlpha = 1; }
    }
    if (!e.def.walkable) this.feats.wall(ctx, e, pic); if (e.type === 'wall') this.feats.saw(e, look, (this.harm.get(e) || {}).bad || 0);
    if ((e.type === 'tower' || e.type === 'fort') && !e.lit && !e.dry) this.men.draw(this, ctx, this.game, e, pic);
    if (e.type === 'lookout' && e.built) this.men.lookout(this, ctx, this.game, e, pic);
    if (e.hp < e.maxHp) this.mending(ctx, e, now);
    this.burn(ctx, e, pic);
  }
  // The picture of a building that has lost much of its health, or null: under two thirds battered, under one third broken.
  suffered(e, look, open) {
    const part = e.hp / e.maxHp, bad = part < 0.33 ? 2 : part < 0.66 ? 1 : 0, key = part < 0.9 && !bad;
    if (key) this.sprites.hurt(e, look, 1, open); // have it ready
    const f = bad ? this.sprites.hurt(e, look, bad, open) : null, now = performance.now() / 1000, h = this.harm.get(e);
    if (bad && !f) return null; // still loading
    if (!h) this.harm.set(e, { bad, was: bad, at: -9 });
    else if (h.bad !== bad) { if (bad > h.bad) this.puff(e); h.was = h.bad; h.bad = bad; h.at = now; }
    return f;
  }
  // Trampled and burnt patches lie over the crop, whatever its season.
  scorch(ctx, e) { const f = this.suffered(e, e.id); if (f) this.blit(ctx, f, e.sx, e.sy); this.burn(ctx, e); }
  changing(e, now) { const h = this.harm.get(e); return !!h && now - h.at < 0.35; }
  puff(e) { if (!e.def.line) this.addEffect({ type: 'cloud', x: e.x, y: e.y, life: 1.5, r: e.size * 15, tone: this.bits.tone(e), alpha: 0.8 }); }
  // A little scaffolding for as long as somebody works on the damage.
  mending(ctx, e, now) {
    let w = this.sites.get(e);
    if (!w) this.sites.set(e, (w = { done: 1 }));
    if (e.hp > w.hp) w.mend = now + 1.5;
    w.hp = e.hp;
    if (!(w.mend > now) || e.def.line || e.def.walkable) { w.mend = 0; return; }
    const f = this.sprites.mend(e);
    if (f) { ctx.globalAlpha = Math.min(1, (w.mend - now) / 0.4); this.blit(ctx, f, e.sx, e.sy); ctx.globalAlpha = 1; }
  }
  // Where many have fallen on one spot only the last few lie there as they fell: for the older ones time runs faster, to the bones and away. Returns how many seconds each is ahead. For the eye only; the game's own list is left alone.
  crowded(game) {
    const ahead = (this.ahead ||= new WeakMap()), full = new Map(), dt = Math.max(0, Math.min(0.5, game.time - (this.crowdAt ?? game.time))); this.crowdAt = game.time;
    for (let i = game.corpses.length - 1; i >= 0; i--) {
      const c = game.corpses[i], k = Math.floor(c.x / 2) * 4096 + Math.floor(c.y / 2), n = full.get(k) || 0, big = UNITS[c.type].radius;
      if (n >= 3 && c.t > 1) ahead.set(c, (ahead.get(c) || 0) + dt * (n >= 6 ? 25 : 8)); // three horses or eight men
      if (c.t + (ahead.get(c) || 0) < ROT_BONES) full.set(k, n + (big > 0.7 ? 2 : big > 0.35 ? 1 : 0.4));
    }
    return ahead;
  }
  burn(ctx, e, pic) {
    const hurt = e.hp / e.maxHp;
    if (e.type === 'farm') { // low flames in the crop
      if (hurt < 0.5) for (let k = 0, t = performance.now() / 1000; k < (hurt < 0.33 ? 4 : 2); k++) { const s = e.id * 5 + k * 3, x = e.sx + Math.sin(s * 2.4) * 44, y = e.sy + Math.sin(s * 1.3) * 18; smoke(ctx, x, y - 4, 0.7, t, s, 0.6); fire(ctx, x, y, 0.55, t, s); }
      return;
    }
    if (hurt < 0.66 && !e.def.walkable) { // smoke first, then one fire after the other; each stays where it has caught and grows there
      const t = performance.now() / 1000, spots = this.sprites.fires(e, e.def.line ? 0 : e.look ?? e.id) || [[0, -this.sprites.tallness(e) * 0.6, 0.8]], wet = 1 + 0.3 * (this.weather?.rain || 0); // a fire in the rain smokes more
      const age = e.style || this.sprites.ages[e.owner] || 1, bare = masonry(e, age) && age > 2, stakes = masonry(e, age) && age === 2; // bare stone smokes where it was struck, but nothing burns there; on the wall of brick only the stakes do
      const on = (bare ? [] : stakes ? (e.look > 15 ? [] /* torn off there */ : spots.slice(1, 2)) : spots.slice(0, e.def.line ? 1 : 5)).map(([x, y, size], k) => ({ x: e.sx + x, y: e.sy + y, size: size * doused(e, k), s: e.id * 7 + k * 3, k, grow: (CATCH[k] - hurt) / 0.14 })).filter((f) => f.grow > 0);
      if (!e.def.line) this.burning.set(e.x + ',' + e.y, { spots, n: on.length }); // its ruin burns on below the same places
      if (!e.def.line && this.more.house(ctx, e, spots, on, pic, wet)) return; // js/moments.js
      if (!on.length) smoke(ctx, e.sx + spots[0][0], e.sy + spots[0][1], 0.7 * wet, t, e.id * 7, 0.65);
      for (const f of on.sort((a, b) => a.y - b.y)) { const g = Math.min(1, f.grow); smoke(ctx, f.x, f.y - 12 - 10 * g, (0.75 + 0.55 * g) * f.size * wet, t, f.s, 0.7 + 0.3 * g); holeFire(ctx, f.x, f.y, f.size, g, t, f.s); }
    }
  }

  // How much larger the names over the land are than as written below: as the stone round the land, but never less than 1.15 times. At 1280 by 720 that stone stays at its smallest and they were hard to read there; from 1920 by 1080 on they are as they were.
  get wordy() { return Math.max(1.15, this.grown || 1); }
  // A name in our own letters with a dark edge, no tablet: over a ring on the land and on the small map. It stays between left and right.
  word(ctx, name, x, y, size, line, bad, left, right) { // line: how wide the dark edge is
    ctx.save(); ctx.font = `600 ${size}px "Bharat Text", sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    const w = ctx.measureText(name).width / 2 + 2; x = Math.max(left + w, Math.min(right - w, x)); ctx.lineWidth = line; ctx.strokeStyle = 'rgba(18,12,8,0.85)'; ctx.strokeText(name, x, y); ctx.fillStyle = bad ? hue('#ffb39a') : '#fff3d6'; ctx.fillText(name, x, y); ctx.restore();
  }
  // The names on the small map stand over, under or beside their rings, where no other name and no other ring is; one that finds no room is left out, for the land shows it too.
  placeNames(ctx, names, rings = names) {
    const rim = rings.map(([, x, y, rx, ry]) => Array.from({ length: 40 }, (_, k) => [x + Math.cos(k * Math.PI / 20) * rx, y + Math.sin(k * Math.PI / 20) * ry])), took = []; // the line of each ring, point by point: a word may stand inside a great ring, but no line goes through it
    const hits = (a) => rim.reduce((n, r) => n + (r.some(([x, y]) => x > a[0] && x < a[2] && y > a[1] && y < a[3]) ? 1 : 0), 0) + took.reduce((n, b) => n + (a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1] ? 3 : 0), 0);
    const size = Math.round(13 * Math.max(1, (this.grown || 1) * 0.9)), up = size * 0.64; // 13 on the small map of 1280 by 720, 15 at 1920, 20 at 2560: the small map grows as well
    ctx.save(); ctx.font = `600 ${size}px "Bharat Text", sans-serif`;
    const said = []; for (const [q, x, y, rx, ry] of names) { if (said.some(([t, a, b]) => t === q.name && Math.hypot(a - x, b - y) < 48)) continue; // one word for rings of the same name that lie close together
      const w = ctx.measureText(q.name).width / 2 + 2; let best = null;
      // always right beside its ring: a word farther off is taken for the place itself
      for (const [cx, cy] of [[x, y - ry - up], [x, y + ry + up], [x + rx + w + 1, y], [x - rx - w - 1, y], [x + rx + w, y + 2 * up], [x - rx - w, y + 2 * up], [x + rx + w, y - 2 * up], [x - rx - w, y - 2 * up], ...[0.5, -0.5, 0.9, -0.9].flatMap((k) => [[x + k * w, y - ry - up], [x + k * w, y + ry + up]])]) { const X = Math.max(2 + w, Math.min(this.mw - 2 - w, cx)); if (cy < up + 1 || cy > this.mh - up - 1) continue; const n = hits([X - w, cy - up, X + w, cy + up]); if (!best || n < best[0]) best = [n, X, cy, w]; }
      if (best && best[0] < 2) { said.push([q.name, x, y]); this.word(ctx, q.name, best[1], best[2], size, 3, q.bad, 2, this.mw - 2); took.push([best[1] - best[3], best[2] - up, best[1] + best[3], best[2] + up]); } }
    ctx.restore();
  }
  // What the row of wall under the pointer would cost, beside its far end.
  priceTag(ctx, game, pl) {
    const { n, cost } = pl.plan;
    this.tag(ctx, game, n ? n + (n > 1 ? ' pieces: ' : ' piece: ') : 'Nothing to build here', n ? Object.entries(cost) : [], pl.b[0] + 0.5, pl.b[1] + 0.5, !n);
  }
  // Why the building in the hand cannot stand where it is held, in words, or null. Wood and rock in the middle of seen land (told) are named, not called unknown.
  refusal(game, pl) { return !pl.ok ? game.whyNot(0, pl.type, pl.tx, pl.ty, this.told) : game.canAfford(0, game.costFor(0, pl.type)) ? null : 'Not enough ' + resWord(game.missing(0, game.costFor(0, pl.type))); }
  // Words, and goods with their pictures, on a small tablet over a place of the map.
  tag(ctx, game, head, goods, tx, ty, bad) {
    const big = this.grown || 1, [x, y] = this.project(tx, ty).map((v) => v / big), vw = this.vw / big, vh = this.vh / big, poor = goods.some(([k, v]) => game.players[0].res[k] < v);
    const slab = this.bits.art('tablet' + (this.sprites.ages[0] || 1) + '.webp');
    if (!slab) return;
    ctx.save(); ctx.scale(big, big); // as large as the stone round the land (app.fit in js/main.js)
    ctx.font = '600 15px "Bharat Text", sans-serif'; ctx.textBaseline = 'middle'; ctx.imageSmoothingEnabled = true;
    const wide = (t) => ctx.measureText(t).width, pad = goods.length ? 15 : 20, w = Math.max(70, goods.reduce((q, [, v]) => q + wide(v) + 26, wide(head) + (goods.length ? 28 : 40)));
    const px = Math.max(4, Math.min(vw - w - 4, x - w / 2)), low = vh - (this.padBottom || 0) / big - 96, top = Math.max((this.padTop || 0) / big + 10, Math.min(low, y - 66 * this.cam.zoom / big - 36)), py = free(this.papers || [], px * big, top * big, w * big, 42 * big, low * big) / big; // never under a message: it goes below it
    for (let at = 13; at < w - 13; at += 50) for (const [sy, sh, dy, dh] of [[0, 26, 0, 13], [26, 100, 13, 16], [126, 26, 29, 13]]) { const n = Math.min(50, w - 13 - at); ctx.drawImage(slab, 26, sy, n * 2, sh, px + at, py + dy, n, dh); }
    for (const [sx, dx] of [[0, 0], [126, w - 13]]) for (const [sy, sh, dy, dh] of [[0, 26, 0, 13], [26, 100, 13, 16], [126, 26, 29, 13]]) ctx.drawImage(slab, sx, sy, 26, sh, px + dx, py + dy, 13, dh); // a small tablet
    ctx.fillStyle = bad ? hue('#ff9d78') : '#f6dfb8'; ctx.fillText(head, px + pad, py + 21.5);
    let at = px + pad + wide(head);
    for (const [k, v] of goods) {
      const icon = this.bits.art(`g_${k}_s.webp`); ctx.fillStyle = poor && game.players[0].res[k] < v ? hue('#ff9d78') : '#f6dfb8'; ctx.fillText(v, at, py + 21.5); at += wide(v) + 2;
      if (icon) ctx.drawImage(icon, at, py + 11, 20, 20); at += 24;
    }
    ctx.restore();
  }

  ablaze(ctx, e) { // blaze: 0 to 1
    const t = performance.now() / 1000;
    for (let k = 0; k < 1 + e.blaze * 3; k++) { const x = e.sx + [0, -20, 17, -4][k], y = e.sy + [-16, -4, 2, -34][k]; smoke(ctx, x, y - 14, 0.8 + e.blaze, t, e.id + k * 5, 0.5 + e.blaze / 2); fire(ctx, x, y, 0.45 + 0.6 * e.blaze, t, e.id + k * 3); }
    ctx.globalAlpha = 1;
  }

  drawRuin(ctx, r) {
    if (r.heap) { this.feats.spill(ctx, r.heap, Math.max(0, Math.min(1, 1 - (r.heap.t - RUIN_FADE) / (RUIN_GONE - RUIN_FADE)))); return; }
    const old = r.t > RUIN_FADE ? Math.max(0, 1 - (r.t - RUIN_FADE) / (RUIN_GONE - RUIN_FADE)) : 1; this.more.black(ctx, r, old); if (masonry(r) ? this.feats.wallFalls(ctx, r, old) : this.feats.falling(ctx, r)) return;
    const f = this.sprites.ruin(r);
    if (!f) { // a tent or a cart leaves no walls, only a black place in the grass; a heap of sandbags leaves nothing
      if (r.type !== 'camp' && r.type !== 'wagon') return; const w = r.size * 20, a = 0.5 * Math.min(1, r.t) * Math.max(0, Math.min(1, (RUIN_GONE - r.t) / 12));
      ctx.save(); ctx.translate(r.sx, r.sy); ctx.scale(1, 0.5); const q = ctx.createRadialGradient(0, 0, w * 0.2, 0, 0, w); q.addColorStop(0, `rgba(24,18,14,${a})`); q.addColorStop(0.6, `rgba(30,24,18,${a * 0.7})`); q.addColorStop(1, 'rgba(30,24,18,0)'); ctx.fillStyle = q; ctx.fillRect(-w, -w, w * 2, w * 2); ctx.restore(); return;
    }
    const left = ctx.globalAlpha = r.t > RUIN_FADE ? Math.max(0, 1 - (r.t - RUIN_FADE) / (RUIN_GONE - RUIN_FADE)) : 1;
    this.blit(ctx, f, r.sx, r.sy);
    this.weathering.ruin(ctx, r, left);
    ctx.globalAlpha = 1;
  }

  // Its fires come down with it (js/marks.js): u is 0 as long as it stands and 1 when they lie on the heap, where drawEmbers goes on.
  fallFire(ctx, r, u) {
    const was = this.burning.get(r.x + ',' + r.y), t = performance.now() / 1000; if (!was || r.type === 'farm') return;
    for (let k = 0; k < was.n && k < was.spots.length; k++) { const [a, b, size] = was.spots[k], s = r.look * 5 + k * 3, x = a + (Math.max(-r.size * 15, Math.min(r.size * 15, a)) - a) * u, y = b + (Math.sin(s * 1.3) * r.size * 7 - 3 - b) * u; smoke(ctx, r.sx + x, r.sy + y - 8, 1.1 * size, t, s, 0.85); const z = /^gate_/.test(r.type) && r.age > 1 ? size * (1 - u) /* the stones put it out */ : size + (1 - size) * u; if (z > 0.08) fire(ctx, r.sx + x, r.sy + y, z, t, s); }
  }
  // The heap burns out, then only smoulders.
  drawEmbers(ctx, r) {
    if (/^(bags|trench)/.test(r.type) || masonry(r)) return; // brick and stone do not burn
    if (r.type === 'camp' || kindOf(r) !== r.type) { const t = performance.now() / 1000, left = 1 - r.t / 12; for (const [x, y, z] of [[-13, 2, 0.7], [9, -4, 0.8], [2, 8, 0.6]]) { if (r.t < 24) smoke(ctx, r.sx + x, r.sy + y - 4, 0.6, t, r.look + x, 0.6 * (1 - r.t / 24), r.t < 10 ? 'smoke' : 'ash'); if (left > 0) fire(ctx, r.sx + x, r.sy + y, z * (0.35 + 0.65 * left), t, r.look + x); } return; } // canvas burns down on the spot
    const t = performance.now() / 1000, was = this.burning.get(r.x + ',' + r.y), cold = r.type === 'wall' || (/^gate_/.test(r.type) && r.age > 1) /* walls, and gates of brick and stone: only the wood among it smoulders */, n = cold ? 1 : Math.max(1 + r.size, was ? was.n : 0); this.more.ribs(ctx, r, r.t > RUIN_FADE ? Math.max(0, 1 - (r.t - RUIN_FADE) / (RUIN_GONE - RUIN_FADE)) : 1);
    for (let k = 0; k < n; k++) {
      const s = r.look * 5 + k * 3, at = !cold && was && k < was.n && was.spots[k], long = r.w && r.w !== r.h, q = Math.sin(s * 2.4) * (cold ? 0.7 : 1.6) /* along a gate */, x = r.sx + (at ? Math.max(-r.size * 15, Math.min(r.size * 15, at[0])) : long ? (r.w > r.h ? q : -q) * HW : Math.sin(s * 2.4) * r.size * (r.type === 'farm' ? 11 : 17)), y = r.sy + (long ? q * HH : Math.sin(s * 1.3) * r.size * 7) - 3, left = 1 - r.t / (10 + 8 * Math.abs(Math.sin(s)));
      if (r.t < 28) smoke(ctx, x, y - 4, 0.8, t, s, 0.75 * (1 - r.t / 28), r.t < 14 ? 'smoke' : 'ash');
      if (left > 0 && !cold) fire(ctx, x, y, (0.35 + 0.65 * left) * (r.type === 'farm' ? 0.55 : 1), t, s);
    }
  }

  // Rock, water and thick wood that nobody can enter, with seen land all round: no black hole stays in the middle of it.
  round(map, explored) {
    const N = this.N, told = new Uint8Array(N * N), done = new Uint8Array(N * N), trees = this.closed && this.closed.map === map ? this.closed.set : (this.closed = { map, set: map.nodes.reduce((s, o) => { if (o.type === 'tree') s[o.j * N + o.i] = 1; return s; }, new Uint8Array(N * N)) }).set;
    const shut = (k) => (map.steep && map.steep[k]) || (map.out && map.out[k]) || map.terrain[k] === T_WATER || trees[k];
    for (let s = 0; s < N * N; s++) {
      if (done[s] || explored[s] || !shut(s)) continue;
      const list = [s]; let sound = true, within = 0; done[s] = 1;
      for (let n = 0; n < list.length; n++) {
        const k = list[n], i = k % N; if (!(map.out && map.out[k])) within++;
        for (const q of [i ? k - 1 : -1, i < N - 1 ? k + 1 : -1, k - N, k + N]) { if (q < 0 || q >= N * N || explored[q] || done[q]) continue; if (!shut(q)) { sound = false; continue; } done[q] = 1; list.push(q); }
      }
      if (sound && within < 400) for (const k of list) told[k] = 1;
    }
    return told;
  }

  updateFog(game) {
    this.fogVersion = game.fogVersion;
    const N = this.N, p = game.players[0], OUT = 52; // land known but out of sight: only a light veil, so that the land is bright everywhere (the owner, 29 December)
    const id = this.fogCtx.createImageData(N, N), d = id.data;
    const B = this.fogRoom && this.fogRoom.N === N ? this.fogRoom : (this.fogRoom = { N, a: new Float32Array(N * N), none: new Float32Array(N * N), dim: new Float32Array(N * N), row: new Float32Array(N * N), rowW: new Float32Array(N * N) }), { a, none, dim, row, rowW } = B; // four times a second: always the same room
    let seen = 0; for (let n = 0; n < N * N; n++) seen += p.explored[n]; // what has been seen stays seen: only when there is more of it can another hole have been closed (and once in ten seconds, for the sake of bridges)
    const R = this.rounded, told = this.told = R && R.map === game.map && R.seen === seen && R.ex === p.explored && performance.now() - R.at < 10000 ? R.told : this.round(game.map, p.explored); if (!R || R.told !== told) this.rounded = { map: game.map, ex: p.explored, seen, told, at: performance.now() };
    for (let n = 0; n < N * N; n++) { const q = game.map.near[n]; a[n] = p.visible[q] ? 0 : p.explored[q] || told[q] ? OUT : 255; } // beyond the edge as at the edge
    // The edge is soft on the seen side only, over two tiles: ground nobody has seen is dark, for nothing can be built there. dim: how light the seen tiles near by are; dark: how much unseen land is near.
    // (1 4 6 4 1 along the rows, then the same down the columns, written out so that a very wide land costs little; at the edge of the land the last tile counts for those beyond it)
    for (let k = 0; k < N * N; k++) { none[k] = a[k] === 255 ? 1 : 0; dim[k] = none[k] ? 0 : a[k]; }
    for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++, k++) {
      const p = i > 0 ? k - 1 : k, pp = i > 1 ? k - 2 : p, q = i < N - 1 ? k + 1 : k, qq = i < N - 2 ? k + 2 : q;
      row[k] = (none[pp] + 4 * none[p] + 6 * none[k] + 4 * none[q] + none[qq]) / 16; rowW[k] = (dim[pp] + 4 * dim[p] + 6 * dim[k] + 4 * dim[q] + dim[qq]) / 16;
    }
    for (let j = 0, k = 0; j < N; j++) for (let i = 0; i < N; i++, k++) {
      const p = j > 0 ? k - N : k, pp = j > 1 ? k - 2 * N : p, q = j < N - 1 ? k + N : k, qq = j < N - 2 ? k + 2 * N : q;
      const dark = none[k] ? 1 : (row[pp] + 4 * row[p] + 6 * row[k] + 4 * row[q] + row[qq]) / 16, light = dark < 1 ? Math.min(OUT, (rowW[pp] + 4 * rowW[p] + 6 * rowW[k] + 4 * rowW[q] + rowW[qq]) / 16 / (1 - dark)) : 0, t = Math.min(1, dark * 2.2);
      d[k * 4] = 8; d[k * 4 + 1] = 10; d[k * 4 + 2] = 8; d[k * 4 + 3] = light + (255 - light) * t;
    }
    this.fogCtx.fillStyle = 'rgb(8,10,8)'; this.fogCtx.fillRect(0, 0, N + 4, N + 4); this.fogCtx.putImageData(id, 2, 2);
  }

  // ---------------------------------------------------------------- minimap
  miniScale() { const { W, H } = this.land; return [this.mw / (2 * W), this.mh / (2 * H)]; }
  // The colours of its tiles are reckoned a few rows in every frame (rows: how many; the whole land once in a fifth of a second), so that a very wide land costs no more at a time.
  miniRows(game, rows) {
    const N = this.N, map = game.map, p = game.players[0], fresh = !this.miniData || this.miniData.map !== map || this.miniData.N !== N;
    if (fresh) this.miniData = { map, N, id: this.miniBase.getContext('2d').createImageData(N, N), row: 0 };
    const M = this.miniData, d = M.id.data, from = fresh ? 0 : M.row, to = fresh ? N : Math.min(N, from + rows); M.row = to >= N ? 0 : to;
    const col = { [T_GRASS]: [112, 148, 62], [T_DIRT]: [206, 172, 112], [T_WATER]: [30, 108, 136], [T_FORD]: [132, 170, 156] };
    const wood = [42, 88, 36], rock = [146, 122, 92], dust = map.land.soil ? col[T_DIRT].map((v, m) => v * map.land.soil[m]) : col[T_DIRT], half = [0, 0, 0];
    for (let q = from * N; q < to * N; q++) {
      const n = map.near[q], t = map.deck && map.deck[n] ? T_DIRT : map.terrain[n];
      let c = t === T_DIRT ? dust : col[t], f = t === T_WATER ? 1 : 0.94 + (map.variant[n] % 8) * 0.017; // a little unevenness, as in painted land
      if (!p.explored[n] && !(this.told && this.told[n])) { d[q * 4 + 3] = 0; continue; } // the bare cloth shows
      {
        const occ = map.occ[n], hill = map.steep && t !== T_WATER && t !== T_FORD; // real country: js/lands.js
        if (hill && map.steep[n]) c = rock; else if (hill && map.relief[n] > 0.4) { for (let m = 0; m < 3; m++) half[m] = (c[m] + rock[m]) / 2; c = half; }
        if (map.land.track && map.land.track[n] && t !== T_FORD) c = [240, 214, 158]; else if (map.deck && map.deck[n]) c = [226, 206, 176]; // the high road of an open match, as far as it is known
        if (occ) { const e = game.byId.get(occ); if (e && e.type === 'tree') c = hill && map.steep[n] ? [98, 100, 62] : wood; }
        if (hill) f *= 1 + (map.shade[n] - 1) * 1.7; // light and shadow of the hills
        if (!p.visible[n]) f *= 0.68;
      }
      d[q * 4] = c[0] * f; d[q * 4 + 1] = c[1] * f; d[q * 4 + 2] = c[2] * f; d[q * 4 + 3] = 235;
    }
  }
  drawMinimap(game, view) {
    const ctx = this.mctx, N = this.N, map = game.map, p = game.players[0], bits = this.bits;
    if (!this.miniData || this.miniData.map !== map || this.miniData.N !== N) this.miniRows(game, N);
    this.miniBase.getContext('2d').putImageData(this.miniData.id, 0, 0);
    const [kx, ky] = this.miniScale(), dpr = this.dpr, cx = this.mw / 2, top = this.mh / 2 - N * ky, at = (e) => [cx + (e.x - e.y) * kx, top + (e.x + e.y) * ky];
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.mini.width, this.mini.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    const cloth = bits.art('cloth');
    if (cloth) ctx.drawImage(cloth, 0, 0, this.mw, this.mh);
    ctx.setTransform(dpr * kx, dpr * ky, -dpr * kx, dpr * ky, dpr * cx, dpr * top);
    ctx.drawImage(this.miniBase, 0, 0);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (!bits.cells) return;
    // Plain marks, read at a glance: goods small, buildings square, people round, each side in its own colour, a star for a wonder.
    const u = Math.max(0.8, Math.min(1.5, this.mw / 260));
    const goods = { berry: '#ff9a2e', stone: '#f4efe2', iron: '#ffd23e', shoal: '#7fe3ff' };
    for (const e of game.ents) {
      if (e.kind !== 'node' || !goods[e.type] || !p.explored[Math.floor(e.y) * N + Math.floor(e.x)]) continue;
      const [x, y] = at(e); ctx.fillStyle = goods[e.type]; ctx.fillRect(x - u * 0.6, y - u * 0.6, u * 1.2, u * 1.2);
    }
    const seen = game.ents.filter((e) => (e.owner >= 0 || e.def.inn) && !e.dead && !e.housed && (e.kind === 'unit' || e.kind === 'building') && game.shown(e));
    for (const pass of ['building', 'unit']) for (const edge of [true, false]) for (const e of seen) { // the dark edge of all first, so that crowds stay one shape
      if (e.kind !== pass || e.def.sacred || (edge && e.def.line)) continue;
      const [x, y] = at(e), r = u * (pass === 'unit' ? e.def.hero ? 2.3 : 1.5 : e.type === 'town' ? 3.4 : e.def.line ? 0.9 : e.def.walkable ? 1.3 : 2.2) + (edge ? 0.8 : 0);
      ctx.fillStyle = edge ? '#120c08' : view && view.selected.has(e.id) ? '#ffffff' : e.def.inn ? (e.keeper >= 0 ? PLAYERS[e.keeper].color : '#c9b48c') : e.kind === 'building' && e.fled ? '#c9b48c' : PLAYERS[e.owner].color; // a village or camp that nobody fights for is clay, no army
      const side = e.def.inn ? e.keeper : e.owner;
      if (EYES.on && side > 0) { if (e.def.line) { if ((Math.floor(e.x) + Math.floor(e.y)) % 2) ctx.fillRect(x - r, y - r, r * 2, r * 2); continue; } if (!(e.kind === 'building' && e.fled) && sign(ctx, side, x, y, pass === 'unit' ? r + u * 0.35 : r + u * 0.15)) continue; } // clear colours: each side has its own shape as well, and its walls are broken lines
      if (pass === 'unit') { ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); } else ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    // the circles a battle draws on the ground (its goals, how far a sound carries) are on the small map too: white, an enemy's or a bad one red
    const names = [], rings = []; if (game.mission && game.mission.rings) for (const q of game.mission.rings(game)) { if (q.small) continue; const [x, y] = at(q), rx = q.r * 1.414 * kx, ry = q.r * 1.414 * ky; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, 7); ctx.lineWidth = 2.6; ctx.strokeStyle = 'rgba(18,12,8,0.75)'; ctx.stroke(); ctx.lineWidth = 1.2; ctx.strokeStyle = q.bad ? hue('#ff6a55') : '#ffffff'; ctx.stroke(); rings.push([q, x, y, rx, ry]); if (q.name) names.push(rings.at(-1)); }
    for (const e of seen) if (e.def.sacred) {
      const [x, y] = at(e);
      ctx.beginPath(); for (let n = 0; n < 10; n++) { const r = u * (n % 2 ? 2.7 : 6.2), a = (n * Math.PI) / 5; ctx.lineTo(x + Math.sin(a) * r, y - Math.cos(a) * r); } ctx.closePath();
      ctx.lineWidth = 2.4; ctx.strokeStyle = PLAYERS[e.owner].color; ctx.stroke(); ctx.fillStyle = '#ffffff'; ctx.fill();
    }
    // what the player sees now, inside a gold wire
    const [ax, ay] = this.pick(0, 0), [zx, zy] = this.pick(this.vw, this.vh), fx = cx + (ax - ay) * kx, fy = top + (ax + ay) * ky;
    bits.frame(ctx, fx, fy, cx + (zx - zy) * kx - fx, top + (zx + zy) * ky - fy, 'wire');
    for (const pg of this.pings) { pg.t += 0.2; const long = pg.stay > 4; if (long && pg.t > 4 && Math.floor(pg.t * 2.5) % 3 === 2) continue; const f = bits.metal('m_ping', Math.floor(pg.t * 5) % 4, pg.color), [x, y] = at(pg), q = u * (long ? 0.85 : 0.55); ctx.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, x - f.sw * q / 2, y - f.sh * q / 2, f.sw * q, f.sh * q); }
    if (names.length) this.placeNames(ctx, names, rings); // above the wire and the marks: they would cut through the letters
    this.pings = this.pings.filter((pg) => pg.t < (pg.stay || 4));
  }
  // minimap CSS px -> world tile coordinates
  miniPick(px, py) {
    const [kx, ky] = this.miniScale(), u = (px - this.mw / 2) / kx, v = (py - this.mh / 2) / ky + this.N;
    return [(v + u) / 2, (v - u) / 2];
  }
}
