// The story page: a sheet on a table. On the left the drawing of the paragraph, on the right its words, which write themselves while the narrator speaks them.
//
//   await story.play(['haldighati'], { title, line })   shows assets/story/<id>.json; resolves to true when it is over or skipped, to 'back' when the player goes back. No such story: false, at once.
//   assets/story/index.json     { "haldighati": 5, "_pictures": ["haldighati_1", ...] }     number of recordings; the drawings that have been made
//   assets/story/<id>.json      { "pages": [{ "voice": "haldighati_1", "parts": [{ "picture": "haldighati_1", "text": "..." }, ...] }] }
//        one page is one recording, its parts are the paragraphs, each with its own drawing. Without "voice": <id>_<n>. Without "parts" the page has "picture" and "text", and long text is cut after whole sentences.
//   assets/story/<picture>.webp and <picture>_o.webp    the drawing on white; when each stroke was laid, black first (tools/story/still.py)
//   assets/story/page.webp, page_s.webp, page.json      the table, 2560 and 1280 wide; the places on it as parts of its width and height (tools/blender/storypage.py)
//   assets/story/flame.webp, glow.webp    the flames of the lamp and their light, laid over the table; page.json tells where
//   assets/voice/stories/<voice>.mp3    the narrator; stories.json there names the recordings that exist. No voice: silence, and time to read.
//   assets/story/voice/<voice>.json     { "s": [second at which each sentence starts], "w": [each word], "d": length, "t": [the sentences] }
// Any key or a click finishes the sentence and goes on to the next one. Escape skips the story. Nothing is fetched before a story is wanted.
import { stamped } from './fresh.js';
const DIR = 'assets/story/', VOICE = 'assets/voice/stories/', TELLER = 'aoi-teller';
const DRAW = 1.9, GONE = 0.6, LEAD = 0.9, TAIL = 1.3, PACE = 2.5, LETTER = 0.06; // seconds: a drawing is drawn, fades; before the first word, after the last; words read in a second; the longest time for one letter
const AREAS = { size: [2560, 1440], sheet: [0.195, 0.045, 0.805, 0.745], drawing: [0.225, 0.12, 0.545, 0.62], text: [0.565, 0.11, 0.77, 0.69], buttons: [[0.21, 0.802, 0.34, 0.857], [0.36, 0.802, 0.49, 0.857], [0.51, 0.802, 0.64, 0.857], [0.66, 0.802, 0.79, 0.857]] };
const FULL = 62, MOST = 4; // a paragraph: at most so many words, so many sentences

export const plain = (text) => text.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
export const sentences = (text) => (plain(text).match(/[^.!?]+[.!?]+["\u2019\u201d)]*\s*|[^.!?]+$/g) || []).map((s) => s.trim()).filter(Boolean);
const count = (s) => s.split(/\s+/).length;
// The paragraphs of a page: as they were written, or cut after whole sentences into parts of about the same length. from, to: numbers of its sentences.
export function paragraphs(page, spoken) {
  const list = page.parts || [page]; let n = 0; const out = [];
  for (const p of list) {
    let own = sentences(p.text); if (spoken) { const words = count(plain(p.text)); let c = 0, k = n; while (k < spoken.length && c < words) c += count(spoken[k++]); own = spoken.slice(n, k); } // the sentences as they were spoken: "St. George" is not two
    const all = own.reduce((a, s) => a + count(s), 0), parts = page.parts ? 1 : Math.max(1, Math.ceil(all / FULL), Math.ceil(own.length / MOST)); let c = 0, a = 0;
    own.forEach((s, i) => { c += count(s); const made = out.length - (out.base || 0); if (i === own.length - 1 || (parts > 1 && c >= all * (made + 1) / parts - 4 && made < parts - 1)) { out.push({ picture: p.picture, text: own.slice(a, i + 1), from: n + a, to: n + i + 1 }); a = i + 1; } });
    out.base = out.length; n += own.length;
  }
  delete out.base; return out;
}
// Keys that belong to the computer or the browser and not to the story.
const DEAF = /^(Shift|Control|Alt|AltGraph|Meta|OS|Fn|FnLock|CapsLock|NumLock|ScrollLock|ContextMenu|PrintScreen|Pause|Dead|Process|Unidentified|Tab|F\d+|(Audio|Media|Volume|Brightness|Launch|Browser|Microphone|Eject|Power|Sleep|WakeUp).*)$/;
const means = (e) => !e.repeat && !e.ctrlKey && !e.altKey && !e.metaKey && !DEAF.test(e.key);
const field = () => /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement?.tagName || '');
const onButton = () => { const b = document.activeElement; return !!b && /^(BUTTON|A|SUMMARY)$/.test(b.tagName) && b.matches(':focus-visible'); };
const picture = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => ok(i), () => ok(i)) : ok(i)); i.onerror = () => no(new Error(src)); i.src = stamped(src); });
const json = (src) => fetch(stamped(src)).then((r) => { if (!r.ok) throw new Error(src); return r.json(); });


