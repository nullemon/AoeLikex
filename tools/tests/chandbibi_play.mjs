// The practice player for the campaign of Sultana Chand Bibi, used by pulakeshin.mjs in the same way as pulakeshin_play.mjs.
// ahmednagar: gap (listen at the five places, empty two mines; then she stands behind the gap, the fighters before the masons but not in the holes), crowd (everybody into the gap), away (she stays in the palace), deaf (nobody looks for the mines, the rest as gap), idle.
// sonpet: gather (hold the line by day, by night Suhail Khan rides from troop to troop, in the morning everybody against Rahim), sit (the same, but nobody looks for the scattered men), fires (all torches burn, Suhail Khan stays), idle.
import * as file from '../../js/missions/chandbibi.js';
import { withVillage } from './village_play.mjs';
export const GOOD = { ahmednagar: ['gap'], sonpet: ['gather'] }, BAD = { ahmednagar: ['crowd', 'away', 'idle'], sonpet: ['sit', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to, slack = 2) => { if (far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3)) g.cmdMove([u], to.x, to.y, false); };
export const PLAY = {
  ahmednagar(g, mode, me) {
    const T = g.task, C = me.find((u) => u.type === 'chandbibi'), arms = me.filter((u) => u !== C && u.type !== 'villager'), masons = me.filter((u) => u.type === 'villager'); if (mode === 'idle' || !C) return;
    if (T.s === 'dig') {
      if (mode === 'deaf') return; const crew = masons.concat(arms.filter((u) => u.type === 'swordsman').slice(0, 6)), open = T.mines.map((m, k) => k).filter((k) => !T.mines[k].done), hot = open.filter((k) => T.mines[k].heard);
      if (g.time > 122 || T.boom) { for (const u of me) flee(g, u, { x: file.COURT.x - 5, y: file.COURT.y }, 5); return; }
      crew.forEach((u, n) => { const k = hot.length ? hot[0] : open[n % open.length]; if (k !== undefined) flee(g, u, file.EARS[k], 1.6); }); return;
    }
    if (mode === 'away') flee(g, C, file.PALACE, 4); else flee(g, C, C.hp < C.maxHp * 0.45 ? { x: file.GAP.x - 7, y: file.GAP.y } : { x: file.GAP.x - 4.5, y: file.GAP.y }, 1.5);
    if (mode === 'crowd') { march(g, me.filter((u) => u !== C), file.GAP, 1.2); return; }
    const foes = men(g, 1).filter((f) => file.within(f) && far(f, file.GAP) < 14);
    arms.forEach((u, n) => { const shoots = u.def.projectile, spot = { x: file.GAP.x - (shoots ? 6 : 2.6), y: file.GAP.y - 4 + (n % 8) * 1.15 }; if (foes.length) { if (!u.order || u.order.t === 'move') { const f = foes.reduce((b, q) => (far(q, u) < far(b, u) ? q : b)); if (!shoots || far(f, u) > 6) march(g, [u], f, 1); } } else march(g, [u], spot, 1.6); });
    for (const u of masons) if (!u.order) flee(g, u, { x: file.GAP.x - 5, y: file.GAP.y }, 3);
  },
  sonpet(g, mode, me) {
    const T = g.task, S = me.find((u) => u.type === 'suhail'), foes = men(g, 1), army = me.filter((u) => u !== S && !u.gun), R = foes.find((u) => u.lord); if (mode === 'idle' || !S) return;
    if (T.s === 'day') { for (const u of army) { u.home ||= { x: u.x, y: u.y }; const f = foes.filter((q) => q.storm && far(q, u.home) < 11).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } else march(g, [u], u.home, 2); } flee(g, S, { x: file.SUHAIL.x + 3, y: file.SUHAIL.y + 4 }); return; }
    if (T.s === 'night') {
      if (mode === 'sit') { flee(g, S, file.SUHAIL, 3); return; }
      if (mode === 'fires') { flee(g, S, file.SUHAIL, 3); army.forEach((u, n) => flee(g, u, file.TORCHES[n % 4], 1)); return; }
      const lost = g.ents.filter((u) => u.kind === 'unit' && !u.dead && u.owner === 0 && u.lost); if (!lost.length) { for (const u of me) if (!u.gun) flee(g, u, { x: file.SUHAIL.x + 6, y: file.SUHAIL.y + 6 }, 4); return; } // away from the fire
      const n = lost.reduce((b, u) => (far(u, S) < far(b, S) ? u : b)); const by = foes.filter((f) => far(f, S) < 7), men = army.filter((u) => far(u, S) < 12); if (by.length && men.length) { for (const u of men) if (!u.order || u.order.t !== 'attack') march(g, [u], by[0], 1); flee(g, S, { x: S.x + (S.x - by[0].x), y: S.y + (S.y - by[0].y) }, 1); } else { if (men.length > 3 || !army.length) flee(g, S, n, 4); for (const u of army) if (far(u, S) > 4) march(g, [u], S, 3); } return;
    }
    if (army.length && g.time < T.t2 + 22) { march(g, army, { x: file.RAHIM.x + 13, y: file.RAHIM.y + 13 }, 6); flee(g, S, { x: file.RAHIM.x + 17, y: file.RAHIM.y + 17 }, 4); return; }
    for (const u of army) { const f = foes.filter((q) => far(q, u) < 14).sort((a, b) => far(a, u) + (a.lord ? -4 : 0) - far(b, u) - (b.lord ? -4 : 0))[0]; if (!u.order || u.order.t !== 'attack') march(g, [u], f || R || file.RAHIM, 1); }
    if (S.hp < S.maxHp * 0.5) flee(g, S, { x: file.RAHIM.x + 20, y: file.RAHIM.y + 20 }); else if (army.length) march(g, [S], army.reduce((s, u) => ({ x: s.x + u.x / army.length, y: s.y + u.y / army.length }), { x: 3, y: 3 }), 4);
  },
};
PLAY.ahmednagar = withVillage(PLAY.ahmednagar, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 3 }, villagers: 12 }); // opens with a village
PLAY.sonpet = withVillage(PLAY.sonpet, { build: ['barracks', 'stable', 'range'], train: { swordsman: 2, spearman: 2, archer: 1, bijapurhorse: 3 }, villagers: 12 }); // opens with a village
