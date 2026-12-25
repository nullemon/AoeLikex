// Things being used up, for the eye only: a tree is notched, falls, is lopped and carted off, rock and ore are broken down, fruit is picked,
// rice grows and is reaped. The rules know nothing but the amount that is left. Pictures: tools/blender/stages.py.
import { toScreen } from './render.js';

const FALLS = 1.5; // seconds a tree takes to come down
const LEFT = new Set([3, 4, 5, 7, 9, 13, 14]); // kinds that fall to the left, as in stages.py
const STUMP_OLD = 45, STUMP_FADE = 150, STUMP_GONE = 170, RUBBLE_FADE = 40, RUBBLE_GONE = 55;
// how much is left (share of the whole) when the next picture is due
const ROCK = [0.9, 0.62, 0.36, 0.14], FRUIT = [0.8, 0.5, 0.22, 0.05];

export class Using {
  constructor(renderer, sprites) { this.R = renderer; this.sprites = sprites; this.trees = new Map(); this.old = []; }

  name(e) { return e.type === 'tree' ? 'tree' + this.sprites.treeKind(e) + '_s' : e.type + '_s'; }

  // true when the thing has been drawn here
  draw(ctx, e, now) {
    const part = e.amount / e.def.amount, sp = this.sprites, R = this.R;
    if (part > 0.985) return false;
    const name = this.name(e);
    let n;
    if (e.type === 'tree') {
      let t = this.trees.get(e);
      if (!t) this.trees.set(e, (t = { e, name, down: part < 0.66 ? -99 : 0 })); // one that lay there already when the game was loaded
      if (part >= 0.7) { // still standing: a growing notch over the foot of the usual picture, which trembles at the blow
        if (part < 0.76 && !t.creaks) { t.creaks = true; R.bits.hear('creak', e.x, e.y); }
        const f = sp.stage(name, part > 0.85 ? 0 : 1), whole = sp.node(e), m = f && (sp.man.stages[name].foot || {})[part > 0.85 ? 0 : 1];
        if (!f) return false;
        const cut = m === undefined ? f.sh : f.ay - m, y = whole.ay - f.ay + cut; // the row of the whole picture from which the notched foot takes over
        if (y > 0) R.blit(ctx, { ...whole, sh: Math.min(whole.sh, y) }, e.sx, e.sy);
        R.blit(ctx, { ...f, sy: f.sy + cut, sh: f.sh - cut, ay: f.ay - cut }, e.sx, e.sy);
        return true;
      }
      if (!t.down) t.down = now;
      const p = (now - t.down) / FALLS;
      if (p >= 0.25 && !t.heard) { t.heard = true; if (p < 1) R.bits.hear('treefall', e.x, e.y); } // it cracks, and strikes the ground a second later
      n = p < 1 ? 2 + Math.min(5, Math.floor(p * p * 3 + p * 3)) : part > 0.5 ? 8 : part > 0.32 ? 9 : part > 0.13 ? 10 : 11; // slowly at first, then faster
      if (p >= 0.92 && !t.hit) { t.hit = true; if (p < 1.5) R.bits.crash(e.x, e.y, LEFT.has(sp.treeKind(e)) ? 2.04 : -0.47, 1.9); }
    } else {
      const steps = e.type === 'berry' ? FRUIT : ROCK;
      n = -1; while (n < 3 && part <= steps[n + 1]) n++;
      if (n < 0) return false;
      if (!this.trees.has(e)) this.trees.set(e, { e, name });
    }
    const f = sp.stage(name, n);
    if (!f) return false;
    R.blit(ctx, f, e.sx, e.sy);
    return true;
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
      this.R.blit(ctx, f, sx, sy);
      ctx.globalAlpha = 1;
    }
    if (gone) this.old = this.old.filter((o) => !o.gone);
  }

  // The rice field through its season: planted, green, ripe by the middle, then reaped from the front to the back.
  field(ctx, e) {
    const p = e.amount / e.def.food, n = p > 0.93 ? 0 : p > 0.80 ? 1 : p > 0.67 ? 2 : p > 0.56 ? 3 : p > 0.46 ? 4 : p > 0.34 ? 5 : p > 0.22 ? 6 : p > 0.09 ? 7 : 8;
    const f = this.sprites.stage('farm_s', n, e.owner);
    if (!f) return false;
    this.R.blit(ctx, f, e.sx, e.sy);
    return true;
  }
}
