// Mouse, touch and keyboard. Turns gestures into selections and game commands.
import { ACCESS } from './access.js';
import { cmdTend } from './healing.js';
import { isMart, route } from './trade.js';
import { touches } from './boatview.js';
import { flora } from './flora.js';
import { courtOf, yardAt } from './court.js';
import { shoalAt } from './dock.js';
import { fishWord } from './dockview.js';
import { enter } from './pause.js';
import { given } from './keys.js';
import { BUILDINGS, takes, nameOf } from './data.js';
import { FORMS, formOf, placesAt, fresh, storm } from './orders.js';
import { beside, fieldsRound, share } from './lanes.js';

const ORDER_KEYS = { e: 'stance:ward', r: 'roam', g: 'guard', t: 'patrol', z: 'lie', m: 'pace', n: 'form:', f: 'front:on' }; for (const [k, f] of Object.entries(FORMS)) ORDER_KEYS[f.key] = 'form:' + k; // the keys of the army's orders (js/ui.js shows them)


export const MOST = 200; // so many people can be chosen and sent at once
export class Input {
  constructor(app) {
    this.app = app;
    this.canvas = app.renderer.canvas;
    this.pointers = new Map();
    this.keys = new Set();
    this.lastTap = { t: 0, id: 0 };
    this.pinch = null;
    this.shift = false;
    const c = this.canvas;
    c.addEventListener('pointerdown', (e) => this.down(e));
    c.addEventListener('pointermove', (e) => this.move(e));
    c.addEventListener('pointerup', (e) => this.up(e));
    c.addEventListener('pointercancel', (e) => this.cancel(e));
    window.addEventListener('contextmenu', (e) => { if (this.game) e.preventDefault(); }); // a box may end over the bars
    c.addEventListener('wheel', (e) => {
      e.preventDefault();
      const r = c.getBoundingClientRect();
      app.renderer.zoomBy(e.clientX - r.left, e.clientY - r.top, Math.exp(-(e.deltaMode ? e.deltaY * 33 : e.deltaY) * 0.0015));
    }, { passive: false });
    window.addEventListener('keydown', (e) => this.keydown(e));
    window.addEventListener('keyup', (e) => { if (e.key === 'Alt') e.preventDefault(); this.keys.delete(given(e)); this.keys.delete(e.key.toLowerCase()); this.shift = e.shiftKey; this.ctrl = e.ctrlKey || e.metaKey; if (e.key === 'Shift') this.replan(); });
    window.addEventListener('blur', () => { this.keys.clear(); this.shift = this.ctrl = false; this.edge = null; });
    // the pointer at the edge of the window moves the view, as in every such game
    window.addEventListener('pointermove', (e) => { this.edge = e.pointerType === 'mouse' ? [e.clientX, e.clientY] : null; });
    document.documentElement.addEventListener('pointerleave', () => { this.edge = null; });
    const mini = app.renderer.mini;
    const jump = (e) => {
      const r = mini.getBoundingClientRect();
      const [x, y] = app.renderer.miniPick(e.clientX - r.left, e.clientY - r.top);
      app.renderer.centerOn(x, y);
    };
    mini.addEventListener('contextmenu', (e) => e.preventDefault());
    mini.addEventListener('pointerdown', (e) => { // the right button sends the chosen people there, and so does a click while a march or a gathering point is being chosen
      const v = this.view, send = e.pointerType === 'mouse' && e.button === 2;
      if (e.button > 0 && !send) return;
      if (send || v.amove || v.gather) {
        if (!this.game || app.paused) return;
        const r = mini.getBoundingClientRect(), [x, y] = app.renderer.miniPick(e.clientX - r.left, e.clientY - r.top), i = Math.floor(x), j = Math.floor(y);
        const e0 = this.game.map.inside(i, j) && this.game.byId.get(this.game.map.occ[this.game.map.idx(i, j)]), foe = e0 && e0.owner >= 0 && this.game.foe(0, e0.owner) && this.game.shown(e0) ? e0 : null;
        this.command(...app.renderer.project(x, y), foe); v.gather = false; app.ui.dirty = true;
        return;
      }
      mini.setPointerCapture(e.pointerId); this.miniDrag = true; jump(e); });
    mini.addEventListener('pointermove', (e) => { if (this.miniDrag) jump(e); });
    mini.addEventListener('pointerup', () => { this.miniDrag = false; });
    mini.addEventListener('pointercancel', () => { this.miniDrag = false; });
  }

  get game() { return this.app.game; }
  get view() { return this.app.view; }
  pos(e) {
    const r = this.canvas.getBoundingClientRect();
    return [e.clientX - r.left, e.clientY - r.top];
  }

