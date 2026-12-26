// Plans as simple as a newcomer's, for slow_hand.cjs: the whole army together, few orders, only what the messages of the battle say.
import * as akbar from '../../js/missions/akbar.js';
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), foesOf = (g) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 1), mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const go = (g, us, to, fight = false, slack = 5) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t === 'attack' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5)); if (w.length > us.length * 0.3) g.cmdMove(us, to.x, to.y, fight); };
const legs = new WeakMap(); // how far the ride has come
export const PLAY = {
  // panipat_vanguard back: all to the guns, all back to the ring, a bow shot further back while the elephants are fresh, at them when they are tired, then round to his back
  panipat_vanguard(g, mode, me) {
    const T = g.task, A = me.find((u) => u.type === 'aliquli'), army = me.filter((u) => u !== A && !u.guest); if (mode === 'idle' || !A || T.arrow || !army.length) return; const P = akbar.POST, m = mid(army), foes = foesOf(g), H = foes.find((u) => u.type === 'samrathemu');
    go(g, [A], { x: P.x, y: P.y - 17 }, false, 4); if (T.s === 'guns') { const c = g.ents.find((e) => e.park && !e.dead); if (c) go(g, army, c, true, 3); return; }
    if (T.open && H) { const turn = { x: akbar.RIGHTEND.x + 8, y: akbar.RIGHTEND.y + 12 }, back = { x: H.x + 4, y: H.y + 10 }, leg = legs.get(g) || 0; if (leg < 1 && far(m, turn) < 9) legs.set(g, 1); else if (leg === 1 && far(m, back) < 9) legs.set(g, 2); if (leg < 1) go(g, army, turn, false, 6); else if (leg < 2) go(g, army, back, false, 5); else go(g, army, H, true, 4); return; } // round the end of the ravine, down to his back, and at him
    const w = T.wings.findIndex((w) => w.s === 1), men = foes.filter((u) => u.wing === w + 1); if (w < 0) return go(g, army, P); const near = men.length ? Math.min(...men.map((u) => far(u, m))) : 99;
    if (T.wings[w].breath > 0) go(g, army, near < 16 ? { x: P.x, y: P.y - 13 } : P, false, 4); else go(g, army, mid(men), true, 3);
  },
};
export const GOOD = { panipat_vanguard: ['back'] };
