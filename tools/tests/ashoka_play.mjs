// Kalinga played by the computer for looks.cjs and seen.mjs: it builds, gathers beyond the towers and goes in by a southern gate, as tools/tests/kalinga.mjs does
import { AI } from '../../js/ai.js'; import { O as OFF } from '../../js/missions/kit.js'; const O = OFF - 29;
const within = (u) => u.x > O + 72 && u.x < O + 101 && u.y > O + 32 && u.y < O + 61, meet = { x: O + 93, y: O + 74 }, door = { x: O + 93, y: O + 57 };
const play = (g, plan) => {
  if (plan.g !== g) { const diff = g.difficulty; g.difficulty = 'standard'; const a = plan.ai = new AI(g, 0); a.cfg = { ...a.cfg, firstAttack: 1e9, raid: 0, villagers: 16 }; a.command = () => {}; a.train = (b, army, keep, p) => { a.wave = 99; AI.prototype.train.call(a, b, army, keep, p); }; g.difficulty = diff; plan.g = g; plan.s = ''; plan.home = { ...g.map.starts[0] }; }
  for (let i = 0; i < 30; i++) plan.ai.update(1 / 30);
  const army = g.ents.filter((e) => e.owner === 0 && !e.dead && e.kind === 'unit' && e.type !== 'villager' && e.type !== 'ashoka'), A = g.ents.find((e) => e.type === 'ashoka' && !e.dead); if (A && !A.order && Math.hypot(A.x - plan.home.x, A.y - plan.home.y) > 5) g.cmdMove([A], plan.home.x + 1, plan.home.y + 4, false);
  if (Math.round(g.time) % 5) return; const size = army.reduce((s, u) => s + u.def.pop, 0);
  if (!plan.s && size >= (g.task.stand === undefined ? plan.need || 40 : 28) /* at most 60 people: 17 villagers and the king leave room for 42 */) plan.s = 'gather'; else if (plan.s && size < 8) plan.s = '';
  if (plan.s === 'gather') { const away = army.filter((u) => Math.hypot(u.x - meet.x, u.y - meet.y) > 5 + Math.sqrt(army.length) * 1.3); if (away.length <= army.length * 0.15) plan.s = 'storm'; else { const idle = away.filter((u) => !u.order); if (idle.length) g.cmdMove(idle, meet.x, meet.y, true); } }
  if (plan.s === 'storm') { const idle = army.filter((u) => !u.order), inside = idle.filter(within), out = idle.filter((u) => !within(u)); if (out.length) g.cmdMove(out, door.x, door.y, true); const T = g.task, S = T.stand !== undefined && T.stand < 3 && g.mission.rings(g)[0]; // after the three stands the ring is the hall itself, and it has to be attacked
   
    if (S) { // the people of the city stand three times on the way to the hall: gather in the lull, then go to them together
      const wait = !T.up && T.stand > 0, at = wait ? { x: O + 43 + T.breach[0], y: O + 3 + T.breach[1] } : S, far = army.filter((u) => Math.hypot(u.x - at.x, u.y - at.y) > (wait ? 8 : 5) && (!u.order || (u.order.t !== 'attack' && Math.hypot((u.order.x ?? at.x) - at.x, (u.order.y ?? at.y) - at.y) > 6))); if (far.length) g.cmdMove(far, at.x, at.y, true); return;
    }
    const hall = g.ents.find((e) => e.owner === 1 && e.type === 'town' && !e.dead), mil = g.ents.find((e) => e.owner === 1 && ['tower', 'barracks'].includes(e.type) && !e.dead && Math.hypot(e.x - door.x, e.y - door.y) < 8) || hall; if (inside.length && mil) g.cmdAttack(inside, mil); }
};
export const EARLY = { need: 30 }; // marches with thirty
// The battle opens with a village: while it lasts the plan only builds and trains, and nobody marches.
const village = (g, plan, me) => { const V = g.task.village; if (!V) return play(g, plan); const need = plan.need, real = g.time, waits = V.t0 === null; if (waits) plan.need = 1e9; else { g.time = real - V.t0; g.inBattle = true; } try { play(g, plan); } finally { plan.need = need; if (!waits) { g.time = real; g.inBattle = false; } } };
export const GOOD = { kalinga: [{}] }, BAD = {}, PLAY = { kalinga: village };
