// node tools/tests/field_army.mjs: a later army that finds no room for a camp (seen at Umrani) marches on the village in the open field: the round is not won before it is beaten, a saved game goes on, and what is left of it goes home in the end.
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js'; import { freeze, thaw } from '../../js/save.js'; import { goOn } from '../../js/missions/goon.js';
let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more !== '' ? `  (${more})` : '')); if (!yes) bad++; };
await summon('umrani'); let g = new Game({ seed: 1, difficulty: 'standard', mission: 'umrani' }); const run = (s) => { for (let i = 0; i < s * 30 && !g.over; i++) { g.tick(1 / 30); g.events.length = 0; } };
run(1); g.mission.act(g, 'village'); g.over = 'victory'; g.task.end = 'x'; goOn(g, g.task.village, 'Won', true, g.mission.village);
const room = g.canPlace, S = () => g.task.village.free, shut = () => { g.canPlace = (o, ...a) => (o === 1 ? false : room.call(g, o, ...a)); g.map.areaFree = () => false; }; S().next = 1e9;
for (const C of S().camps) { const b = g.byId.get(C.hall); if (b) g.kill(b); } run(3); ok('all camps are down before minute 42: a second army is on its way', S().second > 0 && !S().late);
const free = g.map.areaFree; shut(); g.time = S().second; run(3); g.canPlace = room; g.map.areaFree = free;
const sent = () => g.ents.filter((e) => e.owner === 1 && e.kind === 'unit' && e.sent && !e.dead && !e.fled).length, A = S().camps.at(-1);
if (A.hall) { console.log('ok   (this country gave room for a camp after all: nothing to look at)'); process.exit(0); }
ok('it has no camp, and it marches', !A.fell && sent() > 5, sent()); ok('the round is not won by its coming', !g.over);
g = thaw(freeze(g, null)).game; run(5); ok('saved and opened: it still marches', !g.over && sent() > 5 && !S().camps.at(-1).fell, sent()); ok('the panel can be read', g.mission.tasks(g).length > 0);
for (const e of g.ents) if (e.sent && e.owner === 1 && !e.dead) g.kill(e); run(3); ok('beaten: it counts as a camp that fell', S().camps.at(-1).fell === 1 && (S().second > 0 || g.over === 'victory'), g.over || 'the next one comes');
console.log(bad ? bad + ' BAD' : 'all well'); process.exit(bad ? 1 : 0);
