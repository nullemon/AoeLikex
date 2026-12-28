// The practice player for the campaign of Rani Durgavati. Used by pulakeshin.mjs and pulakeshin_screens.cjs like hammir_play.mjs.
// bazbahadur: tour (two near villages, back to the pass, then after each attack one more), wait (never leaves the pass), camp (everybody down to the enemy), away (first of all to the farthest village, on to the others, and never back to the pass), idle.
// narrai: lead (shows the Rani to the riders and lets them follow through the village, then the sign), dash (back to the sign as soon as the first ones move), fight (everybody to the mouth at once), stand (the Rani stays in front of them), idle.
// narrai2: night (each cannon taken on the road from the wood, then away), heels (waits for the morning, stands before the village and follows those who run), camp (by night straight to his camp), front (by day at the cannon at once), sit (by day never leaves the village), idle.
import * as file from '../../js/missions/durgavati.js';
import { withVillage } from './village_play.mjs';
export const GOOD = { bazbahadur: ['tour'], narrai: ['lead'], narrai2: ['night', 'heels'] }, BAD = { bazbahadur: ['wait', 'camp', 'away', 'idle'], narrai: ['dash', 'fight', 'stand', 'idle'], narrai2: ['camp', 'front', 'sit', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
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
  narrai2(g, mode, me) {
    const T = g.task, R = me.find((u) => u.type === 'durgavati'), army = me.filter((u) => u !== R), O = file.GATE.x - 41.3, at = (x, y) => ({ x: x + O, y: y + O }); if (mode === 'idle' || !R) return;
    if (T.phase === 'council') { if (g.time > 8) g.mission.act(g, mode === 'night' || mode === 'camp' ? 'night' : 'wait'); return; }
    const foes = men(g, 1).filter((u) => !(u.gun >= 0)), guns = g.ents.filter((u) => u.gun >= 0 && !u.dead && !u.spent);
    const grab = (M) => { const by = foes.filter((u) => far(u, M) < 5); if (by.length) march(g, army, M, 2.5); else army.forEach((u) => (u.def.projectile ? march(g, [u], M, 5) : far(u, M) > 2 && (!u.order || u.order.t !== 'move') && g.cmdMove([u], M.x + (u.id % 3) - 1, M.y + (u.id % 2) - 0.5, false))); };
    if (T.phase === 'night') {
      if (T.won) { for (const u of me) flee(g, u, file.VILLAGE); return; }
      if (mode === 'camp') { march(g, me, file.CAMP, 4); return; }
      const hide = at(33, 38), M = guns.find((u) => u.x - O > 25 || (u.x - O > 13 && !foes.some((f) => f.guard === u.gun))), riders = foes.filter((u) => u.search), chased = riders.some((u) => far(u, R) < 11);
      if (M && !riders.length) { grab(M); march(g, [R], { x: M.x + 4, y: M.y - 1 }, 3); } else if (riders.length > 0 && !chased) { for (const u of me) if (far(u, at(48, 25)) > 5) flee(g, u, at(48, 25)); } else if (!chased) for (const u of me) if (far(u, hide) > 5) flee(g, u, hide);
      return;
    }
    if (mode === 'front') { if (guns[0]) grab(guns[0]); return; }
    const follow = mode === 'heels' || mode === 'night', late = g.time > T.day + 236;
    const line = at(60, 62), chase = foes.length && men(g, 1).length >= 0 && g.ents.some((u) => u.rush && u.fled && !u.dead) && !foes.some((u) => u.rush);
    if (follow && chase) T.robot = g.time;
    const gun = guns[0]; if (T.gone !== T.had) { T.had = T.gone; T.robot = 0; }
    if (follow && gun && (late || (T.robot && g.time < T.robot + 18))) { grab(gun); if (R.hp < R.maxHp * 0.5) flee(g, R, at(63, 67)); else if (far(R, at(60, 63)) > 4) flee(g, R, at(60, 63)); return; }
    army.forEach((u) => (far(u, line) > 14 ? flee(g, u, line) : march(g, [u], line, 5))); if (R.hp < R.maxHp * 0.5) flee(g, R, at(64, 69)); else if (far(R, at(61, 64)) > 4) flee(g, R, at(61, 64));
  },
};
// The Second Day opens with a village: gather, build, train, then the council as before (tools/tests/village_play.mjs)
PLAY.narrai2 = withVillage(PLAY.narrai2, { build: ['barracks', 'range'], train: { swordsman: 3, gondarcher: 3, spearman: 2 }, villagers: 12, hold: { x: file.VILLAGE.x, y: file.VILLAGE.y - 1 } });
PLAY.bazbahadur = withVillage(PLAY.bazbahadur, { build: ['barracks', 'range'], train: { swordsman: 3, gondarcher: 3, spearman: 2 }, villagers: 12 }); // opens with a village
PLAY.narrai = withVillage(PLAY.narrai, { build: ['barracks', 'range'], train: { swordsman: 3, gondarcher: 3, spearman: 2 }, villagers: 12 }); // opens with a village
