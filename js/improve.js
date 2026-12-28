// Improvements that can be bought in buildings, once each, for the whole side: what they are, and what they change. In the battles of the campaign only the
// player has them, where a village is built: at most FEW, for half as much again (costNow), and the enemy brings more men for it (js/missions/village.js). What each rests on is told in docs/improvements.md, the pictures come from tools/blender/gains.py (assets/ui/i_<key>.png).
// An improvement stands in the queue of its building like a soldier. Which ones a side has is in player.known (js/save.js keeps it).

import { learned } from './tally.js';
import { BUILDINGS } from './data.js';

// at: the building; age: from which age on; short: on the button; does: the same in a sentence; desc: a little more, for whoever points at it
export const IMPROVEMENTS = {
  plough: { name: 'Iron Ploughshare', short: '15% more from fields', at: 'mill', age: 1, cost: { food: 100, wood: 75 }, time: 30, does: 'Fields give 15% more food', desc: 'An iron tip opens the soil deeper.' },
  axe: { name: 'Iron Axe', short: 'Wood 15% faster', at: 'storehouse', age: 1, cost: { food: 100, stone: 50 }, time: 30, does: 'Wood is cut 15% faster', desc: 'A good edge fells a tree sooner.' },
  cart: { name: 'Two-Ox Cart', short: 'Loads 20% bigger', at: 'storehouse', age: 2, cost: { food: 150, wood: 125 }, time: 40, does: 'Villagers bring home 20% more', desc: 'Two oxen under one yoke draw the load home.' },
  chisels: { name: 'Steel Chisels', short: 'Stone, gold 15% faster', at: 'storehouse', age: 2, cost: { food: 150, wood: 100 }, time: 40, does: 'Stone and gold come 15% faster', desc: 'Hard steel splits rock and ore.' },
  wootz: { name: 'Wootz Blades', short: 'Blades 15% sharper', at: 'smithy', was: 'barracks', row: 'blades', age: 2, cost: { food: 150, iron: 125 }, time: 45, does: 'Foot soldiers strike 15% harder', desc: 'Swords and spears of wootz, the hard Indian steel that was famous in many countries.' },
  coat: { name: 'Quilted Coats', short: 'On foot 15% tougher', at: 'smithy', was: 'barracks', row: 'foot', after: 'helmets', age: 3, cost: { food: 200, wood: 100 }, time: 50, does: 'Foot soldiers and archers have 15% more health', desc: 'Thick stitched cotton stops many a cut.' },
  strings: { name: 'Stronger Bow Strings', short: 'Arrows 15% harder', at: 'smithy', was: 'range', row: 'arrows', age: 2, cost: { food: 125, wood: 125 }, time: 45, does: 'Arrows of soldiers hit 15% harder', desc: 'Well twisted strings, for all soldiers who shoot arrows.' },
  stirrups: { name: 'Stirrups', short: 'Riders 15% harder', at: 'smithy', was: 'stable', row: 'horses', after: 'horsecloth', age: 3, cost: { food: 200, iron: 125 }, time: 50, does: 'Horsemen strike 15% harder', desc: 'With his feet held, the rider puts his whole weight behind the blow.' },
  armour: { name: 'Elephant Armour', short: 'Elephants 15% tougher', at: 'elephantpen', age: 3, cost: { food: 250, iron: 150 }, time: 60, does: 'Elephants have 15% more health', desc: 'Plates on brow and trunk protect the elephants.' },
  carriage: { name: 'Stronger Cannon Wheels', short: 'Cannon 10% farther', at: 'siegeyard', age: 4, cost: { wood: 200, iron: 200 }, time: 60, does: 'Cannon shoot 10% farther', desc: 'Strong wheels and a strong frame keep the cannon steady.' },
  // The rows of the Weapon Smithy: blades, arrows, armour on foot, horses, archers' coats, one step in each age (was: where a step stood before there was a smithy, and stands still in the battles of the campaigns;
  // after: the step before it; gives: to whom, and how much more; pic: whose button picture it borrows until its own is drawn, js/standins.js). Only in open matches.
  temper: { name: 'Hardened Edges', short: 'Blades 8% sharper', at: 'smithy', row: 'blades', after: 'wootz', pic: 'wootz', age: 3, gives: { who: 'inf', strike: 0.08 }, cost: { food: 200, iron: 150 }, time: 50, does: 'Foot soldiers strike 8% harder', desc: 'The edge is cooled quickly and the back slowly, so the blade is hard and does not break.' },
  watered: { name: 'Watered Blades', short: 'Blades 8% sharper', at: 'smithy', row: 'blades', after: 'temper', pic: 'wootz', age: 4, gives: { who: 'inf', strike: 0.08 }, cost: { food: 300, iron: 225 }, time: 60, does: 'Foot soldiers strike 8% harder', desc: 'Blades of the best smiths, with a pattern in the steel like running water.' },
  heads: { name: 'Steel Arrow Heads', short: 'Arrows 8% harder', at: 'smithy', row: 'arrows', after: 'strings', pic: 'strings', age: 3, gives: { who: 'arrow', strike: 0.08 }, cost: { wood: 150, iron: 125 }, time: 50, does: 'Arrows of soldiers hit 8% harder', desc: 'The Arthashastra, an old book on statecraft, knows heads that cut, tear and pierce.' },
  narrow: { name: 'Narrow Arrow Heads', short: 'Arrows 8% harder', at: 'smithy', row: 'arrows', after: 'heads', pic: 'strings', age: 4, gives: { who: 'arrow', strike: 0.08 }, cost: { wood: 225, iron: 200 }, time: 60, does: 'Arrows of soldiers hit 8% harder', desc: 'A long thin point finds its way between the rings of mail.' },
  helmets: { name: 'Iron Helmets', short: 'On foot 6% tougher', at: 'smithy', row: 'foot', pic: 'coat', age: 2, gives: { who: 'inf', health: 0.06 }, cost: { food: 125, iron: 75 }, time: 40, does: 'Foot soldiers have 6% more health', desc: 'Covers for head and neck, as the armoury of the Arthashastra keeps them.' },
  footmail: { name: 'Coats of Mail', short: 'On foot 8% tougher', at: 'smithy', row: 'foot', after: 'coat', pic: 'coat', age: 4, gives: { who: 'inf', health: 0.08 }, cost: { food: 300, iron: 200 }, time: 60, does: 'Foot soldiers have 8% more health', desc: 'Thousands of small iron rings, each closed by hand.' },
  horsecloth: { name: 'Quilts for Horses', short: 'Horses 6% tougher', at: 'smithy', row: 'horses', pic: 'coat', age: 2, gives: { who: 'cav', health: 0.06 }, cost: { food: 125, wood: 75 }, time: 40, does: 'Horsemen have 6% more health', desc: 'A thick quilt protects neck and sides of the horse.' },
  horsemail: { name: 'Mail for Horses', short: 'Horses 8% tougher', at: 'smithy', row: 'horses', after: 'stirrups', pic: 'armour', age: 4, gives: { who: 'cav', health: 0.08 }, cost: { food: 300, iron: 225 }, time: 60, does: 'Horsemen have 8% more health', desc: 'Mail over the quilt and a plate for the face protect the horse.' },
  armguards: { name: 'Arm Guards', short: 'Archers 6% tougher', at: 'smithy', row: 'archers', pic: 'coat', age: 2, gives: { who: 'archer', health: 0.06 }, cost: { food: 75, wood: 100 }, time: 40, does: 'Archers have 6% more health', desc: 'Stiff guards for the arm that holds the bow.' },
  scales: { name: 'Light Scale Coats', short: 'Archers 6% tougher', at: 'smithy', row: 'archers', after: 'armguards', pic: 'coat', age: 3, gives: { who: 'archer', health: 0.06 }, cost: { food: 150, iron: 100 }, time: 50, does: 'Archers have 6% more health', desc: 'Small iron scales on cloth, light enough to draw a bow in.' },
  plates: { name: 'Coats with Plates', short: 'Archers 8% tougher', at: 'smithy', row: 'archers', after: 'scales', pic: 'armour', age: 4, gives: { who: 'archer', health: 0.08 }, cost: { food: 250, iron: 175 }, time: 60, does: 'Archers have 8% more health', desc: 'Iron plates on breast and back over a short coat.' },
  // unseen: nobody can buy it before its pictures are there
  beam: { name: 'Falling Beam', short: 'Gates strike back', at: 'gate_x', age: 2, cost: { food: 50, wood: 150 }, time: 40, does: 'A beam falls on enemies at your gates, then it must be raised again', desc: 'The Arthashastra, an old book on statecraft, tells of it.' },
  waterengine: { name: 'Water Engine', short: 'Puts out fires', at: 'town', age: 2, cost: { wood: 150, iron: 75 }, time: 45, does: 'Fires in your buildings are put out when nobody attacks them', desc: 'The Arthashastra, an old book on statecraft, tells of it.' },
  // the last step of the kingdom: from the 200 people of the Shahi Age to 250 (POP_CAP in js/data.js). Houses must still give the room.
  capital: { free: true, /* only where no limit was chosen: js/single.js */ name: 'Great Capital', short: 'Up to 250 people', at: 'town', age: 4, cost: { food: 1500, wood: 1000, stone: 800, iron: 400 }, time: 120, does: 'Your kingdom can hold 250 people', desc: 'Streets, wells and granaries for a great city. Build more houses to fill it.' },
};
for (const k in IMPROVEMENTS) IMPROVEMENTS[k].pop = 0;

