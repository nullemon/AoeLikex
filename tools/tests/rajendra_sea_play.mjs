// The practice player for The War Gate (js/missions/rajendra_sea.js), used by chola.mjs.
// srivijaya: round (sixteen stay with the ships; the others go round through the dark fields, storm the sleeping palace, ten work at the gate while the rest keep the town off them, and all walk the gate back),
// bank (the same, but straight along the bank road through the harbour), all (round, but nobody stays with the ships), holy (round, but they gather on the monastery ground before the attack), idle.
import * as file from '../../js/missions/rajendra_sea.js';
import { spot } from '../../js/missions/pratap_land.js';
export const GOOD = { srivijaya: ['round'] }, BAD = { srivijaya: ['bank', 'all', 'holy', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const go = (g, us, to, slack = 3, fight = false) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (fight && u.order.t === 'attack' ? false : u.order.t === 'attack' || Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > 3))); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const WAY = [[82, 30], [60, 24], [30, 36], [27, 68]].map(([x, y]) => spot(x, y));
export const PLAY = {
  srivijaya(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, P = file.srivijaya.places, foes = men(g, 1), L = g.ents.find((u) => u.type === 'wargateload' && !u.dead); me = me.filter((u) => u !== L).sort((a, b) => a.id - b.id);
    const stay = [...me.filter((u) => u.type === 'fleetcommander'), ...(mode === 'all' ? [] : [...me.filter((u) => u.type === 'archer').slice(0, 8), ...me.filter((u) => u.type === 'spearman')])], raid = me.filter((u) => !stay.includes(u));
    if (stay.length) { const f = foes.filter((u) => far(u, P.LANDING) < 13).sort((a, b) => far(a, P.LANDING) - far(b, P.LANDING))[0]; go(g, stay, f || { x: P.LANDING.x - 2, y: P.LANDING.y - 1 }, f ? 2 : 5, true); }
    if (!raid.length) return; const here = mid(raid);
    if (T.gate === 'load' && L) { const f = foes.filter((u) => far(u, L) < 13).sort((a, b) => far(a, L) - far(b, L))[0]; go(g, raid.slice(0, 8), L, 3); go(g, raid.slice(8), f || L, f ? 2 : 3.5, true); return; }
    if (T.king === 'taken') { const f = foes.filter((u) => far(u, P.GATE) < 20).sort((a, b) => far(a, P.GATE) - far(b, P.GATE))[0]; go(g, raid.slice(0, 10), P.GATE, 3); go(g, raid.slice(10), f || { x: P.GATE.x, y: P.GATE.y - 6 }, f ? 2 : 4, true); return; }
    if (mode === 'bank') { go(g, raid, P.GATE, 4, true); return; }
    const way = mode === 'holy' ? [...WAY, spot(11, 76), P.HOLY] : WAY; T.bot ??= 0; if (T.bot < way.length && far(here, way[T.bot]) < (mode === 'holy' && T.bot === way.length - 1 ? 2.5 : 6)) T.bot++;
    if (mode === 'holy' && T.bot > WAY.length && !T.alarm) { go(g, raid, P.HOLY, 2); return; } // they wait there for the stragglers
    if (T.bot < way.length && !T.alarm) go(g, raid, way[T.bot], 3); else go(g, raid, P.GATE, 4, true);
  },
};
