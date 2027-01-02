// Entry point: loads art, starts a match, runs the game loop and the menus.
import { accessPage, struck } from './access.js'; // first: it answers for the wish for less movement
import { hoard, SIGNS, later, owe, flow } from './fresh.js';
import { kindOf } from './sprites.js';
import { volumePanel } from './volume.js';
import { Game } from './game.js';
import { LOOK, LOOKS, setLook } from './looks.js';
import { rivalsOf } from './ai.js';
import { REGIONS, LINES, regionOf, riverFrom } from './regions.js';
import { AGES, BUILDINGS, PLAYERS, LANDS, wear, proper } from './data.js';
import { IMPROVEMENTS } from './improve.js';
import { STUDIES } from './vidya.js';
import { LEVEL_NAME, LEVEL_SAYS } from './levels.js';
import { hacking } from './kingdoms.js';
import { roar } from './fortworks.js';
import { Sprites } from './sprites.js';
import { Renderer, toScreen } from './render.js';
import { Input, MOST } from './input.js';
import { UI, savesPanel, titleOf, roomText } from './ui.js';
import { Audio } from './audio.js';
import { NEW } from './weight.js';
import { Music } from './music.js';
import { Cries } from './cries.js';
import { Life } from './life.js';
import { Folk } from './folk.js';
import { Around } from './around.js';
import { Weather } from './weather.js';
import { nextTime } from './nexttime.js';
import { tapped } from './keys.js';
import { statistics, leaf, endpage } from './endpage.js';
import { Story } from './story.js';
import { SingleView } from './singleview.js';
import { RIVALS } from './rivals.js';
import { titleScene, stands } from './title.js';
import { Intro } from './intro.js';
import { MISSIONS, summon, find } from './campaigns.js';
import { chooser, comeBack, afterBattle, letGo, goneText, plateWord } from './chapters.js';
import { Tidings } from './tidings.js';
import { rankOf } from './missions/kit.js';
import { pausePanel, front } from './pause.js';
import { desktop, full as program } from './desktop.js';
import { freeze, thaw, Older, warm, storeAuto, forgetMatch, aside, newest, outdated, look, fetchSlot, SLOTS, AUTOS } from './save.js';
import { howto } from './howto.js';
import { allPage } from './almanacview.js';
import { EYES, setEyes } from './eyes.js';
import { FirstSteps } from './firststeps.js'; import { ready as dawn, rouse, alive } from './alive.js';
import { giveUp, forget } from './giveup.js';

const $ = (id) => document.getElementById(id), ASKED = new URLSearchParams(location.search).get('land'); // ?land=ganges: an open match in this region (js/regions.js); ?land=old: on the invented plain of earlier versions
const STEP = 1 / 30;

