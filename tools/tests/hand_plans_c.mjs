// Plans as simple as a newcomer's, for slow_hand.cjs (share C): whole troops, few orders, only what the messages of the battle say.
import * as file from '../../js/missions/bajirao.js';
const withVillage = await import('./village_play.mjs').then((m) => m.withVillage, () => (play) => play); // battles that open with a village have it, older trees do not
import * as dish from '../../js/missions/chandragupta.js';
import { PLAY as B4 } from './bajirao_play.mjs';
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), foesOf = (g) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 1), mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const go = (g, us, to, fight = false, slack = 5) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t === 'attack' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5)); if (us.length && w.length > us.length * 0.3) g.cmdMove(us, to.x, to.y, fight); };
import * as sanga from '../../js/missions/sanga.js';
import * as pondaFile from '../../js/missions/shivaji_ponda.js';
import { PLAY as BS } from './shivaji_play.mjs';
const O = file.CAMP.x - 58.5, at = (x, y) => ({ x: x + O, y: y + O }), mind = new WeakMap(), of = (g) => { if (!mind.has(g)) mind.set(g, { leg: 0, troop: {} }); return mind.get(g); };
// kalinga, told: does at once what the message says: when enough soldiers stand ready, ten stay beside Samrat Ashoka and all the others march; the village goes on, and who is trained later follows in tens
const { AI } = await import('../../js/ai.js'), { O: OFF } = await import('../../js/missions/kit.js');
const told = (g) => { const M = of(g), Q = OFF - 29, meet = { x: Q + 93, y: Q + 74 }, door = { x: Q + 93, y: Q + 57 }, T = g.task;
  if (!M.ai) { const diff = g.difficulty; g.difficulty = 'standard'; const a = M.ai = new AI(g, 0); a.cfg = { ...a.cfg, firstAttack: 1e9, raid: 0, villagers: 16 }; a.command = () => {}; a.train = (b, army, keep, p) => { a.wave = 99; AI.prototype.train.call(a, b, army, keep, p); }; g.difficulty = diff; M.stay = new Set(); M.out = new Set(); }
  for (let i = 0; i < 30; i++) M.ai.update(1 / 30); if (Math.round(g.time) % 5) return;
  const army = g.ents.filter((e) => e.owner === 0 && !e.dead && e.kind === 'unit' && e.type !== 'villager' && e.type !== 'ashoka'), ready = g.time > 60 && army.filter((u) => !M.out.has(u.id)).length; if (!M.go && ready < 30) return;
  if (!M.go) { M.go = 1; army.slice(0, 10).forEach((u) => M.stay.add(u.id)); army.slice(10).forEach((u) => M.out.add(u.id)); } const home = army.filter((u) => !M.out.has(u.id)); if (home.length >= 20) home.slice(10).forEach((u) => M.out.add(u.id));
  const us = army.filter((u) => M.out.has(u.id)); if (!us.length) return; const inside = us.filter((u) => u.x > Q + 72 && u.x < Q + 101 && u.y > Q + 32 && u.y < Q + 61);
  if (T.stand === undefined && !inside.length) { if (!M.there && far(mid(us), meet) > 7) { go(g, us, meet, true, 7); return; } M.there = 1; go(g, us, door, true, 4); return; }
  const S = g.mission.rings(g)[0]; if (T.stand !== undefined && S) { go(g, us, S, true, 5); return; } const hall = g.ents.find((e) => e.owner === 1 && e.type === 'town' && !e.dead), idle = us.filter((u) => !u.order); if (idle.length && hall && T.stand !== undefined) g.cmdAttack(idle, hall); else go(g, us, door, true, 4); };
