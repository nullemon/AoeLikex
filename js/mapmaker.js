// The Map Builder: a player paints a land of the game's own ground, trees and goods, sets the start places, has it checked, and plays on it. Loaded only when its board is pressed.
//   openMaker(app)        the first sheet: a new land, a region of the game, or one of the player's own maps
//   openMaker(app, id)    straight to the own map with this id
// The land on the screen is the game's own: a Game without people (js/game.js) drawn by the game's renderer. What is being made is a Sketch (js/ownmap.js); a stroke changes the
// sketch, and only the land round the stroke is reckoned and painted anew (renew). Names of maps come from files and are only ever put in as text.
import { TILE_W, TILE_H } from './data.js';
import { Game } from './game.js';
import { REGIONS } from './regions.js';
import { relief } from './lands.js';
import { groundFields, heave, scatter, roads, byTile, again, SHELF } from './ground.js';
import { course, rivers } from './water.js';
import { stamped, freshImage, freshJson } from './fresh.js';
import { PICS } from './grove.js';
import { TREES } from './trees.js';
import * as O from './ownmap.js';
import { BUILDINGS } from './data.js';
import { NAMES as BRIDGES, KINDS, unseen, covers, lay, middle, sizeOf } from './bridges.js';
import { aside, close } from './lanes.js';
import { clad } from './cloths.js';

const HW = TILE_W / 2, HH = TILE_H / 2, $ = (id) => document.getElementById(id);
const COUNTRY = { ganges: 'Ganges plain', mewar: 'Mewar', kaveri: 'Kaveri', punjab: 'Punjab', narmada: 'Narmada', godavari: 'Godavari', odisha: 'Odisha', tungabhadra: 'Tungabhadra' };
const SIZE = { 161: 'Small', 188: 'Medium', 219: 'Large' }, CLOTH = [0, 1, 2, 3], OWNER = [0, 1, 2, 3]; // red, blue, yellow, green (COLOURS), worn as long as the builder is open; OWNER: whose dye the pictures of js/sprites.js take for it
const BRUSH = [['One tile', { ground: 0, wood: 0, goods: 0, wipe: 0.4 }], ['Small', { ground: 2.2, wood: 2, goods: 1.3, wipe: 2 }], ['Large', { ground: 5, wood: 4.6, goods: 2.2, wipe: 4.6 }]];
const FIELD = [[3, 3], [5, 4], [7, 6]], FREE = 5; // FREE: round a start place there is never rock, water or a tree

// what can be put down: [key, name, what it is, what the line below the land says]
const say = { ground: 'Hold the left button and paint.', wood: 'Hold the left button and paint trees.', goods: 'Click for one. A larger brush places several.', one: 'Click to place it.' };
const KITS = [
  ['ground', 'Ground', [['g0', 'Grass'], ['g1', 'Dry earth'], ['g2', 'Sand'], ['g3', 'Woodland', 'Forest floor with leaves. It grows no trees by itself.'], ['g4', 'Slope', 'Rough, stony ground. People can walk on it.'], ['g5', 'Rock hill', 'Paint a wide patch and it grows into a hill. Nobody can walk on it.'], ['g6', 'Water', () => `Rivers, lakes, the sea. Only a ford${KINDS.some((k) => !unseen[k]) ? ' or a bridge' : ''} leads across.`], ['g7', 'Ford', 'Shallow water. People and animals can cross here.'], ['o:wood', BRIDGES.wood, 'Click on water between two banks. Boats stop at it. Click it again to turn it.'], ['o:stone', BRIDGES.stone, 'Click on water between two banks. Boats pass under it. Click it again to turn it.']]],
  ['trees', 'Trees', [['mix', 'Wild wood', 'A wood with the trees of this country.'], ...O.WOOD.map((k, n) => ['w' + n, O.NAMES[k]]), ['s:banyan', 'Holy banyan', 'A holy tree. Nobody can cut it down.'], ['s:peepal', 'Holy pipal', 'A holy tree. Nobody can cut it down.'], ['s:khejri', 'Holy khejri', 'A holy tree. Nobody can cut it down.']]],
  ['goods', 'Goods', [['t2', 'Gold'], ['t1', 'Stone'], ['t3', 'Fruit']]],
  ['beasts', 'Animals', [['h:deer', 'Deer', 'A small herd. Villagers can hunt them.'], ['h:sheep', 'Sheep', 'A small flock. Villagers can take them for food.'], ['s:cow', 'Cow and calf', 'They live here. Nobody hunts them.'], ['s:cow3', 'Cows', 'They live here. Nobody hunts them.'], ['s:buffalo', 'Buffalo', 'It bathes in water. Nobody hunts it.'], ['s:goat', 'Goats', 'They live here. Nobody hunts them.'], ['s:buck', 'Blackbuck', 'They live here. Nobody hunts them.'], ['s:langur', 'Langurs', 'They live here. Nobody hunts them.'], ['s:peafan', 'Peafowl', 'They live here. Nobody hunts them.']]],
  ['village', 'Village', [['hut', 'Hut', 'A village house. It belongs to nobody.'], ['field', 'Field', 'Click to place it. The brush sets its size.'], ['road', 'Road', 'Hold the left button and draw it.'], ['s:well', 'Well'], ['s:cart', 'Cart'], ['s:haystack', 'Haystack'], ['s:pond', 'Pond']]],
  ['sides', 'Kingdoms', [['k0', 'Start 1', 'Here the player begins.'], ['k1', 'Start 2'], ['k2', 'Start 3'], ['k3', 'Start 4'], ['b:house', 'House', 'A finished house of the chosen kingdom.'], ['b:tower', 'Tower', 'A finished tower of the chosen kingdom.'], ['b:wall', 'Wall', 'Hold the left button and draw it.'], ['b:gate', 'City Gate', 'Place it in a wall. Click it again to turn it.']]],
  ['town', 'Town', [['b:smithy', 'Weapon Smithy', 'A finished smithy of the chosen kingdom.'], ['b:arogya', 'House of Healing', 'A finished House of Healing of the chosen kingdom.'], ['b:fort', 'Fort', 'A finished fort of the chosen kingdom. At most three for each.'], ['b:fence', 'Bamboo Fence', 'Hold the left button and draw it.'], ['b:fence_gate', 'Bamboo Gate', 'Place it in a fence. Click it again to turn it.'], ['b:sarai', 'Rest House', 'It belongs to nobody. Soldiers who stay there alone earn gold.']]],
];
const SHORT = { 'Cow and calf': 'Cow, calf', 'House of Healing': 'Healing', 'Weapon Smithy': 'Smithy', 'Bamboo Fence': 'Fence', 'Bamboo Gate': 'Gate', 'Rest House': 'Inn', 'Wooden bridge': 'Bridge', 'Stone bridge': 'Bridge', 'Wild wood': 'Mixed', 'Areca palm': 'Areca', 'Hollow tree': 'Hollow', 'Old with vines': 'Old tree', 'Holy banyan': 'Banyan', 'Holy pipal': 'Pipal', 'Holy khejri': 'Khejri' }; // what fits on a tile; the whole name stands above the panel
const typeOf = (tool) => { const n = tool.slice(2); return n.endsWith('gate') ? n + '_x' : n; }, hides = ([t]) => (t[0] === 'b' ? !!BUILDINGS[typeOf(t)].unseen : t[0] === 'o' && unseen[t.slice(2)]); // nothing is offered before its pictures are there (js/standins.js)
const kitsNow = () => KITS.map(([key, name, all]) => [key, name, all.filter((q) => !hides(q))]).filter((k) => k[2].length), ageOf = (name) => Math.max(1, BUILDINGS[name].was || BUILDINGS[name].age || 1);
const kindOfTool = (t) => (t === 'wipe' ? 'wipe' : t[0] === 'g' ? 'ground' : t === 'mix' || /^w\d/.test(t) ? 'wood' : /^t\d/.test(t) ? 'goods' : 'one');
const make = (tag, cls, text, more) => { const e = document.createElement(tag); if (tag === 'button') e.type = 'button'; if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return Object.assign(e, more); };
const NAP = 230; // so many thousandths of a second lie between two reckonings of the ground while a stroke goes on

let open = null;
export async function openMaker(app, id = null) {
  if (open) return open; const css = new Promise((ok) => { if ($('mapmaker-css')) return ok(); const l = make('link'); l.id = 'mapmaker-css'; l.rel = 'stylesheet'; l.href = stamped('css/mapmaker.css'); l.onload = l.onerror = ok; document.head.append(l); });
  open = new Maker(app); await css; open.show(id); return open;
}

export class Maker {
  constructor(app) {
    this.app = app; this.R = app.renderer; this.S = this.G = null; this.tool = 'g3'; this.kit = 'ground'; this.brush = 1; this.side = 0; this.id = null; this.changed = false; this.most = app.playOwn ? O.SIDES : 2; // more than two sides only where Single Player (js/single.js) can seat them
    this.keys = new Set(); this.glide = [0, 0]; this.edge = null; this.at = null; this.stroke = null; this.view = { selected: new Set(), hover: null, markers: [], placing: null, box: null };
    this.past = []; this.future = []; this.wet = new Map(); this.pics = {}; this.seen = new Map(); this.tiles = {};
    this.build(); this.listen();
  }

