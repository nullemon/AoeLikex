// node tools/tests/wonder.mjs <easy|standard|hard> <guards> <seed ...>: does the computer go and stop the player's wonder?
// The player (side 0) sits behind his walls like a careful beginner, never attacks, and finishes a wonder at 15 minutes with so many guards beside it.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js';
const [diff, guards, ...seeds] = process.argv.slice(2);
for (const seed of seeds.map(Number)) {
  const g = new Game({ seed, size: 100, difficulty: 'standard' }), me = new AI(g, 0); me.cfg = { ...me.cfg, firstAttack: 1e9, raid: 0, wonder: 1e9, spare: 0, wave: +guards }; me.wave = +guards; g.difficulty = diff; const foe = new AI(g, 1);
  let w = null, near = 0, held = 0, came = 0; const T = [];
  while (g.time < 1500 && !g.over) {
    g.tick(1 / 30); me.update(1 / 30); foe.update(1 / 30);
    for (const e of g.events) if (e.type === 'say' && w && /hold the ground|free again/.test(e.text)) T.push(`${Math.round(g.time)} ${/free/.test(e.text) ? 'free' : 'held'}`); g.events.length = 0;
    if (!w && g.time > 900) { const s = g.map.starts[0], at = me.site('wonder', s.x, s.y, 7, 24); g.players[0].age = Math.max(2, g.players[0].age); w = g.addBuilding('wonder', 0, at[0], at[1], true); }
    if (w && Math.round(g.time * 30) % 30 === 0) { let n = 0; g.forUnitsNear(w.x, w.y, 9, (v) => { if (v.owner === 1 && v.type !== 'villager' && !v.dead && Math.hypot(v.x - w.x, v.y - w.y) < 9) n++; }); if (n) { near++; came = came || Math.round(g.time); } if (w.held) held++; }
  }
  console.log(`${diff} guards ${guards} seed ${seed}: ${g.over || 'open'}${g.wonderWon ? ' (wonder)' : ''} at ${g.time | 0}, first soldiers at the wonder ${came}, there for ${near} s, count stopped ${held} s, left ${w ? Math.round(w.count) : '-'}; ${T.slice(0, 6).join(', ')}; killed ${g.stats.map((s) => s.killed)}`);
}
