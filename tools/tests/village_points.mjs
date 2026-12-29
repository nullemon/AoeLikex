// node tools/tests/village_points.mjs: what the play report on the battles with a village found (docs/writing/PLAY-VILLAGES.md, V1 to V17), each looked at in the battle itself.
import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js';
import { nextTime } from '../../js/nexttime.js';
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok  ' : 'BAD ', what, more); }, log = [], heard = (re) => log.find((e) => re.test(e.text));
const open = async (id) => { await summon(id); log.length = 0; return new Game({ seed: 1, difficulty: 'standard', mission: id }); }, men = (g, o, type) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o && e.type !== 'villager' && (!type || e.type === type));
const run = (g, s, each) => { for (let k = 0; k < s * 30 && !g.over; k++) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') log.push({ t: g.time, text: e.text }); g.events.length = 0; if (each && k % 15 === 0) each(); } }, T0 = (g) => g.time - g.task.village.t0, strike = (g, u) => { u.hp = 0; g.kill ? g.kill(u) : (u.dead = true); };
const lines = (g) => g.mission.tasks(g).map((t) => t.text || t).join(' | '), gone = (g, list) => { for (const u of list) { u.dead = true; g.players[u.owner].pop -= u.def.pop; } };

{ // V6: the button asks once while more than a minute is left, and a direct call (a test, a later version) still begins at once
  const g = await open('khatoli'); run(g, 5); const label = () => g.mission.acts(g)[0].label;
  ok('V6 the first press only asks', !g.mission.sure(g, 'village') && g.task.village.t0 === null && /^Begin now,/.test(label()), label()); ok('V6 the second press is an answer', g.mission.sure(g, 'village')); run(g, 9); ok('V6 after a while the button is as before', label() === 'The army is ready' && !g.mission.sure(g, 'village'));
  g.task.village.grace = g.time + 30; g.task.village.ask = null; ok('V6 in the last minute nothing is asked', g.mission.sure(g, 'village'));
}
{ // V12: orders given early, none for minutes afterwards; and nobody is trained into an order
  const g = await open('mahoba'); g.mission.act(g, 'village'); run(g, 2); const m = men(g, 0); g.cmdMove(m, m[0].x + 6, m[0].y, false); run(g, 8); for (const u of men(g, 0)) u.order = null; ok('V12 an early order is remembered', g.task.led === 1);
  g.task.village.t0 -= 730; run(g, 2); ok('V12 the army that has set out is not told otherwise', g.over !== 'defeat' && !heard(/has not moved/), g.task.end || '');
  const h = await open('mahoba'); run(h, 5); const l = men(h, 0); h.cmdMove(l, l[0].x + 5, l[0].y, false); run(h, 12); for (const u of men(h, 0)) u.order = null; h.mission.act(h, 'village'); run(h, 2); ok('V12 an order while the village is built counts too', h.task.led === 1);
  const n = await open('mahoba'); n.mission.act(n, 'village'); n.task.village.t0 -= 721; run(n, 3); ok('V12 without one order the raid is not won: the war for the camps comes', n.over === null && n.task.village.free && n.task.village.free.why === 'still', `${n.over} ${n.task.end}`);
  // V15: villagers are not soldiers
  const v = await open('mahoba'); v.mission.act(v, 'village'); run(v, 2); const text = v.mission.risks(v).map((r) => r && r.text).join(' | '); ok('V15 only those who march are counted', text.includes(`Men left: ${v.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0 && !['villager', 'countryfolk'].includes(e.type)).length}.`), text);
}
{ // V13: attacked while they are on their guard, every camp sends help, and none of those lords is beaten for it
  const { CAMPS } = await import('../../js/missions/krishnadevaraya.js'), g = await open('diwani'); g.mission.act(g, 'village'); run(g, 2); const A = CAMPS[4].at, own = men(g, 0).filter((u) => !u.def.hero); for (const u of own) { u.x = A.x + (u.id % 9) - 4; u.y = A.y + 6 + (u.id % 4); u.hp = u.maxHp = 5000; }
  g.task.watch = 1e3; run(g, 6); const sent = g.ents.filter((u) => u.aid && !u.dead).length; ok('V13 every camp sends help', !!heard(/Every camp is sending help/) && sent > 20, sent); const b = g.task.beaten; ok('V13 nobody is beaten because he helps', b === 0 && !heard(/is going home/), `${b} beaten`);
  g.task.end = 'spent'; g.over = 'defeat'; ok('V13 the advice speaks of the guard', /on their guard/.test(nextTime({ over: 'defeat', time: 1, mission: { id: 'diwani' }, task: { ...g.task, village: null } }))); ok('V13 with a village the advice speaks of the hall: a battle there is lost only with hall and leader', /beside the Royal Hall/.test(nextTime({ over: 'defeat', time: 1, mission: { id: 'diwani' }, task: g.task })));
}
{ // V1: Bahlol Khan himself comes into the pass, and the battle goes on until he has fought
  const g = await open('umrani'); g.mission.act(g, 'village'); run(g, 2); g.mission.nesari(g, Object.assign(g.task, { choice: 'truce' })); for (const u of men(g, 0)) { u.maxHp = u.hp = 1e5; } let khan = 0, fought = 0;
  run(g, 420, () => { for (const u of men(g, 0)) { u.heart = 100; if (u.def.hero) u.hp = u.maxHp; } const K = g.ents.find((e) => e.type === 'bahlolkhan' && e.owner === 1 && !e.dead); if (K && heard(/himself is in the pass/)) { khan ||= g.time; if (K.lastHit) fought ||= g.time; } else if (!khan) gone(g, g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && e.way)); });
  ok('V1 Bahlol Khan is announced, comes and fights', khan && fought && g.time - khan > 30, `announced ${khan.toFixed(0)} s, first blow ${fought.toFixed(0)} s, end ${g.time.toFixed(0)} s ${g.over}`);
}
{ // V3 and V4: the fresh men ride up to the banner, and the last riders come to blows before the Sultan can be driven off
  const { BANNER } = await import('../../js/missions/sanga.js'), g = await open('khatoli'); g.mission.act(g, 'village'); const T = g.task; let near = 0, last = 0, met = 0, off = 0; run(g, 2); g.task.led = 1;
  run(g, 900, () => {
    for (const u of men(g, 0)) u.hp = u.maxHp = 1e5; const rear = men(g, 1).filter((u) => u.rear), I = g.ents.find((e) => e.type === 'ibrahimlodi' && !e.dead);
    if (!rear.length || !last) gone(g, men(g, 1).filter((u) => u.wave && !u.rear && u !== I)); if (T.wave === 2 && !near && g.time > T.t0 + g.task.village.t0 + 14) near = men(g, 0, 'mewarhorse').filter((u) => Math.hypot(u.x - BANNER.x, u.y - BANNER.y) < 15).length - men(g, 0, 'mewarhorse').filter((u) => u.y > BANNER.y + 15).length * 100;
    if (heard(/last riders/)) last ||= g.time; if (T.met) met ||= g.time; if (I && last) { I.hp = Math.min(I.hp, I.maxHp * 0.2); I.fled = true; } if (T.won) off ||= g.time;
  });
  ok('V4 the fresh men are at the banner', near > 0, near); ok('V3 the last riders fight before the Sultan goes', last && met && off >= met && met - last > 8, `announced ${last.toFixed(0)} s, blows ${met.toFixed(0)} s, Sultan off ${off.toFixed(0)} s`);
}
{ // V5: as long as he cannot be beaten Ulugh Khan stays at his tents and says so; V7: the trap is named
  const { ULUGH } = await import('../../js/missions/hammir.js'), g = await open('hinduvat'); g.mission.act(g, 'village'); run(g, 2); const T = g.task; Object.assign(T, { s: 'worn', wave: 3, t0: g.time - g.task.village.t0 }); const K = men(g, 1, 'ulughkhan')[0];
  men(g, 0).filter((u) => !u.def.hero).slice(0, 8).forEach((u, k) => { u.x = ULUGH.x + 12 + k % 3; u.y = ULUGH.y + k % 4; u.hp = u.maxHp = 1e5; }); let most = 0; run(g, 40, () => { if (T.firm) { most = Math.max(most, Math.hypot(K.x - ULUGH.x, K.y - ULUGH.y)); K.hp = Math.min(K.hp, K.maxHp * 0.61); } });
  ok('V5 he does not ride out alone', most < 10, most.toFixed(1)); K.hp = 5; run(g, 2); ok('V5 it is said why he cannot be beaten', !!heard(/will not give way while his men stand/)); ok('V5 the goals count his men', /Beat the men at his tents \(\d+ left\)/.test(lines(g)), lines(g)); ok('V5 the small map shows the place', g.mission.rings(g).some((r) => r.name === 'Ulugh Khan'));
  ok('V7 The Guests: the trap', /trap/.test(nextTime({ over: 'defeat', time: 1, mission: { id: 'hinduvat' }, task: { end: 'guest', traps: 1 } })));
}
{ // V17
  const g = await open('forestkings'); g.mission.act(g, 'village'); run(g, 17); ok('V17 the grain of the village stays there, and it is said', !!heard(/village is too far away/) && /Grain on the carts/.test(lines(g)), lines(g).slice(0, 60));
  ok('V17 four kings: another piece of advice', /All four kings had joined/.test(nextTime({ over: 'defeat', time: 1, mission: { id: 'forestkings' }, task: { end: 'hunger', k: [2, 2, 2, 2, 1] } })));
}
{ const g = await open('diwani'); run(g, 3); ok('V14 the army is ready, nobody comes', /The army is ready in/.test(lines(g)), lines(g)); g.mission.act(g, 'village'); }
{ const g = await open('umrani'); run(g, 27); ok('V11 the three waters are named in time', !!heard(/three waters/)); }
console.log(bad ? `${bad} BAD` : 'all well'); process.exit(bad ? 1 : 0);
