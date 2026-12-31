// node tools/tests/mended.mjs [name ...]: what the players of 26 December 2026 found in the battles (docs/writing/PLAYED-*.md), each with its check. A name (ponda, vellore ...) runs only that battle.
import { readFileSync } from 'node:fs';
import { Game } from '../../js/game.js'; import { summon } from '../../js/campaigns.js';
const only = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok   ' : 'BAD  ') + what + (more !== '' ? '  (' + more + ')' : '')); if (!yes) bad++; };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o, type) => g.ents.filter((e) => e.kind === 'unit' && e.owner === o && !e.dead && (!type || e.type === type));
const heard = [], run = (g, s, each) => { for (let i = 0; i < s * 20 && !g.over; i++) { g.tick(1 / 20); if (each) each(g); for (const e of g.events) if (e.type === 'say') heard.push(`${Math.round(g.time)} ${e.text}`); g.events.length = 0; } }, said = (re) => heard.some((t) => re.test(t));
const opens = async (id, difficulty = 'standard', seed = 3) => { await summon(id); heard.length = 0; return new Game({ seed, difficulty, mission: id }); };
const begun = (g) => { if (g.task.village && g.task.village.t0 === null) g.mission.act(g, 'village'); return g; }, battle = async (...a) => begun(await opens(...a)); // battle: the village is built, the fight begins. opens: from the first second
const lines = (g) => g.mission.tasks(g).map((t) => t.text || t).join(' | '), move = (u, x, y) => { u.x = u.px = x; u.y = u.py = y; u.order = null; u.path = null; };
const part = async (name, f) => { if (!only.length || only.includes(name)) await f(); };

