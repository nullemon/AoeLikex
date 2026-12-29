// TURNS OF THE WAR. The war for the camps (js/missions/goon.js) was the same in every battle for half an hour. So the country does something in between, now and then, and in every battle in another order:
//   carts     a train with stores goes from one camp of the enemy to another: whoever reaches the carts has the goods (nobody strikes them, and the oxen run off unhurt)
//   people    families of the country flee to the village with a few of the enemy behind them: whoever arrives stays and works
//   captain   one of his captains stands in the field with a small troop: when he is beaten, the next attack comes much later
//   gate      the keepers of one camp are tired of the war: for some minutes its towers are silent and its gate hardly holds
// Each is a chance and never a duty: whoever does nothing loses nothing by it. Not while the village is under attack, one at a time, each once.
//   turns(g, S, h, P)   once a second, from war(); h: the player's hall. S.turn: what goes on, in plain figures (it is saved with the match). A unit of a turn carries `turn` and counts for no camp and no attack.
//   turnLine(g, S)      its line among the goals
import { put, say, leave, clock, soldiers } from './kit.js';

const FIRST = 330, PAUSE = 270, FIELD = 99, WAIT = { carts: 420, people: 240, captain: 240, gate: 240 }, LOAD = 90, GOODS = { food: 350, iron: 200 };
const ALL = ['carts', 'people', 'captain', 'gate'], far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const order = (g) => { let n = 0; for (const c of g.mission.id) n = (n * 31 + c.charCodeAt(0)) >>> 0; const list = [...ALL], out = []; while (list.length) { out.push(list.splice(n % list.length, 1)[0]); n = Math.floor(n / 7) + 5; } return out; };
const SIDES = ['east', 'south-east', 'south', 'south-west', 'west', 'north-west', 'north', 'north-east'], side = (p, h) => SIDES[(Math.round(Math.atan2(p.x - h.x + p.y - h.y, (p.x - h.x) - (p.y - h.y)) / (Math.PI / 4)) + 8) % 8]; // as the small map shows it
const strong = (g) => soldiers(g, 0).filter((u) => !u.def.hero && !u.def.unarmed && !u.def.boat).length;
const own = (g, T) => T.ids.map((id) => g.byId.get(id)).filter((u) => u && !u.dead && !u.fled);
const way = (g, a, b) => { g.map.findPath(a.x, a.y, { x: b.x, y: b.y }, 0); return g.map.reached; };
const land = (g, at) => g.events.push({ type: 'land', x: at.x, y: at.y });
const troop = (g, kinds, at, n) => { const all = []; for (let k = 0; k < n; k++) all.push(...put(g, kinds[k % kinds.length], 1, at.x, at.y, 1, 5)); for (const u of all) { u.turn = 1; u.post = { x: u.x, y: u.y }; } return all; };
const door = (g, h) => { const p = g.map.nearestPassable(Math.floor(h.x), Math.floor(h.y + (h.h || h.size || 4) / 2 + 2)); return p ? { x: p[0] + 0.5, y: p[1] + 0.5 } : null; };
// Open ground so many steps from the hall, away from his camps, with a way to the village. want: near this point if possible.
function ground(g, h, [least, most], camps, apart, want) {
  const to = door(g, h), all = []; if (!to) return null;
  for (let r = least; r <= most; r += 5) for (let k = 0; k < 16; k++) {
    const x = Math.round(h.x + Math.cos(k * Math.PI / 8) * r), y = Math.round(h.y + Math.sin(k * Math.PI / 8) * r); if (x < 5 || y < 5 || x > g.map.size - 6 || y > g.map.size - 6 || !g.map.passable(x, y)) continue;
    const c = { x: x + 0.5, y: y + 0.5 }; if (camps.some((q) => far(q.at, c) < apart)) continue;
    let free = 0; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) if (g.map.passable(x + i, y + j)) free++; if (free < 18) continue;
    all.push([want ? far(c, want) : (k * 7 + g.mission.id.length * 3) % 16 + r / 10, c]);
  }
  all.sort((a, b) => a[0] - b[0]); for (const [, c] of all.slice(0, 5)) if (way(g, c, to)) return c; return null;
}

