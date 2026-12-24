// node tools/tests/campaign.mjs: progress through a campaign, the opening of chapters, saving, and the building blocks of js/missions/kit.js.
// Leaves with an error if anything fails. The screens are tested by campaign_screens.cjs.
let shelf = new Map(), refuse = false; // storage of a browser, which can also be refused
Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: { getItem: (k) => { if (refuse) throw new Error('refused'); return shelf.has(k) ? shelf.get(k) : null; }, setItem: (k, v) => { if (refuse) throw new Error('refused'); shelf.set(k, String(v)); }, removeItem: (k) => shelf.delete(k) } });
const { readFileSync, existsSync } = await import('node:fs');
const C = await import('../../js/campaigns.js'), { Game } = await import('../../js/game.js'), { freeze, thaw } = await import('../../js/save.js'), { UNITS } = await import('../../js/data.js'), K = await import('../../js/missions/kit.js');
let faults = 0; const check = (ok, what) => { console.log(ok ? '  ok   ' : '  FAULT', what); if (!ok) faults++; };

console.log('the list'); // everything the menu shows can be played
const ids = C.CAMPAIGNS.flatMap((c) => c.chapters.map((x) => x.id));
check(new Set(ids).size === ids.length && new Set(C.CAMPAIGNS.map((c) => c.id)).size === C.CAMPAIGNS.length, 'every name is used once');
for (const old of ['hydaspes', 'kalinga', 'gudapura']) check(C.find(old)?.n === 0, `${old} is the first chapter of ${C.find(old)?.campaign.legend}`);
let early = null; try { new Game({ mission: ids[0] }); } catch (e) { early = e.message; } check(/fetched/.test(early || ''), 'a battle that was not fetched is refused with a clear word');
for (const c of C.CAMPAIGNS) {
  check(c.legend && c.house && c.flag && [1, 2, 3, 4].includes(c.age) && UNITS[c.face.split(':')[1]] && existsSync(new URL(`../../js/missions/${c.id}.js`, import.meta.url)), `${c.legend}: entry complete`);
  for (const ch of c.chapters) {
    const m = await C.summon(ch.id), text = (s) => typeof s === 'string' && s.length > 40;
    check(ch.title && ch.place && ch.year && m.title === ch.title && m.names.length === 2 && m.hint && text(m.story) && text(m.truth), `${ch.title}: names, opening story and true story`);
    const g = new Game({ seed: 3, difficulty: 'standard', mission: ch.id }); for (let i = 0; i < 300; i++) g.tick(1 / 30);
    check(g.ents.some((e) => e.owner === 0 && e.def.hero) && m.tasks(g).length && !g.over, `${ch.title}: begins with its hero, and has tasks`);
    const strip = (s) => { const o = JSON.parse(s); delete o.at; delete o.luck; return JSON.stringify(o); }, s = freeze(g, null), b = thaw(s).game;
    check(b.mission === m && strip(freeze(b, null)) === strip(s), `${ch.title}: the same after saving and loading`);
    for (const end of ['victory', 'defeat']) { g.over = end; const t = m.ending(g); check(t.length === 2 && t.every((x) => x.length > 5), `${ch.title}: closing words, ${end}`); }
  }
}
let gone = null; try { await C.summon('nowhere'); } catch (e) { gone = e; } check(gone, 'an unknown battle is refused');

console.log('progress');
const five = { id: 'test', legend: 'Test', age: 1, chapters: [1, 2, 3, 4, 5].map((n) => ({ id: 't' + n, title: 'T' + n })) }; C.CAMPAIGNS.push(five);
const open = () => five.chapters.map((c, n) => (C.isOpen(five, n) ? 'o' : '-')).join('');
check(open() === 'o----' && C.current(five).id === 't1' && C.following('t1') === null, 'at first only chapter 1 is open');
C.win('t1', 'easy'); check(open() === 'oo---' && C.current(five).id === 't2' && C.following('t1').id === 't2', 'a won chapter opens the next one only');
C.win('t1', 'hard'); C.win('t1', 'easy'); check(C.won('t1') === 'hard' && C.winsOf(five) === 1, 'the hardest victory is remembered');
const again = await import('../../js/campaigns.js?again'); check(again.won('t1') === 'hard', 'still there after the page is opened again');
shelf.set('age-of-india-campaigns', '{"v":1,"won":{"t2":"easy"}}'); C.win('t3'); check(open() === 'oooo-' && JSON.parse(shelf.get('age-of-india-campaigns')).won.t2 === 'easy', 'what another window has won is not lost');
C.win('t4'); C.win('t5'); check(C.current(five).id === 't1' && C.following('t5') === null, 'when all is won it begins again at the first');
for (const bad of ['not json', '{"won":7}', 'null', '{"won":{"x":"?"}}']) { shelf.set('age-of-india-campaigns', bad); const d = await import('../../js/campaigns.js?' + encodeURIComponent(bad)); check(!d.won('t1') && !d.won('x'), `spoilt storage does no harm: ${bad}`); }
refuse = true; const r = await import('../../js/campaigns.js?refused'); r.CAMPAIGNS.push(five); check(!r.won('t1') && r.win('t1') === false && r.isOpen(five, 1), 'refused storage: progress lasts while the page is open'); refuse = false;

