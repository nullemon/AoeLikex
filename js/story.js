// The story after a chapter: a painted story box of carved wood, as the storytellers of Mewar carried them from door to door. Its doors open on a small stage with real
// depth: every board stands at its own distance, so that the view can move past them. Between two scenes the doors close and open again.
//
//   await story.play(['haldighati'], { title, line })   shows the pages of assets/story/<id>.json; resolves when the box is closed or skipped. Without pages it resolves at once.
//   assets/story/index.json         the stories there are: { "haldighati": 4, ..., "_scenes": ["haldighati_1", ...] }   (number of pages; the scenes that have been made)
//   assets/story/<id>.json          { "pages": [{ "picture": "haldighati_1", "text": "...", "voice": "optional file" }] }
//   assets/story/<picture>/         scene.json, its boards and figures as webp, and half as large ones under s/ for small screens (made by tools/blender/story_box.py)
//   assets/voice/stories/<id>_<n>.mp3   the narrator, page 1, 2, ... No file: silence, and time to read.
// Nothing is fetched before a story is wanted.
import { stamped } from './fresh.js';
const DIR = 'assets/story/', VOICE = 'assets/voice/stories/', WORDS = 'aoi-story-words', TELLER = 'aoi-teller';
const smooth = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const soft = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * t * (t * (6 * t - 15) + 10); };
const mix = (a, b, t) => a + (b - a) * t;
const TURN = 1.5, LEAD = 1.1, TAIL = 1.5, PACE = 2.5; // seconds for the doors; from open doors to the first word; after the last word; words read in a second

