// The Map Builder's maps (js/ownmap.js): writing and reading, files that are wrong, what is missing on a map, making it fair, and a match with the computer on an own map.
//   node tools/tests/mapmaker.mjs            all of it, about a minute
//   node tools/tests/mapmaker.mjs quick      without the match
import { Game } from '../../js/game.js';
import { AI } from '../../js/ai.js';
import { freeze, thaw } from '../../js/save.js';
import * as O from '../../js/ownmap.js';

let bad = 0; const ok = (what, v, more = '') => { if (!v) bad++; console.log(`${v ? 'ok  ' : 'BAD '} ${what}${v ? '' : ' ' + more}`); };
const refused = (what, d, words = /map|size|country|file/i) => { let e = null; try { O.read(d); } catch (q) { e = q; } ok('refused: ' + what, e && words.test(e.message) && !/undefined|JSON|token/i.test(e.message), e ? e.message : 'it was opened'); };

// a region taken over, written, read, written again
const land = new Game({ seed: 5, size: 161, place: 'ganges' }), s = O.fromGame(land.map, 'ganges', land.ents), d = O.write(s), text = JSON.stringify(d);
ok('a region is written and read without loss', JSON.stringify(O.write(O.read(text))) === text); ok('its file is small', text.length < 60000, text.length); ok('it is a fair land', !O.review(s).some((q) => q.bad), JSON.stringify(O.review(s)));
const same = (() => { const w = O.read(d); let n = 0; for (const k of w.tiles()) if ((land.map.terrain[k] >= 2) !== (w.ground[k] >= O.WATER)) n++; return n; })(); ok('the same rivers', same === 0, same);
for (const size of O.SIZES) { const e = new O.Sketch(size, 'mewar', 'Empty'); ok(`an empty land of ${size}`, JSON.stringify(O.write(O.read(O.write(e)))) === JSON.stringify(O.write(e))); }

// files that are wrong
const but = (more) => ({ ...JSON.parse(text), ...more });
refused('no text', ''); refused('something else', '{"a":1}'); refused('a list', '[]'); refused('nothing', 'null'); refused('half a file', text.slice(0, 4000)); refused('too long', 'x'.repeat(1e6)); refused('a newer version', but({ v: 2 }), /newer/);
refused('no version', but({ v: '1' })); refused('an unknown size', but({ size: 5000 })); refused('a size in words', but({ size: '161' })); refused('an unknown country', but({ country: 'constructor' })); refused('a country that is a list', but({ country: ['ganges'] }));
refused('unknown ground', but({ ground: d.ground.replace('.', '?') })); refused('too few tiles', but({ ground: '.5' })); refused('too many tiles', but({ ground: d.ground + ' .zzzz' })); refused('a run of nothing', but({ ground: '.0 ' + d.ground })); refused('ground is a number', but({ ground: 7 })); refused('unknown things', but({ things: d.things.replace('-', '%') }));
const all = [...s.tiles()].length; refused('gold everywhere', but({ things: 'G' + all.toString(36) }), /too many/); refused('trees everywhere', but({ ground: '.' + all.toString(36), things: 'a' + all.toString(36) }), /too many/);
for (const [what, more] of [['five starts', { starts: [[80, 60], [80, 100], [60, 80], [100, 80], [90, 90]] }], ['a start beyond the edge', { starts: [[0, 0]] }], ['a start between tiles', { starts: [[80.5, 60]] }], ['a start in words', { starts: [['80', 60]] }], ['a start with more', { starts: [[80, 60, 1]] }], ['starts that are no list', { starts: { 0: [80, 60] } }],
  ['an unknown sight', { sights: [['temple', 80, 60]] }], ['a sight nowhere', { sights: [['well', null, 60]] }], ['an unknown herd', { herds: [['constructor', 80, 60]] }], ['a building of side nine', { buildings: [['house', 9, 80, 60]] }], ['a wonder', { buildings: [['town', 0, 80, 60]] }], ['a huge field', { plots: [[80, 60, 99, 3, 0]] }], ['a road of one point', { roads: [[[80, 60]]] }], ['a hut with a wrong look', { huts: [[80, 60, 99]] }], ['too many wells', { sights: Array(O.MOST.sights + 1).fill(['well', 80, 60]) }]]) refused(what, but(more), /damaged/);
const evil = O.read(but({ name: '<img src=x onerror=alert(1)>\u202e' + 'a'.repeat(90), extra: { run: 1 }, __proto__: { x: 1 } })); ok('a name is cleaned', !/[<>\u202e]/.test(evil.name) && evil.name.length <= 40, evil.name); ok('nothing unknown is taken over', !('extra' in O.write(evil)) && !('extra' in evil));
ok('no name becomes a name', O.cleanName('  ') === 'My map' && O.cleanName(7) === 'My map');

