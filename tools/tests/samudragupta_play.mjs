// The practice player for chapters 2 and 3 of Samrat Samudragupta, used by pulakeshin.mjs.
// forestkings: paths (by the back paths to four kings, everybody at the king himself, then the great king), three (only the three southern ones), front (by the roads, at whoever stands there), rush (straight at the great king), idle.
// kanchi: mercy (one king after another, all set free, then the battle in the open), one (keeps the first), keep (keeps all three), gate (straight at the gate), idle.
// puri (Pulakeshin II, chapter 2): ebb (everybody over the western ford at low water, the quay, the ships, then the town), half (only half the men go over), town (over the middle ford straight at the town), slow (starts for the ford only when the water falls), idle.
import { O } from '../../js/missions/kit.js';
import * as file from '../../js/missions/samudragupta_far.js';
import { withVillage } from './village_play.mjs';
import * as sea from '../../js/missions/pulakeshin_puri.js';
export const GOOD = { forestkings: ['paths'], kanchi: ['mercy'], puri: ['ebb'] }, BAD = { forestkings: ['front', 'rush', 'idle'], kanchi: ['keep', 'gate', 'idle'], puri: ['town', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to, slack = 2) => { if (far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3)) g.cmdMove([u], to.x, to.y, false); };
const at = (g, us, foe) => { const w = us.filter((u) => !u.order || u.order.id !== foe.id); if (w.length) g.cmdAttack(w, foe); };
const here = (army, p, r = 9) => army.filter((u) => far(u, p) < r).length >= army.length * 0.7, S = (x, y) => ({ x: O + x, y: O + y });
const WAYS = { 3: [S(75, 62), S(87, 72)], 0: [S(75, 62), S(64, 75)], 1: [S(75, 33.6), S(62, 38), S(47, 43)], 2: [S(36, 31), S(34, 24)], 4: [S(58, 82)] }, FRONTS = { 3: [S(107, 63)], 0: [S(66, 54)], 1: [S(42, 25)], 2: [S(45, 4)], 4: [S(60, 80)] };
let game = null, step = 0, turn = 0;
export const PLAY = {
  puri(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'pulakeshin'), all = me.filter((u) => u !== P), foes = men(g, 1).filter(sea.across), w = sea.tide(g.time); if (mode === 'idle' || !P) return;
    const army = all.filter((u, n) => mode !== 'half' || n % 2 || sea.across(u)), F = sea.FORDS[mode === 'town' ? 1 : 0], C = sea.CAMP, q = far(F, C), wait = { x: F.x + ((C.x - F.x) / q) * 8, y: F.y + ((C.y - F.y) / q) * 8 }, here = army.filter(sea.across), strong = T.own[1] && (here.length > 52 || g.time > 215) || T.on; if (strong && mode !== 'half') T.on = 1;
    const quay = sea.QUAYS[1].at, to = mode === 'town' || strong ? (T.lord || foes.filter((u) => far(u, sea.TOWN) < 13).length < 5 ? sea.QUAYS[2].at : sea.TOWN) : quay;
    for (const u of army) {
      if (!sea.across(u)) { if (w.low && w.left > 14) flee(g, u, { x: F.x - ((C.x - F.x) / q) * 6, y: F.y - ((C.y - F.y) / q) * 6 }, 1); else if (mode !== 'slow' && !g.map.passableAt(F.x, F.y)) flee(g, u, wait, 4); else flee(g, u, wait, 6); continue; }
      const f = foes.filter((e) => far(e, u) < (to === quay ? 9 : 12)).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } else march(g, [u], to, 4);
    }
    const b = here.length > 8 ? { x: here.reduce((s, u) => s + u.x, 0) / here.length, y: here.reduce((s, u) => s + u.y, 0) / here.length } : null;
    if (!sea.across(P)) { if (b && w.low && w.left > 12) flee(g, P, quay, 3); else if (!w.low || !b) flee(g, P, wait, 4); } else if (b) { const e = foes.filter((u) => far(u, b) < 16), m = e.length ? { x: e.reduce((s, u) => s + u.x, 0) / e.length, y: e.reduce((s, u) => s + u.y, 0) / e.length } : null, d = m ? Math.max(1, far(m, b)) : 1; flee(g, P, m ? { x: b.x + ((b.x - m.x) / d) * 6, y: b.y + ((b.y - m.y) / d) * 6 } : b, 4); }
  },
  forestkings(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'samudragupta'), army = me.filter((u) => u !== P); if (mode === 'idle' || !P) return; if (game !== g && g.time < 5) { step = 0; turn = 0; } game = g;
    const list = mode === 'rush' ? [4] : mode === 'three' ? [3, 0, 4] : [3, 0, 1, 2, 4]; while (turn < list.length - 1 && T.k[list[turn]] > 1) { turn++; step = 0; }
    const k = list[turn], way = (mode === 'front' ? FRONTS : WAYS)[k], lord = g.ents.find((u) => u.kind === 'unit' && u.lord && u.k === k && u.owner === 1 && !u.dead); if (!lord) return;
    if (step < way.length) { if (mode === 'front') march(g, army, way[step], 5); else for (const u of army) flee(g, u, way[step], 4); { const m = { x: army.reduce((s, u) => s + u.x, 0) / army.length, y: army.reduce((s, u) => s + u.y, 0) / army.length }; flee(g, P, m, 5); } if (here(army, way[step])) step++; return; }
    if (mode === 'front' || k === 4) { const foes = men(g, 1); for (const u of army) { const f = foes.filter((q) => far(q, u) < 12).sort((a, b) => far(a, u) - far(b, u))[0] || lord; if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } }
    if (mode !== 'front' && (k !== 4 || (!T.shield && g.time % 6 < 2))) at(g, k === 4 ? army.filter((u) => u.def.projectile || far(u, lord) < 7) : army, lord);
    const E = way[way.length - 1], q = Math.max(1, far(E, lord)); flee(g, P, { x: E.x + ((E.x - lord.x) / q) * 7, y: E.y + ((E.y - lord.y) / q) * 7 }, 3);
  },
  kanchi(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'samudragupta'), army = me.filter((u) => u !== P && u.type !== 'supplycart'), foes = men(g, 1); if (mode === 'idle' || !P) return; if (game !== g && g.time < 5) step = 0; game = g;
    const w = T.k.indexOf(2); if (w >= 0) g.mission.act(g, mode === 'keep' || (mode === 'one' && w === 0) ? 'keep' : 'free');
    const k = T.k.findIndex((s) => s < 2), open = T.k.every((s) => s === 3), to = mode === 'gate' || k < 0 ? (open ? { x: file.FIELD.x - 1, y: file.FIELD.y - 5 } : g.ents.some((b) => b.gate && b.type === 'gate_x' && !b.dead) ? { x: file.GATE.x + 1, y: file.GATE.y - 3 } : file.CITY) : file.LORDS[k].at;
    const gate = g.ents.find((b) => b.gate && b.type === 'gate_x' && !b.dead && !b.fled), line = army.filter((u) => far(u, to) < 24), ready = line.length > army.length * 0.6;
    army.forEach((u, n) => {
      const f = foes.filter((q) => far(q, u) < 10).sort((a, b) => far(a, u) - far(b, u))[0];
      if (f) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); }
      else if ((mode === 'gate' || (k < 0 && !open)) && gate && far(u, gate) < 9) { if (!u.order || u.order.t === 'move') g.cmdAttack([u], gate); }
      else if (mode !== 'gate' && k >= 0 && !ready && far(u, to) < 19) { if (u.order) return; } else march(g, [u], to, 4);
    });
    const mid = army.length ? { x: army.reduce((s, u) => s + u.x, 0) / army.length, y: army.reduce((s, u) => s + u.y, 0) / army.length } : P; const near = foes.filter((q) => far(q, mid) < 16), e = near.length ? { x: near.reduce((s, u) => s + u.x, 0) / near.length, y: near.reduce((s, u) => s + u.y, 0) / near.length } : null, q = e ? Math.max(1, far(mid, e)) : 1; flee(g, P, e ? { x: mid.x + ((mid.x - e.x) / q) * 8, y: mid.y + ((mid.y - e.y) / q) * 8 } : mid, 4);
  },
};
PLAY.kanchi = withVillage(PLAY.kanchi, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
PLAY.puri = withVillage(PLAY.puri, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
PLAY.forestkings = withVillage(PLAY.forestkings, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