  // ---------------------------------------------------------------- picking
  entityAt(px, py, touch, but) { // but: whom to look past
    const g = this.game, R = this.app.renderer, z = R.cam.zoom, pad = touch ? 10 : 3;
    let best = null, by = -1e9, edge = null, off = 1; // edge: who is only brushed at his side; whoever has his body under the pointer goes before him, even if he stands further back
    for (const e of g.ents) {
      if (e.kind !== 'unit' || e.dead || !g.shown(e) || (but && but(e))) continue;
      const [sx, sy] = R.project(e.x, e.y);
      if (e.def.boat) { const [wx, wy] = R.pick(px, py); if (touches(e, wx, wy, touch ? 0.35 : 0.15) && sy > by) { by = sy; best = e; } continue; }
      const w = (e.def.great ? e.def.wide * 0.42 : 9 + e.def.radius * 24) * z + pad, // of a great siege machine its whole body
         h = this.app.sprites.unitTop(e.type) * z;
      const d = Math.abs(px - sx) / w; if (!(d <= 1 && py >= sy - h - pad && py <= sy + (e.def.great ? 18 : 8) * z + pad)) continue; // (said this way round: as long as the pointer has no place yet, nobody is under it)
      if (e.def.great || d <= 0.6) { if (sy > by) { by = sy; best = e; } } else if (d < off || !edge) { off = d; edge = e; }
    }
    if (best || edge) return best || edge;
    for (const e of g.ents) { // deer and sheep (js/herds.js). The other animals are only a picture: nobody can choose or harm them
      if (e.kind !== 'beast' || e.dead || !g.shown(e)) continue;
      const [sx, sy] = R.project(e.x, e.y), h = e.body ? 16 : e.def.family === 'deer' ? 46 : 32;
      if (Math.abs(px - sx) <= 19 * z + pad && py >= sy - h * z - pad && py <= sy + 7 * z + pad && sy > by) { by = sy; best = e; }
    }
    if (best) return best; const fish = shoalAt(g, ...R.pick(px, py)); if (fish) return fish;
    for (let dy = 240; dy >= 0; dy -= 12) { // roofs and treetops rise above the ground they stand on
      const [wx, wy] = R.pick(px, py + dy * z);
      const i = Math.floor(wx), j = Math.floor(wy);
      if (!g.map.inside(i, j)) continue;
      const e = g.byId.get(g.map.occ[g.map.idx(i, j)]);
      if (!e) { const m = flora(g.map).marks.find((o) => o.holy && Math.floor(o.x) === i && Math.floor(o.y) === j); if (m && dy <= this.app.sprites.man.nodes[m.name].ay * 0.4) return null; continue; } // an old holy tree: nobody chooses it, nor what stands behind it
      if (e.dead || !g.shown(e)) continue;
      let tall = 8;
      if (e.kind === 'node') tall = this.app.sprites.tallness(e) * 0.8;
      else if (e.built && !e.def.walkable) tall = this.app.sprites.tallness(e) - e.size * 9;
      if (dy <= tall) return e;
    }
    return this.peep(px, py);
  }
  // A click on bare ground a few pixels beside one of our own people is meant for him: he walks while the hand comes down. Only for choosing, never for an order.
  beside(px, py) {
    const R = this.app.renderer, z = R.cam.zoom; let best = null, low = 8;
    for (const e of this.game.ents) { if (e.kind !== 'unit' || e.owner !== 0 || e.dead || e.housed || e.def.boat || e.def.great || !this.game.shown(e)) continue; const [sx, sy] = R.project(e.x, e.y), w = (9 + e.def.radius * 24) * z + 3, h = this.app.sprites.unitTop(e.type) * z + 3, d = Math.hypot(Math.max(0, Math.abs(px - sx) - w), Math.max(0, sy - h - py, py - sy - 8 * z - 3)); if (d < low) { low = d; best = e; } }
    return best;
  }
  // Rocks, gold and fruit that look out over a roof: only their upper edge is seen, and that must be enough for a click.
  peep(px, py) {
    const g = this.game, R = this.app.renderer, z = R.cam.zoom, [wx, wy] = R.pick(px, py), i = Math.floor(wx), j = Math.floor(wy); let best = null, low = 1e9;
    for (let y = j; y < j + 4; y++) for (let x = i; x < i + 4; x++) {
      const e = g.map.inside(x, y) && g.byId.get(g.map.occ[g.map.idx(x, y)]); if (!e || e.kind !== 'node' || e.res === 'wood' || e.dead || !g.shown(e)) continue;
      const [sx, sy] = R.project(e.x, e.y), d = Math.abs(px - sx); if (d <= 26 * z && py >= sy - this.app.sprites.tallness(e) * z - 3 && py <= sy && d < low) { low = d; best = e; }
    }
    return best;
  }
  // An old pipal, banyan or khejri under the pointer: its name
  holy(px, py) {
    const R = this.app.renderer, z = R.cam.zoom, g = this.game, m = flora(g.map).marks.find((o) => { if (!o.holy || !g.exploredAt(o.x, o.y)) return false; const [x, y] = R.project(o.x, o.y), f = this.app.sprites.man.nodes[o.name], h = f ? f.ay * 0.4 : 60; return Math.abs(px - x) < h * 0.55 * z && py > y - h * z && py < y + 12 * z; });
    return m && (/banyan/.test(m.name) ? 'banyan' : /peepal/.test(m.name) ? 'pipal' : 'khejri');
  }
  // A house of the villages in the wide country (js/flora.js): it looks like a house of the first age and is nobody's.
  hut(px, py) {
    const R = this.app.renderer, z = R.cam.zoom, g = this.game;
    return flora(g.map).marks.some((m) => { if (m.name !== 'hut' || !g.exploredAt(m.x, m.y)) return false; const [x, y] = R.project(m.x, m.y); return Math.abs(px - x) < 42 * z && py > y - 78 * z && py < y + 24 * z; });
  }
  // A stack of straw (js/flora.js) looks like food and is none.
  straw(px, py) {
    const R = this.app.renderer, z = R.cam.zoom, g = this.game;
    return flora(g.map).marks.some((m) => { if (m.name !== 'haystack' || !g.exploredAt(m.x, m.y) || g.map.occ[g.map.idx(Math.floor(m.x), Math.floor(m.y))]) return false; const [x, y] = R.project(m.x, m.y); return Math.abs(px - x) < 30 * z && py > y - 52 * z && py < y + 14 * z; });
  }
  // Somebody a battle turns on (prize: the kings of the forest; 2: a cannon to be taken) is small and stands in a crowd: an order close beside him is meant for him.
  prize(px, py) {
    const R = this.app.renderer, z = R.cam.zoom; let best = null, low = 46 * Math.max(0.8, z);
    for (const e of this.game.ents) { if (!e.prize || e.dead || (e.fled && e.prize !== 2) || e.spent || e.owner === 0 || !this.game.shown(e)) continue; const [x, y] = R.project(e.x, e.y), d = Math.hypot(px - x, (py - y + 16 * z) * 1.2); if (d < low) { low = d; best = e; } }
    return best;
  }
  ownUnits() {
    const out = [];
    for (const id of this.view.selected) {
      const e = this.game.byId.get(id);
      if (e && !e.dead && !e.housed && e.kind === 'unit' && e.owner === 0 && !(e.def.unarmed && e.fled && (e.driver || e.cart || e.guest || e.type === 'cannon'))) out.push(e); // not those who find their own way: Akbar's carts with their drivers, his rolling guns, his guests
    }
    return out;
  }
  selectedEnts() {
    const out = [];
    for (const id of this.view.selected) { const e = this.game.byId.get(id); if (e && !e.dead && !e.housed) out.push(e); }
    return out;
  }
  most(n, all) { return `At most ${MOST} can go at once` + (n ? `: the nearest ${n} of ${all} are chosen.` : '.'); } // the one wording for this limit
  tellMost(n, all, more = '', ms = 6000) { // the same word again at every press only hides the fight: at most once a minute, and anew in every game
    const now = performance.now(), l = this.toldMost; if (l && l.game === this.game && now - l.t < 60000) return;
    this.toldMost = { game: this.game, t: now }; this.app.ui.toast(this.most(n, all) + more, 'bad', ms);
  }
  // At most MOST of one's own people are chosen, and so sent, at once: of more the nearest to the middle of the view. With add, those chosen already stay and count. Says so, unless quiet.
  few(list, add, quiet) {
    const own = (e) => e.kind === 'unit' && e.owner === 0, s = this.view.selected, room = MOST - (add ? this.ownUnits().filter((e) => !list.includes(e)).length : 0), men = list.filter(own);
    if (men.length <= room) return list;
    const R = this.app.renderer, far = new Map(men.map((e) => { const [x, y] = R.project(e.x, e.y); return [e, add && s.has(e.id) ? -1 : Math.hypot(x - R.vw / 2, y - ((R.padTop || 0) + R.vh - (R.padBottom || 0)) / 2)]; }));
    const keep = new Set(men.sort((a, b) => far.get(a) - far.get(b) || a.id - b.id).slice(0, Math.max(0, room)));
    if (!quiet) this.tellMost(Math.max(0, room), men.length);
    return list.filter((e) => !own(e) || keep.has(e));
  }
  setSelection(list, add) {
    if (list.some((e) => e.housed)) { const out = list.filter((e) => !e.housed); list = out.length || add ? out : [...new Set(list.map((e) => this.game.byId.get(e.housed)))].filter(Boolean).slice(0, 1); } // who is inside is chosen with his house: there stands the button that brings him out
    const s = this.view.selected; list = this.few(list, add);
    this.view.gather = false; this.view.mode = null; this.view.drawFront = false; this.view.placing = null; // the plan of a house belongs to those who were chosen before
    if (!add) s.clear();
    for (const e of list) s.add(e.id);
    this.app.ui.dirty = true;
    if (list.length && list[0].owner === 0) { this.app.audio.play(list[0].def.turns && list[0].built ? 'greatram' : 'select'); this.app.cries.answer(this.game, list, 'ask'); }
  }
  selectSameType(e) {
    const R = this.app.renderer, list = [];
    for (const o of this.game.ents) {
      if (o.dead || o.owner !== 0 || o.kind !== e.kind || o.type !== e.type) continue;
      const [sx, sy] = R.project(o.x, o.y);
      if (sx > -20 && sy > -20 && sx < R.vw + 20 && sy < R.vh + 20) list.push(o);
    }
    this.setSelection(list);
  }

