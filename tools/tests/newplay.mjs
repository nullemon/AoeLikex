// What a newcomer must be told and must not lose (docs/writing/PLAY-NEW.md, part D): node tools/tests/newplay.mjs [work|words|battle]
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { Tidings, many, strong } from '../../js/tidings.js'; import { MISSIONS, summon } from '../../js/campaigns.js'; import { PLAYERS } from '../../js/data.js';
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok  ' : 'BAD ', what, more ? `(${more})` : ''); }, part = process.argv[2];
const desk = (g) => { const ui = { news: [], toasts: [], keep(text, kind, at, ours) { this.news.push({ text, kind, at, ours, t: g.time }); }, toast(text, kind, stay, at, told) { this.toasts.push({ text, kind, at, t: g.time }); if (!told && (stay >= 5000 || at)) this.keep(text, kind, at); } }; const t = new Tidings({ ui, game: g }); t.begin(g); return { ui, t }; };
const run = (g, s, d, ai) => { const end = g.time + s; while (g.time < end && !g.over) { g.tick(1 / 30); if (ai) ai.update(1 / 30); for (const e of g.events.splice(0)) if (d) d.t.event(g, e); if (d) d.t.tick(g); } };
if (!part || part === 'work') for (const [seed, place] of [[7, null], [11, 'ganges'], [23, 'kaveri']]) { // M2: twelve villagers at groves and trees for four minutes, told once
  const g = new Game({ seed, size: 188, difficulty: 'easy', place }), s = g.map.starts[0], d = desk(g); g.players[0].popCap = 60;
  const all = Array.from({ length: 12 }, (_, k) => g.addUnit('villager', 0, s.x + 4 + (k % 4) * 0.7, s.y + 5 + Math.floor(k / 4) * 0.7)); g.updateFog();
  all.forEach((u, k) => g.cmdGather([u], g.findNode(s.x, s.y, k % 3 ? 'food' : 'wood', 40, u))); let idle = 0, before = g.players[0].got.food + g.players[0].got.wood;
  for (let n = 0; n < 240; n++) { run(g, 1, d); idle += all.filter((u) => !u.dead && !u.order && ['food', 'wood'].some((r) => g.findNode(u.x, u.y, r, 14, u))).length; }
  ok(`${place || 'old land'}: nobody stops beside full groves and trees`, idle === 0, `${idle} idle seconds, ${Math.round(g.players[0].got.food + g.players[0].got.wood - before)} brought in`);
}
if (!part || part === 'words') {
  const g = new Game({ seed: 11, size: 188, difficulty: 'easy', place: 'ganges' }), d = desk(g), foe = PLAYERS[1].name, s = g.map.starts;
  ok('the first message says the goal', d.t.first(g).includes(`Destroy all buildings of ${foe} to win`), d.t.first(g)); ok('the goal stands in its box', d.t.goal(g).lines[0] === `Destroy all buildings of ${foe}.`);
  const put = (type, o, n) => { for (let r = 6; r < 30; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.max(Math.abs(i), Math.abs(j)) === r && g.canPlace(o, type, Math.floor(s[o].x) + i, Math.floor(s[o].y) + j, true)) { const b = g.addBuilding(type, o, Math.floor(s[o].x) + i, Math.floor(s[o].y) + j, true); if (!--n) return b; } };
  // the player's losses
  put('house', 0, 3); put('barracks', 0, 1); run(g, 1, d); const own = (t) => g.ents.filter((e) => e.owner === 0 && e.type === t && !e.dead), before = d.ui.news.length;
  g.kill(own('house')[0], 1); g.kill(own('house')[0], 1); g.kill(own('barracks')[0], 1); run(g, 4, d);
  ok('three lost buildings: one message', d.ui.toasts.filter((q) => /destroyed/.test(q.text)).length === 1, d.ui.toasts.map((q) => q.text).join(' | ')); ok('and a line for each in the News, with its place', d.ui.news.slice(before).filter((m) => /is destroyed/.test(m.text) && m.at).length === 3, d.ui.news.slice(before).map((m) => m.text).join(' | '));
  const b = own('house')[0]; b.sent = true; g.kill(b); run(g, 4, d); ok('what the player tears down himself is no loss', d.ui.news.filter((m) => /is destroyed/.test(m.text)).length === 3);
  const men = Array.from({ length: 5 }, (_, k) => g.addUnit(k ? 'spearman' : 'archer', 0, s[0].x + 6, s[0].y + 6 + k)); for (const u of men) { g.kill(u, 1); run(g, 2, d); } run(g, 8, d);
  const fell = d.ui.toasts.filter((q) => /^Fallen/.test(q.text)); ok('five fallen soldiers: one short line', fell.length === 1 && fell[0].text === 'Fallen: 1 Archer and 4 Spearmen', fell.map((q) => q.text).join(' | '));
  { const u = g.addUnit('spearman', 0, s[0].x + 9, s[0].y + 9); ok('the attack message says who', d.t.attacked(g, { id: u.id }) === 'Your Spearman is under attack', d.t.attacked(g, { id: u.id })); }
  // villagers who have to stop: one message for all
  for (const e of g.ents) if (e.kind === 'node' && e.res === 'food' && Math.hypot(e.x - s[0].x, e.y - s[0].y) < 60) { e.amount = 0; } g.findNode = ((f) => (x, y, r, m, u) => { const n = f(x, y, r, m, u); return n && n.amount > 0 ? n : null; })(g.findNode.bind(g)); g.otherNode = () => null;
  const v = own('villager').slice(0, 4); for (const u of v) { u.order = { t: 'gather', id: 0, res: 'food', x: u.x, y: u.y }; } const had = d.ui.toasts.length; run(g, 6, d); const stop = d.ui.toasts.slice(had).filter((q) => /villager/.test(q.text));
  ok('villagers who stop: one message with a place', stop.length === 1 && !!stop[0].at && stop[0].text.includes(`${v.length} villagers wait`), stop.map((q) => q.text).join(' | '));
  // an army that is beaten, the own hall, the last people
  { const e = g.ents.find((q) => q.owner === 1 && q.type === 'town'); e.seen = true; const m = Array.from({ length: 24 }, (_, k) => { const u = g.addUnit('spearman', 0, e.x - 14 - k % 5, e.y - 10 - Math.floor(k / 5)); u.firm = 1; return u; }), n = d.ui.toasts.length;
    for (const u of m.slice(3)) { g.kill(u, 1); if (u.id % 3 === 0) run(g, 0.5, d); } run(g, 6, d); const l = d.ui.toasts.slice(n).map((q) => q.text); ok('a beaten army: said once, with how many are left', l.filter((q) => /is beaten/.test(q)).length === 1 && l.includes(`Your army before ${foe} is beaten, 3 of 24 are left`), l.join(' | ')); for (const u of m.slice(0, 3)) { u.sent = true; g.kill(u); }
    const h = own('town')[0], k = d.ui.toasts.length; g.kill(h, 1); run(g, 3, d); const folk = g.ents.filter((q) => q.owner === 0 && q.kind === 'unit' && !q.dead); for (const u of folk.slice(3)) g.kill(u, 1); run(g, 3, d); const w = d.ui.toasts.slice(k).map((q) => q.text);
    ok('the own hall is lost: said', w.some((q) => /^Your Royal Hall is lost/.test(q)) && !w.some((q) => /Hall is destroyed/.test(q)), w.join(' | ')); ok('the last people: said once', w.filter((q) => q === 'Only 3 of your people are left').length === 1); }
  put('barracks', 0, 1); put('house', 0, 2); g.addUnit('villager', 0, s[0].x + 9, s[0].y + 9); g.players[0].res.food = 500;
  // the rival's hall
  put('house', 1, 8); run(g, 1, d); const n = d.ui.toasts.length, hall = g.ents.find((e) => e.owner === 1 && e.type === 'town'); g.stats[0].razed = 1; g.kill(hall, 0); run(g, 3, d); const h = d.ui.toasts.slice(n).filter((q) => /Royal Hall of/.test(q.text));
  ok('the fall of the rival\'s hall is told, and what is still needed', h.length === 1 && /only then is the match won/.test(h[0].text) && !g.over, g.over + h.map((q) => q.text).join(' | '));
  const left = strong(g, 1); for (const e of left.slice(3)) g.kill(e, 0); let said = ''; g.checkVictory(); for (const e of g.events) if (e.type === 'say') said = e.text; ok('near the end: how many are left', /^Only 3 buildings/.test(said) && d.t.goal(g).lines[1] === '3 are left.', said + ' | ' + d.t.goal(g).lines.join(' '));
  for (const e of strong(g, 1)) g.kill(e, 0); g.checkVictory(); ok('none left: the match is won', g.over === 'victory');
  ok('names of many', many('Horseman of Malwa') === 'Horsemen of Malwa' && many('Barracks') === 'Barracks' && many('Rajput with Khanda') === 'Rajputs with Khanda' && many('Camel Gun') === 'Camel Guns');
}
if (!part || part === 'battle') { // in a battle its own words stand
  await summon('hydaspes'); const g = new Game({ seed: 3, difficulty: 'standard', mission: 'hydaspes' }), d = desk(g); run(g, 2, d); const b = g.ents.find((e) => e.owner === 0 && e.kind === 'building' && !e.def.passive && !e.fled && !e.dead);
  if (b) { g.kill(b, 1); run(g, 3, d); ok('battle: a building of the player lost to the enemy is told', d.ui.news.some((m) => /destroyed/.test(m.text)), d.ui.news.map((m) => m.text).join(' | ')); } const k = d.ui.news.length, e = g.ents.find((q) => q.owner === 1 && q.kind === 'building' && !q.dead); if (e) { g.kill(e, 0); run(g, 3, d); } ok('battle: nothing about the enemy\'s halls, no goal of an open match', !d.ui.news.slice(k).some((m) => /only then is the match|to win/.test(m.text)));
}
console.log(bad ? `${bad} BAD` : 'all good'); process.exit(bad ? 1 : 0);
