// Entry point: loads art, starts a match, runs the game loop and the menus.
import { Game } from './game.js';
import { LOOK, LOOKS, setLook } from './looks.js';
import { AI } from './ai.js';
import { AGES, PLAYERS, LANDS, wear } from './data.js';
import { Sprites } from './sprites.js';
import { Renderer, toScreen } from './render.js';
import { Input } from './input.js';
import { UI } from './ui.js';
import { Audio } from './audio.js';
import { Music } from './music.js';
import { Cries } from './cries.js';
import { Life } from './life.js';
import { titleScene } from './title.js';
import { MISSIONS, summon, find } from './campaigns.js';
import { chooser, comeBack, afterBattle } from './chapters.js';
import { freeze, thaw, store, forget, newest, outdated } from './save.js';

const $ = (id) => document.getElementById(id);
const STEP = 1 / 30;

const app = {
  game: null, ai: null, paused: true, difficulty: 'standard', play: null, startAge: 1, size: 100, cloth: 0,
  view: { selected: new Set(), hover: null, markers: [], placing: null, box: null, boxMode: false, amove: false, gather: false },
  sprites: new Sprites(),
  audio: new Audio(),
  idleIndex: 0,

  start(saved) {
    const seed = +new URLSearchParams(location.search).get('seed') || Math.floor(Math.random() * 1e6) + 1;
    if (saved) {
      const back = thaw(saved.text);
      this.game = back.game; this.ai = back.ai; this.dress(...back.cloth);
      this.difficulty = this.game.difficulty; this.play = this.game.mission ? this.game.mission.id : null;
    } else {
      this.dress(this.cloth);
      this.game = new Game({ seed, size: this.size, difficulty: this.difficulty, mission: this.play, age: this.play ? 1 : this.startAge, herds: this.life.herds });
      this.ai = this.play ? null : new AI(this.game, 1); // the enemy of a battle follows the battle's own plan
    }
    const mission = this.game.mission;
    this.savedAt = performance.now();
    $('tasks').hidden = !mission;
    this.view.selected.clear();
    this.view.placing = null; this.view.box = null; this.view.markers.length = 0;
    this.groups = {};
    this.paused = false;
    this.acc = 0;
    for (const id of ['screen-start', 'screen-end', 'screen-next', 'screen-menu']) $(id).hidden = true;
    $('hud').hidden = false;
    this.renderer.resize(); this.renderer.fit(this.game);
    this.lastAlarm = -99; this.music.begin();
    const R = this.renderer;
    R.cam.zoom = R.homeZoom(); R.zoomTo = null;
    R.bits.hear = (name, x, y) => this.audio.play(name, x, y);
    this.audio.ear = (x, y) => { const [sx, sy] = toScreen(x, y), z = R.cam.zoom; return [(sx - R.cam.x) * z * 2 / R.vw, (sy - R.cam.y) * z * 2 / R.vh, Math.min(1, 0.45 + 0.55 * z)]; };
    R.bits.clear(); this.cries.begin(); this.life.begin(this.game);
    this.renderer.padBottom = $('panel').offsetHeight || 0; this.renderer.padTop = $('top').offsetHeight || 0;
    const king = mission && this.game.ents.find((e) => e.owner === 0 && e.def.hero);
    if (king) R.centerOn(king.x + 2, king.y + 2); else this.goHome();
    this.ui.dirty = true;

    this.ui.toast(saved ? 'Welcome back. The game goes on where you left it.' : mission ? mission.hint : 'Gather food and wood, build houses, then raise an army. Kosala lies across the river.');
  },
  // The two sides put on their colours; pictures dyed in other ones are thrown away.
  dress(mine, foe) {
    const was = PLAYERS.map((p) => p.color).join();
    wear(mine, foe);
    if (was === PLAYERS.map((p) => p.color).join()) return;
    this.sprites.tinted.clear(); this.sprites.frames.clear(); this.sprites.icons.clear(); this.renderer.bits.made.clear();
  },
  // Kept by itself every minute and whenever the page is left; a finished match is not kept.
  autosave() {
    if (!this.game || this.game.over) return;
    this.savedAt = performance.now();
    store('auto', freeze(this.game, this.ai));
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
    for (const e of this.input.selectedEnts()) if (e.owner === 0 && !e.def.hero && !(e.def.sacred && e.built)) this.game.kill(e);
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
      if (seen && (ev.type === 'hit' || ev.type === 'shoot' || ev.type === 'death')) this.music.blow(ev.type === 'death' ? 2.5 : 1);
      if (ev.x !== undefined && (ev.type === 'hit' || ev.type === 'shoot' || ev.type === 'collapse')) this.life.noise(ev.x, ev.y, ev.type === 'collapse' ? 4 : 1);
      if (seen && (ev.type === 'hit' || ev.type === 'shoot')) this.cries.blow(g, ev.type === 'hit' ? ev.from : ev.by);
      switch (ev.type) {
        case 'bleed': if (seen) { const n = R.bits.bleed(ev); if (n) a.play(n, ev.x, ev.y); } break;
        case 'hit':
          if (seen && !ev.flesh) a.play(R.bits.strike(g, ev), ev.x, ev.y);
          if (seen && ev.heavy) R.bits.stamp((ev.x + ev.sx * 2) / 3, (ev.y + ev.sy * 2) / 3);
          break;
        case 'shoot': if (seen) a.play(ev.sound || 'shoot', ev.x, ev.y); break;
        case 'hunt': if (seen) a.play('shoot', ev.x, ev.y); break;
        case 'found': case 'fell': if (seen) this.life.voice(ev); break;
        case 'death': if (ev.drawn) this.life.unhitch(ev.x, ev.y, ev.dir); if (seen) a.play(ev.cls === 'elephant' ? 'elephantfall' : ev.cls === 'cav' || ev.cls === 'chariot' ? 'horsefall' : ev.cls === 'gun' ? 'gunfall' : 'death', ev.x, ev.y); break;
        case 'collapse':
          if (seen) { R.addEffect({ type: 'dust', x: ev.x, y: ev.y, life: 2.6, r: ev.size * 24 }); a.play('collapse', ev.x, ev.y); }
          break;
        case 'built': if (ev.owner === 0) { a.play('built', ev.x, ev.y); this.ui.dirty = true; } break;
        case 'trained': if (ev.owner === 0) a.play('trained'); break;
        case 'say': this.ui.toast(ev.text, ev.bad ? 'bad' : '', 9000); if (ev.bad) a.play('alarm'); break;
        case 'unhitch': this.life.unhitch(ev.x, ev.y, ev.dir); break; // oxen are never harmed: they run off
        case 'land': R.ping(ev.x, ev.y, '#ff5a4d'); break;
        case 'age': {
          const who = (g.mission ? g.mission.names : PLAYERS.map((p) => p.name))[ev.owner];
          this.ui.toast(ev.owner === 0 ? `A new age begins: ${AGES[ev.age].name}. ${AGES[ev.age].news}` : `${who} has entered the age of the ${AGES[ev.age].name}.`, ev.owner === 0 ? '' : 'bad', 7000);
          if (ev.owner === 0) { a.play('victory'); for (const e of g.ents) if (e.kind === 'building' && e.owner === 0 && !e.def.walkable) R.addEffect({ type: 'dust', x: e.x, y: e.y, life: 1.6, r: e.size * 20 }); }
          break;
        }
        case 'farmSpent': if (ev.owner === 0) this.ui.toast('A farm is spent and there is no wood to reseed it'); break;
        case 'attacked':
          if (ev.owner === 0 && g.time - this.lastAlarm > 10) {
            this.lastAlarm = this.music.alarm = g.time;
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
    if (g.wonderWon) {
      $('end-title').textContent = won ? 'Your wonder stands' : 'The wonder of Kosala stands';
      $('end-text').textContent = won ? 'Eight minutes, and nobody could take the ground around it. Kosala lays down its arms before a work that will outlast you both.' : 'Its count ran out before you could take the ground around it. The plain belongs to Kosala.';
    }
    const told = g.mission && g.mission.ending(g);
    if (told) { $('end-title').textContent = told[0]; $('end-text').textContent = told[1]; $('end-history').innerHTML = g.mission.truth; }
    $('end-history').hidden = !told;
    forget('auto'); afterBattle(this, won, begin);
    $('screen-end').classList.toggle('lost', !won);
    $('screen-end').hidden = false;
    if (this.music.silent) this.audio.play(won ? 'victory' : 'defeat'); else this.music.play(won ? 'victory' : 'defeat');
    g.revealAll(); g.updateFog();
  },
  frame(now) {
    requestAnimationFrame((t) => this.frame(t));
    const dt = Math.min(0.1, (now - (this.lastT || now)) / 1000);
    this.lastT = now;
    const g = this.game;
    this.music.update(dt, g, this.paused);
    if (!g) return;
    if (!this.paused && !g.over) {
      this.acc += dt;
      let steps = 0;
      while (this.acc >= STEP && steps++ < 4) {
        g.tick(STEP);
        if (this.ai) this.ai.update(STEP);
        this.acc -= STEP;
      }
      if (steps >= 4) this.acc = 0;
      this.handleEvents();
      this.life.update(dt, g);
      if (now - this.savedAt > 60000) this.autosave();
      if (g.over && !this.ended) { this.ended = true; this.finish(); }
    }
    this.input.update(dt);
    this.ui.update(dt);
    this.renderer.draw(g, this.view, this.paused ? 1 : this.acc / STEP, dt);
  },
};

app.music = new Music(app.audio); app.cries = new Cries(app.audio);
// Browsers allow sound only after a click, a key or a finger lifted again (a finger set down is not enough), so every one of them is tried until the sound runs.
const WAKE = ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown'], wake = () => {
  app.audio.start(); if (!app.game && !app.music.want) app.music.play('title');
  const c = app.audio.ctx; if (!c || c.state === 'running') for (const ev of WAKE) window.removeEventListener(ev, wake, true);
};
for (const ev of WAKE) window.addEventListener(ev, wake, true);
setTimeout(wake, 0); // back at the menu after a match the browser lets it play at once; if not, it waits for the first touch
app.renderer = new Renderer($('view'), $('minimap'), app.sprites);
app.life = app.renderer.life = new Life(app.renderer, app.audio);
app.ui = new UI(app);
app.input = new Input(app);
window.addEventListener('resize', () => app.renderer.resize());
new ResizeObserver(() => app.renderer.resize()).observe($('app'));
document.addEventListener('visibilitychange', () => { app.lastT = 0; if (document.hidden) app.autosave(); const c = app.audio.ctx; if (c) document.hidden ? c.suspend() : c.resume(); });
window.addEventListener('pagehide', () => app.autosave());

// ---- menus
for (const b of document.querySelectorAll('[data-diff]')) {
  b.addEventListener('click', () => {
    app.difficulty = b.dataset.diff;
    for (const o of document.querySelectorAll('[data-diff]')) o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
  });
}
// open match: how wide the land is; colour: worn in battles too. Both are remembered for the next visit.
const choice = (name, all, set) => {
  const buttons = [...document.querySelectorAll(`[data-${name}]`)], press = (v) => { set(v); for (const o of buttons) o.setAttribute('aria-pressed', +o.dataset[name] === v ? 'true' : 'false'); };
  let v = NaN; try { v = parseInt(localStorage.getItem('age-of-india-' + name), 10); } catch (e) { /* storage unavailable */ }
  if (all.includes(v)) press(v);
  for (const b of buttons) b.addEventListener('click', () => { press(+b.dataset[name]); try { localStorage.setItem('age-of-india-' + name, b.dataset[name]); } catch (e) { /* storage unavailable */ } });
};
choice('size', LANDS, (v) => { app.size = v; });
choice('colour', [0, 1, 2, 3, 4, 5, 6, 7], (v) => { app.cloth = v; if (!app.game) app.dress(v); });
for (const b of document.querySelectorAll('[data-age]')) { // open match: the age both kingdoms start in
  b.addEventListener('click', () => {
    app.startAge = +b.dataset.age;
    for (const o of document.querySelectorAll('[data-age]')) o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
  });
}
const begin = (saved) => {
  if (!app.sprites.whole && (app.play || app.startAge > 1 || (saved && saved.text))) { // the soldiers it needs are still on their way
    $('btn-start').textContent = 'Calling the army\u2026';
    app.sprites.rest.then(() => { $('btn-start').textContent = 'Begin'; begin(saved); });
    return;
  }
  const battle = saved && saved.text ? saved.mission : app.play;
  if (battle && !MISSIONS[battle]) { // its campaign is fetched first
    $('btn-start').textContent = 'Calling the army\u2026';
    summon(battle).then(() => { $('btn-start').textContent = 'Begin'; begin(saved); }, () => { $('btn-start').textContent = 'Not found. Try again'; });
    return;
  }
  app.audio.start(); app.ended = false;
  try { app.start(saved && saved.text ? saved : null); } catch (e) { if (!saved || !saved.text) throw e; forget(saved.slot); app.start(null); app.ui.toast('Sorry, your saved game does not fit this version of the game any more, so a new match has begun.', 'bad', 7000); }
  app.renderer.resize();
};
const kept = newest(), clockText = (t) => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
if (kept) {
  $('btn-continue').textContent = `Continue: ${kept.mission ? find(kept.mission)?.chapter.title || 'a battle' : 'Magadha and Kosala'}, ${clockText(kept.time)} played`;
  $('btn-continue').addEventListener('click', () => begin(kept));
} else if (outdated()) { // no crash and no silence: say why there is nothing to go on with
  $('btn-continue').textContent = 'Your last game is from an older version'; $('btn-continue').disabled = true;
  $('btn-continue').title = 'The game has changed since you saved it, so that match can no longer be opened. Please begin a new one.';
}
$('btn-save').addEventListener('click', () => {
  const ok = store('mine', freeze(app.game, app.ai));
  $('btn-save').textContent = ok ? 'Saved' : 'This browser does not let games be saved';
  setTimeout(() => { $('btn-save').textContent = 'Save game'; }, 2500);
});
for (const id of ['btn-title', 'btn-leave', 'btn-home2']) $(id).addEventListener('click', () => { app.autosave(); comeBack(app.play); location.reload(); });
$('btn-start').addEventListener('click', () => begin());
for (const k in LOOKS) $('look').add(new Option(LOOKS[k].name, k, false, k === LOOK.key));
$('look').addEventListener('change', (ev) => {
  setLook(ev.target.value);
  app.sprites.tinted.clear(); app.sprites.frames.clear(); app.sprites.icons.clear(); app.renderer.bits.made.clear();
  app.renderer.chunkMap = null;
  app.renderer.resize();
});
$('btn-again').addEventListener('click', () => begin());
$('btn-restart').addEventListener('click', () => begin());
$('btn-resume').addEventListener('click', () => app.togglePause());
const mute = $('btn-mute');
const showMute = () => { mute.textContent = app.audio.muted ? 'Sound: off' : 'Sound: on'; };
mute.addEventListener('click', () => { app.audio.setMuted(!app.audio.muted); app.music.refresh(); showMute(); });
showMute();
const tune = $('btn-music'), showTune = () => { tune.textContent = app.music.muted ? 'Music: off' : 'Music: on'; };
tune.addEventListener('click', () => { app.music.setMuted(!app.music.muted); showTune(); });
showTune();

chooser(app);
app.sprites.load((p) => { $('load-bar').style.width = Math.round(p * 100) + '%'; }).then(() => {
  $('loading').hidden = true;
  $('btn-start').disabled = false;
  $('btn-start').textContent = 'Begin';
  $('btn-continue').hidden = !kept && !$('btn-continue').textContent;
  requestAnimationFrame((t) => app.frame(t));
  titleScene(app);
}).catch((err) => {
  $('loading').textContent = 'The artwork could not be loaded (' + err.message + '). Reload the page to try again.';
});

window.app = app; // handy for debugging from the console