// One recording, or a part of it (from a to b), that can be read from any second on. at: where the sentences start, words: where the words start.
class Reading {
  constructor(app, buffer, marks, a = 0, b = buffer.duration) { this.app = app; this.v = buffer; this.at = marks && marks.s; this.long = Math.min(b, buffer.duration); this.from = a; this.run = null; }
  get pos() { return this.run ? Math.min(this.long, this.from + Math.max(0, this.app.audio.ctx.currentTime - this.run.t)) : this.from; }
  play(from, wait = 0.03, over) { // from another place: the old sound fades in 40 ms while the new one rises, so that nothing clicks
    this.hush(); const a = this.app.audio, c = a.ctx, s = c.createBufferSource(), g = c.createGain(), t = c.currentTime + wait; s.buffer = this.v; s.connect(g); g.connect((a.parts && a.parts.teller) || a.roof || c.destination);
    g.gain.setValueAtTime(0, c.currentTime); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + 0.04); s.start(t, from, Math.max(0.05, this.long - from)); const run = this.run = { s, g, t }; this.from = from; this.app.music.under?.(0.3, 0.8);
    s.onended = () => { if (this.run !== run) return; this.run = null; this.from = this.long; this.app.music.under?.(1, 1.2); over && over(); };
  }
  hush() { const r = this.run; if (!r) return; this.from = this.pos; this.run = null; const t = this.app.audio.ctx.currentTime; r.g.gain.cancelScheduledValues(t); r.g.gain.setValueAtTime(t < r.t ? 0 : 1, t); r.g.gain.linearRampToValueAtTime(0, t + 0.04); try { r.s.stop(t + 0.06); } catch (e) { /* has ended by itself */ } }
  stop() { if (this.run) { this.hush(); this.app.music.under?.(1, 0.8); } }
  next() { const p = this.pos + 0.05; return (this.at || []).find((t) => t > p); } // the start of the next sentence
}

export class Story {
  constructor(app) {
    this.app = app; this.on = false; this.pics = new Map(); this.voices = new Map(); this.said = {}; this.still = matchMedia('(prefers-reduced-motion: reduce)');
    window.addEventListener('keydown', (e) => this.key(e), true); // before the keys of the match and of the menu
    window.addEventListener('resize', () => this.on && this.lay()); document.addEventListener('visibilitychange', () => this.on && this.hold(document.hidden));
  }
  // The list of stories; asked for once. A story that is not in it does not exist.
  list() { return (this.index ||= json(DIR + 'index.json').catch(() => ({}))); }
  async has(id) { return !!(await this.list())[id]; }
  key(e) {
    const t = this.telling, press = /^(Enter| )$/.test(e.key);
    if (!this.on) { // a sheet of the menu is read aloud
      if (!t || !t.on || !t.read || !means(e) || (e.key === 'Escape' && this.app.campmap?.on) || field() || (press && onButton()) || /^(Arrow|Page|Home|End)/.test(e.key)) return;
      e.preventDefault(); e.stopImmediatePropagation(); if (e.key === 'Escape') t.stop(); else t.jump(); return;
    }
    e.stopImmediatePropagation(); if (press && e.repeat) { e.preventDefault(); return; } if (!means(e) || (press && onButton())) return; e.preventDefault();
    if (e.key === 'Escape') this.end(); else if (e.key === 'ArrowLeft') this.turn(-1); else if (e.key === 'ArrowRight') this.turn(1); else this.forward();
  }

