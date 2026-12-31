// The beginning of a match is alive. When the lamp goes out one stroke of a great drum is heard. In an open match whoever gives no order yet sees his villagers go to work by themselves instead of standing about, and
// the view settles from a little nearer; within the first 40 seconds something happens near the village: a trader's carts pass, deer break out of the grass, or a rider brings word of gold. Never an attack,
// and never the same as the last time. All of it is made for the eye and the ear, but for the villagers, who really work: every order of the player goes first.
// Battles, First Steps and saved games only have the drum (a saved game not even that). js/main.js calls ready() when a match is laid out and rouse() when the lamp goes out.
// Off: ?still in the address, or window.ALIVE = false. The view keeps still for people who asked their system for less movement.
import { stamped } from './fresh.js';
import { strength } from './volume.js';
import { sideOf } from './tidings.js';
import { nameOf } from './data.js';
const AFTER = 1.4, APART = 0.45, NEAR = 1.16; // seconds of the match until the first one goes; between one and the next; how much nearer the view begins
const DAWN = 40, LAST = 'aoi-dawn'; // seconds the goal and the first words stand larger (css/firststeps.css); what happened the last time

export const alive = () => window.ALIVE !== false && !new URLSearchParams(location.search).has('still');

let drum = null;
export function ready(app) { if (!drum && alive()) drum = fetch(stamped('assets/sound/greatdrum_1.mp3')).then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null); }
async function stroke(app) {
  const A = app.audio, c = A.ctx, loud = strength(A.vol.fight); if (!c || c.state !== 'running' || A.muted || !loud || !drum) return; const file = await drum; if (!file) { drum = null; return; }
  const b = await c.decodeAudioData(file.slice(0)).catch(() => null); if (!b) return; const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; g.gain.value = 0.6 * loud; s.connect(g); g.connect(A.roof || c.destination); s.start(); window.DRUM = (window.DRUM || 0) + 1;
}

export function rouse(app, g) {
  if (!alive()) return; stroke(app); const hud = document.getElementById('hud'); hud.classList.add('dawn'); const light = setInterval(() => { if (app.game === g && g.time < DAWN) return; clearInterval(light); hud.classList.remove('dawn'); }, 500);
  if (g.mission) return; const R = app.renderer;
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches && !R.zoomTo && Math.abs(R.cam.zoom / R.homeZoom() - 1) < 0.01) { R.cam.zoom = R.homeZoom() * NEAR; R.zoomStep(0); }
  const free = (u) => !u.dead && !u.order && !u.path && !app.view.selected.has(u.id) && app.view.selected.size === 0, folk = g.ents.filter((e) => e.type === 'villager' && e.owner === 0 && !e.dead), hall = g.ents.find((e) => e.type === 'town' && e.owner === 0 && !e.dead); if (!hall) return;
  try { happen(app, g, hall); } catch (e) { console.warn('dawn', e); }
  const nodes = (res) => g.ents.filter((e) => e.kind === 'node' && e.res === res && !e.dead && g.shown(e)).sort((a, b) => Math.hypot(a.x - hall.x, a.y - hall.y) - Math.hypot(b.x - hall.x, b.y - hall.y)).slice(0, 8);
  let n = 0; const timer = setInterval(() => {
    if (app.game !== g || g.over || n >= folk.length) { clearInterval(timer); return; }
    if (app.paused || g.time < AFTER + n * APART) return;
    const u = folk[n++], l = nodes(n % 3 ? 'food' : 'wood'); if (!free(u) || !l.length) return; // two to the fruit, one to the trees
    g.cmdGather([u], l.sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y))[Math.floor(n / 3) % Math.min(2, l.length)]);
  }, 120);
}

