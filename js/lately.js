// PICTURES MADE FROM PICTURES, for as long as somebody looks at them. Many parts of the game keep a darker, wet or outlined copy of a picture so that it need not be made in every frame. Kept for good they grew with every house and every age
// (docs/threads/loi-game.md, memory). Here a copy that nobody has asked for during one to two rounds of SPAN seconds is let go; it is made again when it is wanted.
// The key is a picture, held weakly: when the picture goes, its copies go at once.
const SPAN = 40, all = new Set(); let turned = -1;
export class Lately {
  constructor() { this.now = new WeakMap(); this.was = new WeakMap(); all.add(this); }
  get(k) { let v = this.now.get(k); if (v === undefined && (v = this.was.get(k)) !== undefined) this.now.set(k, v); return v; }
  set(k, v) { this.now.set(k, v); return v; }
}
// Called once a second (js/sprites.js sweep). now: seconds
export function forget(now) { if (now - turned < SPAN && now >= turned) return; turned = now; for (const l of all) { l.was = l.now; l.now = new WeakMap(); } }
