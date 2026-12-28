// The practice player for the campaign of Peshwa Bajirao. Used by pulakeshin.mjs and durgavati_screens.cjs like durgavati_play.mjs.
// palkhed: ring (rides before the Nizam, then a troop at each water place), straight (the same, but the shortest way), storm (attacks the camp), river (everybody at one ford), idle.
// jaitpur: choose (six men to each road, the rest frees the fort and then meets the son), heap (all together from place to place), ringonly (all to the roads, none to the fort), blind (nobody turns against the son), camp (storms the camp), idle.
// delhi: turn (banner, fall back, sign, away), stages (the same, one troop, back in stages: for the slow hand), guns (attacks them beside their cannon), early (gives the sign at once), stand (fights at Malcha without the sign), greedy (after them to the gate), stay (never leaves), idle.
// bhopal: starve (a troop on each road, the grass, then round the marching square out of reach), storm (at the town), charge (the same as starve, but rides at the square), far (lets the square go), nocarts (all sit together), idle.
import * as file from '../../js/missions/bajirao.js';
import { withVillage } from './village_play.mjs';
export const GOOD = { palkhed: ['ring'], jaitpur: ['choose'], delhi: ['turn'], bhopal: ['starve'] }, SLOW = { delhi: 'stages' }, BAD = { palkhed: ['storm', 'river', 'idle'], jaitpur: ['heap', 'ringonly', 'blind', 'camp', 'idle'], delhi: ['guns', 'early', 'stand', 'greedy', 'stay', 'idle'], bhopal: ['storm', 'charge', 'far', 'nocarts', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3) g.cmdMove([u], to.x, to.y, false); };
export const PLAY = {
  palkhed(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'bajirao'), army = me.filter((u) => u !== P), O = file.CAMP.x - 58.5, at = (x, y) => ({ x: x + O, y: y + O }); if (mode === 'idle' || !P) return;
    if (T.phase === 'ride') {
      if (mode === 'storm') { march(g, me, T.L, 2); return; }
      const way = [[104, 62], [96, 64], [88, 66], [79, 69], [70, 72], [60, 73], [50, 74], [45, 74]].map(([x, y]) => at(x, y)); T.robot ||= 0;
      if (far(P, T.L) < (mode === 'straight' ? 19.5 : 12.5) && far(P, way[T.robot]) < 3 && T.robot < way.length - 1) T.robot++;
      flee(g, P, way[T.robot]); for (const u of army) flee(g, u, at(44 + (u.id % 6), 58 + (u.id % 5))); return;
    }
    if (mode === 'storm') { march(g, me, file.CAMP, 3); return; }
    if (mode === 'river') { me = army; flee(g, P, at(30, 32)); march(g, me, file.WATER[0].at, 5); return; }
    const foes = men(g, 1).filter((u) => u.party >= 0), carry = foes.filter((u) => u.type === 'watercarrier'), post = [[41, 44], [40, 86], [81, 67], [65, 41]].map(([x, y]) => at(x, y));
    army.forEach((u) => { u.q ??= post.reduce((b, p, k) => (far(p, u) + me.filter((o) => o.q === k).length * 6 < far(post[b], u) + me.filter((o) => o.q === b).length * 6 ? k : b), 0); });
    post.forEach((p, k) => { const mine = army.filter((u) => u.q === k), c = foes.filter((u) => u.party === k); if (c.length && far(c[0], file.CAMP) > 14) march(g, mine, carry.find((u) => u.party === k) || c[0], 1.5); else for (const u of mine) if (far(u, p) > 4) flee(g, u, p); });
    const big = foes.reduce((b, u) => { b[u.party] = (b[u.party] || 0) + 1; return b; }, {}), k = Object.keys(big).sort((a, b) => big[b] - big[a])[0]; const c = k !== undefined && foes.find((u) => u.party === +k && far(u, file.CAMP) > 14);
    if (big[k] > 20) for (const u of army) if (far(u, c || post[k]) > 14 || !u.order) march(g, [u], c || post[k], 4); const back = post[c ? c.party : 0]; flee(g, P, { x: back.x + (back.x - file.CAMP.x) * 0.3, y: back.y + (back.y - file.CAMP.y) * 0.3 });
  },
  jaitpur(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'bajirao'), O = file.POSTS[0].at.x - 14, at = (x, y) => ({ x: x + O, y: y + O }), foes = men(g, 1), gate = at(54, 43.5), round = (us, to) => { for (const u of us) { const by = to.y < at(0, 40).y && u.y > at(0, 52).y && u.x < at(38, 0).x ? at(33, 50) : to.y > at(0, 60).y && u.y < at(0, 42).y && u.x < at(38, 0).x ? at(33, 50) : to; if (by === to) march(g, [u], to, 3); else flee(g, u, by); } }, post = file.POSTS.map((p) => p.at); if (mode === 'idle' || !P) return;
    if (mode === 'camp') { march(g, me, at(16, 46), 3); return; }
    if (mode === 'heap') { const list = [post[2], gate, post[1], post[0], post[3]]; T.robot ||= 0; const to = list[T.robot % 5]; if (far(P, to) < 6 && !foes.some((u) => far(u, to) < 8)) T.robot++; march(g, me, to, 4); return; }
    const riders = me.filter((u) => u.type === 'marathahorse'), foot = me.filter((u) => u.type !== 'marathahorse' && u !== P); T.robot ||= 0;
    riders.forEach((u) => { u.q ??= mode === 'ringonly' ? u.id % 4 : u.id % 66 < 30 ? u.id % 4 : 4; });
    if (g.time < 60 && mode !== 'x') { // two troops sweep the four roads
      const a = riders.filter((u) => u.q === 2 || u.q === 1), b = riders.filter((u) => u.q === 3 || u.q === 0), clean = (k) => !foes.some((u) => far(u, post[k]) < 7); march(g, a, clean(2) ? post[1] : post[2], 3); round(b, clean(3) ? post[0] : post[3]);
      if (clean(2) && a.length > 11) a.slice(0, 6).forEach((u) => { u.q = 2; }); if (clean(3)) b.slice(0, 6).forEach((u) => { u.q = 3; });
      march(g, a.filter((u) => u.q === 2), post[2], 3); march(g, b.filter((u) => u.q === 3), post[3], 3);
    } else for (let k = 0; k < 4; k++) { const all = riders.filter((u) => u.q === k); if (all.length < 6) { const f = riders.filter((u) => u.q === 4).sort((a, b) => far(a, post[k]) - far(b, post[k]))[0]; if (f && mode !== 'ringonly') f.q = k; } else if (all.length > 6 && mode !== 'ringonly') all.slice(6).forEach((u) => { u.q = 4; }); round(all, post[k]); }
    const main = riders.filter((u) => u.q === 4), danger = post.findIndex((p) => foes.filter((u) => far(u, p) < 12).length > 3), son = foes.filter((u) => u.son && far(u, at(45, 9)) < 34);
    let to = T.free ? (son.length && mode !== 'blind' ? at(42, 24) : danger >= 0 ? post[danger] : T.son === 2 ? at(30, 60) : mode === 'blind' ? at(48, 60) : at(42, 26)) : gate; if (mode === 'ringonly') return march(g, [P], post[2], 3);
    round(main, to); march(g, foot, mode === 'blind' ? gate : son.length || T.son !== 2 ? at(42, 27) : post[1], 4); if (P.hp < P.maxHp * 0.6) flee(g, P, at(53, 49)); else flee(g, P, to === gate ? at(48, 62) : to === post[0] ? at(22, 27) : to === post[3] ? at(30, 80) : to === post[2] ? at(52, 72) : at(49, 32));
  },
  delhi(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'bajirao'), O = file.SHOW[0].x - 29, at = (x, y) => ({ x: x + O, y: y + O }), foes = men(g, 1), force = foes.filter((u) => u.city); if (mode === 'idle' || !P) return;
    const main = me.filter((u) => u.id % 1 === 0 && (u.home ??= far(u, file.WINGS[0]) < 9 ? 1 : far(u, file.WINGS[1]) < 9 ? 2 : 0) === 0 && u !== P), wings = me.filter((u) => u.home), ride = (to) => { flee(g, P, to); for (const u of main) flee(g, u, { x: to.x + 2 + (u.id % 4), y: to.y + 2 + (u.id % 3) }); };
    if (mode === 'stages') { // for a slow hand: the troop of the Peshwa always goes as one, back in stages, each time they come near; the two wings wait where they are
      const all = [P, ...main], go = (us, to) => { for (const u of us) { const o = u.order; if (far(u, to) > 5 && !(o && o.t !== 'attack' && o.x !== undefined && Math.hypot(o.x - to.x, o.y - to.y) < 5)) g.cmdMove([u], to.x, to.y, false); } };
      if (T.phase === 'show') { const k = [2, 1, 0].find((q) => !T.shown[q]); if (k === undefined) return; T.robot ||= 0; const way = [[at(35, 88), file.SHOW[2]], [at(35, 88), file.SHOW[1]], [file.SHOW[0]]][2 - k]; if (T.robotK !== k) { T.robotK = k; T.robot = 0; } if (T.robot < way.length - 1 && far(P, way[T.robot]) < 6) T.robot++; go(all, way[T.robot]); return; }
      if (T.phase === 'rest') { T.robot = 0; go(all, at(50, 86)); go(wings.filter((u) => u.home === 1), file.WINGS[0]); go(wings.filter((u) => u.home === 2), file.WINGS[1]); return; }
      if (T.phase === 'come' || T.phase === 'chase') {
        const back = [at(38, 76), at(46, 83), at(54, 90), at(62, 97)]; if (T.robotW !== T.wave) { T.robotW = T.wave; T.robot = 0; } const near = Math.min(99, ...force.map((u) => far(u, P)));
        if (T.ripe && force.filter((u) => far(u, at(28, 76)) > 18).length > force.length * 0.6) { file.delhi.act(g, 'sign'); return; }
        if (T.robot < 3 && near < 12 && far(P, back[T.robot]) < 6) T.robot++; else if (T.robot > 0 && near > 17 && far(P, back[T.robot]) < 6) T.robot--; /* they have lost interest: nearer again */ go(all, back[T.robot]); return;
      }
      if (T.phase === 'turn') { const c = force.length ? { x: force.reduce((s, u) => s + u.x, 0) / force.length, y: force.reduce((s, u) => s + u.y, 0) / force.length } : at(50, 86); march(g, me.filter((u) => u !== P), c, 3); if (force.some((u) => far(u, P) < 7)) flee(g, P, at(66, 98)); return; }
      const bar = foes.filter((u) => u.army === 3), out = at(88, 105); if (bar.length > 3) { march(g, me.filter((u) => u !== P), at(74, 95), 4); go([P], at(62, 92)); return; } go(me, out); return;
    }
    if (T.phase === 'show') { const k = [2, 1, 0].find((k) => !T.shown[k]); if (k === undefined) return; const by = P.x < at(24, 0).x && k !== 2 && P.y > at(0, 70).y ? at(35, 88) : k === 2 && P.x > at(34, 0).x ? at(35, 88) : null; const far_ = by && far(P, by) > 5 ? by : file.SHOW[k]; if (by && far(P, by) <= 5) P.bent = 1; ride(P.bent && k !== 2 ? file.SHOW[k] : P.x < at(34, 0).x && k === 2 ? file.SHOW[k] : far_); return; }
    if (T.phase === 'rest') { march(g, me.filter((u) => u !== P), at(50, 86), 6); flee(g, P, at(50, 90)); return; }
    if (T.phase === 'come') { if (mode === 'guns') { march(g, me, at(26, 69), 3); return; } if (T.wave === 2) for (const u of wings) flee(g, u, at(64 + (u.id % 5), 88 + (u.id % 4))); ride(T.wave === 2 ? at(38, 76) : at(40, 76)); return; }
    if (T.phase === 'chase') {
      if (mode === 'guns') { march(g, me, at(26, 69), 3); return; } if (mode === 'stand') { march(g, me, at(46, 84), 4); return; }
      if (mode === 'early') file.delhi.act(g, 'sign'); if (T.ripe && force.filter((u) => far(u, at(28, 76)) > 18).length > force.length * 0.7) { file.delhi.act(g, 'sign'); return; }
      const lead = force.reduce((b, u) => (!b || far(u, P) < far(b, P) ? u : b), null), d = lead ? far(lead, P) : 99; if (T.wave === 2) for (const u of wings) flee(g, u, at(64 + (u.id % 5), 88 + (u.id % 4))); const to = at(60, 96), w = far(lead, to), q = Math.min(1, 11 / w), aim = { x: lead.x + (to.x - lead.x) * q, y: lead.y + (to.y - lead.y) * q }; if (d < 8 || d > 12.5) ride(aim); return;
    }
    if (T.phase === 'turn') { const c = force.length ? { x: force.reduce((s, u) => s + u.x, 0) / force.length, y: force.reduce((s, u) => s + u.y, 0) / force.length } : at(50, 86); march(g, me.filter((u) => u !== P), c, 2); { const e = at(72, 100), w = far(c, e); flee(g, P, { x: c.x + (e.x - c.x) * Math.min(1, 13 / w), y: c.y + (e.y - c.y) * Math.min(1, 13 / w) }); } return; }
    if (mode === 'greedy') { march(g, me, at(10, 58), 2); return; } if (mode === 'stay') { march(g, me, at(48, 85), 5); return; }
    const bar = foes.filter((u) => u.army === 3); if (bar.length > 5 && mode === 'turn') { march(g, me.filter((u) => u !== P), at(74, 95), 3); flee(g, P, at(60, 90)); return; }
    const out = at(88, 105); for (const u of me) flee(g, u, { x: out.x + (u === P ? 0 : (u.id % 5) - 2), y: out.y + (u === P ? 0 : (u.id % 3) - 1) });
  },
  bhopal(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'bajirao'), O = file.CAMP.x - 58.5, at = (x, y) => ({ x: x + O, y: y + O }), foes = men(g, 1); if (mode === 'idle' || !P) return;
    if (mode === 'storm') { march(g, me, at(56, 48), 3); return; } if (mode === 'nocarts' && T.phase === 'shut') { march(g, me, at(70, 12), 6); return; }
    const post = [at(23, 18), at(97, 48), at(9, 66), at(37, 30)], army = me.filter((u) => u !== P); army.forEach((u) => { u.q ??= u.type === 'malharrao' ? 0 : u.type === 'ranojishinde' ? 1 : far(u, at(22, 16)) < 9 ? 0 : far(u, at(101, 49)) < 9 ? 1 : u.id % 5 < 2 ? 2 : 3; });
    const guns = g.ents.filter((e) => e.kind === 'unit' && !e.dead && (e.gun >= 0 || e.corner >= 0)), safe = (p) => !guns.some((m) => far(m, p) < 11.5);
    if (T.phase !== 'march') {
      const grass = [at(52, 5), at(37, 30), at(20, 39)], order = [2, 0, 1].findIndex((k) => T.grass[k] >= 0);
      for (let q = 0; q < 4; q++) {
        const us = army.filter((u) => u.q === q), home = q === 3 && order >= 0 ? grass[order] : post[q]; if (!us.length) continue; const c = { x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length };
        const f = foes.filter((u) => (u.train >= 0 || u.raid) && safe(u) && far(u, post[q]) < (q === 3 ? 30 : 24)).sort((a, b) => far(a, c) - far(b, c))[0], cart = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.type === 'supplycart' && safe(e) && far(e, post[q]) < 24).sort((a, b) => far(a, c) - far(b, c))[0];
        for (const u of us) if (f) march(g, [u], f, 2); else if (cart) flee(g, u, cart); else if (far(u, home) > 3) flee(g, u, home);
      }
      flee(g, P, at(47, 18)); return;
    }
    const C = T.C; if (mode === 'charge') { march(g, me, C, 2); return; } if (mode === 'far') { march(g, me, at(80, 16), 6); return; }
    const raid = foes.filter((u) => (u.raid || u.train >= 0) && safe(u) && far(u, C) > 13), cart = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.type === 'supplycart' && !e.gone && far(e, C) > 15 && far(e, C) < 40);
    army.forEach((u, k) => {
      const f = raid.filter((r) => far(r, u) < 22).sort((a, b) => far(a, u) - far(b, u))[0]; if (f && safe(f)) { march(g, [u], f, 1.5); return; } if (cart.length && k % 4 === 0) { flee(g, u, cart[0]); return; }
      const a = -2.6 + (k / army.length) * 2.6, r = 19, p = { x: C.x + Math.cos(a) * r, y: C.y + Math.sin(a) * r }; if (far(u, p) > 3.5) flee(g, u, p); else if (u.order && u.order.t === 'attack') flee(g, u, p);
    });
    flee(g, P, { x: C.x + 21, y: C.y - 8 });
  },
};
PLAY.palkhed = withVillage(PLAY.palkhed, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
PLAY.bhopal = withVillage(PLAY.bhopal, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
PLAY.jaitpur = withVillage(PLAY.jaitpur, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
PLAY.delhi = withVillage(PLAY.delhi, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
