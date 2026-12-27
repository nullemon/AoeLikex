// The picture behind the start screen: a carved pavilion high above the river city at evening. One still picture; over it lie small windows in which something moves: the river with its boats,
// the hanging lamp, the lamp on the table. All windows are cut out of one short film without sound (tools/pack_start.py), so nothing can drift apart. Now and then egrets cross the sky.
//   const v = new StartView(host);   puts itself behind everything else in host
//   await v.ready();                 the picture is there and stands still; never fails, may be asked again
//   v.begin();                       it starts to move; may be asked again
//   v.stop();                        still again, and the film is given back (a match begins)
// Nothing moves while the page or the host is out of sight, when the system asks for less movement, or when the browser is told to save data. Then the film is not even loaded.
import { stamped, freshJson } from './fresh.js';
const AT = 'assets/start/', STYLE = `
.startview{position:absolute;inset:0;overflow:hidden;z-index:-1;pointer-events:none;container-type:size;background:#2a1a12}
.startview>div{position:absolute;left:50%;top:50%;translate:-50% -50%;width:max(100cqw,100cqh*var(--ar));aspect-ratio:var(--ar)}
.startview img,.startview canvas{position:absolute;display:block} .startview img,.startview .birds{left:0;top:0;width:100%;height:100%}
.startview canvas{opacity:0;transition:opacity .8s} .startview.moves canvas{opacity:1}
.startview .part{--e:linear-gradient(90deg,#0000,#000 3%,#000 97%,#0000),linear-gradient(#0000,#000 3%,#000 97%,#0000);-webkit-mask:var(--e);-webkit-mask-composite:source-in;mask:var(--e);mask-composite:intersect}
.startview .diya{--e:linear-gradient(90deg,#0000 0%,#0002 8.5%,#0008 17%,#000e 25.5%,#000f 34%,#000f 66%,#000e 74.5%,#0008 83%,#0002 91.5%,#0000 100%),linear-gradient(#0000 0%,#0002 6.5%,#0008 13%,#000e 19.5%,#000f 26%,#000f 70%,#000e 77.5%,#0008 85%,#0002 92.5%,#0000 100%)}
.startview .lamps{--e:linear-gradient(90deg,#0000 0%,#0002 3.5%,#0008 7%,#000e 10.5%,#000f 14%,#000f 87%,#000e 90.2%,#0008 93.5%,#0002 96.7%,#0000 100%),linear-gradient(#0000 0%,#0002 11%,#0008 22%,#000e 33%,#000f 42%,#000f 86%,#000e 89.5%,#0008 93%,#0002 96.5%,#0000 100%)} /* the light of a flame flickers as far as its window goes: it has to die away before the edge, or the window shows as a box */
.startview video{position:absolute;width:2px;height:2px;left:0;top:0;opacity:.01}`;
const picture = async (url) => { const i = new Image(); i.src = stamped(url); await i.decode(); return i; };
const within = (p, ms) => Promise.race([p, new Promise((ok) => setTimeout(ok, ms))]);