await part('tarain', async () => { // First Tarain: nobody is blamed for an order he did not give; archers on Hold shoot back and come again to their place
  let g = await battle('tarain'); g.mission.act(g, 'village'); run(g, 100); ok('tarain: without an order nobody is blamed', !said(/went forward too early/), ''); const line = men(g, 0).filter((u) => u.type !== 'villager' && !u.def.hero && !u.fled); ok('tarain: without an order the men stand', line.every((u) => u.firm));
  g = await battle('tarain'); g.mission.act(g, 'village'); run(g, 5); const all = men(g, 0).filter((u) => u.type !== 'villager'), bows = all.filter((u) => u.def.cls === 'archer'); g.cmdStance(all, true); let far0 = 0, shot = 0; const at = new Map(bows.map((u) => [u.id, { x: u.x, y: u.y }]));
  run(g, 60, () => { for (const u of bows) if (!u.dead) { far0 = Math.max(far0, far(u, at.get(u.id))); if (u.swing) shot++; } }); ok('tarain: archers on Hold shoot back', shot > 0); ok('tarain: and go only a few steps', far0 < 9, far0.toFixed(1)); });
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
await part('leader', async () => { // the rule for all leaders (js/missions/kit.js, hero): warned at 60 of 100 with the place; without an order he fights where he stands and does not walk away by himself (since Version 100: the player commands, leaders fight to the end); obeys an order to attack
  const g = await battle('kalinga'), H = men(g, 0, 'ashoka')[0], at = { ...g.map.starts[0] }; for (const u of men(g, 0)) if (u !== H && u.type !== 'villager') g.kill(u); at.y -= 11; move(H, at.x, at.y); run(g, 2);
  const F = [0, 1, 2].map((k) => { const u = g.addUnit('spearman', 1, at.x + 1.5, at.y - 1 + k); u.hp = u.maxHp = 4000; return u; }); let word = null; H.hp = H.maxHp * 0.58; g.cmdAttack(F, H);
  for (let i = 0; i < 120; i++) { g.tick(1 / 20); for (const e of g.events) if (e.type === 'say' && /Samrat Ashoka is wounded/.test(e.text)) word = word || e; g.events.length = 0; }
  ok('leader: the first warning comes at 60 of 100 and leads there', !!word && word.x !== undefined, word && word.text); ok('leader: without an order he does not walk away', far(H, at) < 4, far(H, at).toFixed(1) + ' steps'); ok('leader: he strikes back', F.some((u) => u.hp < u.maxHp));
  move(H, at.x, at.y); H.ground = null; H.hp = H.maxHp * 0.5; F.forEach((u, k) => move(u, at.x + 1.5, at.y - 1 + k)); g.cmdAttack([H], F[1]); run(g, 3); ok('leader: ordered to attack, he attacks', H.order && H.order.id === F[1].id && far(H, F[1]) < 2.5);
});
await part('kalinga', async () => {
  const g = await battle('kalinga'); run(g, 3); const hall = g.ents.find((e) => e.type === 'town' && e.owner === 1); g.kill(hall); let way = null; run(g, 4, () => { for (const e of g.events) if (e.type === 'tour') way = e.places; }); ok('Kalinga: the view goes to the hall', !!way && way.every((p) => Number.isFinite(p.x) && Number.isFinite(p.y))); ok('Kalinga: a few silent seconds after the hall has fallen', !g.over && !!g.task.fell); run(g, 8); const S = g.task.village.free; ok('Kalinga: then the battle is won, and the war for the camps begins (js/missions/goon.js)', !g.over && S && S.won && S.camps.length > 0, g.over || ''); for (let k = 0; k < 12 && !g.over; k++) { for (const C of S.camps) { const b = g.byId.get(C.hall); if (b && !b.dead) g.kill(b); } const A = men(g, 0, 'ashoka')[0]; if (A) A.hp = A.maxHp; run(g, 250); } ok('Kalinga: with the last camp it is over, under a quiet title', g.over === 'victory' && g.mission.ending(g)[0] === 'Kalinga is taken' && g.mission.quiet, g.over);
});
await part('vellore', async () => {
  const g = await battle('vellore'), P = g.mission.places, h = P.HILLS[0]; run(g, 26); ok('Vellore: it is said beforehand that towers are built by night', said(/Build by night/)); ok('Vellore: idle villagers and rice fields are spoken of', said(/rice fields/));
  const R = g.players[0].res, w0 = { ...R }; const t = g.addBuilding('tower', 0, Math.round(h.x) + 1, Math.round(h.y) - 2, false); run(g, 24); ok('Vellore: a tower begun by day falls, its wood and stone come back and it is explained', t.dead && R.stone >= w0.stone + 120 && said(/shoot at whoever builds/), `stone ${w0.stone} to ${R.stone}`);
  const g2 = await battle('vellore'); let empty = 0; run(g2, 200, () => { if (!empty && g2.players[0].res.food < 1) empty = g2.time; }); ok('Vellore: the grain lasts for three minutes even without an order', !empty, empty ? `gone at ${empty.toFixed(0)} s` : '');
});
await part('palkhed', async () => {
  const g = await battle('palkhed'); run(g, 58); ok('Palkhed: a newcomer has a minute to look round', !g.over && men(g, 0).length >= 20, `${men(g, 0).length} men after a minute`); run(g, 200); const S = g.task.village.free; ok('Palkhed: without an order the battle is lost, and the war for the camps goes on (js/missions/goon.js)', g.over !== 'victory' && S && !S.won, `${Math.round(g.time)} s ${g.task.end || (S && S.why) || ''}`);
});
await part('delhi', async () => { const g = await battle('delhi'); run(g, 2); g.task.phase = 'away'; ok('Before Delhi: the panel counts the men who are with him', /Men there with him: 0 of \d+/.test(lines(g))); });
await part('bazbahadur', async () => {
  const g = await battle('bazbahadur'); run(g, 20); const S = men(g, 0).filter((u) => u.type === 'spearman'); ok('Baz Bahadur: the men in the pass hold their ground by themselves', S.length > 5 && S.filter((u) => u.firm).length > S.length * 0.7, `${S.filter((u) => u.firm).length} of ${S.length}`);
  g.task.seen = [1, 1, 1, 1]; run(g, 75); g.task.wave = 2; g.task.line = 1; g.task.tl = g.time - 60; for (const u of men(g, 1)) g.kill(u); run(g, 2); ok('Baz Bahadur: no word of another village when all four are visited, and a short wait', !said(/another village/) && said(/All four villages/) && g.task.t - g.time < 50, `${(g.task.t - g.time).toFixed(0)} s`);
});
await part('narrai', async () => {
  const g = await battle('narrai'); run(g, 14); ok('Narrai: step back slowly, but stay in sight', said(/step back slowly/)); run(g, 100); ok('Narrai: who only waits sees the riders come by themselves', g.task.in > 0); run(g, 260); ok('Narrai: and does not win by it', g.over !== 'victory', `${g.over} at ${Math.round(g.time)} s`);
});
await part('last', async () => { // open match: the last buildings of the enemy are shown
  heard.length = 0; const g = new Game({ seed: 7, size: 120, difficulty: 'standard', place: 'ganges', age: 2 }); run(g, 2); const own = () => g.ents.filter((e) => e.kind === 'building' && e.owner === 1 && !e.dead); ok('open match: while their hall stands nothing is shown', !said(/hall is down/) && own().some((e) => !e.seen));
  g.kill(own().find((e) => e.type === 'town')); for (const e of own().slice(3)) g.kill(e); if (!own().length) g.addBuilding('house', 1, Math.round(g.map.starts[1].x) + 9, Math.round(g.map.starts[1].y) + 3, true); run(g, 2);
  ok('open match: the last buildings are shown and it is said', own().length > 0 && own().every((e) => e.seen) && said(/Country people show/), heard.join('; '));
});
await part('signs', async () => { // what decides a battle is in the panel, and every ring has a place
  let g = await battle('udayagiri'); g.task.face = 2; run(g, 3); ok('Udayagiri: the stonecutters are counted after the first rocks too', /Stonecutters: 12, at the rock: \d+\. At least 6 needed/.test(lines(g)) && g.mission.risks(g).some((r) => r && /Stonecutters 12, least 6/.test(r.text)));
  for (const id of ['udayagiri', 'sinhagad', 'khanwa', 'tarain', 'panipat_vanguard']) { g = await battle(id); run(g, 45); if (id === 'panipat_vanguard') g.task.open = 1; const r = g.mission.rings ? g.mission.rings(g) : []; ok(`${id}: rings and panel`, r.every((q) => [q.x, q.y, q.r].every(Number.isFinite)) && !/undefined|NaN/.test(lines(g) + JSON.stringify(g.mission.risks ? g.mission.risks(g) : '')), lines(g)); }
  g = await battle('panipat_vanguard'); g.task.s = 'battle'; g.task.open = 1; const H = men(g, 1, 'samrathemu')[0]; ok('Panipat: a ring goes with Samrat Hemu', g.mission.rings(g).some((q) => q.x === H.x && q.y === H.y));
});
await part('ruler', async () => { // the main character is chosen by hand, not with the army
  const g = await battle('gudapura'); run(g, 6); const P = men(g, 0, 'prithviraj')[0]; ok('Gudapura: Prithviraj Chauhan is known as the one with whom the battle is lost', g.ruler(P) && !men(g, 0).some((u) => u !== P && g.ruler(u)));
});
await part('guns', async () => { // Panipat: his guns are shown before they fire
  const g = await battle('panipat_vanguard'); run(g, 3); const c = men(g, 1, 'cannon'); ok('Panipat: every gun is shown from the start, and the goal says where', c.length > 0 && c.every((u) => g.shown(u)) && /golden ring/.test(lines(g)), lines(g));
});
await part('rope', async () => { // Sinhagad: men climb the drawn rope, nobody falls with it
  const g = await battle('sinhagad'), F = g.mission.places.FOOT; run(g, 2); for (const u of men(g, 0)) if (u.band === 1) { move(u, F.x + (u.id % 3) - 1, F.y + (u.id % 2)); } let most = 0, look = true, broke = -1, hit = false;
  run(g, 100, () => { const c = men(g, 0).filter((u) => u.climb); most = Math.max(most, c.length); for (const u of c) { if (u.climb.f > 0.02 && (u.def.face !== 'ropeclimber' || u.dir !== 6)) look = false; if (u.climb.f > 0.4 && !hit) { hit = true; const h = u.hp; g.damage({ atk: 999 }, 1, null, u); if (u.hp !== h) look = false; } } if (g.task.snap > 0 && broke < 0) broke = c.length; });
  ok('Sinhagad: men climb the rope with the climbing picture and cannot be struck there', most > 0 && look && hit, most); ok('Sinhagad: the rope breaks when nobody is on it', broke === 0, broke); ok('Sinhagad: above they look as before', men(g, 0).every((u) => u.climb || u.def.face !== 'ropeclimber'));
  g.task.snap = g.time + 9; ok('Sinhagad: the torn rope is shown while it is broken', g.mission.sight(g, 'climbrope') === 'climbrope_broken' && (g.task.snap = -1, g.mission.sight(g, 'climbrope') === 'climbrope'));
});
await part('still', async () => { // the weak battles: helps added for a good plan never win for one who does nothing
  for (const id of ['narrai', 'khanwa', 'mahoba', 'jaitpur']) { const g = await opens(id, 'easy', 1); run(g, 2700); ok(`${id} on Easy: without one order it is not won`, g.over !== 'victory', `${g.over} ${g.task.end || ''} ${Math.round(g.time)}`); }
});
await part('word', async () => { // Second Tarain: an army that never hears an order does not hold until evening
  const g = await battle('tarain2', 'easy', 2); run(g, 600); ok('Second Tarain on Easy: without one order it is not won', g.over !== 'victory' && !g.task.words && !g.task.calls, `${g.over} ${g.task.end} ${g.task.words || 0}`); ok('Second Tarain: and it is said in time', said(/hear no word/));
  const h = await opens('tarain2'); run(h, 5); const all = () => men(h, 0).filter((u) => u.type !== 'villager'), P = () => men(h, 0, 'prithviraj')[0], call = () => { h.cmdMove(all(), P().x + 6, P().y, false); run(h, 2); }; call(); h.cmdMove(all(), P().x + 40, P().y, false); h.mission.act(h, 'village'); run(h, 2); ok('Second Tarain: orders from the time of the village do not count', !h.task.words, h.task.words);
  h.cmdMove(all(), P().x - 6, P().y, false); run(h, 2); call(); call(); ok('Second Tarain: three orders in the battle are three, however many men they go to', h.task.words === 3, h.task.words);
});
await part('idle', async () => { // who gives no order does not win; it need not be lost by then: js/missions/goon.js
  for (const [id, seed] of [['tarain', 1], ['tarain', 2], ['khatoli', 2], ['narrai2', 2], ['chittor', 2], ['chittor', 5], ['salher', 1], ['dewair', 1]]) { const g = await opens(id, 'standard', seed); run(g, 2700); 
    ok(`${id}: without one order it is not won`, g.over !== 'victory', `${g.over} ${g.task.end || ''} after ${Math.round(g.time)} s`); }
});
await part('khanwa', async () => { const g = await battle('khanwa'); run(g, 3); men(g, 0, 'sanga')[0].hp = 60; g.time = 71; run(g, 8); const A = men(g, 0, 'ajja')[0]; ok('Khanwa: the noble who takes the signs stands under the umbrella', !!A && A.umbrella === true); });
await part('kasahrada', async () => { const g = await battle('kasahrada', 'standard', 1); run(g, 197); g.mission.act(g, 'shut'); run(g, 25); const L = men(g, 0).filter((u) => u.lock); ok('Kasahrada: the men in the narrow way stay in it', L.length > 9 && L.every((u) => u.firm), `${L.length} of 19`); });
await part('mahoba', async () => { const g = await battle('mahoba'); run(g, 5); const T = g.task; for (const u of men(g, 0).filter((q) => !q.def.hero).slice(3)) g.kill(u); Object.assign(T, { stage: 3, alha: g.time, a: 1, back: 1, guard: 1 }); for (const u of men(g, 1, 'udal')) g.kill(u); T.all = 50; run(g, 3); ok('Mahoba: whoever wins the field can still bring a third home', !g.over && T.won > 0 && men(g, 0).length >= T.need, `${men(g, 0).length} men, ${T.need} are needed`); });
await part('jaitpur', async () => { const g = await battle('jaitpur'); run(g, 5); const T = g.task; for (const u of men(g, 0, 'marathahorse').slice(12)) g.kill(u); for (const u of men(g, 1).filter((q) => !q.def.hero)) if (!u.camp) g.kill(u); T.free = 1; T.son = 1; T.many = 20; run(g, 1); const n = men(g, 0, 'marathahorse').length; run(g, 13); ok('Jaitpur: when the son is beaten the country sends riders', T.son === 2 && men(g, 0, 'marathahorse').length > n + 9, `${n} -> ${men(g, 0, 'marathahorse').length}`);
  for (const u of men(g, 1).filter((q) => q.camp && !q.def.hero).slice(5)) g.kill(u); T.hunger = 0.2; run(g, 40); ok('Jaitpur: an empty camp asks for peace, and the war for the camps begins (js/missions/goon.js)', !g.over && !!g.task.village.free?.won, `${g.over} ${T.hunger}`); });
