// THE FIGHT GOES ON. Two rules of the owner (27 December 2026).
// "We only lose if our house is destroyed and our king is wounded": a leader who is badly wounded is carried home, gets well in the Royal Hall and comes out again. Only when the hall falls while the leader
//   lies there, or when hall, people and leader are all gone, the battle is lost.
//   That somebody has reached a place, that a clock has run out, that few men are left: all this is a setback, never the end.
// "At least 50 to 60 minutes": a battle that is won does not end the round either. The enemy falls back and holds three camps in the wide country: the main one (js/missions/foecamp.js) and two
//   more. From there he comes against the village, each time with more men. Whoever is quick meets the next army of his after a few minutes of quiet. The round is won when every main house has fallen.
// js/missions/village.js asks here when a battle says "defeat" or "victory": its own plan ends there, and war() goes on in its place. Battles without a village: only().
import { put, soldiers, say, hero, alive, clock, leave, rankOf } from './kit.js';
import { outpost, keepPost, back } from './foecamp.js';
import { weakens, held, lend, lineOf } from './worn_camp.js';
import { turns, turnLine } from './turns.js';
import { NEW_HALL } from '../data.js';

// The enemy measures himself against the player, so that a slow hand can come back and a strong one finds a real fight:
// rest: seconds of quiet before the first attack; gap: between two; men: in an attack at the least, part: and for each soldier of the player, more: for each attack before it, most: never more
// camp: the guard of the first camp for each soldier the player has when the war begins (the next ones are stronger, STRONG); least: at the least
// gift: so many times GIFT.
// tire: so many seconds after the beginning of the war the enemy begins to run short of men (worn); twenty minutes later he has a third left
// A battle may name other figures for one level: village: { hard: { war: { gap: 210 } } }
const PLAN = { easy: { rest: 280, gap: 250, men: 3, part: 0.1, more: 0.25, most: 14, camp: 0.15, least: 5 }, standard: { rest: 240, gap: 210, men: 5, part: 0.15, more: 0.4, most: 26, camp: 0.22, least: 7 }, hard: { rest: 210, gap: 185, men: 6, part: 0.19, more: 0.45, most: 28, camp: 0.28, least: 9 } };
// Battles that leave the player with little on Hard: few men or no gold beside the village. There the war after them is a step gentler.
const STEEP = new Set(['pataliputra', 'uncle', 'puri', 'kondavidu', 'lasthunt', 'pratapgad', 'chakan', 'vellore', 'purandar1665', 'salher', 'dindori', 'ahmedabad_akbar', 'gogunda', 'kanchi', 'bhopal']), GENTLER = { rest: 270, gap: 215, men: 5, part: 0.14, more: 0.32, most: 21, camp: 0.21, least: 7, gift: 1.7 };
const STRONG = [1, 1.35, 1.7], WALLS = [1.5, 2, 2.6]; // guard and strength of the main house: near camp, far camp, main camp
const LONG = 2880, ARMIES = 5, BREAK = 240; // when all camps have fallen before minute 48, the next army of his comes after four minutes of quiet and pitches two more; five armies at the most, each a third stronger than the first
const LATE = 2100; // whoever breaks the last camp between minute 35 and minute 48 has only a rearguard left to beat: one camp, no stronger than the second of the first three and after six minutes of quiet, and then the round is won. A whole new army at that hour made a round of 70 to 80 minutes
const GIVES = { easy: 2900, standard: 2900, hard: 3500 }; // so many seconds after the beginning of the war he gives up a camp with hardly a man left, if one was broken before: a round then ends after 62 to 69 minutes (4000 and 4600 before: 80 to 107, spent before one house with three men in it)
const FIELD = 99, GONE = 600; // the number of an army without a camp; after so many seconds whoever is left of it has gone home
const NAMES = ['the near camp', 'the far camp', 'the third camp'], GIFT = { food: 500, wood: 500, stone: 150, iron: 250 };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), plan = (g) => ({ ...(PLAN[g.difficulty] || PLAN.standard), ...(g.difficulty === 'hard' && g.mission && STEEP.has(g.mission.id) ? GENTLER : {}), ...((((g.mission || {}).village || {})[g.difficulty] || {}).war) }), big = (s) => s[0].toUpperCase() + s.slice(1);
const ping = (g, at) => g.events.push({ type: 'land', x: at.x, y: at.y });
const lords = (g) => (g.task.leaders || []).filter((l) => !l.soft && !l.away);
const here = (g, l) => { const u = g.byId.get(l.id); return u && !u.dead && !u.fled ? u : null; };
const home = (g) => g.active.find((e) => e.kind === 'building' && e.owner === 0 && e.type === 'town' && !e.dead && !e.fled);
const people = (g) => g.active.flatMap((e) => (e.owner === 0 && e.guests ? [e, ...e.guests] : [e])).filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && !e.def.hero && (e.type === 'villager' || !e.def.unarmed)); // also those who sit in a house
const fighters = (g) => soldiers(g, 1).filter((u) => !u.def.hero && !u.def.unarmed && !u.def.boat && !u.def.passive && !u.housed && !u.turn);
const names = (g) => lords(g).map((l) => l.name), join = (l) => (l.length > 1 ? `${l.slice(0, -1).join(', ')} or ${l.at(-1)}` : l[0]);
const stands = (g, C) => { const h = g.byId.get(C.hall); return !!h && !h.dead && !h.fled; }; // fled: it was given up, nobody can strike it any more

