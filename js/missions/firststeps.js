// FIRST STEPS: a lesson that is played, not read. A small calm match for one player on a real piece of country: one task at a time, each fulfilled by really doing it, no enemy who comes, nothing to lose.
// It is no battle of a campaign: it stands in no list and counts for nothing. js/firststeps.js opens it, watches the screen (the view, who is chosen) and makes the buttons glow.
// Everything that is remembered lies in g.task as plain data and is saved with the game: did: { key: 1 } what has been done, also ahead of its turn.
import { region } from '../regions.js';
import { put, raise, leave, mine, say, soldiers } from './kit.js';
import { BUILDINGS, UNITS, nameOf } from '../data.js';

const LAND = 'godavari', SIZE = 161, MEN = 3, WOOD = 10, ROBBERS = 4;
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), touch = () => typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
const folk = (g) => mine(g, 0, 'villager'), spears = (g) => mine(g, 0, 'spearman'), foes = (g) => mine(g, 1).filter((u) => !u.fled), hall = (g) => g.active.find((e) => e.type === 'town' && e.owner === 0 && !e.dead);
const free = (g) => { const l = folk(g); return [...l.filter((u) => !u.order), ...l.filter((u) => u.order)]; }; // the ring stands round those who have nothing to do, not round the one who gathers fruit behind the mill
const own = (g, type, built) => g.active.find((e) => e.kind === 'building' && e.type === type && e.owner === 0 && !e.dead && e.id !== g.task.old && (!built || e.built));
const working = (g, b) => folk(g).some((u) => u.order && u.order.t === 'build' && u.order.id === b.id);
// How many trees stand before this place, seen from where the player looks: they would hide a ring on the ground.
const hidden = (g, x, y) => g.ents.reduce((n, e) => { if (e.type !== 'tree' || e.dead) return n; const dx = e.x - x, dy = e.y - y, deep = dx + dy; return n + (deep > 0.5 && deep < 7 && Math.abs(dx - dy) < 3 ? 1 : 0); }, 0);
const shown = new WeakMap(); // the fruit and the tree in the ring stay the same until they are used up
const tree = (g, type) => {
  const h = (type === 'berry' && own(g, 'mill')) || hall(g) || g.task.home, kept = shown.get(g) || {}; shown.set(g, kept); if (kept[type] && !kept[type].dead && kept[type].from === h) return kept[type].e;
  const all = g.ents.filter((e) => e.type === type && e.kind === 'node' && !e.dead).map((e) => ({ e, d: far(e, h) + (type === 'tree' && e.x + e.y < h.x + h.y + 2 ? 14 : 0) /* not one that hides behind the hall */ })).sort((a, b) => a.d - b.d);
  let best = null, bd = 1e9; for (const q of all.slice(0, 40)) { const d = q.d + (type === 'tree' ? hidden(g, q.e.x, q.e.y) * 2 : 0); if (d < bd) { bd = d; best = q.e; } }
  kept[type] = { e: best, from: h, get dead() { return !best || best.dead; } }; return best;
};
const task = (u) => (u.order && u.order.t === 'return' ? u.order.then : u.order), cutter = (g) => folk(g).find((u) => { const o = task(u); return o && o.t === 'gather' && o.res === 'wood'; });
const distant = (g, u) => far(task(u).x !== undefined ? task(u) : u, hall(g) || g.task.home) > 24;
const around = (e, r) => (e ? [{ x: e.x, y: e.y, r }] : []);
const group = (all) => { // one ring round those who stand together near the first of them
  const l = all.filter((u) => far(u, all[0]) < 7); if (!l.length) return []; const c = { x: l.reduce((n, u) => n + u.x, 0) / l.length, y: l.reduce((n, u) => n + u.y, 0) / l.length }; return around(c, Math.max(...l.map((u) => far(u, c))) + 1.1);
};
const know = (g, x, y, r) => { const N = g.map.size, ex = g.players[0].explored; for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++) if (g.map.inside(i, j) && Math.hypot(i - x, j - y) <= r) ex[j * N + i] = 1; g.fogVersion = (g.fogVersion || 0) + 1; };
// What the player has in the hand just now, told by js/firststeps.js with every picture: g.hand = { villager, spearman, town, barracks: how many are chosen, men: the spearmen among them, box: Select is pressed, plan: the building that is being placed,
// put: its place was touched, fits: it can stand there }. It belongs to the screen and is not saved; without a screen everything counts as chosen.
const has = (g, type, n = 1) => !g.hand || (g.hand[type] || 0) >= n, plan = (g, type) => (g.hand && g.hand.plan === type ? g.hand : null);
const pickOne = (t, why = '') => `${why ? why + ', choose' : 'Choose'} a villager first: ${t ? 'tap' : 'click'} one in the ring.`, pickMen = (t) => (t ? 'Choose the spearmen first: press Select, then drag over them.' : 'Choose the spearmen first: draw a box round them.');
const busy = (g) => spears(g).some((u) => foes(g).some((f) => far(u, f) < 4)), near = (g, u) => far(u, g.task.post) < 7 || far(u, g.task.camp) < 8;
const room = (g) => { // the ring outside the village; if somebody stands in the middle of it already it lies beside him: a finger would choose him instead of sending the others
  const p = g.task.post, h = g.task.home, l = far(p, h) || 1; if (!spears(g).some((u) => far(u, p) < 2.2)) return p;
  const q = g.map.nearestPassable(Math.round(p.x + (h.x - p.x) / l * 4), Math.round(p.y + (h.y - p.y) / l * 4), 3); return q ? { x: q[0] + 0.5, y: q[1] + 0.5 } : p;
};
const left = (g) => spears(g).filter((u) => !near(g, u) && !(u.order && u.order.t === 'move' && far(u.order, g.task.post) < 10)); // those who have not been sent to the ring yet
const chosen = (g, l) => !g.hand || l.some((u) => g.hand.men.includes(u.id)), select = (g, l) => (g.hand && !chosen(g, l) && !g.hand.box && touch() ? '#btn-box' : ''); // is one of these in the hand?
// Building goes in two parts: begin it, and wait until it stands.
const site = (type, ready) => ({
  text: (g, t) => {
    const b = own(g, type), n = nameOf(type, 1).toLowerCase(), p = plan(g, type), hit = t ? 'tap' : 'click';
    if (b) return working(g, b) ? `The villager is building the ${n}. More villagers build it faster.` : has(g, 'villager') ? `Now ${t ? 'tap' : 'right-click'} the ${n} that was begun: the villager goes on building.` : pickOne(t, `To build the ${n}`);
    if (!has(g, 'villager')) return pickOne(t, `To build the ${n}`); if (!g.hand) return `Press ${nameOf(type, 1)}, then ${hit} the ground inside the ring.`; if (!p) return `Press ${nameOf(type, 1)}: its button glows below.`;
    return p.put && !p.fits ? `The ${n} cannot stand there. Please ${hit} the ground inside the ring.` : p.put && t ? 'Good. Now press the hammer to build here.' : `Now ${hit} the ground inside the ring.`;
  },
  rings: (g) => { const b = own(g, type); return !has(g, 'villager') && !(b && working(g, b)) ? group(free(g)) : around(b || g.task[type], BUILDINGS[type].size * 0.9); },
  bar: (g) => { const b = own(g, type); return b && !b.built ? b.progress : undefined; }, need: (g) => (own(g, type) ? null : BUILDINGS[type].cost),
  press: (g, t) => { const p = plan(g, type); return own(g, type) ? '' : !p ? `#panel [data-act="build"][data-arg="${type}"]` : t && p.put && p.fits ? '#panel [data-act="place"]' : ''; }, done: (g) => !!own(g, type, true),
  help: (g) => { const s = g.task[type], b = own(g, type); if (b) { b.built = true; b.progress = 1; b.hp = b.maxHp; g.recomputePopCap(0); } else raise(g, type, 0, s.x - 1, s.y - 1); },
});
// text(g, touch), rings(g), press(g): the button that glows, done(g): asked once a second (without it the screen says so), need(g): goods that must be there, help(g): what Skip does for the player
export const STEPS = [
  { key: 'pick', text: (g, t) => `Choose a villager: ${t ? 'tap' : 'click'} one of the people in the ring.`, rings: (g) => group(free(g)) },
  { key: 'fruit', text: (g, t) => (has(g, 'villager') ? `Now ${t ? 'tap' : 'right-click'} the fruit in the ring: the villager who is chosen gathers food.` : pickOne(t, 'To gather food')), rings: (g) => (has(g, 'villager') ? around(tree(g, 'berry'), 1.6) : group(free(g))), done: (g) => folk(g).some((u) => u.order && u.order.t === 'gather' && u.order.res === 'food') },
  { key: 'look', text: (g, t) => (t ? 'Look round the land: drag it with a finger.' : 'Look round the land: move the pointer to the edge of the screen, or press the arrow keys.') },
  { key: 'villager', text: (g, t) => (hall(g)?.queue.length ? 'A new villager is on the way. The bar shows how long it takes.' : g.hand && has(g, 'town') ? 'Press Villager: its button glows below.' : `${t ? 'Tap' : 'Click'} the ${nameOf('town', 1)}, then press Villager.`), rings: (g) => around(hall(g), 3.6), press: () => '#panel [data-act="train"][data-arg="villager"]', need: (g) => (hall(g)?.queue.length ? null : UNITS.villager.cost),
    bar: (g) => { const q = hall(g)?.queue[0]; return q ? Math.min(1, (q.t || 0) / (q.time || UNITS.villager.time)) : undefined; }, done: (g) => g.task.born > 0, help: (g) => { const h = hall(g); put(g, 'villager', 0, h.x + 1, h.y + 5); } },
  { key: 'house', ...site('house') },
  { key: 'wood', text: (g, t) => { const u = cutter(g), hit = t ? 'tap' : 'right-click'; return u ? (distant(g, u) ? (has(g, 'villager') ? `That tree is far away. It is quicker to ${hit} the one in the ring.` : `That tree is far away. ${pickOne(t).replace(' first', '')} Then ${hit} a nearer tree.`) : 'The villager cuts wood and carries it home. Wood is needed for every building.') : has(g, 'villager') ? `Now ${hit} the tree in the ring: wood is needed for every building.` : pickOne(t, 'To cut wood'); },
    rings: (g) => (has(g, 'villager') || (cutter(g) && !distant(g, cutter(g))) ? around(tree(g, 'tree'), 1.8) : group(free(g))), bar: (g) => (g.players[0].got.wood > 0 || g.task.cut ? Math.min(1, g.players[0].got.wood / WOOD) : undefined), done: (g) => g.players[0].got.wood >= WOOD },
  { key: 'barracks', ...site('barracks') },
  { key: 'spearmen', text: (g, t) => { const n = spears(g).length, q = own(g, 'barracks', true)?.queue.length || 0, so = `${Math.min(MEN, n)} of ${MEN}.`; return n + q >= MEN ? `The spearmen are being trained: ${so}` : g.hand && has(g, 'barracks') ? `Press Spearman ${q || n ? 'again' : 'three times'}: ${so}` : `${t ? 'Tap' : 'Click'} the Barracks and train three spearmen: ${so}`; }, rings: (g) => around(own(g, 'barracks', true), 2.8), press: (g) => (spears(g).length + (own(g, 'barracks', true)?.queue.length || 0) < MEN ? '#panel [data-act="train"][data-arg="spearman"]' : ''),
    need: (g) => (spears(g).length + (own(g, 'barracks', true)?.queue.length || 0) < MEN ? UNITS.spearman.cost : null), done: (g) => spears(g).length >= MEN, help: (g) => { const b = own(g, 'barracks', true) || g.task.barracks; put(g, 'spearman', 0, b.x, b.y + 3, Math.max(0, MEN - spears(g).length)); } },
  { key: 'box', text: (g, t) => { const n = g.hand?.spearman || 0; return n && n < MEN ? `Not all three are chosen yet. ${t ? 'Press Select and drag' : 'Draw the box'} once more, a little larger.` : t ? (g.hand?.box ? 'Now drag over the three spearmen with a finger.' : 'Press Select, then drag over the three spearmen: that chooses them all.') : 'Hold the left button and draw a box round the three spearmen.'; }, rings: (g) => group(spears(g)), press: (g, t) => (t && !g.hand?.box ? '#btn-box' : '') },
  { key: 'send', text: (g, t) => { const l = left(g), all = spears(g).length; return !l.length ? 'The spearmen are on their way. Look round while they march.' : !chosen(g, l) ? (l.length < all ? `Not all of them have been sent. Choose the others: ${t ? 'press Select, then drag over them.' : 'draw a box round them.'}` : pickMen(t)) : `${t ? 'Tap' : 'Right-click'} the ground in the ring outside the village: the spearmen march there.`; },
    rings: (g) => { const l = left(g); return l.length && !chosen(g, l) ? group(l) : around(room(g), 3); }, press: (g) => (left(g).length ? select(g, left(g)) : ''), done: (g) => spears(g).filter((u) => near(g, u)).length >= Math.min(2, spears(g).length || 9), begin: (g) => say(g, 'A robbers’ camp has been found near the village.', false, g.task.post) },
  { key: 'camp', text: (g, t) => (chosen(g, spears(g)) || busy(g) ? `${t ? 'Tap' : 'Right-click'} a robber: the spearmen drive the robbers away. ${foes(g).length} left.` : pickMen(t)), rings: (g) => (chosen(g, spears(g)) || busy(g) ? around(g.task.camp, 5).map((q) => ({ ...q, bad: true })) : group(spears(g))), press: (g) => (busy(g) ? '' : select(g, spears(g))), done: (g) => !foes(g).length, help: (g) => { for (const u of foes(g)) u.fled = true; } },
];
export const now = (g) => STEPS.find((s) => !g.task.did[s.key]);

