// Lantern light inside the lived-in buildings while it rains (tools/blender/hearth.py). The list of them is the manifest's 'hearths': one still picture each,
// only the light, added over the wet building. It comes up over a few seconds, breathes gently in a rhythm of its own, and goes out slowly after the rain.
import { stamped } from './fresh.js';
import { kindOf } from './sprites.js';
const UP = 4, DOWN = 12;

export class Hearth {
  constructor(renderer, sprites) { this.R = renderer; this.sprites = sprites; this.lit = new WeakMap(); this.sheets = new Map(); }
  draw(ctx, e, look, weather) {
    const sp = this.sprites, all = sp.man.hearths; if (!weather || !all || !e.built || e.def.line) return;
    const looks = sp.looks(kindOf(e), e.style || sp.ages[e.owner] || 1), m = all[looks[look % looks.length]]; if (!m) return;
    const whole = !e.dead && !e.fled && !e.lit && e.owner >= 0 && e.hp >= e.maxHp * 0.66, wet = weather.rain > 0.05 || weather.wet > 0.5, now = performance.now() / 1000;
    let s = this.lit.get(e); if (!s) this.lit.set(e, (s = { v: 0, t: now }));
    const dt = Math.min(0.1, now - s.t); s.t = now;
    s.v = whole ? Math.max(0, Math.min(1, s.v + (wet ? dt / UP : -dt / DOWN))) : 0;
    if (!(s.v > 0)) return;
    let img = this.sheets.get(m.file); if (!img) { img = new Image(); img.src = stamped('assets/sprites/' + m.file); this.sheets.set(m.file, img); }
    if (!img.complete || !img.naturalWidth) return;
    const p = e.id * 2.39, flick = 0.94 + 0.06 * (0.5 * Math.sin(now * 1.9 + p) + 0.3 * Math.sin(now * 3.1 + p * 1.7) + 0.2 * Math.sin(now * 5.3 + p * 0.6)); // 0.88 to 1, never in step
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = s.v * s.v * (3 - 2 * s.v) * flick;
    this.R.blit(ctx, { img, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay }, e.sx, e.sy);
    ctx.restore();
  }
}
