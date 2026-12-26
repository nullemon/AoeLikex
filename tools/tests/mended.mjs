// node tools/tests/mended.mjs [name ...]: what the players of 26 December 2026 found in the battles (docs/writing/PLAYED-*.md), each with its check. A name (ponda, vellore ...) runs only that battle.
import { readFileSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js';
const only = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more !== '' ? '  (' + more + ')' : '')); if (!yes) bad++; };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o, type) => g.ents.filter((e) => e.kind === 'unit' && e.owner === o && !e.dead && (!type || e.type === type));
const heard = [], run = (g, s, each) => { for (let i = 0; i < s * 20 && !g.over; i++) { g.tick(1 / 20); if (each) each(g); for (const e of g.events) if (e.type === 'say') heard.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0; } }, said = (re) => heard.some((t) => re.test(t));
const battle = async (id, difficulty = 'standard', seed = 3) => { await summon(id); heard.length = 0; return new Game({ seed, difficulty, mission: id }); };
const lines = (g) => g.mission.tasks(g).map((t) => t.text || t).join(' | '), move = (u, x, y) => { u.x = u.px = x; u.y = u.py = y; u.order = null; u.path = null; };
const part = async (name, f) => { if (!only.length || only.includes(name)) await f(); };

await part('events', () => { // one event that fails stops neither the others nor the picture (js/main.js, handleEvents)
  const text = readFileSync(new URL('../../js/main.js', import.meta.url), 'utf8'), body = text.match(/\n {2}handleEvents\(\) \{\n([\s\S]*?)\n {2}\},/)[1], done = [], app = { game: { events: [{ type: 'a' }, { type: 'bad' }, { type: 'bad' }, { type: 'b' }] }, handleEvent(e) { if (e.type === 'bad') throw new Error('x'); done.push(e.type); } };
  let noted = 0; const old = console.error; console.error = () => { noted++; }; new Function(body).call(app); console.error = old;
  ok('events: after a failing one the others are still handled, the list is empty', done.join() === 'a,b' && !app.game.events.length); ok('events: the fault is noted once', noted === 1, noted);
});
await part('ponda', async () => {
  const g = await battle('ponda'), P = g.mission.places; run(g, 5); for (const u of men(g, 0, 'miner')) g.kill(u); run(g, 40);
  ok('Ponda: when the miners are dead others come from the camp, and it is said', men(g, 0, 'miner').length === 6 && said(/Hardly a miner/) && said(/New miners/));
  for (const u of men(g, 0, 'axeman')) g.kill(u); run(g, 45); ok('Ponda: the same for the axemen', men(g, 0, 'axeman').length === 8);
  g.task.wood = 70; const A = men(g, 0, 'axeman'), q = P.SPOTS[0]; A.forEach((u, k) => move(u, q.x + (k % 3) - 1, q.y + (k >> 2))); run(g, 40);
  ok('Ponda: the road is closed', g.task.B[0].level === 1); const over = (o, u) => { g.map.findPath(u.x, u.y, { x: P.SPOTS[1].x, y: P.SPOTS[1].y }, o); return g.map.reached; };
  const S = P.SPOTS[1], from = { x: P.GHAT.x, y: P.GHAT.y }; g.cmdMove([A[0]], S.x - 1, S.y + 1, false); const B = A[1]; move(B, from.x, from.y); g.cmdMove([B], S.x, S.y, false); run(g, 40);
  ok('Ponda: our own men get over a barrier', far(B, S) < 4, far(B, S).toFixed(1)); ok('Ponda: the army of Bahlol Khan does not', !over(1, from) && over(0, from));
  const g2 = await battle('ponda'), H = men(g2, 0, 'shivajiraja')[0]; move(H, P.SITES[0].foot.x + 9, P.SITES[0].foot.y); const h = { x: H.x, y: H.y }; let most = 0; run(g2, 130, () => { most = Math.max(most, far(H, h)); });
  ok('Ponda: Chhatrapati Shivaji Maharaj does not run to the wall by himself', most < 6.5, `at most ${most.toFixed(1)} steps from his place`); ok('Ponda: no clock below nothing', !/-\d/.test(lines(g2)));
});
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
