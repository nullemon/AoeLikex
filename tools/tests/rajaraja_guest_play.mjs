// The practice player for The Guest Who Was a King (js/missions/rajaraja_guest.js), used by chola.mjs.
// saktivarman: seen (village after village with the guest behind the soldiers, he rides in when it is quiet; when Bhima comes the soldiers stand between and close round him when he rides out; then the third village and the hall),
// straight (everybody straight to the hall), grain (as seen, but the grain of every village is taken), front (as seen, but the guest rides in front), idle.
import * as file from '../../js/missions/rajaraja_guest.js';
export const GOOD = { saktivarman: ['seen'] }, BAD = { saktivarman: ['straight', 'grain', 'front', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const go = (g, us, to, slack = 3, fight = false) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (fight && u.order.t === 'attack' ? false : u.order.t === 'attack' || Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > 3))); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
export const PLAY = {
  saktivarman(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, P = file.saktivarman.places, S = me.find((u) => u.type === 'saktivarman'), army = me.filter((u) => u !== S), foes = men(g, 1); if (!S || !army.length) return;
    const here = mid(army), behind = (from, d) => { const q = far(here, from) || 1; return { x: here.x + (here.x - from.x) / q * d, y: here.y + (here.y - from.y) / q * d }; };
    if (mode === 'straight') { go(g, army, P.HALL, 4, true); go(g, [S], T.bhima === 'beaten' ? P.HALL : here, 3); return; }
    if (mode === 'grain' && me.some((u) => u.hp < u.maxHp * 0.8)) { const a = g.mission.acts(g)[0]; if (a) g.mission.act(g, a.key); } // whenever somebody is hurt and a granary is near
    const host = foes.filter((u) => u.host), close = host.filter((u) => far(u, here) < 30);
    if (T.bhima === 'march' && host.length) { // stand between him and the guest
      const c = mid(close.length ? close : host); if (close.length) go(g, army, T.rash ? S : c, 3, true); else go(g, army, here, 6, true);
      if (mode === 'front') go(g, [S], c, 2); else if (!T.rash) go(g, [S], behind(c, 13), 3); return;
    }
    const order = [0, 1, 3, 2], k = order.find((n) => T.v[n].state === 'open' || T.v[n].state === 'held');
    if (T.won >= P.WANT || k === undefined) { if (T.bhima === 'beaten') { go(g, army, P.HALL, 5, true); go(g, [S], far(here, P.HALL) < 12 ? P.HALL : here, 3); } else { go(g, army, P.CAMP, 5, true); go(g, [S], behind(P.CAMP, 12), 3); } return; }
    if (T.won >= 2 && T.bhima === 'camp') return; // he is coming: wait where we are
    const v = P.VILLAGES[k], quiet = T.v[k].state === 'open' && !foes.some((u) => far(u, v.at) < 11); go(g, army, v.at, 4, true);
    if (mode === 'front') go(g, [S], v.at, 2); else go(g, [S], quiet && far(here, v.at) < 9 ? v.at : far(here, v.at) < 14 ? behind(v.at, 11) : here, 2);
  },
};