import { reach, powderForce, vigour, sturdy } from './vidya.js';

export const has = (p, k) => !!(p && p.known && p.known.includes(k));
const STEPS = Object.entries(IMPROVEMENTS).filter(([, m]) => m.gives), whom = { inf: (d) => d.cls === 'inf', cav: (d) => d.cls === 'cav', archer: (d) => d.cls === 'archer', arrow: (d) => d.projectile === 'arrow' };
// What the later steps of the smithy give this kind of soldier, all together. what: 'strike' or 'health'
const smiths = (p, def, what) => { let k = 1; if (p && p.known) for (const [name, m] of STEPS) if (m.gives[what] && whom[m.gives.who](def) && p.known.includes(name)) k *= 1 + m.gives[what]; return k; };
const foot = (d) => d.cls === 'inf' || d.cls === 'archer';
export const fieldFood = (p, food) => Math.round(food * (has(p, 'plough') ? 1.15 : 1) * ((p && p.field) || 1)); // field: what the level adds (js/levels.js)
export const pace = (p, res) => ((res === 'wood' && has(p, 'axe')) || ((res === 'stone' || res === 'iron') && has(p, 'chisels')) ? 1.15 : 1);
export const load = (p, n) => (has(p, 'cart') ? Math.round(n * 1.2) : n);
// How much harder a soldier of this side hits; buildings and the hunting bow have no class and stay as they are.
export function force(p, def) {
  if (!def.cls || def.cls === 'villager') return 1;
  if (def.projectile === 'arrow') return (has(p, 'strings') ? 1.15 : 1) * smiths(p, def, 'strike');
  return ((def.cls === 'inf' && has(p, 'wootz')) || (def.cls === 'cav' && has(p, 'stirrups')) ? 1.15 : 1) * powderForce(p, def) * smiths(p, def, 'strike');
}
export const health = (p, def) => ((foot(def) && has(p, 'coat')) || (def.cls === 'elephant' && has(p, 'armour')) ? 1.15 : 1) * vigour(p, def) * smiths(p, def, 'health');
export const range = (p, def) => def.range * (def.cls === 'gun' && has(p, 'carriage') ? 1.1 : 1) + reach(p, def);

