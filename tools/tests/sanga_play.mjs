// The practice player for the campaign of Rana Sanga, used by pulakeshin.mjs in the same way as pulakeshin_play.mjs.
// khatoli: line (everybody holds the line, the Rana behind it; when his men are furious they charge), front (the Rana rides first against every enemy), hide (the Rana waits in the camp), rush (everybody to the Sultan at once), idle.
// dholpur: quick (all together against one camp after the other), split (a third to each camp), wait (they stay in their own camp until the generals agree), near (first against Mian Husain), idle.
// gagron: yield (all at him at once; when his guard is down everybody steps back and the Rana rides in), kill (nobody steps back), crowd (nobody steps back, and the Rana rides in with them), late (they wait until he is rested), idle.
// bayana: roads (each post meets the riders on the roads near it, the others fight the garrison), gate (everybody before the eastern gate), camp (everybody with the Rana), idle.
// khanwa: wing (everybody round the north against Humayun, then to the guns from behind), left (the same in the south), front (straight at the carts), halves (one half to each wing), idle.
import * as file from '../../js/missions/sanga.js';
import { withVillage } from './village_play.mjs';
export const GOOD = { khatoli: ['line'], dholpur: ['quick'], gagron: ['yield'], bayana: ['roads'], khanwa: ['wing'] }, BAD = { khatoli: ['front', 'hide', 'rush', 'idle'], dholpur: ['split', 'wait', 'near', 'idle'], gagron: ['kill', 'crowd', 'late', 'idle'], bayana: ['gate', 'camp', 'idle'], khanwa: ['front', 'halves', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to, slack = 2) => { if (far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4)) g.cmdMove([u], to.x, to.y, false); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
export const PLAY = {
  khatoli(g, mode, me) {
    const S = me.find((u) => u.type === 'sanga'), army = me.filter((u) => u !== S), foes = men(g, 1), B = file.BANNER; if (mode === 'idle' || !S || !army.length) return;
    if (mode === 'rush') { march(g, me, file.IBRAHIM, 3); return; }
    for (const u of army) u.home ||= { x: u.x, y: u.y };
    const near = foes.filter((f) => far(f, B) < 26), I = foes.find((f) => f.type === 'ibrahimlodi'), rage = g.time < g.task.rage, last = g.task.wave > 3 && foes.filter((f) => !f.def.hero).length < 12;
    const P = foes.find((f) => f.lord); if (P) { march(g, army, P, 2); march(g, [S], { x: mid(army).x, y: mid(army).y + 5 }, 3); return; } // after the prince
    if (last && I) march(g, army, I, 2); else if (near.length) { for (const u of army) if (!u.order || u.order.t !== 'attack') { const f = near.reduce((b, q) => (far(q, u) < far(b, u) ? q : b)); if (rage || far(f, u) < 10 || u.def.cls === 'cav') march(g, [u], f, 1.5); } } else for (const u of army) if (far(u, u.home) > 3 && !u.order) flee(g, u, u.home);
    if (mode === 'hide') { flee(g, S, { x: B.x - 2, y: B.y + 22 }); return; }
    if (mode === 'front') { if (foes.length) march(g, [S], foes.reduce((b, q) => (far(q, S) < far(b, S) ? q : b)), 1); return; }
    const m = mid(army), weak = S.hp < S.maxHp * 0.6 && g.task.scars > 1, by = foes.filter((f) => far(f, S) < 4).length; // near his men, and out of it when it gets too hot
    if (weak || (g.task.scars > 1 && by > 1)) flee(g, S, { x: m.x, y: m.y + 10 }); else if (near.length || last) march(g, [S], { x: m.x, y: m.y }, 3); else flee(g, S, { x: B.x, y: B.y }, 3);
  },
  dholpur(g, mode, me) {
    const T = g.task, S = me.find((u) => u.type === 'sanga'), C = file.CAMPS; if (mode === 'idle' || !S) return; const army = me.filter((u) => u !== S), foes = men(g, 1).filter((f) => !f.watch);
    if (mode === 'wait' && !T.union) return;
    if (mode === 'near' && !T.angry) { march(g, me, file.HUSAIN, 3); return; }
    if (mode === 'split' && !T.union) { army.forEach((u, k) => { const at = C[k % 3]; march(g, [u], at, 4); }); march(g, [S], C[0], 8); return; }
    if (T.rear) { const R = foes.filter((f) => f.rear), q = R.length ? mid(R) : file.REAR, c = mid(army); march(g, army, q, 3); march(g, [S], { x: c.x, y: c.y + 6 }, 4); return; } // down the road to Bayana
    const m = mid(army), k = T.camps.findIndex((c, n) => c.s === 'fight') >= 0 ? T.camps.findIndex((c) => c.s === 'fight') : T.camps.findIndex((c) => c.s !== 'gone'), at = C[k]; if (!at) return;
    const here = foes.filter((f) => far(f, m) < 13), lead = { x: m.x + ((at.x - m.x) / far(at, m)) * 8, y: m.y + ((at.y - m.y) / far(at, m)) * 8 };
    if (here.length) { for (const u of army) if (!u.order || u.order.t !== 'attack') march(g, [u], here.reduce((b, q) => (far(q, u) < far(b, u) ? q : b)), 1.5); }
    else if (T.camps[k].s === 'off') { const f = foes[0]; if (f) march(g, army, f, 2); }
    else for (const u of army) { const ahead = far(at, m) - far(at, u); if (far(at, m) > 20 && ahead > 7) { if (u.order && u.order.t === 'move') continue; } else march(g, [u], far(at, m) > 24 ? lead : at, 3); } // together, not one by one
    const by = foes.filter((f) => far(f, S) < 4).length; if (S.hp < S.maxHp * 0.5 || by > 2) flee(g, S, { x: m.x, y: m.y + 11 }); else march(g, [S], { x: m.x, y: m.y + 4 }, 4);
  },
  gagron(g, mode, me) {
    const T = g.task, S = me.find((u) => u.type === 'sanga'), M = men(g, 1).find((u) => u.lord); if (mode === 'idle' || !S || !M || (mode === 'late' && g.time < 200 && T.s === 'rest')) return;
    const army = me.filter((u) => u !== S), foes = men(g, 1).filter((f) => f !== M), m = mid(army.length ? army : me), here = foes.filter((f) => far(f, m) < 14);
    if (T.s === 'alone' && mode !== 'kill') {
      if (mode === 'yield') for (const u of army) if (far(u, M) < 7) flee(g, u, { x: M.x - 9, y: M.y - 5 }, 2); // all to one place, as a player does it: one choice of men, one click
      if (foes.filter((f) => far(f, M) < 6).length && mode === 'yield') { for (const u of army) if (far(u, M) > 7) { const f = foes.filter((q) => far(q, M) < 6)[0]; if (u.def.projectile && f && (!u.order || u.order.t !== 'attack')) g.cmdAttack([u], f); } }
      flee(g, S, S.hp < S.maxHp * 0.35 ? { x: M.x - 14, y: M.y - 6 } : { x: M.x - 1.5, y: M.y - 1 }, 1.5); return;
    }
    if (here.length) { for (const u of army) if (!u.order || u.order.t !== 'attack') march(g, [u], here.reduce((b, q) => (far(q, u) < far(b, u) ? q : b)), 1.5); }
    else { const at = far(M, m), lead = { x: m.x + ((M.x - m.x) / at) * 8, y: m.y + ((M.y - m.y) / at) * 8 }; for (const u of army) { if (at > 18 && at - far(M, u) > 7) continue; march(g, [u], at > 22 ? lead : { x: M.x - 3, y: M.y - 2 }, 3); } }
    const by = foes.filter((f) => far(f, S) < 4).length; if (S.hp < S.maxHp * 0.6 || by > 1) flee(g, S, { x: m.x - 9, y: m.y - 5 }); else march(g, [S], { x: m.x - 4, y: m.y - 2 }, 4);
  },
  bayana(g, mode, me) {
    const T = g.task, S = me.find((u) => u.type === 'sanga'); if (mode === 'idle' || !S) return;
    if (mode === 'gate') { march(g, me, { x: file.EAST.x + 8, y: file.EAST.y + 3 }, 6); return; } if (mode === 'camp') { march(g, me, file.POSTS[0], 8); return; }
    const foes = men(g, 1).filter((f) => f.road !== undefined || (f.out && f.x > file.EAST.x - 2)), P = file.POSTS;
    for (const u of me) u.site ??= P.reduce((b, p, k) => (far(p, u) < far(P[b], u) ? k : b), 0);
    P.forEach((p, k) => {
      const mine = me.filter((u) => u.site === k && !u.weak); for (const u of me) if (u.site === k) { u.weak = u.hp < u.maxHp * 0.3 || (u.weak && u.hp < u.maxHp * 0.5) ? 1 : 0; }
      if (!mine.length) return; const c = mid(mine), big = foes.some((f) => f.last);
      const job = foes.filter((f) => (big && k !== 2) || (f.out && k < 2) || (f.road === 0 && (k === 3 || k === 1)) || (f.road === 1 && (k === 1 || k === 0)) || (f.road === 2 && (k === 2 || k === 0)) || f.road === 3).sort((a, b) => far(a, c) - far(b, c))[0];
      const dust = T.dust.find((d) => !d.done && ((d.k === 0 && k === 3) || (d.k === 1 && k === 1) || (d.k === 2 && k === 2) || (d.k === 3 && k === 3)));
      if (job) { const ahead = job.road !== undefined && far(job, c) > 12 ? file.ROADS[job.road].way.slice(1).reduce((b, w) => (far(w, c) < far(b, c) ? w : b)) : job; march(g, mine, ahead, 2); } else if (dust) march(g, mine, file.ROADS[dust.k].way[1], 4); else for (const u of mine) if (!u.order && far(u, p) > 7) flee(g, u, p);
    });
    for (const u of me) if (u.def.hero && u.hp < u.maxHp * 0.45) flee(g, u, { x: P[0].x - 2, y: P[0].y + 8 });
  },
  khanwa(g, mode, me) {
    const T = g.task, K = me.find((u) => u.umbrella), foes = men(g, 1), army = me.filter((u) => u !== K); if (mode === 'idle' || !K || !army.length) return;
    if (mode === 'front') { march(g, me, file.LINE5, 2); return; }
    const team = (us, k) => {
      if (!us.length) return; const m = mid(us), at = [file.RIGHT, file.LEFT][k], way = k ? { x: at.x - 22, y: at.y + 14 } : { x: at.x - 22, y: at.y + 14 }, w = T.wings[k], broken = w.broken || T.wings[1 - k].broken;
      const here = foes.filter((f) => far(f, m) < 15 && !(f.gun || f.gunner === 1) ), guns = foes.filter((f) => f.gun);
      if (T.tent) { const f = foes.filter((q) => q !== foes.find((z) => z.type === 'babur')), n = f.length ? mid(f.filter((q) => q.house).length ? f.filter((q) => q.house) : f) : { x: file.LINE5.x + 4, y: file.LINE5.y - 4 }; if (g.time > T.tent + 48 || f.some((q) => far(q, m) < 12)) march(g, us, n, 3); return; } // the household troops before the tents
      if (broken) { for (const u of us) { const by = foes.filter((q) => !q.gun && q.gunner !== 1 && far(q, u) < 9).sort((a, b) => far(a, u) - far(b, u))[0]; if (by) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], by); continue; } const f = guns.concat(foes.filter((q) => q.gunner)).filter((q) => far(q, u) < 40).sort((a, b) => far(a, u) - far(b, u))[0]; if (!f) { flee(g, u, { x: at.x + 6, y: at.y + (k ? -8 : 2) }, 3); continue; } if (file.behind(u) || far(u, at) < 9) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], f); } else flee(g, u, { x: at.x + 6, y: at.y + (k ? -8 : 2) }, 3); } return; }
      if (here.length && far(m, at) < 26) { for (const u of us) if (!u.order || u.order.t !== 'attack') march(g, [u], here.reduce((b, q) => (far(q, u) < far(b, u) ? q : b)), 1.5); return; }
      if (!T.near && far(m, way) > 9) { for (const u of us) flee(g, u, way, 5); return; } T.near = 1; march(g, us, at, 3);
    };
    if (mode === 'halves') { team(army.filter((u) => u.id % 2), 0); team(army.filter((u) => !(u.id % 2)), 1); } else team(army, mode === 'left' ? 1 : 0);
    const m = mid(army); if (K.hp < K.maxHp * 0.6 || foes.filter((f) => far(f, K) < 4).length > 1) flee(g, K, { x: m.x - 9, y: m.y + 6 }); else flee(g, K, { x: m.x - 5, y: m.y + 3 }, 4);
  },
};
// Khatoli opens with a village: gather, build, train, then the line as before (tools/tests/village_play.mjs)
PLAY.khatoli = withVillage(PLAY.khatoli, { build: ['barracks', 'range', 'stable'], train: { spearman: 3, swordsman: 2, archer: 2, mewarhorse: 2, rajput: 1 }, villagers: 12, hold: { x: file.BANNER.x, y: file.BANNER.y + 3 } });
PLAY.dholpur = withVillage(PLAY.dholpur, { build: ['barracks', 'range', 'stable'], train: { spearman: 3, swordsman: 2, archer: 2, mewarhorse: 2, rajput: 1 }, villagers: 12 }); // opens with a village
PLAY.gagron = withVillage(PLAY.gagron, { build: ['barracks', 'range', 'stable'], train: { spearman: 3, swordsman: 2, archer: 2, mewarhorse: 2, rajput: 1 }, villagers: 12 }); // opens with a village
PLAY.bayana = withVillage(PLAY.bayana, { build: ['barracks', 'range', 'stable'], train: { spearman: 3, swordsman: 2, archer: 2, mewarhorse: 2, rajput: 1 }, villagers: 12 }); // opens with a village
PLAY.khanwa = withVillage(PLAY.khanwa, { build: ['barracks', 'range', 'stable'], train: { spearman: 3, swordsman: 2, archer: 2, mewarhorse: 2, rajput: 1 }, villagers: 12 }); // opens with a village
