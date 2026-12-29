// The practice player's part in a battle that opens with a village (js/missions/village.js): it sets the villagers to work, builds, trains, and says when the army is ready.
// A practice player of a battle is wrapped:   PLAY.khatoli = withVillage(PLAY.khatoli, { build: ['barracks', 'range'], train: { spearman: 2, archer: 1 }, ready: 40 })
// Then its old plan gets only the soldiers, and only once the battle has begun. The mode `idle` gives no order at all, here as everywhere.
//   build: what is built, in this order (houses by themselves when room is short). train: kinds and their shares. villagers: how many are wanted (default 10).
//   folk: false: nobody gathers or builds, only the yards train (a fort with stores and masons, as at Chittor).
//   ready: with so many soldiers the army is called ready before the time of grace is over (default: it waits for the time). hold: where the new soldiers wait, { x, y } in tiles.
import { BUILDINGS, UNITS } from '../../js/data.js';
import { offers, costNow } from '../../js/improve.js';
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
export const waiting = (g) => !!(g.task && g.task.village && g.task.village.t0 === null);
export const army = (me) => me.filter((u) => u.type !== 'villager' && !(u.def.unarmed && u.fled));

export function econ(g, plan = {}) {
  const p = g.players[0], all = g.ents.filter((e) => e.owner === 0 && !e.dead), vills = plan.folk === false ? [] : all.filter((e) => e.kind === 'unit' && e.type === 'villager'), blds = all.filter((e) => e.kind === 'building' && !e.fled);
  const halls = blds.filter((b) => b.built && (b.type === 'town' || b.type === 'camp')), hall = halls.find((b) => g.trains(b).includes('villager')) || halls[0]; /* the tents of the army are camps, too */ if (!hall) return;
  const count = (t) => blds.filter((b) => b.type === t).length, pay = (c) => g.canAfford(0, c);
  // the people of the country: somebody walks over to them
  const folk = all.filter((u) => u.type === 'countryfolk'); if (folk.length && vills.length && !vills.some((v) => v.fetch)) { const f = folk[0], v = vills.reduce((b, q) => (far(q, f) < far(b, f) ? q : b)); v.fetch = 1; g.cmdMove([v], f.x + 1, f.y + 1, false); }
  for (const v of vills) if (v.fetch && !v.order) v.fetch = 0;
  // unfinished work first
  for (const b of blds) if (!b.built && !vills.some((v) => v.order && v.order.t === 'build' && v.order.id === b.id)) { const v = vills.filter((q) => !q.fetch && (!q.order || q.order.t !== 'build')).sort((a, c) => far(a, b) - far(c, b))[0]; if (v) g.cmdBuild([v], b); }
  const site = (type) => { const s = BUILDINGS[type].size; const near = (x, y) => { const v = vills[0]; if (!v) return false; g.map.findPath(v.x, v.y, { x: x + s / 2, y: y + s + 0.5 }, 0); return g.map.reached; }; /* no room near the hall (Pratapgad): before the gate, where people can walk to */ for (let r = 4; r < 42; r++) for (let k = 0; k < 28; k++) { const a = k * 2.4 + r, tx = Math.round(hall.x + Math.cos(a) * r - s / 2), ty = Math.round(hall.y + Math.sin(a) * r - s / 2); if (g.map.areaFree(tx - 1, ty - 1, s + 2) && g.canPlace(0, type, tx, ty) && (r < 24 || near(tx, ty))) return [tx, ty]; } return null; };
  const raise = (type) => { const cost = BUILDINGS[type].cost; if (!pay(cost) || blds.some((b) => !b.built && b.type === type)) return false; const at = site(type), v = at && vills.filter((q) => !q.fetch && (!q.order || q.order.t !== 'build')).sort((a, c) => Math.hypot(a.x - at[0], a.y - at[1]) - Math.hypot(c.x - at[0], c.y - at[1]))[0]; if (!v) return false; const b = g.placeBuilding(0, type, at[0], at[1], [v]); return typeof b !== 'string'; };
  const want = plan.villagers ?? 10, most = g.popMostOf(0);
  if (p.popCap - p.pop < 4 && p.popCap < most && !blds.some((b) => !b.built && b.type === 'house')) raise('house');
  const next = (plan.build || ['barracks']).find((t, k, list) => count(t) < list.slice(0, k + 1).filter((q) => q === t).length); if (next) raise(next);
  if (plan.folk !== false && vills.length + hall.queue.length < want && hall.queue.length < 2 && p.pop < p.popCap) g.cmdTrain(hall, 'villager');
  // soldiers: the kind that is furthest behind its share. Not before the yards stand, or the wood for them is eaten up.
  const train = plan.train || { spearman: 1 }, have = {}; for (const u of all) if (u.kind === 'unit') have[u.type] = (have[u.type] || 0) + 1; for (const b of blds) for (const q of b.queue) have[q.type] = (have[q.type] || 0) + 1;
  if (!next || g.time > 150) for (const b of blds) { if (!b.built || b === hall || b.queue.length > 1 || p.pop + blds.reduce((s, q) => s + q.queue.length, 0) >= p.popCap) continue; const t = g.trains(b).filter((k) => train[k] && pay(UNITS[k].cost)).sort((x, y) => (have[x] || 0) / train[x] - (have[y] || 0) / train[y])[0]; if (t && !g.cmdTrain(b, t)) have[t] = (have[t] || 0) + 1; }
  // improvements for what lies in store: the weapons of those who are there first, and only when the army stands. IMPROVE=0: without, to compare
  if (globalThis.process?.env?.IMPROVE !== '0' && waiting(g) && !next && p.pop >= most * 0.8) for (const b of blds) { if (!b.built || b.queue.length) continue; const k = offers(g, b).filter((q) => ['wootz', 'strings', 'coat', 'stirrups', 'armour'].includes(q) && pay(costNow(g, q)))[0]; if (k) { g.cmdTrain(b, k); break; } }
  // those without work
  const tally = { food: 0, wood: 0, stone: 0, iron: 0 }; for (const v of vills) { const o = v.order && (v.order.t === 'gather' ? v.order : v.order.then); if (o && o.res) tally[o.res]++; }
  const share = plan.share || { food: 0.55, wood: 0.27, iron: 0.18, stone: 0 };
  if (g.time - (hall.turned || 0) > 20) { hall.turned = g.time; const rich = Object.keys(share).filter((r) => p.res[r] > 250), poor = Object.keys(share).some((r) => share[r] && p.res[r] < 80); let moved = 0; if (rich.length && poor) for (const v of vills) if (moved < 3 && v.order && v.order.t === 'gather' && rich.includes(v.order.res)) { v.order = null; v.path = null; moved++; } } // nobody cuts wood for a full store while the food is gone
  for (const v of vills) {
    if (v.order || v.fetch) continue;
    const need = (r) => share[r] / (1 + p.res[r] / 150), pick = Object.keys(share).filter((r) => share[r]).sort((a, b) => tally[a] / need(a) - tally[b] / need(b))[0]; // what is short gets the hands
    let node = g.findNode(hall.x, hall.y, pick, 30, v);
    if (!node && pick === 'food' && !blds.some((b) => b.type === 'farm' && !b.built)) { raise('farm'); continue; }
    node ||= g.findNode(hall.x, hall.y, 'wood', 40, v) || g.findNode(hall.x, hall.y, 'food', 40, v); if (node) { g.cmdGather([v], node); tally[node.res]++; }
  }
}

