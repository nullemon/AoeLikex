// Open matches without chosen rules, as older saves have them: computer against computer on every land, as numbers. The same before and after a change means nothing changed.
//   node tools/tests/single_open.mjs <folder of a game> <seconds> [land ...]
import { createHash } from 'node:crypto'; import { resolve } from 'node:path'; import { pathToFileURL } from 'node:url';
const [tree, secs, ...lands] = process.argv.slice(2), from = (f) => import(pathToFileURL(resolve(tree, 'js', f))), { Game } = await from('game.js'), { AI } = await from('ai.js'), { NAMES } = await from('regions.js');
let n = 77; Math.random = () => { n = (Math.imul(n, 1664525) + 1013904223) >>> 0; return n / 4294967296; };
for (const land of lands.length ? lands : [...NAMES, 'old']) for (const [size, difficulty] of [[161, 'standard'], [188, 'hard']]) {
  n = 77; const g = new Game({ seed: 11, size, difficulty, place: land === 'old' ? null : land }), a = [new AI(g, 0), new AI(g, 1)], h = createHash('md5'); h.update(JSON.stringify([g.map.nodes, g.map.starts, g.map.land.way || 0])); h.update(g.map.terrain); const ground = h.copy().digest('hex').slice(0, 8);
  while (g.time < +secs) { g.tick(1 / 20); for (const x of a) x.update(1 / 20); h.update(String(g.events.length)); g.events.length = 0; }
  for (const e of g.ents) h.update([e.id, e.owner, e.type, e.x, e.y, e.hp, e.amount].join()); h.update(JSON.stringify([g.stats, g.players.map((p) => p.res)])); console.log(land, size, difficulty, g.ents.length, g.players.map((p) => p.pop).join(), ground, h.digest('hex').slice(0, 10));
}
