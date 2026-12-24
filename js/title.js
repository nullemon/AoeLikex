// A living village behind the start screen: a small game of its own, played by nobody, drawn until the match begins.
import { Game } from './game.js';

const HOMES = [['house', -7, -5], ['house', -4, -6], ['storehouse', 5, -4], ['farm', 4, 1], ['house', -6, 3], ['stable', 0, -7], ['tower', 6, 5], ['barracks', -2, 5]];
const PEOPLE = [['spearman', 1.5, 4.2], ['spearman', 2.2, 3.6], ['swordsman', 2.4, 5], ['swordsman', 3.1, 4.4], ['archer', 0.6, 5.1], ['horseman', -3.4, 1.2], ['elephant', 3.4, 7]];

export function titleScene(app) {
  const g = new Game({ seed: 7, difficulty: 'easy' }), R = app.renderer;
  const hall = g.ents.find((e) => e.owner === 0 && e.type === 'town');
  if (!hall) return;
  const { x, y } = hall, near = (e) => Math.max(Math.abs(e.x - x), Math.abs(e.y - y)) < 9;
  for (const e of g.ents) if (e.kind === 'node' && near(e)) g.kill(e);
  for (const [t, dx, dy] of HOMES) if (g.canPlace(0, t, Math.round(x + dx), Math.round(y + dy)) !== false) g.addBuilding(t, 0, Math.round(x + dx), Math.round(y + dy), true);
  for (const [t, dx, dy] of PEOPLE) g.addUnit(t, 0, x + dx, y + dy);
  g.revealAll(); g.players[0].visible.fill(1); g.fogVersion++; g.updateFog = () => {};
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const view = { selected: new Set(), markers: [], hover: null, placing: null, box: null };
  let last = 0, size = '';
  const draw = (now) => {
    if (app.game) return;
    requestAnimationFrame(draw);
    const dt = Math.min(0.05, (now - last) / 1000), s = R.vw + 'x' + R.vh + R.dpr;
    if (dt < 0.03 || (still && s === size)) return; // thirty pictures a second are enough here
    last = now; size = s;
    if (!still) { g.tick(dt); g.events.length = 0; }
    const wide = R.vw > 900;
    R.cam.zoom = wide ? 1.25 : 0.9;
    R.padBottom = 0; R.centerOn(x, y);
    R.cam.y -= 130 / R.cam.zoom; // away from the edge of the map
    if (wide) R.cam.x -= 330 / R.cam.zoom; // the sheet stands on the left, the village on the right
    R.draw(g, view, 1, dt);
  };
  requestAnimationFrame(draw);
}
