// node tools/tests/swell.mjs: the village layer gives the enemy more men, but never a twin of one who is one of a kind (js/missions/village.js, swell).
import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js';
import { put } from '../../js/missions/kit.js';
import { swell } from '../../js/missions/village.js';
await summon('ranthambore');
const g = new Game({ seed: 1, difficulty: 'hard', mission: 'ranthambore' }), at = g.map.starts[1];
const one = (type) => put(g, type, 1, at.x, at.y)[0];
const kinds = { noted: one('spearman'), listed: one('archer'), named: one('spearman'), leader: one('horseman'), rider: one('horseman'), engine: one('stonethrower'), plain: one('swordsman') };
kinds.named.name = 'Somebody'; kinds.leader.lord = 1; kinds.rider.rider = { to: 1 };
g.task.probe = { id: kinds.noted.id }; g.task.sent = [kinds.listed.id]; g.task.village.last = kinds.plain.id; // the village's own counter does not single a man out
const before = new Set(g.ents.map((e) => e.id)); g.task.village.more = 0;
swell(g, Object.values(kinds), 2);
const made = g.ents.filter((e) => !before.has(e.id));
const bad = made.filter((e) => e.type !== 'swordsman');
if (bad.length || !made.length) { console.log('FAIL', made.map((e) => e.type)); process.exit(1); }
console.log(`ok: ${made.length} extra men, all beside the ordinary one`);