const app = {
  game: null, ai: null, paused: true, difficulty: 'standard', play: null, again: null, startAge: 1, size: 188, cloth: 0, speed: 1,
  view: { selected: new Set(), hover: null, markers: [], placing: null, box: null, boxMode: false, amove: false, gather: false, mode: null, front: null, drawFront: false }, // mode: 'guard' or 'patrol' while the next click says whom or where; front: a front being drawn with the right button
  sprites: new Sprites(),
  audio: new Audio(),
  idleIndex: 0,

  // The land of the next open match is drawn beforehand, so that the sheet can tell of it.
  draw() {
    const asked = +new URLSearchParams(location.search).get('seed'); let seed = asked || Math.floor(Math.random() * 1e6) + 1, last = null;
    try { last = localStorage.getItem('age-of-india-land'); } catch (e) { /* storage unavailable */ }
    while (!asked && regionOf(seed) === last) seed++; // never the same land twice running
    this.lot = { seed, place: REGIONS[ASKED] ? ASKED : ASKED === 'old' ? null : regionOf(seed) };
  },
  // Single Player with one of the player's own maps chosen (js/ownmap.js).
  playOwn(id) { document.querySelector('[data-board="open"]')?.click(); this.single.own(id); },
  // The dice for what was left on Random in the panel of Single Player.
  deal() {
    let last = null; try { last = localStorage.getItem('age-of-india-land'); } catch (e) { /* storage unavailable */ }
    return { seed: this.lot.seed, ...this.single.deal(this.lot.seed, new URLSearchParams(location.search).get('seed') ? null : last) };
  },
  start(saved) {
    const { seed, place, rules, own, map } = saved || this.play ? this.lot : this.again ? { seed: this.lot.seed, place: null, ...this.again } : this.deal(); this.again = null; // again: "Start again" on an own map, the same map and kingdoms
    if (saved) {
      const back = thaw(saved.text);
      this.game = back.game; this.ai = back.ai; this.dress(...(EYES.on ? [back.cloth[0]] : back.cloth)); // in clear colours the others wear what stays apart from it
      this.difficulty = this.game.difficulty; this.play = this.game.mission ? this.game.mission.id : null;
      if (!this.play) { this.startAge = this.game.began; if (LANDS.includes(this.game.map.area)) this.size = this.game.map.area; } // what "Start again" begins anew
    } else {
      this.dress(this.cloth);
      this.game = new Game({ seed, size: this.size, difficulty: this.difficulty, mission: this.play, age: this.play ? 1 : this.startAge, herds: this.life.herds, place: this.play ? null : place, rules: this.play ? null : rules, ownMap: (!this.play && (map || (own && this.single.maps.ownMap(own)))) || undefined }); if (!this.play) { try { if (place) localStorage.setItem('age-of-india-land', place); } catch (e) { /* storage unavailable */ } this.draw(); } // the next match, another land
      this.ai = this.play ? null : rivalsOf(this.game); // the enemy of a battle follows the battle's own plan
    }
    const mission = this.game.mission; this.game.players.forEach((p, n) => { PLAYERS[n].name = mission ? (mission.names || [])[n] || PLAYERS[n].name : p.realm; });
    this.savedAt = performance.now() - 52000; this.fromSave = !!saved; // the first save after eight seconds: what has to go for it is told while somebody is there to read it
    $('tasks').hidden = !mission;
    this.view.selected.clear();
    this.view.placing = null; this.view.box = null; this.view.markers.length = 0;
    this.view.amove = this.view.gather = this.view.boxMode = false; this.view.mode = this.view.front = null; this.view.drawFront = false;
    this.paused = false;
    this.acc = 0;
    this.sprites.portraits(this.game); const wait = this.hold = this.sprites.prepare(this.game, (n, all) => this.far('The land is ready. The people are coming.', n, all)), open = () => { if (this.hold !== wait) return; this.hold = null; for (const id of ['screen-start', 'screen-end', 'screen-next', 'screen-menu']) $(id).hidden = true; };
    if (wait) wait.then(open); else open(); // the curtain stays down for the moment it takes to unpack the pictures of those who stand there
    $('hud').hidden = false;
    this.renderer.resize(); this.renderer.fit(this.game);
    this.lastAlarm = this.toldFull = this.toldSeen = this.struck = this.horn = -99; this.trouble = [-99, -99]; this.music.begin(this.game); dawn(this); this.audio.prepare(this.game.mission?.sounds); this.around.begin(); this.weather.begin(this.game);
    const R = this.renderer;
    const kept = !!this.keepZoom; R.cam.zoom = this.keepZoom || R.homeZoom(); R.zoomTo = this.keepZoom = null;
    R.bits.hear = (name, x, y) => this.audio.play(name, x, y);
    this.audio.ear = (x, y) => { const [sx, sy] = toScreen(x, y), z = R.cam.zoom; return [(sx - R.cam.x) * z * 2 / R.vw, (sy - R.cam.y) * z * 2 / R.vh, Math.min(1, 0.45 + 0.55 * z)]; };
    R.bits.clear(); this.cries.begin(); this.life.begin(this.game);
    this.fit();
    const king = mission && this.game.ents.find((e) => e.owner === 0 && e.def.hero);
    const V = this.game.task && this.game.task.village, builds = V && V.t0 === null; // a village waits to be built: the picture opens on it
    const eye = saved && this.game.eye; if (eye) { [R.cam.x, R.cam.y] = eye; R.cam.zoom = Math.max(R.zoomMin(), eye[2]); R.clampCam(); } // as it was left; a window of another size may need to be nearer
    else if (king && !builds) R.centerOn(king.x + 2, king.y + 2); else this.goHome();
    if (mission && !saved && !builds) R.opening(this.game, king, !kept);
    R.clampCam(); this.muster = builds && !saved && !mission.lesson && !kept && alive() ? R.armyAway(this.game) : null; // the army first, for two seconds: see frame()
    this.ui.dirty = true;

    const land = !saved && !mission && LINES[(this.game.map.land.key || '').replace('~', '')], now = this.game;
    const begin = () => { if (this.game === now) this.ui.toast(saved ? 'Welcome back. The game goes on where you left it.' : mission ? mission.hint : this.tidings.first(now, matchMedia('(pointer: coarse)').matches), '', 12000); };
    this.greet = () => { // called when the land has been painted for the first time: before that nobody could read it
      if (land) this.ui.toast(land, '', 7000);
      if (land && innerHeight < 520) setTimeout(begin, 4500); else begin(); // a low screen has room for one message only
      const word = letGo(); if (word) this.ui.toast(word, '', 12000);
    };
  },
  // The quiet line under the lamp: what is being done, and how far it is.
  far(text, n, all) { $('wait-text').textContent = text; $('wait-count').textContent = all ? `${n} of ${all}` : ''; },
  // Parchment and a lamp over everything, from the press on Begin until the land has been painted.
  cover(on) {
    const at = $('screen-wait'); clearTimeout(this.lift); this.sprites.busy = on; if (on) this.far('The land is being laid out.');
    if (on) { at.hidden = false; at.classList.remove('gone'); document.activeElement?.blur(); } else if (!at.hidden) { at.classList.add('gone'); this.lift = setTimeout(() => { at.hidden = true; }, 520); }
  },
  // The lamp stands until the frames, faces and signs of both bars are there as well: whoever pressed Skip at once saw a battle with bare boxes for a moment. Four seconds at the most.
  settle() {
    const urls = new Set(), frame = () => new Promise((ok) => setTimeout(ok, 60)), show = (i) => i.decode().catch(() => {});
    for (const sheet of document.styleSheets) { let rules = []; try { rules = sheet.cssRules; } catch (e) { continue; /* a sheet from elsewhere */ }
      for (const r of rules) if (r.selectorText && /^body/.test(r.selectorText) && r.selectorText.split(',').some((q) => { try { return document.body.matches(q); } catch (e) { return false; } })) for (const m of r.cssText.matchAll(/--[\w-]+:\s*url\("?([^")]+)"?\)/g)) urls.add(new URL(m[1], sheet.href || location.href).href); }
    const all = Promise.all([...urls].map((u) => { const i = new Image(); i.src = u; (this.frames ||= new Map()).set(u, i); return show(i); }))
      .then(frame).then(() => Promise.all([...document.querySelectorAll('#panel img, #top img')].filter((i) => i.getAttribute('src')).map(show))).then(frame);
    return Promise.race([all, new Promise((ok) => setTimeout(ok, 4000))]);
  },
  // The two sides put on their colours; pictures dyed in other ones are thrown away.
  dress(...cloths) {
    const was = PLAYERS.map((p) => p.color).join();
    wear(...cloths);
    if (was === PLAYERS.map((p) => p.color).join()) return;
    this.sprites.tinted.clear(); this.sprites.frames.clear(); this.sprites.icons.clear(); this.renderer.bits.made.clear();
  },
  // The view belongs to a saved game: the middle of the window and how near (while places are being shown: where that ends).
  noteView() { const { cam, way } = this.renderer, at = way ? way.stops.at(-1) : cam; this.game.eye = [at.x, at.y, cam.zoom]; },
  // Kept by itself every minute and whenever the page is left; a finished match is not kept.
  // Gives null, or why it could not be kept: 'full' or 'closed'. leaving: nobody will read a message of this page any more, so it waits for the next one.
  autosave(leaving, text) {
    if (!this.game || this.game.over) return null;
    this.savedAt = performance.now();
    this.noteView(); const { why, gone } = storeAuto(this.game, this.ai, text); this.written = null;
    if (why && this.unkept !== this.game) { this.unkept = this.game; this.ui.toast(why === 'full' ? 'No room is left on this device to save the game. Open the menu and delete a saved game.' : 'This browser does not let games be saved. This game is lost when the page is closed.', 'bad', 12000); }
    const said = goneText(gone.filter((s) => s.because !== 'again' || this.fromSave), titleOf); if (said) { if (leaving) letGo(said); else this.ui.toast(said, '', 12000); } // who began again was told so on the button
    return why;
  },
  goHome(choose) {
    const g = this.game;
    const town = g.active.find((e) => e.owner === 0 && (e.type === 'town' || e.type === 'camp') && !e.dead && !e.fled) || this.middle(g) || g.ents.find((e) => e.owner === 0 && !e.dead);
    const c = this.renderer.pick(this.renderer.vw / 2, this.renderer.vh * 0.45), here = town && Math.hypot(c[0] - town.x, c[1] - town.y) < 13; // the hall is in view already: whoever presses Home now wants the hall itself
    if (town) this.renderer.centerOn(town.x, town.y);
    const men = choose && !here && [...this.view.selected].some((id) => { const e = g.byId.get(id); return e && e.type === 'villager' && e.owner === 0; }), now = performance.now(), again = now - (this.homeT ?? -1e9) < 1500; if (choose) this.homeT = now; // villagers who are chosen stay chosen, to be sent to work there; a second press at once chooses the hall
    if (town && choose && (!men || again) && (town.type === 'town' || town.type === 'camp') && !this.view.placing) this.input.setSelection([town]);
  },
  middle(g) { // no hall any more: the house in the middle of the own village, not any house of the country far away (in Bayana the first one stands before the fort)
    const own = g.active.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead && !e.fled && !e.def.wall), n = (b) => own.reduce((s, e) => s + (Math.hypot(e.x - b.x, e.y - b.y) < 14 ? (e.def.trains ? 6 : e.type === 'house' ? 1 : 2) : 0), 0);
    let best = null, most = 0; for (const b of own) { const k = n(b); if (k > most) { most = k; best = b; } } return best;
  },
  goTo(men) { // the view goes to them: there where most of them stand together
    let best = null, most = 0; const step = Math.max(1, Math.floor(men.length / 60)); for (let k = 0; k < men.length; k += step) { const n = men.filter((e) => Math.hypot(e.x - men[k].x, e.y - men[k].y) < 9).length; if (n > most) { most = n; best = men[k]; } }
    if (best) this.renderer.centerOn(best.x, best.y);
  },
  nextIdle(all) { // all: everybody without work. A second press directly after the first (js/ui.js forgets the first when anything else is pressed): all who wait near the first one
    const idle = this.game.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.type === 'villager' && !e.order && !e.dead && !e.housed);
    if (!idle.length) { this.ui.toast('No idle villagers'); return; }
    const now = performance.now(), first = !all && this.idleAt && now - this.idleAt.t < 3000 && idle.find((e) => e.id === this.idleAt.id), off = (e) => Math.hypot(e.x - first.x, e.y - first.y); this.idleAt = null;
    const some = first ? idle.filter((e) => off(e) < 16).sort((a, b) => off(a) - off(b)).slice(0, MOST) : idle.slice(0, MOST);
    if ((all || first) && some.length > 1) { this.input.setSelection(some); this.ui.toast(some.length < idle.length ? `${some.length} idle villagers are chosen. ${idle.length - some.length} more wait${idle.length - some.length > 1 ? '' : 's'} elsewhere.` : `All ${idle.length} idle villagers are chosen`); return; }
    const u = idle[this.idleIndex++ % idle.length], R = this.renderer, [x, y] = R.project(u.x, u.y); this.idleAt = { t: now, id: u.id };
    this.input.setSelection([u]);
    if (x < 40 || x > R.vw - 40 || y < (R.padTop || 0) + 50 || y > R.vh - (R.padBottom || 0) - 20) R.centerOn(u.x, u.y); // who is in the picture already does not make it jump
  },
  selectArmy() {
    const army = this.game.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.type !== 'villager' && !e.def.fishes && !e.def.caravan && e.type !== 'supplycart' && !(e.def.unarmed && e.fled) && !e.keeps && !e.dead && !e.housed); // keeps: a watch that a battle has set, and that stays where it is unless it is chosen by itself
    const chief = this.game.ents.find((e) => !e.dead && this.game.ruler(e));
    if (!army.length) { if (chief) { this.input.setSelection([chief]); return; } this.ui.toast('You have no soldiers yet. Build a Barracks.'); return; }
    // More than can go at once: each press takes the next, the nearest first, until all had their turn. Only directly after each other, or while those of the last press are still the chosen ones: after ten seconds, or when anything else was pressed (js/ui.js), it begins again with the nearest.
    const now = performance.now(), r = this.round; let rest = army.length > MOST && r && r.game === this.game && (now - r.t < 10000 || (r.part.length && this.input.selectedEnts().every((e) => r.part.includes(e.id)) && this.input.selectedEnts().length)) ? army.filter((e) => !r.had.has(e.id)) : army;
    const had = rest.length && rest.length < army.length ? r.had : new Set(); if (!rest.length) rest = army;
    const part = this.input.few(rest, false, true); for (const e of part) had.add(e.id); this.round = { game: this.game, t: now, had, part: part.map((e) => e.id) };
    if (part.length < army.length) this.input.tellMost(part.length, army.length, ' Press Army again for the others.', 7000);
    this.input.setSelection(part);
  },
  // Asked twice, so that a slip of the finger costs nobody his life. Whoever is given up falls where he stands. For somebody with a name a page asks first, and says what may be lost with him.
  deleteSelected() {
    const own = this.input.selectedEnts().filter((e) => e.owner === 0 && !(e.def.sacred && e.built)), lords = own.filter((e) => e.kind === 'unit' && e.def.hero), all = own.filter((e) => !lords.includes(e)), key = all.map((e) => e.id).join(), now = performance.now(), n = all.length;
    if (lords.length && !n) { giveUp(this, lords); return; }
    if (!n) return;
    if (!this.sure || this.sure.key !== key || now - this.sure.t > 9000) {
      this.sure = { key, t: now }; for (const e of all) if (e.kind === 'building') this.sprites.fall(e);
      this.ui.toast(all[0].kind === 'unit' ? `Give up the ${n > 1 ? `lives of these ${n}` : 'life of this one'}? Press again.` : all.every((e) => !e.built) ? this.ui.givesBack(all) : 'Tear it down? Press again.', 'bad', 9000, null, true);
      return;
    }
    if (now - this.sure.t < 300) return; // a double click is one press
    this.sure = null;
    for (const e of all) {
      if (e.kind === 'building' && !e.built) { this.game.cmdGiveUp(e); continue; } // what is not built yet comes back
      if (e.kind === 'building') e.sent = true; else e.given = 1; this.game.kill(e);
    }
    this.ui.untoast?.('Press again.');
    this.view.selected.clear();
    this.ui.dirty = true;
  },
  // The pages of the menu, also in the middle of a match.
  showSound(on) { front(this, !on); $('menu-sound').hidden = !on; },
  showSaves(on, text) { front(this, !on); this.saves.show(on, text); if (!this.game) $('screen-menu').hidden = !on; }, // also over the first screen
  showAll(on, realm) { front(this, !on); if (!this.game) $('screen-menu').hidden = !on; this.allOn(on, realm); }, // all buildings, soldiers and studies, js/almanacview.js; also over the first screen
  showKeys(on) {
    $('menu-keys').hidden = !on; front(this, !on); if (on) this.how.show('first'); // How to Play, js/howto.js
  },
  // How large the stone round the land is drawn. It is made for a window of 1536 by 864 and grows with a larger one as one piece (CSS zoom on #hud and on the sheets of the
  // menus, css/game.css --ui), so that buttons and letters keep their size in the hand on a great screen; "Text: large" in the menu adds a fifth. Phones keep their own layout.
  fit() {
    const w = innerWidth, h = innerHeight, phone = w <= 560 || h <= 520, k = phone ? 1 : Math.min(Math.max(1, Math.min(2, w / 1536, h / 864)) * (this.large ? 1.2 : 1), Math.max(1, w / 1100));
    this.scale = Math.round(k * 20) / 20; document.documentElement.style.setProperty('--ui', this.scale); document.documentElement.classList.toggle('tight', !phone && h / this.scale < 660);
    const high = (id) => $(id).getBoundingClientRect().height || 0; this.renderer.padBottom = high('panel'); this.renderer.padTop = high('top'); this.renderer.grown = this.scale; // in pixels of the screen, as the renderer counts
    if (this.ui) this.ui.dirty = true;
  },
  togglePause(short) { // short: the small panel that Enter opens (js/pause.js)
    if (!this.game || this.game.over || this.hold) return; // hold: the curtain is still down; when it rises it takes the menu away
    this.paused = !this.paused; if (this.paused) this.short = !!short;
    $('screen-menu').hidden = !this.paused; this.showAccess?.(false); this.showSound(false); this.showKeys(false); this.showAll(false); this.showSaves(false); this.showQuit?.(false); forget(); this.stay();
  },
  // Save and leave: the page is loaded anew only when the game lies safe. If it cannot be kept, the menu says why, and only a second press leaves it behind.
  leave() {
    const why = this.autosave(true); if (why && !this.sureLeave) { this.stay(why); return; }
    comeBack(this.play); location.reload();
  },
  stay(why) { // the line under the word Paused, and the name of the last button
    this.sureLeave = !!why; for (const p of document.querySelectorAll('.menu-note')) { p.classList.toggle('bad', !!why); p.textContent = !why ? 'The game saves by itself every minute, and when you leave.' : why === 'full' ? 'This game could not be saved: no room is left on this device. Delete a saved game under “Save or open”, or leave without saving.' : 'This game could not be saved: this browser does not let games be saved. If you leave now, it is lost.'; }
    for (const b of document.querySelectorAll('.menu-leave')) b.textContent = why ? 'Leave without saving' : 'Save and leave';
  },
  // The first sheep or deer in sight while food is short: once in an open match, unless a villager is at one already.
  graze(g) {
    if (this.grazed === g || g.mission || g.time < 8) return;
    if (g.time > 60 && this.sighted !== g) { this.grazed = g; return; } // a saved match that is well under way
    this.sighted = g; if (g.players[0].res.food >= 200 || g.time < (this.lookAt || 0) && g.time > this.lookAt - 1) return;
    this.lookAt = g.time + 1; // once a second is enough
    const s = g.map.starts[0]; let best = null, bd = 1e9;
    for (const e of g.ents) if (g.herds.fair(e) && !e.body && e.of !== 1) { // fair: what a villager may take, by the rules of js/herds.js
      if (g.ents.some((u) => u.owner === 0 && !u.dead && u.order && u.order.id === e.id)) { this.grazed = g; return; }
      const d = Math.hypot(e.x - s.x, e.y - s.y); if (d < bd && g.visibleAt(e.x, e.y)) { bd = d; best = e; }
    }
    if (!best) return;
    this.grazed = g; const sheep = best.def.family === 'sheep';
    this.ui.toast(sheep ? 'Sheep: send a villager to bring food' : 'Deer: send a villager to hunt for food', '', 9000, [best.x, best.y]); this.renderer.ping(best.x, best.y, '#f3c95b');
  },
  // A push for the player who stays at home: once in an open match, after a minute and a half, unless somebody of his has been further out by then.
  nudge(g) {
    if (this.nudged === g || g.mission) return;
    if (this.watched !== g) { this.watched = g; if (g.time > 60) { this.nudged = g; return; } } // a saved match that is well under way
    const s = g.map.starts[0]; if (g.ents.some((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && Math.hypot(e.x - s.x, e.y - s.y) > 20)) { this.nudged = g; return; }
    if (g.time < 90) return;
    this.nudged = g; const way = riverFrom(g.map, s, g.players[0].explored);
    const ex = g.players[0].explored, N = g.map.size, gold = g.ents.some((e) => e.kind === 'node' && e.res === 'iron' && ex[Math.floor(e.y) * N + Math.floor(e.x)]); // the gold rocks stand a little further out than the hall sees
    this.ui.toast((way ? `Send somebody to look around: the river ${way.name} runs to the ${way.side} of here` : 'Send somebody to look around. Most of this land is still unknown') + (gold ? '' : '. Gold rocks are near your town, but nobody has seen them yet'), '', gold ? 9000 : 12000);
  },
  // Swords are slow on stone. Said once in a match, after ten seconds of it.
  advise(g, dt) {
    if (g.mission || g.stats[0].advised || (this.look = (this.look || 0) + dt) < 1) return;
    this.hacked = hacking(g) ? (this.hacked || 0) + this.look : 0; this.look = 0;
    if (this.hacked >= 10) { g.stats[0].advised = true; this.hacked = 0; const age = g.players[0].age; this.ui.toast(age < BUILDINGS.siegeyard.age ? `Swords are slow against walls. From the ${AGES[2].name} on a ${BUILDINGS.siegeyard.name} builds machines that break them.` : `${age < BUILDINGS.elephantpen.age ? 'Siege machines break walls. Build' : `Elephants and siege machines break walls. Build an ${BUILDINGS.elephantpen.name} or`} a ${BUILDINGS.siegeyard.name}.`, '', 9000); }
  },
  // One event that goes wrong is noted once in the console; all others and the rest of the picture go on, and it is never tried again.
  handleEvents() {
    const list = this.game.events.splice(0); this.tidings?.hear(this.game, list); for (const [n, ev] of list.entries()) try { this.handleEvent(ev, list, n); } catch (e) { const why = ev.type + ': ' + (e && e.message); if (!(this.faults ||= new Set()).has(why)) { this.faults.add(why); console.error('event ' + why, e); } }
  },
  handleEvent(ev, list = [ev], n = 0) { // list: all that happened in this moment, n: its place among them
    const g = this.game, R = this.renderer, a = this.audio;
    {
      const seen = ev.x === undefined || g.visibleAt(ev.x, ev.y);
      if (seen && (ev.type === 'hit' || ev.type === 'shoot' || ev.type === 'death')) this.music.blow(ev.type === 'death' ? 2.5 : 1);
      if (ev.x !== undefined && (ev.type === 'hit' || ev.type === 'shoot' || ev.type === 'collapse')) this.life.noise(ev.x, ev.y, ev.type === 'collapse' ? 4 : 1);
      if (seen && (ev.type === 'hit' || ev.type === 'shoot')) this.cries.blow(g, ev.type === 'hit' ? ev.from : ev.by);
      switch (ev.type) {
        case 'bleed': if (seen) { const n = R.bits.bleed(ev); if (n) a.play(n, ev.x, ev.y); } break;
        case 'timber': if (seen) a.play(R.bits.timber(ev), ev.x, ev.y); break;
        case 'hit':
          if (seen && !ev.flesh) a.play(R.bits.strike(g, ev), ev.x, ev.y);
          if (seen && ev.heavy) R.bits.stamp((ev.x + ev.sx * 2) / 3, (ev.y + ev.sy * 2) / 3);
          break;
        case 'shoot': if (ev.sound === 'greatgun') roar(a, ev.x, ev.y); else if (seen) a.play(ev.sound || 'shoot', ev.x, ev.y); break;
        case 'hunt': if (seen) a.play('shoot', ev.x, ev.y); break;
        case 'found': case 'fell': if (seen) this.life.voice(ev); break;
        case 'death': if (ev.drawn) this.life.unhitch(ev.x, ev.y, ev.dir); if (seen && ev.wreck) R.bits.wreck(ev.x, ev.y); if (seen) a.play(ev.cls === 'elephant' ? 'elephantfall' : ev.cls === 'cav' || ev.cls === 'chariot' ? 'horsefall' : ev.cls === 'gun' || ev.cls === 'boat' ? 'gunfall' : 'death', ev.x, ev.y); break;
        case 'carried': { // somebody with a name: badly wounded, and brought away. Many battles say so in their own words, and then it is not said twice
          if (NEW) { if (seen || ev.owner === 0) a.play('wounded'); } else if (seen) a.play('error', ev.x, ev.y); const own = ev.owner === 0, last = ev.name.split(' ').filter((w) => !/^(of|the|and|child|king)$/i.test(w)); if (!own && !seen) break;
          setTimeout(() => { if (this.game === g && !g.over && ![...document.querySelectorAll('#toasts .toast')].some((q) => last.some((w) => w.length > 3 && q.textContent.includes(w)))) this.ui.toast(`${ev.name} is badly wounded and ${ev.rides ? 'leaves the field' : 'carried away'}`, own ? 'bad' : '', 7000, [ev.x, ev.y]); }, 1600); break;
        }
        case 'collapse':
          if (seen) { R.bits.crumble(ev); a.play(kindOf({ type: ev.what, pitched: ev.tent }) !== ev.what ? 'clothfall' : 'collapse', ev.x, ev.y); }
          break;
        case 'built': if (ev.owner === 0) { a.play('built', ev.x, ev.y); this.ui.dirty = true; } break;
        case 'trained': if (ev.owner === 0) a.play('trained'); break;
        case 'full':
          if (ev.owner === 0 && g.time - (this.toldFull ?? -99) > 40) { this.toldFull = g.time; this.ui.toast(roomText(g), '', 7000); }
          break;
        case 'sighted': { // a watchtower has seen enemy soldiers: a calm word, a mark on the small map and a soft horn. The conch is for attacks only.
          if (ev.owner !== 0 || g.time - (this.toldSeen ?? -99) < 8 || (g.time - this.lastAlarm < 20 && Math.hypot(ev.x - this.trouble[0], ev.y - this.trouble[1]) <= 25)) break;
          this.toldSeen = g.time;
          this.ui.toast(ev.n > 1 ? `A watchtower sees ${ev.n > 5 ? 'many' : ev.n} enemy soldiers` : 'A watchtower sees an enemy soldier', '', 6000, [ev.x, ev.y]);
          R.ping(ev.x, ev.y, '#f3c95b'); a.play('lookout');
          break;
        }
        case 'inside': { // the last of those who were chosen has gone in: the house is chosen now, with the button that brings them out
          const s = this.view.selected; if (ev.owner !== 0 || !s.delete(ev.id)) break; if (!s.size) s.add(ev.at); this.ui.dirty = true;
          const u = g.byId.get(ev.id); if (u && u.def.hero) this.ui.toast(`${u.def.name} is inside, and gets well there. Press Come out to bring ${rankOf(u.def.name)} out again.`, '', 7000, [u.x, u.y]);
          break;
        }
        case 'noroom': if (ev.owner === 0) this.ui.toast(ev.what ? `No more room inside the ${ev.what}` : 'No more room inside the building'); break;
        case 'idles': break; // js/tidings.js
        // a battle that marks a place together with its words (ping, a wave that lands) gives the message its "Show me"
        case 'say': { const open = (q) => q && q.type === 'land' && !q.told, next = ev.x === undefined && !ev.at && (open(list[n - 1]) ? list[n - 1] : list.slice(n + 1).find((q) => q.type === 'say' || q.type === 'land')), mark = open(next) ? next : null, at = ev.x !== undefined ? [ev.x, ev.y] : ev.at || (mark ? [mark.x, mark.y] : null); if (mark) mark.told = 1; /* the place may be marked just before the words or just after them */ this.ui.toast(ev.text, ev.bad ? 'bad' : '', ev.stay || 9000, at); if (ev.x !== undefined) this.trouble = at; } if (ev.bad && !(Math.abs(g.time - this.warned) < 6)) { this.warned = g.time; a.play('error'); } break; // the conch (alarm) means only: you are attacked
        case 'caravan': a.play('coins', ev.x, ev.y); break;
        case 'unhitch': this.life.unhitch(ev.x, ev.y, ev.dir); break; // oxen are never harmed: they run off
        case 'horn': setTimeout(() => { if (this.game === g && !this.paused) a.play('tutari', ev.x, ev.y, 1, ev.call % 4); }, ev.wait * 1000); break; // a trumpeter on his spot
        case 'land': R.ping(ev.x, ev.y, '#ff5a4d'); break;
        case 'tour': R.tour(ev.places, ev.stay); break;
        case 'age': {
          const who = (g.mission ? g.mission.names : PLAYERS.map((p) => p.name))[ev.owner];
          this.ui.toast(ev.owner === 0 ? `A new age begins: ${AGES[ev.age].name}. ${AGES[ev.age].news}` : `${who} has entered the ${AGES[ev.age].name}.`, ev.owner === 0 || !g.foe(0, ev.owner) ? '' : 'bad', 7000);
          if (ev.owner === 0) { if (NEW) a.play('ageup'); this.music.sign('age_' + ['', 'gram', 'nagar', 'kila', 'shahi'][ev.age]).then((heard) => { if (!heard) a.play('victory'); }); if (!R.town.cells) for (const e of g.ents) if (e.kind === 'building' && e.owner === 0 && !e.def.walkable) R.addEffect({ type: 'dust', x: e.x, y: e.y, life: 1.6, r: e.size * 20 }); }
          break;
        }
        case 'learned': if (ev.owner === 0) { const m = IMPROVEMENTS[ev.what] || STUDIES[ev.what]; this.ui.toast(`${m.name}: ${m.does.toLowerCase()} from now on.`, '', 6000); a.play('trained'); } break;
        case 'farmSpent': if (ev.owner === 0) this.ui.toast('A rice field is harvested, and there is no wood to sow it again (60)'); break;
        case 'attacked': {
          if (ev.owner !== 0) break; const near = Math.hypot(ev.x - this.trouble[0], ev.y - this.trouble[1]) <= 25, still = g.time - this.struck; if (near) this.struck = g.time;
          this.alarms = (this.alarms || []).filter((q) => g.time - q.t < 40 && g.time >= q.t); const told = this.alarms.some((q) => Math.hypot(ev.x - q.x, ev.y - q.y) <= 25); // each place is named once in 40 seconds, however long the fight there lasts
          if (ev.owner === 0 && !told) {
            this.lastAlarm = this.music.alarm = g.time;
            this.trouble = [ev.x, ev.y]; this.struck = g.time;
            this.alarms.push({ x: ev.x, y: ev.y, t: g.time }); const fresh = this.alarms.filter((q) => g.time - q.t < 8).length; // several places at nearly the same time: one line for all of them
            const [sx, sy] = R.project(ev.x, ev.y), sees = !ev.building && sx > 60 && sx < R.vw - 60 && sy > (R.padTop || 0) + 60 && sy < R.vh - (R.padBottom || 0) - 40, words = fresh > 1 ? `You are under attack in ${fresh} places` : this.tidings.attacked(g, ev);
            if (sees && fresh < 2) this.ui.keep(words, 'bad', this.trouble); else this.ui.toast(words, 'bad', 7000, this.trouble); // whoever looks at the fight is not told of it: it stands in the News
            R.ping(ev.x, ev.y, '#ff5a4d'); struck(ev.x, ev.y);
            if (g.time - this.horn > 8 && (!near || still > 15 || g.time - this.horn > 45)) { a.play('alarm'); this.horn = g.time; } // the conch calls at the first blow; while the same fight goes on, only every 45 seconds
          }
          break;
        }
      }
    }
  },
  finish() {
    if (this.game.mission?.lesson) { this.first.finish(this.game); return; } // First Steps: a page of its own, js/firststeps.js
    const g = this.game, won = g.over === 'victory';
    const many = g.sides > 2, us = PLAYERS[0].name, them = many ? listOf((won ? g.against[0] : g.against[0].filter((o) => !g.fallen[o])).map((o) => PLAYERS[o].name)) : PLAYERS[1].name, real = g.map.land.open;
    const stands = (o) => g.ents.some((e) => e.kind === 'building' && e.owner === o && !e.dead && !e.def.walkable && !e.def.passive && !e.def.lowly);
    $('end-title').textContent = won ? (many ? `${us} has won` : `${them} has fallen`) : `${us} has fallen`;
    $('end-text').textContent = won
      ? many ? `${them} have fallen. ${us} now commands all this land${g.against[0].length < g.sides - 1 ? ', together with ' + listOf(g.players.slice(1).filter((p) => !g.foe(0, p.id)).map((p) => p.realm)) : ''}.` : `${stands(1) ? `Nobody is left to fight for ${them}` : `Every stronghold of ${them} is in ruins`}. ${us} now commands ${real ? 'all this land' : 'both banks of the river'}.`
      : `${stands(0) ? 'Nobody is left to fight for you' : 'Your last building has been destroyed'}. ${them} ${many && g.against[0].filter((o) => !g.fallen[o]).length > 1 ? 'still hold' : 'rules'} the ${real ? 'land' : 'plain'}, for now.`;
    const quiet = won && !!(g.mission && g.mission.quiet); $('screen-end').classList.toggle('quiet', quiet); // a victory nobody cheers: no golden word, no garlands, and the dead of both sides are counted together
    if (g.wonderWon) {
      $('end-title').textContent = won ? 'Your wonder stands' : `The wonder of ${PLAYERS[g.winner || 1].name} stands`;
      $('end-text').textContent = won ? `Eight minutes, and nobody could take the ground around it. ${many ? 'The others lay down their' : them + ' lays down its'} arms.` : `Its count ran out before you could take the ground around it. The ${real ? 'land' : 'plain'} belongs to ${PLAYERS[g.winner || 1].name}.`;
    }
    if (g.rules) { $('end-text').textContent = proper($('end-text').textContent); $('end-title').textContent = proper($('end-title').textContent); }
    const told = g.mission && g.mission.ending(g), gone = / (is|are) wounded and carried away$/; if (told) told[1] = told[1].replace(/\b0 of /g, 'none of ').replace(/\b0 (?=men|riders|carts|soldiers)/g, 'no ').replace(/(^|[.!?] )n(?=o)/g, '$1N'); /* a count of nothing is said in words */ if (told && !won && gone.test(told[0])) { told[0] = told[0].replace(gone, ' $1 badly wounded and carried away'); told[1] = 'The battle is lost. ' + told[1]; }
    if (told) { $('end-title').textContent = told[0]; $('end-text').textContent = told[1].replace(/\s*Next time: [^]*$/, ''); /* the line of js/nexttime.js stands below */ $('end-history').innerHTML = g.mission.truth; }
    const tip = tapped(nextTime(g)), truth = $('btn-truth'); $('end-why').innerHTML = tip && '<b>Next time:</b> '; $('end-why').append(tip); $('end-why').hidden = !tip; // js/nexttime.js: what to try, by what the battle was lost by
    $('end-history').hidden = !told || !won; truth.hidden = !told || won; // after a defeat the long history waits behind its button
    truth.onclick = () => { truth.hidden = true; $('end-history').hidden = false; this.story.tell($('end-history'), g.mission.id + '_truth'); };
    $('screen-end').dataset.kind = g.mission ? 'battle' : 'open'; $('end-title').classList.toggle('long', $('end-title').textContent.length > 26); statistics(this, g, told && told[0]); if (g.rules) $('end-tally').querySelector('.head p').textContent += manners(g); leaf('day'); if (!g.mission && won) note(this.difficulty);
    forgetMatch(g); afterBattle(this, won, begin);
    $('screen-end').classList.toggle('lost', !won);
    // First one's own result: the sheet with Victory or Defeat and the numbers. What truly happened comes after it, behind its button, and says so on top.
    const page = $('screen-end'), tale = $('btn-tale'), year = g.mission && find(g.mission.id)?.chapter.year;
    const sheet = (first) => { if (this.game !== g) return; if (page.hidden) { page.style.pointerEvents = 'none'; setTimeout(() => { page.style.pointerEvents = ''; }, 1200); } page.hidden = false; /* its buttons lie where he was just training soldiers: a click that was already on its way must not leave the match */ if (g.mission && won) this.story.tell($('end-history'), g.mission.id + '_truth', !first); };
    $('btn-stay').hidden = !!g.mission || !won;
    tale.hidden = true; tale.textContent = 'The history';
    if (g.mission) this.story.list().then((list) => { if (this.game === g && list[g.mission.id]) { tale.hidden = false; truth.hidden = true; } });
    tale.onclick = () => { page.hidden = true; this.story.play([g.mission.id], { head: `This is what truly happened${year ? `: ${year}` : ''}` }).then(() => sheet()); };
    sheet(true);
    this.audio.hush();
    if (NEW && won && !quiet) this.audio.play('triumph');
    if (this.music.silent) this.audio.play(won ? 'victory' : 'defeat'); else if (g.mission) this.music.ending(won, g.mission.id); else this.music.play(won ? 'victory' : 'defeat');
    g.revealAll(); g.updateFog();
  },
  // A moment of the battle that goes wrong must not stop the picture and the menu as well: it is noted once in the console, and once for each match the player is told what to do.
  broke(g, what, e) {
    const why = what + ': ' + (e && e.message); if (!(this.faults ||= new Set()).has(why)) { this.faults.add(why); console.error(why, e); }
    if (what === 'battle' && this.broken !== g) { this.broken = g; this.ui.toast('Something has gone wrong in this match. If it stands still, leave it by the menu and open it again with Continue.', 'bad', 20000); }
  },
  frame(now) {
    requestAnimationFrame((t) => this.frame(t));
    const dt = Math.min(0.1, (now - (this.lastT || now)) / 1000);
    this.lastT = now;
    const g = this.game;
    this.music.update(dt, g, this.paused);
    if (!g || this.hold || this.story.on) return; // the story covers the field
    if (this.greet) { let way = null; try { way = this.renderer.lay(g, this.view); } catch (e) { console.error(e); this.renderer.patient = null; /* then as it comes: nobody stays behind the lamp */ } if (way) { this.far('The people are here. The ground is being painted.', ...way); return; } 
      const R = this.renderer, at = this.muster; if (at && !at.home) { at.home = { x: R.cam.x, y: R.cam.y }; R.centerOn(at.x, at.y); R.clampCam(); R.laying = null; return; } // the ground round the village is painted: now that round the army
      const greet = this.greet; this.greet = null; this.muster = null; R.draw(g, this.view, 1, 0); greet(); this.settle().then(() => { if (this.game !== g) return; this.cover(false); if (at) R.fromArmy(at, at.home); if (!this.fromSave) rouse(this, g); }); if (g.mission) this.sprites.bring(find(g.mission.id)?.campaign.id); return; }
    if (!this.paused && !g.over) {
      this.acc += this.held ? 0 : dt * this.speed;
      let steps = 0;
      while (this.acc >= STEP && steps++ < 4 * Math.max(1, this.speed)) {
        try { g.tick(STEP); } catch (e) { this.broke(g, 'battle', e); this.acc = 0; break; }
        if (this.ai) try { this.ai.update(STEP); } catch (e) { this.broke(g, 'rival', e); }
        this.acc -= STEP;
      }
      if (steps >= 4 * Math.max(1, this.speed)) this.acc = 0;
      this.handleEvents();
      this.life.update(dt, g); this.folk.update(dt, g); this.weather.update(dt, g); this.around.update(dt, g); this.nudge(g); this.advise(g, dt * this.speed); this.graze(g);
      warm(g); if (now - this.savedAt > 60000) { if (this.written && this.written.g === g) this.autosave(false, this.written.text); else this.written = { g, text: freeze(g, this.ai) }; } // in two pictures: written down in one, put away in the next
    }
    if (!this.paused && g.over && !this.ended) { this.ended = true; this.finish(); } // outside: a button of the battle may end it between two steps
    this.input.update(dt);
    this.ui.update(dt); this.tidings.rest(this); this.first.watch(g);
    this.renderer.draw(g, this.view, this.paused ? 1 : this.acc / STEP, dt);
  },
};

