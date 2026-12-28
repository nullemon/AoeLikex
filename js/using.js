// Things being used up, for the eye only: a tree is notched, falls, is lopped and carted off, rock and ore are broken down, fruit is picked,
// rice grows and is reaped. The rules know nothing but the amount that is left. Pictures: tools/blender/stages.py.
import { toScreen } from './render.js';
import { aside, fallsLeft } from './grove.js';

const FALLS = 1.5; // seconds a tree takes to come down
const STUMP_OLD = 45, STUMP_FADE = 150, STUMP_GONE = 170, RUBBLE_FADE = 40, RUBBLE_GONE = 55;
// how much is left (share of the whole) when the next picture is due
const ROCK = [0.9, 0.62, 0.36, 0.14], FRUIT = [0.8, 0.5, 0.22, 0.05];

export class Using {
  constructor(renderer, sprites) { this.R = renderer; this.sprites = sprites; this.trees = new Map(); this.old = []; }

  name(e) { return this.sprites.nodeName(e) + '_s'; }

  // true when the thing has been drawn here
  draw(ctx, e, now) {
    const part = e.amount / e.def.amount, sp = this.sprites, R = this.R;
    if (part > 0.985) return false;
    const name = this.name(e), [ox, oy] = e.type === 'tree' ? aside(e.tx, e.ty) : [0, 0];
    let n;
    if (e.type === 'tree') {
      let t = this.trees.get(e);
      if (!t) this.trees.set(e, (t = { e, name, down: part < 0.66 ? -99 : 0 })); // one that lay there already when the game was loaded
      if (part >= 0.7) { // still standing: a growing notch over the foot of the usual picture, which trembles at the blow
        if (part < 0.76 && !t.creaks) { t.creaks = true; R.bits.hear('creak', e.x, e.y); }
        const f = sp.stage(name, part > 0.85 ? 0 : 1), whole = sp.node(e), m = f && (sp.man.stages[name].foot || {})[part > 0.85 ? 0 : 1];
        if (!f) return false;
        const cut = m === undefined ? f.sh : f.ay - m, y = whole.ay + oy * whole.pixel - f.ay + cut; // the row of the whole picture from which the notched foot takes over
        if (y > 0) R.blit(ctx, { ...whole, sh: Math.min(whole.sh, y), cut: null }, e.sx, e.sy);
        R.blit(ctx, { ...f, sy: f.sy + cut, sh: f.sh - cut, ay: f.ay - cut }, e.sx + ox, e.sy + oy);
        return true;
      }
      if (!t.down) t.down = now;
      const p = (now - t.down) / FALLS;
      if (p >= 0.25 && !t.heard) { t.heard = true; if (p < 1) R.bits.hear('treefall', e.x, e.y); } // it cracks, and strikes the ground a second later
      if (!(sp.man.stages || {})[name]) return this.topple(ctx, e, name, Math.min(1, Math.max(0, p)), ox, oy, Math.min(1, part / 0.3)); // no sheet of it yet: it lies there as it fell and pales while it is carried off
      if (p < 1 && this.topple(ctx, e, name, Math.max(0, p), ox, oy)) return true;
      n = p < 1 ? 2 + Math.min(5, Math.floor(p * p * 3 + p * 3)) : part > 0.5 ? 8 : part > 0.32 ? 9 : part > 0.13 ? 10 : 11; // slowly at first, then faster
      if (p >= 0.92 && !t.hit) { t.hit = true; if (p < 1.5) R.bits.crash(e.x, e.y, fallsLeft(sp.treeKind(e)) ? 2.04 : -0.47, 1.9); }
    } else {
      const steps = e.type === 'berry' ? FRUIT : ROCK;
      n = -1; while (n < 3 && part <= steps[n + 1]) n++;
      if (n < 0) return false;
      if (!this.trees.has(e)) this.trees.set(e, { e, name });
    }
    const f = sp.stage(name, n);
    if (!f) return false;
    R.blit(ctx, f, e.sx + ox, e.sy + oy);
    return true;
  }