// what is missing
const e = new O.Sketch(161, 'punjab'), says = (q, w) => O.review(q).some((f) => w.test(f.text)); ok('no start is found', says(e, /no start place/)); e.starts.push([115, 60]); ok('one start is found', says(e, /only one start/)); e.starts.push([115, 170]);
ok('bare land is found', O.review(e).filter((q) => /has no (wood|stone|gold|food)/.test(q.text)).length === 8); for (const k of e.tiles()) { const i = k % e.N, j = (k - i) / e.N; if (Math.abs(i + j - e.N) < 5) e.ground[k] = O.WATER; } ok('two banks without a ford are found', says(e, /cannot reach each other/));
ok('every place that is shown lies on the land', O.review(e).every((q) => q.x === null || e.inside(q.x, q.y))); const did = O.mend(e), left = O.review(e).filter((q) => q.bad); ok('made fair', left.length === 0, JSON.stringify(left)); ok('it says what it did', did.length >= 4, did.join(' ')); ok('making it fair twice adds nothing', O.mend(e).length === 0); ok('and the file is still right', JSON.stringify(O.write(O.read(O.write(e)))) === JSON.stringify(O.write(e)));
for (const [name, fill] of [['all water', O.WATER], ['all rock', O.ROCK], ['all wood', 0]]) { const q = new O.Sketch(161, 'kaveri'); for (const k of q.tiles()) { q.ground[k] = fill; if (!fill && (k * 7919) % 10 < 5) q.thing[k] = O.TREE; } O.mend(q); const f = O.review(q).filter((v) => v.bad); ok(`made fair: ${name}`, f.length === 0, JSON.stringify(f)); }

// four sides, buildings, animals; a match; a saved match
e.starts.push([60, 115], [170, 115]); O.clearStart(e, [60, 115]); O.clearStart(e, [170, 115]); O.mend(e); e.buildings.push(['house', 0, 122, 62], ['wall', 1, 122, 172]); e.herds.push(['deer', 100, 90]); e.sights.push(['banyan', 95.5, 120.5], ['langur', 90, 100]); const own = O.write(e);
const g = new Game({ ownMap: own, seed: 3 }), N = g.map.size; ok('all starts are there', g.map.starts.length === 4 && g.map.starts[2].x === 60); ok('two halls stand', g.ents.filter((q) => q.type === 'town').length === 2); ok('the ready house and wall stand', g.ents.some((q) => q.type === 'house' && q.tx === 122 && q.owner === 0) && g.ents.some((q) => q.type === 'wall' && q.owner === 1)); ok('the deer graze', g.ents.filter((q) => q.kind === 'beast').length === 4);
ok('the holy tree is nobody\'s wood', !g.ents.some((q) => q.type === 'tree' && q.tx === 95 && q.ty === 120) && g.map.flora.marks.some((m) => m.holy)); ok('a way leads from hall to hall', g.map.findPath(115 + 3, 60 + 3, { x: 115, y: 166 }).length > 0);
for (const kind of ['cow', 'langur', 'peacocks']) { let no = false; try { O.read({ ...O.write(e), herds: [[kind, 100, 90]] }); } catch (x) { no = true; } ok(`a file cannot make game of the ${kind}`, no); }
ok('the langur is there, but nobody can hunt it', !g.ents.some((q) => /^(langur|cow|pea)/.test(q.type)) && g.ents.filter((q) => q.kind === 'beast').every((q) => /chital|hind|deer|sheep/.test(q.type)), JSON.stringify(g.ents.filter((q) => q.kind === 'beast').map((q) => q.type)));
const back = thaw(freeze(g, null)).game; ok('a saved match comes back on its own map', back.map.land.title === g.map.land.title && back.ents.length === g.ents.length && back.map.terrain.every((v, k) => v === g.map.terrain[k]) && back.map.block.every((v, k) => v === g.map.block[k]));
ok('a game without an own map knows nothing of it', !land.map.land.own && !('own' in JSON.parse(freeze(new Game({ seed: 5, size: 161, place: 'ganges' }), null))) && N > 0);
if (!process.argv.includes('quick')) { const ai = new AI(g, 1), t = Date.now(); for (let n = 0; n < 30 * 240 && Date.now() - t < 60000; n++) { g.tick(1 / 30); ai.update(1 / 30); g.events.length = 0; } const p = g.players[1]; ok(`the computer lives on the own map (${Math.round(g.time)} s: ${p.pop} people)`, p.pop > 8 && p.got.wood > 0 && p.got.food > 0, JSON.stringify(p.got)); }
console.log(bad ? `${bad} wrong` : 'all is well'); process.exit(bad ? 1 : 0);
