// What a kingdom has that no other has, in open matches. The kingdom is the name of the side: the chosen place and age give it (js/regions.js, REALMS in
// js/data.js), so there is nothing more to choose. It is fixed when the match begins. Which weapon belongs to whom, and how sure that is: docs/weapons.md.
// He is trained in the house where his kind belongs: there is no house for special soldiers. One of `own...` in js/data.js is a man of the battles, for hire in open matches.
// Not here: soldiers of armies that came from outside (Alexander's, Muhammad of Ghor's). A soldier of this list carries "own" in js/data.js; "unseen" there keeps him back, from the player and the computer, until his own pictures are drawn.
import { UNITS, BUILDINGS, REALMS } from './data.js';

export const KINGDOMS = {
  Magadha: ['mahashila', 'rathamusala'], Maurya: ['mahashila', 'rathamusala'],
  Madra: ['longbowman'], Abhisara: ['longbowman'], Sagala: ['longbowman'], Kekaya: ['longbowman'], Gandhara: ['longbowman'], Takshashila: ['longbowman'],
  Shakambhari: ['khandait'], Mewar: ['khandait', 'ownmewati'], Amber: ['khandait'], Marwar: ['khandait'],
  Malwa: ['ownmalwa'], Gujarat: ['owngujarat'],
  Patna: ['ownafghan'], Bengal: ['ownafghan'], Delhi: ['ownafghan'],
  'Mughal Empire': ['owncamelgun'],
  Bijapur: ['malik', 'pattabaz'], Ahmadnagar: ['malik', 'ownmaratha', 'ownmavala'],
};
// The two kingdoms of an open match, from its land and the age it began in; so an older saved game knows them too.
export const realmsOf = (land, began) => (land && land.names) || (REALMS[began] || REALMS[1]).slice(2);
// Can this side ever train this kind of soldier?
export function mayTrain(game, owner, type) {
  const d = UNITS[type]; if (d.unseen || (d.openly && game.mission)) return false;
  if (!d.own && !d.rest) return true;
  if (game.mission) return false; // in a battle these men stand only where it puts them
  const mine = KINGDOMS[game.players[owner].realm] || [];
  return d.own ? mine.includes(type) : !mine.includes(d.rest) || UNITS[d.rest].unseen; // rest: everybody but those who have that one
}
// Of a building that is there only once (`only` in js/data.js): the one that stands or is being built, whoever has it. Once it is destroyed, the way is free again.
const single = (game, type) => BUILDINGS[type].only && game.ents.find((e) => e.kind === 'building' && e.type === type && !e.dead);
// The other side was quicker with it: this, in words, or null.
export function taken(game, owner, type) {
  const b = BUILDINGS[type].own && !game.mission && (KINGDOMS[game.players[owner].realm] || []).includes(type) && single(game, type);
  return b && b.owner !== owner ? `${game.players[b.owner].realm} ${b.built ? 'has' : 'is building'} ${b.def.name}. There is only one` : null;
}
// A yard that would train nobody in this battle: nobody shall pay for it. (Every stable trains scouts.)
const idle = (m, type) => !!m.raises && !m.notrain && ['barracks', 'range', 'elephantpen'].includes(type) && !(m.raises[type] || []).length;
// What stands in the way of this kind of building, in words, or null. Everybody may build what is not somebody's own.
export function barred(game, owner, type) {
  const d = BUILDINGS[type]; if (d.openly && game.mission) return 'Not in this battle'; if (type === 'fort' && (d.unseen || game.mission)) return 'Not in this battle'; if (d.unseen) return 'Its pictures are not drawn yet'; if (d.engines && game.mission && !(game.mission.raises || {})[type]) return 'Not in this battle'; if (game.mission && idle(game.mission, type)) return 'Not in this battle'; if (!d.own) return null;
  if (game.mission) return 'Not in this battle';
  if (!(KINGDOMS[game.players[owner].realm] || []).includes(type)) return `Your kingdom has no ${d.name}`;
  return taken(game, owner, type) || (single(game, type) ? `You already have ${d.name}` : null);
}
// Do five or more of the player's soldiers hack at stone walls, gates or towers, and he has nothing that breaks them? (js/main.js gives a word of advice then)
export function hacking(game) {
  if (game.mission) return false; let n = 0;
  for (const e of game.ents) if (e.kind === 'unit' && e.owner === 0 && !e.dead) {
    if (((e.def.bonus || {}).building || 0) >= 2.5) return false;
    const t = e.order && e.order.t === 'attack' && (e.anim === 'attack' || e.anim === 'guard') && game.byId.get(e.order.id);
    if (t && t.kind === 'building' && !t.dead && (t.def.line || t.def.door || t.type === 'tower') && game.players[t.owner].age > 1) n++;
  }
  return n >= 5;
}
// One sentence for the description of a place, or nothing.
export const boast = (name) => { const all = KINGDOMS[name] || [], k = all.filter((t) => UNITS[t] && !UNITS[t].unseen), b = all.filter((t) => BUILDINGS[t]); return (k.length ? ` Your kingdom can train the ${k.map((t) => UNITS[t].name).join(' and the ')}.` : '') + (b.length ? ` Your kingdom can build the great gun ${b.map((t) => BUILDINGS[t].name).join(' and ')}.` : ''); };