function setup(g) {
  const map = g.map, s = map.starts[0], T = g.task = { did: {}, step: '', born: 0, home: { x: s.x, y: s.y } }, H = g.addBuilding('town', 0, s.x - 2, s.y - 2, true);
  put(g, 'villager', 0, H.x - 1, H.y + 7, 6, 3); T.old = 0; know(g, H.x, H.y, 28); // the people know the country round their village
  // the robbers' camp: open ground some thirty tiles off, to which a short way leads; the place before it is where the spearmen gather
  const all = []; for (let a = 0; a < 6.28; a += 0.15) for (let d = 26; d <= 36; d += 2) { const x = Math.round(H.x + Math.cos(a) * d), y = Math.round(H.y + Math.sin(a) * d); if (map.inside(x, y) && map.areaFree(x - 5, y - 5, 10)) all.push({ x, y, v: d + Math.abs(Math.sin(a - 0.8)) * 6 }); }
  all.sort((p, q) => p.v - q.v); let way = null; const at = all.find((p) => { way = map.findPath(H.x, H.y + 5, { x: p.x + 0.5, y: p.y + 0.5 }) || []; return map.reached && way.length && way.reduce((n, q, k) => n + (k ? far(q, way[k - 1]) : 0), 0) < far(p, H) * 1.35; }) || all[0] || { x: H.x + 26, y: H.y };
  T.camp = { x: at.x + 0.5, y: at.y + 0.5 }; const l = far(T.camp, H), p = map.nearestPassable(Math.round(T.camp.x + (H.x - T.camp.x) / l * 11), Math.round(T.camp.y + (H.y - T.camp.y) / l * 11), 6); T.post = { x: p[0] + 0.5, y: p[1] + 0.5 };
  let low = 1e9; const P = T.post; for (let y = -4; y <= 4; y++) for (let x = -4; x <= 4; x++) { const q = { x: P.x + x, y: P.y + y }; if (far(q, T.camp) < 9.5 || !map.areaFree(Math.floor(q.x) - 2, Math.floor(q.y) - 2, 5)) continue; const v = hidden(g, q.x, q.y) * 2 + Math.hypot(x, y); if (v < low) { low = v; T.post = q; } } // where no tree hides the ring
  const tents = raise(g, 'camp', 1, at.x - 2 - Math.round((H.x - T.camp.x) / l * 2), at.y - 2 - Math.round((H.y - T.camp.y) / l * 2)); if (tents) tents.fled = true; // left behind by somebody else long ago: nobody strikes it
  for (const u of put(g, 'robber', 1, T.camp.x + (H.x - T.camp.x) / l * 2.5, T.camp.y + (H.y - T.camp.y) / l * 2.5, ROBBERS, 2)) { u.firm = true; u.dir = 3; }
}

