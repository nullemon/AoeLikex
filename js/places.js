// The villager's menu of buildings: every building has one place and one letter, the same in every age, land and battle. What cannot be built now stays where it is, dark, and says why.
//   ORDER            the places from left to right. The first are the everyday ones; what only some lands or kingdoms have stands at the end, so that it pushes nobody aside
//   letterOf(type)   its letter on the keyboard, or ''
//   shown(g)         the kinds that have a place in this match
//   shut(g, type)    why it cannot be built now, in few words, or '' (the price is another matter)
import { BUILDINGS, BUILD_MENU, AGES, ageOf } from './data.js';
import { barred, taken } from './kingdoms.js';
import { navigable } from './dock.js';

const FIRST = ['house', 'farm', 'mill', 'storehouse', 'market', 'vidya', 'barracks', 'range', 'stable', 'elephantpen', 'siegeyard', 'lookout', 'tower', 'fort', 'wall', 'gate_x', 'town', 'wonder'];
const KEYS = 'ertyuiofgjkl', LATER = { tower: 'z', wall: 'c', gate_x: 'v', dock: 'b', fort: 'n', smithy: 'm' }; // not W A S D, Q, X, H and P, which have work of their own
export const ORDER = [...FIRST, ...BUILD_MENU.filter((k) => !FIRST.includes(k))];
export const letterOf = (type) => LATER[type] || (KEYS[FIRST.indexOf(type)] ?? '');
export const byLetter = (k) => ORDER.find((t) => letterOf(t) === k) || null;

export const shown = (g) => ORDER.filter((t) => { const d = BUILDINGS[t]; return !(d.unseen || (d.sacred && g.mission) || (d.wharf && !navigable(g)) || (d.openly && g.mission) || (d.own && (g.mission || (barred(g, 0, t) && !taken(g, 0, t) && !/already/.test(barred(g, 0, t)))))); });
export function shut(g, t) {
  const d = BUILDINGS[t], m = g.mission, age = g.players[0].age, a = ageOf(d, m), NOT = 'Not in this battle';
  if (m && (d.sacred || (d.studies && !m.learns) || (m.builds && t !== 'town' && !m.builds.includes(t)))) return NOT;
  const bar = barred(g, 0, t); if (bar) return /already/.test(bar) ? 'You have it' : bar; if (a > age) return a > g.lastAge ? NOT : `Needs the ${AGES[a].name}`; // the age is named with its Needs, as on the other dark buttons
  if (d.sacred && g.wonderOf(0)) return 'You have one'; if (d.most && g.active.filter((e) => e.kind === 'building' && e.type === t && e.owner === 0 && !e.dead).length >= d.most) return `You have ${d.most}`;
  return '';
}
