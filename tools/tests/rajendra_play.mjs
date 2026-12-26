// The practice player for the campaign of Emperor Rajendra Chola, used by chola.mjs.
// maski: east (the spare troops go to Vengi at once, storm the gate with the general, and march back as soon as the half brother leaves; at the river the emperor's men stand behind the ford that is tested),
// late (the same, but the spare troops leave only after the third test of the fords), forget (east at once, and they stay there), stay (the spare troops never leave the river; the general waits),
// alone (the same, and the general attacks Vengi without them), idle.
import * as file from '../../js/missions/rajendra.js';
export const GOOD = { maski: ['east'] }, BAD = { maski: ['late', 'forget', 'stay', 'alone', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const go = (g, us, to, slack = 3, fight = false) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (fight && u.order.t === 'attack' ? false : Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > 3))); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
export const PLAY = {
  maski(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, P = file.maski.places, M = g.mission, foes = men(g, 1), K = me.find((u) => u.type === 'rajendra'), N = g.ents.find((u) => u.type === 'rajarajanarendra' && !u.dead);
    const spare = me.filter((u) => u.spare), W = me.filter((u) => P.west(u) && !u.spare && u !== K), E = me.filter((u) => !P.west(u) && !u.spare && u !== N);
    // ---- when the spare troops move
    const sends = mode === 'east' || mode === 'forget' || (mode === 'late' && g.time > 235);
    if (sends && T.where === 'west' && !T.going && !T.throne) M.act(g, 'east');
    if ((mode === 'east' || mode === 'late') && T.where === 'east' && !T.going && T.left) M.act(g, 'west');
    // ---- Vengi
    const storm = mode === 'alone' ? g.time > 40 : T.where === 'east' && !T.going, here = [...E, ...spare.filter((u) => !P.west(u) && T.where === 'east' && !T.going)];
    if (!T.left) { if (storm) { const body = here.filter((u) => far(u, P.GATE) > 16).length > here.length * 0.3 && !here.some((u) => g.time - (u.lastHit || -99) < 3) ? { x: P.GATE.x + 4, y: P.GATE.y + 12 } : foes.some((f) => f.town && far(f, P.GATE) < 9) ? P.GATE : P.VENGI; go(g, here, body, 4, true); if (N) go(g, [N], P.ARAIYAN, 4); } else if (g.time > 20 && !T.said.sortie) { go(g, E, P.ARAIYAN, 6, true); if (N) go(g, [N], { x: P.ARAIYAN.x, y: P.ARAIYAN.y + 4 }, 3); } else if (N && T.said.sortie) go(g, [N], P.EASTROAD, 3); }
    else if (!T.throne && N) go(g, [N], P.HALL, 2);
    // ---- the river: the emperor's men behind the ford that has more enemies before it, the spare troops behind the other
    const count = [0, 1].map((k) => foes.filter((f) => f.way === k && !f.back).length), k = count[1] > count[0] ? 1 : 0, back = spare.filter((u) => P.west(u) && T.where === 'west' && !T.going);
    if (count[0] + count[1] === 0) { go(g, W, P.CAMP, 7, true); if (back.length) go(g, back, T.said.soon ? P.POSTS[1] : P.SPARE, 6, true); if (K) go(g, [K], T.said.soon ? { x: P.POSTS[0].x + 4, y: P.POSTS[0].y + 5 } : P.CAMP, 4); if (T.said.soon) go(g, W, P.POSTS[0], 5, true); }
    else if (back.length && count[1 - k]) { go(g, W, P.POSTS[0], 5, true); go(g, back, P.POSTS[1], 5, true); } else { go(g, W, P.POSTS[k], 5, true); if (back.length) go(g, back, P.POSTS[k], 6, true); }
    if (K) { K.weak = K.hp < K.maxHp * (K.weak ? 0.8 : 0.5); if (K.weak) go(g, [K], P.HOME.x ? { x: P.CAMP.x + 5, y: P.CAMP.y + 9 } : P.CAMP, 3); else if (count[0] + count[1] && W.length) go(g, [K], { x: W.reduce((s, u) => s + u.x, 0) / W.length + 3, y: W.reduce((s, u) => s + u.y, 0) / W.length + 4 }, 4); }
  },
};
