// FIRST STEPS: a lesson that is played, not read. A small calm match for one player on a real piece of country: one task at a time, each fulfilled by really doing it, no enemy who comes, nothing to lose.
// It is no battle of a campaign: it stands in no list and counts for nothing. js/firststeps.js opens it, watches the screen (the view, who is chosen) and makes the buttons glow.
// Everything that is remembered lies in g.task as plain data and is saved with the game: did: { key: 1 } what has been done, also ahead of its turn.
import { region } from '../regions.js';
import { put, raise, leave, mine, say, soldiers } from './kit.js';
import { BUILDINGS, UNITS, nameOf } from '../data.js';

const LAND = 'godavari', SIZE = 161, MEN = 3, WOOD = 10, ROBBERS = 4;
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), touch = () => typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
const folk = (g) => mine(g, 0, 'villager'), spears = (g) => mine(g, 0, 'spearman'), foes = (g) => mine(g, 1).filter((u) => !u.fled), hall = (g) => g.ents.find((e) => e.type === 'town' && e.owner === 0 && !e.dead);
const own = (g, type, built) => g.ents.find((e) => e.kind === 'building' && e.type === type && e.owner === 0 && !e.dead && e.id !== g.task.old && (!built || e.built));
const working = (g, b) => folk(g).some((u) => u.order && u.order.t === 'build' && u.order.id === b.id);
const tree = (g, type) => { const h = (type === 'berry' && own(g, 'mill')) || hall(g) || g.task.home; let best = null, bd = 1e9; for (const e of g.ents) if (e.type === type && e.kind === 'node' && !e.dead) { const d = far(e, h) + (type === 'tree' && e.x + e.y < h.x + h.y + 2 ? 14 : 0); /* not one that hides behind the hall */ if (d < bd) { bd = d; best = e; } } return best; };
const around = (e, r) => (e ? [{ x: e.x, y: e.y, r }] : []);
const group = (all) => { // one ring round those who stand together near the first of them
  const l = all.filter((u) => far(u, all[0]) < 7); if (!l.length) return []; const c = { x: l.reduce((n, u) => n + u.x, 0) / l.length, y: l.reduce((n, u) => n + u.y, 0) / l.length }; return around(c, Math.max(...l.map((u) => far(u, c))) + 1.1);
};
const know = (g, x, y, r) => { const N = g.map.size, ex = g.players[0].explored; for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++) if (g.map.inside(i, j) && Math.hypot(i - x, j - y) <= r) ex[j * N + i] = 1; g.fogVersion = (g.fogVersion || 0) + 1; };
// Building goes in two parts: begin it, and wait until it stands.
const site = (type, ready) => ({
  text: (g, t) => { const b = own(g, type), n = nameOf(type, 1).toLowerCase(); return !b ? `Choose a villager, press ${nameOf(type, 1)}, then ${t ? 'tap' : 'click'} the ground inside the ring${t ? ' and press the hammer' : ''}.` : working(g, b) ? `The villager is building the ${n}. More villagers build it faster.` : `Choose a villager and ${t ? 'tap' : 'right click'} the ${n} that was begun.`; },
  rings: (g) => { const b = own(g, type); return b ? around(b, BUILDINGS[type].size * 0.9) : around(g.task[type], BUILDINGS[type].size * 0.9); },
  bar: (g) => { const b = own(g, type); return b && !b.built ? b.progress : undefined; }, need: (g) => (own(g, type) ? null : BUILDINGS[type].cost),
  press: (g) => (own(g, type) ? '' : `#panel [data-act="build"][data-arg="${type}"]`), done: (g) => !!own(g, type, true),
  help: (g) => { const s = g.task[type], b = own(g, type); if (b) { b.built = true; b.progress = 1; b.hp = b.maxHp; g.recomputePopCap(0); } else raise(g, type, 0, s.x - 1, s.y - 1); },
});
// text(g, touch), rings(g), press(g): the button that glows, done(g): asked once a second (without it the screen says so), need(g): goods that must be there, help(g): what Skip does for the player
export const STEPS = [
  { key: 'look', text: (g, t) => (t ? 'Look round the land: drag it with a finger.' : 'Look round the land: move the pointer to the edge of the screen.') },
  { key: 'pick', text: (g, t) => `Choose a villager: ${t ? 'tap' : 'click'} one of the people in the ring.`, rings: (g) => group(folk(g)) },
  { key: 'fruit', text: (g, t) => `Now ${t ? 'tap' : 'right click'} the fruit in the ring: the villager who is chosen gathers food.`, rings: (g) => around(tree(g, 'berry'), 1.6), done: (g) => folk(g).some((u) => u.order && u.order.t === 'gather' && u.order.res === 'food') },
  { key: 'villager', text: (g, t) => (hall(g)?.queue.length ? 'A new villager is on the way. The bar shows how long it takes.' : `${t ? 'Tap' : 'Click'} the ${nameOf('town', 1)}, then press Villager.`), rings: (g) => around(hall(g), 3.6), press: () => '#panel [data-act="train"][data-arg="villager"]', need: (g) => (hall(g)?.queue.length ? null : UNITS.villager.cost),
    bar: (g) => { const q = hall(g)?.queue[0]; return q ? Math.min(1, (q.t || 0) / (q.time || UNITS.villager.time)) : undefined; }, done: (g) => g.task.born > 0, help: (g) => { const h = hall(g); put(g, 'villager', 0, h.x + 1, h.y + 5); } },
  { key: 'house', ...site('house') },
  { key: 'wood', text: (g, t) => `Choose a villager and ${t ? 'tap' : 'right click'} a tree: wood is needed for every building.`, rings: (g) => around(tree(g, 'tree'), 1.8), bar: (g) => (g.players[0].got.wood > 0 || g.task.cut ? Math.min(1, g.players[0].got.wood / WOOD) : undefined), done: (g) => g.players[0].got.wood >= WOOD },
  { key: 'barracks', ...site('barracks') },
  { key: 'spearmen', text: (g, t) => `${t ? 'Tap' : 'Click'} the Barracks and train three spearmen: ${Math.min(MEN, spears(g).length)} of ${MEN}.`, rings: (g) => around(own(g, 'barracks', true), 2.8), press: (g) => (spears(g).length + (own(g, 'barracks', true)?.queue.length || 0) < MEN ? '#panel [data-act="train"][data-arg="spearman"]' : ''),
    need: (g) => (spears(g).length + (own(g, 'barracks', true)?.queue.length || 0) < MEN ? UNITS.spearman.cost : null), done: (g) => spears(g).length >= MEN, help: (g) => { const b = own(g, 'barracks', true) || g.task.barracks; put(g, 'spearman', 0, b.x, b.y + 3, Math.max(0, MEN - spears(g).length)); } },
  { key: 'box', text: (g, t) => (t ? 'Press Select, then drag over the three spearmen: that chooses them all.' : 'Hold the left button and draw a box round the three spearmen.'), rings: (g) => group(spears(g)), press: (g, t) => (t ? '#btn-box' : '') },
  { key: 'send', text: (g, t) => `${t ? 'Tap' : 'Right click'} the ground in the ring outside the village: the spearmen march there.`, rings: (g) => around(g.task.post, 3), done: (g) => spears(g).filter((u) => far(u, g.task.post) < 4 || far(u, g.task.camp) < 8).length >= Math.min(2, spears(g).length || 9), begin: (g) => say(g, 'A robbers’ camp has been found near the village.', false, g.task.post) },
  { key: 'camp', text: (g, t) => `${t ? 'Tap' : 'Right click'} a robber: the spearmen drive the robbers away. ${foes(g).length} left.`, rings: (g) => around(g.task.camp, 5).map((q) => ({ ...q, bad: true })), done: (g) => !foes(g).length, help: (g) => { for (const u of foes(g)) u.fled = true; } },
];
export const now = (g) => STEPS.find((s) => !g.task.did[s.key]);

