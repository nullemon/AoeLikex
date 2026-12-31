// The opening film (assets/film/intro.mp4, or .webm for browsers without that decoder; music and sounds are part of it). It plays by itself once on every device, before the start screen, and again
// only from the button "Intro". A black sheet lies over everything while it runs; the film ends on the title, which stays while the sheet goes away in 0.8 s and the start screen begins beneath it.
// Any click, key or touch ends it. Whatever goes wrong, the start screen always begins: play() never fails. Nothing of the film is fetched before it is to be played.
// Its sound follows the bars Everything and Music (js/volume.js). It waits for nobody: most browsers allow no sound before the first touch, and then it begins without, and the line in the corner says so:
// the first click brings the sound, any key ends the film. With sound, a click or any key ends it. Only where not even a silent film may begin does it wait for a touch.
// window.FILM at the top of index.html switches it on. There the page is also made dark from its first moment on (class film on <html>), so that no start screen is seen before the film.
//   app.intro = new Intro(app); app.intro.first();      once, when the page opens
//   app.intro.play();                                    from the button
import { stamped } from './fresh.js';
import { strength } from './volume.js';
const FILM = 'assets/film/intro', SEEN = 'aoi-intro-2', RISE = 800, PATIENCE = 9000;      // ms: how long the sheet takes to go; how long a film may keep one waiting

export class Intro {
  constructor(app, reel = FILM, name = 'Opening film') { this.app = app; this.reel = reel; this.name = name; this.on = null; }

  // Only until it was seen or skipped once on this device; not for people who asked their system for less movement, not when a link leads straight into a match.
  first() {
    let seen = false; try { seen = localStorage.getItem(SEEN) === '1'; } catch (e) { seen = true; } // what cannot be remembered would come every time
    const link = [...new URLSearchParams(location.search).keys()].some((k) => k !== 'view' && k !== 'film');
    if (seen || link || matchMedia('(prefers-reduced-motion: reduce)').matches) return this.begin();
    return this.play(true);
  }

  async begin() { this.light(); try { await this.app.title?.ready?.(); } finally { this.app.title?.begin?.(); } }

  light() { document.documentElement.classList.remove('film'); }

  play(first = false) { return this.on ||= this.show(first).catch((e) => { console.warn('intro', e); document.getElementById('intro')?.remove(); this.app.music.want = null; this.begin(); }).finally(() => { this.on = null; }); }

