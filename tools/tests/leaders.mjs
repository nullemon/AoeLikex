// The rule of the main character, asked in every battle: whoever the battle hangs on is badly wounded. While the Royal Hall stands he is carried home and the battle goes on (the owner, 28 December 2026; the way home and back: leader_home.mjs); without a hall it is lost within two seconds. Nobody with a name is shown as dead; the two signs come before.
//   node tools/tests/leaders.mjs [part/parts]            all battles, or one part of them, about two seconds each
//   node tools/tests/leaders.mjs table                   the rows for docs/writing/leaders.md
import { CAMPAIGNS, summon } from '../../js/campaigns.js';
import { Game } from '../../js/game.js';

const table = process.argv[2] === 'table', [part, parts] = (/^\d+\/\d+$/.test(process.argv[2] || '') ? process.argv[2] : '1/1').split('/').map(Number);
// the legend of a campaign who stands on the field, by the kinds of soldier in js/data.js
const LEGEND = { porus: ['porus'], chandragupta: ['chandragupta', 'chandraguptaking'], ashoka: ['ashoka'], samudragupta: ['samudragupta'], pulakeshin: ['pulakeshin'], naiki: ['naiki'], prithviraj: ['prithviraj'], hammir: ['hammira'], krishnadevaraya: ['krishnadevaraya', 'krishnadevarayafoot'], sanga: ['sanga'], durgavati: ['durgavati', 'durgavatirides'], pratap: ['pratap'], shivaji: ['shivaji', 'shivajirides', 'shivajiraja', 'shivajiraider'], bajirao: ['bajirao'], chandbibi: ['chandbibi'], akbar: ['akbar'] };
const LATE = { khanwa: 'carried to the rear by the plan of the battle' }; // where the legend is taken from the field by history itself
let bad = 0, n = 0, halls = 0; const fail = (id, what) => { bad++; console.log(`FAIL ${id}: ${what}`); };
const run = (g, s, seen) => { for (let k = 0; k < s * 30 && !g.over; k++) { g.tick(1 / 30); seen.push(...g.events.splice(0)); } };
const fresh = (id) => { const g = new Game({ seed: 1, mission: id }), seen = []; if (g.task.village && g.task.village.t0 === null) g.mission.act(g, 'village'); /* the village is built: the battle begins */ run(g, 1.2, seen); return [g, seen]; };
for (const c of CAMPAIGNS) for (const ch of c.chapters) {
  if (n++ % parts !== part - 1) continue; await summon(ch.id);
  const [g, first] = fresh(ch.id), heroes = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && e.def.hero), legend = heroes.find((u) => LEGEND[c.id].includes(u.type)), list = g.task.leaders || [];
  if (legend && !list.some((l) => l.type === legend.type)) fail(ch.id, `${legend.def.name} stands on the field and is not among the leaders`);
  if (!list.length) fail(ch.id, 'nobody is noted as the leader');
  const say = []; // what happens when each of them is badly wounded
  for (const l of list) {
    const [h, seen] = fresh(ch.id), u = h.byId.get(l.id); if (!u) { fail(ch.id, l.type + ' not found again'); continue; }
    const low = u.def.flees === true ? 0.25 : u.def.flees || 0, at = (s) => { u.hp = u.maxHp * (low + (1 - low) * s); u.lastHit = h.time; };
    at(0.5); run(h, 1.2, seen); at(0.2); run(h, 1.2, seen); const words = seen.filter((e) => e.type === 'say' && e.text.includes(l.name)).map((e) => e.text);
    if (!LATE[ch.id] && ch.id !== 'khatoli' && (!words.some((t) => /is wounded/.test(t)) || !words.some((t) => /is badly wounded/.test(t)))) fail(ch.id, `${l.name}: signs missing: ${words.join(' | ')}`);
    const foe = h.ents.find((e) => e.owner === 1 && e.kind === 'unit' && !e.dead) || u; for (let k = 0; k < 40 && !u.dead && !u.fled; k++) { u.hp = Math.min(u.hp, 5); h.damage({ ...foe.def, atk: 500, bonus: null }, 1, foe, u, 1); if (ch.id === 'khatoli' && !u.dead) run(h, 1.2, seen); }
    run(h, 2.2, seen); if (h.corpses.some((q) => q.id === u.id)) fail(ch.id, `${l.name} is shown as dead`); if (seen.some((e) => e.type === 'death' && Math.hypot(e.x - u.x, e.y - u.y) < 0.01)) fail(ch.id, `${l.name}: a cry of death`);
    const lost = h.over === 'defeat', t = lost ? h.mission.ending(h) : null; say.push(`${l.name}: ${lost ? 'lost at once' : 'goes on'}`);
    const hall = h.ents.some((e) => e.owner === 0 && !e.dead && ['town', 'camp'].includes(e.type)); if (hall) halls++;
    if (legend && l.type === legend.type && !LATE[ch.id] && lost === hall) fail(ch.id, hall ? `${l.name} badly wounded, the hall stands, and the battle is lost` : `${l.name} badly wounded, no hall stands, and the battle goes on`);
    if (t && /\b(killed|dead|died|dies|fallen|falls)\b/i.test(t.join(' ')) && t[0].includes(l.name)) fail(ch.id, 'told as dead: ' + t.join('. '));
    if (table) say[say.length - 1] += t ? ` (“${t[0].replace(/ (is|are) wounded and/, ' $1 badly wounded and')}”)` : '';
  }
  console.log(table ? `| ${c.legend} | ${ch.title} (\`${ch.id}\`) | ${legend ? 'yes' : 'no'} | ${say.join('; ')} |` : `${ch.id}: ${legend ? 'legend' : 'no legend'}; ${say.join('; ')}`);
}
if (!table) console.log(bad ? `${bad} WRONG` : `every leader is safe from death; ${halls} were wounded while a hall stood, and their battles went on`); process.exit(bad ? 1 : 0);
