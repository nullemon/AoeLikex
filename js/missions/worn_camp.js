// A CAMP UNDER ATTACK GETS WEAKER, AND ONE SEES IT. Only in battles that say so: village: { camp: { weakens: 1 } } (today the Hydaspes). js/missions/foecamp.js and goon.js ask here.
// As soon as six soldiers of the player fight in the camp, nobody is trained there any more, and whoever falls is not replaced: cap, the most men it can have, goes down with every one. When nobody
// has fought there for some time the camp finds new men again, one after the other, slowly. Whoever comes to its help comes out of another camp and is missing there, and troops that were out in the country come back in ever smaller numbers.
// It is seen in the goals (so many of so many are left), in the news, and in the camp: its tents are hit one after the other and burn.
// Fields of a camp's notes: held: when somebody last fought there; had: how many men it had when that began; cap; step: how often it has been told; slow: seconds since the last new man
import { say, hallName, roofOf } from './kit.js';

const NEAR = 24, QUIET = 45, AFTER = { easy: 100, standard: 75, hard: 60 }; // steps from the camp; seconds without a blow until the attack is over; seconds until the camp can hold one man more again
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), big = (s) => s[0].toUpperCase() + s.slice(1), nameOf = (C) => C.name || 'the camp of the enemy';
export const weakens = (g) => !!(g.mission && g.mission.village && g.mission.village.camp && g.mission.village.camp.weakens);
export const held = (g, C) => C.held !== undefined && g.time - C.held < QUIET;
export const SMALLER = [1.2, 0.95, 0.65, 0.4]; // the troops that come back in the first battle: each has so many times the usual number
export const room = (C) => C.cap ?? 1e9; // so many men, and not more

// Once a second for every such camp. men: its soldiers. base: the number its people and houses carry.
export function press(g, C, men, base) {
  if (!weakens(g)) return; const hall = g.byId.get(C.hall); if (!hall || hall.dead) return;
  const hit = (e) => g.time - (e.lastHit ?? -99) < 4, close = g.active.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && !e.fled && !e.housed && e.type !== 'villager' && !e.def.unarmed && far(e, C.at) < NEAR).length;
  if (close > 5 && (hit(hall) || men.some((u) => hit(u) && far(u, C.at) < NEAR))) {
    if (!held(g, C)) { C.had = Math.max(men.length, 1); C.cap = Math.min(room(C), men.length); C.step = 0; if (!g.task.wornTold) { g.task.wornTold = 1; say(g, `${big(nameOf(C))} is under attack. While you fight there it finds no new men: every man who falls is missing for good.`, false, C.at); } }
    C.held = g.time; C.slow = 0;
  }
  if (C.held === undefined) return;
  if (held(g, C)) {
    C.cap = Math.min(C.cap, men.length); const lost = 1 - C.cap / C.had, step = lost >= 0.99 ? 3 : lost >= 0.66 ? 2 : lost >= 0.33 ? 1 : 0;
    if (step > C.step) { C.step = step; burn(g, C, base); if (C.had > 2 && step !== 2) say(g, step === 3 ? `Nobody of the guard is left in ${nameOf(C)}. Strike the ${roofOf(g, C)}!` : `${big(nameOf(C))} grows weaker: ${C.cap} of ${C.had} men are left, and a tent is burning.`, false, C.at); }
  } else if ((C.slow = (C.slow || 0) + 1) >= (AFTER[g.difficulty] || 75)) { C.slow = 0; C.cap++; if (!g.task.wornBack) { g.task.wornBack = 1; say(g, `Nobody attacks ${nameOf(C)} any more, and it finds new men again. It takes them a long time.`, false, C.at); } }
}
// One more tent of the camp is hit: it burns, and stands there hurt for all to see.
function burn(g, C, base) {
  const b = g.ents.filter((e) => e.kind === 'building' && e.owner === 1 && !e.dead && !e.fled && e.type === 'house' && (e.base === base || far(e, C.at) < 16) && e.hp > e.maxHp * 0.5).sort((a, d) => far(a, C.at) - far(d, C.at))[0];
  if (b) { b.hp = Math.round(b.maxHp * 0.36); b.lastHit = g.time; }
}
// The line of the goals. all: its men now.
export function lineOf(g, C, all) {
  const b = g.byId.get(C.hall); if (!b || b.dead) return null; const house = `${hallName(b)} ${Math.ceil(b.hp / b.maxHp * 100)}%`;
  const bows = !all && g.active.some((e) => e.kind === 'building' && e.owner === 1 && !e.dead && !e.fled && e.type === 'tower' && e.built && far(e, b) < 14);
  return held(g, C) ? `${big(nameOf(C))} under attack: ${house}, ${all} of ${Math.max(all, C.had)} men left${C.more > 0 ? `, ${C.more} small troop${C.more > 1 ? 's' : ''} still on the way` : ''}` : `${big(nameOf(C))}: ${house}, ${bows ? 'no men, but its tower still shoots' : `${all} men`}`;
}
// Men who help a camp come out of another one. Gives those who go: half of its guard at the most.
export function lend(g, from, n) {
  const men = g.active.filter((e) => e.base === from.base && e.kind === 'unit' && !e.dead && !e.fled && e.type !== 'villager' && !e.def.hero && !e.def.unarmed && !e.machine), go = men.slice(0, Math.min(n, Math.floor(men.length / 2)));
  if (go.length) from.cap = Math.min(room(from), men.length - go.length); return go;
}
