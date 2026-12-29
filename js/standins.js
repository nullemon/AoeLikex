// New things whose pictures are still being drawn (docs/next-work-8.md). Online nobody ever sees one of them, not the player and not the computer, before its own pictures are in the manifest: until then it is `unseen`.
// To try the rules without them: on this very computer, with ?standins in the address. Then each borrows the pictures of a like thing. When the pictures have come nothing has to be changed here for a building or a soldier;
// for the button of an improvement take its `pic` out of js/improve.js.
import { UNITS, BUILDINGS } from './data.js';
import { IMPROVEMENTS } from './improve.js';
import { KINDS, unseen } from './bridges.js';

export const LIKE = { buildings: { smithy: 'siegeyard', arogya: 'vidya', sarai: 'market', fort: 'town', fence: 'wall', fence_gate_x: 'gate_x', fence_gate_y: 'gate_y' }, units: { javelin: 'spearman', vaidya: 'villager', ram: 'rathamusala', caravan: 'supplycart' } }; // the new thing: whose pictures it borrows
const at = globalThis.location, TRY = !!at && /^(localhost|127\.|\[::1\])/.test(at.hostname) && /[?&]standins\b/.test(at.search);
const names = (group, k) => Object.keys(group || {}).filter((n) => n === k || (n.startsWith(k + '_') && /^(_open|_end)?(_a\d)?(_[lur])?$/.test(n.slice(k.length))));

// man: the list of all pictures (assets/sprites/manifest.json)
export function standins(man) {
  for (const [k, like] of Object.entries(LIKE.buildings)) {
    const drawn = names(man.buildings, k).length > 0; BUILDINGS[k].unseen = !drawn && !TRY;
    if (!drawn && TRY) for (const g of ['buildings', 'falls', 'hurts', 'rises', 'grows', 'wilds', 'cloths']) for (const n of names(man[g], like)) if (!BUILDINGS[k].soft || !/_a\d/.test(n)) man[g][k + n.slice(like.length)] = man[g][n];
  }
  for (const [k, like] of Object.entries(LIKE.units)) { const drawn = !!man.units[k]; UNITS[k].unseen = !drawn && !TRY; if (!drawn && TRY) man.units[k] = man.units[like]; }
  for (const k of KINDS) unseen[k] = !(man.bridges && man.bridges[k + '_x_mid'] && man.bridges[k + '_y_mid']) && !TRY; // js/bridgeview.js draws the planks from the ground of the game as long as there are none
  for (const m of Object.values(IMPROVEMENTS)) if (m.pic) m.unseen = !TRY;
}