// Egrets on their way home: a loose line that comes past every half minute or so. Each keeps its own beat and its own small ups and downs, and glides between the strokes.
class Birds {
  constructor(strip, sky, canvas, tall) {
    this.strip = strip; this.sky = sky; this.c = canvas; this.tall = tall; this.w = strip.naturalHeight; this.n = Math.round(strip.naturalWidth / this.w); // square pictures in a row
    canvas.width = sky.naturalWidth; canvas.height = sky.naturalHeight; this.g = canvas.getContext('2d'); this.t = 0; this.flock = null; this.next = 5; this.empty = true;
  }
  rise() {
    const r = Math.random, side = r() < 0.7 ? 1 : -1, far = r(), size = (this.tall ? 0.034 : 0.017) * (0.65 + 0.6 * far);
    this.flock = { side, size, speed: (this.tall ? 0.052 : 0.028) * (0.7 + 0.5 * far), y: this.tall ? 0.2 + 0.1 * r() : 0.26 + 0.09 * r(), slope: -0.02 - 0.03 * r(), from: this.t,
      all: Array.from({ length: 4 + Math.floor(r() * 5) }, (_, i) => ({ dx: i * size * (0.95 + 0.5 * r()), dy: i * size * (0.2 + 0.24 * r()) * (i % 3 ? 1 : -0.5), beat: 2.5 + 0.5 * r(), at: r() * 9, bob: r() * 6 })) };
  }
  draw(dt) {
    this.t += dt; const { g, c, flock: f, t } = this;
    if (!f) { if (t > this.next) this.rise(); else if (this.empty) return; }
    g.clearRect(0, 0, c.width, c.height); this.empty = true; if (!this.flock) return;
    const F = this.flock, s = t - F.from; let there = false;
    for (const b of F.all) {
      const u = s * F.speed - 0.05 - b.dx + 0.004 * Math.sin(s * 0.7 + b.bob); if (u < 1.05) there = true; if (u < -0.05 || u > 1.05) continue;
      const x = F.side > 0 ? u : 1 - u, y = F.y + b.dy + F.slope * u + 0.0025 * Math.sin(s * 1.3 + b.bob), p = (s + b.at) * b.beat, rest = Math.sin((s + b.at) * 0.45) > 0.55; // now and then the wings are held
      const k = rest ? 0 : Math.floor((p % 1) * this.n) % this.n, q = F.size * c.width;
      g.save(); g.translate(x * c.width, y * c.height); g.scale(F.side, 1); g.drawImage(this.strip, k * this.w, 0, this.w, this.w, -q / 2, -q / 2, q, q); g.restore(); this.empty = false;
    }
    if (!this.empty) { g.globalCompositeOperation = 'destination-in'; g.drawImage(this.sky, 0, 0, c.width, c.height); g.globalCompositeOperation = 'source-over'; }
    if (!there) { this.flock = null; this.next = t + 14 + Math.random() * 22; }
  }
}

// The same egrets as one flight of a whole flock, rendered with the light and the air of the picture (tools/blender/start_flock.py, tools/pack_flock.py). It comes past seldom. A small window goes along
// with the flock; the pavilion stands before it. The sheets are fetched when the first flight is near.
class Flock {
  constructor(plan, sky, stage) {
    this.p = plan; this.sky = sky; this.c = document.createElement('canvas'); this.c.className = 'birds'; [this.c.width, this.c.height] = plan.cell; this.g = this.c.getContext('2d');
    const [w, h] = plan.cell, [W, H] = plan.picture; this.c.style.cssText = `width:${w / W * 100}%;height:${h / H * 100}%;visibility:hidden`; stage.append(this.c); this.t = 0; this.next = plan.first ?? 6; this.k = -1;
  }
  rise() { this.from = this.t; this.held = false; this.c.style.opacity = 1; }
  draw(dt) {
    this.t += dt; const { p, t } = this;
    if (this.from === undefined) { if (this.held) this.c.style.opacity = Math.max(0, Math.min(1, (this.next - t) / 2));     // a boat that lies at its landing goes softly, among the moored ones, before the next puts off
      if (t > this.next - 5 && !this.asked) { this.asked = true; Promise.all(p.sheets.map((s) => picture(AT + s))).then((s) => { this.sheets = s; }).catch(() => {}); } if (t < this.next || !this.sheets) return; this.rise(); }
    const k = Math.floor((t - this.from) * p.fps + 1e-6); if (k === this.k || !this.sheets) return; this.k = k;
    if (k >= p.at.length && p.hold) { this.held = true; this.from = undefined; this.k = -1; const [a, b] = p.wait || [45, 105]; this.next = t + a + Math.random() * (b - a); return; }
    if (k >= p.at.length) { this.c.style.visibility = 'hidden'; this.from = undefined; this.k = -1; const [a, b] = p.wait || [45, 105]; this.next = t + a + Math.random() * (b - a); return; }
    const { g, sky } = this, [w, h] = p.cell, [W, H] = p.picture, [x, y] = p.at[k], i = k % p.per;
    g.globalCompositeOperation = 'copy'; g.drawImage(this.sheets[Math.floor(k / p.per)], (i % p.cols) * w, Math.floor(i / p.cols) * h, w, h, 0, 0, w, h);
    if (sky) { g.globalCompositeOperation = 'destination-in'; g.drawImage(sky, -x, -y, W, H); }
    if (p.fade) this.c.style.opacity = Math.min(1, k / (p.fade * p.fps), (p.at.length - 1 - k) / (p.fade * p.fps));     // a boat that has no shore to come from appears and goes softly
    this.c.style.left = `${x / W * 100}%`; this.c.style.top = `${y / H * 100}%`; this.c.style.visibility = 'visible';
  }
}