export const leaderless = (g) => lords(g).some((l) => l.out || (l.id && !here(g, l)));
// Where the army has only a tent and has not built a hall yet, the tent is its home.
export const refuge = (g) => home(g) || (g.task.village && !g.task.village.free?.had ? g.active.find((e) => e.kind === 'building' && e.owner === 0 && /^(camp|tent)/.test(e.type) && !e.dead && !e.fled) : null);
const roof = (g) => (home(g) || !refuge(g) ? 'the Royal Hall' : 'the camp');
export const fallen = (g) => leaderless(g) && !refuge(g); // the hall is gone, and the leader too
export const nobody = (g) => !home(g) && !people(g).length && !lords(g).some((l) => here(g, l));
const LIES = { easy: 60, standard: 75, hard: 100 }; // so many seconds a leader lies wounded in the hall
// Whoever leads and falls is carried home, and comes out again when the wounds are bound.
function carried(g) {
  const h = refuge(g);
  for (const l of lords(g)) {
    if (!l.out && (!l.id || here(g, l))) { l.down = 0; continue; }
    const lie = LIES[g.difficulty] || LIES.standard;
    if (!l.down) { l.down = g.time; say(g, `${l.name} is badly wounded and carried home. Nothing is lost while ${roof(g)} stands: hold it, and ${rankOf(l.name)} is back in ${clock(lie)}.`, true, h); continue; }
    if (!h || !h.built || g.time < l.down + lie) continue;
    const u = put(g, l.type, 0, h.x, h.y + (h.h || h.size || 4) / 2 + 1.5, 1)[0]; if (!u) continue;
    u.crown = 1; u.hp = Math.round(u.maxHp * 0.65); l.id = u.id; l.out = 0; l.down = 0; hero(g, l.type, l.name); say(g, `${l.name} has recovered, and stands before ${roof(g)} again.`, false, u);
  }
}
export const free = (g) => !!(g.task && g.task.village && g.task.village.free);

