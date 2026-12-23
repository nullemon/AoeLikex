// Entry point: loads art, starts a match, runs the game loop and the menus.
import { Game } from './game.js';
import { LOOK, LOOKS, setLook } from './looks.js';
import { AI } from './ai.js';
import { Sprites } from './sprites.js';
import { Renderer } from './render.js';
import { Input } from './input.js';
import { UI } from './ui.js';
import { Audio } from './audio.js';

const $ = (id) => document.getElementById(id);
const STEP = 1 / 30;

const app = {
  game: null, ai: null, paused: true, difficulty: 'standard',
  view: { selected: new Set(), hover: null, markers: [], placing: null, box: null, boxMode: false, amove: false },
  sprites: new Sprites(),
  audio: new Audio(),
  idleIndex: 0,

  start() {
    const seed = +new URLSearchParams(location.search).get('seed') || Math.floor(Math.random() * 1e6) + 1;
    this.game = new Game({ seed, difficulty: this.difficulty });
    this.ai = new AI(this.game, 1);
    this.view.selected.clear();
    this.view.placing = null; this.view.box = null; this.view.markers.length = 0;
    this.groups = {};
    this.paused = false;
    this.acc = 0;
    for (const id of ['screen-start', 'screen-end', 'screen-menu']) $(id).hidden = true;
    $('hud').hidden = false;
    this.renderer.resize();
    this.lastAlarm = -99;
    // start at a zoom where sprite pixels land evenly on screen pixels
    const R = this.renderer, z = Math.min(1.15, Math.max(0.7, R.vw / 1100)), d = Math.max(1, R.dpr);
    R.cam.zoom = Math.round(z * d * 2) / 2 / d;
    R.stains.length = 0;
    this.renderer.padBottom = $('panel').offsetHeight || 0;
    this.goHome();
    this.ui.dirty = true;

    this.ui.toast('Gather food and wood, build houses, then raise an army. Kosala lies across the river.');
  },
  goHome() {
    const g = this.game;
    const town = g.ents.find((e) => e.owner === 0 && e.type === 'town' && !e.dead) || g.ents.find((e) => e.owner === 0 && !e.dead);
    if (town) this.renderer.centerOn(town.x, town.y);
  },
  nextIdle() {
    const idle = this.game.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.type === 'villager' && !e.order && !e.dead);
    if (!idle.length) { this.ui.toast('No idle villagers'); return; }
    const u = idle[this.idleIndex++ % idle.length];
    this.input.setSelection([u]);
    this.renderer.centerOn(u.x, u.y);
  },
  selectArmy() {
    const army = this.game.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.type !== 'villager' && !e.dead);
    if (!army.length) { this.ui.toast('You have no soldiers yet. Build a Barracks.'); return; }
    this.input.setSelection(army);
  },
  deleteSelected() {
    for (const e of this.input.selectedEnts()) if (e.owner === 0) this.game.kill(e);
    this.view.selected.clear();
    this.ui.dirty = true;
  },
  togglePause() {
    if (!this.game || this.game.over) return;
    this.paused = !this.paused;
    $('screen-menu').hidden = !this.paused;
  },
  handleEvents() {
    const g = this.game, R = this.renderer, a = this.audio;
    for (const ev of g.events) {
      const seen = ev.x === undefined || g.visibleAt(ev.x, ev.y);
      switch (ev.type) {
        case 'bleed': if (seen) R.bleed(ev.x, ev.y, ev.dead ? 14 : 5); break;
        case 'hit': if (seen) { if (!ev.flesh) R.addEffect({ type: 'spark', x: ev.x, y: ev.y, life: 0.25 }); a.play(ev.heavy ? 'heavy' : 'hit'); } break;
        case 'shoot': if (seen) a.play('shoot'); break;
        case 'death': if (seen) a.play('death'); break;
        case 'collapse':
          if (seen) { R.addEffect({ type: 'dust', x: ev.x, y: ev.y, life: 1.3, r: ev.size * 16, n: 6 + ev.size * 2 }); a.play('collapse'); }
          break;
        case 'built': if (ev.owner === 0) { a.play('built'); this.ui.dirty = true; } break;
        case 'trained': if (ev.owner === 0) a.play('trained'); break;
        case 'farmSpent': if (ev.owner === 0) this.ui.toast('A farm is spent and there is no wood to reseed it'); break;
        case 'attacked':
          if (ev.owner === 0 && g.time - this.lastAlarm > 10) {
            this.lastAlarm = g.time;
            this.ui.toast(ev.building ? 'Your buildings are under attack' : 'Your people are under attack', 'bad');
            R.ping(ev.x, ev.y, '#ff5a4d');
            a.play('alarm');
          }
          break;
      }
    }
    g.events.length = 0;
  },
  finish() {
    const g = this.game, won = g.over === 'victory', s = g.stats;
    $('end-title').textContent = won ? 'Kosala has fallen' : 'Magadha has fallen';
    $('end-text').textContent = won
      ? 'Every Kosalan stronghold is in ruins. Magadha now commands both banks of the river.'
      : 'Your last building has been destroyed. Kosala rules the plain, for now.';
    const m = Math.floor(g.time / 60), sec = String(Math.floor(g.time % 60)).padStart(2, '0');
    $('end-stats').innerHTML = `<div><b>${m}:${sec}</b><span>Time played</span></div><div><b>${s[0].killed}</b><span>Enemies defeated</span></div>` +
      `<div><b>${s[0].lost}</b><span>Units lost</span></div><div><b>${s[0].razed}</b><span>Buildings destroyed</span></div>`;
    $('screen-end').hidden = false;
    this.audio.play(won ? 'victory' : 'defeat');
    g.revealAll(); g.updateFog();
  },
  frame(now) {
    requestAnimationFrame((t) => this.frame(t));
    const dt = Math.min(0.1, (now - (this.lastT || now)) / 1000);
    this.lastT = now;
    const g = this.game;
    if (!g) return;
    if (!this.paused && !g.over) {
      this.acc += dt;
      let steps = 0;
      while (this.acc >= STEP && steps++ < 4) {
        g.tick(STEP);
        this.ai.update(STEP);
        this.acc -= STEP;
      }
      if (steps >= 4) this.acc = 0;
      this.handleEvents();
      if (g.over && !this.ended) { this.ended = true; this.finish(); }
    }
    this.input.update(dt);
    this.ui.update(dt);
    this.renderer.draw(g, this.view, this.paused ? 1 : this.acc / STEP, dt);
  },
};