// The beam over a gate: it falls on up to three enemies who stand at the gate, and is up again after a while (b.beamAt: when).
export const BEAM = { hits: 3, force: 45, far: 1.6, rest: 40 };
export function beam(game, b) {
  if (!has(game.players[b.owner], 'beam') || game.time < (b.beamAt || 0)) return;
  const under = []; game.forUnitsNear(b.x, b.y, BEAM.far + 1, (v) => { if (game.foe(v.owner, b.owner) && !v.dead && !v.fled && Math.hypot(v.x - b.x, v.y - b.y) <= BEAM.far + v.def.radius) under.push(v); });
  if (under.length < 2 && !(under.length && b.lastHit && game.time - b.lastHit < 4)) return; // not for one man who walks past
  b.beamAt = game.time + BEAM.rest;
  for (const v of under.sort((p, q) => Math.hypot(p.x - b.x, p.y - b.y) - Math.hypot(q.x - b.x, q.y - b.y) || p.id - q.id).slice(0, BEAM.hits)) game.damage({ atk: BEAM.force }, b.owner, b, v);
  game.events.push({ type: 'beam', id: b.id, x: b.x, y: b.y });
}
// The water engine: ten seconds after the last blow the fire of a building goes out and the worst is mended. Flames show below 55 %, smoke below 70 %. b.wet: it is at work (js/fortworks.js shows it).
export const WATER = { wait: 10, upTo: 0.72, pace: 0.012 };
export function quench(game, b, dt) {
  if (b.hp >= b.maxHp * WATER.upTo || b.def.line || !has(game.players[b.owner], 'waterengine') || game.time - (b.lastHit ?? -99) < WATER.wait) { b.wet = false; return; }
  b.wet = true; b.hp = Math.min(b.maxHp * WATER.upTo, b.hp + b.maxHp * WATER.pace * dt);
}