// Open ground for the house and the barracks near the hall, on the side that is seen from the start. Asked for only when the mill, the fruit and the rocks of the village stand (js/levels.js homestead, after setup).
function plots(g) {
  const T = g.task, map = g.map, H = hall(g);
  const open = (type, from, to, not) => { const z = BUILDINGS[type].size; let best = null, low = 1e9; for (let y = Math.floor(H.y - to); y <= H.y + to; y++) for (let x = Math.floor(H.x - to); x <= H.x + to; x++) { const c = { x: x + z / 2, y: y + z / 2 }, d = far(c, H); if (d < from || d > to || (not && far(c, not) < 7) || !map.areaFree(x - 2, y - 2, z + 4)) continue; const v = d + Math.abs(c.x - H.x - (c.y - H.y)) * 0.2 - (c.x + c.y - H.x - H.y) * 0.15; if (v < low) { low = v; best = c; } } return best || { x: H.x + from, y: H.y + from }; };
  T.house = open('house', 8, 16); T.barracks = open('barracks', 9, 18, T.house);
}
function judge(g) {
  const T = g.task, P = g.players[0]; if (g.over) return; if (!T.house) plots(g);
  if (T.did.camp !== 1 && !hall(g)) raise(g, 'town', 0, T.home.x - 2, T.home.y - 2); // whoever tears down the hall or sends everybody away can still learn
  if (!folk(g).length) { const h = hall(g) || T.home; put(g, 'villager', 0, h.x + 1, h.y + 6, 2); }
  T.most ??= folk(g).length; const n = folk(g).length; if (n > T.most) T.born += n - T.most; T.most = n;
  for (const u of mine(g, 0)) if (g.time - (u.lastHit ?? -9) > 3 || u.hp < u.maxHp * 0.4) u.hp = Math.min(u.maxHp, u.hp + 4); // nobody dies in a lesson
  for (const u of g.ents) if (u.type === 'robber' && u.fled && !u.dead) { // beaten: they run off into the country
    if (!u.gone) { u.gone = g.time; const l = far(T.camp, T.home), q = g.map.nearestPassable(Math.round(T.camp.x + (T.camp.x - T.home.x) / l * 24 + (u.id % 5) * 3 - 6), Math.round(T.camp.y + (T.camp.y - T.home.y) / l * 24), 12); if (q) g.cmdMove([u], q[0] + 0.5, q[1] + 0.5, false); }
    if (g.time - u.gone > 12 || (!u.order && g.time - u.gone > 2)) leave(g, u);
  }
  for (const s of STEPS) if (!T.did[s.key] && s.done && s.done(g)) tick(g, s.key);
  const s = now(g);
  if (!s) { T.won ??= g.time; if (g.time - T.won > 3) { T.end = 'done'; g.over = 'victory'; } return; }
  if (T.step !== s.key) { T.step = s.key; if (s.begin) s.begin(g); if (s.key === 'send') see(g); }
  const cost = s.need && s.need(g); if (cost) for (const k in cost) if (P.res[k] < cost[k]) P.res[k] = cost[k]; // goods never run out here
  if (P.popCap < P.pop + MEN) P.popCap = P.pop + MEN;
}
const tick = (g, key) => { if (g.task.did[key]) return; g.task.did[key] = 1; g.task.at = g.time; };
// The way to the camp is known, and who sits there.
function see(g) {
  const T = g.task; for (let k = 0; k <= 12; k++) know(g, T.home.x + (T.camp.x - T.home.x) * k / 12, T.home.y + (T.camp.y - T.home.y) * k / 12, 5); know(g, T.camp.x, T.camp.y, 8);
  for (const e of g.active) if (e.owner === 1) { e.known = true; e.seen = true; }
}