// The side of the small map on which a place lies, seen from the village.
const side = (p, h) => ['east', 'south-east', 'south', 'south-west', 'west', 'north-west', 'north', 'north-east'][(Math.round(Math.atan2(p.x - h.x + p.y - h.y, (p.x - h.x) - (p.y - h.y)) / (Math.PI / 4)) + 8) % 8];
const menOf = (n) => (n ? `${n} ${n > 1 ? 'men' : 'man'}` : 'nobody left');
const news = (why, title) => (why === 'yield' ? title + '. ' : ''); // only their king or their camp is news by itself
// title: how the battle would have told its end. won: it was a victory.
export function goOn(g, V, title, won, K = {}) {
  if (K.before) K.before(g); g.over = null; const why = g.task.end, F = g.task.foe, P = plan(g), h = home(g) || lords(g).map((l) => here(g, l)).find(Boolean) || people(g)[0]; delete g.task.end; delete g.task.yield;
  const S = V.free = { t: g.time, next: g.time + P.rest, why, won: won ? 1 : 0, title, wave: 0, camps: [], fell: 0, second: 0, army: 1 };
  if (F && F.hall) { F.more = 0; F.alarm = 0; F.found = 1; if (stands(g, { hall: F.hall })) S.camps.push({ base: 1, hall: F.hall, at: F.at, name: 'the main camp' });
    else if (!F.own) for (const b of [...g.active]) if (b.kind === 'building' && b.owner === 1 && !b.dead && b.fled && !b.def.sacred && Math.hypot(b.x - F.at.x, b.y - F.at.y) < 20) g.kill(b); } // the battle has given this camp up (Kalinga): its tents are struck, so that nobody goes for a house that nobody can hit
  for (const b of g.active) if (b.behind) delete b.behind; // Kalinga: its hall could not be struck while the city fought in its streets; now it can, else an army stands before it for ever
  const kinds = [...new Set([...(F ? F.men : []), ...fighters(g).filter((u) => ['inf', 'archer'].includes(u.def.cls) && !u.machine).map((u) => u.type)])].slice(0, 4), men = kinds.length ? kinds : ['spearman', 'archer'];
  S.men = men; S.riders = F && F.riders && F.riders.length ? F.riders : [...new Set(fighters(g).filter((u) => ['cav', 'elephant'].includes(u.def.cls)).map((u) => u.type))].slice(0, 3);
  const more = []; for (let k = 0; h && k < 3 - S.camps.length; k++) { const C = outpost(g, { ...K, afield: true }, 2 + k, h, [...S.camps, ...more].map((c) => c.at), men, size(g, STRONG[k]), WALLS[k]); if (C) more.push(C); }
  const main = S.camps[0]; if (main) { const b = g.byId.get(main.hall), n = Math.max(0, size(g, STRONG[2]) - g.active.filter((e) => e.base === 1 && e.kind === 'unit' && !e.dead && e.type !== 'villager').length); b.maxHp = Math.round(b.maxHp * WALLS[2]); b.hp = Math.round(b.hp * WALLS[2]); for (const u of put(g, men[0], 1, F.at.x, F.at.y, n, 6)) { u.base = 1; u.post = { x: u.x, y: u.y }; } F.n += n; }
  if (h) more.sort((a, b) => far(a.at, h) - far(b.at, h)); more.forEach((C, k) => { C.name = NAMES[k]; }); if (h && more.length > 1 && far(more[1].at, h) < far(more[0].at, h) * 1.3) { const w = more.map((C) => side(C.at, h)); if (new Set(w).size === w.length) more.forEach((C, k) => { C.name = `the camp in the ${w[k]}`; }); } /* two camps equally far away: the side says more than near and far */ S.camps.unshift(...more); S.all = S.camps.length;
  const many = fighters(g).filter((u) => !g.visibleAt(u.x, u.y)), keep = Math.round(Math.max(P.least * 1.5, strong(g) * P.camp * 1.5)); if (many.length > keep) { // sure of the country, he sends a part of his army home: a player who has just lost his own can come back
    for (const u of many.slice(keep)) leave(g, u); g.ents = g.ents.filter((e) => { if (e.dead && e.kind === 'unit') g.byId.delete(e.id); return !(e.dead && e.kind === 'unit'); }); }
  for (const u of g.active) if (u.owner === 1 && u.kind === 'unit' && !u.dead && !u.fled && !u.base) { // whoever is left of him goes back to the nearest camp, without fighting on the way
    if (u.type === 'villager' || u.def.boat || u.def.passive) continue; const C = S.camps.reduce((b, c) => (!b || far(c.at, u) < far(b.at, u) ? c : b), null); u.order = null; u.path = null; delete u.post; u.called = 0; if (u.def.hero && C) lodge(u, C); if (C) g.cmdMove([u], C.at.x + (u.id % 9) - 4, C.at.y + (u.id % 6), false);
  }
  unbar(g, h, S); if (S.camps.length && h && h.kind === 'building') homeward(g, h, S); toHall(g); for (const b of g.active) if (b.owner === 0 && b.rally && b.rally.auto) b.rally = null; /* the camp in the field is behind them: new men stay beside their houses and do not stand far off while the village burns */ for (const r in GIFT) g.players[0].res[r] += Math.round(GIFT[r] * (won ? 1 : 0.7) * (P.gift || 1)); // so that nobody stands there without a way to go on
  if (won && K.words && K.words[why]) say(g, K.words[why]);
  else if (won) say(g, `${news(why, title)}The field is yours, and the first battle is won! But the enemy falls back to his camps and will come again.`);
  else say(g, `${title}. But the war is not lost: the fight goes on.`, true);
  const turn = g.events.at(-1); if (turn && turn.type === 'say') turn.stay = 30000; // the turn of the whole battle: it stands long enough that nobody overlooks it, or takes a lost part for a victory
  say(g, S.all ? `He holds ${S.all === 1 ? 'one camp' : `${S.all} camps`} in this country. Break the main house of every camp. He will attack again: build and train now.` : `He will attack again. Build and train soldiers, and drive all of them off.`, false, S.camps[0] && S.camps[0].at);
  for (const C of S.camps) { show(g, C.at); ping(g, C.at); }
}
// A leader of the enemy lives in this camp from now on. firm: he keeps his place beside the main house and rides at nobody who is far off, or he would go to and fro without end; when the camp is in danger he fights with the others.
function lodge(u, C) { u.base = C.base; u.post = { x: C.at.x, y: C.at.y }; u.firm = 1; }
// Whoever is wounded or was beaten in the first battle goes home, to the nearest camp, and leaves the field there or as soon as nobody sees it. Guns, carts and all that a battle has set down stay, but nothing shoots that cannot be fought.
function rout(g, S) {
  let n = 0; for (const u of g.active) {
    if (u.kind === 'unit' && u.owner === 1 && u.fled && !u.dead && u.def.cls === 'gun' && !u.prize && !(u.cooldown > 1e8)) { u.order = null; u.path = null; u.swing = null; u.cooldown = 1e9; } // a gun of the first battle that nobody can strike (Purandar): its men have gone home, and it is silent from now on
    if (u.kind !== 'unit' || u.owner !== 1 || !u.fled || u.dead || u.housed || u.prize || u.machine || u.def.unarmed || u.def.boat || !['inf', 'archer', 'cav'].includes(u.def.cls)) continue;
    if (u.order && ['attack', 'amove', 'guard'].includes(u.order.t)) { u.order = null; u.path = null; u.swing = null; } // whoever gave up strikes nobody any more: nobody could strike back
    const C = S.camps.filter((c) => !c.fell).sort((a, b) => far(a.at, u) - far(b.at, u))[0];
    if (!g.visibleAt(u.x, u.y) || (C && far(C.at, u) < 5)) { leave(g, u); g.byId.delete(u.id); n++; } else if (!u.order && C) g.cmdMove([u], C.at.x, C.at.y, false);
  }
  if (n) g.ents = g.ents.filter((e) => !(e.dead && e.kind === 'unit' && e.fled && e.owner === 1));
}
// Walls that were given up in the first battle cannot be struck any more, and a camp may lie behind them: their gates stand open now. Is there still no way to a camp, he mans the walls again, and they can be broken.
function unbar(g, h, S) {
  const up = (e) => e.kind === 'building' && e.owner === 1 && !e.dead && e.fled && !e.ajar;
  for (const e of g.active) if (up(e) && e.def.door && e.built) { g.stand(e, false); e.ajar = 1; g.stand(e, true); }
  const door = h && g.map.nearestPassable(Math.floor(h.x), Math.floor(h.y + (h.size || 1) / 2 + 1.5)), way = (C) => { g.map.findPath(door ? door[0] + 0.5 : h.x, door ? door[1] + 0.5 : h.y, { x: C.at.x, y: C.at.y }, 0); return g.map.reached; }; // before the door may lie rock or a heap of gold (Panhala)
  if (h && !S.camps.every(way)) for (const e of g.active) if (e.kind === 'building' && e.owner === 1 && !e.dead && e.fled && e.def.line) e.fled = false;
}
// Some battles end in a country of their own (the pass of Nesari), from which no way leads to the village or to a camp. Whoever stands there comes home, and what is left of the enemy there marches away.
function homeward(g, h, S) {
  const goals = [{ x: h.x, y: h.y + (h.size || 1) / 2 + 1.5 }, ...S.camps.map((C) => C.at)], known = [], home = [];
  const shut = (u) => { const k = known.find((q) => q.air === !!u.def.boat && far(q, u) < 5); if (k) return k.shut; const s = !goals.some((p) => { g.map.findPath(u.x, u.y, { x: p.x, y: p.y }, 0); return g.map.reached; }); known.push({ x: u.x, y: u.y, air: !!u.def.boat, shut: s }); return s; };
  for (const u of g.active) if (u.kind === 'unit' && u.owner >= 0 && u.owner < 2 && !u.dead && !u.fled && !u.housed && !u.base && !u.machine && !u.def.boat && shut(u)) { if (u.owner) { leave(g, u); g.byId.delete(u.id); } else home.push(u); }
  g.ents = g.ents.filter((e) => !(e.dead && e.kind === 'unit' && !g.byId.has(e.id)));
  home.forEach((u, k) => { const p = g.map.nearestPassable(Math.floor(h.x) + (k % 9) - 4, Math.floor(h.y + (h.size || 1) / 2) + 3 + Math.floor(k / 9), 14, -1, true); if (!p) return; u.x = p[0] + 0.5; u.y = p[1] + 0.5; u.order = null; u.path = null; delete u.stay; delete u.post; });
  if (home.length) { say(g, 'The army has come home to the village.', false, h); g.events.push({ type: 'tour', places: [{ x: h.x, y: h.y }], stay: true }); }
}
function show(g, at) { const N = g.map.size, X = Math.floor(at.x), Y = Math.floor(at.y), seen = g.players[0].explored; for (let j = -7; j <= 7; j++) for (let i = -7; i <= 7; i++) if (g.map.inside(X + i, Y + j) && i * i + j * j < 50) seen[(Y + j) * N + X + i] = 1; for (const e of g.active) if (e.kind === 'building' && e.owner === 1 && far(e, at) < 12) e.seen = true; }
function toHall(g) { const h = home(g); if (h) for (const l of lords(g)) { const u = here(g, l); if (u && !u.housed && !u.def.boat && !u.order && !(g.time - (u.lastHit ?? -99) < 10) && far(u, h) > 14) { u.order = { t: 'move', x: h.x, y: h.y + 4.5, auto: true }; u.path = null; u.stay = { x: h.x, y: h.y + 4.5 }; } } }

