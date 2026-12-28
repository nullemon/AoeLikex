// The gates are drawn up into the gatehouse, at once (the owner's wish, 28 December: the leaves that swung stood in the way of those who walked through), and the player can shut them.
//   LiftGates (renderer.lifts)   sign(ctx, gate): the little shut gate over one that is kept shut.
//   doorway(gate), lock(game, gate, on)   a gate that is kept shut stays down and lets nobody through, its own people neither (gate.locked; kept in saved games).
import { stamped } from './fresh.js';

export class LiftGates {
  constructor(R) { this.R = R; this.pic = null; }
  // Over a gate that the player keeps shut hangs its sign, so that nobody wonders why his men do not come out.
  sign(ctx, e, top) { // top: how high the gate stands
    const s = this.pic || (this.pic = Object.assign(new Image(), { src: stamped('assets/ui/i_gateshut.png') })); if (!s.complete || !s.naturalWidth) return;
    const size = Math.max(30, 22 / this.R.cam.zoom); ctx.drawImage(s, e.sx - size / 2, e.sy - top - 12 - size, size, size);
  }
}

export const doorway = (e) => { const s = []; for (let j = 0; j < e.h; j++) for (let i = 0; i < e.w; i++) if (e.def.door.includes(i + j)) s.push([e.tx + i, e.ty + j]); return s; };

// Lock or unlock. Who stands under the gate at that moment steps out to the side he is nearer to: it never comes down on anybody.
export function lock(game, e, on) {
  if (e.dead || !e.built || !e.def.door || e.ajar || !!e.locked === !!on) return false;
  if (on) e.locked = true; else delete e.locked;
  game.stand(e, false); game.stand(e, true); const spots = doorway(e);
  if (on) for (const u of game.ents) {
    if (u.dead || u.housed || (u.kind !== 'unit' && u.kind !== 'beast') || !spots.some(([i, j]) => Math.floor(u.x) === i && Math.floor(u.y) === j)) continue;
    const across = e.w > e.h ? 'y' : 'x', mid = e[across], way = Math.sign(u[across] - mid) || 1, r = 0.55 + (u.def.radius || 0.3);
    const free = (s) => { const x = across === 'x' ? mid + s * r : u.x, y = across === 'y' ? mid + s * r : u.y; return game.map.passableAt(x, y, u.owner) ? [x, y] : null; }, to = free(way) || free(-way);
    if (to) [u.x, u.y] = to; u.path = null; u.repathT = 0;
  }
  for (const u of game.ents) if (u.kind === 'unit' && !u.dead && u.path && Math.abs(u.x - e.x) < 40 && Math.abs(u.y - e.y) < 40 && u.owner === e.owner) { u.path = null; u.repathT = 0; } // everybody looks for his way anew
  return true;
}