export const firststeps = {
  id: 'firststeps', title: 'First steps', lesson: true, names: ['Your village', 'Robbers'], flags: [], most: 60, lastAge: 1,
  builds: ['house', 'barracks', 'storehouse', 'farm'], raises: { town: ['villager'], barracks: ['spearman'] },
  hint: 'One task at a time stands at the top left. Nobody is in a hurry here.', truth: '', story: '',
  get land() { return region(LAND, SIZE, 1, 0, 2); },
  setup, judge, tick,
  tasks(g) { const s = now(g), t = touch(), n = STEPS.filter((q) => g.task.did[q.key]).length; if (!s) return ['The robbers run away. All tasks are done.']; const bar = s.bar && s.bar(g); return [bar === undefined ? s.text(g, t) : { text: s.text(g, t), bar }, `Done: ${n} of ${STEPS.length}`]; },
  risks: () => [],
  rings(g) { const s = now(g); return s && s.rings ? s.rings(g) : []; },
  press(g) { const s = now(g); return (s && s.press && s.press(g, touch())) || ''; },
  acts: (g) => (now(g) ? [...(g.away ? [{ key: 'where', label: 'Show me where' }] : []), { key: 'skip', label: 'Skip this task' }, { key: 'leave', label: 'End the lesson' }] : []),
  act(g, key) {
    if (key === 'leave') { g.task.end = 'left'; g.over = 'victory'; return; }
    if (key === 'where') { g.lead = true; return; } // js/firststeps.js takes the view there
    const s = now(g); if (!s || key !== 'skip') return; if (s.help) s.help(g); tick(g, s.key); judge(g);
  },
  ending: (g) => (g.task.end === 'left' ? ['See you soon', 'The first steps are always there, under How to Play.'] : ['Well done', 'The village stands, the robbers are gone, and everything else grows from these few steps.']),
};
