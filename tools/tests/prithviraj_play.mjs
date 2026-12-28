// The practice players for the campaign of Prithviraj Chauhan, used by prithviraj.mjs and prithviraj_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
import * as file from '../../js/missions/prithviraj.js';
import { O } from '../../js/missions/kit.js';
import { withVillage } from './village_play.mjs';
export const GOOD = { gudapura: ['trust'], mahoba: ['plan'], tarain: ['hold'], tarain2: ['hold'] }, BAD = { gudapura: ['order', 'alone', 'idle'], mahoba: ['greedy', 'proud', 'stay'], tarain2: ['chase', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), S = (x, y) => ({ x: x + O, y: y + O }), slant = (s, d) => S((s + d) / 2, (s - d) / 2);
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o), one = (g, type) => men(g, 0).find((u) => u.type === type);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const march = (g, us, to, slack = 5) => { for (const u of us) if (!u.order && far(u, to) > slack) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4) g.cmdMove([u], to.x, to.y, false); };
const send = (g, us, to, hit = true) => { for (const u of us) if (far(u, to) > 4 && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 6))) g.cmdMove([u], to.x, to.y, hit); };

export const PLAY = {
  gudapura(g, mode, me) {
    const T = g.task, P = one(g, 'prithviraj'); if (mode === 'idle' || !P || T.won) return;
    const own = me.filter((u) => u.chief === undefined && u !== P), of = (k) => me.filter((u) => u.chief === k), live = [0, 1, 2].filter((k) => !T.g[k].gone && of(k).length), foes = men(g, 1), gate = g.ents.find((b) => b.def.door && b.owner === 1 && !b.dead && b.def.h === 1 && b.y > O + 40) || null;
    const storm = (us) => { for (const u of us) { const foe = nearest(u, foes.filter((f) => far(f, u) < 6)); if (gate && !(foe && far(foe, u) < 5)) { if (!u.order || u.order.t === 'move') { if (u.def.cls === 'elephant') g.cmdAttack([u], gate); else if (far(u, S(33, 49)) > 5) g.cmdMove([u], O + 33, O + 49, true); } } else if (foe || !gate) { const to = foe || nearest(u, foes.filter((f) => !f.ride)) || S(32, 34); if (!u.order || u.order.t === 'move') g.cmdMove([u], to.x, to.y, true); } } };
    if (mode === 'order') { storm(me.filter((u) => u !== P)); return; }
    if (mode === 'alone') { storm([...own, P]); return; }
    if (P.hp < P.maxHp * 0.45) P.weak = 1; else if (P.hp > P.maxHp * 0.7) P.weak = 0;
    const sortie = foes.find((u) => u.sortie), aim = T.aim ?? (sortie ? sortie.sortie - 1 : undefined);
    // a badly hurt king rides to the nearest tents and is bound up there; those who are loyal fight on
    const hurt = P.weak; if (hurt) flee(g, P, nearest(P, [S(36, 64), S(64, 36), S(61, 63)]));
    if (aim !== undefined && live.includes(aim) && !T.g[aim].loyal) { const at = T.g[aim]; if (!hurt) flee(g, P, { x: at.x + 1.5, y: at.y + 2.5 }); send(g, own, at); for (const k of live) if (T.g[k].loyal) send(g, of(k), at); return; }
    if (sortie && far(sortie, P) < 14) { if (!hurt) { send(g, own, sortie); } return; }
    // whoever is hurt goes back to the tents, as long as somebody he obeys tells him to
    const CAMP = [S(36, 64), S(64, 36), S(61, 63)]; for (const k of live) if (T.g[k].loyal || far(P, T.g[k]) < 11) { const us = of(k), part = us.reduce((s, u) => s + u.hp / u.maxHp, 0) / us.length; if (part < 0.62) T.g[k].bot = 1; else if (part > 0.85) T.g[k].bot = 0; if (T.g[k].bot && g.time < 520) { for (const u of us) if (far(u, CAMP[k]) > 5) flee(g, u, CAMP[k]); if (!T.g[k].loyal && !hurt) flee(g, P, CAMP[k]); if (!T.g[k].loyal) return; } }
    // between two sorties: a work outside the walls, with the commander beside it; then the gate, with everybody who follows
    for (const [k, at] of [[0, S(12, 49)], [1, S(49, 12)]]) if (!T.works[k] && live.includes(k) && g.time < 420) {
      const us = of(k), lead = nearest(at, us.filter((u) => u.def.hero)) || us[0]; if (!hurt) { if (far(P, lead) > 5) flee(g, P, lead); else if (us.every((u) => far(u, at) < 12) === false || far(lead, at) > 6) flee(g, P, { x: lead.x, y: lead.y }); }
      if (far(P, lead) < 11) for (const u of us) if (!u.order) g.cmdMove([u], at.x, at.y, true); send(g, own, lead); return;
    }
    if (g.time < 290 && live.filter((k) => T.g[k].loyal).length < Math.min(live.length, 2)) { const k = live.filter((k) => !T.g[k].loyal).sort((a, b) => far(T.g[b], S(33, 50)) - far(T.g[a], S(33, 50)))[0]; if (!hurt) flee(g, P, S(46, 52)); send(g, own, S(46, 52)); return; } // he waits between the camps for the next sortie
    const all = live.filter((k) => (T.g[k].loyal || far(P, T.g[k]) < 11) && !(T.g[k].bot && g.time < 520)), rest = live.filter((k) => !all.includes(k));
    const ele = of(2); if (live.includes(2) && !T.g[2].loyal && far(P, T.g[2]) > 8) { if (!hurt) flee(g, P, T.g[2]); for (const k of live) if (T.g[k].loyal) storm(of(k).filter((u) => u.def.cls !== 'elephant')); return; }
    if (!hurt && live.includes(2) && !T.g[2].loyal) flee(g, P, { x: T.g[2].x + 2, y: T.g[2].y + 2 }); else if (!hurt) { const to = nearest(P, foes); if (to && far(to, P) < 9) march(g, [P], to, 5); else flee(g, P, S(33, 50)); }
    storm([...own, ...all.flatMap(of)]);
  },
  mahoba(g, mode, me) {
    const T = g.task, P = one(g, 'prithviraj'), foes = men(g, 1), acts = file.mahoba.acts(g).map((a) => a.key), act = (k) => acts.includes(k) && file.mahoba.act(g, k), at = (x, y) => S(x, y);
    const IN = [[15, 28], [31, 17], [41, 25]], BACK = mode === 'plan' ? [[41, 25], [60, 24], [64, 45], [46, 60], [38, 63], [14, 57], [3, 43]] : [[41, 25], [31, 17], [15, 28], [3, 43]], weak = P && P.hp < P.maxHp * 0.45;
    const flock = (row, hit) => { // the whole army from point to point; nobody goes on before most are there
      const n = T.bot || 0, [a, b] = row[Math.min(n, row.length - 1)], to = at(a, b); let here = 0; for (const u of me) if (far(u, to) < 9) here++;
      if (here > me.length * 0.65 && n < row.length - 1) T.bot = n + 1;
      for (const u of me) { const f = nearest(u, foes), d = f ? far(f, u) : 99; if (u === P && weak && d < 7) { flee(g, u, { x: u.x * 2 - f.x, y: u.y * 2 - f.y }); continue; } if (d < 8) { if (!u.order || u.order.t === 'move') g.cmdMove([u], f.x, f.y, true); } else if (far(u, to) > 5) send(g, [u], to, hit); }
    };
    if (T.won) { if (mode === 'stay') return; if (!T.turn) { T.turn = 1; T.bot = 0; } act('back2'); act('back0'); flock(mode === 'plan' && T.v[2] === 1 ? BACK : [[41, 25], [31, 17], [15, 28], [3, 43]], false); return; }
    if (mode === 'plan') { act('buy0'); act('take2'); if (T.silver) act('buy2'); } else if (mode === 'greedy') { act('take0'); act('take2'); }
    if ((T.bot || 0) < 2) { flock(IN, true); return; }
    const shore = at(40, 26), alha = foes.filter((u) => u.line === 1 || (u.line === 2 && T.guard)), base = mode === 'proud' && T.stage ? alha : foes.filter((u) => far(u, shore) < 13);
    for (const u of me) { if (u === P && weak) { flee(g, u, at(33, 25)); continue; } const f = nearest(u, base), d = f ? far(f, u) : 99; if (f && (mode === 'proud' || d < 12)) { if (!u.order || u.order.t === 'move') g.cmdMove([u], f.x, f.y, true); } else if (T.stage === 3 && alha.length && alha.length < 9 && me.length > 14) { const q = nearest(u, alha); if (!u.order || u.order.t === 'move') g.cmdMove([u], q.x, q.y, true); } else if (far(u, shore) > 6) send(g, [u], shore); }
  },
  tarain(g, mode, me) { // hold the ground, the king out of the worst; from the last charge on everybody at the nearest enemy
    if (mode === 'idle') return;
    if (mode === 'advice') { // word for word what the messages say: everybody holds the ground, the archers one step behind the spears; the horsemen take the lancers from the side; then Muhammad of Ghor
      const T = g.task, P = one(g, 'prithviraj'), foes = men(g, 1), all = me.filter((u) => u.type !== 'villager' && u !== P), M = foes.find((u) => u.type === 'muizz'), ride = all.filter((u) => u.type === 'rajput' || u.type === 'horseman'), bows = all.filter((u) => u.def.cls === 'archer');
      if (P && P.hp < P.maxHp * 0.6) flee(g, P, S(60, 60)); if (T.said < 1) return;
      if (all.some((u) => !u.holds)) g.cmdStance(all, true);
      if (!T.placed) { T.placed = 1; const F = all.filter((u) => u.def.cls === 'inf'), c = { x: F.reduce((q, u) => q + u.x, 0) / F.length, y: F.reduce((q, u) => q + u.y, 0) / F.length }; if (bows.length) g.cmdMove(bows, c.x + 1.8, c.y + 1.8, false); }
      if (M && (T.shield === 2 || T.back)) { const us = T.back ? all : ride.concat(all.filter((u) => far(u, M) < 12)); for (const u of us) if (!u.order || u.order.id !== M.id) g.cmdAttack([u], M); return; }
      if (T.stage >= 2 && T.stage < 9) { const lance = foes.filter((f) => f.type === 'ghuridlancer' && all.some((u) => far(u, f) < 9)); for (const u of ride) { const f = nearest(u, lance); if (f && (!u.order || u.order.t === 'move')) g.cmdMove([u], f.x, f.y, true); } }
      return;
    }
    const P = one(g, 'prithviraj'), foes = men(g, 1); if (P && P.hp < P.maxHp * 0.55) flee(g, P, S(62, 62));
    if (g.task.stage >= 4) for (const u of me) { const f = nearest(u, foes); if (f && u !== P && !u.order) g.cmdMove([u], f.x, f.y, true); }
  },
  tarain2(g, mode, me) {
    const T = g.task, P = one(g, 'prithviraj'), foes = men(g, 1), H = slant(105, 0); if (mode === 'idle' || !P) return;
    if (mode === 'chase') { for (const u of me) { const f = nearest(u, foes); if (f && (!u.order || u.order.t === 'move')) g.cmdMove([u], f.x, f.y, true); } return; }
    const TENT = [[89, -11], [89, 11], [103, 21], [97, 40], [121, -3], [97, -40], [103, -21]], ID = [0, 1, 3, 5, 6, 4, 2];
    const next = TENT.findIndex((t, k) => !T.woke[ID[k]]); if (next >= 0 && g.time > 12 && g.time < 60) { flee(g, P, slant(...TENT[next])); for (const u of me) if (u !== P && far(u, H) > 8 && (!u.order || u.order.auto)) flee(g, u, H); return; }
    if (file.tarain2.acts(g).length && (T.mean < 0.85)) file.tarain2.act(g, 'eat');
    const M = foes.find((u) => u.type === 'muizz'), weak = P.hp < P.maxHp * 0.5, close = foes.filter((u) => u.fresh && far(u, H) < 17);
    if (far(P, H) > 4) flee(g, P, H);
    for (const u of me) { if (u === P) continue;
      const f = nearest(u, close.length ? close : foes.filter((q) => far(q, H) < 9)); if (f && far(f, u) < (close.length ? 12 : 3)) { if (!u.order || u.order.t === 'move') g.cmdMove([u], f.x, f.y, true); }
      else if (T.second && T.mean > 0.4 && M && foes.filter((q) => q.fresh).length < 5) { if (!u.order) g.cmdMove([u], M.x, M.y, true); }
      else if (far(u, H) > 7 && (!u.order || u.order.t === 'attack' && far(u, H) > 10)) flee(g, u, H); }
  },
};
PLAY.gudapura = withVillage(PLAY.gudapura, { build: ['barracks', 'range', 'stable'], train: { swordsman: 2, spearman: 3, archer: 2, rajput: 2 }, villagers: 12 }); // opens with a village
PLAY.mahoba = withVillage(PLAY.mahoba, { build: ['barracks', 'range', 'stable'], train: { swordsman: 2, spearman: 3, archer: 2, rajput: 2 }, villagers: 12 }); // opens with a village
PLAY.tarain = withVillage(PLAY.tarain, { build: ['barracks', 'range', 'stable'], train: { swordsman: 2, spearman: 3, archer: 2, rajput: 2 }, villagers: 12 }); // opens with a village
PLAY.tarain2 = withVillage(PLAY.tarain2, { build: ['barracks', 'range', 'stable'], train: { swordsman: 2, spearman: 3, archer: 2, rajput: 2 }, villagers: 12 }); // opens with a village
