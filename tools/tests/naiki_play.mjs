// The practice player for Naiki Devi, used by naiki.mjs and naiki_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
// river: shows the king to both lords, stands before the river, closes the narrow way when all are through, goes forward when they are parched. late: the same, but closes only a minute later.
// rush: rides at the enemy at once. open: stands at the river and never closes the way. early: closes it at once. camp: stays at the tents. idle: nothing.
import * as file from '../../js/missions/naiki.js';
import { withVillage } from './village_play.mjs';
import ABU from '../../js/lands/kasahrada.js';
export const GOOD = { kasahrada: ['river', 'late'] }, BAD = { kasahrada: ['rush', 'open', 'early', 'camp', 'idle'] };
import { O } from '../../js/missions/kit.js';
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), S = (x, y) => ({ x: x + O, y: y + O });
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const march = (g, us, to, slack = 5) => { for (const u of us) if (!u.order && far(u, to) > slack) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 6) g.cmdMove([u], to.x, to.y, false); };

export const PLAY = {
  kasahrada(g, mode, me) {
    const T = g.task, Q = me.find((u) => u.type === 'naiki'), acts = file.kasahrada.acts(g).length > 0, foes = men(g, 1), H = file.HEAD, line = { x: H.x + 3, y: H.y - 1 }, stand = { x: H.x + 5, y: H.y + 5 };
    if (mode === 'idle' || !Q) return;
    const rest = me.filter((u) => u !== Q && !u.lock);
    if (mode === 'camp') { if (acts && g.time > 196) file.kasahrada.act(g, 'shut'); march(g, rest, S(...ABU.marks.Camp), 6); return; }
    if (mode === 'rush') { const f = nearest(Q, foes); march(g, [Q, ...rest], f || S(...ABU.marks.Middle), 2); if (acts && g.time > 196) file.kasahrada.act(g, 'shut'); return; }
    if (acts && ((mode === 'early' && g.time > 50) || (mode === 'river' && g.time > 196) || (mode === 'late' && g.time > 256))) file.kasahrada.act(g, 'shut');
    const go = T.dry > 0.72 || T.go; if (T.dry > 0.72) T.go = 1; if (T.dry < 0.45) T.go = 0;
    if (!T.met[0]) flee(g, Q, S(56, 52)); else if (!T.met[1]) flee(g, Q, S(36, 62)); else if (Q.hp < Q.maxHp * 0.4) flee(g, Q, S(...ABU.marks.Camp)); else if (far(Q, stand) > 5 && !go) flee(g, Q, stand); else if (go) march(g, [Q], nearest(Q, foes) || line, 6);
    if (go) { const f = nearest(line, foes); if (f) march(g, rest, f, 1); } else march(g, rest, line, 6);
  },
};
PLAY.kasahrada = withVillage(PLAY.kasahrada, { build: ['barracks', 'range', 'stable'], train: { swordsman: 2, spearman: 3, archer: 2, rajput: 2 }, villagers: 12 }); // opens with a village