// The boats under way (tools/pack_boats.py). All of them are drawn on one sheet that lies still over the river: so a boat can stand at any fraction of a point, and glides. Each picture has the hull on the same
// spot of its cell; one melts into the next while the hull goes on evenly. Shore, trees and the balustrade are cut out where they stand, and what of the army stands before the river, from a corner of the film.
class Boats {
  constructor(plan, stage, film) {
    const w = plan.water, [x, y, W, H] = w.box, [PW, PH] = w.picture; this.w = w; this.film = film; this.front = plan.front; this.of = plan.film[0]; this.c = document.createElement('canvas'); this.c.className = 'boats'; this.c.width = W * w.fine; this.c.height = H * w.fine; this.g = this.c.getContext('2d');
    this.c.style.cssText = `position:absolute;left:${x / PW * 100}%;top:${y / PH * 100}%;width:${W / PW * 100}%;height:${H / PH * 100}%`; stage.append(this.c); picture(AT + w.shore).then((i) => { this.shore = i; }).catch(() => {});
    this.all = ['sail', 'ferry'].filter((n) => plan[n]).map((n) => { const p = plan[n], c = document.createElement('canvas'); [c.width, c.height] = p.cell.map((v) => v + 2); return { p, c, g: c.getContext('2d'), t: 0, next: p.first ?? 6, i: 0, last: p.t[p.t.length - 1] }; });
    if (this.front) { const m = document.createElement('canvas'); [m.width, m.height] = this.front.cut.slice(2); this.m = m; this.mg = m.getContext('2d', { willReadFrequently: true }); this.at = -1; }
  }
  // Where boat b is at this moment, or nothing while it waits: the hull, the picture before and how far it has melted into the next.
  place(b, dt) {
    const { p } = b, [lo, hi] = p.wait; b.t += dt;
    if (b.from === undefined) {
      if (b.t > b.next - 5 && !b.asked) { b.asked = true; Promise.all(p.sheets.map((s) => picture(AT + s))).then((s) => { b.sheets = s; }).catch(() => {}); }
      if (b.t < b.next || !b.sheets) return b.lies && { ...b.lies, o: Math.max(0, Math.min(1, (b.next - b.t) / 2)) }; // a boat at its landing goes softly, among the moored ones, before the next puts off
      b.from = b.t - (p.skip || 0); b.i = 0; b.lies = null;
    }
    const s = b.t - b.from; if (s >= b.last) { b.from = undefined; b.next = b.t + lo + Math.random() * (hi - lo); const k = p.t.length - 1; b.lies = p.hold ? { x: p.at[k][0], y: p.at[k][1], i: k, f: 0, o: 1 } : null; return b.lies; }
    while (p.t[b.i + 1] <= s) b.i++; const i = b.i, f = (s - p.t[i]) / (p.t[i + 1] - p.t[i]), [a, c] = [p.at[i], p.at[i + 1]];
    return { x: a[0] + (c[0] - a[0]) * f, y: a[1] + (c[1] - a[1]) * f, i, f, o: p.fade ? Math.min(1, (s - (p.skip || 0)) / p.fade, (b.last - s) / p.fade) : 1 };
  }
  draw(dt) {
    const { g, w } = this, Z = w.fine, [X, Y] = w.box; if (!this.shore) return; for (const b of this.all) if (b.on) { g.clearRect(...b.on); b.on = null; }
    for (const b of this.all) {
      const q = this.place(b, dt); if (!q) continue; const { p, c, g: h } = b, [cw, ch] = p.cell, x = (q.x - p.spot[0] - X) * Z, y = (q.y - p.spot[1] - Y) * Z, x0 = Math.floor(x), y0 = Math.floor(y); b.q = q;
      h.globalCompositeOperation = 'source-over'; h.clearRect(0, 0, c.width, c.height); h.globalCompositeOperation = 'lighter';
      for (const [k, a] of [[q.i, 1 - q.f], [q.i + 1, q.f]]) { if (a <= 0 || k >= p.t.length) continue; const n = k % p.per; h.globalAlpha = a; h.drawImage(b.sheets[Math.floor(k / p.per)], (n % p.cols) * cw, Math.floor(n / p.cols) * ch, cw, ch, x - x0, y - y0, cw, ch); }
      h.globalAlpha = 1; h.globalCompositeOperation = 'destination-in'; h.drawImage(this.shore, -x0, -y0, this.c.width, this.c.height);
      if (this.front && this.matte(x0 / Z + X, y0 / Z + Y, c.width / Z, c.height / Z)) { h.globalCompositeOperation = 'destination-out'; const [a, d] = this.front.at; h.drawImage(this.m, (a - X) * Z - x0, (d - Y) * Z - y0, this.m.width * Z, this.m.height * Z); }
      g.globalAlpha = q.o; g.drawImage(c, x0, y0); g.globalAlpha = 1; b.on = [x0, y0, c.width, c.height];
    }
  }
  // The army before the river at this moment of the film, as something to cut with. Read once for each picture of the film, and only while a boat is near it.
  matte(x, y, w, h) {
    const { cut, at } = this.front, v = this.film; if (x > at[0] + cut[2] || x + w < at[0] || y > at[1] + cut[3] || y + h < at[1]) return false; if (this.at === v.currentTime) return true; this.at = v.currentTime; const f = v.videoWidth / this.of, mg = this.mg;
    mg.globalCompositeOperation = 'copy'; mg.drawImage(v, ...cut.map((c) => c * f), 0, 0, cut[2], cut[3]); const q = mg.getImageData(0, 0, cut[2], cut[3]), d = q.data; for (let i = 0; i < d.length; i += 4) d[i + 3] = Math.max(0, Math.min(255, (d[i + 1] - 24) * 1.25)); mg.putImageData(q, 0, 0); return true; // the film is packed: near black counts as black
  }
}