const START = {
  carts(g, S, h, camps) {
    const to = camps[0], last = camps[camps.length - 1].at, road = far(last, to.at) >= 44, from = road ? last : ground(g, h, [45, 70], camps, 24, { x: 2 * to.at.x - h.x, y: 2 * to.at.y - h.y }); if (!from) return null;
    const L = far(from, to.at) || 1, p = road ? g.map.nearestPassable(Math.floor(from.x + (to.at.x - from.x) / L * 22), Math.floor(from.y + (to.at.y - from.y) / L * 22), 10) : [Math.floor(from.x), Math.floor(from.y)]; if (!p) return null;
    const at = { x: p[0] + 0.5, y: p[1] + 0.5 }; if (far(at, to.at) < 18 || !way(g, at, to.at)) return null;
    const carts = put(g, 'caravan', 1, at.x, at.y, 3, 3), men = troop(g, S.men, at, Math.min(12, 4 + Math.round(strong(g) * 0.1))); if (!carts.length) return null; for (const u of carts) { u.turn = 1; u.known = 1; }
    say(g, `The scouts have seen ${carts.length} carts of the enemy in the ${side(at, h)}, full of food and gold. They set out for ${to.name} in ${clock(LOAD)}. Take them with fast soldiers: right-click a cart!`, false, at); land(g, at);
    return { ids: men.map((u) => u.id), carts: carts.map((u) => u.id), go: g.time + LOAD, to: { x: to.at.x, y: to.at.y }, had: 0 };
  },
  people(g, S, h, camps) {
    const at = ground(g, h, [42, 60], camps, 22), to = door(g, h); if (!at || !to) return null;
    const folk = put(g, 'villager', 0, at.x, at.y, g.difficulty === 'easy' ? 6 : 5, 3); if (!folk.length) return null; g.cmdMove(folk, to.x, to.y + 1, false);
    const L = far(at, h) || 1, b = g.map.nearestPassable(Math.floor(at.x + (at.x - h.x) / L * 11), Math.floor(at.y + (at.y - h.y) / L * 11), 8), men = b ? troop(g, S.men, { x: b[0] + 0.5, y: b[1] + 0.5 }, Math.min(9, 3 + Math.round(strong(g) * 0.08))) : [];
    if (men.length) g.cmdMove(men, to.x, to.y, true);
    say(g, `${folk.length} people of the country flee to your village from the ${side(at, h)}, and men of the enemy are behind them. Send soldiers to meet them! Whoever arrives stays and works for you.`, true, at); land(g, at);
    return { ids: men.map((u) => u.id), folk: folk.map((u) => u.id), all: folk.length };
  },
  captain(g, S, h, camps) {
    const c = camps[0].at, at = ground(g, h, [26, 46], camps, 17, { x: (h.x + c.x) / 2, y: (h.y + c.y) / 2 }); if (!at) return null;
    const men = troop(g, S.men, at, Math.min(16, 5 + Math.round(strong(g) * 0.14))), [a] = troop(g, S.riders.length ? S.riders : S.men, at, 1); if (!a) return null; a.maxHp = Math.round(a.maxHp * 2.5); a.hp = a.maxHp; a.known = 1; a.firm = 1;
    say(g, `A captain of the enemy has pitched his flag in the open field, in the ${side(at, h)}, and calls your army to battle. Beat him within ${clock(WAIT.captain)}, and the next attack on the village comes much later.`, false, at); land(g, at);
    return { ids: men.map((u) => u.id), captain: a.id, at };
  },
  gate(g, S, h, camps) {
    if (strong(g) < 12) return null; const C = camps.find((c) => arms(g, c).length); if (!C) return null;
    say(g, `The keepers of ${C.name} are tired of the war. For ${clock(WAIT.gate)} its towers do not shoot, and its gate is hardly barred. If you want to break this camp, go now!`, false, C.at); land(g, C.at);
    return { ids: [], base: C.base, at: { x: C.at.x, y: C.at.y }, name: C.name };
  },
};
const arms = (g, C) => g.active.filter((b) => b.kind === 'building' && b.owner === 1 && !b.dead && !b.fled && (b.type === 'tower' || b.def.door) && far(b, C.at) < 26);