export const PLAY = {
  kalinga: (g, mode) => mode !== 'idle' && told(g),
  // dholpur: the whole army is sent at the first camp itself, not towards it in steps; the camp broken, at the next; the Maharana follows behind the men
  dholpur(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, S = me.find((u) => u.type === 'sanga'), army = me.filter((u) => u !== S), foes = foesOf(g).filter((u) => !u.watch); if (!army.length) return; const m = mid(army);
    const R = foes.filter((u) => u.rear), here = foes.filter((u) => far(u, m) < 14), k = T.camps.findIndex((c) => c.s === 'fight') >= 0 ? T.camps.findIndex((c) => c.s === 'fight') : T.camps.findIndex((c) => c.s !== 'gone');
    const to = T.rear ? (R.length ? mid(R) : sanga.REAR) : here.length > 3 ? mid(here) : sanga.CAMPS[k] || sanga.REAR; go(g, army, to, true, 6); if (S) go(g, [S], { x: m.x - (to.x - m.x) / (far(to, m) || 1) * 9, y: m.y - (to.y - m.y) / (far(to, m) || 1) * 9 }, false, 5);
  },
  // ponda: as "Next time" says after a defeat: the soldiers stay out of reach of the walls until four ladders are ready, then all go to the ditch, and only then the ladders go forward
  ponda(g, mode, me) {
    if (mode === 'idle') return; BS.ponda(g, 'both', me.filter((u) => u.type === 'axeman' || u.type === 'miner')); /* village, axemen and miners as there */ if (g.task.village.t0 === null) return; const T = g.task, L = pondaFile.ponda.places, at = L.SITES[0].foot, F = me.filter((u) => u.type !== 'axeman' && u.type !== 'miner' && u.def.cls !== 'cav'), up = T.S[0].up, S = F.find((u) => u.type === 'shivajiraja'), men = F.filter((u) => u !== S);
    if (T.ladders >= 4 || up) { go(g, men.filter((u) => !L.inYard(u)), at, false, 5); if (T.ladders && (up || men.filter((u) => far(u, at) < 7).length > men.length * 0.6)) pondaFile.ponda.act(g, 'climb'); if (S) go(g, [S], { x: at.x + 13, y: at.y + 1 }, false, 4); return; }
    const foes = foesOf(g).filter((u) => u.sally); if (foes.length) go(g, [...men, ...me.filter((u) => u.def.cls === 'cav')], mid(foes), true, 5); else go(g, F, { x: at.x + 13, y: at.y + 1 }, false, 5);
  },
  // palkhed: Peshwa Bajirao rides from place to place and goes on while the Nizam is still well away; the riders wait far off; then one troop at each water place
  palkhed(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, P = me.find((u) => u.type === 'bajirao'), army = me.filter((u) => u !== P), M = of(g); if (!P) return;
    if (T.phase === 'ride') {
      const way = [[100, 63], [92, 65], [84, 67], [76, 70], [68, 72], [60, 73], [50, 74], [40, 74]].map(([x, y]) => at(x, y)); while (M.leg < way.length - 1 && far(way[M.leg], T.L) < 17) M.leg++;
      go(g, [P], way[M.leg], false, 2); go(g, army, at(46, 59), false, 7); return;
    }
    const post = [[41, 44], [40, 86], [81, 67], [65, 41]].map(([x, y]) => at(x, y)), foes = foesOf(g).filter((u) => u.party >= 0);
    for (const u of army) M.troop[u.id] ??= post.map((p, k) => [far(p, u) + army.filter((o) => M.troop[o.id] === k).length * 6, k]).sort((a, b) => a[0] - b[0])[0][1];
    post.forEach((p, k) => { const us = army.filter((u) => M.troop[u.id] === k), c = foes.filter((u) => u.party === k && far(u, file.CAMP) > 12); go(g, us, c.length ? file.WATER[k].at : p, c.length > 0, 5); });
    go(g, [P], at(27, 65), false, 4); // as the message says: not at the water, but behind his men, between two of the rings
  },
  // bhopal: as the practice player until he marches out; then the whole army keeps on the road before him, between the two rings
  bhopal(g, mode, me) {
    if (mode === 'idle') return; const T = g.task; if (T.phase !== 'march') return B4.bhopal(g, 'starve', me);
    const P = me.find((u) => u.type === 'bajirao'), army = me.filter((u) => u !== P), C = T.C, m = mid(army), d = far(m, C), E = at(21, 5), w = far(E, C) || 1, to = { x: C.x + (E.x - C.x) / w * 17, y: C.y + (E.y - C.y) / w * 17 }; if (P) go(g, [P], { x: C.x + 22, y: C.y - 14 }, false, 6);
    if (d < 14 || d > 21) go(g, army, to, false, 4);
  },
  // hotdish: three whole troops, each on its own road: spearmen west, swordsmen and riders in the middle, bowmen east; from wood to wood while both troops of chariots drink
  hotdish(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, M = of(g), troop = (u) => (u.type === 'spearman' ? 0 : u.def.cls === 'archer' ? 2 : 1); M.at ||= [0, 0, 0];
    const drink = T.out && T.troop.every((q) => q.dry) && Math.min(...T.troop.map((q) => q.till)) - g.time > 26; if (drink && !M.gone) { M.gone = 1; for (let k = 0; k < 3; k++) M.at[k] = Math.min(3, M.at[k] + 1); } if (!drink) M.gone = 0;
    const foes = foesOf(g).filter((u) => !u.swift && !u.track);
    if (mode === 'leader') { // as three, but Chandragupta Maurya goes with the bowmen and is never forgotten, and one rider fetches his teacher
      const C = me.find((u) => u.type === 'chandragupta'), K = g.ents.find((u) => u.type === 'chanakya' && !u.dead), line = [...dish.ROADS[2].woods, dish.ROADS[2].end]; let r = null; me = me.filter((u) => u !== C);
      if (K && T.lag >= 2 && !K.with) { r = me.filter((u) => u.def.cls === 'cav').sort((a, b) => far(a, K) - far(b, K))[0]; if (r) go(g, [r], K, false, 1); } if (r) me = me.filter((u) => u !== r); if (K && K.with && (!C || K.with !== C.id)) { const q = me.find((u) => u.id === K.with); if (q) { go(g, [q], line[M.at[2]], false, 2); me = me.filter((u) => u !== q); } }
      if (C) go(g, [C], line[M.at[2]], false, 2);
    }
    for (let k = 0; k < 3; k++) { const us = me.filter((u) => troop(u) === k), line = [...dish.ROADS[k].woods, dish.ROADS[k].end]; if (!us.length) continue; if (M.at[k] < 3 && g.time > 90 && foes.filter((u) => far(u, line[M.at[k]]) < 7).length > 3 && !(g.time < (M.fled ||= [])[k] + 20)) { M.at[k]++; M.fled[k] = g.time; } go(g, us, line[M.at[k]], false, M.at[k] === 3 ? 2 : 4.5); }
  },
  // seleucus: a troop is whoever stands together at a crossing. At first one after another goes to the emptiest crossing; when one or two crossings are named (by the ferrymen or by the goals), the
  // elephants of the crossing that is not named go to the weaker of them. The Samrat stays in the camp, and goes to the tent alone
  seleucus(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, M = of(g), C = me.find((u) => u.type === 'chandraguptaking'), army = me.filter((u) => u !== C), X = dish.CROSS;
    if (T.tent) { if (C) go(g, [C], dish.TENT, false, 2); go(g, army, dish.HOME, false, 9); return; } // only six may stand at the tent
    // the Samrat stays in the camp
    const spot = (u) => { const to = u.order && u.order.t === 'move' ? u.order : u; return X.findIndex((c) => far(to, c.near) < 9); }, el = (u) => u.type === 'elephant', at = X.map((c, k) => army.filter((u) => spot(u) === k)), worth = (k) => at[k].reduce((n, u) => n + (el(u) ? (u.weary ? 2 : 4) : 0.5), 0);
    const cols = T.cols.filter((q) => q.phase !== 'gone' && q.phase !== 'back'), named = cols.length ? cols.map((q) => q.to) : T.tell || [], loose = army.filter((u) => spot(u) < 0 && !(u.order && u.order.t === 'attack'));
    if (loose.length) { // those who stand together: elephants for themselves, men for themselves
      const lead = loose.find(el) || loose[0], us = loose.filter((u) => el(u) === el(lead) && far(u, lead) < 12), part = el(lead) ? us.slice(0, 3) : us.slice(0, Math.max(8, Math.ceil(us.length / 3))), k = [0, 1, 2].sort((a, b) => worth(a) - worth(b))[0]; go(g, part, X[k].near, false, 5); return;
    }
    if (named.length && named.length < 3 && g.time > (M.next || 0)) {
      const els = (k) => at[k].filter(el).length, weak = [...named].sort((a, b) => Math.min(2, els(a)) - Math.min(2, els(b)) || worth(a) - worth(b))[0], rest = [0, 1, 2].filter((k) => !named.includes(k) && at[k].some(el)).sort((a, b) => far(X[a].near, X[weak].near) - far(X[b].near, X[weak].near))[0];
      if (rest !== undefined && (els(weak) < 2 || worth(weak) < dish.need(g, Math.max(0, cols.length ? T.step : T.step + 1)) + 4)) { M.next = g.time + 12; go(g, at[rest].filter(el), X[weak].near, false, 5); }
    }
    if (named.length < 3 && T.step !== 5 || g.time < (M.next || 0) - 11) { const el3 = (k) => at[k].filter(el), few = named.find((k) => el3(k).length < 2), many = [0, 1, 2].sort((a, b) => el3(b).length - el3(a).length)[0]; if (few !== undefined && el3(many).length > 4 && g.time > (M.split || 0)) { M.split = g.time + 14; go(g, el3(many).slice(0, 3), X[few].near, false, 5); } } // five or six stand together and none where he comes: three of them go
    if (T.step === 5 && !T.cols.length || named.length === 3) { const full = [0, 1, 2].sort((a, b) => at[b].filter(el).length - at[a].filter(el).length), few = full[2]; if (at[few].filter(el).length < 2 && at[full[0]].filter(el).length > 3 && g.time > (M.last || 0)) { M.last = g.time + 9; go(g, at[full[0]].filter(el).slice(0, 3), X[few].near, false, 5); } } // the last try goes for all three
  },
};
PLAY.seleucus = withVillage(PLAY.seleucus, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 });
PLAY.dholpur = withVillage(PLAY.dholpur, { build: ['barracks', 'range', 'stable'], train: { spearman: 3, swordsman: 2, archer: 2, mewarhorse: 2, rajput: 1 }, villagers: 12 }); // opens with a village
PLAY.palkhed = withVillage(PLAY.palkhed, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
PLAY.bhopal = withVillage(PLAY.bhopal, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