// The war after the battle (js/missions/goon.js), played as an ordinary player would: villagers at work, soldiers gather beside the hall, and when there are enough of them all go to the nearest camp
// that still stands, strike its main house, and come home when only a few are left. A leader stays at home.
export function withWar(g) {
  const S = g.task.village.free, W = S.robot ||= { go: 0 }, all = g.ents.filter((e) => e.owner === 0 && !e.dead), has = new Set(all.filter((e) => e.kind === 'building' && !e.fled).map((e) => e.type)), raises = g.mission.raises || {};
  const hall = all.find((e) => e.type === 'town' && !e.fled) || all.find((e) => e.kind === 'building' && !e.fled) || all.find((e) => e.type === 'villager'); if (!hall) return;
  if (!all.some((e) => e.type === 'town' && !e.fled)) { const v = all.filter((e) => e.type === 'villager'); if (v.length && g.canAfford(0, g.costFor(0, 'town'))) for (let r = 0, ok = false; r < 14 && !ok; r++) for (let k = 0; k < 12 && !ok; k++) { const x = Math.round(v[0].x + Math.cos(k * 0.52) * r) - 2, y = Math.round(v[0].y + Math.sin(k * 0.52) * r) - 2; if (g.canPlace(0, 'town', x, y)) ok = !g.placeBuilding(0, 'town', x, y, v) || true; } }
  const yards = ['barracks', 'range', 'stable', 'elephantpen'].filter((t) => has.has(t) || !g.mission.raises || (raises[t] && raises[t].length)), train = {}; for (const b of all) if (b.kind === 'building' && b.built && b !== hall) for (const t of g.trains(b)) if (t !== 'villager' && t !== 'scout') train[t] = BUILDINGS[b.type] === BUILDINGS.barracks ? 2 : 1;
  econ(g, { build: [...yards.slice(0, 2), ...yards.slice(0, 1), 'farm', 'farm', 'farm', 'farm', 'market', 'farm', 'farm', 'tower', 'farm', 'farm'], train, villagers: 24, share: { food: 0.5, wood: 0.25, iron: 0.2, stone: 0.05 } });
  { const p = g.players[0]; if (p.res.food < 250) { const r = ['wood', 'stone', 'iron'].filter((k) => p.res[k] >= 500).sort((a, b) => p.res[b] - p.res[a])[0]; if (r && g.cmdTrade(0, 'buy', 'food')) g.cmdTrade(0, 'sell', r); }
    else if (p.res.iron < 150) { const r = ['wood', 'food', 'stone'].filter((k) => p.res[k] >= 900).sort((a, b) => p.res[b] - p.res[a])[0]; if (r && g.cmdTrade(0, 'buy', 'iron')) g.cmdTrade(0, 'sell', r); } } // too little food, too much of something else: over the market
  const men = all.filter((e) => e.kind === 'unit' && !e.fled && e.type !== 'villager' && !e.def.unarmed && !e.def.hero && !e.housed && !e.def.boat && e.def.cls !== 'gun'), camps = S.camps.filter((C) => !C.fell && C.hall), C = camps[0], foe = g.ents.find((e) => e.owner === 1 && e.kind === 'unit' && !e.dead && !e.fled && far(e, hall) < 22);
  const guard = C ? g.ents.filter((e) => e.owner === 1 && e.kind === 'unit' && !e.dead && e.type !== 'villager' && far(e, C.at) < 20).length : 0, need = Math.min(44, g.popMostOf(0) * 0.46, guard * 2 + 12); const house = C && g.byId.get(C.hall);
  if (W.go && men.length < 8 && !(house && house.hp < house.maxHp * 0.15 && !guard)) { W.go = 0; const back = men.filter((u) => far(u, hall) > 15); if (back.length) g.cmdMove(back, hall.x, hall.y + 6, false); } // only a few are left: home, and again together. Nobody goes on feeding one man after the other to the towers of a camp (that made rounds of 80 minutes, with 5000 food in store)
  if (!W.go && men.length >= need && !foe && C) W.go = 1; // twice as many as the guard will do
  if (W.go && C) { // first the guard, all together, and only then the house: whoever strikes a house does not fight back
    const h = g.byId.get(C.hall); if (!h || h.dead) return; const near = men.filter((u) => far(u, C.at) < 22), foes = g.ents.filter((e) => e.owner === 1 && e.kind === 'unit' && !e.dead && !e.fled && e.type !== 'villager' && far(e, C.at) < 18), at = foes[0];
    if (at) { const free = near.filter((u) => !u.order || (u.order.t === 'attack' && u.order.id === h.id)); if (free.length) g.cmdMove(free, at.x, at.y, true); } else { const free = near.filter((u) => !u.order || u.order.id !== h.id); if (free.length) g.cmdAttack(free, h); }
    const way = men.filter((u) => !u.order && !near.includes(u)); if (way.length) g.cmdMove(way, C.at.x, C.at.y, true); return;
  }
  for (const u of men) if (!u.order) { if (foe) g.cmdMove([u], foe.x, foe.y, true); else if (far(u, hall) > 15) g.cmdMove([u], hall.x + (u.id % 8) - 4, hall.y + 6, true); }
}

