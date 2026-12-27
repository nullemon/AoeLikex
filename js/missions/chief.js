// THE LEADER WHO MUST BE KEPT SAFE: one rule for all battles. The battle says with hero() (js/missions/kit.js) with whom it is lost; Game.ruler() asks for it. The list of the player's choice
// (js/input.js) keeps such a leader out of every order to a troop; here stands what happens when the leader has gone into a house, and when nobody is left who could stand before the leader.
import { nameOf } from '../data.js';

const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const HOLDS = { easy: 260, standard: 190, hard: 120 }; // so many seconds a whole house at least stands against any number of enemies while the leader is inside: the people hold the doors
const LONE = 15, STILL = 14, BAND = 10; // how near nobody of the player's may stand, and for how many seconds no blow may have fallen, before the enemies beside the leader go for the leader; how many of them
// Who it is while the village is still being built, before the battle has said it. Those of whom another one is the first in some battle stand with their battles.
const TOP = new Set(['porus', 'chandragupta', 'chandraguptaking', 'ashoka', 'samudragupta', 'pulakeshin', 'naiki', 'prithviraj', 'hammira', 'krishnadevaraya', 'krishnadevarayafoot', 'sanga', 'durgavati', 'pratap', 'shivaji', 'shivajirides', 'shivajiraja', 'firangoji',
  'prataprao', 'bajirao', 'chandbibi', 'suhail', 'aliquli', 'akbar', 'mansingh', 'murad']), MORE = { hinduvat: ['muhammadshah', 'virama'], dewair: ['amarsingh'], salher: ['moropant'] }, NOT = { dindori: ['prataprao'] }; // NOT: rides with the leader there, and the battle goes on without him
export const chiefs = (g) => g.ents.filter((u) => u.kind === 'unit' && u.owner === 0 && !u.dead && u.def.hero && !(NOT[g.mission.id] || []).includes(u.type) && (TOP.has(u.type) || (MORE[g.mission.id] || []).includes(u.type)));

export const within = (g, b) => (b.guests && b.owner === 0 && g.mission ? b.guests.find((u) => !u.dead && g.ruler(u)) : null) || null; // the leader inside this house
const called = (g, u) => ((g.task.leaders || []).find((l) => l.id === u.id) || { name: u.def.name }).name;
const named = (b) => (b.type === 'house' ? 'house' : nameOf(b.type, b.style));
const say = (g, text, bad, at) => g.events.push({ type: 'say', text, bad, x: at.x, y: at.y });

// How much of a blow a house takes in which the leader is: never more than what lets it stand for HOLDS seconds. A little is saved up, so that single blows count in full.
export function doors(g, b, dmg) {
  const u = within(g, b); if (!u) return dmg;
  const rate = b.maxHp / (HOLDS[g.difficulty] || HOLDS.standard), D = b.doors ||= { t: g.time, left: rate * 3, said: 0 };
  D.left = Math.min(rate * 3, D.left + (g.time - D.t) * rate); D.t = g.time; const takes = Math.min(dmg, Math.max(0, D.left)); D.left -= takes;
  const part = (b.hp - takes) / b.maxHp, house = named(b); if (g.time - (D.last ?? g.time) > 45 && part > 0.6) D.said = 0; D.last = g.time;
  if (D.said < 1) { D.said = 1; say(g, `Enemies strike at the ${house}, and ${called(g, u)} is inside! Send soldiers.`, true, b); }
  else if (D.said < 2 && part < 0.45) { D.said = 2; say(g, `The ${house} will not stand much longer. Drive them off, or bring ${called(g, u)} out!`, true, b); }
  return takes;
}

const foesNear = (g, p, r) => g.active.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled && !e.housed && e.def.atk > 0 && !e.def.unarmed && far(e, p) < r);
// Where the leader comes out: not at the door among the enemies, but on the side where the fewest of them are.
export function wayOut(g, b, spots) {
  const foes = foesNear(g, b, 16); if (!foes.length) return spots;
  const free = (p) => foes.reduce((m, e) => Math.min(m, Math.hypot(e.x - p[0], e.y - p[1])), 14); return [...spots].sort((p, q) => free(q) - free(p));
}
// The house is down: the leader goes a few steps further from them without being told.
export function fallen(g, b, u) {
  const foes = foesNear(g, b, 16); say(g, `The ${named(b)} has fallen. ${called(g, u)} has come out${foes.length ? ' on the other side' : ''}!`, true, u); if (!foes.length) return;
  const m = { x: foes.reduce((s, e) => s + e.x, 0) / foes.length, y: foes.reduce((s, e) => s + e.y, 0) / foes.length }, a = Math.atan2(u.y - m.y, u.x - m.x);
  for (const r of [12, 9, 6]) for (const d of [0, 0.5, -0.5, 1, -1]) { const x = u.x + Math.cos(a + d) * r, y = u.y + Math.sin(a + d) * r; if (g.map.passableAt(x, y) && g.map.lineClear(u.x, u.y, x, y)) { u.order = { t: 'move', x, y, auto: true }; u.path = null; u.stay = { x, y }; return; } }
}

// Once a second. An army that stands beside a leader whom nobody guards any more does not wait for minutes: it strikes, and the battle finds its end.
export function lone(g) {
  if (g.over || !g.task?.village || g.task.village.t0 === null) return;
  for (const u of g.active) {
    if (u.kind !== 'unit' || u.dead || u.fled || !g.ruler(u)) continue;
    const b = u.housed ? g.byId.get(u.housed) : null, at = b || u, foes = foesNear(g, at, 14);
    const quiet = foes.length > 2 && !g.active.some((e) => e !== u && e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && !e.housed && e.type !== 'villager' && !e.def.unarmed && far(e, at) < LONE) && g.time - Math.max(u.hit0 ?? -99, at.hit0 ?? -99) > 6;
    u.alone = quiet ? (u.alone || 0) + 1 : 0; if (u.alone < STILL) continue; u.alone = STILL - 5;
    g.cmdAttack(foes.sort((p, q) => far(p, at) - far(q, at)).slice(0, BAND), at);
  }
}