app.music = new Music(app.audio); app.cries = new Cries(app.audio); app.around = new Around(app); app.story = new Story(app); app.told = new Set();
// Browsers allow sound only after a click, a key or a finger lifted again (a finger set down is not enough), so every one of them is tried until the sound runs.
const WAKE = ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown'], wake = () => {
  app.audio.start(); if (!app.game && !app.music.want) app.music.play('title');
  const c = app.audio.ctx; if (c && !c.watched) { c.watched = true; c.addEventListener('statechange', () => { if (c.state !== 'running') for (const ev of WAKE) window.addEventListener(ev, wake, true); }); } // the sound was taken away (a telephone call, another program): the next touch brings it back
  if (!c || c.state === 'running') for (const ev of WAKE) window.removeEventListener(ev, wake, true);
};
for (const ev of WAKE) window.addEventListener(ev, wake, true);
setTimeout(wake, 0); // back at the menu after a match the browser lets it play at once; if not, it waits for the first touch
app.renderer = new Renderer($('view'), $('minimap'), app.sprites);
app.life = app.renderer.life = new Life(app.renderer, app.audio);
app.folk = app.renderer.folk = new Folk(app.renderer, app.life);
app.weather = app.renderer.weather = app.life.weather = new Weather(app.renderer);
app.ui = new UI(app); app.tidings = new Tidings(app);
app.input = new Input(app);
window.addEventListener('resize', () => { app.fit(); app.renderer.resize(); });
new ResizeObserver(() => app.renderer.resize()).observe($('app'));
document.addEventListener('visibilitychange', () => { app.lastT = 0; if (document.hidden) app.autosave(); const c = app.audio.ctx; if (c) document.hidden ? c.suspend() : c.resume(); });
window.addEventListener('pagehide', () => app.autosave(true));