// The price now: in a battle of the campaign half as much again.
export const costNow = (game, k) => (game.mission ? Object.fromEntries(Object.entries(IMPROVEMENTS[k].cost).map(([r, n]) => [r, Math.round(n * 0.3) * 5])) : IMPROVEMENTS[k].cost);
export const FEW = 4; const NOT = ['capital', 'beam', 'waterengine']; // these do nothing in a battle of the campaign
export const idleHere = (game, k) => !!game.mission && NOT.includes(k);
const making = (game, owner) => game.ents.reduce((n, e) => n + (e.kind === 'building' && e.owner === owner && !e.dead ? e.queue.filter((q) => IMPROVEMENTS[q.type]).length : 0), 0);
// Where it is bought. Without a smithy (in the battles of the campaigns, and before its pictures are there) the old steps stay in the houses where they were.
export const homeOf = (game, k) => { const m = IMPROVEMENTS[k]; return m.was && (game.mission || BUILDINGS.smithy.unseen) ? m.was : m.at; };
const ROWS_ = ['blades', 'arrows', 'foot', 'horses', 'archers'], turn = (k) => ROWS_.indexOf(IMPROVEMENTS[k].row);
// What building b offers now: in a battle of the campaign only with a village (see above), not twice, and not while it is being made somewhere.
// later: what the next age brings here, for the menu.
export function offers(game, b, later = false) {
  if (!b.built) return []; const p = game.players[b.owner];
  if (game.mission && (later || b.owner !== 0 || b.fled || !(game.task && game.task.village) || (p.known || []).length + making(game, 0) >= FEW)) return [];
  const under = (k) => game.ents.some((e) => e.kind === 'building' && e.owner === b.owner && !e.dead && e.queue.some((q) => q.type === k));
  const ready = (k) => { const q = IMPROVEMENTS[k].after; return !q || b.type !== 'smithy' || IMPROVEMENTS[q].unseen || has(p, q); };
  return Object.keys(IMPROVEMENTS).filter((k) => !IMPROVEMENTS[k].unseen && ready(k) && !(game.mission && NOT.includes(k)) && !(IMPROVEMENTS[k].free && game.rules) && (homeOf(game, k) === b.type || (IMPROVEMENTS[k].at === 'gate_x' && b.def.door)) && (later ? IMPROVEMENTS[k].age === p.age + 1 : IMPROVEMENTS[k].age <= p.age) && !has(p, k) && !under(k)).sort((a, c) => turn(a) - turn(c));
}
// It is finished: from now on it holds for everybody of this side, also for those who are already there or stand inside a building.
export function learn(game, owner, k) {
  const p = game.players[owner]; if (has(p, k)) return;
  const all = game.ents.flatMap((e) => (e.owner !== owner || e.dead ? [] : e.kind === 'unit' ? [e] : (e.guests || []).filter((u) => u.housed === true))), was = all.map((u) => health(p, u.def));
  const walls = game.ents.filter((e) => e.kind === 'building' && e.owner === owner && !e.dead), stood = walls.map((b) => sturdy(p, b.def)); // js/vidya.js: fortification
  (p.known ||= []).push(k);
  walls.forEach((b, n) => { const up = sturdy(p, b.def) / stood[n]; if (up !== 1) { b.maxHp = Math.round(b.maxHp * up); b.hp *= up; } });
  all.forEach((u, n) => { const up = health(p, u.def) / was[n]; if (up !== 1) { u.maxHp = Math.round(u.maxHp * up); u.hp *= up; } });
  if (k === 'capital') game.recomputePopCap(owner);
  if (k === 'plough') for (const e of game.ents) if (e.kind === 'building' && e.owner === owner && e.def.food && !e.dead) e.amount = Math.round(e.amount * 1.15);
  game.events.push({ type: 'learned', owner, what: k }); learned(game, owner, k);
}