// What happens while it lasts. True: it is over.
const RUN = {
  carts(g, S, T) {
    const list = T.carts.map((id) => g.byId.get(id)).filter((u) => u && !u.dead); if (g.time > T.go) for (const u of list) if (!u.order) g.cmdMove([u], T.to.x, T.to.y, false);
    for (const u of list) {
      let by = null; g.forUnitsNear(u.x, u.y, 1.9, (v) => { if (!v.dead && !v.fled && !v.housed && v.owner === 0 && v.def.atk > 0 && v.def.cls !== 'villager' && Math.hypot(v.x - u.x, v.y - u.y) < 1.9) by = v; });
      if (by) { T.had++; gone(g, u, true); for (const r in GOODS) { g.players[0].res[r] += GOODS[r]; } g.events.push({ type: 'caravan', x: u.x, y: u.y, n: GOODS.iron }); say(g, `Cart ${T.had} is yours: ${GOODS.food} food and ${GOODS.iron} gold. The oxen ran off unhurt.`, false, u); } else if (far(u, T.to) < 8) gone(g, u);
    }
    const men = own(g, T), left = list.filter((u) => !u.dead); if (left[0]) { const idle = men.filter((u) => !u.order && far(u, left[0]) > 5); for (const u of men) u.post = { x: left[0].x, y: left[0].y }; if (idle.length) g.cmdMove(idle, left[0].x, left[0].y, true); return false; }
    if (!T.had) say(g, 'The carts have reached the camp of the enemy.'); return true;
  },
  people(g, S, T, h) {
    const list = T.folk.map((id) => g.byId.get(id)).filter((u) => u && !u.dead), safe = list.filter((u) => far(u, h) < 12), men = own(g, T); T.safe = safe.length;
    const on = list.filter((u) => far(u, h) >= 12 && !u.order && !u.housed), to = on.length && door(g, h); if (to) g.cmdMove(on, to.x, to.y + 1, false);
    if (men.length && !men.some((u) => list.some((v) => far(u, v) < 30))) for (const u of men) { u.fled = true; u.order = null; }
    if (list.length && safe.length < list.length) return false;
    say(g, list.length ? `${list.length === T.all ? 'All' : list.length} ${list.length === 1 ? 'of the people has' : 'of the people have'} reached the village. They stay and work for you.` : 'None of the people reached the village.', !list.length, h); return true;
  },
  captain(g, S, T, h, P) {
    const a = g.byId.get(T.captain); if (a && !a.dead && !a.fled) return false;
    S.next = Math.max(S.next, g.time) + P.gap; say(g, `The captain is beaten! Without him the enemy has to gather his men again: the next attack comes in ${clock(S.next - g.time)}.`, false, T.at); return true;
  },
  gate(g, S, T) {
    const C = S.camps.find((c) => c.base === T.base); if (!C || C.fell) return true;
    for (const b of arms(g, C)) if (b.def.door) { if (!T.open) b.hp = Math.min(b.hp, Math.ceil(b.maxHp * 0.1)); } else b.cooldown = Math.max(b.cooldown || 0, 2.5); T.open = 1; return false;
  },
};
const LATE = { captain: 'The captain has waited long enough. He marches back to his camp.', gate: 'New keepers stand on the towers of the enemy, and the gate is barred again.' };
function gone(g, u, run) { if (run) g.events.push({ type: 'unhitch', x: u.x, y: u.y, dir: u.dir }); leave(g, u); }

export function turns(g, S, h, P) {
  const Q = S.turn ||= { n: 0, next: S.t + FIRST, now: null }, T = Q.now;
  if (T) {
    const late = g.time > T.t + WAIT[T.kind], end = !h || RUN[T.kind](g, S, T, h, P); if (!end && !late) return;
    if (!end && LATE[T.kind]) say(g, LATE[T.kind]);
    for (const u of own(g, T)) { u.fled = true; u.order = null; u.path = null; } // whoever is left of the troop goes home to his camp (rout in js/missions/goon.js)
    for (const id of [T.captain, ...(T.carts || [])]) { const u = id && g.byId.get(id); if (u && !u.dead) { if (u.def.caravan) gone(g, u); else { u.fled = true; u.order = null; u.path = null; } } }
    Q.now = null; Q.next = g.time + PAUSE; return;
  }
  if (!h || Q.n >= ALL.length || g.time < Q.next) return; Q.next = g.time + 10;
  const camps = S.camps.filter((c) => !c.fell && c.base !== FIELD).sort((a, b) => far(a.at, h) - far(b.at, h)); if (!camps.length || S.second || S.next - g.time < 45 || S.wave < 1) return;
  if (g.active.some((u) => u.owner === 1 && u.kind === 'unit' && u.sent && !u.dead && !u.fled && far(u, h) < 40)) return; // the village comes first
  const kind = order(g)[Q.n++], made = START[kind](g, S, h, camps); if (made) Q.now = { kind, t: g.time, ...made };
}
export function turnLine(g, S) {
  const T = S.turn && S.turn.now; if (!T) return null; const left = clock(Math.max(0, T.t + WAIT[T.kind] - g.time));
  if (T.kind === 'carts') { const n = T.carts.filter((id) => { const u = g.byId.get(id); return u && !u.dead; }).length; return g.time < T.go ? `Carts of the enemy set out in ${clock(T.go - g.time)}: take them` : `Carts of the enemy on the road: ${n}`; }
  if (T.kind === 'people') return { text: `Protect the people who flee to you: ${T.safe || 0} of ${T.all} are here`, bad: true };
  if (T.kind === 'captain') return `Beat their captain in the open field: ${left}`;
  return `The towers of ${T.name} are silent: ${left}`;
}
