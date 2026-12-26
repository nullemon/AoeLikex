// The practice player for The River Behind Him (js/missions/rajaraja_river.js), used by chola.mjs.
// satyashraya: together (men on foot go first in one body and the elephants walk in their middle; when the banner goes back, straight to the ford, the spearmen and elephants hold its north end until the others are over),
// alone (the elephants go in ahead of everybody), stay (together, but after the banner has gone back they stay and fight whoever comes), late (together, but they rest two minutes before they turn for home), idle.
import * as file from '../../js/missions/rajaraja_river.js';
export const GOOD = { satyashraya: ['together'] }, BAD = { satyashraya: ['alone', 'stay', 'late', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const walk = (g, us, to, slack = 3) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const march = (g, us, to, slack = 4) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > 4))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
export const PLAY = {
  satyashraya(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, P = file.satyashraya.places, K = me.find((u) => u.type === 'rajaraja'), foes = men(g, 1);
    const tuskers = me.filter((u) => u.def.cls === 'elephant'), foot = me.filter((u) => u.def.cls === 'inf' && u !== K), bows = me.filter((u) => u.def.cls === 'archer'), body = foot.length ? mid(foot) : K || me[0];
    if (T.part === 1) {
      const aim = foes.some((u) => u.van === 1) ? P.VAN : foes.some((u) => u.van === 2) ? P.SECOND : P.LINE, near = foes.filter((u) => far(u, body) < 9).length;
      if (mode === 'alone') { march(g, tuskers, aim, 3); const met = tuskers.some((u) => foes.some((f) => far(f, u) < 4)); if (met) T.botMet ??= g.time; if (!tuskers.length || (T.botMet && g.time > T.botMet + 40)) { march(g, foot, aim, 3); march(g, bows, aim, 6); } if (K) walk(g, [K], body, 6); return; }
      // the elephants set the pace: the men on foot walk a few steps before them, never further
      const herd = tuskers.length ? mid(tuskers) : body, d = far(herd, aim) || 1, lead = d < 6 ? aim : { x: herd.x + (aim.x - herd.x) * 4 / d, y: herd.y + (aim.y - herd.y) * 4 / d }, met = foes.some((u) => far(u, herd) < 7);
      march(g, tuskers, aim, 2); const order = foot.slice().sort((a, b) => a.id - b.id), beside = order.slice(0, tuskers.length * 5), free = order.slice(tuskers.length * 5); tuskers.forEach((E, j) => march(g, beside.slice(j * 5, j * 5 + 5), E, 1.8)); march(g, free, met ? aim : lead, 2.5); // five men walk beside each elephant
      march(g, bows, { x: herd.x - (aim.x - herd.x) * 2 / d, y: herd.y - (aim.y - herd.y) * 2 / d }, 3); if (K) walk(g, [K], { x: herd.x - (aim.x - herd.x) * 5 / d, y: herd.y - (aim.y - herd.y) * 5 / d }, 3); return;
    }
    T.botT ??= g.time; if (mode === 'stay') { march(g, me.filter((u) => u !== K), P.LINE, 6); if (K) walk(g, [K], body, 5); return; } if (mode === 'late' && g.time < T.botT + 120) return;
    // home: the swordsmen and spearmen clear the north end of the ford, the archers and the emperor go over behind them, the spearmen and elephants hold the bank until the others are across
    const atFord = foes.filter((u) => far(u, P.BANK) < 7), guards = me.filter((u) => u.type === 'cholaguard' || u.def.cls === 'elephant'), rest = me.filter((u) => !guards.includes(u)), wait = { x: P.BANK.x - 6, y: P.BANK.y - 6 };
    const north = rest.filter((u) => far(u, P.SOUTH) > 7).length, shut = atFord.length >= 3;
    for (const u of rest) { if (shut && u.type === 'swordsman') { if (far(u, P.BANK) < 12) march(g, [u], P.BANK, 2); else walk(g, [u], P.BANK, 4); } else if (shut && far(u, P.BANK) > 5 && far(u, P.SOUTH) > far(P.BANK, P.SOUTH)) walk(g, [u], wait, 3); else walk(g, [u], P.SOUTH, 2); }
    if (north > 2) { for (const u of guards) { if (far(u, P.BANK) > 9) walk(g, [u], P.BANK, 4); else march(g, [u], P.BANK, 4); } } else walk(g, guards, P.SOUTH, 2);
  },
};
