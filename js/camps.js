// Which tents stand in a battle: soldiers' tents in turn (js/sprites.js looks()), before 1200 shelters of mats and cone tents, and for a Mughal or Deccan commander
// of the 16th to 18th century one red audience tent in the midst of his camp. Only the picture: a tent is a tent for the rules. Models: tools/blender/camp.py.
const EARLY = new Set(['paurava', 'macedon', 'maurya', 'kalinga', 'gupta', 'naga', 'forest', 'chalukya', 'harsha', 'konkan', 'pallava', 'chaulukya', 'ghurid', 'chandela']);
const RED = new Set(['mughal', 'timurid', 'bijapur', 'ahmadnagar', 'gujarat', 'hyderabad']);

// Called once, when a battle has been set up.
export function pitch(game) {
  const flags = (game.mission && game.mission.flags) || [], early = flags.some((f) => EARLY.has(f)) || (flags[0] === 'chauhan' && !flags[1]);
  for (const o of [0, 1]) {
    const tents = game.ents.filter((e) => e.type === 'camp' && e.owner === o && !e.dead); tents.forEach((e, k) => { e.look = k; if (early) e.style = 6; });
    if (early || !RED.has(flags[o]) || tents.length < 3) continue;
    const x = tents.reduce((s, e) => s + e.x, 0) / tents.length, y = tents.reduce((s, e) => s + e.y, 0) / tents.length; // the one nearest to the middle
    tents.reduce((a, b) => (Math.hypot(b.x - x, b.y - y) < Math.hypot(a.x - x, a.y - y) ? b : a)).style = 7;
  }
}
// Where the hearth burns before each kind of tent: sprite pixels from its foot, two to a pixel of the game.
export const HEARTH = { camp2: [-21, 50], camp3: [28, 54], camp4: [21, 50], camp_a6: [-29, 37], camp2_a6: [14, 57], camp3_a6: [29, 37], camp_a7: [12, 71] };
