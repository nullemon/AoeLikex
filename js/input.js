// Mouse, touch and keyboard. Turns gestures into selections and game commands.
import { touches } from './boatview.js';
import { flora } from './flora.js';
import { BUILDINGS } from './data.js';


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
    window.addEventListener('keyup', (e) => { this.keys.delete(e.key.toLowerCase()); this.shift = e.shiftKey; this.ctrl = e.ctrlKey || e.metaKey; });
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
        const e0 = this.game.map.inside(i, j) && this.game.byId.get(this.game.map.occ[this.game.map.idx(i, j)]), foe = e0 && e0.owner === 1 && this.game.shown(e0) ? e0 : null;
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
  entityAt(px, py, touch) {
    const g = this.game, R = this.app.renderer, z = R.cam.zoom, pad = touch ? 10 : 3;
    let best = null, by = -1e9;
    for (const e of g.ents) {
      if (e.kind !== 'unit' || e.dead || !g.shown(e)) continue;
      const [sx, sy] = R.project(e.x, e.y);
      if (e.def.boat) { const [wx, wy] = R.pick(px, py); if (touches(e, wx, wy, touch ? 0.35 : 0.15) && sy > by) { by = sy; best = e; } continue; }
      const w = (9 + e.def.radius * 24) * z + pad, h = this.app.sprites.unitTop(e.type) * z;
      if (Math.abs(px - sx) <= w && py >= sy - h - pad && py <= sy + 8 * z + pad && sy > by) { by = sy; best = e; }
    }
    if (best) return best;
    for (const e of g.ents) { // deer and sheep (js/herds.js). The other animals are only a picture: nobody can choose or harm them
      if (e.kind !== 'beast' || e.dead || !g.shown(e)) continue;
      const [sx, sy] = R.project(e.x, e.y), h = e.body ? 16 : e.def.family === 'deer' ? 46 : 32;
      if (Math.abs(px - sx) <= 19 * z + pad && py >= sy - h * z - pad && py <= sy + 7 * z + pad && sy > by) { by = sy; best = e; }
    }
    if (best) return best;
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
    return null;
  }
  ownUnits() {
    const out = [];
    for (const id of this.view.selected) {
      const e = this.game.byId.get(id);
      if (e && !e.dead && e.kind === 'unit' && e.owner === 0 && !(e.def.unarmed && e.fled)) out.push(e);
    }
    return out;
  }
  selectedEnts() {
    const out = [];
    for (const id of this.view.selected) { const e = this.game.byId.get(id); if (e && !e.dead) out.push(e); }
    return out;
  }
  setSelection(list, add) {
    const s = this.view.selected;
    this.view.gather = false;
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
    if (!p.moved && Math.hypot(x - p.sx, y - p.sy) > (p.type === 'touch' ? 9 : p.button === 2 ? 18 : 8)) p.moved = true; // a hand in a hurry slips a little: a right click stays an order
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
    if (p.end && v.placing && v.placing.plan) { v.placing[p.end] = this.tileAt(x, y); this.planLine(); return; }
    const panning = !(v.boxMode && p.button === 0) && (p.type !== 'mouse' || p.button !== 2 || v.placing); // the left button held moves the land, the right button held draws the box; after "Select" the left one draws it too
    if (panning) { R.cam.x -= dx / R.cam.zoom; R.cam.y -= dy / R.cam.zoom; if (v.placing && p.type === 'mouse') this.updateGhost(x, y); return; }
    v.box = { x0: Math.min(p.sx, x), y0: Math.min(p.sy, y), x1: Math.max(p.sx, x), y1: Math.max(p.sy, y) };
  }
  cancel(e) {
    this.pointers.delete(e.pointerId);
    this.view.box = null;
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
      v.box = null;
      if (list.length || p.button !== 2) this.setSelection(list, this.shift); // an empty box of the right button leaves the chosen as they are
      if (v.boxMode) { v.boxMode = false; this.app.ui.dirty = true; }
      return;
    }
    if (p.end && v.placing && v.placing.plan) { this.dropLine(p); return; }
    if (p.moved) return;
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
      if (!touch) this.place();
      return;
    }
    const ent = this.entityAt(p.x, p.y, touch);
    if (v.gather) { v.gather = false; this.app.ui.dirty = true; this.command(p.x, p.y, ent); return; }
    if (!touch && p.button === 2) { this.command(p.x, p.y, ent); return; }
    if (v.amove && this.ownUnits().length) { this.command(p.x, p.y, ent && ent.owner > 0 ? ent : null); return; } // after Q the left button or a tap sends them, also past their own men and walls
    if (touch) this.tap(p.x, p.y, ent); else this.click(ent, e.ctrlKey || e.metaKey);
  }

  click(ent, all) {
    const now = performance.now();
    if (!ent) { if (!this.shift) this.setSelection([]); return; }
    if (this.shift && ent.kind === 'unit' && this.view.selected.has(ent.id)) { this.view.selected.delete(ent.id); this.app.ui.dirty = true; return; } // Shift takes one out again
    if (ent.owner === 0 && (all || (this.lastTap.type === ent.type && now - this.lastTap.t < 350))) { this.selectSameType(ent); return; }
    this.lastTap = { t: now, type: ent.type };
    this.setSelection([ent], this.shift && ent.owner === 0 && this.ownUnits().length > 0 && ent.kind === 'unit');
  }
  tap(x, y, ent) {
    const now = performance.now(), units = this.ownUnits(), sel = this.selectedEnts();
    if (ent && ent.owner === 0) {
      if (this.lastTap.type === ent.type && now - this.lastTap.t < 380) { this.selectSameType(ent); return; }
      this.lastTap = { t: now, type: ent.type };
      const vill = units.some((u) => u.type === 'villager');
      const needsWork = ent.kind === 'building' && (!ent.built || ent.hp < ent.maxHp || ent.type === 'farm' || (ent.def.dropsite && units.some((u) => u.carry)));
      if (vill && needsWork && !this.view.selected.has(ent.id)) { this.command(x, y, ent); return; }
      this.setSelection([ent]);
      return;
    }
    if (units.length) { this.command(x, y, ent); return; }
    if (sel.length && sel[0].owner === 0 && sel[0].kind === 'building' && sel[0].def.trains) { this.command(x, y, ent); return; }
    this.setSelection(ent ? [ent] : []);
  }

  // Smart order for the current selection at a point / entity.
  command(px, py, ent) {
    const g = this.game, v = this.view, R = this.app.renderer;
    const [wx, wy] = R.pick(px, py);
    const units = this.ownUnits();
    const mark = (x, y, color) => v.markers.push({ x, y, color, t: 0 });
    if (!units.length) {
      const blds = this.selectedEnts().filter((b) => b.owner === 0 && b.kind === 'building' && b.def.trains);
      if (!blds.length || !g.map.inside(Math.floor(wx), Math.floor(wy))) return;
      for (const b of blds) g.cmdRally(b, ent ? ent.x : wx, ent ? ent.y : wy, ent && (ent.kind === 'node' || ent.kind === 'beast') ? ent : null);
      mark(ent ? ent.x : wx, ent ? ent.y : wy, '#ffffff');
      this.app.ui.toast('Gathering point set');
      return;
    }
    if (ent && ent.owner === 0 && g.shelters(ent) && this.goIn(units, ent, mark)) return;
    const vills = units.filter((u) => u.type === 'villager'), army = units.filter((u) => u.type !== 'villager');
    let told = ent && vills.length && !army.length && (ent.kind === 'node' || ent.kind === 'beast' || ent.kind === 'building') ? 'work' : v.amove && army.length ? 'fight' : 'go';
    if (ent && ent.owner > 0 && !ent.fled) {
      const far = v.amove ? army.filter((u) => Math.hypot(u.x - ent.x, u.y - ent.y) > 12) : []; // those a long way off march there together, fight what they meet, and then go for it
      if (far.length > 1) { g.cmdMove(far, ent.x, ent.y, true, false, true); for (const u of far) u.order.then = { t: 'attack', id: ent.id }; }
      g.cmdAttack(far.length > 1 ? units.filter((u) => !far.includes(u)) : units, ent);
      told = 'fight'; mark(ent.x, ent.y, '#ff5a4d');
    } else if (ent && (ent.kind === 'node' || ent.kind === 'beast')) {
      if (vills.length) g.cmdGather(vills, ent);
      if (army.length) g.cmdMove(army, wx, wy, v.amove, false, v.amove);
      mark(ent.x, ent.y, '#ffd35a');
    } else if (ent && ent.owner === 0 && ent.kind === 'building') {
      if (vills.length) {
        if (!ent.built || ent.hp < ent.maxHp) g.cmdBuild(vills, ent);
        else if (ent.type === 'farm') {
          const more = vills.length - g.ents.filter((e) => e.type === 'farm' && e.owner === 0 && e.built && !e.dead && Math.hypot(e.x - ent.x, e.y - ent.y) < 12 && !(g.farmBusy(e) && !vills.some((u) => u.id === e.worker))).length;
          if (more > 0 && !g.ents.some((e) => e.type === 'berry' && !e.dead && Math.hypot(e.x - ent.x, e.y - ent.y) < 12)) this.app.ui.toast('One villager works each field. Build more fields for the others.', 'bad');
          g.cmdGather(vills, ent);
        }
        else if (ent.def.dropsite) { for (const u of vills) if (u.carry) { u.order = { t: 'return', then: null }; u.path = null; } else g.cmdMove([u], wx, wy); }
        else g.cmdMove(vills, wx, wy);
      }
      if (army.length) g.cmdMove(army, wx, wy, false);
      mark(ent.x, ent.y, '#7dff7d');
    } else {
      if (!g.map.inside(Math.floor(wx), Math.floor(wy))) return;
      g.cmdMove(units, wx, wy, v.amove, this.shift, v.amove);
      mark(wx, wy, v.amove ? '#ff9a4d' : '#7dff7d');
    }
    if (v.amove && !this.shift) { v.amove = false; this.app.ui.dirty = true; }
    this.app.audio.play('order'); this.app.cries.answer(g, units, told);
  }

  // ---------------------------------------------------------------- building placement
  startPlacing(type) {
    const R = this.app.renderer;
    this.view.placing = { type, tx: 0, ty: 0, ok: false };
    if (BUILDINGS[type].line) Object.assign(this.view.placing, { a: null, b: null, plan: { tiles: [], n: 0, cost: {} } });
    this.updateGhost(this.hoverX ?? R.vw / 2, this.hoverY ?? R.vh * 0.42);
    this.app.ui.dirty = true;
  }
  updateGhost(px, py) {
    const pl = this.view.placing, [wx, wy] = this.app.renderer.pick(px, py);
    if (pl.plan) { this.hoverTile = [Math.floor(wx), Math.floor(wy)]; if (pl.a) pl.b = this.hoverTile; this.planLine(); return; }
    if (BUILDINGS[pl.type].door && !pl.turned) { // lie along the wall it is put on
      const walls = (di, dj) => [-2, -1, 1, 2].filter((n) => this.game.wallAt(Math.floor(wx) + di * n, Math.floor(wy) + dj * n, 0)).length, x = walls(1, 0), y = walls(0, 1);
      if (x !== y) pl.type = x > y ? 'gate_x' : 'gate_y';
    }
    const def = BUILDINGS[pl.type];
    pl.tx = Math.round(wx - (def.w || def.size) / 2); pl.ty = Math.round(wy - (def.h || def.size) / 2);
    pl.ok = this.game.canPlace(0, pl.type, pl.tx, pl.ty);
  }
  // Turn a gate the other way, about its middle.
  turnPlacing() {
    const pl = this.view.placing;
    if (!pl || !BUILDINGS[pl.type].door) return;
    const s = pl.type === 'gate_x' ? 1 : -1; // from lying along x to lying along y, or back
    pl.type = s > 0 ? 'gate_y' : 'gate_x'; pl.tx += 2 * s; pl.ty -= 2 * s; pl.turned = true;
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
    pl.plan = one && (pl.a || !touch) ? this.game.wallLine(0, one, pl.b || one) : { tiles: [], n: 0, cost: {} };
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
      if (!pl.a) { this.app.ui.toast('First choose where the wall begins'); return; }
      const row = this.game.placeLine(0, pl.a, pl.b, builders);
      pl.second = false;
      if (typeof row === 'string') { this.app.ui.toast(row); this.app.audio.play('error'); } else { this.app.audio.play('place'); pl.done = true; }
      pl.a = pl.b = null; this.planLine(); this.app.ui.dirty = true; // ready for the next row
      return;
    }
    const res = this.game.placeBuilding(0, pl.type, pl.tx, pl.ty, builders);
    if (typeof res === 'string') { if (!this.app.renderer.refusal(this.game, pl)) this.app.ui.toast(res); this.app.audio.play('error'); return; } // it stays in the hand for a better place; why not stands over it (js/render.js), and the way out in the advice below
    this.app.audio.play('place'); this.app.cries.answer(this.game, builders || [], 'work');
    if (!this.shift) this.stopPlacing();
    else pl.ok = false;
  }
  stopPlacing() { this.view.placing = null; this.app.ui.dirty = true; }

  // Right click or tap on the own hall or a tower: those on foot go in. Villagers who have something to deliver or to mend do that first. False: nobody of these goes in.
  goIn(units, b, mark) {
    const g = this.game, go = units.filter((u) => g.walksIn(u, b) && !(u.type === 'villager' && b.def.boat ? 0 : u.type === 'villager' && (b.hp < b.maxHp || (u.carry && b.def.dropsite)))), rest = units.filter((u) => !go.includes(u));
    if (!go.length) return false;
    if ((b.guests ? b.guests.length : 0) >= b.def.room) { this.app.ui.toast('No more room inside'); this.app.audio.play('error'); return true; }
    g.cmdEnter(go, b);
    for (const u of rest) {
      if (u.type !== 'villager') g.cmdMove([u], b.x, b.y);
      else if (b.hp < b.maxHp) g.cmdBuild([u], b);
      else { u.order = { t: 'return', then: null }; u.path = null; }
    }
    mark(b.x, b.y, '#7dff7d'); this.app.audio.play('order'); this.app.cries.answer(g, units, 'go');
    return true;
  }
  // ---------------------------------------------------------------- keyboard
  keydown(e) {
    if (!this.game || e.target.tagName === 'INPUT') return;
    const k = e.key.toLowerCase();
    this.shift = e.shiftKey; this.ctrl = e.ctrlKey || e.metaKey;
    this.keys.add(k);
    const app = this.app, v = this.view;
    if (k === 'escape') {
      if (app.paused) app.togglePause();
      else if (v.placing) this.stopPlacing();
      else if (v.amove || v.boxMode || v.gather) { v.amove = v.boxMode = v.gather = false; app.ui.dirty = true; }
      else if (v.selected.size) this.setSelection([]);
      else app.togglePause();
    } else if (k === 'p') app.togglePause();
    else if (app.paused) return;
    else if (k === 'h') app.goHome(true);
    else if (k === '+' || k === '=') app.renderer.zoomStep(1);
    else if (k === '-' || k === '_') app.renderer.zoomStep(-1);
    else if (k === '0' && !e.ctrlKey && !e.metaKey) app.renderer.zoomStep(0);
    else if (k === '.') app.nextIdle();
    else if (k === ',') app.selectArmy();
    else if (k === 'q' && this.ownUnits().some((u) => u.type !== 'villager')) { v.amove = !v.amove; app.ui.dirty = true; }
    else if (k === 'r' && v.placing) this.turnPlacing();
    else if (k === 'x') { app.game.cmdStop(this.ownUnits()); }
    else if (k === 'delete') app.deleteSelected();
    else if (k === ' ') {
      const s = this.selectedEnts()[0];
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
        all[n] = [...new Set([...(this.shift ? live : []), ...now].map((o) => o.id))];
        app.ui.toast(`Group ${n}: ${all[n].length}`); app.audio.play('click');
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
    const list = this.game.ents.filter((b) => b.kind === 'building' && b.owner === 0 && b.built && !b.dead && b.type !== 'town' && b.def.trains && b.def.trains.length).sort((a, b) => (a.type < b.type ? -1 : a.type > b.type ? 1 : a.id - b.id));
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
    if (this.edge && !this.app.paused && !this.game.over && !this.pointers.size && !this.miniDrag) {
      const [x, y] = this.edge, at = 5;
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