export const withVillage = (play, plan = {}) => (g, mode, me) => {
  if (!g.task || !g.task.village) return play(g, mode, me);
  if (mode === 'idle') return;
  if (g.task.village.free) return withWar(g);
  econ(g, plan); let men = army(me); if (plan.crew) { const c = g.task.village.crew ??= g.nextId; men = me.filter((u) => u.type !== 'villager' && u.id < c); } // crew: the band the raid was written with goes, whoever is trained guards the village
  if (plan.hold) { // new soldiers go to the place of muster first, and belong to the army when they are there
    const at = typeof plan.hold === 'function' ? plan.hold(g) : plan.hold;
    for (const b of g.ents) if (b.kind === 'building' && b.owner === 0 && !b.dead && !b.fled && b.type !== 'town' && b.def.trains && (!b.rally || far(b.rally, at) > 1)) g.cmdRally(b, at.x, at.y);
    for (const u of men) if (!u.in) { if (g.time < 3 || u.def.hero || far(u, at) < 7 || (g.time - (u.born ??= g.time) > 6 && !u.order)) u.in = 1; }
    men = men.filter((u) => u.in);
  }
  if (waiting(g)) { if (plan.ready && men.filter((u) => !u.def.hero).length >= plan.ready) g.mission.act(g, 'village'); return; }
  const real = g.time; g.time = real - g.task.village.t0; g.inBattle = true; /* so a button pressed by the plan does not shift the clock a second time (js/missions/village.js, under) */ try { return play(g, mode, men); } finally { g.time = real; g.inBattle = false; } // the plans count the seconds as the battle does
};

