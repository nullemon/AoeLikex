// The practice player for the campaign of Rani Durgavati. Used by pulakeshin.mjs and pulakeshin_screens.cjs like hammir_play.mjs.
// bazbahadur: tour (two near villages, back to the pass, then after each attack one more), wait (never leaves the pass), camp (everybody down to the enemy), away (first of all to the farthest village, on to the others, and never back to the pass), idle.
// narrai: lead (shows the Rani to the riders and lets them follow through the village, then the sign), dash (back to the sign as soon as the first ones move), fight (everybody to the mouth at once), stand (the Rani stays in front of them), idle.
import * as file from '../../js/missions/durgavati.js';
export const GOOD = { bazbahadur: ['tour'], narrai: ['lead'] }, BAD = { bazbahadur: ['wait', 'camp', 'away', 'idle'], narrai: ['dash', 'fight', 'stand', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4) g.cmdMove([u], to.x, to.y, false); };
export const PLAY = {
  bazbahadur(g, mode, me) {
    const T = g.task, R = me.find((u) => u.type === 'durgavati'), army = me.filter((u) => u !== R); if (mode === 'idle' || !R) return;
    if (mode === 'camp') { march(g, me, file.WEST, 4); return; }
    const O = file.PASS.x - 35, home = { x: O + 38, y: O + 58.5 }, open = file.VILLAGES.map((v, k) => k).filter((k) => T.seen[k] < 1);
    army.forEach((u) => march(g, [u], u.def.projectile ? { x: file.PASS.x + 1.5 + (u.id % 5) - 2, y: file.PASS.y - 2 + (u.id % 3) } : { x: file.PASS.x - 1.5 + (u.id % 4), y: file.PASS.y + 1.5 + (u.id % 5) / 2 }, 3.5));
    let next = -1;
    if (mode === 'away') next = [3, 2, 1, 0].find((k) => open.includes(k)) ?? -1;
    if (mode === 'tour' && T.s !== 'up') { const left = T.t - g.time, want = open.find((k) => T.seen[k] > 0) ?? open[0]; if (want !== undefined && (left > (far(R, file.VILLAGES[want].at) + far(file.VILLAGES[want].at, file.PASS) * 1.25) / 2.3 + 13)) next = want; }
    if (R.hp < R.maxHp * 0.4) flee(g, R, { x: O + 45, y: O + 51 }); else if (next >= 0) flee(g, R, file.VILLAGES[next].at); else if (mode !== 'away' && far(R, home) > 4) flee(g, R, home);
  },
  narrai(g, mode, me) {
    const T = g.task, R = me.find((u) => u.type === 'durgavati'), army = me.filter((u) => u !== R), foes = men(g, 1).filter((u) => u.type === 'mughalhorse'); if (mode === 'idle' || !R) return;
    if (mode === 'fight') { march(g, me, file.MOUTH, 3); return; }
    if (T.sign) { if (T.held) { march(g, army, { x: file.MOUTH.x + 1.5, y: file.MOUTH.y + 0.5 }, 3.5); if (R.hp < R.maxHp * 0.45) flee(g, R, file.SIGN); else march(g, [R], { x: file.MOUTH.x + 7, y: file.MOUTH.y + 1.8 }, 2); return; } const near = foes.filter((u) => u.x > file.MOUTH.x - 3), to = T.rout || !near.length ? file.MOUTH : near.reduce((a, u) => (far(u, file.SIGN) < far(a, file.SIGN) ? u : a)); march(g, army, to, 3); march(g, [R], file.SIGN, 4); return; }
    const front = foes.filter((u) => u.troop < T.in).reduce((b, u) => Math.min(b, far(u, R)), 99), show = { x: file.MOUTH.x + 8.5, y: file.MOUTH.y + 1.8 };
    if (mode === 'dash' && T.in) return flee(g, R, file.SIGN);
    if (!T.in || mode === 'stand') { if (far(R, show) > 1.5) flee(g, R, show); else if (!T.in) flee(g, R, { x: file.MOUTH.x + 5, y: file.MOUTH.y + 1 }); return; }
    const O = file.MOUTH.x - 67.8, step = [[76, 64.6], [78.5, 66.5], [80.7, 69], [81.3, 71.5], [81.3, 74.5]].map(([x, y]) => ({ x: x + O, y: y + O })), all = T.in >= 5 && foes.filter((u) => u.x > file.MOUTH.x - 1).length > foes.length * 0.85;
    if (all || (front < 5.5 && R.y > step[4].y - 1.5)) return flee(g, R, file.SIGN);
    if (front < 8.5) { let k = 0; step.forEach((p, i) => { if (far(p, R) < far(step[k], R)) k = i; }); flee(g, R, step[Math.min(4, k + 1)]); }
  },
};
