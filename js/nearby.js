// The sheets of the great machines (js/bigsiege.js) are the largest of all: about 39 MB for a Stone Thrower, 29 for a Mahashila, one byte a point. So those of a machine that is not the player's own are kept only while it is in sight, or
// while anything of his is so near that it may come into sight soon, and some minutes longer. His own are always at hand, and so are those of a machine in training (js/sprites.js, attend). Only for the eye.
const RANGE = 26, KEEP = 180; // tiles; seconds of the clock on the wall
const last = new WeakMap(); // machine -> when it was last near
export function nearby(game, e, now) {
  if (!e.def.great || game.shown(e) || game.ents.some((o) => o.owner === 0 && !o.dead && Math.abs(o.x - e.x) < RANGE && Math.abs(o.y - e.y) < RANGE)) { if (e.def.great) last.set(e, now); return true; }
  return now - (last.get(e) ?? -1e9) < KEEP;
}