// ---- menus
// what the chosen level means, in one line below the tale: for an open match what the player is given (js/levels.js), for a battle only how strong the enemy is
const says = () => { const k = app.difficulty; $('foe-says').innerHTML = `<b>${LEVEL_NAME[k]}:</b> ${LEVEL_SAYS[k][app.play ? 1 : 0]}`; for (const o of document.querySelectorAll('[data-diff]')) o.title = LEVEL_SAYS[o.dataset.diff][app.play ? 1 : 0]; };
const LEVEL = 'age-of-india-level', level = (k) => { app.difficulty = k; for (const o of document.querySelectorAll('[data-diff]')) o.setAttribute('aria-pressed', o.dataset.diff === k ? 'true' : 'false'); says(); };
for (const b of document.querySelectorAll('[data-diff]')) b.addEventListener('click', () => { level(b.dataset.diff); try { localStorage.setItem(LEVEL, b.dataset.diff); } catch (e) { /* storage unavailable */ } });
try { const k = localStorage.getItem(LEVEL); if (LEVEL_NAME[k]) level(k); } catch (e) { /* storage unavailable */ } // the level chosen last holds for the next battle too
$('battles').addEventListener('click', () => setTimeout(says)); says();
// open match: how wide the land is; colour: worn in battles too. Both are remembered for the next visit.
const choice = (name, all, set) => {
  const buttons = [...document.querySelectorAll(`[data-${name}]`)], press = (v) => { set(v); for (const o of buttons) o.setAttribute('aria-pressed', +o.dataset[name] === v ? 'true' : 'false'); };
  let v = NaN; try { v = parseInt(localStorage.getItem('age-of-india-' + name), 10); } catch (e) { /* storage unavailable */ }
  if (all.includes(v)) press(v);
  for (const b of buttons) b.addEventListener('click', () => { press(+b.dataset[name]); try { localStorage.setItem('age-of-india-' + name, b.dataset[name]); } catch (e) { /* storage unavailable */ } });
};
choice('size', LANDS, (v) => { app.size = v; });
choice('colour', [0, 1, 2, 3, 4, 5, 6, 7], (v) => { app.cloth = v; $('dye-name').textContent = document.querySelector(`[data-colour="${v}"]`).title; if (!app.game) app.dress(v); if (app.single) app.single.draw(); }); // the name of the colour stands beside the flags
const tale = () => { if (!app.play) [$('start-eyebrow').textContent, $('start-lede').innerHTML] = app.single.tale(); };
app.draw(); app.single = new SingleView(app, REGIONS[ASKED] ? ASKED : ASKED === 'old' ? 'plain' : null); app.tale = tale; tale();
for (const b of document.querySelectorAll('[data-age]')) { // open match: the age both kingdoms start in
  b.addEventListener('click', () => {
    app.startAge = +b.dataset.age; app.single.changed();
    for (const o of document.querySelectorAll('[data-age]')) o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
  });
}
const begin = (saved) => {
  app.story.untell(); app.cover(true); // the voice of the sheet stops, and the sheet is gone at once
  const battle = saved && saved.text ? saved.mission : app.play;
  if (battle && !MISSIONS[battle]) { // its campaign is fetched first
    $('btn-start').textContent = 'Calling the army\u2026';
    summon(battle).then(() => { $('btn-start').textContent = plateWord(); begin(saved); }, () => { app.cover(false); $('btn-start').textContent = 'Not found. Try again'; app.saves.say('The battle could not be fetched. Try again.'); });
    return;
  }
  if (app.play && !(saved && saved.text) && !app.told.has(app.play)) { // the story before a chapter, once: assets/story/before_<chapter>.json, if there is one
    app.told.add(app.play); app.audio.start(); app.sprites.busy = false; app.sprites.bring(find(app.play)?.campaign.id); app.story.play(['before_' + app.play]).then((r) => (r === 'back' ? (app.cover(false), app.told.delete(app.play), app.retell()) : begin(saved))); return; // Back: the sheet with the battles again
  }
  app.audio.start(); const mine = app.laying = {}; // the laying out keeps the computer busy: first the lamp must be on the screen
  const now = () => { if (app.laying !== mine) return; app.laying = null; try { lay(saved); } catch (e) { app.cover(false); throw e; } };
  let gone = false; const go = () => { if (gone || app.laying !== mine) return; gone = true; const land = app.sprites.land((n, all) => { if (app.laying === mine) app.far('The land is being laid out.', n, all); }); if (land) land.then(now, (e) => { if (app.laying === mine) { app.laying = null; unmade(e); } }); else now(); }; // who presses early waits here for what follows behind the start screen
  requestAnimationFrame(() => setTimeout(go)); setTimeout(go, 400); // the second for a page nobody looks at
};
// A picture that every match needs could not be had: back to the start screen, with the line and the button that load again.
const unmade = (e) => { console.warn(e); app.cover(false); app.saves.say?.('The battle could not be fetched. Try again.'); $('loading').hidden = false; $('loading').classList.add('lost'); };
app.first = new FirstSteps(app, () => begin());
const lay = (saved) => {
  const before = app.game;
  try { app.start(saved && saved.text ? saved : null); app.ended = false; } catch (e) {
    if (!saved || !saved.text) throw e;
    if (app.game === before && (before || !AUTOS.includes(saved.slot) && saved.slot !== 'aside')) { app.cover(false); app.showSaves(true, e instanceof Older ? 'This saved game does not fit this version of the game any more.' : 'This saved game cannot be opened. It may be damaged.'); return; } // it stays in its place, and so does the match that is being played
    app.ended = false; aside(saved.slot); if (saved.mission) app.play = saved.mission; app.start(null); app.ui.toast(e instanceof Older ? 'Sorry, your saved game does not fit this version of the game any more, so a new match has begun.' : 'Sorry, your saved game cannot be opened, so a new match has begun.', 'bad', 7000);
  }
  app.renderer.resize();
};
// Only now it is said which character chance had given to the rivals.
const manners = (g) => g.rules.ways.slice(1, g.players.length).map((w, n) => ` \u00b7 ${PLAYERS[n + 1].name}: ${(RIVALS[w] || RIVALS.even).name}`).join('');
const listOf = (names) => (names.length > 1 ? names.slice(0, -1).join(', ') + ' and ' + names.at(-1) : names[0] || '');
// Open matches won, by the strength of the enemy: they stand on the first screen.
const WINS = 'age-of-india-wins', wins = () => { try { return JSON.parse(localStorage.getItem(WINS)) || {}; } catch (e) { return {}; } };
const note = (level) => { const w = wins(); w[level] = (w[level] || 0) + 1; try { localStorage.setItem(WINS, JSON.stringify(w)); } catch (e) { /* storage unavailable */ } };
{ const w = wins(), said = ['easy', 'standard', 'hard'].filter((k) => w[k]).map((k) => `${w[k]} ${LEVEL_NAME[k].toLowerCase()}`).join(', '), at = document.querySelector('[data-play=""] span'); if (said) at.lastChild.textContent = `Won: ${said}`; }
app.saves = savesPanel(app, { freeze: () => { app.noteView(); return freeze(app.game, app.ai); }, open: (s) => begin(s), close: () => app.showSaves(false) });
const kept = newest(), clockText = (t) => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0'), many = SLOTS.filter((slot) => look(slot)).length;
if (kept && many > 1 && !matchMedia('(min-width: 901px) and (min-height: 521px)').matches) { // several, and no board Load Game beside it: the list, with the newest one chosen
  const small = document.createElement('small'); small.textContent = `${many} saved games`; $('btn-continue').replaceChildren('Continue', small);
  $('btn-continue').addEventListener('click', () => { app.audio.start(); app.showSaves(true); });
} else if (kept) {
  $('btn-continue').textContent = `Continue: ${kept.mission ? titleOf(kept) : 'Single Player'}, ${clockText(kept.time)} played`;
  $('btn-continue').addEventListener('click', () => begin(fetchSlot(kept.slot) || kept));
} else if (outdated()) { // no crash and no silence: say why there is nothing to go on with
  const old = outdated() === 'older'; $('btn-continue').textContent = old ? 'Your last game is from an older version' : 'Your last game cannot be opened'; $('btn-continue').disabled = true;
  $('btn-continue').title = old ? 'The game has changed since you saved it, so that match can no longer be opened. Please begin a new one.' : 'The saved game is damaged. Please begin a new one.';
}
$('btn-save').addEventListener('click', () => app.showSaves(true));
window.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !app.game && !$('menu-saves').hidden) app.showSaves(false); });
for (const id of ['btn-title', 'btn-leave', 'btn-home2']) $(id).addEventListener('click', (e) => { if (e.detail > 1) return; app.leave(); }); // the second half of a double click was meant for the button that lay here before (Back, on the page of the saved games)
$('btn-start').addEventListener('click', () => begin());
$('btn-on').addEventListener('click', () => { const s = app.left && fetchSlot(app.left.slot); if (s) begin(s); }); // the battle that was left, js/chapters.js
for (const k in LOOKS) $('look').add(new Option(LOOKS[k].name, k, false, k === LOOK.key));
$('look').addEventListener('change', (ev) => {
  setLook(ev.target.value);
  app.sprites.tinted.clear(); app.sprites.frames.clear(); app.sprites.icons.clear(); app.renderer.bits.made.clear();
  app.renderer.chunkMap = null;
  app.renderer.resize(); showLook();
});
const showLook = () => { $('btn-look').textContent = 'Look: ' + LOOK.name; }; showLook(); // how the land is painted; it changes behind the menu at once
$('btn-look').addEventListener('click', () => { const s = $('look'); s.selectedIndex = (s.selectedIndex + 1) % s.length; s.dispatchEvent(new Event('change')); });
const anew = () => { const { land } = app.game.map; app.again = land.own ? { map: land.own, rules: app.game.rules } : null; app.keepZoom = app.renderer.zoomTo || app.renderer.cam.zoom; begin(); }; // the same land once more, seen from as near or as far as before
$('btn-again').addEventListener('click', anew);
$('btn-stay').addEventListener('click', () => { const g = app.game; if (!g || g.over !== 'victory' || g.mission) return; g.kept = true; g.over = null; app.ended = false; app.lastT = 0; app.savedAt = performance.now() - 50000; app.written = null; $('screen-end').hidden = true; app.music.want = ''; app.ui.dirty = true; app.ui.toast('The land is yours. Build for as long as you like: the menu ends the match.', 'good', 9000); }); // an open match that is won does not take the town away
$('btn-restart').addEventListener('click', () => { app.autosave(); anew(); }); // as it stands now it is kept until the new game is a minute old
// how fast the time runs, in open matches and battles alike
const PACES = [[0.4, 'very slow'], [0.7, 'slower'], [1, 'normal'], [1.5, 'faster'], [2, 'very fast']], PACE = 'age-of-india-speed', pace = $('btn-speed'), showPace = () => { pace.textContent = 'Speed: ' + PACES.find((q) => q[0] === app.speed)[1]; };
try { const was = parseFloat(localStorage.getItem(PACE)); if (PACES.some((q) => q[0] === was)) app.speed = was; } catch (e) { /* storage unavailable */ } showPace(); // the speed chosen last holds for the next match too
pace.addEventListener('click', () => { app.speed = PACES[(PACES.findIndex((q) => q[0] === app.speed) + 1) % PACES.length][0]; showPace(); try { localStorage.setItem(PACE, app.speed); } catch (e) { /* storage unavailable */ } });
const eyes = $('btn-eyes'), showEyes = () => { eyes.firstChild.textContent = EYES.on ? 'Colours: clear' : 'Colours: normal'; };
eyes.addEventListener('click', () => { setEyes(!EYES.on); showEyes(); app.dress(PLAYERS[0].cloth ?? app.cloth); app.renderer.bits.made.clear(); app.ui.dirty = true; if (app.single) app.single.draw(); }); showEyes(); // blue for green and orange for red, js/eyes.js
const full = $('btn-full'), root = document.documentElement, showFull = () => { full.textContent = (program ? program.on() : document.fullscreenElement) ? 'Leave full screen' : 'Full screen'; };
full.disabled = !program && !root.requestFullscreen; program?.heard(showFull); showFull(); full.addEventListener('click', () => { if (program) { program.turn(); return; } (document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen()).catch(() => {}); }); document.addEventListener('fullscreenchange', showFull);
try { app.large = localStorage.getItem('age-of-india-text') === 'large'; } catch (e) { /* storage unavailable */ }
const letters = $('btn-text'), showText = () => { letters.textContent = app.large ? 'Text: large' : 'Text: normal'; };
letters.addEventListener('click', () => { app.large = !app.large; try { localStorage.setItem('age-of-india-text', app.large ? 'large' : 'normal'); } catch (e) { /* storage unavailable */ } showText(); app.fit(); app.renderer.resize(); });
showText(); app.fit();
pausePanel(app); accessPage(app, front); desktop(app); app.how = howto(); app.allOn = allPage(app); $('btn-all').addEventListener('click', () => app.showAll(true)); app.stay();
$('btn-keys').addEventListener('click', () => app.showKeys(true)); $('btn-keys-back').addEventListener('click', () => app.showKeys(false));
$('btn-resume').addEventListener('click', () => app.togglePause());
const mute = $('btn-mute');
const showMute = () => { mute.textContent = app.audio.muted ? 'Sound: off' : 'Sound: on'; };
mute.addEventListener('click', () => { app.audio.setMuted(!app.audio.muted); app.music.refresh(); showMute(); });
showMute();
if (app.music.muted) app.audio.vol.music = 0; // switched off in an earlier version
volumePanel(app, $('menu-sound').querySelector('.tale'));
$('btn-volume').addEventListener('click', () => { app.audio.start(); app.showSound(true); }); $('btn-sound-back').addEventListener('click', () => app.showSound(false));
const sky = $('btn-weather'), showSky = () => { sky.textContent = app.weather.off ? 'Weather: off' : 'Weather: on'; };
sky.addEventListener('click', () => { app.weather.set(app.weather.off); showSky(); });
showSky();

