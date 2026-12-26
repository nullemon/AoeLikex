// Plans as simple as a newcomer's, for slow_hand.cjs: the whole army together, few orders, only what the messages of the battle say.
import * as akbar from '../../js/missions/akbar.js';
import * as lords from '../../js/missions/krishnadevaraya.js';
import * as siege from '../../js/missions/krishnadevaraya_sieges.js';
import { PLAY as K4 } from './krishnadevaraya_play.mjs';
import { PLAY as S5 } from './sanga_play.mjs';
import * as hammir from '../../js/missions/hammir.js';
import { PLAY as H4 } from './hammir_play.mjs';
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
  // stone: as "lead", but the southern thrower shoots when the rider comes near the dead tree or stands there, not at the one right second
  stone(g, mode, me) {
    const T = g.task, S = me.find((u) => u.mine === 3), N = foesOf(g).find((u) => u.type === 'nusratkhan'), tree = hammir.ROUND[7]; if (mode === 'idle') return;
    if (T.s === 'ride' && S && N && !(S.load > g.time) && T.leg >= 6 && far(N, tree) < 9 && (T.way > 0 || T.rest > 3)) { g.cmdMove([S], tree.x, tree.y, false); return; }
    H4.stone(g, 'lead', me);
  },
  // diwani: as "posts", but when the Sultan is down everybody near him goes back to one place, with one order
  diwani(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, S = g.ents.find((u) => u.sultan && !u.dead);
    if (T.sultan === 2 && S) { const near = me.filter((u) => far(u, S) < 9), d = far(lords.HOME, S) || 1; if (near.length) for (const u of near) g.cmdMove([u], S.x + (lords.HOME.x - S.x) / d * 16, S.y + (lords.HOME.y - S.y) / d * 16, false); return; }
    K4.diwani(g, 'posts', me);
  },
  // udayagiri: shields and stonecutters by the buttons of the battle, the others in two halves on the two paths
  udayagiri(g, mode, me) {
    if (mode === 'idle' || g.time < 20) return; const T = g.task, F = siege.FACES[T.face], b = g.mission.acts(g).map((a) => a.key), K = me.find((u) => u.type === 'krishnadevaraya'), army = me.filter((u) => u !== K && u.type !== 'stonecutter');
    if (!F) { for (const u of army) if (far(u, siege.GATE) > 5) g.cmdMove([u], siege.GATE.x, siege.GATE.y, true); return; }
    if (K && F && far(K, siege.CAMP) > 7) { g.cmdMove([K], siege.CAMP.x, siege.CAMP.y, false); return; } // an emperor is not needed where stones fall
    if (b.includes('cover')) { g.mission.act(g, 'cover'); return; }
    if (b.includes('on')) { g.mission.act(g, 'on'); return; }
    const free = army.filter((u) => u.def.cls !== 'inf').sort((p, q) => p.id - q.id);
    free.forEach((u, n) => { const W = siege.PATHS[n % 2].watch; if (far(u, W) > 5 && !(u.order && Math.hypot(u.order.x - W.x, u.order.y - W.y) < 5)) g.cmdMove([u], W.x, W.y, true); });
  },
  // gagron: as "yield", but the whole army goes off to one place with one order, and then the Maharana rides up alone
  gagron(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, M = foesOf(g).find((u) => u.lord), K = me.find((u) => u.type === 'sanga'), army = me.filter((u) => u !== K); if (T.s !== 'alone' || !M || !K) { S5.gagron(g, 'yield', me); return; }
    T.off ||= { x: M.x - 14, y: M.y - 12 }; const near = army.filter((u) => far(u, M) < 11 && !(u.order && Math.hypot(u.order.x - T.off.x, u.order.y - T.off.y) < 4)); if (near.length) { for (const u of near.length > 6 ? army : near) g.cmdMove([u], T.off.x, T.off.y, false); return; }
    if (far(K, M) > 3 && !(K.order && Math.hypot(K.order.x - M.x, K.order.y - M.y) < 3)) g.cmdMove([K], M.x - 1.5, M.y - 1, false);
  },
};
export const GOOD = { panipat_vanguard: ['back'], gagron: ['off'], stone: ['tree'], diwani: ['guard'], udayagiri: ['buttons'] };
