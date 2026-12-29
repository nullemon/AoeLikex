// node tools/tests/longwar.mjs: small faults that a newcomer found in the long war for the camps at Dholpur (docs/writing/PLAY-V94.md). When it begins, new soldiers no longer walk to the camp in the field while the village burns; a villager without work finds some near by; the list says "1 man" and "nobody left"; the market of the country beside the field is not the player's.
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { goOn, goals } from '../../js/missions/goon.js'; import { put } from '../../js/missions/kit.js';
await summon('dholpur'); let bad = 0; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + '  ' + m); if (!y) bad++; };
const run = (g, s) => { for (let i = 0; i < s * 20; i++) { g.tick(1 / 20); g.events.length = 0; } };
const g = new Game({ seed: 2, difficulty: 'easy', mission: 'dholpur' }), h = g.ents.find((e) => e.owner === 0 && e.type === 'town'); run(g, 3); const V = g.task.village; let b = null;
for (let r = 5; r < 18 && !b; r++) for (let d = -r; d <= r && !b; d++) { const x = Math.floor(h.x) + d, y = Math.floor(h.y) + r; g.players[0].res.wood = 900; if (g.canPlace(0, 'barracks', x, y)) b = g.placeBuilding(0, 'barracks', x, y); }
b.built = true; b.progress = 1; b.hp = b.maxHp; run(g, 2); ok('before the battle new men go to the army', b.rally && b.rally.auto, JSON.stringify(b.rally));
ok('the market of the country is not his', g.ents.some((e) => e.def.trades && e.fled && !e.dead) && !g.hasMarket(0));
g.mission.act(g, 'village'); run(g, 2); goOn(g, V, 'Beaten', false); ok('in the long war they stay beside their house', !b.rally); ok('nobody has sent them back', (run(g, 2), !b.rally));
const u = g.addUnit('villager', 0, h.x + 4, h.y + 4); ok('a villager finds work near by', !!g.nearWork(u, 14)); g.kill(u);
const C = V.free.camps[0], men = () => g.active.filter((e) => e.base === C.base && e.kind === 'unit' && !e.dead && e.type !== 'villager'); const l = men(); for (const e of l.slice(1)) g.kill(e); ok('one man', /, 1 man\b/.test(goals(g).join('\n')), goals(g)[1]); g.kill(l[0]); ok('nobody', /, nobody left/.test(goals(g).join('\n')));
process.exitCode = bad ? 1 : 0;
