// The practice player for the campaign of Padshah Akbar, used by pulakeshin.mjs in the same way as pulakeshin_play.mjs.
// haldighati_amber: plain (the front goes back to Rakt Talai, all fight there together, drums when the charge is tired, then the last stand of the Jhala chief), stand (everybody stays below the pass and fights there, drums when tired), early (as plain, but drums at once), silent (as plain, no drums), chase (everybody straight at the pass), idle.
import * as file from '../../js/missions/akbar.js';
import { withVillage } from './village_play.mjs';
// gogunda_amber: guard (half goes out to each cart, the rest stays, all out together at the end), all (everybody goes to each cart, nobody stays), sit (all stay in the town), chase (the party follows the raiders into the hills), linger (as guard, but nobody leaves at the end), idle.
// ahmednagar_murad: strike (dig three tunnels under cover, storm, go back when the storm is spent, again, accept), stay (once in the gap they stay there), greedy (as strike, but never accepts), camp (digs, then stays in the camp), nodig (all stand before the wall), idle.
// ranthambore_akbar: road (foot clears the way, riders and guns guard, later all stand back from the edge and drive off the sallies, receive the sons), edge (all stand between the guns), refuse (never receives them), bare (twelve men work, the rest stays in the valley), idle.
// panipat_vanguard: round (takes the guns, back behind the ravine, gives way to fresh elephants and shoots, strikes when they are tired, rides round to his back), front (stands before the fresh elephants at the ends of the ravine), noguns (as round, but leaves the guns), wait (as round, but never rides at the centre), rush (everybody at Hemu at once), idle.
// ahmedabad_akbar: sweep (crosses with the first three groups, falls on the northern camp, trumpets once they are among them, everybody round Akbar), gather (waits for the last rider), blow (trumpets on the bank), silent (never the trumpets), alone (Akbar rides ahead), idle.
export const GOOD = { haldighati_amber: ['plain'], gogunda_amber: ['guard'], ahmednagar_murad: ['strike'], ranthambore_akbar: ['road'], panipat_vanguard: ['round'], ahmedabad_akbar: ['sweep'] }, BAD = { haldighati_amber: ['stand', 'early', 'chase', 'idle'], gogunda_amber: ['all', 'sit', 'chase', 'linger', 'idle'], ahmednagar_murad: ['stay', 'greedy', 'camp', 'nodig', 'idle'], ranthambore_akbar: ['edge', 'refuse', 'bare', 'idle'], panipat_vanguard: ['front', 'noguns', 'wait', 'rush', 'idle'], ahmedabad_akbar: ['gather', 'blow', 'silent', 'alone', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to, slack = 2) => { if (far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3)) g.cmdMove([u], to.x, to.y, false); };
const T_ = {}; // what the player has in mind
export const PLAY = {
  haldighati_amber(g, mode, me) {
    const T = g.task, M = me.find((u) => u.type === 'mansingh'), army = me.filter((u) => u !== M), P = file.PLAIN; if (mode === 'idle' || !M) return;
    if (T.go && !T.beat && mode !== 'silent' && g.time > T.go + 13 && (mode === 'early' || T.breath < 29)) g.mission.act(g, 'drums');
    if (T.stand && mode !== 'stand') { const J = men(g, 1).find((u) => u.type === 'jhala'), all = men(g, 1).filter((u) => u.body < 4); if (g.time < T.stand + 16) march(g, army, { x: file.STAND.x, y: file.STAND.y - 15 }, 5); else for (const u of army) if (!u.order || u.order.t === 'move') { const f = all.filter((q) => far(q, u) < 9).sort((a, b) => far(a, u) - far(b, u))[0] || J || all[0]; if (f && (!u.def.projectile || far(f, u) > u.def.range)) march(g, [u], f, 1); } flee(g, M, { x: file.STAND.x, y: file.STAND.y - 17 }, 3); return; }
    const foes = men(g, 1).filter((u) => u.body < 4), line = mode === 'stand' ? { x: file.FRONT.x, y: file.FRONT.y } : mode === 'chase' ? { x: file.FRONT.x + 1, y: file.FRONT.y + 18 } : P;
    army.forEach((u, n) => {
      const shoots = !!u.def.projectile, home = { x: line.x - 4.5 + (n % 10) * 1.7, y: line.y + (shoots ? -4 : 2) + Math.floor(n / 10) * 0.9 };
      const f = foes.filter((q) => far(q, line) < (mode === 'stand' || T.turn ? 14 : 8.5)).sort((a, b) => far(a, u) - far(b, u))[0];
      if (f && (T.turn || mode === 'stand' || mode === 'chase' || far(u, line) < 12)) { if (!u.order || u.order.t === 'move') { if (!shoots || far(f, u) > u.def.range) march(g, [u], f, 1); } } else if (far(u, line) > 11) flee(g, u, home, 2); else march(g, [u], home, 2.5);
    });
    flee(g, M, M.hp < M.maxHp * 0.5 ? { x: line.x - 4, y: line.y - 14 } : { x: line.x, y: line.y - 5 }, 2);
  },
  gogunda_amber(g, mode, me) {
    const T = g.task, M = me.find((u) => u.type === 'mansingh'), army = me.filter((u) => u !== M); if (mode === 'idle' || !M) return;
    if (T.leave) { if (mode === 'linger' || mode === 'sit') return; march(g, army, file.EXIT, 5); march(g, [M], file.EXIT, 4); return; }
    if (mode === 'sit') return;
    const party = mode === 'all' ? me : army.filter((u) => ['mughalhorse', 'rajput', 'mughalbow'].includes(u.type)), carts = g.ents.filter((e) => e.type === 'supplycart' && !e.dead && e.load), R = g.mission.rings(g)[0], foes = men(g, 1), home = { x: file.EXIT.x + 25, y: file.EXIT.y + 30 };
    if (mode === 'chase' && g.time > 30) { march(g, party, { x: file.MEET[1].x + 8, y: file.MEET[1].y + 14 }, 4); return; }
    const c = carts[0], to = c && c.hit ? c : R || (c ? c : home);
    party.forEach((u, n) => { const f = c && foes.filter((q) => far(q, u) < 8 && far(q, c) < 10).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } else march(g, [u], { x: to.x + (n % 6) - 2.5, y: to.y + Math.floor(n / 6) - 2.5 }, 4); });
  },
  ahmednagar_murad(g, mode, me) {
    const T = g.task, M = me.find((u) => u.type === 'murad'), army = me.filter((u) => u !== M), foes = men(g, 1); if (mode === 'idle' || !M) return;
    flee(g, M, file.TENTS, 3);
    if (T.s === 'dig') {
      if (mode === 'nodig') { march(g, army, { x: file.BREACH.x + 6, y: file.BREACH.y }, 5); return; }
      const open = T.heads.map((h, k) => k).filter((k) => !T.heads[k].done).slice(0, 2);
      if (T.boom) { march(g, army, file.TENTS, 7); return; }
      army.forEach((u, n) => { const digs = n % 3 !== 0, k = open[n % open.length], H = file.HEADS[k], f = foes.filter((q) => q.x > file.BREACH.x + 3 && far(q, u) < (digs ? 6 : 12)).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } else if (digs) march(g, [u], { x: H.x + (n % 3) - 1, y: H.y + (n % 5) * 0.5 - 1 }, 2.4); else march(g, [u], { x: H.x + 1, y: H.y }, 4); });
      return;
    }
    if (T.offer && mode !== 'greedy') { g.mission.act(g, 'peace'); return; }
    if (mode === 'camp') { march(g, army, file.TENTS, 7); return; }
    const hp = army.reduce((a, u) => a + u.hp, 0) / army.reduce((a, u) => a + u.maxHp, 0);
    if (mode === 'stay') T_.on = 1; else if (T.men && T.dash > 23) T_.on = 0; else if (!T.men && T.off > 9 && (hp > 0.86 || T.off > 26)) T_.on = 1;
    if (!T_.on) { for (const u of army) flee(g, u, { x: file.TENTS.x + (u.id % 5) - 2, y: file.TENTS.y + (u.id % 9) - 4 }, 3); return; }
    for (const u of army) { const f = foes.filter((q) => far(q, u) < 7).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } else march(g, [u], { x: file.BREACH.x - 2, y: file.BREACH.y + (u.id % 5) - 2 }, 2.5); }
  },
  ranthambore_akbar(g, mode, me) {
    const T = g.task, A = me.find((u) => u.type === 'akbar'), army = me.filter((u) => u !== A && u.type !== 'cannon'), foes = men(g, 1); if (mode === 'idle' || !A) return;
    if (T.here && mode !== 'refuse') { g.mission.act(g, 'guests'); return; }
    const k = T.blocks.findIndex((b) => b < 1), B = k >= 0 ? file.BLOCKS[k] : { x: file.BATTERY[1].x, y: file.BATTERY[1].y + (mode === 'edge' ? 0.5 : 5.5) };
    flee(g, A, k >= 0 ? { x: B.x - 6, y: B.y - 1 } : file.HILL, 3);
    army.forEach((u, n) => {
      if (mode === 'bare' && n >= 12) return;
      if (T.mark && far(u, T.mark) < 3.6 && mode !== 'edge') { flee(g, u, { x: u.x + (u.x < T.mark.x ? -4 : 4), y: u.y + 3 }, 1); return; }
      const works = k >= 0 && u.def.cls !== 'cav' && n % 4 !== 0, f = foes.filter((q) => far(q, u) < (works ? 6 : 12)).sort((a, b) => far(a, u) - far(b, u))[0];
      if (f) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } else march(g, [u], works ? { x: B.x + (n % 4) - 1.5, y: B.y + (n % 3) - 1 } : { x: B.x + 2 + (n % 3), y: B.y - (k >= 0 ? 2 : 0) + (n % 4) }, works ? 2.4 : 3.5);
    });
  },
  panipat_vanguard(g, mode, me) {
    const T = g.task, A = me.find((u) => u.type === 'aliquli'), army = me.filter((u) => u !== A && !u.guest), foes = men(g, 1), H = foes.find((u) => u.type === 'samrathemu'); if (mode === 'idle' || !A || T.arrow) return;
    const strike = (us, prey) => { for (const u of us) { const f = prey.reduce((b, q) => (!b || far(q, u) < far(b, u) ? q : b), null); if (f && (!u.order || u.order.t === 'move') && (!u.def.projectile || far(f, u) > u.def.range)) march(g, [u], f, 1); } };
    if (mode === 'rush') { if (H) march(g, me, H, 2); return; }
    if (T.s === 'guns' && mode !== 'noguns') { const c = g.ents.filter((e) => e.park && !e.dead)[0]; flee(g, A, file.POST, 4); const f = foes.filter((q) => q.parkguard); if (c) { if (f.length && far(army[0], file.PARK) < 14) strike(army, f); else march(g, army, c, 2); } return; }
    if (T.open) { if (mode === 'wait') { march(g, me, file.POST, 6); return; } if (H) { flee(g, A, { x: H.x + 2, y: H.y + 11 }, 5); if (T.go ? 1 : army.filter((u) => u.y > H.y + 4).length > army.length * 0.6 || g.time > T.open + 40) { T.go = 1; march(g, army, H, 4); } else for (const u of army) flee(g, u, u.y < H.y - 4 && Math.abs(u.x - H.x) < 14 ? { x: file.RIGHTEND.x + 6, y: file.RIGHTEND.y + 14 } : { x: H.x + (u.id % 5), y: H.y + 11 }, 4); } return; }
    flee(g, A, { x: file.POST.x, y: file.POST.y - 9 }, 4);
    if (mode === 'front') { const k = T.wings.findIndex((w) => w.s < 2), at = k ? file.RIGHTEND : file.LEFTEND; march(g, army, at, 4); return; }
    const on = T.wings.map((w, k) => (w.s === 1 ? k : -1)).filter((k) => k >= 0), hot = on.filter((k) => T.wings[k].breath > 0), cold = on.filter((k) => !T.wings[k].breath);
    if (cold.length) { strike(army, foes.filter((q) => q.wing === cold[0] + 1)); return; }
    for (const u of army) { const f = foes.filter((q) => hot.includes(q.wing - 1)).sort((a, b) => far(a, u) - far(b, u))[0]; if (f && f.type === 'elephant' && far(f, u) < 6) { const d = far(f, u) || 1; flee(g, u, { x: u.x + ((u.x - f.x) / d) * 7, y: Math.min(u.y + ((u.y - f.y) / d) * 7, file.POST.y + 6) }, 1); } else if (f && far(f, u) < 11) { if (!u.order || u.order.t === 'move') march(g, [u], f, 1); } else march(g, [u], file.POST, 6); }
  },
  ahmedabad_akbar(g, mode, me) {
    const T = g.task, A = me.find((u) => u.type === 'akbar'), army = me.filter((u) => u !== A), foes = men(g, 1); if (mode === 'idle' || !A || T.won) return;
    if (mode === 'blow' && g.time > 6 && !T.blown) g.mission.act(g, 'trumpets');
    if (mode !== 'silent' && T.woke && !T.blown && g.time > T.woke + 3) g.mission.act(g, 'trumpets');
    if (mode === 'alone') { march(g, [A], file.NORTHCAMP, 2); if (g.time > 60) march(g, army, file.NORTHCAMP, 4); return; }
    if (!T.woke && g.time < (mode === 'gather' ? 200 : 29)) return;
    const here = T.woke ? A : file.NORTHCAMP;
    for (const u of army) { const f = foes.filter((q) => far(q, u) < (T.woke ? 13 : 9)).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) { if ((!u.order || u.order.t === 'move') && (!u.def.projectile || far(f, u) > u.def.range)) march(g, [u], f, 1); } else if (!T.woke) march(g, [u], here, 5); else if (far(u, here) > 7) march(g, [u], here, 5); }
    const mid = army.length ? { x: army.reduce((s, u) => s + u.x, 0) / army.length, y: army.reduce((s, u) => s + u.y, 0) / army.length } : A; flee(g, A, A.hp < A.maxHp * 0.5 && T.koka ? file.GATE : T.woke ? { x: mid.x - 1, y: mid.y - 3 } : { x: file.NORTHCAMP.x + 5, y: file.NORTHCAMP.y - 12 }, 4);
  },
};
PLAY.panipat_vanguard = withVillage(PLAY.panipat_vanguard, { build: ['stable', 'barracks'], train: { mughalhorse: 3, mughalbow: 2, swordsman: 2, matchlockman: 1 }, villagers: 12 }); // opens with a village
PLAY.ranthambore_akbar = withVillage(PLAY.ranthambore_akbar, { build: ['stable', 'barracks'], train: { mughalhorse: 3, mughalbow: 2, swordsman: 2, matchlockman: 1 }, villagers: 12 }); // opens with a village
PLAY.haldighati_amber = withVillage(PLAY.haldighati_amber, { build: ['stable', 'barracks'], train: { mughalhorse: 3, mughalbow: 2, swordsman: 2, matchlockman: 1 }, villagers: 12 }); // opens with a village
PLAY.gogunda_amber = withVillage(PLAY.gogunda_amber, { build: ['stable', 'barracks'], train: { mughalhorse: 3, mughalbow: 2, swordsman: 2, matchlockman: 1 }, villagers: 12 }); // opens with a village
PLAY.ahmednagar_murad = withVillage(PLAY.ahmednagar_murad, { build: ['stable', 'barracks'], train: { mughalhorse: 3, mughalbow: 2, swordsman: 2, matchlockman: 1 }, villagers: 12 }); // opens with a village
PLAY.ahmedabad_akbar = withVillage(PLAY.ahmedabad_akbar, { build: ['stable', 'barracks'], train: { mughalhorse: 3, mughalbow: 2, swordsman: 2, matchlockman: 1 }, villagers: 12 }); // opens with a village
