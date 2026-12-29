// LIFE IN THE VILLAGE WHILE IT IS BUILT. In the quiet time before a battle (js/missions/village.js) now and then something small happens: somebody comes by, and it helps a little.
// Three to five times in a battle, 2.5 to 5 minutes apart, never in the first or the last two minutes, never the same twice. Nothing here is a trap: whoever does nothing loses nothing.
// A battle can leave them out (`life: false` in its `village`). All that is remembered stands in g.task.life, so a saved game goes on with whoever has just come; chance comes from the number of the game.
import { put, soldiers, say, leave } from './kit.js';
import { UNITS } from '../data.js';
import { LOT, priceOf, stall } from '../market.js';

const FIRST = 120, LAST = 120, GAP = [150, 300], MOST = 5; // seconds: none before, none after (counted back from the battle), between two; how many at the most
const STAY = { trader: 120, shelter: 100, riders: 110, hunter: 60, master: 180, volunteers: 90, cart: 140 }; // how long each lasts
const SWIFT = 1.2, SHOWN = 2, MEN = 3, MEAL = 100, GRAIN = 150, DEALS = 5; // the master smith: so much quicker; new places to work; volunteers, and what they eat; grain on the lost cart; how often the trader deals
const CALM = ' This does not begin the battle.'; // he was told to keep his army at home: a few soldiers may go out for this
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const ping = (g, at) => g.events.push({ type: 'land', x: at.x, y: at.y });
const luck = (g, n) => { let h = (g.seed * 2654435761 + n * 40503 + 977) >>> 0; for (const c of String(g.missionId)) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; h = Math.imul(h ^ (h >>> 15), 2246822519) >>> 0; h = Math.imul(h ^ (h >>> 13), 3266489917) >>> 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const hallOf = (g) => g.ents.find((e) => e.kind === 'building' && e.owner === 0 && !e.dead && !e.fled && (e.type === 'town' || e.type === 'camp'));
const yards = (g) => g.ents.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead && !e.fled && e.built && e.def.trains && e.type !== 'town' && e.type !== 'camp');
const room = (g) => g.players[0].popCap - g.players[0].pop;
const many = (n) => ['No', 'One', 'Two', 'Three'][n] || n; // a sentence begins with a word
const word = (r) => (r === 'iron' ? 'gold' : r);

// A place d tiles from the hall from which people can walk there, with nobody of the enemy near.
function spot(g, hall, d, n, whole = true) {
  const map = g.map, to = { x: hall.x, y: hall.y + (hall.h || hall.size || 4) / 2 + 1 }, foes = g.ents.filter((e) => e.owner === 1 && !e.dead), turn = luck(g, n) * 6.283;
  for (const r of [d, d * 0.8, d * 0.6]) for (let k = 0; k < 14; k++) {
    const x = hall.x + Math.cos(turn + k * 0.449) * r, y = hall.y + Math.sin(turn + k * 0.449) * r, i = Math.floor(x), j = Math.floor(y); if (!map.inside(i, j) || !map.passable(i, j) || (map.steep && map.steep[map.idx(i, j)]) || foes.some((e) => Math.hypot(e.x - x, e.y - y) < 18)) continue;
    const way = map.findPath(x, y, to, 0) || []; if (map.reached && way.reduce((s, q, m) => s + (m ? far(q, way[m - 1]) : 0), 0) < r * 2 + 10) return { x, y };
  }
  return whole ? null : { x: to.x + 3, y: to.y + 3 };
}
const door = (hall) => ({ x: hall.x + 3, y: hall.y + (hall.h || hall.size || 4) / 2 + 2 });

// Who comes, under his own name: the same figure as others, so the name is given again after a game is loaded.
const named = new Map(), NAMES = {
  trader: ['Trader', 'He travels with a loaded bullock and changes goods. He is nobody’s enemy.'], family: ['Homeless Villager', 'His village is burnt. He looks for a house and for work.'],
  hunter: ['Hunter', 'He knows every path of this country.'], master: ['Old Master Smith', 'He has made weapons for forty years. As long as he is here, soldiers are ready sooner.'], free: ['Volunteer', 'He would like to fight for this village. He is hungry.'],
};
const dress = (u) => { const N = NAMES[u.guest]; if (!N || u.def.name === N[0]) return; if (!named.has(u.guest + u.type)) named.set(u.guest + u.type, { ...UNITS[u.type], name: N[0], brief: N[1].split('. ')[0].replace(/\.?$/, '.'), desc: N[1] }); u.def = named.get(u.guest + u.type); };
const come = (g, E, guest, type, at, n, owner = 0) => put(g, type, owner, at.x, at.y, n, 2).map((u) => { u.fled = true; u.guest = guest; if (owner) u.known = 1; E.who.push(u.id); dress(u); return u; });
const people = (g, E) => E.who.map((id) => g.byId.get(id)).filter((u) => u && !u.dead);
const walk = (g, us, to) => us.forEach((u, k) => g.cmdMove([u], to.x + (k % 2) * 1.2, to.y + (k >> 1) * 1.2, false));

