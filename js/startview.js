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
    const need = Math.max(innerWidth, innerHeight * p.size[0] / p.size[1]) * Math.min(devicePixelRatio, 2), img = await picture(AT + n + (need > p.size[0] * 0.55 ? '.webp' : '_small.webp')); img.alt = '';
    const stage = document.createElement('div'); this.drop(); this.name = n; this.now = p; stage.append(img); this.box.style.setProperty('--ar', p.size[0] / p.size[1]); this.box.replaceChildren(stage); this.stage = stage; this.birds = null;
    if (!this.still) await within(this.film(), 2500); // the picture alone is enough to begin with; the film joins when it is there
  }

  // The film and its windows. Resolves when the first picture of it can be shown.
  film() {
    if (this.video || !this.now) return Promise.resolve();
    const v = this.video = document.createElement('video'), p = this.now, stage = this.stage; v.muted = v.loop = v.playsInline = true; v.preload = 'auto'; v.disablePictureInPicture = true; v.tabIndex = -1;
    for (const [end, type] of [['.webm', 'video/webm; codecs="vp9"'], ['.mp4', 'video/mp4; codecs="avc1.640028"']]) { const s = document.createElement('source'); s.src = stamped(AT + this.name + end); s.type = type; v.append(s); }
    this.parts = p.parts.map(({ name, cut, at }) => { const c = document.createElement('canvas'); c.className = 'part ' + name; [c.width, c.height] = [cut[2], cut[3]]; c.style.cssText = `left:${at[0] * 100}%;top:${at[1] * 100}%;width:${at[2] * 100}%;height:${at[3] * 100}%`; stage.append(c); return { cut, g: c.getContext('2d', { alpha: false }) }; });
    stage.append(v); const name = this.name;
    if (p.flock) picture(AT + name + '_sky.webp').then((sky) => { if (this.video === v) this.birds = new Flock(p.flock, sky, stage); }).catch(() => {}); // a view with a rendered flight shows that one, the others keep the small drawn birds
    else Promise.all([picture(AT + 'birds.webp'), picture(AT + name + '_sky.webp')]).then(([strip, sky]) => { if (this.video !== v) return; const c = document.createElement('canvas'); c.className = 'birds'; stage.append(c); this.birds = new Birds(strip, sky, c, name === 'tall'); }).catch(() => {}); // without birds it is still a fine evening
    return new Promise((ok) => { v.addEventListener('canplay', ok, { once: true }); v.addEventListener('error', ok, { once: true }); v.lastChild.addEventListener('error', ok, { once: true }); });
  }

  drop() { const v = this.video; if (!v) return; cancelAnimationFrame(this.raf); this.raf = 0; v.pause(); v.replaceChildren(); v.load(); for (const e of [...this.stage.querySelectorAll('canvas, video')]) e.remove(); this.video = this.birds = null; this.box.classList.remove('moves'); }

  // Move or stand still, as things are now.
  turn() {
    const go = this.on && this.seen && !document.hidden && !this.still && !!this.now;
    if (!go) { cancelAnimationFrame(this.raf); this.raf = 0; this.video?.pause(); if (this.still) this.box.classList.remove('moves'); return; }
    this.film(); const v = this.video; if (v.paused) v.play().catch(() => {}); // refused (a phone that saves its battery): the still picture stays
    if (!this.raf) { this.last = 0; this.raf = requestAnimationFrame((t) => this.tick(t)); }
  }

  tick(now) {
    this.raf = requestAnimationFrame((t) => this.tick(t)); if (now - this.last < 38) return; // the film has 24 pictures a second
    const dt = this.last ? Math.min(0.1, (now - this.last) / 1000) : 0, v = this.video; this.last = now;
    if (v.readyState > 1 && !v.paused && v.currentTime !== this.shown) { this.shown = v.currentTime; for (const { cut: [x, y, w, h], g } of this.parts) g.drawImage(v, x, y, w, h, 0, 0, w, h); this.box.classList.add('moves'); }
    if (this.box.classList.contains('moves')) this.birds?.draw(dt);
  }
}