  // A tree whose sheet has no pictures of the fall (`tip`: where the trunk breaks, right of and above its foot): its own picture is tipped over there,
  // slowly at first; its shadow, which lies in the same picture, pales meanwhile, and the stump stays.
  topple(ctx, e, name, p, ox, oy, bare = 0) {
    const m = bare ? { tip: [0, 14] } : (this.sprites.man.stages || {})[name], f = m && m.tip && this.sprites.node(e), stump = f && !bare && this.sprites.stage(name, 12); if (!f || !stump && !bare) return false;
    const R = this.R, q = this.halves(f), d = f.pixel, x = e.sx + ox + m.tip[0] / d, y = e.sy + oy - m.tip[1] / d, cut = f.ay + oy * d - m.tip[1], turn = (fallsLeft(this.sprites.treeKind(e)) ? -1 : 1) * 1.7 * p ** 2.4; // 97 degrees: it falls a little towards the viewer
    ctx.globalAlpha = 1 - p; R.blit(ctx, { ...f, img: q.shade }, e.sx, e.sy); ctx.globalAlpha = 1;
    if (stump) R.blit(ctx, stump, e.sx + ox, e.sy + oy);
    ctx.save(); if (bare) ctx.globalAlpha = bare; const was = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = R.smooth(d); ctx.translate(x, y); ctx.rotate(turn); ctx.scale(1, 1 + 0.1 * p);
    ctx.drawImage(q.tree, 0, 0, f.sw, cut, (e.sx - x) - f.ax / d, -cut / d, f.sw / d, cut / d); ctx.imageSmoothingEnabled = was; ctx.restore();
    return true;
  }

  // The picture of a tree in two: the tree alone, and its shadow alone. Kept for the last few that were cut.
  halves(f) {
    const kept = (this.cuts ||= new Map()); let q = kept.get(f.img); if (q) return q;
    const c = () => Object.assign(document.createElement('canvas'), { width: f.sw, height: f.sh }), tree = c(), shade = c(), a = tree.getContext('2d', { willReadFrequently: true }), b = shade.getContext('2d');
    a.drawImage(f.img, 0, 0); const A = a.getImageData(0, 0, f.sw, f.sh), B = b.createImageData(f.sw, f.sh), s = new Uint32Array(A.data.buffer), t = new Uint32Array(B.data.buffer);
    for (let i = 0, k = 3; i < s.length; i++, k += 4) if (A.data[k] < 255) { t[i] = s[i]; s[i] = 0; }
    a.putImageData(A, 0, 0); b.putImageData(B, 0, 0); kept.set(f.img, (q = { tree, shade })); if (kept.size > 24) kept.delete(kept.keys().next().value);
    return q;
  }

  // Stumps, rubble and bare bushes stay a while where something has been used up.
  leavings(ctx, game, left, right, top, bottom) {
    if (this.game !== game) { this.game = game; this.trees.clear(); this.old.length = 0; }
    for (const [e, t] of this.trees) if (e.dead) { this.trees.delete(e); if (e.amount <= 0) this.old.push({ ...t, x: e.x, y: e.y, i: Math.floor(e.x), j: Math.floor(e.y), at: game.time, tree: e.type === 'tree' }); }
    let gone = 0;
    for (const o of this.old) {
      const t = game.time - o.at, fade = o.tree ? STUMP_FADE : RUBBLE_FADE, end = o.tree ? STUMP_GONE : RUBBLE_GONE;
      if (t > end || game.map.occ[o.j * game.map.size + o.i]) { o.gone = true; gone++; continue; } // or something was built there
      const [sx, sy] = toScreen(o.x, o.y);
      if (sx < left || sx > right || sy < top || sy > bottom || !game.visibleAt(o.x, o.y)) continue;
      const f = this.sprites.stage(o.name, o.tree ? (t > STUMP_OLD ? 13 : 12) : 4);
      if (!f) continue;
      ctx.globalAlpha = t > fade ? 1 - (t - fade) / (end - fade) : 1;
      const [ox, oy] = o.tree ? aside(o.i, o.j) : [0, 0]; this.R.blit(ctx, f, sx + ox, sy + oy);
      ctx.globalAlpha = 1;
    }
    if (gone) this.old = this.old.filter((o) => !o.gone);
  }

  // The rice field through its season: planted, green, ripe by the middle, then reaped from the front to the back.
  field(ctx, e, bare) {
    const p = e.amount / e.def.food, n = bare ? 8 : p > 0.93 ? 0 : p > 0.80 ? 1 : p > 0.67 ? 2 : p > 0.56 ? 3 : p > 0.46 ? 4 : p > 0.34 ? 5 : p > 0.22 ? 6 : p > 0.09 ? 7 : 8;
    const f = this.sprites.stage('farm_s', n, e.owner);
    if (!f) return false;
    this.R.blit(ctx, f, e.sx, e.sy);
    return true;
  }
}
