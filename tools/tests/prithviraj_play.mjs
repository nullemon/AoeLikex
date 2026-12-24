// The practice players for the campaign of Prithviraj Chauhan, used by prithviraj.mjs and prithviraj_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
import * as file from '../../js/missions/prithviraj.js';
const O = 29;
export const GOOD = { gudapura: ['trust'] }, BAD = { gudapura: ['order', 'alone', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), S = (x, y) => ({ x: x + O, y: y + O }), slant = (s, d) => S((s + d) / 2, (s - d) / 2);
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o), one = (g, type) => men(g, 0).find((u) => u.type === type);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const march = (g, us, to, slack = 5) => { for (const u of us) if (!u.order && far(u, to) > slack) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4) g.cmdMove([u], to.x, to.y, false); };
const send = (g, us, to, hit = true) => { for (const u of us) if (far(u, to) > 4 && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 6))) g.cmdMove([u], to.x, to.y, hit); };

export const PLAY = {
  gudapura(g, mode, me) {
    const T = g.task, P = one(g, 'prithviraj'); if (mode === 'idle' || !P || T.won) return;
    const own = me.filter((u) => u.chief === undefined && u !== P), of = (k) => me.filter((u) => u.chief === k), live = [0, 1, 2].filter((k) => !T.g[k].gone && of(k).length), foes = men(g, 1), gate = g.ents.find((b) => b.def.door && b.owner === 1 && !b.dead && b.def.h === 1 && b.y > O + 40) || null;
    const storm = (us) => { for (const u of us) { const foe = nearest(u, foes.filter((f) => far(f, u) < 6)); if (gate && !(foe && far(foe, u) < 5)) { if (!u.order || u.order.t === 'move') { if (u.def.cls === 'elephant') g.cmdAttack([u], gate); else if (far(u, S(33, 49)) > 5) g.cmdMove([u], O + 33, O + 49, true); } } else if (foe || !gate) { const to = foe || nearest(u, foes.filter((f) => !f.ride)) || S(32, 34); if (!u.order || u.order.t === 'move') g.cmdMove([u], to.x, to.y, true); } } };
    if (mode === 'order') { storm(me.filter((u) => u !== P)); return; }
    if (mode === 'alone') { storm([...own, P]); return; }
    if (P.hp < P.maxHp * 0.45) P.weak = 1; else if (P.hp > P.maxHp * 0.7) P.weak = 0;
    const hurt = P.weak && nearest(P, foes) && far(nearest(P, foes), P) < 8;
    const sortie = foes.find((u) => u.sortie), aim = T.aim ?? (sortie ? sortie.sortie - 1 : undefined);
    if (hurt) { const f = nearest(P, foes); flee(g, P, { x: P.x * 2 - f.x, y: P.y * 2 - f.y }); }
    if (aim !== undefined && live.includes(aim) && !T.g[aim].loyal) { const at = T.g[aim]; if (!hurt) flee(g, P, { x: at.x + 1.5, y: at.y + 2.5 }); send(g, own, at); for (const k of live) if (T.g[k].loyal) send(g, of(k), at); return; }
    if (sortie && far(sortie, P) < 14) { if (!hurt) { send(g, own, sortie); } return; }
    // whoever is hurt goes back to the tents, as long as somebody he obeys tells him to
    const CAMP = [S(36, 64), S(64, 36), S(61, 63)]; for (const k of live) if (T.g[k].loyal || far(P, T.g[k]) < 11) { const us = of(k), part = us.reduce((s, u) => s + u.hp / u.maxHp, 0) / us.length; if (part < 0.62) T.g[k].bot = 1; else if (part > 0.85) T.g[k].bot = 0; if (T.g[k].bot && g.time < 520) { for (const u of us) if (far(u, CAMP[k]) > 5) flee(g, u, CAMP[k]); if (!T.g[k].loyal && !hurt) flee(g, P, CAMP[k]); if (!T.g[k].loyal) return; } }
    // between two sorties: a work outside the walls, with the commander beside it; then the gate, with everybody who follows
    for (const [k, at] of [[0, S(12, 49)], [1, S(49, 12)]]) if (!T.works[k] && live.includes(k) && g.time < 420) {
      const us = of(k), lead = nearest(at, us.filter((u) => u.def.hero)) || us[0]; if (!hurt) { if (far(P, lead) > 5) flee(g, P, lead); else if (us.every((u) => far(u, at) < 12) === false || far(lead, at) > 6) flee(g, P, { x: lead.x, y: lead.y }); }
      if (far(P, lead) < 11) for (const u of us) if (!u.order) g.cmdMove([u], at.x, at.y, true); send(g, own, lead); return;
    }
    if (g.time < 380 && live.filter((k) => T.g[k].loyal).length < Math.min(live.length, 2)) { const k = live.filter((k) => !T.g[k].loyal).sort((a, b) => far(T.g[b], S(33, 50)) - far(T.g[a], S(33, 50)))[0]; if (!hurt) flee(g, P, S(46, 52)); send(g, own, S(46, 52)); return; } // he waits between the camps for the next sortie
    const all = live.filter((k) => (T.g[k].loyal || far(P, T.g[k]) < 11) && !(T.g[k].bot && g.time < 520)), rest = live.filter((k) => !all.includes(k));
    const ele = of(2); if (live.includes(2) && !T.g[2].loyal && far(P, T.g[2]) > 8) { if (!hurt) flee(g, P, T.g[2]); for (const k of live) if (T.g[k].loyal) storm(of(k).filter((u) => u.def.cls !== 'elephant')); return; }
    if (!hurt && live.includes(2) && !T.g[2].loyal) flee(g, P, { x: T.g[2].x + 2, y: T.g[2].y + 2 }); else if (!hurt) { const to = nearest(P, foes); if (to && far(to, P) < 9) march(g, [P], to, 5); else flee(g, P, S(33, 50)); }
    storm([...own, ...all.flatMap(of)]);
  },
};