// The rival: what it would buy next with what it can spare. n: how many soldiers of each class it has; blds: its buildings
const FOR = { wootz: ['inf', 5], coat: ['inf', 8], strings: ['archer', 4], stirrups: ['cav', 4], armour: ['elephant', 2], carriage: ['gun', 2], temper: ['inf', 6], watered: ['inf', 8], heads: ['archer', 5], narrow: ['archer', 7], helmets: ['inf', 6], footmail: ['inf', 8], horsecloth: ['cav', 5], horsemail: ['cav', 6], armguards: ['archer', 6], scales: ['archer', 7], plates: ['archer', 8] };
export function wish(game, blds, army, spare, steps = true) { // steps: also the later steps of the smithy
  const n = {}; for (const u of army) { const c = u.def.projectile === 'arrow' ? 'archer' : u.def.cls; n[c] = (n[c] || 0) + 1; if (c !== u.def.cls) n[u.def.cls] = (n[u.def.cls] || 0) + 1; }
  const fields = blds.filter((b) => b.type === 'farm' && b.built).length; let best = null;
  for (const b of blds) if (b.built && !b.queue.length) for (const k of offers(game, b)) {
    if (!steps && IMPROVEMENTS[k].gives) continue;
    if (k === 'beam' ? game.time < 700 : k === 'waterengine' ? !blds.some((e) => e.hp < e.maxHp * 0.7) : k === 'capital' ? game.players[b.owner].popCap < game.popMostOf(b.owner) - 5 : k === 'plough' ? fields < 3 : FOR[k] && (n[FOR[k][0]] || 0) < FOR[k][1]) continue;
    if (Object.entries(IMPROVEMENTS[k].cost).every(([r, c]) => spare(r) >= c)) { if (!best || IMPROVEMENTS[k].age < IMPROVEMENTS[best.k].age) best = { b, k }; }
  }
  return best;
}