// Spots of open water laid over the picture and the film (tools/pack_unsail.py): there stood painted sails, before real boats came. A few small pictures in a round, one melting into the next.
class Ripple {
  constructor(p, stage, sheet, at) {
    const [W, H] = p.picture, x0 = Math.min(...p.parts.map((q) => q.at[0])), y0 = Math.min(...p.parts.map((q) => q.at[1])), x1 = Math.max(...p.parts.map((q) => q.at[0] + q.cut[2])), y1 = Math.max(...p.parts.map((q) => q.at[1] + q.cut[3])), c = document.createElement('canvas');
    this.p = p; this.t = 0; this.cut = [sheet, at[0] * W - x0, at[1] * H - y0, at[2] * W, at[3] * H]; this.x = x0; this.y = y0; c.className = 'ripple'; c.width = x1 - x0; c.height = y1 - y0; c.style.cssText = `left:${x0 / W * 100}%;top:${y0 / H * 100}%;width:${(x1 - x0) / W * 100}%;height:${(y1 - y0) / H * 100}%`; stage.append(c); this.g = c.getContext('2d'); picture(AT + p.file).then((i) => { this.sheet = i; }).catch(() => {});
  }
  draw(dt) {
    const { g, p } = this; if (!this.sheet) return; this.t += dt; const s = this.t * p.fps, i = Math.floor(s), f = s - i; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, g.canvas.width, g.canvas.height);
    for (const [k, a] of [[i % p.n, 1], [(i + 1) % p.n, f]]) { g.globalAlpha = a; for (const { cut: [x, y, w, h], at } of p.parts) g.drawImage(this.sheet, k % p.cols * p.cell[0] + x, Math.floor(k / p.cols) * p.cell[1] + y, w, h, at[0] - this.x, at[1] - this.y, w, h); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'destination-in'; g.drawImage(...this.cut); // the soft edge, once: cut more often, it shows as a hair line
  }
}