  build() {
    if (this.root) return;
    const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = stamped('css/story.css'); this.dressed = new Promise((ok) => { l.onload = l.onerror = ok; }); document.head.append(l);
    const r = this.root = document.createElement('div'); r.id = 'screen-story'; r.className = 'screen'; r.hidden = true; r.tabIndex = -1; r.setAttribute('role', 'dialog'); r.setAttribute('aria-label', 'Story'); const b = (what, name, title) => `<button type="button" data-do="${what}" title="${title}"><span>${name}</span></button>`;
    r.innerHTML = `<div class="table"><div class="leaf"></div><div class="drawing"></div><div class="told"><h2></h2><p class="line"></p><p class="words" aria-hidden="true"><span></span><span class="to-come"></span></p><p class="read" aria-live="polite"></p></div>${b('back', 'Leave', 'Leave the story')}${b('previous', 'Previous', 'The paragraph before')}${b('next', 'Next', 'The next paragraph')}${b('skip', 'Skip', 'Skip the whole story')}</div>`;
    const q = (s) => r.querySelector(s); this.table = q('.table'); this.sheet = q('.leaf'); this.plot = q('.drawing'); this.told = q('.told'); this.title = q('h2'); this.line = q('.line'); this.words = q('.words'); [this.written, this.coming] = this.words.children; this.aloud = q('.read'); this.dos = [...r.querySelectorAll('[data-do]')];
    r.addEventListener('click', (e) => { const k = e.target.closest('[data-do]')?.dataset.do; if (!k) this.forward(); else if (k === 'back') this.end('back'); else if (k === 'skip') this.end(); else this.turn(k === 'next' ? 1 : -1); });
    document.getElementById('app').append(r);
  }
  // The table fills the window; the sheet and the buttons are always in sight. Everything on it is placed by the numbers of page.json.
  lay() {
    const A = this.areas, [w, h] = A.size, W = this.root.clientWidth, H = this.root.clientHeight, B = A.buttons, l = A.sheet[0] - 0.012, r = A.sheet[2] + 0.012, t = A.sheet[1] - 0.025, b = Math.max(...B.map((q) => q[3])) + 0.03, k = Math.min(Math.max(W / w, H / h), W / ((r - l) * w), H / ((b - t) * h)), X = w * k, Y = h * k;
    const mid = (long, room, a, z) => (long <= room ? (room - long) / 2 : Math.min(0, Math.max(room - long, room / 2 - (a + z) / 2 * long))); Object.assign(this.table.style, { width: X + 'px', height: Y + 'px', left: mid(X, W, l, r) + 'px', top: mid(Y, H, t, b) + 'px' });
    const at = (e, q) => Object.assign(e.style, { left: q[0] * 100 + '%', top: q[1] * 100 + '%', width: (q[2] - q[0]) * 100 + '%', height: (q[3] - q[1]) * 100 + '%' }); at(this.sheet, A.sheet); at(this.plot, A.drawing); at(this.told, A.text); this.dos.forEach((e, i) => at(e, B[i])); this.table.style.setProperty('--u', X / 2560 + 'px'); this.fit();
  }
  fit() { // letters as large as the sheet allows; the lines are broken for the whole paragraph, so no word jumps
    for (let z = 40; z >= 22; z--) { this.told.style.setProperty('--z', z); if (this.told.scrollHeight <= this.told.clientHeight + 1) break; }
  }