// A slow hand: the same plan, but one order every 4 to 5 seconds, whatever is going on. An order is what a player gives with one click: the men he has chosen go to one place, or one
// man is trained, or one building is set. What the plan would like to do meanwhile waits in his head, the newest wish for every man, and is forgotten after 20 seconds.
// Wishes for the village and for the army take turns, so villagers without work stand about until their turn comes. The state is given back and handed in again.
const WAY = ['cmdMove', 'cmdAttack', 'cmdGather', 'cmdBuild', 'cmdTrain', 'placeBuilding', 'cmdRally', 'cmdStop', 'cmdStance', 'cmdEnter', 'cmdOut'];
export function slowly(g, play, hand) {
  hand ||= { next: 6, turn: 0, list: [], given: 0 }; const wish = [], ids = (l) => l.map((u) => u.id);
  for (const f of WAY) g[f] = (...a) => { // hears the order, and does not do it
    if (f === 'cmdTrain') { if (a[0].queue.length < 5) wish.push({ f, key: `t${a[0].id}`, b: a[0].id, a: [a[1]] }); return ''; }
    if (f === 'placeBuilding') { wish.push({ f, key: `p${a[1]}`, a: a.slice(0, 4), us: ids(a[4] || []) }); return ''; }
    if (f === 'cmdRally' || f === 'cmdOut') { wish.push({ f, key: `r${a[0].id}`, b: a[0].id, a: a.slice(1) }); return undefined; }
    const [us, ...more] = a, to = f === 'cmdMove' ? null : more[0] && more[0].id ? more[0] : null, spot = f === 'cmdMove' ? { x: more[0], y: more[1] } : to || { x: 0, y: 0 };
    const vill = us.length && us.every((u) => u.type === 'villager'), fight = !vill && ((f === 'cmdAttack' && to.kind !== 'building') || (f === 'cmdMove' && more[2]));
    const near = wish.find((w) => w.vill === vill && w.us && w.spot && (fight ? w.fight && far(w.spot, spot) < 10 : w.f === f && !w.fight && far(w.spot, spot) < (f === 'cmdMove' ? 5 : 3)));
    if (near) near.us.push(...ids(us)); else wish.push(fight ? { f: 'cmdMove', us: ids(us), a: [spot.x, spot.y, true], spot, vill, fight } : { f, us: ids(us), a: more, to: to && to.id, spot, vill }); // many men against many enemies: they are sent there together
    return undefined;
  };
  try { play(); } finally { for (const f of WAY) delete g[f]; }
  for (const w of wish) { w.t = g.time; if (w.key) hand.list = hand.list.filter((q) => q.key !== w.key); else { const s = new Set(w.us); for (const q of hand.list) if (q.us && !q.key) q.us = q.us.filter((i) => !s.has(i)); } hand.list.push(w); }
  hand.list = hand.list.filter((w) => g.time - w.t < 20 && (w.key || w.us.length));
  if (g.time < hand.next || !hand.list.length) return hand;
  const home = (w) => w.vill || w.f === 'cmdTrain' || w.f === 'placeBuilding' || w.f === 'cmdRally', kind = hand.list.filter((w) => home(w) === !(hand.turn % 2)), all = kind.length ? kind : hand.list;
  const lead = hand.list.find((w) => w.us && w.us.length === 1 && w.f === 'cmdMove' && !w.vill && (g.byId.get(w.us[0]) || { def: {} }).def.hero && g.byId.get(w.us[0]).hp < g.byId.get(w.us[0]).maxHp * 0.6); // the leader is hurt: anybody looks to him first
  const w = lead || all.sort((a, b) => (hand.turn % 4 < 2 ? 0 : (b.us || []).length - (a.us || []).length) || a.t - b.t)[0]; hand.list.splice(hand.list.indexOf(w), 1); hand.turn++;
  const us = (w.us || []).map((i) => g.byId.get(i)).filter((u) => u && !u.dead), b = w.b && g.byId.get(w.b), to = w.to && g.byId.get(w.to);
  if (w.f === 'cmdTrain') { if (b && !b.dead) g.cmdTrain(b, w.a[0]); } else if (w.f === 'placeBuilding') g.placeBuilding(...w.a, us); else if (b) { if (!b.dead) g[w.f](b, ...w.a); } else if (us.length && (!w.to || (to && !to.dead))) g[w.f](us, ...(w.to ? [to, ...w.a.slice(1)] : w.a));
  hand.given++; hand.next = g.time + 4 + ((hand.given * 7) % 11) / 10; return hand;
}