// the opening film; window.FILM at the top of index.html switches it on
if (window.FILM) { app.intro = new Intro(app); $('btn-intro').hidden = false; $('btn-intro').addEventListener('click', () => app.intro.play()); }

chooser(app); endpage();
document.querySelector('[data-play=""]').addEventListener('click', tale);
let slow = 0, failed = false; const lost = () => { clearTimeout(slow); $('loading').classList.add('lost'); }, hope = () => { if (failed) return; clearTimeout(slow); $('loading').classList.remove('lost'); slow = setTimeout(lost, 60000); }; // a line and a button that loads again: a file did not arrive, or nothing at all has for a minute
hope();
for (const url of SIGNS) owe(later(5, () => hoard([url]))); const plain = new URLSearchParams(location.search).has('plain'); // ?plain: the older start screen, a village that needs everything at once
app.sprites.load((p) => { hope(); $('load-bar').style.width = Math.round(p * 100) + '%'; }).then(() => (plain ? app.sprites.land() : 0)).then(() => {
  clearTimeout(slow);
  $('loading').hidden = true;
  $('btn-start').disabled = $('btn-on').disabled = false;
  $('btn-start').textContent = plateWord();
  $('btn-continue').hidden = !kept && !$('btn-continue').textContent;
  requestAnimationFrame((t) => app.frame(t));
  titleScene(app); stands.then(() => flow(3)); // now the rest, quietly
}).catch((err) => {
  failed = true; console.warn(err); lost();
});

window.app = app; // handy for debugging from the console
if (window.FILM) app.intro.first();