const DOES = {
  trader: { can: () => true,
    start(g, E) { walk(g, come(g, E, 'trader', 'trader', E.at, 1), E.to); say(g, 'A trader with a loaded bullock is coming to the village. He changes goods at a good price.', false, E.at); },
    acts(g, E) { const o = offer(g, E); return o ? [{ key: 'life:deal', label: `Give ${LOT} ${word(o.give)} for ${o.n} ${word(o.get)}` }] : []; },
    act(g, E) { const o = offer(g, E); if (!o) return; const p = g.players[0]; p.res[o.give] -= LOT; p.res[o.get] += o.n; E.deals = (E.deals || 0) + 1; if (E.deals >= DEALS) { say(g, 'The trader has nothing more to give, and goes on.', false, E.to); E.until = g.time; } },
  },
  shelter: { can: () => true,
    start(g, E) { E.n = 2 + Math.floor(luck(g, E.k + 31) * 2); walk(g, come(g, E, 'family', 'traveller', E.at, E.n), E.to); say(g, `${many(E.n)} villagers whose homes were burnt ask for shelter. They stay if there is room in the houses.`, false, E.at); },
    each(g, E) { const us = people(g, E), hall = hallOf(g); if (!us.length || !hall || far(us[0], hall) > 9 || room(g) < us.length) return; for (const u of us) { put(g, 'villager', 0, u.x, u.y); leave(g, u); } say(g, `There is room for them. ${many(us.length)} new villagers stay and wait for work.`, false, us[0]); E.until = g.time; },
  },
  riders: { can: (g, left) => !!g.task.foe && !g.task.foe.found && left > g.task.village.grace / 2 + 90 && soldiers(g, 0).length > 0, wide: 27,
    start(g, E) { const kind = (g.active.find((u) => u.kind === 'unit' && u.owner === 1 && !u.dead && u.def.cls === 'cav' && !u.def.hero && !u.def.unarmed) || { type: 'horseman' }).type; come(g, E, 'rider', kind, E.at, 2, 1); say(g, 'Two riders of the enemy look at the village from afar. Whoever reaches them learns where their camp is.' + CALM, false, E.at); },
    each(g, E) { const us = people(g, E), own = soldiers(g, 0); if (us.some((u) => own.some((o) => far(o, u) < 3))) { g.task.foe.early = 1; say(g, 'The two riders are caught. They tell where their camp is, and may go.', false, us[0]); E.until = g.time; } },
  },
  hunter: { can: () => true,
    start(g, E) { const p = g.players[0], gold = p.res.iron < p.res.food * 0.6; E.kind = gold ? 'iron' : 'berry'; const at = E.at, map = g.map; let n = 0; for (let r = 0; r < 7 && n < SHOWN; r++) for (let j = -r; j <= r && n < SHOWN; j++) for (let i = -r; i <= r && n < SHOWN; i++) { const x = Math.floor(at.x) + i, y = Math.floor(at.y) + j; if (Math.max(Math.abs(i), Math.abs(j)) === r && map.inside(x, y) && map.areaFree(x, y, 1) && map.passable(x, y) && !g.ents.some((e) => e.kind === 'unit' && !e.dead && Math.floor(e.x) === x && Math.floor(e.y) === y)) { g.addNode(E.kind, x, y); n++; } }
      const N = map.size; for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) if (map.inside(Math.floor(at.x) + i, Math.floor(at.y) + j)) p.explored[(Math.floor(at.y) + j) * N + Math.floor(at.x) + i] = 1;
      come(g, E, 'hunter', 'hunter', at, 1); ping(g, at); say(g, gold ? 'A hunter has found gold in the ground. He shows the place.' : 'A hunter knows a grove full of fruit. He shows the place.', false, at); }, wide: 15,
  },
  master: { can: (g) => yards(g).length > 0,
    start(g, E) { const b = yards(g)[0], to = { x: b.x, y: b.y + (b.h || b.size || 3) / 2 + 1 }; walk(g, come(g, E, 'master', 'mastersmith', E.at, 1), to); g.task.life.swift = g.time + STAY.master; say(g, 'An old master smith stays for three minutes. Soldiers are ready sooner as long as he is here.', false, to); },
  },
  volunteers: { can: (g) => g.players[0].res.food >= MEAL,
    start(g, E) { const all = g.mission.raises || {}, b = yards(g).find((q) => (all[q.type] || []).length || q.type === 'barracks'); E.type = Object.entries(all).filter(([k]) => k !== 'town' && k !== 'camp').flatMap(([, l]) => l).find((t) => UNITS[t] && UNITS[t].cls === 'inf' && !UNITS[t].hero && !UNITS[t].unarmed) || 'spearman'; walk(g, come(g, E, 'free', 'traveller', E.at, MEN), E.to); say(g, `${many(MEN)} young men would like to fight for the village. They are hungry.`, false, E.at); },
    acts: (g) => [{ key: 'life:feed', label: room(g) < MEN ? `Volunteers: room for ${MEN} needed` : `Take in ${MEN} volunteers for ${MEAL} food` }],
    act(g, E) { const p = g.players[0], us = people(g, E); if (room(g) < MEN || p.res.food < MEAL || !us.length) return; p.res.food -= MEAL; for (const u of us) { put(g, E.type, 0, u.x, u.y); leave(g, u); } say(g, `${many(us.length)} volunteers have eaten, and take up arms.`, false, us[0]); E.until = g.time; },
  },
  cart: { can: (g) => soldiers(g, 0).length > 0, wide: 24,
    start(g, E) { come(g, E, 'grain', 'supplycart', E.at, 1, 1); say(g, 'A grain cart of the enemy has lost its way near the village. Send some soldiers there.' + CALM, false, E.at); },
    each(g, E) { const [c] = people(g, E); if (!c || !soldiers(g, 0).some((o) => far(o, c) < 3)) return; g.players[0].res.food += GRAIN; say(g, `The driver runs away and leaves the cart. ${GRAIN} food for the village.`, false, c); E.until = g.time; },
  },
};