// Once a second, in place of the battle's own plan.
export function war(g, V) {
  const S = V.free, P = plan(g), p = g.players[0], h = home(g); for (const l of lords(g)) hero(g, l.type, l.name);
  if (fallen(g)) { g.task.end = 'leader'; g.over = 'defeat'; return; }
  carried(g);
  if (h) for (const l of lords(g)) { const u = here(g, l); if (u && far(u, h) < 11 && u.hp < u.maxHp && g.time - (u.lastHit ?? -99) > 12) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.006); } // at home a leader gets well again
  if (h && g.time > S.t + 120 && strong(g) < 5 && (S.young || 0) < (g.difficulty === 'hard' ? 3 : 6) && g.time - (S.youngT ?? -999) > 200) { // hardly anybody is left who can fight: young men of the country come, and the enemy, sure of the village, takes his time
    S.young = (S.young || 0) + 1; S.youngT = g.time; S.next = Math.max(S.next, g.time + P.gap); const n = g.difficulty === 'easy' ? 10 : 8; put(g, 'spearman', 0, h.x, h.y + 6, n, 4); say(g, `${n} young men of the country come to defend the village. The enemy believes that it is beaten, and takes his time.`, false, h);
  }
  if (g.time - (S.help ?? -999) > 240) { // the country people help whoever has nothing left to go on with: never a round in which nothing can be done any more
    const hands = g.active.some((e) => e.owner === 0 && !e.dead && !e.fled && (e.type === 'villager' || (e.guests && e.guests.some((u) => u.type === 'villager')))), give = {};
    if (!h && hands) for (const r in NEW_HALL) if (p.res[r] < NEW_HALL[r]) give[r] = NEW_HALL[r] - p.res[r];
    const crew = people(g).filter((u) => u.type === 'villager').length, dry = g.difficulty !== 'hard' && strong(g) < 26 && (crew < 9 || !g.active.some((e) => e.type === 'farm' && e.owner === 0 && e.built && !e.dead)); // few hands or no field, and no army that could still win: they cannot get out of it alone
    if (h && p.res.food < (hands ? (dry ? 100 : 60) : 100) && (!hands || strong(g) < 14 || dry)) give.food = hands ? 400 : 300;
    if (h && hands && p.res.wood < (dry ? 90 : 40) && (strong(g) < 20 || dry)) give.wood = 250; // no wood, no field: the way out must stay open
    if (Object.keys(give).length) { S.help = g.time; for (const r in give) p.res[r] += give[r]; say(g, h ? hands ? give.wood ? `The people of the country bring ${give.food ? '400 food and ' : ''}250 wood. Lay out Rice Fields with it, and send villagers to the trees.` : 'The people of the country bring 400 food. Rice Fields, or a Market, keep an army fed.' : 'The people of the country bring food. Train villagers in the Royal Hall and begin again.' : 'The people of the country bring wood and stone. Let your villagers build a new Royal Hall!'); }
  }
  if (h && p.res.food < 120 && g.time > S.t + 60 && g.time - (S.hungry ?? -999) > 300) { // the way out of hunger is told: fields for wood, and the market for whatever fills the stores
    const much = ['wood', 'stone', 'iron'].filter((r) => p.res[r] >= 400).sort((a, b) => p.res[b] - p.res[a])[0];
    if (much) { S.hungry = g.time; const w = { wood: 'wood', stone: 'stone', iron: 'gold' }[much];
      say(g, `Food is running out, but your stores hold ${p.res[much]} ${w}. ${g.hasMarket(0) ? `Sell some of the ${w} in the Market and buy food.` : 'Build a Market, sell what you have too much of, and buy food.'} Rice Fields cost only 60 wood and go on giving food: one villager for each.`, false, h); } }
  if (h && p.res.iron < 60 && p.res.food >= 120 && g.time > S.t + 60 && g.time - (S.poor ?? -999) > 420) { // the same for gold: without it no trained soldier
    const much = ['wood', 'food', 'stone'].filter((r) => p.res[r] >= 800).sort((a, b) => p.res[b] - p.res[a])[0];
    if (much) { S.poor = g.time; say(g, `Gold is used up, and good soldiers cost gold. Your stores hold ${p.res[much]} ${much}. ${g.hasMarket(0) ? `Sell some of the ${much} in the Market and buy gold.` : `Build a Market, sell ${much} and buy gold.`}`, false, h); } }
  if (h) { S.lost = 0; S.had = 1; } else if (!S.lost) S.lost = g.time; // the main house has fallen, or was never built (had)
  if (!h && S.had && g.time - S.lost > 20 && !S.home) { S.home = 1; S.next = Math.max(S.next, g.time + P.rest + 60); // the enemy believes that he has won, and most of his men go home with what they could carry
    for (const u of fighters(g).filter((u) => u.sent).slice(Math.round(P.least))) { u.fled = true; u.order = null; } say(g, 'The enemy believes that the war is over, and most of his men go home. Use the time: build a new Royal Hall! What is missing for it, the people of the country bring.'); }
  if (h) S.home = 0;
  if (!h && g.time - (S.folk ?? -999) > 240 && !g.active.some((e) => e.owner === 0 && !e.dead && !e.fled && (e.type === 'villager' || (e.guests && e.guests.some((u) => u.type === 'villager'))))) { // soldiers alone cannot build a hall
    const at = people(g)[0] || lords(g).map((l) => here(g, l)).find(Boolean); if (at) { S.folk = g.time; put(g, 'villager', 0, at.x, at.y + 2, 4, 4); for (const r in NEW_HALL) p.res[r] = Math.max(p.res[r], NEW_HALL[r]); say(g, 'Four villagers of the country come to help, with wood and stone on their backs. They can build a new Royal Hall!', false, at); } }
  if (h && p.res.iron < 60 && g.time - (S.gold ?? S.t) > 200) { S.gold = g.time; // no gold near the village any more: without it no army could ever stand again
    if (!g.ents.some((e) => e.kind === 'node' && e.res === 'iron' && !e.dead && far(e, h) < 32)) { p.res.iron += 260; say(g, 'Merchants of the country bring 260 gold for the defence of the village.', false, h); } }
  for (const C of S.camps) if (!C.fell) { if (C.base === FIELD ? g.time > C.t + GONE || !fighters(g).some((u) => u.sent) : C.base > 1 ? !keepPost(g, C) : !stands(g, C)) fall(g, S, C); }
  if (S.tried && worn(g) < 1 && g.time > (S.thin || 0) + 40) { // he runs short of men: the guards of his camps grow smaller too, a man at a time and never while somebody looks on, so that a village with a small army still finds a way in
    S.thin = g.time; for (const C of S.camps) { if (C.fell || C.base === FIELD) continue; const N = notes(g, C), keep = Math.max(3, Math.ceil((N.full ??= Math.max(N.n || 0, 3)) * worn(g))), men = g.active.filter((e) => e.base === C.base && e.kind === 'unit' && !e.dead && !e.fled && e.type !== 'villager' && !e.def.hero && !e.sent);
      N.cap = Math.min(N.cap ?? 1e9, keep); const u = men.length > keep && !held(g, N) && men.find((e) => !g.visibleAt(e.x, e.y) && (!e.order || e.order.t !== 'attack')); if (u) leave(g, u); } }
  if (S.second && g.time > S.second) second(g, S, h || to0(g));
  relief(g, S); turns(g, S, h, P); rout(g, S);
  if (S.fell && g.time > S.t + (GIVES[g.difficulty] || GIVES.standard) && g.time > (S.gave || 0) + 240 && strong(g) >= 8) { // after a long war, and only when at least one camp was broken by force: a camp with hardly a man left is given up
    const C = S.camps.filter((c) => !c.fell).find((c) => g.active.filter((e) => e.base === c.base && e.kind === 'unit' && !e.dead && e.type !== 'villager').length <= 5), b = C && g.byId.get(C.hall);
    if (b && !b.dead) { S.gave = g.time; say(g, `The enemy has hardly any men left. He gives up ${C.name} and marches away by night.`, false, C.at); g.kill(b); } }
  if (!S.open && !S.fell && g.time > S.t + (g.difficulty === 'hard' ? 4600 : 4000)) { // nobody has broken a camp in all this time: he has no men left for his towers and gates, so there is always a way in
    const C = S.camps.find((c) => !c.fell); S.open = 1; let n = 0;
    if (C) for (const b of g.active) if (b.owner === 1 && b.kind === 'building' && !b.dead && !b.fled && (b.type === 'tower' || b.def.door) && Math.hypot(b.x - C.at.x, b.y - C.at.y) < 30) { n++; if (b.def.door) b.hp = Math.min(b.hp, Math.ceil(b.maxHp * 0.08)); else { b.fled = true; b.cooldown = 1e9; } }
    if (n) say(g, 'The scouts say: nobody stands on the towers of the enemy any more, and the gate is hardly mended. Gather your soldiers and go in!', false, C.at);
  }
  S.r0 ??= g.stats[0].raised || 0; if (!S.tried && (g.stats[0].raised || 0) - S.r0 > 39) S.tried = 1; // nor does he only wait who trains forty people in the war
  if (!S.tried && S.camps.some((C) => { const b = g.byId.get(C.hall); return C.fell || (b && b.hp < b.maxHp); })) S.tried = 1; // tire counts only for somebody who has struck at a camp himself: whoever only waits is not helped by it
  if (worn(g) < 0.9 && !S.worn && S.camps.some((C) => !C.fell)) { S.worn = 1; say(g, 'The scouts say: the enemy is running short of men and food. His camps are weaker now. This is the time to strike!'); }
  const refill = Math.round((P.least + P.camp * strong(g)) * worn(g)); if (F0(g)) F0(g).n = refill; for (const C of S.camps) C.n = Math.round(refill * (S.late ? 1 : 1 + 0.33 * (S.army - 1))); // whoever has lost his army finds the camps weaker, too: no new men take the places of those who fell there
  if (worn(g) < 0.9 && Math.floor(g.time) % 12 === 0) for (const C of S.camps) if (!C.fell) { const men = g.active.filter((e) => e.base === C.base && e.kind === 'unit' && !e.dead && e.type !== 'villager' && !e.def.hero), u = men.length > C.n && men.find((e) => !g.visibleAt(e.x, e.y)); if (u) { leave(g, u); g.byId.delete(u.id); g.ents = g.ents.filter((e) => e !== u); } } // and some of his men go home by night
  const left = S.camps.filter((C) => !C.fell); if (S.second && S.all && !left.length) { S.next = Math.max(S.next, S.second + P.rest); return; } // all is quiet until the next army is here
  if (S.all && !left.length) { g.task.end = 'war'; g.over = 'victory'; return; }
  if (!S.all && S.wave && !fighters(g).length) { g.task.end = 'war'; g.over = 'victory'; return; }
  const to = h || to0(g); if (!to) return;
  const late = Math.floor(g.time) % 5 === 0 ? fighters(g).filter((u) => u.sent && !u.order) : []; if (late.length) g.cmdMove(late, to.x, to.y, true);
  if (g.time < S.next) return;
  if (left.length && left.every((c) => c.base === FIELD)) { S.next = g.time + 20; return; } // all of them are on their way already
  S.next = g.time + P.gap * (2 - worn(g)); S.wave++; let n = Math.max(3, Math.round(worn(g) * Math.min(P.most, P.men + P.part * strong(g) + P.more * Math.min(12, S.wave - 1)))); if (!S.tried) n += Math.max(0, Math.round((g.time - S.t - 5400) / 60)); /* an hour and a half of war, and nobody has ever gone against him: now he means to end it, and every attack is larger than the last */ if ((g.task.hauled || []).length) n = Math.ceil(n * 0.75); // without their king they come with fewer
  const calm = weakens(g) ? left.filter((c) => !held(g, notes(g, c))) : left, C = calm.length ? calm[S.wave % calm.length] : left.length ? { at: back(g, left[0]), name: 'the country behind the camp' } : undefined, rest = fighters(g).filter((u) => !u.sent); if (C) rest.sort((a, b) => far(a, C.at) - far(b, C.at)); const men = rest.slice(0, n);
  if (C) for (let k = men.length; k < n; k++) { const type = S.wave > 2 && S.riders.length && k % 5 === 4 ? S.riders[k % S.riders.length] : S.men[k % S.men.length]; men.push(...put(g, type, 1, C.at.x + (k % 6) - 3, C.at.y + 2 + Math.floor(k / 6))); }
  if (!men.length) return; for (const u of men) { u.sent = 1; delete u.post; } g.cmdMove(men, to.x, to.y, true);
  say(g, `${men.length} men of the enemy are leaving ${C ? C.name : 'their place'} and come to the village!`, true, men[0]); ping(g, men[0]);
}
// A round shall be long, but never without end: after a time of war the enemy runs short of men. 1: all of his strength; at the least a third. Against somebody who never struck at a camp he keeps two thirds, or a village that nobody leads would stand for ever.
const worn = (g) => Math.max(g.task.village.free.tried ? 0.3 : 0.65, Math.min(1, 1 - 0.7 * (g.time - g.task.village.free.t - (g.task.village.free.tried ? plan(g).tire || (g.difficulty === 'hard' ? 1900 : 1800) : g.difficulty === 'hard' ? 2600 : 2400)) / 1200)); // since he has a village of his own he lasts longer: against somebody who strikes at him he tires sooner, so that a war takes about an hour
const strong = (g) => soldiers(g, 0).filter((u) => !u.def.hero && !u.def.unarmed && !u.def.boat).length;
const size = (g, k) => Math.round(Math.max(plan(g).least, plan(g).camp * Math.min(60, strong(g))) * k);
// A camp whose main house is struck calls the others for help, and on Hard once more when the house is half broken: men come from there on foot.
function relief(g, S) {
  for (const C of S.camps) { if (C.fell || (C.calls || 0) > (g.difficulty === 'hard' ? 1 : 0)) continue; const b = g.byId.get(C.hall); if (!b || b.dead || g.time - (b.lastHit ?? -99) > 3 || (C.calls && b.hp > b.maxHp * 0.5)) continue; C.calls = (C.calls || 0) + 1;
    const from = S.camps.filter((c) => !c.fell && c !== C).sort((a, d) => far(a.at, C.at) - far(d.at, C.at))[0]; if (!from) continue;
    if (weakens(g)) { const men = lend(g, notes(g, from), Math.max(4, Math.round(size(g, 0.6)))); if (!men.length) continue; for (const u of men) { u.base = C.base; u.post = { x: C.at.x + (u.id % 7) - 3, y: C.at.y + (u.id % 4) }; u.order = null; u.path = null; } g.cmdMove(men, C.at.x, C.at.y, true); say(g, `${big(C.name)} calls for help. ${men.length} men leave ${from.name}, and that camp is weaker now.`, true, men[0]); ping(g, men[0]); continue; }
    const n = Math.max(4, Math.round(size(g, 0.6))), men = []; for (let k = 0; k < n; k++) men.push(...put(g, S.men[k % S.men.length], 1, from.at.x + (k % 6) - 3, from.at.y + 2 + Math.floor(k / 6))); for (const u of men) { u.base = C.base; u.post = { x: C.at.x + (u.id % 7) - 3, y: C.at.y + (u.id % 4) }; } g.cmdMove(men, C.at.x, C.at.y, true);
    say(g, `${big(C.name)} calls for help. ${n} men are coming from ${from.name}.`, true, men[0]); if (men[0]) ping(g, men[0]);
  }
}
const F0 = (g) => g.task.foe;
const notes = (g, C) => { if (C.base !== 1 || !F0(g)) return C; F0(g).name = C.name; return Object.assign(F0(g), { base: 1 }); }; // the main camp has its notes from the first battle
const to0 = (g) => g.active.find((e) => e.kind === 'building' && e.owner === 0 && !e.dead && !e.fled && !e.def.line && !e.def.passive) || people(g)[0] || lords(g).map((l) => here(g, l)).find(Boolean);
const NTH = ['', '', 'second', 'third', 'fourth', 'fifth'];
function second(g, S, h) {
  S.second = 0; S.army++; const nth = S.late ? 'last' : NTH[S.army]; const more = []; for (let k = 0; h && k < (S.late ? 1 : 2); k++) { const base = 2 + S.all + k, C = outpost(g, { ...(g.mission.village || {}), afield: true } /* no camp inside a fort that was just won, nor beside its old hall (Gudapura) */, base, h, [...S.camps.filter((c) => !c.fell), ...more].map((c) => c.at), S.men, S.late ? size(g, STRONG[1]) : size(g, STRONG[1 + k] * (1 + 0.33 * (S.army - 1))), S.late ? WALLS[1] : WALLS[1 + k] * (1 + 0.15 * (S.army - 1))); if (C) { C.name = S.late ? 'the last camp' : `the ${k ? 'main' : 'first'} camp of the ${nth} army`; more.push(C); } }
  S.camps.push(...more); S.all += more.length; if (!more.length) { // no room for a camp in this country (Umrani): then the army marches on the village in the open field, and is beaten when its last man is (FIELD)
    const old = S.camps.filter((c) => c.hall).sort((a, b) => far(b.at, h || to0(g)) - far(a.at, h || to0(g)))[0], at = old && old.at, to = h || to0(g); if (!at || !to) return; const n = Math.min(plan(g).most * 1.5, 2 * size(g, S.late ? 1 : STRONG[1] * (1 + 0.33 * (S.army - 1)))), men = []; for (let k = 0; k < n; k++) men.push(...put(g, S.riders.length && k % 5 === 4 ? S.riders[k % S.riders.length] : S.men[k % S.men.length], 1, at.x + (k % 6) - 3, at.y + 2 + Math.floor(k / 6)));
    for (const u of men) u.sent = 1; g.cmdMove(men, to.x, to.y, true); S.all++; S.camps.push({ base: FIELD, at, name: `the ${nth} army`, t: g.time }); S.next = g.time + plan(g).gap; say(g, `The ${nth} army of the enemy is here, and marches on the village!`, true, men[0]); if (men[0]) ping(g, men[0]); return; }
  S.next = g.time + plan(g).gap; say(g, `The ${nth} army of the enemy is here. It has pitched ${more.length > 1 ? 'two camps' : 'a camp'}.`, true, more[0].at); for (const C of more) { show(g, C.at); ping(g, C.at); }
}
// The main house is down: the camp is taken. Its people run to the next one, and nobody has to be searched for.
function fall(g, S, C) {
  C.fell = 1; S.fell++; const next = S.camps.filter((c) => !c.fell).sort((a, b) => far(a.at, C.at) - far(b.at, C.at))[0], P = plan(g);
  for (const u of g.active) if (u.base === C.base && u.kind === 'unit' && !u.dead) { if (!next || u.type === 'villager') { leave(g, u); continue; } u.base = 0; delete u.post; if (u.def.hero) lodge(u, next); u.order = null; u.path = null; g.cmdMove([u], next.at.x + (u.id % 7) - 3, next.at.y + (u.id % 5), false); }
  g.ents = g.ents.filter((e) => { if (e.dead && e.kind === 'unit' && e.base === C.base) g.byId.delete(e.id); return !(e.dead && e.kind === 'unit' && e.base === C.base); });
  const booty = { food: 300, wood: 300, stone: 100, iron: 250 }; for (const r in booty) g.players[0].res[r] += booty[r]; if (!next) { if (g.time < LONG && S.army < ARMIES && !S.late) { const late = g.time > LATE; S.late = late ? 1 : 0; const rest = late && g.time < LATE + 480 ? BREAK + 120 : BREAK; S.second = g.time + rest; say(g, `${big(C.name)} has fallen! Its stores are yours. But the scouts see the ${late ? 'last' : NTH[S.army + 1]} army of the enemy on its way${late ? ', and it is small' : ''}: it will be here in a few minutes. Build and train.`, false, C.at); } return; }
  S.next = Math.max(S.next, g.time + P.gap * 0.6); S.wave += 1; // he is angry: the next attack is larger
  say(g, `${big(C.name)} has fallen! Its stores are yours. ${S.camps.filter((c) => !c.fell).length > 1 ? 'Two camps are' : 'One camp is'} left.`, false, C.at); ping(g, next.at);
}