  async show(first) {
    this.soon = null;
    const { app } = this, sheet = document.createElement('div'), film = document.createElement('video'), line = document.createElement('p'), small = navigator.connection?.saveData || Math.min(innerWidth, innerHeight) < 600 || Math.min(innerWidth, innerHeight) * devicePixelRatio < 800;      // phones and small windows
    sheet.id = 'intro'; sheet.setAttribute('role', 'dialog'); sheet.setAttribute('aria-label', this.name); sheet.tabIndex = -1;
    sheet.style.cssText = 'position:fixed;inset:0;z-index:1000;background:#000;opacity:1;cursor:pointer;touch-action:manipulation;user-select:none;-webkit-user-select:none;outline:0';
    film.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none;opacity:0'; film.playsInline = true; film.preload = 'auto'; film.disablePictureInPicture = true; const loud = app.music.silent ? 0 : strength(app.audio.vol.all) * strength(app.audio.vol.music); film.volume = loud; film.muted = !loud;
    line.style.cssText = 'position:absolute;right:max(30px,env(safe-area-inset-right));bottom:max(24px,env(safe-area-inset-bottom));margin:0;text-align:right;font:18px var(--display,serif);color:#e8cf9c;text-shadow:0 1px 3px #000,0 0 12px #000;opacity:0;transition:opacity .5s;pointer-events:none';
    for (const [type, end] of [['video/mp4; codecs="avc1.640028, mp4a.40.2"', small ? '_small.mp4' : '.mp4'], ['video/webm; codecs="vp9, opus"', '.webm']]) { const q = document.createElement('source'); q.src = stamped(this.reel + end); q.type = type; film.append(q); }
    sheet.append(film, line); document.body.append(sheet); this.light(); sheet.focus({ preventScroll: true });
    app.music.stop?.(first ? 0.1 : 0.8); app.music.want = 'intro';      // no menu music under the film, nor after the first click
    const ready = Promise.resolve(app.title?.ready?.()).catch(() => {});
    let end; const over = new Promise((ok) => { end = ok; }), say = (text) => { line.textContent = text; line.style.opacity = text ? .85 : 0; }, touch = matchMedia('(pointer: coarse)').matches;
    let waiting = false, silent = false, rung = -1e4, late = setTimeout(() => end('late'), PATIENCE), running = false;
    const tell = () => say(silent ? (touch ? 'Touch for sound' : 'Click for sound. Any key to skip') : touch ? 'Touch to skip' : 'Click or press any key to skip');
    const start = () => film.play().then(() => { waiting = false; tell(); }, (e) => {
      if (e.name === 'NotAllowedError' && !film.muted) { silent = film.muted = true; start(); } // no sound yet: it begins without
      else if (e.name === 'NotAllowedError' && !waiting) { waiting = true; clearTimeout(late); if (!running) film.style.opacity = .4; say(touch ? 'Touch to begin' : 'Click or press any key to begin'); } else if (e.name !== 'AbortError') end(e.name); });
    const press = (ev) => {
      if (ev.type === 'keydown' && (ev.repeat || ev.ctrlKey || ev.metaKey || ev.altKey || ['Shift', 'Control', 'Alt', 'Meta', 'Tab', 'F11', 'F5', 'F12'].includes(ev.key))) return;
      ev.preventDefault(); ev.stopImmediatePropagation();
      app.audio.start(); // the first press lets the browser play sound
      if (waiting) { late = setTimeout(() => end('late'), PATIENCE); if (silent) silent = film.muted = false; start(); } else if (silent && ev.type === 'click') { silent = film.muted = false; if (film.currentTime < 4) film.currentTime = 0; /* the music from its beginning */ rung = performance.now(); tell(); } else if (ev.type !== 'click' || performance.now() - rung > 700) end('skipped');      // a double click for the sound is no wish to skip
    };
    const away = () => { if (document.hidden) film.pause(); else if (running && !film.ended) start(); };
    sheet.addEventListener('click', press); window.addEventListener('keydown', press, true); document.addEventListener('visibilitychange', away);
    film.addEventListener('playing', () => { clearTimeout(late); running = true; film.style.opacity = 1; }); film.addEventListener('ended', () => end('ended')); film.addEventListener('error', () => end('error')); film.lastChild.addEventListener('error', () => end('no film'));
    film.addEventListener('waiting', () => { clearTimeout(late); late = setTimeout(() => end('late'), PATIENCE); }); film.addEventListener('timeupdate', () => { clearTimeout(late); if (!this.soon && film.currentTime > 2 && app.audio.ctx && !app.music.silent) this.soon = app.music.load(app.music.file('title')); }); // the music of the start screen is there when the film ends: no silence between them
    if (!first) app.audio.start(); start();
    this.last = await over; if (running && this.reel === FILM) try { localStorage.setItem(SEEN, '1'); } catch (e) { /* storage unavailable */ }
    clearTimeout(late); window.removeEventListener('keydown', press, true); document.removeEventListener('visibilitychange', away); sheet.removeEventListener('click', press); say('');
    if (this.last === 'skipped') { const v = film.volume, t0 = performance.now(); film.style.transition = 'opacity .35s'; film.style.opacity = 0; await new Promise((ok) => { const f = () => { const q = Math.min(1, (performance.now() - t0) / 350); film.volume = v * (1 - q); if (q < 1) requestAnimationFrame(f); else ok(); }; f(); }); }
    film.pause(); await ready; app.music.want = null;
    if (app.title?.begin) app.title.begin(); else app.music.play('title');
    sheet.style.pointerEvents = 'none'; await sheet.animate([{ opacity: 1 }, { opacity: 0 }], { duration: RISE, fill: 'forwards' }).finished.catch(() => {});
    film.removeAttribute('src'); film.replaceChildren(); film.load(); sheet.remove(); return this.last;
  }
}
