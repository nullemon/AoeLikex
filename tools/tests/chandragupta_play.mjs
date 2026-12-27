// The practice player for the campaign of Samrat Chandragupta Maurya, used by pulakeshin.mjs.
// seleucus: show (elephants spread over the crossings, then to where the columns go, half way when a column has no baggage; at last the Samrat to the tent), chase (everybody always to the place that is named), foot (the same without elephants), one (everybody stays at the upper crossing), over (everybody over the river to his camp), idle.
// pataliputra: edge (village after village from the outside in, seven men left in each, the rest together against Bhaddasala), bare (the same without guards), gate (straight at the army before the gate), idle.
// hotdish: three (the army in three parts, each from wood to wood while the chariots are elsewhere, a rider for Chanakya), run (three parts, but nobody ever waits in a wood), one (everybody on the middle road), fight, idle.
import * as file from '../../js/missions/chandragupta.js';
import { withVillage } from './village_play.mjs';
export const GOOD = { hotdish: ['three'], pataliputra: ['edge'], seleucus: ['show'] }, BAD = { hotdish: ['run', 'one', 'fight', 'idle'], pataliputra: ['bare', 'gate', 'idle'], seleucus: ['chase', 'foot', 'one', 'over', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const flee = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3.5)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
let game = null, step = [0, 0, 0];
export const PLAY = {
  hotdish(g, mode, me) {
    if (mode === 'idle') return; if (game !== g && g.time < 5) step = [0, 0, 0]; game = g; const T = g.task, foes = men(g, 1), swift = foes.filter((u) => u.swift), host = foes.filter((u) => !u.swift), R = file.ROADS;
    if (mode === 'fight') { const w = me.filter((u) => !u.order); if (w.length) g.cmdMove(w, 72, 45, true); return; }
    if (!T.back) { const C = me.find((u) => u.type === 'chandragupta'); for (const u of me) if (u !== C && (!u.order || u.order.t === 'move')) { const t = foes.filter((f) => f.van).sort((a, b) => far(a, u) - far(b, u))[0]; if (t && far(t, u) < 14) g.cmdAttack([u], t); } return; } // first the vanguard
    const K = g.ents.find((u) => u.type === 'chanakya' && !u.dead), foot = me.filter((u) => u.def.cls !== 'cav'), horse = me.filter((u) => u.def.cls === 'cav'), C = horse.find((u) => u.type === 'chandragupta');
    let rider = null; if (K && T.lag >= 2 && !K.with) { rider = horse.filter((u) => u !== C).sort((a, b) => far(a, K) - far(b, K))[0] || C; if (rider) flee(g, [rider], K, 0.8); }
    for (let k = 0; k < 3; k++) {
      const us = [...foot.filter((u, n) => (mode === 'one' ? 1 : u.id % 3) === k), ...horse.filter((u) => (mode === 'one' || u === C || (K && K.with === u.id) ? 1 : u.id % 3) === k && u !== rider)]; if (!us.length) continue;
      const line = [...R[k].woods, R[k].end], here = mid(us), last = step[k] ? line[step[k] - 1] : null, next = line[Math.min(3, step[k])];
      if (!last) { flee(g, us, next); if (us.filter((u) => far(u, next) < 6).length > us.length * 0.8) step[k] = 1; continue; }
      const away = (p) => Math.min(99, ...swift.map((u) => far(u, p))), on = T.troop.some((q) => q.on === k), there = us.filter((u) => far(u, last) < 6).length > us.length * 0.75, press = host.some((u) => !u.track && far(u, last) < 7), rested = us.filter((u) => (u.tire || 0) > 14).length < us.length * 0.3, dry = T.out && T.troop.every((q) => q.dry) && T.troop.every((q) => q.till - g.time > 14), clear = mode === 'run' || (rested && dry) || (rested && T.out && !on && away(last) > 30 && away(next) > 30);
      if (there && (press || clear) && step[k] < 4) { step[k]++; flee(g, us, line[Math.min(3, step[k] - 1)], 1); } else if (step[k] === 4) { const B = foes.filter((u) => u.bar === k + 1); for (const u of us) { const t = B.sort((a, b) => far(a, u) - far(b, u))[0]; if (t && u !== C && far(t, u) < 11) { if (!u.order || u.order.t === 'move') g.cmdAttack([u], t); } else if (u !== C || !B.length) flee(g, [u], last, 1); else flee(g, [u], line[2], 4); } } else flee(g, us, last, 4);
    }
  },
  pataliputra(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, V = file.VILLAGES, C = me.find((u) => u.type === 'chandragupta'), foes = men(g, 1), march = (us, to, slack = 5) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
    if (T.won) return flee(g, [C], file.PALACE, 2); if (mode === 'gate') return march(me, file.POST, 3);
    const boss = C && (C.weak = C.hp < C.maxHp * (C.weak ? 0.85 : 0.6)); if (boss) flee(g, [C], file.CAMP, 4);
    const field = me.filter((u) => !u.postAt && u !== C), next = V.findIndex((v, k) => !T.v[k].mine), gone = field.length ? mid(field) : C; // on the way, everybody waits for the slow ones
    if (T.out) { if (C && !boss) flee(g, [C], gone, 5); const B = foes.filter((u) => u.host), p = B.length ? mid(B) : V[3].at; if (far(p, gone) < 24) march(field, p, 3); else march(field, V[3].at, 7); return; }
    if (mode !== 'bare') V.forEach((v, k) => { if (!T.v[k].mine) { for (const u of me) if (u.postAt === k + 1) u.postAt = 0; return; } const at = me.filter((u) => u.postAt === k + 1 || (!u.postAt && far(u, v.at) < 9 && u.type === 'spearman')), want = 10; at.slice(0, want).forEach((u) => { u.postAt = k + 1; }); if (at.length < want) field.filter((u) => !u.postAt && u !== C && u.def.cls === 'inf').sort((a, b) => far(a, v.at) - far(b, v.at)).filter((u) => far(u, v.at) < 15).slice(0, want - at.length).forEach((u) => { u.postAt = k + 1; }); march(me.filter((u) => u.postAt === k + 1), v.at, 6); });
    const go = field.filter((u) => !u.postAt), raid = foes.filter((u) => u.raid); if (!go.length) return; const near = raid.length && mode !== 'bare' ? raid.map((u) => u).sort((a, b) => far(a, gone) - far(b, gone))[0] : null, helped = near && far(near, gone) < (next >= 0 && T.v[next].grip > 1 ? 12 : 26) ? near : null;
    if (C && !boss) flee(g, [C], gone, 4); const to = helped || (next < 0 ? V[3].at : V[next].at), slow = go.filter((u) => far(u, gone) > 12).length > go.length * 0.3; march(go, slow && !helped ? gone : to, 4);
  },
  seleucus(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, C = me.find((u) => u.type === 'chandraguptaking'), X = file.CROSS, go = (us, to, slack = 4) => flee(g, us, to, slack), half = (a, b) => ({ x: (X[a].near.x + X[b].near.x) / 2, y: (X[a].near.y + X[b].near.y) / 2 });
    if (mode === 'over') return go(me, file.THEIRS, 6); if (mode === 'one') return go(me, X[0].near, 5);
    if (T.talk) { go(me.filter((u) => u !== C), file.HOME, 5); if (C) go([C], file.TENT, 3); return; }
    const cols = T.cols.filter((q) => q.phase !== 'gone' && q.phase !== 'back'), el = me.filter((u) => u.type === 'elephant').sort((a, b) => a.id - b.id), foot = me.filter((u) => u !== C && u.type !== 'elephant');
    // chase: everybody runs to the place that is named, and back. show: a column without baggage will turn, so wait between two crossings; between the tries three elephants stand at each crossing
    const spots = cols.length ? cols.map((q) => (mode !== 'chase' && q.phase === 'march' && q.turn !== null ? half(q.to === 1 ? 0 : q.to, 1) : X[q.to].near)) : mode === 'chase' ? [X[1].near] : T.step < 0 ? [X[0].near, X[1].near] : [X[0].near, X[1].near, X[2].near];
    const deal = (us) => { const left = [...us], out = spots.map(() => []); for (let n = 0; left.length; n++) { const k = n % spots.length; left.sort((a, b) => far(a, spots[k]) - far(b, spots[k])); out[k].push(left.shift()); } return out; };
    if (mode === 'show') { // no elephant marches without need: who is tired stays, and to each place go the freshest and nearest until there are enough
      const need = file.need(g, T.step) + 4, free = new Set(el); if (C) go([C], cols.length === 1 ? spots[0] : X[1].near, 3);
      if (cols.length) { const sum = spots.map((p, k) => (C && far(C, p) < 9 && (cols.length === 1 || p === X[1].near) ? 6 : 0) + (foot.length / spots.length) * 0.5); const worth = (u, p) => (u.weary ? 2 : 4) - far(u, p) / 22 - (u.weary && far(u, p) > 9 ? 1.5 : 0), got = spots.map(() => []);
        for (;;) { const k = sum.map((v, i) => i).sort((a, b) => sum[a] + got[a].length * 0.1 - sum[b] - got[b].length * 0.1)[0]; if (!free.size || (sum[k] >= need && got[k].length >= 3)) break; const u = [...free].sort((a, b) => worth(b, spots[k]) - worth(a, spots[k]))[0]; free.delete(u); got[k].push(u); sum[k] += u.weary || far(u, spots[k]) > 28 ? 2 : 4; }
        got.forEach((us, k) => { if (us.length) go(us, spots[k], 5); }); deal(foot).forEach((us, k) => { if (us.length) go(us, spots[k], 5); });
      } else { const at = [0, 1, 2].map((k) => el.filter((u) => far(u, X[k].near) < 9 || (u.order && u.order.x !== undefined && Math.hypot(u.order.x - X[k].near.x, u.order.y - X[k].near.y) < 6))), poor = [0, 1, 2].sort((a, b) => at[a].length - at[b].length)[0], rich = at.slice().sort((a, b) => b.length - a.length)[0], idle = el.filter((u) => !u.order && !at.some((q) => q.includes(u))), u = idle[0] || (at[poor].length < 3 && rich.length > 3 && rich.filter((q) => (q.wind ?? 100) > 80)[0]); if (u) go([u], X[poor].near, 5); deal(foot).forEach((us, k) => { if (us.length) go(us, spots[k], 5); }); }
      return;
    }
    const parts = [mode === 'foot' ? [] : deal(el), deal(foot)]; spots.forEach((p, k) => { for (const us of parts) if (us[k]) go(us[k], p, 5); });
    if (C && mode !== 'foot') go([C], spots.length === 3 ? X[1].near : spots[0], 3);
  },
};
PLAY.hotdish = withVillage(PLAY.hotdish, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 14, crew: 1 }); // opens with a village
PLAY.seleucus = withVillage(PLAY.seleucus, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
PLAY.pataliputra = withVillage(PLAY.pataliputra, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