export const goals = (g) => {
  const S = g.task.village.free, all = [S.all ? `Break the main house of every camp: ${S.fell} of ${S.all}` : `Drive off all of the enemy: ${fighters(g).length} left`];
  if (g.time < S.t + 240) all.unshift(S.won ? 'The first battle is won. Now the war for his camps begins' : { text: 'The first battle is lost, but the war goes on', bad: true }); // four minutes long: the message is gone when somebody has just been busy in his village (Raichur, 23:00)
  const now = turnLine(g, S); if (now) all.splice(all.length - 1, 0, now);
  if (S.second) all.push(`Their ${S.late ? 'last' : NTH[S.army + 1]} army is on its way`);
  else if (S.all && S.army) all.push(S.late || S.army >= ARMIES || g.time > LONG ? 'This is his last army' : 'If they fall early, he sends one more army');
  for (const C of S.camps) if (!C.fell) { const b = g.byId.get(C.hall); if (b && weakens(g)) all.push(lineOf(g, notes(g, C), g.active.filter((e) => e.base === C.base && e.kind === 'unit' && !e.dead && e.type !== 'villager').length)); else if (b) all.push(`${big(C.name)}: main house ${Math.ceil(b.hp / b.maxHp * 100)}%, ${menOf(g.active.filter((e) => e.base === C.base && e.kind === 'unit' && !e.dead && e.type !== 'villager').length)}`); }
  all.push(names(g).length ? `Lost only when ${roof(g)} has fallen and ${join(names(g))} is badly wounded` : 'Lost only when the main house falls and nobody is left'); return all;
};
export const dangers = (g) => lords(g).map((l) => alive(l.name, here(g, l)) || (l.down ? { text: `${l.name} lies wounded in ${roof(g)}: back in ${clock(Math.max(0, l.down + (LIES[g.difficulty] || LIES.standard) - g.time))}`, bad: true } : null)).filter(Boolean);
export const last = (g) => {
  const S = g.task.village.free, tent = g.mission.village?.hall === 'camp' && !S?.had; if (g.over === 'victory') return [S.won && S.title && !/wounded|fallen/.test(S.title) ? S.title : 'The war is won', S.won ? 'First the battle was won, and then the camps of the enemy fell, one after the other. He left the country.' : 'After a setback nobody gave up. The army stood again and broke the camps of the enemy, one after the other.'];
  const l = lords(g).find((q) => q.out || !here(g, q));
  return g.task.end !== 'nobody' && l ? [`${tent ? 'The camp' : 'The Royal Hall'} has fallen, and ${l.name} is badly wounded`, 'Without a home and without a leader the army did not fight on.'] : ['The main house has fallen', 'Nobody was left who could have built it again.'];
};
export const advice = (g) => (g.task.end === 'nobody' ? 'always leave ten soldiers and an Archer Tower beside the Royal Hall, and send two villagers to safety in time. Two are enough to begin again.'
  : `keep ${names(g)[0] || 'the leader'} beside the Royal Hall or inside it, and guard the hall itself with ten soldiers and an Archer Tower. While one of the two stands, nothing is lost.`);

