// The first picture of a match is alive: whoever begins an open match and gives no order yet sees his villagers go to work by themselves instead of standing about, and the view settles from a little nearer.
// A people that has something to do; nobody is hurried, and every order of the player goes first. Only on the screen (js/main.js calls it when the lamp goes out), never in a battle, in First Steps or in a saved game.
// Off: ?still in the address, or window.ALIVE = false. The view keeps still for people who asked their system for less movement.
const AFTER = 1.4, APART = 0.45, NEAR = 1.16; // seconds of the match until the first one goes; between one and the next; how much nearer the view begins

export const alive = () => window.ALIVE !== false && !new URLSearchParams(location.search).has('still');

export function rouse(app, g) {
  if (!alive()) return; const R = app.renderer;
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches && !R.zoomTo && Math.abs(R.cam.zoom / R.homeZoom() - 1) < 0.01) { R.cam.zoom = R.homeZoom() * NEAR; R.zoomStep(0); }
  const free = (u) => !u.dead && !u.order && !u.path && !app.view.selected.has(u.id) && app.view.selected.size === 0, folk = g.ents.filter((e) => e.type === 'villager' && e.owner === 0 && !e.dead), hall = g.ents.find((e) => e.type === 'town' && e.owner === 0 && !e.dead); if (!hall) return;
  const nodes = (res) => g.ents.filter((e) => e.kind === 'node' && e.res === res && !e.dead && g.shown(e)).sort((a, b) => Math.hypot(a.x - hall.x, a.y - hall.y) - Math.hypot(b.x - hall.x, b.y - hall.y)).slice(0, 8);
  let n = 0; const timer = setInterval(() => {
    if (app.game !== g || g.over || n >= folk.length) { clearInterval(timer); return; }
    if (app.paused || g.time < AFTER + n * APART) return;
    const u = folk[n++], l = nodes(n % 3 ? 'food' : 'wood'); if (!free(u) || !l.length) return; // two to the fruit, one to the trees
    g.cmdGather([u], l.sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y))[Math.floor(n / 3) % Math.min(2, l.length)]);
  }, 120);
}