// ---- one small event
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
// a way over open ground from outside the known land past the village and out again, or only to it
function road(g, hall, by) {
  const M = g.map, at = (a, d) => { const p = M.nearestPassable(Math.round(hall.x + Math.cos(a) * d), Math.round(hall.y + Math.sin(a) * d), 3); return p && { x: p[0] + 0.5, y: p[1] + 0.5 }; };
  const go = (p, q) => { const w = M.findPath(p.x, p.y, q) || []; return M.reached && w.length ? w : null; }, long = (w) => w.reduce((n, q, k) => n + (k ? far(q, w[k - 1]) : 0), 0);
  for (let t = 0; t < 14; t++) { const a = Math.random() * 6.28, p = at(a, 19), m = at(a + 0.8 * (t % 2 ? 1 : -1), by), q = at(a + 1.7 * (t % 2 ? 1 : -1), 20); if (!p || !m || !q) continue; const u = go(p, m), v = u && go(m, q); if (v && long(u) < 26 && long(v) < 28) return { to: [p, ...u], on: [p, ...u, ...v] }; }
  return null;
}
const EVENTS = {
  carts(app, g, hall) { // two carts and the people who lead them
    const w = road(g, hall, 7.5); if (!w) return false; const F = app.folk, o = 10 + Math.floor(Math.random() * 6), side = (d) => w.on.map((q) => ({ x: q.x + d, y: q.y + d }));
    F.pass('supplycart', o, w.on, 1.15, 5); F.pass('villager', o, side(0.5), 1.15, 5.4); F.pass('supplycart', o, w.on, 1.15, 7.4); F.pass('villagerw', o, side(0.45), 1.15, 9.2);
    later(app, g, 14, () => app.ui.toast('A trader’s carts pass your village on their way to the next market.', '', 6000)); return true;
  },
  deer(app, g, hall) {
    // in full sight: well within the picture, and nothing that stands before them hides them
    const L = app.life, R = app.renderer, near = g.ents.filter((e) => (e.kind === 'node' || e.kind === 'building') && !e.dead && far(e, hall) < 20), hides = (x, y) => near.some((e) => { const dx = e.x - x, dy = e.y - y, r = (e.size || 1) / 2; return Math.abs(dx - dy) < 1.6 + r && dx + dy > -1.5 && dx + dy < 5 + r * 2; });
    let h = null; for (let t = 0; t < 160 && !h; t++) { const a = Math.random() * 6.28, d = 4.5 + Math.random() * 6, x = hall.x + Math.cos(a) * d, y = hall.y + Math.sin(a) * d, [sx, sy] = R.project(x, y); if (sx > R.vw * 0.12 && sx < R.vw * 0.88 && sy > R.vh * 0.2 && sy < R.vh * 0.68 && !(sx < 330 && sy < 210) && g.shown({ x, y, kind: 'node' }) !== false && g.exploredAt(x, y) && L.free(x, y, 0.4) && !hides(x, y)) h = L.group(x, y, ['buck', 'doe', 'doe', 'doe'], 1.5); }
    if (!h) return false; later(app, g, 11, () => { for (const c of h.all) L.scare(c, hall.x, hall.y, true); }); return true;
  },
  rider(app, g, hall) { // he tells the truth: the nearest gold, or else stone, that nobody has seen yet ('iron' is the old name of gold in the rules)
    const next = (res) => g.ents.filter((e) => e.kind === 'node' && e.res === res && !e.dead && !g.exploredAt(e.x, e.y) && far(e, hall) < 60).sort((a, b) => far(a, hall) - far(b, hall))[0], l = next('iron') || next('stone'), way = l && sideOf(g, l.x, l.y), w = way && road(g, hall, 5.5); if (!w) return false;
    app.folk.pass('horseman', 0, w.on, 3.4, 9); later(app, g, 14, () => app.ui.toast(`Your rider brings word: ${l.res === 'iron' ? 'gold' : 'stone'} lies ${way} of the ${nameOf('town', g.players[0].age)}.`, '', 9000)); return true;
  },
};
function later(app, g, t, f) { const k = setInterval(() => { if (app.game !== g) clearInterval(k); else if (g.time >= t) { clearInterval(k); if (!g.over) f(); } }, 250); }
function happen(app, g, hall) {
  let was = ''; try { was = localStorage.getItem(LAST) || ''; } catch (e) { /* then it may be the same again */ } const ask = window.DAWN_IS; // a test may ask for one
  const l = ask ? [ask] : Object.keys(EVENTS).filter((k) => k !== was).sort(() => Math.random() - 0.5); for (const k of l) if (EVENTS[k](app, g, hall)) { app.dawn = k; try { localStorage.setItem(LAST, k); } catch (e) { /* storage unavailable */ } return; }
}