// A battle without a village (a raid, a march by night): nothing can be built there, so it is lost when its leader is, or when no man is left. Every other reason is a setback: told once,
// more of the enemy come, and the way to the goal stays open. keep: the few reasons that end it all the same, because the goal itself is gone or the men have broken their word.
export function only(g, m, keep) {
  if (g.over !== 'defeat') return; const men = soldiers(g, 0).length; if (leaderless(g) || !men || keep.includes(g.task.end)) return;
  const R = g.task.setbacks ||= {}, why = g.task.end || 'x'; if (!(why in R)) { let title = ''; try { title = m.ending(g)[0]; } catch (e) { /* no words for it */ } R[why] = g.time; say(g, `${title || 'A setback'}. But nothing is lost as long as you fight: go on!`, true); g.task.setbackNext = g.time + 20; }
  g.over = null; delete g.task.end;
  if (g.time > g.task.setbackNext) { // the enemy is awake: small troops look for them, one after the other
    g.task.setbackNext = g.time + plan(g).gap * 0.5; const foes = soldiers(g, 1).filter((u) => !u.def.hero && !u.def.unarmed && !u.def.boat), mid = soldiers(g, 0)[0]; if (!mid) return;
    const some = foes.filter((u) => !u.order || u.order.auto).sort((a, b) => far(a, mid) - far(b, mid)).slice(0, plan(g).men); if (some.length) { for (const u of some) u.post = null; g.cmdMove(some, mid.x, mid.y, true); }
  }
}
