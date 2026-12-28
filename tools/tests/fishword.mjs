// The word of the fishermen without a Boat Yard comes, but not every 25 seconds.
//   node tools/tests/fishword.mjs
import { Game } from '../../js/game.js';
import * as D from '../../js/dock.js';

const g = new Game({ seed: 5, size: 161, place: 'ganges', age: 2 }), N = g.map.size, W = []; for (let k = 0; k < N * N; k++) if (g.map.terrain[k] === 2) W.push(k);
const deep = (k) => [-3, 0, 3].every((a) => [-3, 0, 3].every((b) => g.map.terrain[k + a + b * N] === 2)), k = W.find(deep), u = g.addUnit('fisher', 0, (k % N) + 0.5, Math.floor(k / N) + 0.5);
u.carry = { kind: 'food', n: 5 }; let n = 0; const from = g.time;
for (let s = 0; s < 600 * 30; s++) { u.order = { ...(u.order || {}), t: 'fish', home: 1 }; g.tick(1 / 30); for (const e of g.events) if (e.type === 'say' && /no Boat Yard/.test(e.text)) n++; g.events.length = 0; }
console.log(`${n >= 2 && n <= 3 ? 'ok   all well:' : 'BAD '} in ${Math.round(g.time - from)} s the fishermen said it ${n} times`); process.exit(n >= 2 && n <= 3 ? 0 : 1);