export class StartView {
  constructor(host) {
    this.host = host; this.on = false; this.seen = true; this.box = document.createElement('div'); this.box.className = 'startview'; this.box.setAttribute('aria-hidden', 'true');
    if (!document.getElementById('startview-style')) { const s = document.createElement('style'); s.id = 'startview-style'; s.textContent = STYLE; document.head.append(s); }
    host.style.isolation = 'isolate'; host.prepend(this.box); this.calm = matchMedia('(prefers-reduced-motion: reduce)'); this.tall = matchMedia('(max-aspect-ratio: 1/1)');
    const again = () => this.turn(); this.calm.addEventListener('change', again); document.addEventListener('visibilitychange', again);
    this.tall.addEventListener('change', () => { if (this.asked) { this.asked = null; this.ready().then(again); } }); // the device was turned: the other picture
    new IntersectionObserver((e) => { this.seen = e[e.length - 1].isIntersecting; this.turn(); }).observe(host);
  }

  ready() { return this.asked ||= this.load().catch((e) => { console.warn('start screen', e); }); }
  begin() { this.on = true; return this.ready().then(() => this.turn()); }
  stop() { this.on = false; this.turn(); this.drop(); }

  get still() { return this.calm.matches || !!navigator.connection?.saveData; }

  async load() {
    this.plan ||= await freshJson(AT + 'start.json'); const n = this.tall.matches && this.plan.tall ? 'tall' : this.plan.wide ? 'wide' : 'tall', p = this.plan[n]; if (n === this.name) return;
    const need = Math.max(innerWidth, innerHeight * p.size[0] / p.size[1]) * Math.min(devicePixelRatio, 2), img = await picture(AT + n + (need > p.size[0] * 0.55 ? '.webp' : '_small.webp')); const over = p.over && await picture(AT + p.over.file).catch(() => null); img.alt = ''; if (over) { const [x, y, w, h] = p.over.at; over.alt = ''; over.style.cssText = `left:${x * 100}%;top:${y * 100}%;width:${w * 100}%;height:${h * 100}%`; }
    const stage = document.createElement('div'); this.drop(); this.name = n; this.now = p; this.reel = n + (p.small && Math.min(innerWidth, innerHeight) < 500 ? '_small' : ''); /* a phone takes the small film, however fine its screen is */ stage.append(img); if (over) stage.append(over); this.over = over; this.box.style.setProperty('--ar', p.size[0] / p.size[1]); this.box.replaceChildren(stage); this.stage = stage; this.birds = null;
    if (!this.still) await within(this.film(), 2500); // the picture alone is enough to begin with; the film joins when it is there
  }