// Text in pieces of one or two lines, cut where a sentence or a part of it ends.
export function pieces(text, most = 135) {
  const parts = text.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim().match(/[^.!?;:]+[.!?;:]+["’”)]*\s*|[^.!?;:]+$/g) || [], out = [];
  for (let p of parts) {
    p = p.trim(); const last = out[out.length - 1];
    if (last && last.length + p.length < most * 0.95) { out[out.length - 1] = last + ' ' + p; continue; }
    while (p.length > most) { let k = p.lastIndexOf(', ', most); if (k < most * 0.4) k = p.lastIndexOf(' ', most); out.push(p.slice(0, k + 1).trim()); p = p.slice(k + 1).trim(); }
    if (p) out.push(p);
  }
  return out;
}
// The second at which each piece begins. With at (the narrator's own times, where each sentence starts) the words keep pace with the voice; otherwise by their length.
export function times(parts, long, at) {
  const text = parts.join(' '), starts = [0]; for (const m of text.matchAll(/[.!?]+["’”)]*\s+/g)) starts.push(m.index + m[0].length);
  const X = at && at.length === starts.length ? [...starts, text.length] : [0, text.length], Y = X.length > 2 ? [...at, long] : [0, long]; let c = 0;
  return parts.map((p) => { let i = 0; while (i < X.length - 2 && c >= X[i + 1]) i++; const t = Y[i] + (Y[i + 1] - Y[i]) * (c - X[i]) / ((X[i + 1] - X[i]) || 1); c += p.length + 1; return t; });
}
export const readingTime = (text) => Math.max(5, text.split(/\s+/).length / PACE + 1.5);

const picture = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => ok(i), () => ok(i)) : ok(i)); i.onerror = () => no(new Error(src)); i.src = stamped(src); });
const json = (src) => fetch(stamped(src)).then((r) => { if (!r.ok) throw new Error(src); return r.json(); });

export class Story {
  constructor(app) {
    this.app = app; this.on = false; this.scenes = new Map(); this.voices = new Map();
    this.words = true; try { this.words = localStorage.getItem(WORDS) !== '0'; } catch (e) { /* storage unavailable */ }
    this.still = matchMedia('(prefers-reduced-motion: reduce)');
  }
  // The list of stories; asked for once. A story that is not in it does not exist.
  list() { return (this.index ||= json(DIR + 'index.json').catch(() => ({}))); }
  async has(id) { return !!(await this.list())[id]; }

  build() {
    if (this.root) return;
    const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = stamped('css/story.css'); this.dressed = new Promise((ok) => { l.onload = l.onerror = ok; }); document.head.append(l);
    const r = this.root = document.createElement('div'); r.id = 'screen-story'; r.className = 'screen'; r.hidden = true; r.setAttribute('role', 'dialog'); r.setAttribute('aria-label', 'Story');
    r.innerHTML = '<canvas aria-hidden="true"></canvas><div class="head"><h2></h2><p></p></div><div class="foot"><p class="words" aria-live="polite"></p>' +
      '<div class="keys"><button type="button" class="plain" data-do="back">Back</button><button type="button" class="plain" data-do="again">Repeat</button><button type="button" class="plain" data-do="on">Next</button>' +
      '<button type="button" class="plain" data-do="words"></button><button type="button" class="plain" data-do="skip">Skip</button></div></div>';
    this.canvas = r.querySelector('canvas'); this.cx = this.canvas.getContext('2d', { alpha: false }); this.head = r.querySelector('.head'); this.line = r.querySelector('.words');
    for (const b of r.querySelectorAll('[data-do]')) b.onclick = () => this.act(b.dataset.do);
    document.getElementById('app').append(r); this.showWords();
    window.addEventListener('keydown', (e) => { // before the keys of the match
      if (!this.on) return;
      const k = { ArrowLeft: 'back', ArrowRight: 'on', Escape: 'skip', r: 'again', R: 'again', c: 'words', C: 'words' }[e.key]; e.stopImmediatePropagation();
      if (k) { e.preventDefault(); this.act(k); }
    }, true);
    window.addEventListener('resize', () => { if (this.on) this.measure(); });
  }
  act(what) {
    if (what === 'words') { this.words = !this.words; try { localStorage.setItem(WORDS, this.words ? '1' : '0'); } catch (e) { /* storage unavailable */ } this.showWords(); return; }
    if (what === 'skip') { this.end(); return; }
    if (this.go) return; // the doors are moving already
    if (what === 'again') this.begin();
    else if (what === 'on') this.turnTo(this.n + 1);
    else this.turnTo(this.now() - this.t0 > 3 ? this.n : Math.max(0, this.n - 1)); // like on a player of songs: first to the beginning of this page
  }
  showWords() { const b = this.root.querySelector('[data-do="words"]'); b.textContent = this.words ? 'Words: on' : 'Words: off'; b.setAttribute('aria-pressed', this.words); this.root.classList.toggle('mute', !this.words); }

  // ---- what is needed
  small() { return Math.max(innerWidth, innerHeight) * (devicePixelRatio || 1) < 1400 || Math.min(innerWidth, innerHeight) < 500; }
  scene(name) { // the boards of one scene
    if (!name) return Promise.resolve(null);
    if (!this.scenes.has(name)) this.scenes.set(name, (async () => {
      const dir = `${DIR}${name}/`, s = await json(dir + 'scene.json'), from = this.small() ? dir + 's/' : dir;
      const all = [...(s.boards || []), ...(s.actors || [])];
      await Promise.all(all.flatMap((b) => [picture(from + b.src).then((i) => { b.img = i; }), b.glow && picture(from + b.glow).then((i) => { b.lit = i; }, () => { b.glow = null; })]));
      s.play = [...all, ...(s.lamps || []).map((l) => ({ z: l[3], lamp: l }))].sort((a, b) => b.z - a.z); return s;
    })().catch(() => { this.scenes.delete(name); return null; }));
    return this.scenes.get(name);
  }
  voice(id, n, page) {
    const a = this.app.audio; if (!a.ctx || a.muted) return Promise.resolve(null);
    const file = VOICE + (page.voice || `${id}_${n + 1}.mp3`);
    this.said ||= {}; this.saying ||= json(VOICE + 'stories.json').then((q) => { this.said = q; }, () => {}); // the voices there are; no other is asked for
    if (!this.voices.has(file)) this.voices.set(file, this.saying.then(() => (page.voice || this.said[`${id}_${n + 1}`] ? fetch(stamped(file)) : { ok: false })).then((r) => { if (!r.ok) throw new Error(file); return r.arrayBuffer(); }).then((b) => new Promise((ok, no) => a.ctx.decodeAudioData(b, ok, no))).catch(() => { this.voices.delete(file); return null; }));
    if (this.voices.size > 3) this.voices.delete(this.voices.keys().next().value); // the page being read, the next one and the one before: a minute of speech unpacked is 11 MB
    return this.voices.get(file);
  }
  // A sheet of the menu is read aloud: <name>.mp3, for example haldighati_story. A small button after the text stops the voice or begins it again; it is there only if there is a voice.
  // It begins by itself unless the player stopped it the last time, and is fetched only then. tell(null) ends it: the sheet is left.
  async tell(after, name) {
    this.untell(); if (!after || !name) return; const mark = this.telling = {}, a = this.app.audio;
    this.said ||= {}; await (this.saying ||= json(VOICE + 'stories.json').then((q) => { this.said = q; }, () => {})); if (this.telling !== mark || !this.said[name]) return;
    const b = this.teller = document.createElement('button'); b.type = 'button'; b.className = 'plain teller'; after.after(b);
    const show = (on) => { b.textContent = on ? 'Stop the voice' : 'Listen'; }, keep = (v) => { try { localStorage.setItem(TELLER, v); } catch (e) { /* storage unavailable */ } }; let wish = 0;
    const stop = () => { wish++; if (mark.v) { const { s, g } = mark.v, t = a.ctx.currentTime; mark.v = null; g.gain.setTargetAtTime(0, t, 0.05); try { s.stop(t + 0.3); } catch (e) { /* has ended by itself */ } this.app.music.under?.(1, 0.8); } mark.on = false; show(false); };
    const go = async () => {
      const w = ++wish; mark.on = true; show(true); let v = null; try { const r = await fetch(stamped(`${VOICE}${name}.mp3`)); v = r.ok && await new Promise(async (ok, no) => a.ctx.decodeAudioData(await r.arrayBuffer(), ok, no)); } catch (e) { /* no voice today */ }
      if (w !== wish || this.telling !== mark) return; if (!v || a.muted) { mark.on = false; show(false); return; }
      const s = a.ctx.createBufferSource(), g = a.ctx.createGain(); s.buffer = v; s.connect(g); g.connect((a.parts && a.parts.teller) || a.roof || a.ctx.destination); s.start(a.ctx.currentTime + 0.5); mark.v = { s, g }; this.app.music.under?.(0.3, 0.8); s.onended = () => { if (mark.v && mark.v.s === s) stop(); };
    };
    mark.stop = stop; b.onclick = () => { if (mark.on) { keep('0'); stop(); return; } keep('1'); a.start(); if (a.ctx && !a.muted) go(); };
    show(false); let on = true; try { on = localStorage.getItem(TELLER) !== '0'; } catch (e) { /* storage unavailable */ }
    if (on && a.ctx && a.ctx.state === 'running' && !a.muted) go();
  }
  untell() { const t = this.telling; this.telling = null; if (t && t.stop && t.on) t.stop(); if (this.teller) { this.teller.remove(); this.teller = null; } }
  need(n) { const p = this.pages[n]; if (!p) return Promise.resolve([null, null]); return Promise.all([this.scene(p.picture), this.voice(p.id, p.n, p)]); }

  // ---- the course of a story
  async play(ids, title = {}) {
    this.untell(); const list = await this.list(), have = ids.filter((id) => list[id]); if (!have.length || this.on) return false;
    this.build();
    let told; try { [this.box, told] = await Promise.all([this.box || this.boards(), Promise.all(have.map((id) => json(`${DIR}${id}.json`))), this.dressed]); } catch (e) { return false; } // nothing is lost: the end sheet tells the same
    this.pages = told.flatMap((s, k) => s.pages.map((p, n) => ({ ...p, id: have[k], n }))); if (!this.pages.length) return false;
    const made = list._scenes; if (made) { let last = this.pages.map((p) => p.picture).find((q) => made.includes(q)) || null; for (const p of this.pages) last = p.picture = made.includes(p.picture) ? p.picture : last; } // a scene that is not made yet: the one before it stays open
    this.on = true; this.n = -1; this.door = 0; this.go = null; this.view = null; this.clock = 0; this.last = 0; this.root.hidden = false; this.measure();
    this.head.querySelector('h2').textContent = title.title || ''; this.head.querySelector('p').textContent = title.line || ''; this.head.classList.toggle('off', !title.title); this.line.textContent = '';
    this.root.querySelector('[data-do="on"]').focus({ focusVisible: false });
    this.next = this.need(0); const first = this.clock + (title.title ? 4.5 : 0.8); this.wait = { until: first, then: () => this.turnTo(0) };
    requestAnimationFrame((t) => this.frame(t));
    return new Promise((ok) => { this.done = ok; });
  }
  boards() { const d = DIR + (this.small() ? 'box/s/' : 'box/'); return json(DIR + 'box/scene.json').then(async (s) => { await Promise.all(['frame', 'left', 'right', 'inner'].map((k) => picture(d + k + '.webp').then((i) => { s[k] = i; }))); return s; }); }
  now() { return this.clock; }
  turnTo(n) { // the doors close over the old scene and open on the new one
    if (this.go) return; this.hushVoice(); this.wait = null; this.line.textContent = '';
    if (n >= this.pages.length) { this.go = { from: this.door, to: 0, t: this.clock, then: () => this.end() }; return; }
    const swap = async () => {
      const [s] = await this.need(n); if (!this.on) return;
      const old = this.pages[this.n], p = this.pages[n]; this.n = n; this.view = s || this.view; this.s0 = this.clock; this.head.classList.add('off');
      if (old && old.picture !== p.picture) for (const k of [...this.scenes.keys()]) if (k !== p.picture && !(this.pages[n + 1] && this.pages[n + 1].picture === k)) this.scenes.delete(k); // small telephones have little room
      this.go = { from: 0, to: 1, t: this.clock, then: () => this.begin() }; this.need(n + 1);
    };
    const same = this.n >= 0 && this.pages[n].picture === this.pages[this.n].picture && n !== this.n; // the next page of the same scene: the doors stay open
    if (same) { this.n = n; this.begin(); this.need(n + 1); return; }
    this.go = { from: this.door, to: 0, t: this.clock, then: () => { this.go = { from: 0, to: 0, t: this.clock, hold: true }; swap(); } };
    if (!this.door) { this.go.then(); }
  }
  async begin() { // a page is read
    const n = this.n, p = this.pages[n]; this.hushVoice(); this.go = null; this.t0 = this.clock; this.long = readingTime(p.text); this.parts = pieces(p.text); this.from = times(this.parts, this.long); this.line.textContent = ''; this.speaking = null; this.s0 = this.clock;
    const mark = this.mark = {}, v = await this.voice(p.id, p.n, p); if (!this.on || this.mark !== mark) return;
    this.t0 = this.clock;
    if (v && this.app.audio.ctx && !this.app.audio.muted) {
      const c = this.app.audio.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = v; s.connect(g); g.connect((this.app.audio.parts && this.app.audio.parts.teller) || this.app.audio.roof || c.destination); s.start(c.currentTime + LEAD); this.long = v.duration; this.from = times(this.parts, this.long, (this.said[`${p.id}_${p.n + 1}`] || {}).at); this.speaking = { s, g };
      this.app.music.under?.(0.3, LEAD);
      s.onended = () => { if (this.speaking && this.speaking.s === s) this.app.music.under?.(1, 1.2); };
    }
  }
  hushVoice() {
    const v = this.speaking; this.mark = null; this.speaking = null; if (!v) return;
    const t = this.app.audio.ctx.currentTime; v.g.gain.setTargetAtTime(0, t, 0.06); try { v.s.stop(t + 0.4); } catch (e) { /* has ended by itself */ } this.app.music.under?.(1, 0.8);
  }
  end() {
    if (!this.on) return; this.hushVoice(); this.on = false; this.root.hidden = true; this.scenes.clear(); this.voices.clear(); this.view = null; this.canvas.width = this.canvas.height = 2; this.done(true);
  }

  // ---- drawing
  measure() { const d = Math.min(this.small() ? 2 : 1.5, devicePixelRatio || 1), w = this.root.clientWidth, h = this.root.clientHeight; this.canvas.width = Math.round(w * d); this.canvas.height = Math.round(h * d); this.w = this.canvas.width; this.h = this.canvas.height;
    this.tall = h > w; this.root.classList.toggle('tall', this.tall); const f = this.root.querySelector('.foot'); this.below = 0; f.style.height = 'auto'; if (this.tall) this.below = (f.offsetHeight + 14) * d;
    const { k, cy } = this.place(), o = this.box.open[3]; if (this.tall) { f.style.top = `${(cy + k * this.box.keep[3]) / d + 14}px`; return; } // held upright: words and buttons have their own place below the box
    f.style.top = `${(cy + k * (o + 0.36)) / d}px`; f.style.height = `${k * (this.box.keep[3] - o - 0.5) / d}px`; } // else they stand on the plain front of the foot
  frame(now) {
    if (!this.on) return; requestAnimationFrame((t) => this.frame(t));
    const dt = this.last ? Math.min(0.1, (now - this.last) / 1000) : 0; this.last = now; this.clock += dt;
    if (this.go && !this.go.hold) { const g = this.go, u = (this.clock - g.t) / (this.still.matches ? 0.4 : TURN); this.door = mix(g.from, g.to, soft(u)); if (u >= 1) { this.door = g.to; this.go = null; g.then(); } }
    if (this.wait && this.clock > this.wait.until) { const w = this.wait; this.wait = null; w.then(); }
    if (!this.go && !this.wait && this.n >= 0 && this.mark) {
      const t = this.clock - this.t0 - LEAD; let k = 0; while (k < this.parts.length - 1 && t >= this.from[k + 1]) k++;
      const text = t < -0.15 ? '' : this.parts[k]; if (this.line.textContent !== text) this.line.textContent = text;
      if (t > this.long + TAIL) this.turnTo(this.n + 1);
    }
    this.draw();
  }
  // The box is laid so that its opening always fits; on wide screens more of its doors and of the room is seen, on narrow ones less.
  place() {
    const b = this.box, [x0, y0, x1, y1] = this.tall ? [-7.9, b.keep[1], 7.9, b.keep[3]] : b.keep, H = this.h - (this.tall ? this.below : 0), k = Math.min(this.w / (x1 - x0), H / (y1 - y0)); // k: screen pixels for one unit, seen at the front of the box
    return { k, cx: this.w / 2 - k * (x0 + x1) / 2, cy: H / 2 - k * (y0 + y1) / 2 };
  }
  draw() {
    const c = this.cx, b = this.box, { k, cx, cy } = this.place(), D = b.D, S = this.view, t = this.clock - (this.s0 || 0);
    const cam = [0, 0, 0]; if (S && !this.still.matches) { const p = S.cam || [[0, 0, 0, 0]], long = Math.max(8, (this.long || 10) + LEAD + TAIL), u = Math.min(1, t / long); let i = 0; while (i < p.length - 2 && u > p[i + 1][0]) i++; const a = p[i], e = p[i + 1] || a, v = smooth((u - a[0]) / ((e[0] - a[0]) || 1)); for (let q = 0; q < 3; q++) cam[q] = mix(a[q + 1], e[q + 1], v); }
    // a thing at x, y (units, y down), z behind the front of the box, as seen by an eye at cam, D before the front
    const at = (x, y, z) => { const s = D / (D + z - cam[2]); return [cx + k * (cam[0] + (x - cam[0]) * s), cy + k * (cam[1] + (y - cam[1]) * s), k * s]; }; // the front of the box stays where it is
    const front = (x, y, z) => { const s = D / (D + z); return [cx + k * x * s, cy + k * y * s, k * s]; };
    const lay = (img, r, z, dx = 0, dy = 0) => { const [x, y, s] = at(r[0] + dx, r[1] + dy, z); c.drawImage(img, x, y, (r[2] - r[0]) * s, (r[3] - r[1]) * s); };
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.imageSmoothingQuality = 'high'; c.fillStyle = b.room || '#0b0705'; c.fillRect(0, 0, this.w, this.h);
    const o = b.open, [ox, oy] = front(o[0], o[1], 0), [ex, ey] = front(o[2], o[3], 0);
    if (S && this.door > 0.001) {
      c.save(); c.beginPath(); c.rect(ox - k * 0.3, oy - k * 0.3, ex - ox + k * 0.6, ey - oy + k * 0.6); c.clip();
      for (const p of S.play) p.lamp ? this.lamp(p.lamp, at, p.z) : this.board(p, t, lay, at, S);
      this.dust(S, t, at); c.restore();
      const shade = 1 - smooth(this.door * 1.6); if (shade > 0) { c.fillStyle = `rgba(6,3,2,${shade * 0.85})`; c.fillRect(ox - k, oy - k, ex - ox + 2 * k, ey - oy + 2 * k); }
    }
    { const f = b.frameAt, [x, y] = front(f[0], f[1], 0); c.drawImage(b.frame, x, y, (f[2] - f[0]) * k, (f[3] - f[1]) * k); }
    for (const l of b.lamps || []) this.lamp(l, front);
    this.wing(b, -1, front); this.wing(b, 1, front);
  }
  flicker(t, seed = 0) { return 0.86 + 0.09 * Math.sin(t * 9.1 + seed) + 0.06 * Math.sin(t * 14.7 + seed * 2.3) + 0.05 * Math.sin(t * 23.3 + seed * 1.7); }
  board(p, t, lay, at, S) {
    const c = this.cx, quiet = this.still.matches; let dx = p.x || 0, dy = p.y || 0;
    if (p.bolt) { // lightning: seen for a moment only, once in so many seconds
      const q = quiet ? 0.1 : (t + (p.bolt[1] || 0)) % p.bolt[0], a = q < 0.12 ? 1 : q < 0.2 ? 0.25 : q < 0.5 ? 0.9 * (0.5 - q) / 0.3 : 0; if (a <= 0) return;
      c.globalAlpha = a; lay(p.img, p.at, p.z, dx, dy); c.globalAlpha = 1; if (!quiet) { c.globalCompositeOperation = 'lighter'; c.fillStyle = `rgba(150,170,220,${0.22 * a})`; c.fillRect(0, 0, this.w, this.h); c.globalCompositeOperation = 'source-over'; } return;
    }
    if (p.go && !quiet) { dx += p.go[0] * t; dy += p.go[1] * t; }
    if (p.bob && !quiet) dy += p.bob[0] * Math.sin(t * p.bob[1] + (p.bob[2] || 0));
    if (p.cols) { // a figure that moves: its phases stand in rows in one picture
      const n = p.frames, o = p.order, m = o ? o.length : n, f = quiet ? 0 : Math.floor(t * p.fps + (p.phase || 0) * m), j = ((f % m) + m) % m, i = o ? o[j] : j, w = p.img.width / p.cols, h = p.img.height / Math.ceil(n / p.cols), sx = (i % p.cols) * w, sy = Math.floor(i / p.cols) * h, r = p.at;
      if (p.round) { const span = p.round[1] - p.round[0]; dx = p.round[0] + ((((dx - p.round[0]) % span) + span) % span); }
      const [x, y, s] = at(r[0] + dx, r[1] + dy, p.z); c.drawImage(p.img, sx, sy, w, h, x, y, (r[2] - r[0]) * s, (r[3] - r[1]) * s); return;
    }
    if (p.tile) { // a long board on rollers that passes by without an end
      const w = p.at[2] - p.at[0]; dx = ((dx % w) + w) % w; for (let q = dx - 2 * w; q < 2 * w; q += w) { const [x, , s] = at(p.at[0] + q, 0, p.z); if (x < this.w && x + w * s > 0) lay(p.img, p.at, p.z, q, dy); } return;
    }
    const [px, py] = p.pivot ? at(p.pivot[0] + dx, p.pivot[1] + dy, p.z) : [0, 0], turn = p.sway && !quiet ? p.sway[0] * Math.sin(t * p.sway[1] + (p.sway[2] || 0)) * Math.PI / 180 : 0;
    if (turn) { c.save(); c.translate(px, py); c.rotate(turn); c.translate(-px, -py); }
    lay(p.img, p.at, p.z, dx, dy);
    if (p.lit) { c.globalCompositeOperation = 'lighter'; c.globalAlpha = Math.min(1, (p.bright || 1) * (quiet ? 0.9 : this.flicker(t, p.seed || 0))); lay(p.lit, p.at, p.z, dx, dy); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; }
    if (turn) c.restore();
  }
  // The glow of an oil lamp; its flame is in the picture.
  lamp(l, at, z = 0) { // l: x, y, how far it shines, depth
    const c = this.cx, [x, y, k] = at(l[0], l[1], z), f = this.still.matches ? 0.9 : this.flicker(this.clock, l[0]), r = l[2] * k * (0.94 + 0.08 * f), g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, `rgba(255,170,70,${0.42 * f})`); g.addColorStop(0.25, `rgba(255,130,40,${0.16 * f})`); g.addColorStop(1, 'rgba(255,110,30,0)'); c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.globalCompositeOperation = 'source-over';
  }
  // Motes in the light between the boards.
  dust(S, t, at) {
    const d = S.dust; if (!d || this.still.matches) return; const c = this.cx, o = this.box.open;
    for (let i = 0; i < d.n; i++) {
      const a = (i * 0.618034) % 1, b = (i * 0.754878) % 1, q = (i * 0.569841) % 1, z = d.z[0] + (d.z[1] - d.z[0]) * q, sp = 0.4 + 0.9 * ((i * 0.38197) % 1);
      const X = o[0] - 1 + (((a * (o[2] - o[0] + 2) + d.go[0] * t * sp + 0.25 * Math.sin(t * 0.5 + i)) % (o[2] - o[0] + 2)) + (o[2] - o[0] + 2)) % (o[2] - o[0] + 2), H = d.y[1] - d.y[0], Y = d.y[0] + (((b * H + d.go[1] * t * sp + 0.15 * Math.sin(t * 0.7 + i * 2)) % H) + H) % H;
      if (d.rain) { const [x0, y0] = at(X, Y, z), [x1, y1] = at(X + d.go[0] * 0.05, Y + d.go[1] * 0.05, z); c.globalAlpha = d.a * (0.4 + 0.6 * q); c.strokeStyle = d.c; c.lineWidth = Math.max(0.7, at(1, 0, z)[2] * d.r); c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); continue; } // falling water: a short stroke along its way
      const [x, y, s] = at(X, Y, z), r = s * d.r * (0.5 + 0.8 * q); c.globalAlpha = d.a * (0.45 + 0.55 * Math.sin(t * 0.8 + i * 1.7) ** 2) * Math.min(1, (Y - d.y[0]) * 2, (d.y[1] - Y) * 2); c.fillStyle = d.c; c.beginPath(); c.arc(x, y, Math.max(0.6, r), 0, 7); c.fill();
    }
    c.globalAlpha = 1;
  }
  // One leaf of the doors, turning on its hinge: cut into narrow strips, each drawn as high as its distance asks for.
  wing(b, side, at) {
    const c = this.cx, o = b.open, w = (o[2] - o[0]) / 2, hinge = side < 0 ? o[0] : o[2], a = this.door * b.swing * Math.PI / 180, cos = Math.cos(a), sin = Math.sin(a), out = side < 0 ? b.left : b.right;
    const pt = (u, y) => at(hinge - side * u * cos, y, -u * sin); // u: from the hinge towards the free edge
    const N = Math.max(12, Math.ceil(Math.abs(pt(w, 0)[0] - pt(0, 0)[0]) / 5)), face = (pt(w, 0)[0] - pt(0, 0)[0]) * -side > 0 ? out : b.inner, l = 0.35 + 0.65 * Math.abs(Math.cos(a * 0.93)), inside = face === b.inner;
    for (let i = 0; i < N; i++) {
      const u0 = i / N * w, u1 = (i + 1) / N * w, [x0, t0] = pt(u0, o[1]), [x1, t1] = pt(u1, o[1]), b0 = pt(u0, o[3])[1], b1 = pt(u1, o[3])[1], W = face.width / N;
      const sx = ((side < 0) !== inside ? i : N - 1 - i) * W; // outside, the hinge is at the left end of the left leaf and at the right end of the right one; inside the other way round
      c.drawImage(face, sx, 0, W, face.height, Math.min(x0, x1) - 0.5, (t0 + t1) / 2, Math.abs(x1 - x0) + 1, (b0 + b1 - t0 - t1) / 2);
    }
    if (l < 0.995) { const [x0, t0] = pt(0, o[1]), [x1, t1] = pt(w, o[1]), b0 = pt(0, o[3])[1], b1 = pt(w, o[3])[1]; c.fillStyle = `rgba(8,3,1,${(1 - l) * 0.9})`; c.beginPath(); c.moveTo(x0, t0); c.lineTo(x1, t1); c.lineTo(x1, b1); c.lineTo(x0, b0); c.fill(); }
  }
}
