// The opening film (assets/film/intro.mp4, or .webm for browsers without that decoder; music and sounds are part of it). It plays by itself once on every device, before the start screen, and again
// only from the button "Intro". A black sheet lies over everything while it runs; the film ends on the title, which stays while the sheet goes away in 0.8 s and the start screen begins beneath it.
// Any click, key or touch ends it. Whatever goes wrong, the start screen always begins: play() never fails. Nothing of the film is fetched before it is to be played.
// Its sound follows the bars Everything and Music (js/volume.js). Most browsers allow no sound before the first touch: then the first picture waits, dimmed, with a line that asks for it.
// window.FILM at the top of index.html switches it on. There the page is also made dark from its first moment on (class film on <html>), so that no start screen is seen before the film.
//   app.intro = new Intro(app); app.intro.first();      once, when the page opens
//   app.intro.play();                                    from the button
//   app.credits = new Intro(app, 'assets/film/credits', 'Credits');      the credits: the same player with its own film
import { stamped } from './fresh.js';
import { strength } from './volume.js';
const FILM = 'assets/film/intro', SEEN = 'aoi-intro', RISE = 800, PATIENCE = 9000;      // ms: how long the sheet takes to go; how long a film may keep one waiting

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
    const { app } = this, sheet = document.createElement('div'), film = document.createElement('video'), line = document.createElement('p'), small = navigator.connection?.saveData || Math.min(innerWidth, innerHeight) < 600 || Math.min(innerWidth, innerHeight) * devicePixelRatio < 800;      // phones and small windows
    sheet.id = 'intro'; sheet.setAttribute('role', 'dialog'); sheet.setAttribute('aria-label', this.name); sheet.tabIndex = -1;
    sheet.style.cssText = 'position:fixed;inset:0;z-index:1000;background:#000;opacity:1;cursor:pointer;touch-action:manipulation;user-select:none;-webkit-user-select:none;outline:0';
    film.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none;opacity:0'; film.playsInline = true; film.preload = 'auto'; film.disablePictureInPicture = true; const loud = app.music.silent ? 0 : strength(app.audio.vol.all) * strength(app.audio.vol.music); film.volume = loud; film.muted = !loud;
    line.style.cssText = 'position:absolute;left:0;right:0;bottom:max(26px,env(safe-area-inset-bottom));margin:0;text-align:center;font:20px var(--display,serif);color:#e8cf9c;text-shadow:0 1px 3px #000,0 0 12px #000;opacity:0;transition:opacity .5s;pointer-events:none';
    for (const [type, end] of [['video/mp4; codecs="avc1.640028, mp4a.40.2"', small ? '_small.mp4' : '.mp4'], ['video/webm; codecs="vp9, opus"', '.webm']]) { const q = document.createElement('source'); q.src = stamped(this.reel + end); q.type = type; film.append(q); }
    sheet.append(film, line); document.body.append(sheet); this.light(); sheet.focus({ preventScroll: true });
    app.music.stop?.(first ? 0.1 : 0.8); app.music.want = 'intro';      // no menu music under the film, nor after the first click
    const ready = Promise.resolve(app.title?.ready?.()).catch(() => {});
    let end; const over = new Promise((ok) => { end = ok; }), say = (text) => { line.textContent = text; line.style.opacity = text ? 1 : 0; };
    let waiting = false, hush = 0, late = setTimeout(() => end('late'), PATIENCE), running = false;
    const start = () => film.play().then(() => { waiting = false; say(''); }, (e) => { if (e.name === 'NotAllowedError' && !waiting) { waiting = true; clearTimeout(late); if (!running) film.style.opacity = .4; say(matchMedia('(pointer: coarse)').matches ? 'Touch to begin' : 'Click or press any key to begin'); } else if (e.name !== 'AbortError') end(e.name); });
    const press = (ev) => {
      if (ev.type === 'keydown' && (ev.repeat || ev.ctrlKey || ev.metaKey || ev.altKey || ['Shift', 'Control', 'Alt', 'Meta', 'Tab', 'F11', 'F5', 'F12'].includes(ev.key))) return;
      ev.preventDefault(); ev.stopImmediatePropagation();
      if (waiting) { app.audio.start(); late = setTimeout(() => end('late'), PATIENCE); start(); } else end('skipped');      // the first press lets the browser play sound; the next one ends the film
    };
    const hint = () => { if (waiting || !running) return; say(matchMedia('(pointer: coarse)').matches ? 'Touch to skip' : 'Click or press any key to skip'); clearTimeout(hush); hush = setTimeout(() => say(''), 2200); };
    const away = () => { if (document.hidden) film.pause(); else if (running && !film.ended) start(); };
    sheet.addEventListener('click', press); sheet.addEventListener('pointermove', hint); window.addEventListener('keydown', press, true); document.addEventListener('visibilitychange', away);
    film.addEventListener('playing', () => { clearTimeout(late); running = true; film.style.opacity = 1; }); film.addEventListener('ended', () => end('ended')); film.addEventListener('error', () => end('error')); film.lastChild.addEventListener('error', () => end('no film'));
    film.addEventListener('waiting', () => { clearTimeout(late); late = setTimeout(() => end('late'), PATIENCE); }); film.addEventListener('timeupdate', () => clearTimeout(late));
    if (!first) app.audio.start(); start();
    this.last = await over; if (running && this.reel === FILM) try { localStorage.setItem(SEEN, '1'); } catch (e) { /* storage unavailable */ }
    clearTimeout(late); clearTimeout(hush); window.removeEventListener('keydown', press, true); document.removeEventListener('visibilitychange', away); sheet.removeEventListener('click', press); say('');
    if (this.last === 'skipped') { const v = film.volume, t0 = performance.now(); film.style.transition = 'opacity .35s'; film.style.opacity = 0; await new Promise((ok) => { const f = () => { const q = Math.min(1, (performance.now() - t0) / 350); film.volume = v * (1 - q); if (q < 1) requestAnimationFrame(f); else ok(); }; f(); }); }
    film.pause(); await ready; app.music.want = null;
    if (app.title?.begin) app.title.begin(); else app.music.play('title');
    sheet.style.pointerEvents = 'none'; await sheet.animate([{ opacity: 1 }, { opacity: 0 }], { duration: RISE, fill: 'forwards' }).finished.catch(() => {});
    film.removeAttribute('src'); film.replaceChildren(); film.load(); sheet.remove(); return this.last;
  }
}
