// HOW THE COMPUTER LEADS ITS TROOPS in a match (js/ai.js asks once in every turn of its thinking; the battles of the campaigns have their own leading and never come here).
// It gives orders that every player could give, and it knows no more than its own men see. Nobody of it becomes stronger by this, and no more men come:
//   together(): the first of an army wait for the slow ones on the road, above all for the cannon;       hopeless(): an army that is clearly too weak goes home;
//   answer(): somebody rides or runs against archers who shoot and whom nobody troubles;                 cover(): those beside a cannon strike whoever comes at it;
//   yielding(): an archer who is run at takes a few steps back between two shots (Medium and Hard), a few times, and then stands;
//   wary(): one, two or three men alone do not run at a tower or a hall that shoots.
import { climb } from './highground.js';
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const mid = (all) => ({ x: all.reduce((n, u) => n + u.x, 0) / all.length, y: all.reduce((n, u) => n + u.y, 0) / all.length });
const FEW = 4, WAIT = { easy: 40, standard: 70, hard: 90 }, SENDS = { easy: 1, standard: 2, hard: 3 }; // so many together dare to go near a tower; seconds an army waits for its slow ones on one march; so many it sends against archers at a time
const YIELDS = { standard: 1, hard: 3 }, PAUSE = 5, SEES = 5, CALM = 20; // so often one archer steps back in a fight, with so many seconds between; it begins anew when nobody has pressed him for so many seconds
const strikes = (u) => !u.def.projectile && u.def.cls !== 'elephant' && u.def.cls !== 'gun';
const free = (u) => !u.order || u.order.t === 'amove' || u.order.t === 'wait' || u.order.auto;
const seen = (ai, u, r) => { const g = ai.g, out = []; g.forUnitsNear(u.x, u.y, r, (v) => { if (g.foe(v.owner, ai.owner) && !v.dead && !v.fled && !v.housed && far(u, v) <= r) out.push(v); }); return out; };
const shooting = (ai) => ai.g.active.filter((b) => b.kind === 'building' && b.built && !b.dead && b.def.atk && b.def.range && ai.mem[b.id] && ai.g.foe(b.owner, ai.owner)); // mem: seen by its own people
const under = (b, u, more = 0) => far(b, u) < b.def.range + (b.size || 2) / 2 + more;

