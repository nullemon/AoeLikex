// What a kingdom has that no other has, in open matches. The kingdom is the name of the side: the chosen place and age give it (js/regions.js, REALMS in
// js/data.js), so there is nothing more to choose. It is fixed when the match begins. Which weapon belongs to whom, and how sure that is: docs/weapons.md.
// A soldier of this list carries "own" in js/data.js; "unseen" there keeps him back, from the player and the computer, until his own pictures are drawn.
import { UNITS, BUILDINGS, REALMS } from './data.js';

export const KINGDOMS = {
  Magadha: ['mahashila'],
  Madra: ['longbowman'], Abhisara: ['longbowman'], Sagala: ['longbowman'],
  Mewar: ['khandait'], Amber: ['khandait'],
  Bijapur: ['malik'], Ahmadnagar: ['malik'],
};
// The two kingdoms of an open match, from its land and the age it began in; so an older saved game knows them too.
export const realmsOf = (land, began) => (land && land.names) || (REALMS[began] || REALMS[1]).slice(2);
// Can this side ever train this kind of soldier?
export function mayTrain(game, owner, type) {
  const d = UNITS[type]; if (d.unseen) return false;
  if (!d.own && !d.rest) return true;
  if (game.mission) return false; // in a battle these men stand only where it puts them
  const mine = KINGDOMS[game.players[owner].realm] || [];
  return d.own ? mine.includes(type) : !mine.includes(d.rest) || UNITS[d.rest].unseen; // rest: everybody but those who have that one
}
// What stands in the way of this kind of building, in words, or null. Everybody may build what is not somebody's own.
export function barred(game, owner, type) {
  const d = BUILDINGS[type]; if (!d.own) return null;
  if (game.mission) return 'Not in this battle';
  if (!(KINGDOMS[game.players[owner].realm] || []).includes(type)) return `Your kingdom has no ${d.name}`;
  return d.only && game.ents.some((e) => e.kind === 'building' && e.type === type && e.owner === owner && !e.dead) ? `You already have the ${d.name}` : null;
}
// One sentence for the description of a place, or nothing.
export const boast = (name) => { const all = KINGDOMS[name] || [], k = all.filter((t) => UNITS[t] && !UNITS[t].unseen), b = all.filter((t) => BUILDINGS[t]); return (k.length ? ` Your kingdom can train the ${k.map((t) => UNITS[t].name).join(' and the ')}.` : '') + (b.length ? ` Your kingdom can build the great gun ${b.map((t) => BUILDINGS[t].name).join(' and ')}.` : ''); };