  // The film and its windows. Resolves when the first picture of it can be shown.
  film() {
    if (this.video || !this.now) return Promise.resolve();
    const v = this.video = document.createElement('video'), p = this.now, stage = this.stage; v.muted = v.loop = v.playsInline = true; v.preload = 'auto'; v.disablePictureInPicture = true; v.tabIndex = -1;
    for (const [end, type] of [['.webm', 'video/webm; codecs="vp9"'], ['.mp4', 'video/mp4; codecs="avc1.640028"']]) { const s = document.createElement('source'); s.src = stamped(AT + this.reel + end); s.type = type; v.append(s); }
    this.parts = p.parts.map(({ name, cut, at, ends }) => { const c = document.createElement('canvas'); c.className = 'part ' + name; [c.width, c.height] = [cut[2], cut[3]]; c.style.cssText = `left:${at[0] * 100}%;top:${at[1] * 100}%;width:${at[2] * 100}%;height:${at[3] * 100}%`; if (ends) { const [a, b] = ends.map((e) => e * 100), s = (f) => a + (b - a) * f; c.style.setProperty('--e', `linear-gradient(90deg,#0000,#000 3%,#000 ${a}%,#000d ${s(0.25)}%,#0008 ${s(0.5)}%,#0002 ${s(0.75)}%,#0000 ${b}%),linear-gradient(#0000,#000 3%,#000 97%,#0000)`); } /* nothing moves further right: there the film runs out softly into the still picture */ stage.append(c); return { cut, g: c.getContext('2d', { alpha: false }) }; });
    if (this.over) stage.append(this.over); /* above the film, below what moves on it */ this.ripple = this.over && p.over.moves ? new Ripple(p.over.moves, stage, this.over, p.over.at) : null; stage.append(v); const name = this.name; this.boats = p.water ? new Boats(p, stage, v) : null;
    if (p.flock) picture(AT + name + '_sky.webp').then((sky) => { if (this.video === v) this.birds = new Flock(p.flock, sky, stage); }).catch(() => {}); // a view with a rendered flight shows that one, the others keep the small drawn birds
    else Promise.all([picture(AT + 'birds.webp'), picture(AT + name + '_sky.webp')]).then(([strip, sky]) => { if (this.video !== v) return; const c = document.createElement('canvas'); c.className = 'birds'; stage.append(c); this.birds = new Birds(strip, sky, c, name === 'tall'); }).catch(() => {}); // without birds it is still a fine evening
    return new Promise((ok) => { v.addEventListener('canplay', ok, { once: true }); v.addEventListener('error', ok, { once: true }); v.lastChild.addEventListener('error', ok, { once: true }); });
  }

  drop() { const v = this.video; if (!v) return; cancelAnimationFrame(this.raf); this.raf = 0; v.pause(); v.replaceChildren(); v.load(); for (const e of [...this.stage.querySelectorAll('canvas, video')]) e.remove(); this.video = this.birds = this.boats = this.ripple = null; this.sailed = 0; this.box.classList.remove('moves'); }

  // Move or stand still, as things are now.
  turn() {
    const go = this.on && this.seen && !document.hidden && !this.still && !!this.now;
    if (!go) { cancelAnimationFrame(this.raf); this.raf = 0; this.video?.pause(); if (this.still) this.box.classList.remove('moves'); return; }
    this.film(); const v = this.video; if (v.paused) v.play().catch(() => {}); // refused (a phone that saves its battery): the still picture stays
    if (!this.raf) { this.last = 0; this.raf = requestAnimationFrame((t) => this.tick(t)); }
  }

  tick(now) {
    this.raf = requestAnimationFrame((t) => this.tick(t)); if (this.boats && this.box.classList.contains('moves')) { this.boats.draw(this.sailed ? Math.min(0.1, (now - this.sailed) / 1000) : 0); this.sailed = now; } // the boats glide with every picture of the screen
    if (now - this.last < 38) return; // the film has 24 pictures a second
    const dt = this.last ? Math.min(0.1, (now - this.last) / 1000) : 0, v = this.video; this.last = now;
    if (v.readyState > 1 && !v.paused && v.currentTime !== this.shown) { this.shown = v.currentTime; const f = v.videoWidth / this.now.film[0]; for (const { cut: [x, y, w, h], g } of this.parts) g.drawImage(v, x * f, y * f, w * f, h * f, 0, 0, w, h); this.box.classList.add('moves'); }
    if (this.box.classList.contains('moves')) { this.ripple?.draw(dt); this.birds?.draw(dt); }
  }
}