console.log('an old saved game'); // as it was written before there were campaigns: only the name of the battle
{ const g = new Game({ seed: 5, difficulty: 'hard', mission: 'kalinga' }); for (let i = 0; i < 90; i++) g.tick(1 / 30); const s = JSON.parse(freeze(g, null)); check(s.mission === 'kalinga' && thaw(JSON.stringify(s)).game.mission.title === 'Kalinga', 'is recognised by the name of its battle'); }

console.log('the building blocks');
const { O } = K, play = (over, judge) => { // a small battle made of nothing but the block being tested
  C.MISSIONS.trial = { id: 'trial', title: 'Trial', names: ['A', 'B'], land: { dry: true }, setup(g) { g.task = {}; K.clear(g, () => true); over(g); }, judge, tasks: () => [], ending: () => ['', ''] };
  return new Game({ seed: 1, mission: 'trial' });
};
const run = (g, s) => { for (let i = 0; i < s * 30; i++) g.tick(1 / 30); return g; }, at = (x, y) => ({ x: O + x, y: O + y }), count = (g, o) => K.soldiers(g, o).length;
const reload = (g) => thaw(freeze(g, null)).game;
{ let w; const g = play((g) => K.put(g, 'spearman', 0, O + 60, O + 60, 2), (g) => { w = K.waves(g, 'w', [{ t: 5, at: at(20, 20), men: { alexander: 1, spearman: 10 }, say: 'x' }, { t: 12, at: at(20, 30), men: { archer: 4 } }], 0.5); });
  run(g, 3); check(count(g, 1) === 0 && !w.done && w.wait > 0, 'waves: nobody before the time'); run(g, 4); check(count(g, 1) === 6 && count(g, 1) - K.mine(g, 1, 'spearman').length === 1, 'waves: one hero and half of ten at strength 0.5');
  const b = reload(g); run(b, 8); check(count(b, 1) === 8 && w.done, 'waves: after loading only the second one comes'); }
{ let sprung = 0; const g = play((g) => K.put(g, 'spearman', 0, O + 60, O + 60, 3), (g) => { sprung += K.ambush(g, 'a', { spot: at(50, 50), r: 5, from: [at(46, 50), at(50, 46)], men: { swordsman: 3 }, say: 'x' }).length; });
  run(g, 4); check(sprung === 0, 'ambush: hidden while nobody is near'); g.cmdMove(K.soldiers(g, 0), O + 50, O + 50, false); run(g, 9); check(sprung === 6 && g.task.a.sprung, 'ambush: stands up once, at every place'); }
{ let h; const spot = at(50, 50), g = play((g) => K.put(g, 'spearman', 0, spot.x, spot.y, 2), (g) => { h = K.hold(g, 'h', { secs: 20, spot, grace: 5 }); });
  run(g, 10); check(h.held && h.left > 8 && h.left < 12 && !h.done, 'hold: the clock runs while your men stand there'); g.cmdMove(K.soldiers(g, 0), O + 66, O + 60, false); run(g, 15); const l = h.left; run(g, 3); check(l === h.left && !h.lost, 'hold: it stops when they leave');
  K.put(g, 'swordsman', 1, spot.x, spot.y, 1); run(g, 8); check(h.lost, 'hold: the place is lost when the enemy has it alone'); let q; const e = play((g) => K.put(g, 'spearman', 0, spot.x, spot.y, 1), (g) => { q = K.hold(g, 'h', { secs: 6 }); }); run(e, 9); check(q.done, 'hold: a plain countdown without a place'); }
{ let e; const g = play((g) => K.put(g, 'porus', 0, O + 60, O + 60), (g) => { e = K.escort(g, 'e', { who: 'porus', to: at(50, 60) }); });
  run(g, 1); check(e.left > 4 && !e.done && !e.lost, 'escort: on the way'); g.cmdMove([e.unit], O + 50, O + 60, false); run(g, 9); check(e.done, 'escort: arrived'); const b = play((g) => K.put(g, 'porus', 0, O + 60, O + 60), (g) => { e = K.escort(g, 'e', { who: 'porus', to: at(20, 20) }); }); b.kill(K.mine(b, 0)[0]); run(b, 2); check(e.lost, 'escort: lost when he falls'); }
{ let t, f; const box = { x0: O + 40, y0: O + 40, x1: O + 56, y1: O + 54, gates: [['s', 6], ['w', 5]], towers: true }, g = play((g) => { f = K.fort(g, box); K.put(g, 'spearman', 0, O + 60, O + 60, 6); K.station(K.put(g, 'spearman', 1, O + 48, O + 47, 2)); }, (g) => { K.guard(g, K.mine(g, 1)); t = K.taken(g, 't', f, { secs: 5 }); });
  const doors = g.ents.filter((e) => e.def.door), S = g.map; run(g, 2); check(doors.length === 2 && g.ents.filter((e) => e.type === 'wall').length === 2 * 17 + 2 * 13 - 8 && g.ents.filter((e) => e.type === 'tower').length === 4, 'fort: walls all round, two gates and their towers');
  S.findPath(O + 60, O + 60, at(48, 47), 0); check(!S.reached, 'fort: shut to the enemy'); S.findPath(O + 60, O + 60, at(48, 47), 1); check(S.reached, 'fort: its own people go through the gate');
  const [a, b] = K.mine(g, 1); a.x = O + 52; a.y = O + 51; run(g, 6); check(Math.hypot(a.x - a.post.x, a.y - a.post.y) < 3.5, 'guard: goes back to its post'); check(!t.done && t.foes === 2, 'fort: not taken while it is guarded');
  g.kill(a); g.kill(b); for (const u of K.mine(g, 0)) { u.x = u.px = O + 48; u.y = u.py = O + 47; } run(g, 8); check(t.done, 'fort: taken when your men alone are inside'); }
{ let r; const g = play((g) => { K.put(g, 'porus', 0, O + 60, O + 60); K.put(g, 'spearman', 0, O + 56, O + 60, 6); }, (g) => { r = K.retreat(g, 'r', { to: at(50, 60), need: 4, who: ['porus'] }); });
  g.cmdMove(K.mine(g, 0, 'spearman'), O + 50, O + 60, false); run(g, 8); check(r.safe === 6 && !r.done && !r.lost && r.left === 1, 'retreat: six are safe, the king is still out there'); const b = reload(g); g.cmdMove(K.mine(g, 0, 'porus'), O + 50, O + 60, false); run(g, 9); check(r.done && g.players[0].pop === 0, 'retreat: done with him');
  b.kill(K.mine(b, 0, 'porus')[0]); run(b, 2); check(r.lost, 'retreat: lost without him'); }
{ let h; const said = [], g = play((g) => K.put(g, 'porus', 0, O + 60, O + 60), (g) => { h = K.hero(g, 'porus', 'Porus'); }); h = K.mine(g, 0)[0]; h.hp = 100; for (let i = 0; i < 90; i++) { g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') said.push(e.text); g.events.length = 0; } check(said.length === 1 && h, 'hero: one warning when he is badly hurt'); g.kill(h); run(g, 2); check(h === null, 'hero: null when he has fallen'); }
{ const g = play((g) => { K.put(g, 'spearman', 1, O + 40, O + 40, 3); K.put(g, 'spearman', 0, O + 60, O + 60, 1); }, (g) => K.hunt(g, K.mine(g, 1))); run(g, 14); check(K.mine(g, 1).some((u) => Math.hypot(u.x - O - 60, u.y - O - 60) < 14), 'hunt: the enemy comes for you'); }
check(K.over({ time: 100 }, 50, 400) === 50 / 60 && K.over({ time: 200 }, 50, 400) === 1 && K.over({ time: 500 }, 50, 400) === 0, 'sky: fades in and out');
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