app.renderer = new Renderer($('view'), $('minimap'), app.sprites);
app.ui = new UI(app);
app.input = new Input(app);
window.addEventListener('resize', () => app.renderer.resize());
new ResizeObserver(() => app.renderer.resize()).observe($('app'));
document.addEventListener('visibilitychange', () => { app.lastT = 0; });

// ---- menus
for (const b of document.querySelectorAll('[data-diff]')) {
  b.addEventListener('click', () => {
    app.difficulty = b.dataset.diff;
    for (const o of document.querySelectorAll('[data-diff]')) o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
  });
}
const begin = () => { app.audio.start(); app.ended = false; app.start(); app.renderer.resize(); };
$('btn-start').addEventListener('click', begin);
for (const k in LOOKS) $('look').add(new Option(LOOKS[k].name, k, false, k === LOOK.key));
$('look').addEventListener('change', (ev) => {
  setLook(ev.target.value);
  app.sprites.tinted.clear(); app.sprites.icons.clear(); app.sprites.makeTiles();
  if (app.renderer.chunks) app.renderer.chunks.clear();
  app.renderer.resize();
});
$('btn-again').addEventListener('click', begin);
$('btn-restart').addEventListener('click', begin);
$('btn-resume').addEventListener('click', () => app.togglePause());
const mute = $('btn-mute');
const showMute = () => { mute.textContent = app.audio.muted ? 'Sound: off' : 'Sound: on'; };
mute.addEventListener('click', () => { app.audio.setMuted(!app.audio.muted); showMute(); });
showMute();

app.sprites.load((p) => { $('load-bar').style.width = Math.round(p * 100) + '%'; }).then(() => {
  $('loading').hidden = true;
  $('btn-start').disabled = false;
  $('btn-start').textContent = 'Begin';
  requestAnimationFrame((t) => app.frame(t));
}).catch((err) => {
  $('loading').textContent = 'The artwork could not be loaded (' + err.message + '). Reload the page to try again.';
});

window.app = app; // handy for debugging from the console