function setup(g) {
  const map = g.map, s = map.starts[0], T = g.task = { did: {}, step: '', born: 0, home: { x: s.x, y: s.y } }, H = g.addBuilding('town', 0, s.x - 2, s.y - 2, true);
  put(g, 'villager', 0, H.x - 1, H.y + 7, 6, 3); T.old = 0; know(g, H.x, H.y, 28); // the people know the country round their village
  // the robbers' camp: open ground some thirty tiles off, to which a short way leads; the place before it is where the spearmen gather
  const all = []; for (let a = 0; a < 6.28; a += 0.15) for (let d = 26; d <= 36; d += 2) { const x = Math.round(H.x + Math.cos(a) * d), y = Math.round(H.y + Math.sin(a) * d); if (map.inside(x, y) && map.areaFree(x - 5, y - 5, 10)) all.push({ x, y, v: d + Math.abs(Math.sin(a - 0.8)) * 6 }); }
  all.sort((p, q) => p.v - q.v); let way = null; const at = all.find((p) => { way = map.findPath(H.x, H.y + 5, { x: p.x + 0.5, y: p.y + 0.5 }) || []; return map.reached && way.length && way.reduce((n, q, k) => n + (k ? far(q, way[k - 1]) : 0), 0) < far(p, H) * 1.35; }) || all[0] || { x: H.x + 26, y: H.y };
  T.camp = { x: at.x + 0.5, y: at.y + 0.5 }; const l = far(T.camp, H), p = map.nearestPassable(Math.round(T.camp.x + (H.x - T.camp.x) / l * 11), Math.round(T.camp.y + (H.y - T.camp.y) / l * 11), 6); T.post = { x: p[0] + 0.5, y: p[1] + 0.5 };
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
  for (const e of g.ents) if (e.owner === 1) { e.known = true; e.seen = true; }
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
  acts: (g) => (now(g) ? [{ key: 'skip', label: 'Skip this task' }, { key: 'leave', label: 'End the lesson' }, ...(g.away ? [{ key: 'where', label: 'Show me where' }] : [])] : []),
  act(g, key) {
    if (key === 'leave') { g.task.end = 'left'; g.over = 'victory'; return; }
    if (key === 'where') { g.lead = true; return; } // js/firststeps.js takes the view there
    const s = now(g); if (!s || key !== 'skip') return; if (s.help) s.help(g); tick(g, s.key); judge(g);
  },
  ending: (g) => (g.task.end === 'left' ? ['See you soon', 'The first steps are always there, under How to Play.'] : ['Well done', 'The village stands, the robbers are gone, and everything else grows from these few steps.']),
};
