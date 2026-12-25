// The practice players for the campaign of Shivaji, used by shivaji.mjs and shivaji_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
import * as file from '../../js/missions/shivaji.js';
import JAVLI from '../../js/lands/pratapgad.js';
import TABLE from '../../js/lands/panhala.js';
import GORGE from '../../js/lands/pavankhind.js';
import HILL from '../../js/lands/purandar.js';
export const GOOD = { purandar: ['stones'], kolhapur: ['wings'], panhala: ['two'], pavankhind: ['turns'], chakan: ['ears'], pratapgad: ['sides'], purandar1665: ['once'], pune: ['quiet'] }, BAD = { purandar: ['idle', 'down', 'bare'], kolhapur: ['idle', 'front'], panhala: ['idle', 'one'], pavankhind: ['idle', 'out'], chakan: ['idle', 'sally'], pratapgad: ['idle', 'seen', 'alone'], purandar1665: ['idle', 'out'], pune: ['idle', 'cruel', 'rush'] };
const O = 29, far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), S = ([x, y]) => ({ x: x + O, y: y + O });
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o), one = (g, type) => men(g, 0).find((u) => u.type === type);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const free = (u) => !u.order || u.order.t === 'wait';

const steps = (u, line) => { let k = 0, b = 1e9; line.forEach((p, n) => { const d = far(u, S(p)); if (d < b) { b = d; k = n; } }); return k; };
export const PLAY = {
  // once: holds Vajragad until its wall is open and few are left, then the great fort; one sortie, after a storm is beaten; back behind the wall when the guns are dumb; never: the same without the sortie; out: everybody at the guns as soon as they stand; idle: nothing
  // quiet: with the wedding, then through the kitchen wall, the servants out first, the Khan, and home; cruel: the same, but nobody lets the servants out; bold: as quiet, but home by the main street; rush: no waiting, straight to the wall behind the house; idle: nothing
  pune(g, mode, me) {
    const T = g.task, P = one(g, 'shivaji'); if (mode === 'idle' || !P) return; const at = (x, y) => S([x, y]), first = me.filter((u) => u === P || u.band === 1 || (T.woke && far(u, S([29, 28])) < 16)), to = (us, p, r = 1.6) => { for (const u of us) if (far(u, p) > r && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 2)) g.cmdMove([u], p.x + (u.id % 3 - 1) * 0.7, p.y + (u.id % 2) * 0.7, false); };
    const guest = g.ents.find((u) => u.role === 'wedding' && !u.dead), old = g.ents.some((e) => e.old && !e.dead), K = g.ents.find((u) => u.type === 'shaistakhan' && !u.dead);
    if (T.struck) { // home by the lanes along the river; bold: down the main street
      if (mode === 'bold') { to(me, at(4, 56.5), 2); return; } const way = [[29.5, 31], [22, 29.5], [12, 36], [2, 46], [4, 56.5]];
      for (const u of me) { if (u === P && P.hp > P.maxHp / 2 && me.length > 8 && me.filter((v) => far(v, P) < 5).length < 6) { if (u.order && u.order.t === 'move') g.cmdStop([u]); continue; } if (u.band > 1 && far(u, at(31, 34)) > 16) { to([u], at(...(u.band === 3 && u.y < at(0, 45).y ? way[3] : way[4])), 2); continue; } u.step ??= u.y < at(0, 33).y ? 1 : 0; if (far(u, at(...way[u.step])) < 2.5 && u.step < 4) u.step++; to([u], at(...way[u.step]), 1); } return;
    }
    const lane = (b, way) => { const us = me.filter((u) => u.band === b), h = us[0]; if (!h || T.loud) return; T.bot ??= {}; const k = T.bot[b] ||= 1, p = at(...way[k - 1]), next = way[k]; if (us.filter((u) => far(u, p) < 3).length > us.length * 0.8 && next) { const r = g.ents.find((u) => u.lamp && u.round === 0 && !u.dead); if (!next[2] || !r || far(r, at(...next)) > 11) T.bot[b]++; } to(us, p, 1.8); };
    if (mode !== 'rush') { lane(2, [[27, 63], [17.5, 53], [17.5, 40, 1], [17.5, 31.5], [21, 24.5, 1], [28.5, 19]]); lane(3, [[13, 29], [21, 24.5, 1], [28.5, 21]]); if (guest) return; } // the first band walks along by itself
    if (old) { const lamp = g.ents.find((u) => u.lamp && u.round === 0 && !u.dead), c = lamp && far(lamp, at(29.5, 31)); if (!T.loud && mode !== 'rush' && lamp && P.x > at(37, 0).x && lamp.x > at(27, 0).x) return; T.loud || mode === 'rush' || !lamp || c > 9 || first.some((u) => u.y > S([0, 26]).y && far(u, at(29.5, 32)) < 2 && c > 7) ? to(first, at(29.5, 31.6), 1.4) : to(first, at(28.5, 25), 2); return; }
    if (mode !== 'cruel') file.pune.act(g, 'free');
    const foes = men(g, 1).filter((u) => far(u, at(31, 38)) < 9);
    for (const u of first) { if (u === P && P.hp < P.maxHp * 0.65) { to([u], at(29.5, 35), 1); continue; } if (K && !K.fled) { if (u.order?.id !== K.id) g.cmdAttack([u], K); } else if (free(u)) { const t = u.x > at(26, 0).x && u.y > at(0, 34).y && nearest(u, foes); if (t) g.cmdAttack([u], t); else g.cmdMove([u], at(33, 35.4).x, at(33, 35.4).y, false); } }
  },
  purandar1665(g, mode, me) {
    const T = g.task, B = one(g, 'murarbaji'), foes = men(g, 1).filter((v) => v.type !== 'siegegun'), W = S([39, 57]), guns = g.ents.filter((e) => e.type === 'siegegun' && !e.dead), live = guns.filter((u) => !(u.nailed > g.time)); if (mode === 'idle') return;
    if (mode === 'out') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } return; }
    const small = me.filter((u) => u.vajra && u.y < O + 30), quit = !T.small || small.length < 5, storm = foes.filter((v) => v.storm), own = me.filter((u) => !small.includes(u) || quit), raid = T.sortie && g.time < T.sortie + 34 && live.length;
    for (const u of small) if (!quit) { const t = nearest(u, foes.filter((v) => v.y > O + 16 && !v.crew)); if (t && far(t, u) < 12 && free(u)) g.cmdAttack([u], t); }
    if (raid) { for (const u of own) if (!u.def.projectile) { if (u.hp < u.maxHp * (u === B ? 0.55 : 0.25)) { g.cmdMove([u], W.x, W.y, false); continue; } const t = nearest(u, foes.filter((v) => v.crew)), gun = g.time < T.sortie + 13 && live.find((v) => v.gun === (u === B ? 2 : u.id % 3 + 1)) || nearest(u, live); if (t && far(t, u) < 5 && g.time > T.sortie + 15) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (gun && far(gun, u) > 1.8) g.cmdMove([u], gun.x, gun.y + 1, false); } return; }
    const ready = mode === 'once' && T.set && !T.sortie && B && B.hp > B.maxHp * 0.6 && !storm.length && g.time > T.fell + 70;
    if (ready) { if (men(g, 0).filter((u) => far(u, B) < 6 && !u.def.projectile).length >= 13) { file.purandar1665.act(g, 'sortie'); return; } for (const u of own) if (!u.def.projectile) g.cmdMove([u], W.x - 2 + u.id % 4, W.y - 1 + u.id % 3, false); return; }
    for (const u of own) {
      const t = nearest(u, foes.filter((v) => (v.storm || v.ride) && v.y > O + 50));
      if (u === B && u.hp < u.maxHp * 0.45) { if (far(u, S([38, 61])) > 2) g.cmdMove([u], ...Object.values(S([38, 61])), false); continue; }
      if (t && far(t, u) < 14) { if (free(u) || (u.order.t === 'move' && u.y > O + 53)) g.cmdAttack([u], t); } else if (far(u, W) > 5 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], W.x - 2 + u.id % 5, W.y - 1 + u.id % 3, false);
    }
  },
  // ears: digs against the mine, builds the second wall, meets whoever comes in; sally: out at the guns at once; idle: nothing
  chakan(g, mode, me) {
    const T = g.task, F = one(g, 'firangoji'), foes = men(g, 1), W = S([44, 15]), H = S([36, 24]), G = S([41, 24]); if (mode === 'idle' || !F) return;
    if (mode === 'sally') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } return; }
    const ear = me.filter((u) => u.type === 'mavala').slice(0, 7), away = T.dig > 0.85, dig = !T.blown && T.told && !away;
    if (dig && T.foiled >= 1) file.chakan.act(g, 'inner');
    for (const u of me) {
      const t = nearest(u, foes.filter((v) => v.x < H.x + 8.5 && v.y > H.y - 9.5 || far(v, G) < 6 || (T.blown && far(v, W) < 6)));
      if (u === F && u.hp < u.maxHp * 0.5) { if (far(u, S([32, 26])) > 2 && !(u.order && u.order.t === 'move')) g.cmdMove([u], ...Object.values(S([32, 26])), false); continue; }
      if (dig && ear.includes(u) && !(t && far(t, u) < 5)) { const p = S([41 + u.id % 2, 17 + u.id % 3]); if (far(u, p) > 1.5 && !(u.order && u.order.t === 'move')) g.cmdMove([u], p.x, p.y, false); continue; }
      const post = T.blown || away ? S([39, 22]) : G; if (t) { if (free(u)) g.cmdAttack([u], t); } else if (far(u, post) > 5 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], post.x - u.id % 3, post.y + u.id % 5 - 2, false);
    }
  },
  // turns: stands at the eastern mouth of the pass, tired men go back to rest and rested ones come forward; out: runs out to meet them; idle: nothing
  pavankhind(g, mode, me) {
    const M = GORGE.marks, P = S(M.Pass), R = S(M.Rest), foes = men(g, 1); if (mode === 'idle') return;
    if (mode === 'out') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); else g.cmdMove([u], ...Object.values(S(M.East)), true); } return; }
    const line = { x: P.x + 4, y: P.y };
    for (const u of me) {
      const t = nearest(u, foes), rest = far(u, R) < 4.5, h = u.hp / u.maxHp; u.tired = u.tired ? h < 0.9 : h < 0.45;
      if (u.tired && (foes.length < 25 || u.type === 'bajiprabhu')) { if (!rest && !(u.order && u.order.t === 'move')) g.cmdMove([u], R.x + u.id % 4 - 2, R.y + u.id % 3 - 1, false); continue; }
      if (t && t.x < P.x + 11 && far(t, u) < 14) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (far(u, line) > 5 && (free(u) || (u.order.t === 'attack' && t && t.x > P.x + 14))) g.cmdMove([u], line.x - u.id % 4, line.y + u.id % 5 - 2, false);
    }
  },
  // two: Shiva Kashid goes along the ridge first; when the riders have him, Shivaji goes through the valley with the men in front of him; one: Shivaji with everybody along the ridge; idle: nothing
  panhala(g, mode, me) {
    const T = g.task, box = T.litters.map((id) => g.byId.get(id)), king = box[T.king], foes = men(g, 1); if (mode === 'idle' || !king) return;
    const way = (u, line, ahead = 1) => { const k = Math.min(line.length - 1, steps(u, line) + ahead), p = S(line[k]); if (!u.order || u.order.t !== 'move' || far(u.order, p) > 2) g.cmdMove([u], p.x, p.y, false); }, valley = TABLE.road('valley'), ridge = TABLE.road('ridge');
    if (mode === 'one') { file.panhala.act(g, T.king ? 'swap' : ''); for (const u of [box[0], ...me.filter((v) => v !== box[1] && v !== box[0])]) if (u && (free(u) || u === box[0])) way(u, ridge, 2); return; }
    if (box[0] && !T.taken) way(box[0], ridge); const go = T.found === 0 || T.taken; if (!go) return;
    const band = me.filter((u) => u.type !== 'litter' && u.id !== undefined && far(u, king) < 40), front = steps(king, valley), foe = nearest(king, foes.filter((v) => !v.rider || far(v, king) < 9)), danger = foe && far(foe, king) < 12;
    if (danger) { g.cmdStop([king]); for (const u of band) { const t = nearest(u, foes.filter((v) => far(v, king) < 14)); if (t && (free(u) || u.order.t === 'move')) g.cmdAttack([u], t); } }
    else { way(king, valley); for (const u of band) if (free(u) || far(u, king) > 7 || u.order.t === 'move') { const p = S(valley[Math.min(valley.length - 1, front + 1)]); g.cmdMove([u], (p.x + king.x * 2) / 3 + u.id % 3 - 1, (p.y + king.y * 2) / 3 + u.id % 4 - 1, false); } }
  },
  // wings: everybody rides wide round one wing after the other and strikes it from behind, then the centre; front: at the nearest enemy; idle: nothing
  kolhapur(g, mode, me) {
    const T = g.task, L = T.line, foes = men(g, 1), P = one(g, 'shivajirides'); if (mode === 'idle' || !P) return;
    if (mode === 'front') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } return; }
    const k = [0, 1, 3, 2].find((n) => !T.blocks[n].broken && T.blocks[n].n); if (k === undefined || (k === 2 && !T.blocks[3].broken)) return; const aim = foes.filter((u) => u.block === k), side = k === 2 ? 0 : T.blocks[k].side, ax = Math.cos(L.a), ay = Math.sin(L.a), out = Math.sign(side) * 9;
    const at = (i, j) => ({ x: L.x - i * ay - j * ax, y: L.y + i * ax - j * ay }), wide = at(side + out, 1); T.bot ??= {}; const fell = T.blocks.findIndex((b) => b.away), need = T.bot.rest ? 85 : 22;
    if (fell >= 0 || T.breath < need) { T.bot = { rest: 1 }; const w = at(0, -18), chase = foes.filter((v) => v.block === 3); for (const u of me) { const t = nearest(u, chase); if (t && far(t, u) < 9 && (u !== P || P.hp > P.maxHp * 0.6)) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (!u.order || u.order.t !== 'move' || far(u.order, w) > 6) g.cmdMove([u], w.x + u.id % 7 - 3, w.y + u.id % 5 - 2, false); } if (!T.blocks.some((b) => b.away && g.time < b.away + 20)) { if (T.breath > 84) T.bot = {}; } return; } T.bot.rest = 0;
    if (k !== 2 && !T.bot[k]) { for (const u of me) if (free(u) || u.order.t === 'attack' || far(u.order, wide) > 5) g.cmdMove([u], wide.x + u.id % 4 - 2, wide.y + u.id % 3 - 1, false); if (me.filter((u) => far(u, wide) < 6).length > me.length * 0.65) T.bot[k] = 1; return; }
    for (const u of me) { if (u === P && u.hp < u.maxHp * 0.6) { g.cmdMove([u], ...Object.values(at(side ? side + out * 2 : 20, 0)), false); continue; } if (free(u) || u.order.t === 'move' || (u.order.t === 'attack' && !aim.some((v) => v.id === u.order.id))) { const t = nearest(u, k === 2 ? aim.filter((v) => v.type !== 'elephant') : aim); if (t) g.cmdAttack([u], t); } }
  },
  // stones: waits above the third bend, rolls each heap when the bend is full, then burns the camp; bare: the same without stones; down: runs down to the camp at once; idle: nothing
  purandar(g, mode, me) {
    const T = g.task, P = one(g, 'shivaji'), M = HILL.marks, foes = men(g, 1), C = S(M.Camp), B = S(M.Bend3); if (mode === 'idle' || !P) return;
    if (mode === 'down') { for (const u of me) if (free(u)) g.cmdMove([u], C.x, C.y, true); return; }
    if (mode === 'stones') [1, 2, 3].forEach((k) => { const n = foes.filter((u) => u.wave && far(u, S(M['Bend' + k])) < 5).length; if (T.heaps[k - 1] && n >= 6 && T.wave >= k) file.purandar.act(g, 'heap' + (k - 1)); });
    const last = T.wave === 3 && T.beaten, tent = nearest(P, g.ents.filter((e) => e.type === 'camp' && !e.dead)), guards = foes.filter((u) => u.watch);
    for (const u of me) {
      if (last) { const t = nearest(u, guards.length ? guards : foes.filter((v) => far(v, C) < 8)); if (u === P && guards.length) continue; if (free(u)) { if (t) g.cmdAttack([u], t); else if (tent) g.cmdMove([u], tent.x + 2, tent.y + 2, false); } continue; }
      const t = nearest(u, foes.filter((v) => v.wave)), weak = u === P && u.hp < u.maxHp * 0.6;
      if (weak) { g.cmdMove([u], ...Object.values(S(M.Gate)), false); continue; }
      if (mode === 'stones' && [1, 2, 3].some((k) => T.heaps[k - 1] && far(u, S(M['Stones' + k])) < 2.5) && !(t && far(t, u) < 2)) continue;
      if (t && far(t, B) < 7 && free(u)) g.cmdAttack([u], t); else if (!t && free(u) && far(u, B) > 5) g.cmdMove([u], B.x - 3, B.y + 1, false);
    }
  },
  // sides: two bands on each quarter, from two sides; quick: gun at once, everybody at the nearest enemy; idle: nothing; seen: into the open before the gun; alone: Shivaji and his ten only
  pratapgad(g, mode, me) {
    const T = g.task, C = S(JAVLI.marks.Camp), P = one(g, 'shivaji'); if (mode === 'idle' || !P) return;
    const bands = me.filter((u) => u.band !== undefined || ['kanhoji', 'moropant', 'netaji', 'marathahorse'].includes(u.type)), ten = me.filter((u) => u.band === undefined && u.type === 'mavala'), foes = men(g, 1);
    if (mode === 'seen') { if (g.time < 60) { for (const u of me) if (free(u)) g.cmdMove([u], C.x, C.y, false); return; } }
    else if (!T.gun) { if (g.time > (mode === 'sides' ? 20 : 5)) file.pratapgad.act(g, 'gun'); return; }
    if (mode === 'alone') { const t = nearest(P, foes); if (t) for (const u of [P, ...ten]) if (free(u)) g.cmdAttack([u], t); return; }
    if (mode === 'sides') { // the quarters one after another, everybody at the same one from where he stands
      const k = [2, 0, 1, 3, 5].find((n) => !T.quarters[n].broken), aim = foes.filter((u) => u.quarter === k); if (P.hp < P.maxHp * 0.45 || T.quarters.slice(0, 4).every((q) => q.broken)) { g.cmdMove([P], ...Object.values(S(JAVLI.marks.Meeting)), false); }
      if (T.quarters.slice(0, 5).every((q) => q.broken) && (!T.reserve || g.time < T.reserve + 12)) { for (const u of me) if (u !== P && far(u, C) > 6 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], C.x - 4 + u.id % 6, C.y + 3 + u.id % 4, false); return; } // one crowd at the camp before the horse arrives
      for (const u of me) if (u !== P || (P.hp > P.maxHp * 0.6 && !T.quarters.slice(0, 4).every((q) => q.broken))) { if (free(u) || (u.order.t === 'attack' && u.order.auto)) { const kin = u.type === 'shivaji' || (u.type === 'mavala' && u.band === undefined), t = nearest(u, u.band === 0 || kin ? foes.filter((v) => v.quarter === 4).concat(T.quarters[4].broken ? aim : []) : aim.length ? aim : foes) || nearest(u, foes); if (t) g.cmdAttack([u], t); } }
      return;
    }
    for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); }
  },
};
