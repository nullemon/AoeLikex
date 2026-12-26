// The practice players for Itakhuli (js/missions/lachit_itakhuli.js), run by tools/tests/legend.mjs.
// water: the band climbs by night, pours water into the guns that no guard is near, fills the pots at the bank and comes down before morning; then swordsmen by the ladders, the gate from inside, everybody in.
// dry: the same storm without the night's work. rush: everybody at the ladders in the dark, at once. idle: nothing.
import { itakhuli } from '../../js/missions/lachit_itakhuli.js';
export const GOOD = { itakhuli: ['water'] }, BAD = { itakhuli: ['dry', 'rush', 'idle'] };
const P = itakhuli.places, far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const walk = (g, us, to, slack = 1.2, fight = false) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' || !fight) && (u.order.x === undefined || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 1.5))); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
export const PLAY = {
  itakhuli(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, band = me.filter((u) => u.band), army = me.filter((u) => !u.band), L = army.find((u) => u.type === 'lachit'), foes = g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 1 && e.gar);
    // ---- the night
    const watch = foes.filter((u) => !u.sleeps), danger = (p, r) => watch.some((v) => far(v, p) < r), home = g.time > T.dawn - 40 || T.loud || mode !== 'water' || T.guns.every((G) => G.wet);
    for (const u of band) {
      if (mode !== 'water') continue;
      if (u.up <= 0) { if (home) walk(g, [u], { x: P.BANK.x - 0.5, y: P.BANK.y - 2 }); else walk(g, [u], u.pot ? P.FOOT : P.BANK, 1.5); continue; }
      if ((home || !u.pot) && u.up === 2 && u.x > P.GUNS[4].x - 2.3 && u.y > P.GUNS[4].y + 4.2) { walk(g, [u], { x: P.GUNS[4].x - 2.8, y: P.GUNS[4].y + 4.0 }, 0.7); continue; }
      if (home || !u.pot) { const W = u.x < P.TOP.x - 0.4 && u.y > P.TOP.y + 2, gy = P.GUNS[2].y + 3.1; if (u.up === 1) walk(g, [u], { x: P.TOP.x + 2.8, y: P.TOP.y - 1 }, 0.8); else if (W && u.y > gy) walk(g, [u], { x: P.GUNS[2].x + 2.6, y: gy - 1.6 }, 0.8); else walk(g, [u], P.TOP, 0.9); continue; }
      // a round is dangerous where it is, on the way to its next corner, and on the way after that when it is about to set out
      const rounds = watch.filter((v) => v.round !== undefined), gates = watch.filter((v) => v.round === undefined), lit = (p) => P.FIRES.some((f) => far(f, p) < 3.5);
      const seg = (p, a, b) => { const dx = b.x - a.x, dy = b.y - a.y, t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy); };
      const round = (v, p, d) => { const R = P.ROUNDS[v.round], c = R[v.leg], n = R[(v.leg + 1) % R.length], soon = far(v, c) < 1.8 && (v.rest || 0) > P.REST[g.difficulty] - d; return Math.min(seg(p, v, c), soon ? seg(p, c, n) : 99); };
      const safe = (p, r = 3.7, d = 7) => !(lit(p) && watch.some((v) => far(v, p) < 7.6)) && !rounds.some((v) => round(v, p, d) < r) && !gates.some((v) => far(v, p) < 2.1);
      const stand = (p, k) => ({ x: p.x + (k === 2 ? 1.3 : ((u.id % 3) - 1) * 0.9), y: p.y + (k === 2 ? 0.2 + (u.id % 2) * 0.8 : 1.1) });
      const west = (p) => p.x < P.TOP.x - 0.4 && p.y > P.TOP.y + 2, gateY = P.GUNS[2].y + 3.1, lane = P.GUNS[2].x + 2.6; // the strip inside the west gate: past the watch only along the houses
      const se = (p) => p.x > P.GUNS[4].x - 2.3 && p.y > P.GUNS[4].y + 4.2, door = { x: P.GUNS[4].x - 2.8, y: P.GUNS[4].y + 4.0 }; // the corner beyond the land gate: round the watch, through the yard
      const to = (p, slack) => { if (se(p) !== se(u) && far(u, door) > 1) return walk(g, [u], door, 0.7); if (west(p) !== west(u) || (west(p) && (p.y > gateY) !== (u.y > gateY))) { const side = west(u) ? (u.y > gateY ? 1.4 : -1.4) : -1.4, way = { x: lane, y: gateY + (far(u, { x: lane, y: gateY + side }) < 0.9 ? -side : side) }; if (!west(u) && !west(p)) return walk(g, [u], p, slack); if (!west(u)) return walk(g, [u], { x: lane, y: gateY - 1.6 }, 0.8); if (!west(p) && u.y <= gateY) return walk(g, [u], p, slack); return walk(g, [u], way, 0.8); } walk(g, [u], p, slack); };
      const open = P.GUNS.map((p, k) => ({ p, k })).filter(({ p, k }) => !T.guns[k].wet && safe(stand(p, k), 3.7, far(u, p) < 3 ? 4 : 9)), begun = open.find(({ k }) => T.guns[k].w > 0), t = begun || open.sort((a, b) => far(a.p, u) - far(b.p, u))[0];
      if (t) to(stand(t.p, t.k), 0.6);
      else if (!safe(u, 4.2, 9)) { const least = (p) => Math.min(...gates.map((v) => far(v, p) + 2), ...rounds.map((v) => round(v, p, 12))), spots = [{ x: P.TOP.x + 1, y: P.TOP.y + 0.4 }, { x: P.TOP.x + 0.6, y: P.TOP.y - 2.6 }, { x: P.GUNS[3].x + 0.4, y: P.GUNS[3].y + 1.1 }, { x: P.GUNS[2].x + 1.2, y: P.GUNS[2].y + 0.4 }, { x: P.TOP.x + 5, y: P.TOP.y + 0.6 }, { x: P.GUNS[5].x + 0.9, y: P.GUNS[5].y + 1.1 }].filter((p) => !lit(p) && se(p) === se(u) && west(p) === west(u) && (!west(u) || (p.y > gateY) === (u.y > gateY))).sort((a, b) => least(b) - least(a)); if (spots[0] && least(spots[0]) > least(u) + 0.5) to(spots[0], 1); }
    }
    // ---- the storm
    if (T.day && !T.day0) T.day0 = g.time; const go = mode === 'rush' || T.day, party = army.filter((u) => u !== L && (mode !== 'water' && mode !== 'dry' || !u.def.projectile || g.time > T.day0 + 12)), rest = army.filter((u) => u !== L && !party.includes(u)), inside = army.filter(P.inFort);
    if (L) walk(g, [L], T.fell && T.back ? P.GATE_IN : P.READY, 3);
    if ((mode === 'dry' && g.time > 30 || mode === 'water' && (T.loud || T.guns.every((G) => G.wet)) && !band.some(P.inFort)) && !T.day && g.mission.acts(g).length) g.mission.act(g, 'dawn');
    if (!go || (g.time < T.again && !T.open)) { walk(g, army.filter((u) => u !== L && !P.inFort(u)), P.READY, 6); if (!go) return; }
    if (T.open) { const ships = foes.filter((v) => v.relief); walk(g, [...party, ...rest], T.fell || ships.some(P.inFort) ? P.WEST_IN : P.HALL, T.fell ? 3.5 : 5, true); return; }
    walk(g, mode === 'rush' ? [...rest, ...party.filter((u) => !P.inFort(u))] : party.filter((u) => !P.inFort(u)), P.LADDER, 1.6);
    if (mode !== 'rush') walk(g, rest, P.READY, 6); const busy = foes.filter((v) => !v.sleeps && far(v, P.OVER) < 9).length; if (busy < 3 || inside.length > busy * 2.5) walk(g, inside.filter((u) => !u.order || u.order.t !== 'attack'), P.GATE_IN, 2.2, true); // first the men at the ladders, then the gate
  },
};