  // ---- what is needed
  small() { return Math.max(innerWidth, innerHeight) * (devicePixelRatio || 1) < 1500; }
  pic(name) { // [the drawing, the order of its strokes]
    if (!name) return Promise.resolve(null);
    if (!this.pics.has(name)) this.pics.set(name, Promise.all([picture(`${DIR}${name}.webp`), this.still.matches ? null : picture(`${DIR}${name}_o.webp`).catch(() => null)]).catch(() => { this.pics.delete(name); return null; }));
    return this.pics.get(name);
  }
  ground() { // the table; without it the sheet stays plain
    return (this.laid ||= Promise.all([json(DIR + 'page.json').catch(() => null), picture(`${DIR}page${this.small() ? '_s' : ''}.webp`).catch(() => null)]).then(([a, i]) => { this.areas = { ...AREAS, ...(i && a) }; this.table.classList.toggle('bare', !i); if (i) { i.alt = ''; i.draggable = false; i.className = 'ground'; this.table.prepend(i); this.lamp(a); } }));
  }
  // The flames of the lamp, a ring of small pictures on black, and the light they throw. They are not waited for; without them the page is only still.
  lamp(a) {
    const over = (cls, img) => { const e = document.createElement('div'); e.className = cls; e.style.backgroundImage = `url("${img.src}")`; this.table.append(e); return e; }, F = a && a.flame; this.burn = null; this.shine = null;
    if (F) picture(DIR + 'flame.webp').then((i) => { const e = over('flame', i), [l, t, r, b] = F.box; Object.assign(e.style, { left: l * 100 + '%', top: t * 100 + '%', width: (r - l) * 100 + '%', height: (b - t) * 100 + '%', backgroundSize: `${F.columns * 100}% ${F.rows * 100}%`, backgroundPosition: '0% 0%' }); this.burn = { e, F, k: 0 }; }, () => {});
    if (a && a.glow) picture(DIR + 'glow.webp').then((i) => { this.shine = over('glow', i); }, () => {});
  }
  flicker(t) { // t in seconds
    if (this.still.matches) return; const b = this.burn; if (b) { const F = b.F, k = Math.floor(t * F.fps) % F.frames; if (k !== b.k) { b.k = k; b.e.style.backgroundPosition = `${(k % F.columns) / Math.max(1, F.columns - 1) * 100}% ${Math.floor(k / F.columns) / Math.max(1, F.rows - 1) * 100}%`; } }
    if (this.shine) this.shine.style.opacity = (0.05 + 0.022 * Math.sin(t * 2.3) + 0.016 * Math.sin(t * 5.9 + 1.3) + 0.012 * Math.sin(t * 11.7 + 0.4)).toFixed(3); // unequal waves: a flame, no pulse
  }
  there() { return (this.saying ||= json(VOICE + 'stories.json').then((q) => { this.said = q; }, () => {})); } // the voices there are; no other is asked for
  marks(name) { return this.there().then(() => (this.said[name] ? json(`${DIR}voice/${name}.json`).catch(() => null) : null)); }
  voice(name, a, b) { // a recording or a part of it, ready to be read; null: there is none, or the sound is off
    const s = this.app.audio; if (!s.ctx || s.muted) return Promise.resolve(null);
    if (!this.voices.has(name)) this.voices.set(name, this.there().then(() => { if (!this.said[name]) throw new Error(name); return Promise.all([fetch(stamped(`${VOICE}${name}.mp3`)).then((r) => { if (!r.ok) throw new Error(name); return r.arrayBuffer(); }).then((q) => new Promise((ok, no) => s.ctx.decodeAudioData(q, ok, no))), this.marks(name)]); }).catch(() => { this.voices.delete(name); return null; }));
    if (this.voices.size > 3) this.voices.delete(this.voices.keys().next().value); // the page being read, the next one and the one before: a minute of speech unpacked is 11 MB
    return this.voices.get(name).then((v) => v && new Reading(this.app, v[0], v[1], a, b));
  }