  // ---------------------------------------------------------------- pointers
  down(e) {
    if (!this.game || this.app.paused) return;
    this.canvas.setPointerCapture(e.pointerId);
    const [x, y] = this.pos(e);
    this.pointers.set(e.pointerId, { x, y, sx: x, sy: y, type: e.pointerType, button: e.button, moved: false, end: this.grabLine(x, y, e) });
    this.shift = e.shiftKey;
    const touches = [...this.pointers.values()].filter((p) => p.type === 'touch');
    if (touches.length === 2) {
      const [a, b] = touches;
      this.pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 };
      this.view.box = null;
      a.moved = b.moved = true;
    }
  }
  move(e) {
    if (!this.game) return;
    const [x, y] = this.pos(e);
    const p = this.pointers.get(e.pointerId);
    const R = this.app.renderer, v = this.view;
    if (!p) {
      // plain mouse hover
      if (e.pointerType === 'mouse') {
        this.hoverX = x; this.hoverY = y;
        if (v.placing) this.updateGhost(x, y); else v.hover = this.entityAt(x, y);
      }
      return;
    }
    const dx = x - p.x, dy = y - p.y;
    p.x = x; p.y = y;
    if (!p.moved && Math.hypot(x - p.sx, y - p.sy) > (p.type === 'touch' ? 9 : p.button === 2 ? 18 : this.view.placing || this.view.boxMode ? 6 : 14)) p.moved = true; // a hand in a hurry slips a little: a right click stays an order, and a left click stays a click and does not become a tiny empty box
    if (this.pinch) {
      const t = [...this.pointers.values()].filter((q) => q.type === 'touch');
      if (t.length >= 2) {
        const d = Math.hypot(t[0].x - t[1].x, t[0].y - t[1].y), mx = (t[0].x + t[1].x) / 2, my = (t[0].y + t[1].y) / 2;
        R.cam.x -= (mx - this.pinch.mx) / R.cam.zoom; R.cam.y -= (my - this.pinch.my) / R.cam.zoom;
        R.zoomTo = null;
        if (this.pinch.d > 0) R.zoomAt(mx, my, d / this.pinch.d);
        this.pinch = { d, mx, my };
      }
      return;
    }
    if (!p.moved) return;
    if (p.type === 'mouse' && p.button === 2 && !v.placing && (p.front || ((e.altKey || v.drawFront) && this.ownUnits().filter((u) => u.type !== 'villager').length > 1))) { p.front = true; v.box = null; const now = performance.now(); if (!v.front || now - this.frontT > 40) { v.front = this.frontAt(p); this.frontT = now; } return; } // Alt held, or "Draw the front" pressed (F): the right button drawn along says where the front is, how broad, looking which way. Asked before the box: without them the right button draws the box that selects
    if (p.end && v.placing && v.placing.plan) { v.placing[p.end] = this.tileAt(x, y); this.planLine(); return; }
    if (v.placing && p.type === 'mouse' && p.button === 0) { this.updateGhost(x, y); return; } // the house goes where the button is let go
    const panning = p.type === 'mouse' ? p.button !== 0 : !v.boxMode; // the left button held draws the box (the owner, 27 December), the right or the middle one moves the land; so do the edge of the window, the keys and the small map
    if (panning) { R.cam.x -= dx / R.cam.zoom; R.cam.y -= dy / R.cam.zoom; if (v.placing && p.type === 'mouse') this.updateGhost(x, y); return; }
    v.box = { x0: Math.min(p.sx, x), y0: Math.min(p.sy, y), x1: Math.max(p.sx, x), y1: Math.max(p.sy, y) };
  }
  // The front that is being drawn with the right button: from where it was pressed to where it is now. The troop looks away from the hand, as a line drawn from left to right looks up the screen.
  frontAt(p) {
    const R = this.app.renderer, g = this.game, [ax, ay] = R.pick(p.sx, p.sy), [bx, by] = R.pick(p.x, p.y), mx = (p.sx + p.x) / 2, my = (p.sy + p.y) / 2, l = Math.hypot(p.x - p.sx, p.y - p.sy) || 1;
    const [cx, cy] = R.pick(mx, my), [fx, fy] = R.pick(mx + ((p.y - p.sy) / l) * 60, my - ((p.x - p.sx) / l) * 60), look = Math.atan2(fy - cy, fx - cx), wide = Math.hypot(bx - ax, by - ay);
    const men = this.ownUnits().filter((u) => u.type !== 'villager' || formOf(u)), n = {}; let kind = 'line', most = 0; for (const u of men) { const k = formOf(u); if (k && (n[k] = (n[k] || 0) + 1) > most) { most = n[k]; kind = k; } }
    const spots = wide >= 1.5 && g.map.inside(Math.floor(cx), Math.floor(cy)) ? [...placesAt(g, men, kind, cx, cy, look, wide).values()] : [];
    return { x: cx, y: cy, look, wide, kind, spots };
  }
  cancel(e) {
    this.pointers.delete(e.pointerId);
    this.view.box = this.view.front = null;
    if (this.pointers.size < 2) this.pinch = null;
  }
  up(e) {
    const p = this.pointers.get(e.pointerId);
    this.pointers.delete(e.pointerId);
    if (this.pointers.size < 2) this.pinch = null;
    if (!p || !this.game) return;
    const v = this.view, R = this.app.renderer;
    if (v.box) {
      const b = v.box, list = [];
      for (const o of this.game.ents) {
        if (o.dead || o.owner !== 0 || o.kind !== 'unit') continue;
        const [sx, sy] = R.project(o.x, o.y);
        if (sx >= b.x0 && sx <= b.x1 && sy - 12 * R.cam.zoom >= b.y0 - 14 && sy - 12 * R.cam.zoom <= b.y1 + 14) list.push(o);
      }
      v.box = null; // with Alt only the soldiers in it, so that nobody marches off with the villagers; the plain box takes everybody, as ever
      this.setSelection(e.altKey ? list.filter((u) => u.type !== 'villager' && !u.def.caravan) : list, this.shift);
      if (v.boxMode) { v.boxMode = false; this.app.ui.dirty = true; }
      return;
    }
    if (p.end && v.placing && v.placing.plan) { this.dropLine(p); return; }
    if (p.front) { const f = this.frontAt(p); v.front = null; if (v.drawFront) { v.drawFront = false; this.app.ui.dirty = true; } if (f && f.spots.length) this.command(p.x, p.y, null, f); else this.command(p.x, p.y, this.entityAt(p.x, p.y)); return; }
    if (p.moved && !(v.placing && !v.placing.plan && p.type === 'mouse' && p.button === 0)) return;
    const touch = p.type !== 'mouse';
    if (!touch && p.button === 1) return;
    if (v.placing) {
      if (!touch && p.button === 2) { if (v.placing.a) { v.placing.a = v.placing.b = null; this.planLine(); this.app.ui.dirty = true; } else this.stopPlacing(); return; }
      if (v.placing.plan) { // touch: the first tap sets the beginning, the next one the end
        const at = this.tileAt(p.x, p.y);
        if (!v.placing.a) v.placing.a = at;
        v.placing.b = at; this.planLine(); this.app.ui.dirty = true;
        return;
      }
      this.updateGhost(p.x, p.y);
      if (!touch) { const on = !v.placing.ok && this.entityAt(p.x, p.y), own = on && on.owner === 0 && on.kind === 'building' && on.built && on.type !== 'farm' && !on.def.line && !on.def.door && Math.hypot(on.x - (v.placing.tx + (BUILDINGS[v.placing.type].w || BUILDINGS[v.placing.type].size) / 2), on.y - (v.placing.ty + (BUILDINGS[v.placing.type].h || BUILDINGS[v.placing.type].size) / 2)) < on.size * (v.placing.miss ? 9 : 0.6); /* at the second try beside a refused plan every click on a house of his own means the house; a click right on a house of his own means that house: he has forgotten the plan in his hand */ if (own) { this.stopPlacing(); this.click(on, false, p.x, p.y); } else { if (on && on.owner === 0 && on.kind === 'building') v.placing.miss = 1; this.place(); } }
      return;
    }
    const own = this.ownUnits(), hands = own.length > 0 && own.every((u) => u.type === 'villager'), self = (e) => e.owner === 0 && !e.def.boat && !e.def.room && !e.def.great && (v.selected.has(e.id) || v.mode === 'inside' || (hands && !v.mode && e.hp >= e.maxHp)); let ent = this.entityAt(p.x, p.y, touch);
    if (ent && ent.kind === 'unit' && self(ent) && ((!touch && p.button === 2) || v.mode || v.gather)) ent = this.entityAt(p.x, p.y, touch, self) || ent; // an order never means the man who is to carry it out, nor does a villager's work mean another healthy man: he stands before the house or the tree that is meant. Nobody goes inside a man either
    if (v.gather) { v.gather = false; this.app.ui.dirty = true; this.command(p.x, p.y, ent); return; }
    if (!touch && p.button === 2) { this.command(p.x, p.y, ent); return; }
    if ((v.amove || v.mode) && this.ownUnits().length) { this.command(p.x, p.y, v.mode ? ent : ent && ent.owner >= 0 && this.game.foe(0, ent.owner) ? ent : null); return; } // after Q the left button or a tap sends them, also past their own men and walls
    if (touch) this.tap(p.x, p.y, ent); else this.click(ent || this.beside(p.x, p.y), e.ctrlKey || e.metaKey, p.x, p.y);
  }

  // The second click of a double click: soon after the first, on one of the same kind and at the same place. Two people chosen quickly one after the other are no double click.
  again(ent, x, y, soon, near) { const l = this.lastTap, now = performance.now(), yes = l.type === ent.type && now - l.t < soon && (l.id === ent.id || Math.hypot(x - l.x, y - l.y) < near); this.lastTap = { t: yes ? 0 : now, type: ent.type, id: ent.id, x, y }; return yes; }
  click(ent, all, x = 0, y = 0) {
    if (!ent) { if (!this.shift) this.setSelection([]); return; }
    if (this.shift && ent.kind === 'unit' && this.view.selected.has(ent.id)) { this.view.selected.delete(ent.id); this.app.ui.dirty = true; return; } // Shift takes one out again
    if (ent.owner === 0 && (all || this.again(ent, x, y, 350, 10))) { this.selectSameType(ent); return; }
    this.setSelection([ent], this.shift && ent.owner === 0 && this.ownUnits().length > 0 && ent.kind === 'unit');
  }
  tap(x, y, ent) {
    const units = this.ownUnits(), sel = this.selectedEnts();
    if (ent && ent.owner === 0) {
      if (this.again(ent, x, y, 380, 30)) { this.selectSameType(ent); return; }
      const vill = units.some((u) => u.type === 'villager');
      const needsWork = ent.kind === 'building' && (!ent.built || ent.hp < ent.maxHp || ent.type === 'farm'), brings = ent.kind === 'building' && !needsWork && units.some((u) => u.carry && takes(ent.def, u.carry.res));
      const now = performance.now(), sent = brings && this.brought?.id === ent.id && now - this.brought.t < 12000; // he has just been told to bring his load there: a second tap means the house itself. Else whoever carries something at every tap never gets to the buttons of his hall
      if (vill && (needsWork || (brings && !sent)) && !this.view.selected.has(ent.id)) { this.brought = brings ? { id: ent.id, t: now } : null; this.command(x, y, ent); return; }
      this.brought = null;
      this.setSelection([ent]);
      return;
    }
    if (units.length) { this.command(x, y, ent); return; }
    if (sel.length && sel[0].owner === 0 && sel[0].kind === 'building' && (sel[0].def.trains || (sel[0].def.sends && ent && ent !== sel[0] && isMart(this.game, 0, ent)))) { this.command(x, y, ent); return; }
    this.setSelection(ent ? [ent] : []);
  }

  // Smart order for the current selection at a point / entity.
  // front: { x, y, look, wide, kind } when a front was drawn with the right button
  command(px, py, ent, front = null) {
    const g = this.game, v = this.view, R = this.app.renderer;
    let [wx, wy] = R.pick(px, py); if (front) { wx = front.x; wy = front.y; }
    const units = this.ownUnits();
    const mark = (x, y, color) => v.markers.push({ x, y, color, t: 0 });
    fresh(units); // a new order: nobody goes back to his old place in the ranks
    if (v.mode === 'inside') { // Go inside was pressed: this click says into which house
      v.mode = null; this.app.ui.dirty = true; const b = ent && ent.owner === 0 && ent.kind === 'building' ? ent : null, men = units.filter((u) => g.walksIn(u, b || undefined));
      if (!b || !g.shelters(b)) { this.app.ui.toast(b && !b.built ? 'It is not finished yet' : 'Nobody can go in there. Choose a hall, tower, fort or house of your own.'); this.app.audio.play('error'); return; }
      const free = b.def.room - (b.guests ? b.guests.length : 0); if (free < 1) { this.app.ui.toast(`No more room inside the ${nameOf(b.type, b.style)}`); this.app.audio.play('error'); return; }
      const go = men.sort((p, q) => Math.hypot(p.x - b.x, p.y - b.y) - Math.hypot(q.x - b.x, q.y - b.y)).slice(0, free); if (go.length < men.length) this.app.ui.toast(`There is room for ${free}. The others stay where they are.`, '', 5000);
      g.cmdEnter(go, b); mark(b.x, b.y, '#7dff7d'); this.app.audio.play('order'); return;
    }
    const struck = v.amove || (ent && ent.owner > 0 && g.foe(0, ent.owner)); for (const u of units) if (u.firm && (u.holds || struck) && !u.machine) { delete u.firm; delete u.holds; } // Hold ends with the next order: whoever is sent, goes, and whoever is sent at an enemy strikes him
    this.app.ui.dirty = true;
    if (v.mode && units.some((u) => u.type !== 'villager')) { // Guard or Patrol was pressed: this click says whom or where
      const men = units.filter((u) => u.type !== 'villager'), mode = v.mode, inside = g.map.inside(Math.floor(wx), Math.floor(wy));
      if (!(mode === 'patrol' && this.shift)) { v.mode = null; this.app.ui.dirty = true; }
      if (mode === 'guard') {
        const own = ent && ent.owner === 0 && (ent.kind === 'unit' || ent.kind === 'building') ? ent : null;
        if (ent && !own) { this.app.ui.toast('They can guard your own people and buildings, or a place'); this.app.audio.play('error'); return; }
        if (!own && !inside) return;
        g.cmdGuard(men, own || { x: wx, y: wy }); mark(own ? own.x : wx, own ? own.y : wy, '#ffd35a');
      } else { if (!inside) return; g.cmdPatrol(men, [{ x: wx, y: wy }], this.shift); mark(wx, wy, '#ff9a4d'); }
      this.app.audio.play('order'); this.app.cries.answer(g, men, 'go');
      return;
    }
    if (!units.length) {
      const marts = this.selectedEnts().filter((b) => b.owner === 0 && b.kind === 'building' && b.def.sends && g.trains(b).length); if (marts.length && ent && !marts.includes(ent) && isMart(g, 0, ent)) { for (const b of marts) b.route = ent.id; mark(ent.x, ent.y, '#ffd35a'); this.app.audio.play('order'); this.app.ui.toast(`New caravans will go to the ${ent.def.name}`); return; }
      const shoots = ent && ent.owner > 0 && g.foe(0, ent.owner) && !ent.fled ? this.selectedEnts().filter((b) => b.owner === 0 && b.kind === 'building' && b.def.atk && b.built) : [];
      if (shoots.length) { const n = g.cmdAim(shoots, ent); mark(ent.x, ent.y, '#ff5a4d'); this.app.audio.play(n ? 'order' : 'error'); if (!n) this.app.ui.toast('Too far away. They shoot as soon as he comes into the ring.'); return; }
      const blds = this.selectedEnts().filter((b) => b.owner === 0 && b.kind === 'building' && b.def.trains);
      if (!blds.length || !g.map.inside(Math.floor(wx), Math.floor(wy))) return;
      const foe = ent && ent.owner >= 0 && g.foe(0, ent.owner) && !ent.fled, tx = ent ? ent.x : wx, ty = ent ? ent.y : wy, now = performance.now(), old = this.rallied;
      const risky = foe || g.ents.some((e) => e.owner > 0 && g.foe(0, e.owner) && !e.dead && !e.fled && g.shown(e) && e.def.atk !== undefined && Math.hypot(e.x - tx, e.y - ty) < 11);
      if (risky && !(old && now - old.t < 6000 && Math.hypot(old.x - tx, old.y - ty) < 5)) { // meant for soldiers most of the time: it is asked, not done
        this.rallied = { x: tx, y: ty, t: now }; this.app.audio.play('error');
        this.app.ui.toast(`No soldiers are chosen, only the ${blds[0].def.name}. New people would walk to the enemy and gather there. Right-click again if you want that.`, 'bad', 6000); return;
      }
      this.rallied = null; for (const b of blds) g.cmdRally(b, ent ? ent.x : wx, ent ? ent.y : wy, ent && (ent.kind === 'node' || ent.kind === 'beast' || (ent.owner === 0 && (ent.kind === 'unit' || (ent.type === 'farm' && ent.built)))) ? ent : null, this.shift); // Shift: a stage more // on one of your own people: new soldiers go to him and stay with him
      mark(ent ? ent.x : wx, ent ? ent.y : wy, '#ffffff');
      this.app.ui.toast(blds[0].rally?.via ? `New people from the ${blds[0].def.name} will go there in ${blds[0].rally.via.length + 1} stages` : blds[0].type === 'town' && blds[0].rally?.res ? 'New villagers will go to work here' : `New people from the ${blds[0].def.name} will gather here`); // on a grove, a tree, a rock or a mine they begin by themselves
      return;
    }
    if (this.shift && !front) { if (this.queue(units, ent, wx, wy, mark)) return; } else for (const u of units) delete u.todo; // Shift: after what they are doing now
    if (!front && g.mission && !(ent && ent.owner === 0) && !this.shift && units.some((u) => u.type !== 'villager')) ent = this.prize(px, py) || ent;
    const past = !front && ent && ent.kind === 'unit' && ent.owner === 0 && ent.hp >= ent.maxHp && units.every((u) => u.type === 'villager') && units.some((u) => u.carry) && courtOf(g, ent.x, ent.y), hall = past && past.owner === 0 ? past : null; if (hall) ent = hall; // villagers with a load mean the hall, not whoever stands in its court
    const yard = hall || ent && ent.plan && ent.owner === 0 && yardAt(this.app.sprites, R, g, px, py); // the open court of the own hall is ground like any other; only those who bring or mend something mean the hall
    if (yard && !units.some((u) => u.type === 'villager' && (u.carry || ent.hp < ent.maxHp))) ent = null;
    if (!ent && !front && !v.amove && units.every((u) => u.type === 'villager')) { // a click into thick wood meets the ground between the trees: the nearest tree is meant
      const wood = g.ents.filter((e) => e.kind === 'node' && e.res === 'wood' && !e.dead && Math.abs(e.x - wx) < 2 && Math.abs(e.y - wy) < 2); if (wood.length > 1) { const d = (e) => Math.hypot(e.x - wx, e.y - wy), t = wood.reduce((a, e) => (d(e) < d(a) ? e : a)); if (d(t) < 1.3) ent = t; }
    }
    if (ent && !yard && ent.owner === 0 && ent.def.room && this.goIn(units, ent, mark)) return;
    if (ent && ent.owner === 0 && ent.type === 'camp' && units.every((u) => u.type !== 'villager') && units.some((u) => g.walksIn(u, ent))) this.shut(units, ent); // they walk up to it
    if (!v.amove && fishWord(this, units, ent)) { mark(ent.x, ent.y, '#ffd35a'); this.app.audio.play('order'); return; } // js/dockview.js
    if (!v.amove && ent && isMart(g, 0, ent) && units.some((u) => u.def.caravan)) { // js/trade.js
      const carts = units.filter((u) => u.def.caravan), no = route(g, carts, ent); if (no) { this.app.ui.toast(no, 'bad'); this.app.audio.play('error'); } else { mark(ent.x, ent.y, '#ffd35a'); this.app.audio.play('order'); }
      if (carts.length < units.length) g.cmdMarch(units.filter((u) => !u.def.caravan), wx, wy); return;
    }
    const vills = units.filter((u) => u.type === 'villager'), army = units.filter((u) => u.type !== 'villager');
    let told = ent && vills.length && !army.length && (ent.kind === 'node' || ent.kind === 'beast' || ent.kind === 'building') ? 'work' : v.amove && army.length ? 'fight' : 'go';
    if (ent && ent.owner > 0 && g.foe(0, ent.owner) && ent.fled && !ent.prize && ent.def.cls !== 'gun' && ent.gun === undefined && !(ent.kind === 'building' && g.mission && ['purandar', 'kolhapur'].includes(g.mission.id)) && units.some((u) => u.type !== 'villager') && !(performance.now() < (this.spentAt || 0))) { this.spentAt = performance.now() + 4000; this.app.ui.toast(ent.kind === 'building' ? 'Nobody fights from this house. There is nothing to break here.' : `${ent.def.hero ? ent.def.name : 'He'} has given up the fight and is leaving.`, '', 4000); } // never a silent click
    if (ent && ent.owner >= 0 && g.foe(0, ent.owner) && !ent.fled) { // trees, rocks and animals belong to nobody (-1): they are work, not enemies
      const left = ent.kind === 'building' && !ent.def.line && !ent.def.door ? storm(g, army, ent.x, ent.y, { t: 'attack', id: ent.id }) : army, rest = left.length < army.length ? units.filter((u) => !army.includes(u) || left.includes(u)) : units; // a house inside the walls: through the gate, all together
      const far = v.amove ? left.filter((u) => Math.hypot(u.x - ent.x, u.y - ent.y) > 12) : []; // those a long way off march there together, fight what they meet, and then go for it
      if (far.length > 1) { g.cmdMove(far, ent.x, ent.y, true, false, true); for (const u of far) if (u.order) u.order.then = { t: 'attack', id: ent.id }; }
      g.cmdAttack(far.length > 1 ? rest.filter((u) => !far.includes(u)) : rest, ent);
      told = 'fight'; mark(ent.x, ent.y, '#ff5a4d');
    } else if (ent && (ent.kind === 'node' || ent.kind === 'beast')) {
      if (vills.length) g.cmdGather(vills, ent);
      if (army.length) g.cmdMarch(army, wx, wy, { amove: v.amove });
      mark(ent.x, ent.y, '#ffd35a');
    } else if (ent && ent.owner === 0 && ent.kind === 'building') {
      if (vills.length) {
        const full = ent.built ? vills.filter((u) => u.carry && takes(ent.def, u.carry.res)) : []; for (const u of full) { const o = u.order, mend = ent.hp < ent.maxHp; u.order = { t: 'return', to: ent.id, then: mend ? { t: 'build', id: ent.id, then: null } : o && o.t === 'gather' ? o : (o && o.t === 'return' && o.then) || null }; u.path = null; } // to this very building, and then back to their work
        const vills2 = vills.filter((u) => !full.includes(u));
        if (!vills2.length) { /* all of them deliver */ } else if (!ent.built || ent.hp < ent.maxHp) g.cmdBuild(vills2, ent);
        else if (ent.type === 'farm') {
          const more = vills.length - g.ents.filter((e) => e.type === 'farm' && e.owner === 0 && e.built && !e.dead && Math.hypot(e.x - ent.x, e.y - ent.y) < 12 && !(g.farmBusy(e) && !vills.some((u) => u.id === e.worker))).length;
          if (more > 0 && !g.ents.some((e) => e.type === 'berry' && !e.dead && Math.hypot(e.x - ent.x, e.y - ent.y) < 12)) this.app.ui.toast('One villager works each field. Build more fields for the others.', 'bad');
          g.cmdGather(vills, ent);
        }
        else g.cmdMove(vills2, wx, wy);
      }
      if (army.length) g.cmdMarch(army, wx, wy);
      mark(ent.x, ent.y, '#7dff7d');
    } else if (ent && ent.owner === 0 && ent.kind === 'unit' && army.length && !(army.length === 1 && army[0] === ent)) { // one of your own people: they follow him and guard him
      const heal = cmdTend(g, army, ent) ? army.filter((u) => !u.def.heals) : army; if (heal.length) g.cmdGuard(heal, ent); if (vills.length) g.cmdMove(vills.filter((u) => u !== ent), ent.x, ent.y);
      mark(ent.x, ent.y, '#ffd35a');
    } else {
      if (!g.map.inside(Math.floor(wx), Math.floor(wy))) return;
      if (!ent && vills.length && !army.length && !front && this.straw(px, py)) { this.app.ui.toast('Only straw: nothing to gather'); this.app.audio.play('error'); return; } // they stay at their work
      const old = !ent && vills.length && !army.length && !front && this.holy(px, py); if (old) { this.app.ui.toast(`This old ${old} is holy to the people: nobody fells it. Send them to other trees.`); this.app.audio.play('error'); return; }
      g.cmdMarch(units, wx, wy, { amove: v.amove, add: this.shift, look: front ? front.look : null, wide: front ? front.wide : 0, kind: front ? front.kind : null });
      mark(wx, wy, v.amove ? '#ff9a4d' : '#7dff7d');
    }
    if (v.amove && !this.shift) { v.amove = false; this.app.ui.dirty = true; }
    this.app.audio.play('order'); this.app.cries.answer(g, units, told);
  }

  // Shift and the right button: this too, after everything they have been told already. False: they have nothing to do now, and begin at once.
  queue(units, ent, x, y, mark) {
    const g = this.game, late = units.filter((u) => g.busy(u)); if (!late.length) return false; const amove = !!this.view.amove;
    const foe = ent && ent.owner > 0 && g.foe(0, ent.owner) && !ent.fled, node = ent && (ent.kind === 'node' || ent.kind === 'beast'), own = ent && ent.owner === 0 && ent.kind === 'building';
    if (!foe && !node && !own && !g.map.inside(Math.floor(x), Math.floor(y))) return true;
    if (!foe && !node && !own && !late.some((u) => u.todo && u.todo.length) && late.length === units.length && units.every((u) => ['move', 'amove', 'form'].includes(u.order.t))) return false; // a way in several stages, which a formation walks together (js/orders.js)
    const vills = units.filter((u) => u.type === 'villager'), men = units.filter((u) => u.type !== 'villager'), to = (l, q) => { if (l.length) g.cmdThen(l, q); };
    if (foe) { to(units, { id: ent.id, does: 'hit' }); mark(ent.x, ent.y, '#ff5a4d'); }
    else if (node) { to(vills, { id: ent.id, does: 'work' }); to(men, { x, y, amove }); mark(ent.x, ent.y, '#ffd35a'); }
    else if (own) { const work = !ent.built || ent.hp < ent.maxHp || ent.type === 'farm', inn = (l) => l.filter((u) => g.walksIn(u, ent)), room = g.shelters(ent); to(vills, work ? { id: ent.id, does: 'work' } : room ? { id: ent.id, does: 'in' } : { x, y }); to(room ? inn(men) : men, room ? { id: ent.id, does: 'in' } : { x, y, amove }); mark(ent.x, ent.y, '#7dff7d'); }
    else { to(units, { x, y, amove }); mark(x, y, amove ? '#ff9a4d' : '#7dff7d'); }
    this.app.audio.play('order'); return true;
  }

  // ---------------------------------------------------------------- building placement
  startPlacing(type) {
    const R = this.app.renderer;
    this.view.placing = { type, tx: 0, ty: 0, ok: false };
    if (BUILDINGS[type].line) Object.assign(this.view.placing, { a: null, b: null, plan: { tiles: [], n: 0, cost: {} } });
    this.updateGhost(this.hoverX ?? R.vw / 2, this.hoverY ?? R.vh * 0.42);
    this.app.ui.dirty = true;
  }
  replan() { const v = this.view; if (this.game && v.placing && v.placing.type === 'farm' && this.hoverX !== undefined && !this.pointers.size) this.updateGhost(this.hoverX, this.hoverY); } // Shift has been pressed or let go
  updateGhost(px, py) {
    const pl = this.view.placing, [wx, wy] = this.app.renderer.pick(px, py);
    if (pl.plan) { this.hoverTile = [Math.floor(wx), Math.floor(wy)]; if (pl.a) pl.b = this.hoverTile; this.planLine(); return; }
    if (BUILDINGS[pl.type].door && !pl.turned) { // lie along the wall it is put on
      const walls = (di, dj) => [-2, -1, 1, 2].filter((n) => this.game.wallAt(Math.floor(wx) + di * n, Math.floor(wy) + dj * n, 0)).length, x = walls(1, 0), y = walls(0, 1);
      if (x !== y) pl.type = pl.type.slice(0, -1) + (x > y ? 'x' : 'y');
    }
    const def = BUILDINGS[pl.type], mill = this.shift && pl.type === 'farm' && this.game.map.inside(Math.floor(wx), Math.floor(wy)) ? this.game.byId.get(this.game.map.occ[this.game.map.idx(Math.floor(wx), Math.floor(wy))]) : null;
    pl.many = mill && mill.type === 'mill' && mill.owner === 0 && !mill.dead ? fieldsRound(this.game, mill, this.ownUnits().filter((u) => u.type === 'villager').length) : null; if (pl.many && !pl.many.length) pl.many = null;
    if (pl.many) { [pl.tx, pl.ty] = pl.many[0]; pl.ok = true; return; } // Shift and a field over a mill: one for each chosen villager, round it
    [pl.tx, pl.ty] = beside(this.game, pl.type, wx - (def.w || def.size) / 2, wy - (def.h || def.size) / 2);
    pl.ok = this.game.canPlace(0, pl.type, pl.tx, pl.ty);
  }
  // Turn a gate the other way, about its middle.
  turnPlacing() {
    const pl = this.view.placing;
    if (!pl || !BUILDINGS[pl.type].door) return;
    const s = pl.type.endsWith('_x') ? 1 : -1, half = Math.floor(BUILDINGS[pl.type].size / 2); // from lying along x to lying along y, or back
    pl.type = pl.type.slice(0, -1) + (s > 0 ? 'y' : 'x'); pl.tx += half * s; pl.ty -= half * s; pl.turned = true;
    pl.ok = this.game.canPlace(0, pl.type, pl.tx, pl.ty);
    this.app.ui.dirty = true;
  }

  // ---- a row of wall: from a to b
  tileAt(px, py) {
    const [wx, wy] = this.app.renderer.pick(px, py), n = this.game.map.size - 1, c = (v) => Math.max(0, Math.min(n, Math.floor(v)));
    return [c(wx), c(wy)];
  }
  planLine() {
    const pl = this.view.placing, one = pl.a || this.hoverTile, touch = matchMedia('(pointer: coarse)').matches;
    pl.plan = one && (pl.a || !touch) ? this.game.wallLine(0, one, pl.b || one, pl.type) : { tiles: [], n: 0, cost: {} };
    pl.ok = !!pl.a && pl.plan.n > 0 && this.game.canAfford(0, pl.plan.cost);
  }
  // Which end of the row a press takes hold of. The mouse begins a row wherever it is pressed; a finger must be on one of its ends, or it moves the map.
  grabLine(x, y, e) {
    const pl = this.view.placing;
    if (!pl || !pl.plan) return null;
    if (e.pointerType === 'mouse') {
      if (e.button !== 0) return null;
      if (!pl.a) { pl.a = pl.b = this.tileAt(x, y); this.planLine(); this.app.ui.dirty = true; return 'b'; }
      pl.second = true;
      return 'b';
    }
    if (!pl.a) return null;
    const R = this.app.renderer, near = (t) => { const [sx, sy] = R.project(t[0] + 0.5, t[1] + 0.5); return Math.hypot(sx - x, sy - y); }, da = near(pl.a), db = near(pl.b);
    return Math.min(da, db) > 34 ? null : db <= da ? 'b' : 'a';
  }
  dropLine(p) {
    const pl = this.view.placing;
    if (p.type !== 'mouse') { this.app.ui.dirty = true; return; } // the Build button finishes it
    pl.b = this.tileAt(p.x, p.y); this.planLine();
    if (pl.second || pl.a[0] !== pl.b[0] || pl.a[1] !== pl.b[1]) this.place();
    this.app.ui.dirty = true;
  }
  place() {
    const pl = this.view.placing;
    if (!pl) return;
    const builders = this.ownUnits().filter((u) => u.type === 'villager');
    if (pl.plan) {
      if (!pl.a) { this.app.ui.toast('First choose where it begins'); return; }
      const row = this.game.placeLine(0, pl.a, pl.b, builders, pl.type);
      pl.second = false;
      if (typeof row === 'string') { this.app.ui.toast(row); this.app.audio.play('error'); } else { this.app.audio.play('place'); pl.done = true; }
      pl.a = pl.b = null; this.planLine(); this.app.ui.dirty = true; // ready for the next row
      return;
    }
    if (pl.many) {
      const crews = share(pl.many, builders); let n = 0, why = ''; pl.many.forEach(([tx, ty], k) => { const b = this.game.placeBuilding(0, pl.type, tx, ty, crews[k]); if (typeof b === 'string') why = b; else n++; });
      if (n) { this.app.audio.play('place'); this.app.cries.answer(this.game, builders, 'work'); } else { this.app.ui.toast(why); this.app.audio.play('error'); }
      pl.many = null; pl.ok = false; this.app.ui.dirty = true; return;
    }
    const res = this.game.placeBuilding(0, pl.type, pl.tx, pl.ty, builders);
    if (typeof res === 'string') { if (!this.app.renderer.refusal(this.game, pl)) this.app.ui.toast(res); this.app.audio.play('error'); return; } // it stays in the hand for a better place; why not stands over it (js/render.js), and the way out in the advice below
    this.app.audio.play('place'); this.app.cries.answer(this.game, builders || [], 'work');
    if (!this.shift) this.stopPlacing();
    else pl.ok = false;
  }
  stopPlacing() { this.view.placing = null; this.app.ui.dirty = true; }

  // Right click or tap on the own hall, a tower or a house: those on foot go in. Villagers who have something to deliver or to mend do that first. False: nobody of these goes in.
  goIn(units, b, mark) {
    const g = this.game, go = units.filter((u) => g.walksIn(u, b) && !(u.type === 'villager' && b.def.boat ? 0 : u.type === 'villager' && (b.hp < b.maxHp || (u.carry && takes(b.def, u.carry.res))))), rest = units.filter((u) => !go.includes(u));
    if (!go.length || (!b.fled && !g.shelters(b))) return false;
    if (b.fled) { this.shut(go, b); return false; } // they walk up to it
    if ((b.guests ? b.guests.length : 0) >= b.def.room) { this.app.ui.toast(`No more room inside the ${nameOf(b.type, b.style)}`); this.app.audio.play('error'); return true; }
    // Of soldiers only as many as find room go in, the nearest; the others stay where they are. One slip of the hand must not make a whole army vanish into the houses (Ahmadnagar).
    const men = go.filter((u) => u.type !== 'villager').sort((p, q) => Math.hypot(p.x - b.x, p.y - b.y) - Math.hypot(q.x - b.x, q.y - b.y)), free = Math.max(0, b.def.room - (b.guests ? b.guests.length : 0) - (go.length - men.length)), out = new Set(men.slice(free));
    if (out.size) this.app.ui.toast(`${men.length - out.size || 'None'} of them find${men.length - out.size === 1 ? 's' : ''} room inside. The others stay where they are.`, '', 5000);
    g.cmdEnter(go.filter((u) => !out.has(u)), b);
    for (const u of rest) {
      if (u.type !== 'villager') g.cmdMove([u], b.x, b.y);
      else if (u.carry && takes(b.def, u.carry.res)) { const o = u.order; u.order = { t: 'return', to: b.id, then: b.hp < b.maxHp ? { t: 'build', id: b.id, then: null } : o && o.t === 'gather' ? o : (o && o.t === 'return' && o.then) || null }; u.path = null; }
      else g.cmdBuild([u], b);
    }
    mark(b.x, b.y, '#7dff7d'); this.app.audio.play('order'); this.app.cries.answer(g, units, 'go');
    return true;
  }
  // A house of the land, or a tent, that nobody can go into: which one is open?
  shut(units, b) {
    const g = this.game, open = g.shelterFor(units.find((u) => g.walksIn(u, b))), called = (e) => (e.type === 'house' ? 'house' : nameOf(e.type, e.style)), what = b.type === 'camp' ? 'a tent' : `this ${called(b)}: it belongs to the people of the land`;
    this.app.ui.toast(`Nobody can go into ${what}. ` + (open ? `The nearest open place is your ${called(open)}.` : 'No house or hall of yours is open now. Build a house.'), '', 7000, open ? [open.x, open.y] : null);
  }
  // ---------------------------------------------------------------- keyboard
  keydown(e) {
    if (!this.game || e.target.tagName === 'INPUT') return;
    if (e.key === 'Enter') { enter(this.app, e); return; }
    const k = given(e); // js/keys.js: the player may have chosen others
    this.shift = e.shiftKey; this.ctrl = e.ctrlKey || e.metaKey;
    this.keys.add(k);
    const app = this.app, v = this.view; if (k === 'shift' && !e.repeat) this.replan();
    if (k === 'escape') {
      const page = app.paused && ['sound', 'saves', 'keys', 'quit'].find((n) => document.getElementById('menu-' + n)?.hidden === false); // a page of the menu: one step back
      if (page) document.getElementById(`btn-${page}-back`).click();
      else if (app.paused && document.getElementById('menu-all')?.hidden === false) app.showAll(false); // Your kingdom: back to the menu like the others
      else if (app.paused) app.togglePause();
      else if (!document.getElementById('news').hidden) app.ui.showNews(false);
      else if (v.placing) this.stopPlacing();
      else if (v.amove || v.boxMode || v.gather || v.mode || v.drawFront) { v.amove = v.boxMode = v.gather = v.drawFront = false; v.mode = null; app.ui.dirty = true; }
      else if (v.selected.size) this.setSelection([]);
      else app.togglePause();
    } else if (k === 'p') app.togglePause();
    else if (app.paused) return;
    else if (k === 'h') app.goHome(true);
    else if (k === '+' || k === '=') app.renderer.zoomStep(1);
    else if (k === '-' || k === '_') app.renderer.zoomStep(-1);
    else if (k === '0' && !e.ctrlKey && !e.metaKey) app.renderer.zoomStep(0);
    else if (k === '.') app.nextIdle(e.shiftKey);
    else if (k === ',') document.getElementById('btn-army').click(); // like the button: a second press goes to where they are
    else if (k === 'q' && this.ownUnits().some((u) => u.type !== 'villager')) { v.amove = !v.amove; app.ui.dirty = true; }
    else if (k === 'r' && v.placing) this.turnPlacing();
    else if (k === 'x') { app.game.cmdStop(this.ownUnits()); v.mode = null; v.drawFront = false; app.ui.dirty = true; }
    else if (k === 'alt') e.preventDefault(); // Alt is held to draw a front: the browser's menu stays shut
    else if (!e.ctrlKey && !e.metaKey && !e.altKey && !v.placing && ORDER_KEYS[k] && this.ownUnits().some((u) => u.type !== 'villager')) { const [act, arg] = ORDER_KEYS[k].split(':'); app.ui.act(act, arg === 'ward' && this.ownUnits().every((u) => u.type === 'villager' || u.ward) ? 'free' : arg); app.ui.dirty = true; e.preventDefault(); } // the army's orders; when only villagers are chosen the letters build
    else if (k === 'delete') app.deleteSelected();
    else if (k === ' ') {
      const men = this.selectedEnts().filter((o) => !o.housed), n = this.space && performance.now() - this.space.t < 4000 && this.space.n + 1 < men.length ? this.space.n + 1 : 0, s = men[n]; this.space = { n, t: performance.now() }; // to one of them, and with each press to the next
      if (s) app.renderer.centerOn(s.x, s.y); else if (app.trouble) app.renderer.centerOn(...app.trouble); // or to the place of the last alarm
      e.preventDefault();
    } else if (!e.ctrlKey && !e.metaKey && !e.altKey && !v.placing && app.ui.press(k)) e.preventDefault(); // a letter for each button of the panel
    else if (k === 'tab') { this.nextWorks(this.shift ? -1 : 1); e.preventDefault(); }
    else if (/^(Digit|Numpad)[1-9]$/.test(e.code)) { // by its place on the keyboard: with Shift the key gives another sign
      const n = e.code.slice(-1), all = app.game.groups ||= {}, live = (all[n] || []).map((id) => app.game.byId.get(id)).filter((o) => o && !o.dead);
      if (this.ctrl) {
        const now = this.selectedEnts().filter((o) => o.owner === 0);
        e.preventDefault();
        if (!now.length) return;
        const both = [...new Set([...(this.shift ? live : []), ...now])], some = this.few(both, false, true); all[n] = some.map((o) => o.id);
        app.ui.toast(`Group ${n}: ${all[n].length}` + (some.length < both.length ? `. At most ${MOST} can go at once` : '')); app.audio.play('click');
      } else if (live.length) {
        this.setSelection(live, this.shift);
        const now = e.timeStamp;
        if (!this.shift && this.lastGroup && this.lastGroup.k === n && now - this.lastGroup.t < 450) app.renderer.centerOn(live.reduce((a, o) => a + o.x, 0) / live.length, live.reduce((a, o) => a + o.y, 0) / live.length); // twice: go to them
        this.lastGroup = { k: n, t: now };
      }
    }
  }
  // Tab: from one building that trains to the next. The Royal Hall has a key of its own.
  nextWorks(step) {
    const list = this.game.ents.filter((b) => b.kind === 'building' && b.owner === 0 && b.built && !b.dead && !b.fled && b.type !== 'town' && b.type !== 'camp' && b.def.trains && b.def.trains.length).sort((a, b) => (a.type < b.type ? -1 : a.type > b.type ? 1 : a.id - b.id));
    if (!list.length) { this.app.ui.toast('You have no building that trains yet'); return; }
    const at = list.findIndex((b) => this.view.selected.has(b.id)), b = list[at < 0 ? 0 : (at + step + list.length) % list.length];
    this.setSelection([b]); this.app.renderer.centerOn(b.x, b.y);
  }
  update(dt) {
    const R = this.app.renderer, sp = (780 / R.cam.zoom) * dt, k = this.keys;
    let gx = 0, gy = 0; // where the keys and the edge of the window want the view to go: -1, 0, 1 (both together: twice as fast, as it was)
    if (k.has('arrowleft') || k.has('a')) gx--;
    if (k.has('arrowright') || k.has('d')) gx++;
    if (k.has('arrowup') || k.has('w')) gy--;
    if (k.has('arrowdown') || k.has('s')) gy++;
    if (this.edge && !ACCESS.edge && !this.app.paused && !this.game.over && !this.pointers.size && !this.miniDrag) {
      const [x, y] = this.edge, at = 10;
      if (x < at) gx--; else if (x >= innerWidth - at) gx++;
      if (y < at) gy--; else if (y >= innerHeight - at) gy++;
    }
    // The view takes up speed and lets go of it within a few frames, by the clock: it glides off and comes to rest instead of jumping to full speed and stopping dead.
    const glide = this.glide || (this.glide = [0, 0]), ease = 1 - Math.exp(-dt / 0.055);
    glide[0] += (gx - glide[0]) * ease; glide[1] += (gy - glide[1]) * ease;
    if (!gx && Math.abs(glide[0]) < 0.02) glide[0] = 0; if (!gy && Math.abs(glide[1]) < 0.02) glide[1] = 0;
    if (glide[0] || glide[1]) { R.cam.x += glide[0] * sp; R.cam.y += glide[1] * sp; }
    if (this.view.placing && !this.pointers.size && this.hoverX !== undefined && (this.camX !== R.cam.x || this.camY !== R.cam.y)) this.updateGhost(this.hoverX, this.hoverY); // the plan stays under the pointer while the view moves
    this.camX = R.cam.x; this.camY = R.cam.y;
    for (const m of this.view.markers) m.t += dt;
    if (this.view.markers.length && this.view.markers[0].t > 0.6) this.view.markers.shift();
    // drop dead entities from the selection
    for (const id of this.view.selected) {
      const e = this.game.byId.get(id);
      if (!e || e.dead || (e.owner !== 0 && !this.game.shown(e))) { this.view.selected.delete(id); this.app.ui.dirty = true; }
    }
    if (this.view.placing && this.view.placing.plan) this.planLine();
    else if (this.view.placing) this.view.placing.ok = this.game.canPlace(0, this.view.placing.type, this.view.placing.tx, this.view.placing.ty);
  }
}
