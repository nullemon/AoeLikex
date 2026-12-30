// node tools/tests/hall_corner.mjs: archers who have learnt to shoot farther cannot burn down a Royal Hall from a place where nobody can answer them. Six at the corner, six at the side; with and without the lessons.
const { Game } = await import('../../js/game.js'); let bad = 0; const ok = (w, y, m = '') => { if (!y) bad++; console.log(y ? 'ok  ' : 'BAD ', w, m); };
for (const learnt of [[], ['reach1'], ['reach1', 'reach2']]) for (const [name, a] of [['corner', Math.PI / 4], ['side', 0]]) {
  const g = new Game({ seed: 5 }); g.eye = [50, 50, 1]; /* the view of a saved game: no name of a function */ const t = g.ents.find((e) => e.type === 'town' && e.owner === 0); g.players[1].known = learnt; if (learnt.length > 1) g.players[0].age = g.players[1].age = 3;
  for (const e of g.ents) if (e.kind === 'unit' && !e.dead) { e.dead = true; } for (const e of [...g.ents]) if (e.kind === 'node' && Math.hypot(e.x - t.x, e.y - t.y) < 18) g.kill(e);
  const men = [0, 1, 2, 3, 4, 5].map((k) => { const s = g.map.nearestPassable(Math.floor(t.x + Math.cos(a) * 14 + (k % 3)), Math.floor(t.y + Math.sin(a) * 14 + (k >> 1)), 6); const u = g.addUnit('archer', 1, s[0] + 0.5, s[1] + 0.5); u.order = { t: 'attack', id: t.id }; return u; });
  let n = 0; for (; n < 90 * 20 && men.some((u) => !u.dead) && !t.dead; n++) { g.tick(0.05); g.events.length = 0; }
  const down = men.filter((u) => u.dead).length; ok(`${learnt.join('+') || 'no lesson'}, ${name}: the hall answers`, down > 1, `${down} of 6 fallen after ${Math.round(n / 20)} s, hall ${Math.round(t.hp)}/${t.maxHp}`);
}
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