  // ------------------------------------------------------------ the page
  build() {
    const box = this.box = make('section'); box.id = 'mapmaker'; box.setAttribute('aria-label', 'Map Builder');
    this.pad = make('div', 'pad'); const top = this.top = make('header'), bar = this.bar = make('footer');
    const press = (name, title, run, cls = 'plain') => { const b = make('button', cls, name, { title, onclick: () => { b.blur(); run(); } }); return b; };
    this.b = { name: press('', 'Give the map another name', () => this.rename(), 'plain mapname'), undo: press('Undo', 'Take the last step back (Ctrl+Z)', () => this.back()), redo: press('Redo', 'Do it again (Ctrl+Y)', () => this.forth()), check: press('Check', 'Is it a fair place to play?', () => this.check()), keep: press('Keep', 'Keep this map in the browser (Ctrl+S)', () => this.keep()), play: press('Play', 'Play on this map against the computer', () => this.play(), 'primary'), menu: press('Menu', 'New map, files, leave (Escape)', () => this.menu()) };
    const group = (...all) => { const g = make('div', 'pair'); g.append(...all); return g; }; top.append(this.b.name, group(this.b.undo, this.b.redo), make('i'), group(this.b.check, this.b.keep), this.b.play, this.b.menu);
    this.kits = make('nav', 'kits'); this.kits.setAttribute('aria-label', 'What to place'); this.list = make('div', 'list'); this.list.setAttribute('role', 'group'); this.list.title = 'Turn the wheel here to see more';
    this.sizes = make('div', 'sizes'); const mini = this.minibox = make('div', 'mini'); this.mini = make('canvas'); this.mini.setAttribute('aria-label', 'Map overview');
    mini.append(this.mini, make('button', 'medal in', undefined, { title: 'Zoom in (+ or mouse wheel)', ariaLabel: 'Zoom in', onclick: () => this.R.zoomStep(1) }), make('button', 'medal out', undefined, { title: 'Zoom out (- or mouse wheel)', ariaLabel: 'Zoom out', onclick: () => this.R.zoomStep(-1) }));
    bar.append(this.kits, this.list, this.sizes, mini); this.line = make('p', 'toast says'); this.line.setAttribute('role', 'status');
    this.dim = make('div', 'screen dim'); this.dim.hidden = true; this.file = make('input', '', undefined, { type: 'file', accept: '.json,.aoimap,application/json', hidden: true }); this.file.onchange = () => { const f = this.file.files[0]; this.file.value = ''; if (f) this.load(f); };
    box.append(this.pad, top, bar, this.line, this.dim, this.file); $('app').append(box);
  }
  listen() {
    const { pad, mini } = this, on = (what, name, run, how) => { what.addEventListener(name, run, how); this.off.push(() => what.removeEventListener(name, run, how)); }; this.off = [];
    on(pad, 'contextmenu', (e) => e.preventDefault()); on(pad, 'pointerdown', (e) => this.down(e)); on(pad, 'pointermove', (e) => this.move(e));
    on(pad, 'pointerup', (e) => this.up(e)); on(pad, 'pointercancel', (e) => this.up(e)); on(pad, 'pointerleave', () => { if (!this.stroke && !this.drag) this.at = null; });
    on(pad, 'wheel', (e) => { e.preventDefault(); this.R.zoomBy(e.clientX, e.clientY, Math.exp(-Math.max(-200, Math.min(200, e.deltaMode ? e.deltaY * 33 : e.deltaY)) * 0.0016)); }, { passive: false });
    const jump = (e) => { const r = mini.getBoundingClientRect(); this.R.centerOn(...this.R.miniPick(e.clientX - r.left, e.clientY - r.top)); };
    on(mini, 'pointerdown', (e) => { mini.setPointerCapture(e.pointerId); this.jumping = true; jump(e); }); on(mini, 'pointermove', (e) => { if (this.jumping) jump(e); }); on(mini, 'pointerup', () => { this.jumping = false; });
    on(window, 'pointermove', (e) => { this.edge = e.pointerType === 'mouse' ? [e.clientX, e.clientY] : null; }); on(document.documentElement, 'pointerleave', () => { this.edge = null; });
    on(window, 'keydown', (e) => this.key(e), true); on(window, 'keyup', (e) => this.keys.delete(e.key.toLowerCase()), true); on(window, 'blur', () => { this.keys.clear(); this.edge = null; });
    on(window, 'resize', () => { this.app.fit(); this.fit(); }); on(window, 'pagehide', () => { if (this.changed && this.S) this.keep(true); });
    on(this.list, 'scroll', () => this.edges()); on(window, 'resize', () => this.edges());
    on(this.list, 'wheel', (e) => { if (!e.deltaX) { this.list.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false });
  }
  key(e) {
    if (e.target.tagName === 'INPUT') { e.stopPropagation(); if (e.key === 'Enter') e.target.enter?.(); else if (e.key === 'Escape') this.shut?.(); return; } const k = e.key.toLowerCase(), cmd = e.ctrlKey || e.metaKey;
    if (!this.dim.hidden) { if (k === 'escape' && this.shut) { e.preventDefault(); this.shut(); } e.stopPropagation(); return; } e.stopPropagation(); if (!this.S) return;
    if (cmd) { if (k === 'z' || k === 'y' || k === 's') e.preventDefault(); if (k === 'z' && !e.shiftKey) this.back(); else if (k === 'y' || k === 'z') this.forth(); else if (k === 's') this.keep(); return; }
    if (k === 'escape') this.menu(); else if (k === '1' || k === '2' || k === '3') this.take(this.tool, +k - 1); else if (k === '+' || k === '=') this.R.zoomStep(1); else if (k === '-') this.R.zoomStep(-1); else this.keys.add(k);
    if (k.startsWith('arrow')) e.preventDefault();
  }
  fit() { const R = this.R; R.padTop = this.top.getBoundingClientRect().height; R.padBottom = this.bar.getBoundingClientRect().height; R.grown = this.app.scale; if (this.lent) R.resize(); }

  // The renderer is lent: its small map, its weather and its animals are the builder's for as long as it is open.
  lend() {
    if (this.lent) return; const { R, app } = this, L = app.life; this.lent = { mini: R.mini, mctx: R.mctx, weather: R.weather, folk: R.folk, tall: R.tall, lifeSky: L.weather }; R.mini = this.mini; R.mctx = this.mini.getContext('2d'); R.weather = R.folk = L.weather = null; R.drawMinimap = (g, v) => { Object.getPrototypeOf(R).drawMinimap.call(R, g, v); this.flags(); }; R.tall = { begin() {}, shadows() {}, upTo() {} }; /* tall grass grows when the map is played: here it would jump with every stroke */ R.bits.clear(); app.dress(...CLOTH);
    R.drawTerrain = (ctx, map, ...rest) => { Object.getPrototypeOf(R).drawTerrain.call(R, ctx, map, ...rest); this.wash(ctx); };
    L.shadows = (ctx, game) => { this.ring(ctx); Object.getPrototypeOf(L).shadows.call(L, ctx, game); }; L.sights = (game, l, r, t, b, out) => { Object.getPrototypeOf(L).sights.call(L, game, l, r, t, b, out); this.stand(l, r, t, b, out); };
    L.village = () => { this.cut ??= L.groups.length; }; $('screen-start').hidden = true;
  }
  giveBack() { const { R, app, lent } = this, L = app.life; if (!lent) return; const { lifeSky, ...own } = lent; Object.assign(R, own); L.weather = lifeSky; app.dress(app.cloth); delete R.drawTerrain; delete R.drawMinimap; delete L.shadows; delete L.sights; delete L.village; this.lent = null; R.chunkMap = null; R.job = null; R.miniData = null; L.groups = []; R.bits.clear(); }
  leave(then) {
    cancelAnimationFrame(this.raf); this.giveBack(); for (const f of this.off) f(); this.box.remove(); open = null; this.app.fit(); this.R.resize(); if (then) then(); else { $('screen-start').hidden = false; this.app.title?.begin?.(); }
  }

  // ------------------------------------------------------------ sheets
  sheet(title, cls = '') { this.keys.clear(); const s = make('div', 'sheet closed ' + cls); s.append(make('h2', '', title)); this.dim.replaceChildren(s); this.dim.hidden = false; this.shut = null; return s; }
  close() { this.dim.hidden = true; this.dim.replaceChildren(); this.shut = null; }
  ask(title, text, ...answers) { // [name, what happens]; the first one is the main one
    const s = this.sheet(title, 'small'), row = make('div', 'answers'); s.append(make('p', 'tale', text)); answers.forEach(([name, run], n) => row.append(make('button', n ? 'plain' : 'primary', name, { onclick: () => { this.close(); run?.(); } }))); s.append(row); row.firstChild.focus({ focusVisible: false }); this.shut = () => { this.close(); answers[answers.length - 1][1]?.(); };
  }
  safely(run) { if (!this.changed) return run(); this.ask('Keep this map first?', 'The last changes are not kept yet.', ['Keep it', () => { if (this.keep()) run(); }], ['Do not keep', () => { this.changed = false; run(); }], ['Go back']); }
  show(id) {
    if (id) { const d = O.ownMap(id); if (d) { this.begin(O.read(d), id); return; } }
    const s = this.sheet('Build a Map', 'wide'), cols = make('div', 'cols'), left = make('div', 'half'), right = make('div', 'half'); let size = 188, key = this.S?.country || 'ganges';
    const sizes = make('div', 'row'), paint = () => { [...sizes.children].forEach((b) => b.setAttribute('aria-pressed', +b.dataset.size === size)); [...lands.children].forEach((b) => b.setAttribute('aria-pressed', b.dataset.key === key)); };
    for (const n of O.SIZES) { const b = make('button', '', SIZE[n], { onclick: () => { size = n; paint(); } }); b.dataset.size = n; sizes.append(b); }
    const lands = make('div', 'lands8 row'); for (const k in REGIONS) { const b = make('button', '', COUNTRY[k] || k, { onclick: () => { key = k; paint(); } }); b.dataset.key = k; lands.append(b); }
    const start = make('div', 'answers two'); start.append(make('button', 'primary', 'Empty land', { title: 'Grass from edge to edge, in the colours of this country', onclick: () => this.begin(new O.Sketch(size, key, 'My map')) }), make('button', 'primary', 'Ready land', { title: 'Rivers, hills and woods as the game makes them. Each time another one', onclick: () => this.region(key, size) }));
    left.append(make('h3', '', 'New map'), make('p', '', 'How large?'), sizes, make('p', '', 'In which country?'), lands, make('p', 'note', 'Place trees, gold, rivers and hills just as you like. Empty land is all grass. Ready land already has rivers, hills and woods.'), start);
    const list = make('div', 'mine'), mine = O.ownMaps(); right.append(make('h3', '', 'My maps'), list); if (!mine.length) list.append(make('p', 'note', 'No map is kept here yet.'));
    for (const m of mine) {
      const row = make('div', 'one'), b = make('button', 'battle', undefined, { onclick: () => { const d = O.ownMap(m.id); if (d) this.begin(O.read(d), m.id); else this.ask('This map cannot be opened', 'It is damaged.', ['Good', () => this.show()]); } }), i = make('img', '', undefined, { alt: '' }), t = make('span'); if (m.picture) i.src = m.picture; else i.src = stamped('assets/ui/size2.webp');
      t.append(make('b', '', m.name), `${SIZE[m.size]}, ${m.sides} ${m.sides === 1 ? 'start' : 'starts'}`); b.append(i, t); row.append(b, make('button', 'plain', 'Delete', { onclick: () => this.ask('Delete this map?', `${m.name} will be gone for good.`, ['Delete it', () => { O.drop(m.id); if (this.id === m.id) { this.id = null; this.changed = true; } this.show(); }], ['Keep it', () => this.show()]) })); list.append(row);
    }
    const foot = make('div', 'answers two'); foot.append(make('button', 'plain', 'Open a file', { onclick: () => this.file.click() }), make('button', 'plain', this.S ? 'Go on building' : 'Back to the menu', { onclick: () => (this.S ? this.close() : this.leave()) })); right.append(foot);
    cols.append(left, right); s.append(cols); paint(); this.shut = () => (this.S ? this.close() : this.leave());
  }
  menu() {
    const s = this.sheet('Menu', 'small'), all = make('div', 'answers tall'), b = (name, run, cls = 'plain') => all.append(make('button', cls, name, { onclick: () => { this.close(); run(); } }));
    b('Go on building', () => {}, 'primary'); b('New map or another map', () => this.safely(() => this.show())); b('Save as a file', () => this.save()); b('Open a file', () => this.safely(() => this.file.click())); b('How to build', () => this.help()); b('Leave the Map Builder', () => this.safely(() => this.leave())); s.append(all); this.shut = () => this.close();
  }
  help() {
    const s = this.sheet('How to build', ''), l = make('dl', 'tale keys'); for (const [k, v] of [['Left button', 'paint or place'], ['Right button', 'hold it and drag to move the view'], ['Wheel', 'zoom'], ['Edge of the screen, arrow keys', 'move the view'], ['1, 2, 3', 'the brush: one tile, small, large'], ['Ctrl+Z, Ctrl+Y', 'undo, redo'], ['Ctrl+S', 'keep the map'], ['Remove', 'takes away what stands there. On empty ground it brings back the grass']]) l.append(make('dt', '', k), make('dd', '', v));
    const a = make('div', 'answers'); a.append(make('button', 'primary', 'Good', { onclick: () => this.close() })); s.append(l, a); this.shut = () => this.close();
  }
  rename(then) {
    const s = this.sheet('Name of the map', 'small'), i = make('input', 'field', undefined, { type: 'text', maxLength: 40, value: this.S.name, spellcheck: false }), a = make('div', 'answers'), ok = () => { const n = O.cleanName(i.value); if (n !== this.S.name) { this.S.name = n; this.changed = true; } this.close(); this.tell(); then?.(); };
    i.enter = ok; // Enter, see key()
    a.append(make('button', 'primary', 'Good', { onclick: ok }), make('button', 'plain', 'Go back', { onclick: () => this.close() })); s.append(i, a); i.focus(); i.select(); this.shut = () => this.close();
  }
  check(before) { // before: what happens if the player wants to go on all the same
    this.flush(); const all = O.review(this.S), bad = all.filter((q) => q.bad), s = this.sheet(all.length ? 'What is missing' : 'This map is fair', all.length ? '' : 'small'), l = make('div', 'faults tale'), a = make('div', 'answers');
    if (!all.length) l.append(make('p', '', 'Every kingdom has room, wood, food, stone and gold, and they can reach each other.'));
    for (const q of all) { const p = make('div', 'fault'); p.append(make('span', '', q.text)); if (q.x !== null) p.append(make('button', 'plain', 'Show', { onclick: () => { this.close(); this.R.tour([{ x: q.x, y: q.y }], true); } })); l.append(p); }
    if (bad.length) a.append(make('button', 'primary', 'Make it fair for me', { onclick: () => { this.close(); this.mend(before); } })); if (before && this.S.starts.length > 1) a.append(make('button', bad.length ? 'plain' : 'primary', 'Play all the same', { onclick: () => { this.close(); before(); } })); a.append(make('button', all.length ? 'plain' : 'primary', 'Go back', { onclick: () => this.close() })); s.append(l, a); this.shut = () => this.close();
  }
  mend(before) {
    const S = this.S; this.edit(() => { const g = S.ground.slice(), t = S.thing.slice(); this.did = O.mend(S); const G2 = S.ground.slice(), T2 = S.thing.slice(); S.ground.set(g); S.thing.set(t); for (let k = 0; k < g.length; k++) if (g[k] !== G2[k] || t[k] !== T2[k]) this.set(k, G2[k], T2[k]); });
    const left = O.review(S).filter((q) => q.bad || q.what?.startsWith('less')), s = this.sheet(left.length ? 'Nearly fair' : 'Now it is fair', 'small'), l = make('div', 'tale'), a = make('div', 'answers'); for (const q of this.did) l.append(make('p', '', q)); for (const q of left) l.append(make('p', 'bad', q.text)); if (!this.did.length) l.append(make('p', '', 'Nothing had to be added.'));
    if (before) a.append(make('button', 'primary', 'Play', { onclick: () => { this.close(); before(); } })); a.append(make('button', before ? 'plain' : 'primary', 'Go on building', { onclick: () => this.close() })); s.append(l, a); this.shut = () => this.close();
  }

  // ------------------------------------------------------------ keeping and playing
  picture() { const N = this.G.map.size, c = make('canvas', '', undefined, { width: 176, height: 104 }), x = c.getContext('2d'), R = this.R, { W, H } = this.S, k = Math.max(176 / (2 * W), 104 / H); R.miniData = null; R.drawMinimap(this.G, this.view); x.imageSmoothingQuality = 'high'; x.setTransform(k, k / 2, -k, k / 2, 88, 52 - N * k / 2); x.drawImage(R.miniBase, 0, 0); x.setTransform(1, 0, 0, 1, 0, 0);
    this.S.starts.forEach(([i, j], n) => { const f = this.cloth(n, 0); if (f) x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 88 + (i - j) * k - f.ax * 0.45, 52 + (i + j - N) * k / 2 - f.ay * 0.45, f.sw * 0.45, f.sh * 0.45); }); return c.toDataURL('image/jpeg', 0.72); }
  keep(quiet) { this.flush(); this.id ||= O.newId(); const why = O.keep(this.id, this.S, this.picture()); if (!why) this.changed = false; if (!quiet) { if (why) this.ask('Not kept', why, ['Good']); else this.word(`${this.S.name} is kept.`); this.tell(); } return !why; }
  save() { const text = JSON.stringify(O.write(this.S)), a = make('a', '', undefined, { href: URL.createObjectURL(new Blob([text], { type: 'application/json' })), download: this.S.name.replace(/[^\p{L}\p{N} _-]/gu, '').trim().replace(/ +/g, '-').toLowerCase().slice(0, 40) + '.aoimap.json' }); if (a.download.startsWith('.')) a.download = 'my-map' + a.download; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); this.word('The map is saved as a file.'); }
  async load(file) { try { if (file.size > 900000) throw new Error('The file is too large for a map.'); const s = O.read(await file.text()), had = new Set(O.ownMaps().map((m) => m.name)), own = s.name; for (let n = 2; had.has(s.name) && n < 99; n++) s.name = `${own.slice(0, 36).trim()} ${n}`; await this.begin(s); this.changed = true; this.tell(); } catch (e) { const known = /^(The |This |There )/.test(e.message) ? e.message : 'This file is not a map of Legends of India.'; this.ask('This file cannot be opened', known, ['Good', () => { if (!this.S) this.show(); }]); } }
  play() {
    const go = () => { const kept = this.keep(true), { app, id } = this; if (!kept) { this.keep(); return; } this.leave(() => { $('screen-start').hidden = false; app.playOwn(id); }); }; // the panel of Single Player asks for the opponents (js/singleview.js)
    if (O.review(this.S).some((q) => q.bad)) this.check(go); else go();
  }

  // ------------------------------------------------------------ a map is laid on the table
  async region(key, size) {
    this.app.cover(true); this.close(); await new Promise((ok) => setTimeout(ok, 60)); let s; try { await this.land(); const g = new Game({ seed: 1 + Math.floor(Math.random() * 1e6), size, place: key }); s = O.fromGame(g.map, key, g.ents); s.name = COUNTRY[key] || 'My map'; } catch (e) { console.error(e); this.app.cover(false); this.ask('That did not work', 'Please try again.', ['Good', () => this.show()]); return; } await this.begin(s);
  }
  land() { return this.app.sprites.land((n, all) => this.app.far('The land is being laid out.', n, all)); } // whoever opens the builder at once waits for the pictures that follow behind the start screen (js/sprites.js)
  async begin(S, id = null) {
    const { app, R } = this; app.cover(true); this.close(); cancelAnimationFrame(this.raf); await new Promise((ok) => setTimeout(ok, 60)); try { await this.land(); } catch (e) { console.error(e); app.cover(false); this.ask('That did not work', 'Please try again.', ['Good', () => { if (!this.S) this.show(); }]); return; } this.lend();
    this.S = S; this.id = id; this.changed = false; this.past = []; this.future = []; this.wet.clear(); this.stroke = null; this.box.classList.add('on'); document.body.dataset.trim = 1;
    const G = this.G = new Game({ ownMap: O.write(S), saved: { luck: 1 } }), map = G.map; for (const o of map.nodes) G.addNode(o.type, o.i, o.j); G.revealAll(); G.players[0].visible.fill(1); G.fogVersion = (G.fogVersion || 0) + 1; // the whole land in full daylight
     map.land.roads = S.roads; map.land.read = null; this.lives = JSON.stringify([S.sights, S.herds]); this.herds();
    const pool = R.sprites.prepare(G); await Promise.all([pool, this.pictures(), this.woods(new Set([...new Set(map.flora.tree), O.picture('mango', 3, 3)]))]); this.raws = R.sprites.raw; groundFields(map); this.fit(); R.fit(G); R.far = true; R.cam.zoom = Math.max(0.75, Math.min(1, R.homeZoom())); R.zoomTo = null; R.centerOn(...(S.starts[0] || [S.N / 2, S.N / 2])); this.begun(); this.kitsOn(); this.take(this.tool); this.tell();
    this.last = 0; this.flushed = 0; const step = (t) => { this.raf = requestAnimationFrame(step); this.frame(t); }; R.draw(G, this.view, 1, 0); this.raf = requestAnimationFrame(step); app.cover(false);
    if (!S.starts.length) this.word('Paint the land, then set two start places under Kingdoms.');
  }
  begun() { const L = this.app.life; this.cut = null; L.begin(this.G); L.groups.length = Math.min(this.cut ?? 0, L.groups.length); L.air = []; L.nextCall = 1e9; }
  herds() { const G = this.G, old = new Set(G.ents.filter((e) => e.kind === 'beast')); for (const e of old) G.byId.delete(e.id); if (old.size) G.ents = G.ents.filter((e) => !old.has(e)); this.S.herds.forEach(([name, x, y], n) => { for (const [type, a, b] of O.flock(name, x, y)) if (G.herds.free(Math.floor(a), Math.floor(b))) G.herds.add(type, a, b, n, x, y); }); }
  async woods(numbers) { // the pictures of these trees (numbers of PICS); the game itself only keeps those of the land it plays on
    const { sprites } = this.R; await Promise.all([...numbers].map((k) => sprites.man.nodes[PICS[k]]).filter((m) => m && !sprites.raw[m.file]).map((m) => (this.seen.get(m.file) ? Promise.resolve(this.seen.get(m.file)) : freshImage('assets/sprites/' + m.file)).then((img) => { sprites.raw[m.file] = img; this.seen.set(m.file, img); }).catch(() => {})));
  }
  async pictures() {
    if (this.pats) return; const names = ['grass', 'dirt', 'sand', 'forest', 'drygrass', 'rock', 'water', 'riverbed', 'fallow'], all = await Promise.all(names.map((n) => freshImage(`assets/ground/${n}.png`))); this.ground = Object.fromEntries(names.map((n, k) => [n, all[k]])); this.digits = await freshImage('assets/ui/digits.png');
    const x = this.R.ctx, pat = (n) => { const p = x.createPattern(this.ground[n], 'repeat'); p.setTransform(new DOMMatrix([0.5, 0, 0, 0.5, 0, 0])); return p; }; this.pats = ['grass', 'dirt', 'sand', 'forest', 'drygrass', 'rock', 'water', 'riverbed'].map(pat);
  }

  // ------------------------------------------------------------ the tools on the panel
  icon(tool) { // a picture of the thing itself, from the game's own pictures
    if (this.pics[tool]) return this.pics[tool]; const { R, app, ground } = this, sp = R.sprites, c = make('canvas', '', undefined, { width: 116, height: 116 }), x = c.getContext('2d'); let f = null, soil = 'grass'; x.imageSmoothingQuality = 'high';
    const tex = (n, a = 1) => { x.globalAlpha = a; x.drawImage(ground[n], 60, 60, 190, 190, 0, 0, 116, 116); x.globalAlpha = 1; }, node = (n) => { const m = sp.man.nodes[n] || sp.man.decor[n], img = m && (sp.raw[m.file] || this.seen.get(m.file)); return img && { img, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay }; }, beast = (s) => (app.life.man && app.life.raw[s] ? app.life.cell(s, 'stand', 0, 1) : null);
    const name = tool.slice(2); if (tool[0] === 'g') { tex(['grass', 'dirt', 'sand', 'forest', 'drygrass', 'rock', 'water', 'riverbed'][+tool[1]]); if (tool === 'g7') tex('water', 0.45); if (tool === 'g4') { x.globalAlpha = 0.5; tex('rock', 0.45); } return (this.pics[tool] = c.toDataURL()); }
    if (tool === 'field' || tool === 'road') { tex(tool === 'field' ? 'fallow' : 'grass'); if (tool === 'road') { x.save(); x.beginPath(); x.moveTo(0, 78); x.bezierCurveTo(40, 78, 60, 44, 116, 34); x.lineTo(116, 64); x.bezierCurveTo(70, 72, 50, 106, 0, 108); x.clip(); tex('dirt'); x.restore(); } return (this.pics[tool] = c.toDataURL()); }
    if (tool[0] === 'z') { // how much ground the brush covers
      tex('grass'); const r = [13, 27, 48][+tool[1]], { bits } = R, stud = bits.cells && bits.field.stud && bits.cell('stud', 0); x.save(); x.beginPath(); if (tool === 'z0') { x.moveTo(58, 45); x.lineTo(84, 58); x.lineTo(58, 71); x.lineTo(32, 58); } else x.ellipse(58, 58, r, r / 2, 0, 0, 7); x.clip(); tex('dirt'); x.restore();
      if (stud) for (let k = 0, n = [8, 12, 20][+tool[1]]; k < n; k++) { const a = k / n * 6.283, d = r + (tool === 'z0' ? 17 : 5); x.drawImage(stud.img, stud.sx, stud.sy, stud.sw, stud.sh, 58 + Math.cos(a) * d - stud.sw / 3, 58 + Math.sin(a) * d / 2 - stud.sh / 3, stud.sw / 1.5, stud.sh / 1.5); } return (this.pics[tool] = c.toDataURL());
    }
    if (tool[0] === 'o') { const m = (sp.man.bridges || {})[name + '_x_mid']; f = m && this.seen.get(m.file); if (f) f = { img: f, sx: 0, sy: 0, sw: m.w, sh: m.h }; else { tex('water'); x.save(); x.beginPath(); x.moveTo(0, 22); x.lineTo(42, 0); x.lineTo(116, 60); x.lineTo(116, 116); x.lineTo(100, 116); x.clip(); tex(name === 'stone' ? 'rock' : 'fallow'); x.restore(); return (this.pics[tool] = c.toDataURL()); } }
    else if (tool === 'wipe') return (this.pics[tool] = stamped('assets/ui/i_demolish.png'));
    if (f) soil = 'water'; else if (tool === 'mix') f = node(PICS[O.picture('mango', 3, 3)]); else if (/^w\d/.test(tool)) f = node(PICS[O.picture(O.WOOD[+tool.slice(1)], 3, 3)]); else if (/^t\d/.test(tool)) { const url = sp.icon('node', O.TYPES[+tool[1]]); if (url) return (this.pics[tool] = url); }
    else if (tool === 'hut') f = sp.building('house', 12, 1, 1); else if (tool[0] === 'k') f = clad(sp, 'town', OWNER[+tool[1]], 0, 1); else if (tool.startsWith('b:')) f = clad(sp, typeOf(tool), name === 'sarai' ? -1 : OWNER[this.side], O.isRow(name) ? 3 : 0, ageOf(typeOf(tool)));
    else if (O.HOLY.includes(name)) f = node(O.holyPicture(name, 3, 3)); else f = { deer: () => beast('chital'), sheep: () => beast('sheep_a'), cow: () => beast('cow_a') || node('cow'), cow3: () => beast('cow_b') || node('cow3'), buffalo: () => beast('buffalo') || node('buffalo'), goat: () => beast('goat_a'), buck: () => beast('buck'), langur: () => beast('langur'), peafan: () => beast('peacock') || node('peafan') }[name]?.() || node(name);
    if (!f || !f.img) return ''; const t = make('canvas', '', undefined, { width: f.sw, height: f.sh }), q = t.getContext('2d', { willReadFrequently: true }); if (f.flip) { q.translate(f.sw, 0); q.scale(-1, 1); } q.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, 0, 0, f.sw, f.sh);
    const d = q.getImageData(0, 0, f.sw, f.sh).data; let x0 = f.sw, y0 = f.sh, x1 = 0, y1 = 0; for (let j = 0; j < f.sh; j += 2) for (let i = 0; i < f.sw; i += 2) if (d[(j * f.sw + i) * 4 + 3] > 200 && d[(j * f.sw + i) * 4] + d[(j * f.sw + i) * 4 + 1] > 70) { // not the shadow
      x0 = Math.min(x0, i); x1 = Math.max(x1, i); y0 = Math.min(y0, j); y1 = Math.max(y1, j); } if (x1 <= x0) return '';
    tex(soil); const w = Math.max(x1 - x0, y1 - y0) * 1.12, k = 116 / w; x.drawImage(t, (116 - (x0 + x1) * k) / 2, (116 - (y0 + y1) * k) / 2, f.sw * k, f.sh * k); if (tool[0] === 'k') { const g = this.cloth(+tool[1], 0); if (g) x.drawImage(g.img, g.sx, g.sy, g.sw, g.sh, 4, 108 - g.sh * 1.1, g.sw * 1.1, g.sh * 1.1); this.number(x, +tool[1] + 1, 98, 108, 1.1); } return (this.pics[tool] = c.toDataURL());
  }
  cloth(n, k) { const { bits } = this.R; return bits.cells && bits.dyed('flag', k, 'side' + OWNER[n]); } // the flag of a kingdom, in the same dye as its hall
  number(x, n, cx, foot, k = 1) { const w = 30, h = 40; if (this.digits) x.drawImage(this.digits, n * w, 0, w, h, cx - w * k / 2, foot - h * k, w * k, h * k); }
  tile(tool, name, cls, run, title) { const b = make('button', cls, undefined, { onclick: () => { b.blur(); run(); }, title: title || name }), i = make('img', '', undefined, { alt: '', draggable: false }), src = this.icon(tool); if (src) i.src = src; else i.hidden = true; b.append(i, make('span', (SHORT[name] || name).length > 7 ? 'long' : '', SHORT[name] || name)); return b; }
  kitsOn() {
    const face = { ground: 'g0', trees: 'mix', goods: 't2', beasts: 's:cow', village: 'hut', sides: 'k0', town: hides(['b:smithy']) ? 'b:fort' : 'b:smithy' }; this.kits.replaceChildren(...kitsNow().map(([key, name]) => { const b = this.tile(face[key], name, 'cmd', () => this.openKit(key)); b.dataset.kit = key; return b; }), Object.assign(this.tile('wipe', 'Remove', 'cmd', () => this.take('wipe'), 'Take things away (right on empty ground: bring back the grass)'), { id: 'mm-wipe' })); this.openKit(this.kit, true);
  }
  async openKit(key, keep) {
    this.kit = key; const [, , all] = kitsNow().find((q) => q[0] === key); if (key === 'trees' && !this.wooded) { this.wooded = true; await this.woods(O.WOOD.map((k) => O.picture(k, 3, 3))); await Promise.all(O.HOLY.map((h) => { const m = this.R.sprites.man.nodes[O.holyPicture(h, 3, 3)]; return freshImage('assets/sprites/' + m.file).then((img) => this.seen.set(m.file, img)).catch(() => {}); })); if (this.kit !== key) return; }
    await this.houses(all); if (this.kit !== key) return; this.list.replaceChildren(...all.filter(([t]) => t[0] !== 'k' || +t[1] < Math.max(this.most, this.S.starts.length)).map(([tool, name, tip]) => { const b = this.tile(tool, name, 'cmd', () => this.take(tool), typeof tip === 'function' ? tip() : SHORT[name] ? (tip ? `${name}. ${tip}` : name) : tip); b.dataset.tool = tool; return b; })); this.list.scrollLeft = 0; if (keep) this.paint(); else this.take(all[0][0] === 'g0' ? 'g1' : all[0][0]);
  }
  async houses(all) { const sp = this.R.sprites, files = [...new Set(all.filter(([t]) => t[0] === 'b').flatMap(([t]) => sp.looks(typeOf(t), ageOf(typeOf(t))).map((k) => sp.man.buildings[k].file)))].filter((f) => !(sp.sheets.get(f) || {}).s); if (files.length) await Promise.all(files.map((f) => sp.open(f, true))); } // their pictures, before the tiles are made of them
  take(tool, brush = this.brush) { this.tool = tool; this.brush = brush; if (tool[0] === 'k' && this.S?.starts.length && +tool[1] > this.S.starts.length) this.tool = 'k' + this.S.starts.length; this.paint(); const q = KITS.flatMap((k) => k[2]).find((k) => k[0] === this.tool); this.word(tool === 'wipe' ? 'Hold the left button to take things away. On empty ground it brings back the grass.' : `${q[1]}. ${(typeof q[2] === 'function' ? q[2]() : q[2]) || say[kindOfTool(this.tool)]}`, true); }
  paint() {
    for (const b of this.kits.children) b.classList.toggle('on', this.tool === 'wipe' ? b.id === 'mm-wipe' : b.dataset.kit === this.kit); for (const b of this.list.children) b.classList.toggle('on', b.dataset.tool === this.tool);
    const build = this.tool.startsWith('b:') && this.tool !== 'b:sarai', kind = kindOfTool(this.tool); this.sizes.replaceChildren(...(build ? CLOTH.slice(0, Math.max(1, this.S.starts.length)).map((c, n) => this.tile('k' + n, ['Red', 'Blue', 'Yellow', 'Green'][n], 'cmd', () => { this.side = n; for (const t in this.pics) if (t.startsWith('b:')) delete this.pics[t]; this.openKit(this.kit, true); this.paint(); }, O.sideName(n))) : BRUSH.map(([name], n) => this.tile('z' + n, name, 'cmd', () => this.take(this.tool, n), `Brush: ${name.toLowerCase()} (${n + 1})`))));
    [...this.sizes.children].forEach((b, n) => b.classList.toggle('on', n === (build ? this.side : this.brush))); this.sizes.classList.toggle('idle', !build && kind === 'one' && this.tool !== 'field');
    this.edges();
  }
  flags() { // the start places on the small map
    const { R, S } = this, [kx, ky] = R.miniScale(), x = R.mctx; if (!S || this.G?.map.size !== R.N) return; x.setTransform(R.dpr, 0, 0, R.dpr, 0, 0); x.imageSmoothingQuality = 'high';
    S.starts.forEach(([i, j], n) => { const f = this.cloth(n, 0); if (f) x.drawImage(f.img, f.sx, f.sy, f.sw, f.sh, R.mw / 2 + (i - j) * kx - f.ax * 0.45, R.mh / 2 + (i + j - R.N) * ky - f.ay * 0.45, f.sw * 0.45, f.sh * 0.45); });
  }
  edges() { const { list } = this; list.classList.toggle('left', list.scrollLeft > 4); list.classList.toggle('right', list.scrollLeft + list.clientWidth < list.scrollWidth - 4); } // where the row goes on it fades
  tell() { if (!this.S) return; this.b.name.textContent = this.S.name; this.b.undo.disabled = !this.past.length; this.b.redo.disabled = !this.future.length; this.b.keep.classList.toggle('due', this.changed); }
  word(text, lasting) { if (lasting) this.said = text; clearTimeout(this.hush); this.line.textContent = text; if (!lasting) this.hush = setTimeout(() => { this.line.textContent = this.said || ''; }, 3600); }

  // ------------------------------------------------------------ the pointer
  spot(e) { return this.R.pick(e.clientX, e.clientY); }
  radius() { return BRUSH[this.brush][1][kindOfTool(this.tool)] ?? 0; }
  down(e) {
    if (!this.S) return; this.pad.setPointerCapture(e.pointerId); if (e.button !== 0) { this.drag = [e.clientX, e.clientY]; return; } if (this.stroke) return;
    this.at = this.spot(e); const lists = JSON.stringify(O.LISTS.map((k) => this.S[k])); this.stroke = { was: new Map(), lists, last: this.at, mode: null }; this.act(this.at, true);
  }
  move(e) {
    if (this.drag) { const z = this.R.cam.zoom; this.R.cam.x -= (e.clientX - this.drag[0]) / z; this.R.cam.y -= (e.clientY - this.drag[1]) / z; this.drag = [e.clientX, e.clientY]; return; }
    this.at = this.spot(e); if (!this.stroke) return; const [x0, y0] = this.stroke.last, [x1, y1] = this.at, d = Math.hypot(x1 - x0, y1 - y0), n = Math.ceil(d / 0.5); if (!n) return;
    for (let k = 1; k <= n; k++) this.act([x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n], false); this.stroke.last = this.at;
  }
  up(e) { if (e.button !== 0 && e.type === 'pointerup' || this.drag) { this.drag = null; return; } if (this.stroke) this.finish(); }
  finish() {
    const st = this.stroke, S = this.S; if (st.was.size && S.bridges.length && O.tidyBridges(S)) this.objects([]); this.stroke = null; if (st.road && st.road.length < 2) S.roads = S.roads.filter((r) => r !== st.road); const after = JSON.stringify(O.LISTS.map((k) => S[k])), tiles = [...st.was].filter(([k, [g, t]]) => g !== S.ground[k] || t !== S.thing[k]).map(([k, [g, t]]) => [k, g, t, S.ground[k], S.thing[k]]);
    if (tiles.length || after !== st.lists) { this.past.push({ tiles, a: after === st.lists ? null : st.lists, b: after }); if (this.past.length > 200) this.past.shift(); this.future = []; this.changed = true; } this.flush(); this.tell();
  }
  edit(run) { if (this.stroke) this.finish(); this.stroke = { was: new Map(), lists: JSON.stringify(O.LISTS.map((k) => this.S[k])), last: [0, 0] }; run(); this.objects(null); this.finish(); }
  back() { if (this.stroke) this.finish(); const e = this.past.pop(); if (!e) return; this.future.push(e); this.turn(e.tiles.map(([k, g, t]) => [k, g, t]), e.a); }
  forth() { if (this.stroke) this.finish(); const e = this.future.pop(); if (!e) return; this.past.push(e); this.turn(e.tiles.map(([k, , , g, t]) => [k, g, t]), e.a && e.b); }
  turn(tiles, lists) { this.stroke = { was: new Map() }; for (const [k, g, t] of tiles) this.set(k, g, t); if (lists) { const was = this.places(); JSON.parse(lists).forEach((l, n) => { this.S[O.LISTS[n]] = l; }); this.objects(this.difference(was, this.places())); } this.stroke = null; this.changed = true; this.flush(); this.paint(); this.tell(); }
  places() { const S = this.S, m = new Map(); for (const [i, j] of S.starts) m.set('k' + i + ',' + j, [i, j, 3]); for (const p of S.plots) m.set('p' + p, [p[0] + p[2] / 2, p[1] + p[3] / 2, 6]); for (const r of S.roads) for (const p of r) m.set('r' + p, [...p, 3]); for (const q of S.sights) if (q[0] === 'pond') m.set('o' + q, [q[1], q[2], 5]); return m; } // everything that lies in the ground
  difference(a, b) { const out = []; for (const [p, q] of [[a, b], [b, a]]) for (const [k, v] of p) if (!q.has(k)) out.push(v); return out; }

  // One place of a stroke. first: the button has just gone down there.
  act([x, y], first) {
    const { S, tool, stroke } = this, { N } = S, i = Math.floor(x), j = Math.floor(y), kind = kindOfTool(tool), r = this.radius(), k0 = j * N + i, land = S.inside(i, j);
    const round = (run) => { const R = Math.ceil(r); if (r < 0.5) { if (land) run(i, j, k0); return; } for (let b = -R; b <= R; b++) for (let a = -R; a <= R; a++) if (S.inside(i + a, j + b) && Math.hypot(i + a + 0.5 - x, j + b + 0.5 - y) <= r + 0.35 * Math.sin((i + a) * 1.7 + (j + b) * 2.3)) run(i + a, j + b, (j + b) * N + i + a); };
    const home = (a, b, d = FREE) => S.starts.some((s) => Math.hypot(s[0] - a, s[1] - b) < d);
    if (kind === 'ground') {
      const g = +tool[1], hard = g === O.ROCK || g === O.WATER || g === O.FORD; let lost = false; round((a, b, k) => { if ((hard && home(a, b)) || S.ground[k] === g) return; if (hard && this.clear(a, b)) lost = true; this.set(k, g, g >= O.WATER || (g === O.ROCK && S.thing[k] && S.thing[k] < O.TREE) ? 0 : S.thing[k]); }); if (hard && first && land && home(i, j)) this.word('A start place needs firm, open ground.'); if (lost) this.objects(null, true); return;
    }
    if (kind === 'wood' || kind === 'goods') {
      const wild = tool === 'mix' ? O.mixOf(S.country) : null, t = wild ? 0 : kind === 'wood' ? O.TREE + +tool.slice(1) : +tool[1], full = kind === 'goods' && this.count.goods >= O.MOST.goods || kind === 'wood' && this.count.trees >= O.MOST.trees; if (full) { this.word('There is no room for more of these on one map.'); return; }
      round((a, b, k) => { if (!S.inner(a, b) || S.ground[k] >= O.WATER || (kind === 'goods' && S.ground[k] === O.ROCK) || home(a, b, FREE + 0.5) || this.held(a, b) || (r > 0.5 && this.chance(a, b) > (kind === 'goods' ? 0.72 : 0.62))) return; const v = wild ? O.TREE + O.wildTree(wild, a, b) : t; if (S.thing[k] === v || (wild && S.thing[k] >= O.TREE)) return; const has = this.count, what = kind === 'goods' ? 'goods' : 'trees'; if (has[what] >= O.MOST[what]) return; has[what]++; this.set(k, S.ground[k], v); }); // the count is up to 400 ms old: it goes on here, or a wide brush would run past the limit and the map could not be opened again
      if (first && r < 0.5 && land && !S.thing[k0]) this.word(home(i, j, FREE + 0.5) ? 'A start place needs firm, open ground.' : 'It cannot stand there.'); return;
    }
    if (kind === 'wipe') {
      if (first) { let any = this.near(x, y, r).length > 0; round((a, b, k) => { if (S.thing[k]) any = true; }); stroke.mode = any ? 'things' : 'ground'; }
      if (stroke.mode === 'ground') round((a, b, k) => { if (S.ground[k]) this.set(k, 0, S.thing[k]); }); else { round((a, b, k) => { if (S.thing[k]) this.set(k, S.ground[k], 0); }); if (this.near(x, y, r).length) this.takeAway(x, y, r); } return;
    }
    if (!land) return; const change = (run) => { const was = this.places(); run(); this.objects(this.difference(was, this.places())); }, free = (a, b, w, h) => { for (let v = 0; v < h; v++) for (let u = 0; u < w; u++) if (!S.inner(a + u, b + v) || !S.open(a + u, b + v) || S.ground[(b + v) * N + a + u] === O.FORD || this.held(a + u, b + v)) return false; return true; }, fell = (a, b, w, h) => { for (let v = 0; v < h; v++) for (let u = 0; u < w; u++) { const k = (b + v) * N + a + u; if (S.thing[k]) this.set(k, S.ground[k], 0); } };
    if (tool === 'road') { if (first) { if (S.roads.length >= O.MOST.roads) { this.word('There is no room for more roads.'); return; } stroke.road = [[x, y]]; S.roads.push(stroke.road); return; } const l = stroke.road; if (!l || l.length >= O.MOST.points) return; const p = l[l.length - 1]; if (Math.hypot(p[0] - x, p[1] - y) >= 1.4) { l.push([Math.round(x * 100) / 100, Math.round(y * 100) / 100]); this.objects([[...p, 3], [x, y, 3]]); } return; }
    if (tool === 'b:wall' || tool === 'b:fence') { if (!S.starts[this.side]) { this.word('Set a start place first.'); return; } if (free(i, j, 1, 1) && S.buildings.length < O.MOST.buildings) { fell(i, j, 1, 1); S.buildings.push([tool.slice(2), this.side, i, j]); this.objects([]); } return; }
    if (!first) { if (tool[0] === 'k' && stroke.side !== undefined && S.starts[stroke.side] && (S.starts[stroke.side][0] !== i || S.starts[stroke.side][1] !== j)) stroke.goal = [i, j]; return; }
    const no = () => this.word('There is no room for it here.');
    if (tool[0] === 'k') { const n = Math.min(+tool[1], S.starts.length); if (n >= Math.max(this.most, S.starts.length)) return; if (!this.fits(i, j, n)) { this.word(S.starts.some((s, q) => q !== n && Math.hypot(s[0] - i, s[1] - j) < 14) ? 'Another start place is too near.' : 'A start place needs more room to the edge of the land.'); return; } change(() => { S.starts[n] = [i, j]; this.clearFor([i, j]); }); if (+tool[1] < 3 && n === S.starts.length - 1) this.after = 'k' + (n + 1); this.paint(); if (S.starts.length === 1) this.word('Now set Start 2, far from the first.'); return; }
    if (tool[0] === 'o') { this.bridge(tool.slice(2), i, j, change, fell); return; }
    if (tool === 'hut') { const [i, j] = this.lane(x - 1, y - 1, 2, 2, free); if (!free(i, j, 2, 2) || home(i + 1, j + 1, FREE + 1)) return no(); if (S.huts.length >= O.MOST.huts) return no(); change(() => { fell(i, j, 2, 2); S.huts.push([i, j, Math.floor(Math.random() * 24)]); }); return; }
    if (tool === 'field') { const [w, h] = FIELD[this.brush], a = i - (w >> 1), b = j - (h >> 1); if (!free(a, b, w, h) || home(i, j, FREE + 3) || S.plots.length >= O.MOST.plots) return no(); change(() => { fell(a, b, w, h); S.plots.push([a, b, w, h, Math.floor(Math.random() * 3)]); }); return; }
    if (tool.startsWith('b:')) { this.house(tool.slice(2), x, y, { home, free, fell, change, no }); return; }
    const name = tool.slice(2), X = Math.round(x * 100) / 100, Y = Math.round(y * 100) / 100, wet = S.ground[k0] >= O.WATER; if (name === 'buffalo' ? !wet : name === 'pond' ? !free(i - 1, j - 1, 3, 3) : !free(i, j, 1, 1)) { this.word(name === 'buffalo' ? 'A buffalo wants to bathe: place it in water.' : 'There is no room for it here.'); return; } if (home(i, j, FREE)) return no();
    if (tool[0] === 'h') { if (S.herds.length >= O.MOST.herds) return no(); fell(i - 1, j - 1, 3, 3); S.herds.push([name, X, Y]); this.objects([]); } else { if (S.sights.length >= O.MOST.sights) return no(); change(() => { if (name === 'pond') fell(i - 1, j - 1, 3, 3); else if (!wet) fell(i, j, 1, 1); S.sights.push([name, X, Y]); }); }
  }
  // A ready building. It leaves a lane to its neighbours by itself, as in a match (js/lanes.js); a gate goes into the row that is there, and a second click turns it.
  house(name, x, y, { home, free, fell, change, no }) {
    const S = this.S, inn = name === 'sarai', i = Math.floor(x), j = Math.floor(y); if (!inn && !S.starts[this.side]) { this.word('Set a start place first.'); return; } if (S.buildings.length >= O.MOST.buildings) return no();
    if (name === 'fort' && S.buildings.filter((b) => b[0] === 'fort' && b[1] === this.side).length >= O.MOST.forts) { this.word('This kingdom has three forts already.'); return; }
    if (name.endsWith('gate')) {
      const row = name === 'gate' ? 'wall' : 'fence', old = S.buildings.find((b) => b[0].startsWith(name + '_') && O.footOf(b[0]).every((n, k) => [i, j][k] >= b[2 + k] && [i, j][k] < b[2 + k] + n)), has = (a, b) => S.buildings.some((q) => (q[0] === row || q[0].startsWith(name + '_')) && this.on(q, a, b));
      const dir = old ? (old[0].endsWith('_x') ? '_y' : '_x') : (has(i, j - 1) || has(i, j + 1)) && !(has(i - 1, j) || has(i + 1, j)) ? '_y' : '_x', type = name + dir, [w, h] = O.footOf(type), l = Math.max(w, h), c = old ? [old[2] + (O.footOf(old[0])[0] >> 1), old[3] + (O.footOf(old[0])[1] >> 1)] : [i, j], a = c[0] - (w >> 1), b = c[1] - (h >> 1), mine = (q) => q === old || (q[0] === row && q[1] === this.side && q[2] >= a && q[3] >= b && q[2] < a + w && q[3] < b + h);
      const all = S.buildings; S.buildings = all.filter((q) => !mine(q)); const ok = free(a, b, w, h) && !home(a + w / 2, b + h / 2, 3.5 + l / 2); S.buildings = all; if (!ok) return no(); change(() => { fell(a, b, w, h); S.buildings = S.buildings.filter((q) => !mine(q)); S.buildings.push([type, this.side, a, b]); }); return;
    }
    const [w, h] = O.footOf(name), [a, b] = close(name) ? [Math.round(x - w / 2), Math.round(y - h / 2)] : this.lane(x - w / 2, y - h / 2, w, h, free);
    if (!free(a, b, w, h) || home(a + w / 2, b + h / 2, 3.6 + Math.max(w, h) / 2)) return no(); change(() => { fell(a, b, w, h); S.buildings.push([name, inn ? 0 : this.side, a, b]); });
  }
  on(b, i, j) { const [w, h] = O.footOf(b[0]); return i >= b[2] && j >= b[3] && i < b[2] + w && j < b[3] + h; }
  lane(x, y, w, h, free) { const S = this.S, full = (i, j) => S.huts.some((q) => i >= q[0] && j >= q[1] && i < q[0] + 2 && j < q[1] + 2) || S.buildings.some((b) => !close(b[0]) && this.on(b, i, j)); return aside(x, y, (a, b) => free(a, b, w, h), (a, b) => { for (let j = b - 1; j <= b + h; j++) for (let i = a - 1; i <= a + w; i++) if (full(i, j)) return true; return false; }); }
  bridge(kind, i, j, change, fell) { // on water: from bank to bank; on a bridge: of the other kind, or the other way
    const S = this.S, old = S.bridges.find((b) => covers(b, i, j)), rest = S.bridges.filter((b) => b !== old), all = S.bridges; if (!old && S.bridges.length >= O.MOST.bridges) { this.word('There is no room for more bridges.'); return; }
    let b = null; if (old && old[0] !== kind) b = [kind, ...old.slice(1)]; else { S.bridges = rest; const m = old ? middle(old) : { x: i, y: j }; b = O.bridgeAt(S, kind, m.x, m.y, old ? (old[3] === 'x' ? 'y' : 'x') : 'xy'); if (b && this.stands(b)) b = null; S.bridges = all; }
    if (!b) { this.word(old ? 'It cannot be turned here.' : S.ground[j * S.N + i] >= O.WATER ? 'No bridge fits here. It needs firm, open banks and water that is not too wide.' : 'Click on the water: a bridge leads from bank to bank.'); return; }
    change(() => { const [w, h] = sizeOf(b); fell(b[1], b[2], w, h); S.bridges = [...rest, b]; });
  }
  stands([, x, y, dir, long]) { const [w, h] = sizeOf([0, x, y, dir, long]); for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) if (this.held(i, j)) return true; return false; }
  chance(i, j) { let h = Math.imul(i * 374761393 + j * 668265263, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
  fits(i, j, n) { const { S } = this; return [[-9, -9], [9, 9], [-9, 9], [9, -9]].every(([a, b]) => S.inner(i + a, j + b)) && S.starts.every((s, q) => q === n || Math.hypot(s[0] - i, s[1] - j) >= 14); }
  clearFor(p) { const S = this.S, g = S.ground.slice(), t = S.thing.slice(), all = O.clearStart(S, p), now = all.map((k) => [k, S.ground[k], S.thing[k]]); S.ground.set(g); S.thing.set(t); for (const [k, a, b] of now) this.set(k, a, b); }
  held(i, j) { const S = this.S; return S.huts.some((h) => i >= h[0] && j >= h[1] && i <= h[0] + 1 && j <= h[1] + 1) || S.buildings.some((b) => this.on(b, i, j)) || S.over(i, j) || S.sights.some((q) => O.STILL.has(q[0]) && Math.floor(q[1]) === i && Math.floor(q[2]) === j) || S.plots.some((p) => i >= p[0] && j >= p[1] && i < p[0] + p[2] && j < p[1] + p[3]); }
  clear(i, j) { const S = this.S, all = () => S.huts.length + S.buildings.length + S.plots.length + S.sights.length + S.herds.length, was = all(), on = (a, b, w, h) => i >= a && j >= b && i < a + w && j < b + h; S.huts = S.huts.filter((h) => !on(h[0], h[1], 2, 2)); S.buildings = S.buildings.filter((b) => !this.on(b, i, j)); S.plots = S.plots.filter((p) => !on(p[0], p[1], p[2], p[3])); S.sights = S.sights.filter((q) => Math.floor(q[1]) !== i || Math.floor(q[2]) !== j || q[0] === 'buffalo'); S.herds = S.herds.filter((q) => Math.floor(q[1]) !== i || Math.floor(q[2]) !== j); return all() < was; }
  near(x, y, r) { // what stands there besides trees and goods: [list, number in it]
    const S = this.S, out = [], far = (a, b, d) => Math.hypot(a - x, b - y) <= r + d, box = (a, b, w, h) => Math.hypot(Math.max(a - x, 0, x - a - w), Math.max(b - y, 0, y - b - h)) <= r; const all = (key, f) => S[key].forEach((q, n) => { if (f(q)) out.push([key, n]); });
    all('sights', (q) => far(q[1], q[2], 0.8)); all('herds', (q) => far(q[1], q[2], 1.2)); all('huts', (q) => box(q[0], q[1], 2, 2)); all('buildings', (q) => box(q[2], q[3], ...O.footOf(q[0]))); all('bridges', (q) => box(q[1], q[2], ...sizeOf(q))); all('plots', (q) => box(q[0], q[1], q[2], q[3])); all('starts', (q) => Math.hypot(q[0] - x, q[1] - y) < 2.2); all('roads', (q) => q.some((p) => far(p[0], p[1], 0.6))); return out;
  }
  takeAway(x, y, r) {
    const S = this.S, was = this.places(), gone = this.near(x, y, r); for (const key of ['sights', 'herds', 'huts', 'buildings', 'bridges', 'plots']) { const n = new Set(gone.filter((q) => q[0] === key).map((q) => q[1])); if (n.size) S[key] = S[key].filter((_, k) => !n.has(k)); }
    for (const [key, n] of gone) if (key === 'starts' && !this.stroke.town) { this.stroke.town = true; S.starts.splice(n, 1); S.buildings = S.buildings.filter((b) => b[1] !== n || b[0] === 'sarai').map((b) => [b[0], b[1] > n || (b[1] && b[1] === n) ? b[1] - 1 : b[1], b[2], b[3]]); this.side = 0; this.paint(); }
    if (gone.some((q) => q[0] === 'roads')) S.roads = S.roads.flatMap((l) => { const parts = [[]]; for (const p of l) if (Math.hypot(p[0] - x, p[1] - y) <= r + 0.6) parts.push([]); else parts[parts.length - 1].push(p); return parts.filter((p) => p.length > 1); }).slice(0, O.MOST.roads); this.objects(this.difference(was, this.places()));
  }

  // ------------------------------------------------------------ the change is carried into the land of the game
  set(k, g, t) { // ground and thing of one tile
    const { S, G } = this, { map } = G, N = S.N, i = k % N, j = (k - i) / N; if (S.ground[k] === g && S.thing[k] === t) return; if (!this.stroke.was.has(k)) this.stroke.was.set(k, [S.ground[k], S.thing[k]]);
    if (S.ground[k] !== g) { this.wet.set(k, { g, n: Infinity }); const s0 = S.ground[k] === O.ROCK, s1 = g === O.ROCK; if (s0 !== s1) { map.block[k] += s1 ? 1 : -1; map.steep[k] = s1 ? 1 : 0; this.hilly = true; } S.ground[k] = g; map.terrain[k] = O.terrainOf(g); }
    if (S.thing[k] !== t) { const id = map.occ[k], e = id && G.byId.get(id); if (e && e.kind === 'node') { G.stand(e, false); e.dead = true; G.byId.delete(e.id); this.fallen = true; } S.thing[k] = t; if (t >= O.TREE) { const p = map.flora.tree[k] = O.picture(O.WOOD[t - O.TREE], i, j); if (!this.R.sprites.raw[this.R.sprites.man.nodes[PICS[p]].file]) this.woods([p]); } if (t) G.addNode(O.typeOf(t), i, j); }
    this.touch(i, j, 0);
  }
  touch(i, j, r) { const b = this.due || (this.due = [1e9, 1e9, -1, -1]); b[0] = Math.min(b[0], Math.floor(i - r)); b[1] = Math.min(b[1], Math.floor(j - r)); b[2] = Math.max(b[2], Math.floor(i + r)); b[3] = Math.max(b[3], Math.floor(j + r)); }
  objects(spots, quick) { // the lists have changed; spots: [x, y, r], where the ground itself looks different now
    const { S, G } = this, { map } = G, L = map.land; map.flora.marks = O.marksOf(S); if (S.bridges.length || map.deck) lay(map, S.bridges.map((b) => [...b])); map.flora.fields.splice(0, 1e9, ...O.fieldsOf(S)); L.roads = S.roads; L.wild = S.sights.filter((q) => O.WILD.has(q[0])); L.beasts = S.herds; L.starts = S.starts; const life = JSON.stringify([S.sights, S.herds]); if (life !== this.lives) { this.lives = life; this.lively = true; } // the animals are only set out again when there are others
    const fresh = S.sights.filter((q) => O.HOLY.includes(q[0])).map((q) => PICS.indexOf(O.holyPicture(...q))).filter((k) => k >= 0); if (fresh.length) this.woods(new Set(fresh)); if (spots) for (const q of spots) this.touch(...q); else if (!quick) this.touch(S.N / 2, S.N / 2, S.N / 2); this.streets = true;
  }
  get count() { const now = performance.now(); if (!this.counted || now - this.counted.t > 400) { let trees = 0, goods = 0; const { thing } = this.S; for (let k = 0; k < thing.length; k++) if (thing[k] >= O.TREE) trees++; else if (thing[k]) goods++; this.counted = { t: now, trees, goods }; } return this.counted; }
  flush() {
    const { G, S, R } = this; if (!G) return; const { map } = G; if (this.fallen) { G.ents = G.ents.filter((e) => !e.dead); this.fallen = false; }
    if (this.lively) { this.herds(); this.begun(); this.lively = false; } if (!this.due) return; const due = this.due; this.due = null; const t = performance.now(); this.renew(due); this.flushed = performance.now(); this.cost = this.flushed - t; this.hilly = false; for (const w of this.wet.values()) if (w.n === Infinity) w.n = R.painted || 0;
  }
  // The land round a change: the same reckoning as js/lands.js relief and js/ground.js groundFields make for a whole land, for a window of it.
  renew([i0, j0, i1, j1]) {
    const { G, S, R } = this, { map } = G, F = groundFields(map), { N } = S; let rock = this.hilly; for (let j = Math.max(0, j0 - 10); j <= Math.min(N - 1, j1 + 10) && !rock; j++) for (let i = Math.max(0, i0 - 10); i <= Math.min(N - 1, i1 + 10); i++) if (S.ground[j * N + i] === O.ROCK) { rock = true; break; }
    const wide = rock ? 10 : 4, rim = rock ? 12 : 5, a0 = Math.max(0, i0 - wide), b0 = Math.max(0, j0 - wide), a1 = Math.min(N - 1, i1 + wide), b1 = Math.min(N - 1, j1 + wide), x0 = a0 - rim, y0 = b0 - rim, M = Math.max(a1 - a0, b1 - b0) + 1 + 2 * rim, land = O.country(S, x0, y0, M);
    const small = { size: M, off: 0, out: new Uint8Array(M * M), land: { peak: O.PEAK } }; relief({ read: () => land, rivers: [] }, small); for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) if (!S.inside(i + x0, j + y0)) small.out[j * M + i] = 1; const H = rock ? heave(small) : null, T = map.terrain;
    const wood = (i, j) => (S.inside(i, j) ? +(S.ground[j * N + i] === O.LITTER || S.thing[j * N + i] >= O.TREE) : 0), clamp = (v) => Math.max(0, Math.min(N - 1, v)), wetAt = (i, j) => +(T[clamp(j) * N + clamp(i)] >= 2), fordAt = (i, j) => +(T[clamp(j) * N + clamp(i)] === 3);
    for (let j = b0; j <= b1; j++) for (let i = a0; i <= a1; i++) {
      const k = j * N + i, m = (j - y0) * M + i - x0; for (const f of ['high', 'relief', 'bank', 'wash', 'shade']) map[f][k] = small[f][m]; F.steep[k] = Math.max(small.steep[m], Math.min(0.85, Math.max(0, small.relief[m] - 0.35) * 1.5)); if (F.hill) for (const f of ['shut', 'room', 'tall']) F.hill[f][k] = H ? H[f][m] : 0;
      F.wet[k] = T[k] >= 2 ? 1 : 0; F.ford[k] = T[k] === 3 ? 1 : 0; map.litter[k] = S.ground[k] === O.LITTER ? 1 : 0; let s = 0, w = 0;
      for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) { if (Math.abs(a) < 2 && Math.abs(b) < 2) s += wood(i + a, j + b) * (a || b ? 0.16 : 0.75); w += wetAt(i + a, j + b) * (3 - Math.abs(a)) * (3 - Math.abs(b)) / 81 * (1 + 0.35 * fordAt(i + a, j + b)); }
      F.wood[k] = Math.min(1, s); F.shore[k] = w; F.dirt[k] = T[k] === 1 && w < 0.2 ? 1 : 0;
    }
    if (this.streets) { F.roads = roads(map); F.by = byTile(F.roads, N); this.streets = false; }
    // small plants and stones, only in the window
    const inside = (i, j) => i >= a0 && i <= a1 && j >= b0 && j <= b1, taken = new Uint8Array(N * N); for (let k = 0; k < N * N; k++) if (S.thing[k]) taken[k] = 1; for (const [x, y, w, h] of S.plots) for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) taken[j * N + i] = 1; for (const m of map.flora.marks) { const r = m.name === 'pond' ? 1.4 : 0; for (let j = Math.floor(m.y - r); j <= m.y + r; j++) for (let i = Math.floor(m.x - r); i <= m.x + r; i++) if (map.inside(i, j)) taken[j * N + i] = 1; }
    const part = Object.create(map, { inside: { value: (i, j) => inside(i, j) && map.inside(i, j) }, nodes: { value: { length: a0 * 7 + b0 } } }), f = Object.create(F); f.decor = []; f.rapids = []; scatter(part, f, taken); const core = (i, j) => i >= a0 + (a0 && 1) && i <= a1 - 1 && j >= b0 + (b0 && 1) && j <= b1 - 1;
    const lo = Math.floor(((a0 - b1 - 2) * HW) / SHELF), hi = Math.floor(((a1 - b0 + 2) * HW) / SHELF), up = Math.floor(((a0 + b0 - 2) * HH) / SHELF), low = Math.floor(((a1 + b1 + 3) * HH) / SHELF); for (let x = lo; x <= hi; x++) for (let y = up; y <= low; y++) { const s = F.shelf.get(x * 4096 + y); if (s) F.shelf.set(x * 4096 + y, s.filter((o) => !core(o.i, o.j))); }
    for (const o of f.decor) if (core(o.i, o.j)) { const k = Math.floor(o.sx / SHELF) * 4096 + Math.floor(o.sy / SHELF); if (!F.shelf.has(k)) F.shelf.set(k, []); F.shelf.get(k).push(o); }
    const tileOf = (o) => [Math.floor((o.sy / HH + o.sx / HW) / 2), Math.floor((o.sy / HH - o.sx / HW) / 2)]; F.rapids = F.rapids.filter((o) => !core(...tileOf(o))).concat(f.rapids.filter((o) => core(...tileOf(o)))).sort((p, q) => p.sy - q.sy); F.mirrored = null; map.nodes = G.ents.filter((e) => e.kind === 'node').map((e) => ({ type: e.type, i: e.tx, j: e.ty }));
    const { flora } = map, U = flora.under.filter((u) => !inside(u.i, u.j)); for (let j = b0; j <= b1; j++) for (let i = a0; i <= a1; i++) { const u = O.undergrowth(S, i, j); if (u) U.push(u); } flora.under = U.sort((p, q) => p.x + p.y - q.x - q.y); this.woods(new Set(U.map((u) => u.k))); if (rock) for (const e of G.ents) if (inside(e.tx, e.ty)) again(e);
    const none = { rivers: [], size: 0, terrain: [], land: {} }; course(none); rivers(none); R.miniData = null; R.miniT = 0; R.wornMap = map; // the waves find the new banks
    const lift = rock ? 9 : 1; for (let cj = Math.max(0, (b0 - lift) >> 3); cj <= (b1 + 1) >> 3; cj++) for (let ci = Math.max(0, (a0 - lift) >> 3); ci <= (a1 + 1) >> 3; ci++) for (const m of [R.chunks, R.lows]) { const ch = m && m.get(cj * 64 + ci); if (ch) ch.old = true; } R.job = null;
  }

  // ------------------------------------------------------------ pictures
  frame(now) {
    const { R, G } = this, dt = Math.min(0.1, (now - (this.last || now)) / 1000); this.last = now; if (!G || this.dim.hidden === false && !this.dim.firstChild) return; G.time += dt; this.scroll(dt);
    if ((this.due || this.fallen || this.lively) && now - this.flushed > Math.max(NAP, 4 * (this.cost || 0))) this.flush(); if (this.stroke && this.edge && !this.drag && (this.glide[0] || this.glide[1])) this.at = R.pick(...this.edge); this.app.life.update(dt, G); R.draw(G, this.view, 1, dt);
  }
  scroll(dt) {
    const { R, keys: k, edge } = this, sp = 780 / R.cam.zoom * dt; let x = 0, y = 0; if (k.has('arrowleft') || k.has('a')) x--; if (k.has('arrowright') || k.has('d')) x++; if (k.has('arrowup') || k.has('w')) y--; if (k.has('arrowdown') || k.has('s')) y++;
    if (edge && !this.drag && this.dim.hidden) { if (edge[0] < 5) x--; else if (edge[0] >= innerWidth - 5) x++; if (edge[1] < 5) y--; else if (edge[1] >= innerHeight - 5) y++; } const e = 1 - Math.exp(-dt / 0.055), g = this.glide; g[0] += (x - g[0]) * e; g[1] += (y - g[1]) * e; if (!x && Math.abs(g[0]) < 0.02) g[0] = 0; if (!y && Math.abs(g[1]) < 0.02) g[1] = 0; R.cam.x += g[0] * sp; R.cam.y += g[1] * sp;
  }
  // The new ground is seen at once, in its own colour; the finished painting follows piece by piece.
  wash(ctx) {
    if (!this.wet.size || !this.pats) return; const { R } = this, N = this.S.N; ctx.save();
    for (const [k, w] of this.wet) { const i = k % N, j = (k - i) / N, key = (j >> 3) * 64 + (i >> 3), ch = R.k > 1.01 ? R.chunks.get(key) || R.lows.get(key) : R.lows.get(key) || R.chunks.get(key); if (!ch || (w.n !== Infinity && !ch.old && ch.n > w.n)) { this.wet.delete(k); continue; } const x = (i - j) * HW, y = (i + j) * HH; ctx.fillStyle = this.pats[w.g]; ctx.beginPath(); ctx.moveTo(x, y - 0.5); ctx.lineTo(x + HW + 0.5, y + HH); ctx.lineTo(x, y + 2 * HH + 0.5); ctx.lineTo(x - HW - 0.5, y + HH); ctx.fill(); }
    ctx.restore();
  }
  span(kind, i, j) { const key = `${kind} ${i} ${j} ${this.past.length}`; if (!this.spanned || this.spanned.key !== key) this.spanned = { key, b: O.bridgeAt(this.S, kind, i, j) }; return this.spanned.b; } // the bridge that a click would lay
  ring(ctx) { // where the brush will work: the game's own ring of studs, on the ground
    if (!this.at || !this.dim.hidden || this.drag) return; const { bits } = this.R, [x, y] = this.at, i = Math.floor(x), j = Math.floor(y); if (!this.S.inside(i, j) || !bits.cells) return; const t = this.tool, r = this.radius();
    if (t[0] === 'k') bits.goal(ctx, i + 0.5, j + 0.5, 6, !this.fits(i, j, Math.min(+t[1], this.S.starts.length))); else if (t === 'field') { const [w, h] = FIELD[this.brush]; bits.goal(ctx, i + (w & 1) / 2, j + (h & 1) / 2, Math.max(w, h) / 2); } else if (t === 'hut') bits.goal(ctx, x, y, 1.2); else if (t[0] === 'o') { const b = this.span(t.slice(2), i, j); if (b) { const m = middle(b); bits.goal(ctx, m.x, m.y, 2.5); } else bits.goal(ctx, i + 0.5, j + 0.5, 0.6, true); } else if (t[0] === 'b' && !O.isRow(t.slice(2))) bits.goal(ctx, x, y, Math.max(...O.footOf(typeOf(t))) * 0.6); else if (r < 0.5) bits.goal(ctx, i + 0.5, j + 0.5, 0.6); else bits.goal(ctx, x, y, Math.max(0.7, r));
  }
  stand(left, right, top, bottom, out) { // halls with their flags, and the ready buildings, among the trees
    const { S, R } = this, sp = R.sprites, bits = R.bits, put = (x, y, f, add = 0) => { const sx = (x - y) * HW, sy = (x + y) * HH; if (sx > left - 200 && sx < right + 200 && sy > top - 200 && sy < bottom + 300 && f && f.img) out.push({ sx, sy: sy + add, f, up: add }); };
    for (const [name, side, i, j] of S.buildings) { if (BUILDINGS[name].unseen) continue; const [w, h] = O.footOf(name); put(i + w / 2, j + h / 2, clad(sp, name, name === 'sarai' ? -1 : OWNER[side], O.isRow(name) ? this.line3(i, j, name) : (i * 7 + j) % 3, ageOf(name))); }
    S.starts.forEach(([i, j], n) => { put(i, j, clad(sp, 'town', OWNER[n], 0, 1)); if (!bits.cells) return; const x = (i - j) * HW, y = (i + j) * HH + 78, f = this.cloth(n, Math.floor(this.G.time * 9) % 8); if (x < left - 100 || x > right + 100 || y < top - 100 || y > bottom + 100) return; out.push({ sx: x, sy: y, paint: (ctx) => { R.blit(ctx, { ...f, pixel: 1 }, x, y); this.number(ctx, n + 1, x - 30, y + 6, 1.5); } }); });
  }
  line3(i, j, row) { const S = this.S, gate = row === 'wall' ? 'gate_' : 'fence_gate_', has = (a, b) => S.buildings.some((q) => (q[0] === row || q[0].startsWith(gate)) && this.on(q, a, b)); return (has(i - 1, j) ? 1 : 0) | (has(i + 1, j) ? 2 : 0) | (has(i, j - 1) ? 4 : 0) | (has(i, j + 1) ? 8 : 0); }
}
