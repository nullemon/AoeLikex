// Improvements that can be bought in buildings, once each, for the whole side: what they are, and what they change. Open matches only; the battles of the
// campaign keep their balance. What each rests on is told in docs/improvements.md, the pictures come from tools/blender/gains.py (assets/ui/i_<key>.png).
// An improvement stands in the queue of its building like a soldier. Which ones a side has is in player.known (js/save.js keeps it).

// at: the building; age: from which age on; short: on the button; does: the same in a sentence; desc: a little more, for whoever points at it
export const IMPROVEMENTS = {
  plough: { name: 'Iron Ploughshare', short: '15% more from fields', at: 'storehouse', age: 1, cost: { food: 100, wood: 75 }, time: 30, does: 'Fields give 15% more food', desc: 'An iron tip opens the soil deeper.' },
  axe: { name: 'Iron Axe', short: 'Wood 15% faster', at: 'storehouse', age: 1, cost: { food: 100, stone: 50 }, time: 30, does: 'Wood is cut 15% faster', desc: 'A good edge fells a tree sooner.' },
  cart: { name: 'Two-Ox Cart', short: 'Loads 20% bigger', at: 'storehouse', age: 2, cost: { food: 150, wood: 125 }, time: 40, does: 'Villagers bring home 20% more', desc: 'Two oxen under one yoke draw the load home.' },
  chisels: { name: 'Steel Chisels', short: 'Stone, iron 15% faster', at: 'storehouse', age: 2, cost: { food: 150, wood: 100 }, time: 40, does: 'Stone and iron come 15% faster', desc: 'Hard steel splits rock and ore.' },
  wootz: { name: 'Wootz Blades', short: 'Blades 15% sharper', at: 'barracks', age: 2, cost: { food: 150, iron: 125 }, time: 45, does: 'Foot soldiers strike 15% harder', desc: 'Swords and spears of wootz, the hard Indian steel that was famous in many countries.' },
  coat: { name: 'Quilted Coats', short: 'On foot 15% tougher', at: 'barracks', age: 3, cost: { food: 200, wood: 100 }, time: 50, does: 'Foot soldiers and archers have 15% more health', desc: 'Thick stitched cotton stops many a cut.' },
  strings: { name: 'Stronger Bow Strings', short: 'Arrows 15% harder', at: 'range', age: 2, cost: { food: 125, wood: 125 }, time: 45, does: 'Arrows of soldiers hit 15% harder', desc: 'Well twisted strings, for all soldiers who shoot arrows.' },
  stirrups: { name: 'Stirrups', short: 'Riders 15% harder', at: 'stable', age: 3, cost: { food: 200, iron: 125 }, time: 50, does: 'Horsemen strike 15% harder', desc: 'With his feet held, the rider puts his whole weight behind the blow.' },
  armour: { name: 'Elephant Armour', short: 'Elephants 15% tougher', at: 'elephantpen', age: 3, cost: { food: 250, iron: 150 }, time: 60, does: 'Elephants have 15% more health', desc: 'Plates on brow and trunk protect the elephants.' },
  carriage: { name: 'Stronger Cannon Wheels', short: 'Cannon 10% farther', at: 'elephantpen', age: 4, cost: { wood: 200, iron: 200 }, time: 60, does: 'Cannon shoot 10% farther', desc: 'Strong wheels and a strong frame keep the cannon steady.' },
};
for (const k in IMPROVEMENTS) IMPROVEMENTS[k].pop = 0;

const has = (p, k) => !!(p && p.known && p.known.includes(k)), foot = (d) => d.cls === 'inf' || d.cls === 'archer';
export const fieldFood = (p, food) => (has(p, 'plough') ? Math.round(food * 1.15) : food);
export const pace = (p, res) => ((res === 'wood' && has(p, 'axe')) || ((res === 'stone' || res === 'iron') && has(p, 'chisels')) ? 1.15 : 1);
export const load = (p, n) => (has(p, 'cart') ? Math.round(n * 1.2) : n);
// How much harder a soldier of this side hits; buildings and the hunting bow have no class and stay as they are.
export function force(p, def) {
  if (!def.cls || def.cls === 'villager') return 1;
  if (def.projectile === 'arrow') return has(p, 'strings') ? 1.15 : 1;
  return (def.cls === 'inf' && has(p, 'wootz')) || (def.cls === 'cav' && has(p, 'stirrups')) ? 1.15 : 1;
}
export const health = (p, def) => ((foot(def) && has(p, 'coat')) || (def.cls === 'elephant' && has(p, 'armour')) ? 1.15 : 1);
export const range = (p, def) => def.range * (def.cls === 'gun' && has(p, 'carriage') ? 1.1 : 1);

// What building b offers now: not in a battle of the campaign, not twice, and not while it is being made somewhere.
export function offers(game, b) {
  if (game.mission || !b.built) return [];
  const p = game.players[b.owner], under = (k) => game.ents.some((e) => e.kind === 'building' && e.owner === b.owner && !e.dead && e.queue.some((q) => q.type === k));
  return Object.keys(IMPROVEMENTS).filter((k) => IMPROVEMENTS[k].at === b.type && IMPROVEMENTS[k].age <= p.age && !has(p, k) && !under(k));
}
// It is finished: from now on it holds for everybody of this side, also for those who are already there or stand inside a building.
export function learn(game, owner, k) {
  const p = game.players[owner]; if (has(p, k)) return;
  const all = game.ents.flatMap((e) => (e.owner !== owner || e.dead ? [] : e.kind === 'unit' ? [e] : e.guests || [])), was = all.map((u) => health(p, u.def));
  (p.known ||= []).push(k);
  all.forEach((u, n) => { const up = health(p, u.def) / was[n]; if (up !== 1) { u.maxHp = Math.round(u.maxHp * up); u.hp *= up; } });
  if (k === 'plough') for (const e of game.ents) if (e.kind === 'building' && e.owner === owner && e.def.food && !e.dead) e.amount = fieldFood(p, e.amount);
  game.events.push({ type: 'learned', owner, what: k });
}

// The rival: what it would buy next with what it can spare. n: how many soldiers of each class it has; blds: its buildings
const FOR = { wootz: ['inf', 5], coat: ['inf', 8], strings: ['archer', 4], stirrups: ['cav', 4], armour: ['elephant', 2], carriage: ['gun', 2] };
export function wish(game, blds, army, spare) {
  const n = {}; for (const u of army) { const c = u.def.projectile === 'arrow' ? 'archer' : u.def.cls; n[c] = (n[c] || 0) + 1; if (c !== u.def.cls) n[u.def.cls] = (n[u.def.cls] || 0) + 1; }
  const fields = blds.filter((b) => b.type === 'farm' && b.built).length; let best = null;
  for (const b of blds) if (b.built && !b.queue.length) for (const k of offers(game, b)) {
    if (k === 'plough' ? fields < 3 : FOR[k] && (n[FOR[k][0]] || 0) < FOR[k][1]) continue;
    if (Object.entries(IMPROVEMENTS[k].cost).every(([r, c]) => spare(r) >= c)) { if (!best || IMPROVEMENTS[k].age < IMPROVEMENTS[best.k].age) best = { b, k }; }
  }
  return best;
}
