// The practice player for the campaign of Padshah Akbar, used by pulakeshin.mjs in the same way as pulakeshin_play.mjs.
// haldighati_amber: plain (the front goes back to Rakt Talai, all fight there together, drums when the charge is tired, then the last stand of the Jhala chief), stand (everybody stays below the pass and fights there, drums when tired), early (as plain, but drums at once), silent (as plain, no drums), chase (everybody straight at the pass), idle.
import * as file from '../../js/missions/akbar.js';
// gogunda_amber: guard (half goes out to each cart, the rest stays, all out together at the end), all (everybody goes to each cart, nobody stays), sit (all stay in the town), chase (the party follows the raiders into the hills), linger (as guard, but nobody leaves at the end), idle.
// ahmednagar_murad: strike (dig three tunnels under cover, storm, go back when the storm is spent, again, accept), stay (once in the gap they stay there), greedy (as strike, but never accepts), camp (digs, then stays in the camp), nodig (all stand before the wall), idle.
// ranthambore_akbar: road (foot clears the way, riders and guns guard, later all stand back from the edge and drive off the sallies, receive the sons), edge (all stand between the guns), refuse (never receives them), bare (twelve men work, the rest stays in the valley), idle.
export const GOOD = { haldighati_amber: ['plain'], gogunda_amber: ['guard'], ahmednagar_murad: ['strike'], ranthambore_akbar: ['road'] }, BAD = { haldighati_amber: ['stand', 'early', 'chase', 'idle'], gogunda_amber: ['all', 'sit', 'chase', 'linger', 'idle'], ahmednagar_murad: ['stay', 'greedy', 'camp', 'nodig', 'idle'], ranthambore_akbar: ['edge', 'refuse', 'bare', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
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
};