await part('kondavidu', async () => { const g = await battle('kondavidu'); run(g, 3); const need = () => +lines(g).match(/need (\d+)/)[1]; g.task.deal = 1; g.task.step = 4; g.task.dark = -50; const all = need(); for (const u of men(g, 0).filter((q) => !q.def.hero).slice(24)) g.kill(u); ok('Kondavidu: a small army needs fewer men to be loud', all === 14 && need() < 11, `${all} -> ${need()}`);
  const g2 = await battle('kondavidu'); run(g2, 70); ok('Kondavidu: the guard of the chests has a button', g2.mission.acts(g2).some((a) => a.key === 'ride')); g2.mission.act(g2, 'ride'); run(g2, 55); ok('Kondavidu: and goes to the chests by itself', men(g2, 0).filter((u) => u.ride).length > 5 && g2.task.gold > 0, `${men(g2, 0).filter((u) => u.ride).length} men, ${g2.task.gold} chests`); });
await part('places', async () => { // buildings stand from the beginning on every seed
  for (const id of ['salher', 'raichur']) { const n = []; for (let s = 1; s < 9; s++) { const g = await battle(id, 'standard', s); n.push(g.ents.filter((e) => e.kind === 'building').length); } ok(`${id}: the same buildings on eight seeds`, new Set(n).size === 1, n.join(' ')); }
});
console.log(bad ? `${bad} faults` : 'all well'); process.exit(bad ? 1 : 0);