// Clearly too weak: those who stand against it, with the halls and towers that reach it, are worth more than twice as much.
export function hopeless(ai, wave) {
  if (ai.g.mission || ai.final || ai.target() || wave.length < 2) return false;
  const c = mid(wave), here = wave.filter((u) => far(u, c) < 13); if (here.length < wave.length * 0.6) return false;
  const foes = seen(ai, c, 12).filter((v) => v.def.cls !== 'villager'), walls = shooting(ai).filter((b) => here.some((u) => under(b, u, 1))).length; if (foes.length < 3) return false;
  return ai.power(foes) + walls * 45 > ai.power(here) * 2.2;
}
function together(ai, wave, goal) {
  const g = ai.g; if (ai.final || ai.phase !== 'assault' || wave.length < 4 || ai.target()) return; if (ai.marched !== ai.lastAttack) { ai.marched = ai.lastAttack; ai.waited = 0; }
  if (ai.waited > (WAIT[g.difficulty] || 70)) return; const d = wave.map((u) => far(u, goal)).sort((a, b) => a - b), rear = d[Math.floor(d.length * 0.8)]; if (d[0] < 24) return; // at the town: now nobody waits any more
  const first = wave.filter((u) => far(u, goal) < rear - 7 && free(u) && !seen(ai, u, 10).length); if (!first.length) return;
  ai.waited += ai.cfg.think; for (const u of first) { u.path = null; u.order = { t: 'wait', left: ai.cfg.think + 0.2 }; }
}
function answer(ai, men, towers) {
  const g = ai.g, hit = men.filter((u) => u.lastHit !== undefined && g.time - u.lastHit < 3); if (!hit.length) return; let n = SENDS[g.difficulty] || 2;
  const busy = new Set(men.filter((u) => u.order && u.order.t === 'attack').map((u) => u.order.id)), archers = new Set(); for (const u of hit) for (const v of seen(ai, u, 9)) if (v.def.projectile && !v.def.boat && v.def.cls !== 'elephant' && far(u, v) < v.def.range + 1) archers.add(v);
  for (const v of [...archers].sort((a, b) => (b.def.near || 0) - (a.def.near || 0))) { // stone throwers and cannon first: whoever stands beside them is safe from them
    if (n <= 0) return; if (busy.has(v.id) || men.some((u) => far(u, v) < 1.8 && !(v.def.near && !strikes(u)))) continue; const near = men.filter((u) => far(u, v) < 14); if (near.length < FEW && towers.some((b) => under(b, v, 1))) continue;
    const best = near.filter((u) => strikes(u) && free(u) && !seen(ai, u, 1.6).length).sort((a, b) => far(a, v) - (a.def.cls === 'cav' ? 6 : 0) - far(b, v) + (b.def.cls === 'cav' ? 6 : 0))[0]; if (best) { g.cmdAttack([best], v); n--; }
  }
}
function cover(ai, men) {
  for (const c of men) if (c.def.cls === 'gun') { const foe = seen(ai, c, 6).filter((v) => !v.def.projectile && v.def.cls !== 'villager').sort((a, b) => far(a, c) - far(b, c))[0]; if (!foe) continue;
    const by = men.filter((u) => u.def.cls !== 'gun' && far(u, c) < 11 && free(u)).sort((a, b) => far(a, foe) - far(b, foe)).slice(0, 3); if (by.length) ai.g.cmdAttack(by, foe); }
}
function yielding(ai, men) {
  const g = ai.g, most = YIELDS[g.difficulty]; if (!most) return;
  for (const u of men) {
    if (u.def.cls !== 'archer' || !u.def.projectile || u.def.near || u.swing || u.give || u.def.speed <= 0 || !u.order || u.order.t !== 'attack' || !(u.cooldown > 0.7)) continue; // only while he draws the next arrow: no shot is lost by it
    const foe = seen(ai, u, SEES).filter((v) => strikes(v) && v.def.cls !== 'villager' && v.def.speed < u.def.speed * 1.3).sort((a, b) => far(a, u) - far(b, u))[0]; if (!foe) continue; // from riders nobody gets away on foot
    if (u.gave && g.time - u.gave.t > CALM) u.gave = null; if (u.gave && u.gave.n >= most) { u.gave.t = g.time; continue; } // enough: now he stands
    if ((u.gave && (g.time - u.gave.t < PAUSE || u.blow < u.gave.blow + 2)) || (foe.def.cls === 'inf' && far(foe, u) < 2)) continue; // never twice in a row; and when the man on foot with his shield is close it is too late
    const away = Math.atan2(u.y - foe.y, u.x - foe.x);
    for (const k of [0, 0.6, -0.6, 1.1, -1.1]) { const x = u.x + Math.cos(away + k) * 2.4, y = u.y + Math.sin(away + k) * 2.4; if (!g.map.passableAt(x, y) || !g.map.lineClear(u.x, u.y, x, y) || seen(ai, { x, y }, 1.6).length) continue;
      g.pathTo(u, { x, y }); if (u.path) { u.give = { x, y, till: g.time + 1.6 }; u.gave = { n: (u.gave ? u.gave.n : 0) + 1, t: g.time, blow: u.blow || 0 }; } break; }
  }
}
function wary(ai, men, wave, towers, home) {
  const g = ai.g; if (!towers.length) return; const c = wave.length >= FEW ? mid(wave) : null;
  for (const u of men) {
    if (u.def.cls === 'gun' || (u.order && u.order.t === 'move')) continue; const b = towers.find((q) => under(q, u, 1.5)); if (!b || men.filter((v) => far(v, u) < 9).length >= (ai.attackers.has(u.id) ? Math.min(FEW, Math.ceil(wave.length * 0.5)) : FEW)) continue; // a small troop is an army too
    const to = c && ai.attackers.has(u.id) && !towers.some((q) => under(q, c, 3)) ? c : home; g.cmdMove([u], to.x, to.y, false);
  }
}
// army: all its soldiers; wave: those who are on the march or in the enemy's town; goal: the enemy's hall; home: where its own men stand.
export function wits(ai, army, wave, goal, home) {
  if (ai.g.mission) return; const towers = shooting(ai).filter((b) => army.some((u) => under(b, u, 8)));
  together(ai, wave, goal); answer(ai, army, towers); cover(ai, army); yielding(ai, army); climb(ai, army); if (!ai.final) wary(ai, army, wave, towers, home);
}
