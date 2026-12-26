// A living village behind the start screen: a small game of its own, played by nobody, drawn until the match begins.
import { Game } from './game.js';

// The start screen is the pavilion above the river (js/startmenu.js). With ?plain in the address the older one stands here: a living village behind a sheet; the tests may use it.
const VIEW = !new URLSearchParams(location.search).has('plain');
if (VIEW) import('./startmenu.js').then(({ title }) => { const { app } = window; app.title = title; return title.ready().then(() => { if (!app.intro?.on) title.begin(); }); }).catch((e) => console.warn('start screen', e)).finally(() => document.documentElement.classList.remove('pavilion'));

const HOMES = [['house', -7, -5], ['house', -4, -6], ['storehouse', 5, -4], ['farm', 4, 1], ['house', -6, 3], ['stable', 0, -7], ['tower', 6, 5], ['barracks', -2, 5]];
const PEOPLE = [['spearman', 1.5, 4.2], ['spearman', 2.2, 3.6], ['swordsman', 2.4, 5], ['swordsman', 3.1, 4.4], ['archer', 0.6, 5.1], ['horseman', -3.4, 1.2], ['elephant', 3.4, 7]];

// The pictures of the battles, the choice of look and the page of controls.
function dressTitle(app) {
  const $ = (id) => document.getElementById(id), look = $('look');
  app.ui.fillPics($('screen-start'));
  $('look-name').textContent = look.selectedOptions[0]?.text || '';
  const turn = (d) => { look.selectedIndex = (look.selectedIndex + d + look.length) % look.length; look.dispatchEvent(new Event('change')); $('look-name').textContent = look.selectedOptions[0].text; app.ui.fillPics($('screen-start')); };
  $('look-prev').onclick = () => turn(-1); $('look-next').onclick = () => turn(1);
  const kept = $('btn-continue'), said = /^Continue: (.*), (\S+) played$/.exec(kept.textContent);
  if (said) { const small = document.createElement('small'); small.textContent = `${said[1]}, ${said[2]}`; kept.replaceChildren('Continue', small); }
  const page = (open) => { $('help').hidden = !open; $(open ? 'help-close' : 'btn-help').focus({ focusVisible: false, preventScroll: true }); if (open) $('help').scrollTop = 0; }; // the page opens at its top, not at the button at its end
  $('btn-help').onclick = () => page(true); $('help-close').onclick = () => page(false);
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !app.game && !$('help').hidden && !$('screen-start').classList.contains('view') && $('screen-menu').hidden) page(false); }); // Escape closes it here as in a match
}

export function titleScene(app) {
  dressTitle(app);
  if (VIEW) return;
  const g = new Game({ seed: 7, difficulty: 'easy', herds: false, place: null }), R = app.renderer;
  const old = g.ents.find((e) => e.owner === 0 && e.type === 'town');
  if (!old) return;
  const x = old.x - 6, y = old.y - 6, near = (e) => Math.max(Math.abs(e.x - x), Math.abs(e.y - y)) < 9;
  for (const e of [...g.ents]) if (e === old || (e.owner !== 1 && near(e))) g.kill(e); // a clear site, away from the edge of the map
  g.corpses.length = 0; g.events.length = 0; g.revealAll();
  g.addBuilding('town', 0, Math.round(x - 2), Math.round(y - 2), true);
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
    R.padBottom = R.padTop = 0; R.centerOn(x, y);
    R.cam.y -= 170 / R.cam.zoom; // away from the edge of the map
    if (wide) R.cam.x -= 310 / R.cam.zoom; // the sheet stands on the left, the village on the right
    R.draw(g, view, 1, dt);
  };
  requestAnimationFrame(draw);
}