  // ---- the course of a story
  async play(ids, title = {}) {
    this.untell(); const list = await this.list(), have = ids.filter((id) => list[id]), made = list._pictures || []; if (!have.length || this.on) return false;
    this.build(); let told, marks; try { told = (await Promise.all([Promise.all(have.map((id) => json(`${DIR}${id}.json`))), this.dressed, this.ground()]))[0].flatMap((s, k) => s.pages.map((p, n) => ({ ...p, voice: p.voice || `${have[k]}_${n + 1}` }))); marks = await Promise.all(told.map((p) => this.marks(p.voice))); } catch (e) { return false; } // nothing is lost: the sheets of the menu tell the same
    this.parts = told.flatMap((p, n) => {
      const m = marks[n], q = paragraphs(p, m && m.t); if (!m) return q.map((x) => ({ ...x, voice: q.length === 1 ? p.voice : null })); let c = 0;
      return q.map((x) => { const k = x.text.reduce((a, s) => a + count(s), 0), to = m.s[x.to] ?? m.d, w = m.w && m.w.slice(c, c + k); c += k; return { ...x, voice: p.voice, a: m.s[x.from], b: to, s: m.s.slice(x.from, x.to), w: w && w.length === k ? w : null }; });
    });
    let last = null; for (const p of this.parts) { if (made.includes(p.picture)) last = p.picture; p.picture = last; } if (!last || this.on) return false; const first = this.parts.find((p) => p.picture).picture; for (const p of this.parts) p.picture ||= first; // a drawing that is not made yet: the one before it stays
    this.head = title.head || ''; this.on = true; this.n = -1; this.now = null; this.read = null; this.mark = null; this.held = this.started = this.ended = false; this.plot.textContent = ''; this.root.classList.remove('over'); this.title.textContent = title.title || this.head; this.line.textContent = title.line || ''; this.write('', ''); this.root.hidden = false; this.root.focus({ preventScroll: true }); this.lay();
    this.pic(first); this.after(title.title ? 1.8 : 0.4, () => this.open(0)); this.voice(this.parts[0].voice); this.timer = setInterval(() => { this.tick(); this.flicker(performance.now() / 1000); }, 33); if (document.hidden) this.hold(true);
    return new Promise((ok) => { this.done = ok; });
  }
  write(a, b) { this.written.textContent = a; this.coming.textContent = b; }
  after(s, then) { this.wait = { left: s, then }; this.beat = performance.now(); }
  async open(n) { // a paragraph: the old drawing goes, the new one is drawn, then the voice begins
    const p = this.parts[n], same = this.now && this.now.name === p.picture, mark = this.mark = {}; this.stopRead(); this.wait = null; this.ready = false; this.n = n; this.ended = false; this.root.classList.remove('over'); this.title.textContent = this.head || ''; this.line.textContent = ''; this.text = p.text.join(' '); this.write('', this.text); this.fit(); this.aloud.textContent = this.text; this.dos[1].disabled = n === 0;
    if (!same && this.now) { const g = this.now; this.now = null; g.over = true; g.box.animate([{ opacity: getComputedStyle(g.box).opacity }, { opacity: 0 }], { duration: GONE * 1000, fill: 'forwards', easing: 'ease-in' }).onfinish = () => g.box.remove(); }
    const [i, v] = await Promise.all([same ? null : this.pic(p.picture), this.voice(p.voice, p.a, p.b), new Promise((ok) => setTimeout(ok, same || !n ? 0 : GONE * 800))]); if (!this.on || this.mark !== mark) return;
    this.read = v; this.plan(p, v); if (i) this.draw(p.picture, i); this.ready = true; if (this.now) this.zoom(this.now); this.after(same ? 0.4 : LEAD, () => this.say(this.start));
    const q = this.parts[n + 1]; if (q) { this.pic(q.picture); this.voice(q.voice); } for (const k of [...this.pics.keys()]) if (k !== p.picture && !(q && q.picture === k)) this.pics.delete(k);
  }
  // When each word is written: with the voice, or at the pace of quiet reading.
  plan(p, v) {
    const words = this.text.split(' '); this.start = v && p.s ? p.a : 0; this.long = v ? v.long : 0; let c = 0, t = 0; this.at = []; this.when = [];
    if (v && p.w) { this.when = p.w; this.at = p.s; } else if (v) { const k = (this.long - this.start) / this.text.length; for (const w of words) { this.when.push(this.start + c * k); c += w.length + 1; } this.at = p.s || [this.start]; } else {
      for (const s of p.text) { this.at.push(t); for (const w of s.split(/\s+/)) { this.when.push(t); t += (1 / PACE) * (0.5 + w.length / 10); } t += 0.45; } this.long = t;
    }
    c = 0; this.first = words.map((w) => { const a = c; c += w.length + 1; return a; }); this.shown = -1;
  }
  letters(t) { // how many letters stand on the sheet at second t
    if (t >= this.long - 0.03) return this.text.length; let i = 0; while (i < this.when.length && this.when[i] <= t) i++; if (!i) return 0; i--;
    const l = (this.first[i + 1] ?? this.text.length) - this.first[i], room = (this.when[i + 1] ?? this.long) - this.when[i]; return this.first[i] + Math.min(l, Math.ceil(l * (t - this.when[i]) / Math.max(0.03, Math.min(room, l * LETTER))));
  }
  // A drawing appears as it was painted: stroke after stroke, the washes last. The order comes from the brush itself.
  draw(name, [img, order]) {
    const box = document.createElement('div'), e = img.cloneNode(), g = this.now = { name, box }; e.alt = ''; e.draggable = false; box.className = 'one'; box.append(e); this.plot.append(box);
    const fade = () => e.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 900, easing: 'ease-out' }); if (!order || this.still.matches) { fade(); return; }
    const w = order.naturalWidth, h = order.naturalHeight, c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true }); c.width = w; c.height = h; let when, ink; try { x.drawImage(order, 0, 0); const d = x.getImageData(0, 0, w, h).data; when = new Uint8Array(w * h); for (let i = 0; i < when.length; i++) when[i] = d[i * 4]; x.clearRect(0, 0, w, h); x.drawImage(img, 0, 0, w, h); ink = x.getImageData(0, 0, w, h); } catch (err) { fade(); return; }
    x.clearRect(0, 0, w, h); e.style.opacity = 0; box.append(c); const px = ink.data, lut = new Uint8Array(256); let t = 0, was = performance.now();
    const step = (now) => { // every step 256 numbers, then one look for each point
      if (g.over || !this.on) return; if (!this.held) t += Math.min(0.1, (now - was) / 1000); was = now; const k = t / DRAW * 1.12; for (let i = 0; i < 256; i++) { const q = Math.min(1, Math.max(0, (k - i / 255) / 0.12)); lut[i] = 255 * q * q * (3 - 2 * q); }
      for (let i = 0; i < when.length; i++) px[i * 4 + 3] = lut[when[i]]; x.putImageData(ink, 0, 0); if (t < DRAW) { requestAnimationFrame(step); return; }
      e.style.opacity = 1; e.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 400 }).onfinish = () => c.remove();
    };
    requestAnimationFrame(step);
  }
  zoom(g) { if (this.still.matches || g.zoom) return; g.zoom = g.box.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.045)' }], { duration: (LEAD + this.long - this.start + 8) * 1000, fill: 'both', easing: 'ease-out' }); if (this.held) g.zoom.pause(); }
  say(t) { this.wait = null; this.pos = t; this.beat = performance.now(); this.started = true; if (this.read && !this.held) this.read.play(t); this.tick(); } // reads this paragraph from second t on
  stopRead() { if (this.read) this.read.stop(); this.read = null; this.started = false; }
  tick() {
    const now = performance.now(), d = Math.min(0.25, (now - this.beat) / 1000); this.beat = now; if (!this.on || this.held) return;
    if (this.wait) { this.wait.left -= d; if (this.wait.left <= 0) { const w = this.wait; this.wait = null; w.then(); } return; }
    if (!this.started) return; this.pos = this.read ? this.read.pos : Math.min(this.long, this.pos + d);
    const k = this.letters(this.pos); if (k !== this.shown) { this.shown = k; this.write(this.text.slice(0, k), this.text.slice(k)); }
    if (this.pos >= this.long - 0.02) { this.started = false; this.after(TAIL, () => (this.n + 1 < this.parts.length ? this.open(this.n + 1) : this.rest())); }
  }
  rest() { this.stopRead(); this.wait = null; this.ended = true; this.write(this.text, ''); this.root.classList.add('over'); } // the last page stays until the player goes on
  forward() { // this sentence is finished, the voice goes to the next one, in this paragraph or in the next
    if (this.ended) { this.end(); return; } if (this.n < 0) { this.open(0); return; } if (!this.ready) return; // the paragraph is just being opened
    if (this.wait && !this.started && this.shown < 0) { this.say(this.start); return; } // before the first word: begin at once
    const t = this.started ? this.at.find((q) => q > this.pos + 0.05) : undefined; if (t !== undefined) this.say(t); else this.turn(1);
  }
  turn(by) { const n = this.n + by; if (this.ended && by > 0) this.end(); else if (n >= this.parts.length) this.rest(); else this.open(Math.max(0, n)); }
  hold(yes) { // nobody looks: the story waits
    if (yes === this.held) return; this.held = yes; const z = this.now && this.now.zoom; if (yes) { if (this.started && this.read) { this.pos = this.read.pos; this.read.stop(); } z?.pause(); } else { this.beat = performance.now(); z?.play(); if (this.started && this.read) this.read.play(Math.max(this.start, this.pos - 0.15)); }
  }
  end(how = true) {
    if (!this.on) return; this.on = false; this.mark = null; this.wait = null; clearInterval(this.timer); this.stopRead(); this.root.hidden = true; this.plot.textContent = ''; this.now = null; this.pics.clear(); this.voices.clear(); const d = this.done; this.done = null; d && d(how);
  }

  // ---- A sheet of the menu is read aloud: <name>.mp3, for example haldighati_story. A small button after the text stops the voice or begins it again; it is there only if there is a voice.
  // It begins by itself unless the player stopped it the last time, and is fetched only then. Any key or a touch on the text goes on to the next sentence. tell(null) ends it: the sheet is left.
  async tell(after, name, quiet) { // quiet: only the button, the voice waits until it is asked for
    this.untell(); if (!after || !name) return; const mark = this.telling = {}, a = this.app.audio; await this.there(); if (this.telling !== mark || !this.said[name]) return;
    const b = this.teller = document.createElement('button'); b.type = 'button'; b.className = 'plain teller'; after.after(b);
    const show = (on) => { b.textContent = on ? 'Stop the voice' : 'Listen'; }, keep = (v) => { try { localStorage.setItem(TELLER, v); } catch (e) { /* storage unavailable */ } }; let wish = 0;
    const stop = mark.stop = () => { wish++; mark.read?.stop(); mark.read = null; mark.on = false; show(false); };
    const go = async () => { const w = ++wish; mark.on = true; show(true); const v = await this.voice(name); if (w !== wish || this.telling !== mark) return; if (!v || a.muted) { mark.on = false; show(false); return; } mark.read = v; v.play(0, 0.5, stop); };
    mark.jump = () => { const t = mark.read.next(); if (t === undefined) stop(); else mark.read.play(t, 0.03, stop); };
    b.onclick = () => { if (mark.on) { keep('0'); stop(); return; } keep('1'); a.start(); if (a.ctx && !a.muted) go(); };
    const sheet = after.matches('button') ? document.getElementById('start-lede') : after, touch = () => { if (mark.on && mark.read && !String(getSelection())) mark.jump(); }; sheet.addEventListener('click', touch); mark.leave = () => sheet.removeEventListener('click', touch); // on the first sheet the button stands beside Controls, not under the text
    show(false); let on = true; try { on = localStorage.getItem(TELLER) !== '0'; } catch (e) { /* storage unavailable */ }
    if (on && !quiet && a.ctx && a.ctx.state === 'running' && !a.muted) go();
  }
  untell() { const t = this.telling; this.telling = null; if (t) { if (t.stop && t.on) t.stop(); t.leave?.(); } if (this.teller) { this.teller.remove(); this.teller = null; } }
}