// What the trader gives: the goods there is most of for those that are short, by the prices of the market in quiet times and with the smallest fee.
function offer(g, E) {
  const p = g.players[0], q = { ...p, age: 4, market: stall() }, all = ['food', 'wood', 'iron'], give = all.filter((r) => p.res[r] >= LOT * 2).sort((a, b) => p.res[b] - p.res[a])[0]; if (!give || g.time < E.t + 8) return null;
  const get = all.filter((r) => r !== give).sort((a, b) => p.res[a] - p.res[b])[0]; return { give, get, n: Math.round(LOT * priceOf(q, 'sell', give) / priceOf(q, 'buy', get) / 5) * 5 };
}
function away(g, L) { // they go home, and are gone when they are out of sight of the hall
  const E = L.now; if (!E) return; L.now = null; L.gone = [...(L.gone || []), ...people(g, E).map((u) => u.id)]; for (const u of people(g, E)) { u.off = g.time + 25; g.cmdMove([u], E.at.x + (u.guest === 'rider' ? (E.at.x - E.to.x) * 0.5 : 0), E.at.y + (u.guest === 'rider' ? (E.at.y - E.to.y) * 0.5 : 0), false); }
}
function sweep(g, L, all) { const gone = (L.gone || []).map((id) => g.byId.get(id)).filter((u) => u && !u.dead); for (const u of gone) { dress(u); if (all || g.time > u.off || (!u.order && g.time > u.off - 20)) leave(g, u); } L.gone = gone.filter((u) => !u.dead).map((u) => u.id); if (gone.some((u) => u.dead) || all) g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; }); }

// Asked every time the village is. building: is there still quiet time?
export function live(g, K, building) {
  if (K.life === false) return; const V = g.task.village, L = (g.task.life ||= { n: 0, k: 0, done: [], next: FIRST + luck(g, 1) * 60, now: null, swift: 0 });
  if (!building) { if (L.now || (L.gone || []).length) { away(g, L); sweep(g, L, true); } L.swift = 0; return; }
  const E = L.now; if ((L.gone || []).length) sweep(g, L);
  if (E) { for (const u of people(g, E)) dress(u); if (DOES[E.what].each) DOES[E.what].each(g, E); if (g.time >= E.until) away(g, L); return; }
  const left = V.grace - g.time; if (g.time < L.next || L.n >= MOST || left < LAST + 60) return;
  const hall = hallOf(g); if (!hall) return; L.k++;
  const free = Object.keys(DOES).filter((w) => !L.done.includes(w) && left > LAST + STAY[w] && DOES[w].can(g, left)); if (!free.length) { L.next = g.time + 20; return; }
  const what = free[Math.floor(luck(g, L.k + 100) * free.length)], at = spot(g, hall, DOES[what].wide || 22, L.k + 200); if (!at) { L.next = g.time + 15; L.miss = (L.miss || 0) + 1; if (L.miss > 6) L.n = MOST; return; } // a fort with closed gates: nobody comes
  L.now = { what, k: L.k, t: g.time, until: g.time + STAY[what], at, to: door(hall), who: [] }; L.n++; L.done.push(what); L.next = g.time + GAP[0] + luck(g, L.k + 300) * (GAP[1] - GAP[0]);
  DOES[what].start(g, L.now);
}
const now = (g) => (g.task.life && g.task.life.now) || null;
export const lifeActs = (g) => { const E = now(g), D = E && DOES[E.what]; return D && D.acts ? D.acts(g, E) : []; };
export const lifeAct = (g) => { const E = now(g), D = E && DOES[E.what]; if (D && D.act) D.act(g, E); };
export const swift = (g) => (g.task && g.task.life && g.task.life.swift > g.time ? SWIFT : 1); // js/game.js: how much quicker soldiers are trained just now
export const EVENTS = Object.keys(DOES);
