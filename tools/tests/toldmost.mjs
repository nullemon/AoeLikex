// node tools/tests/toldmost.mjs: "At most so many can go at once" lay over the fight at every press of Army (docs/writing/PLAY-V94.md). Now it is said once a minute at most, and anew in a new match.
globalThis.addEventListener ||= () => {}; globalThis.window ||= globalThis; globalThis.document ||= { addEventListener() {}, querySelectorAll: () => [], getElementById: () => null };
const { Input, MOST } = await import('../../js/input.js');
let bad = 0, now = 5000; const ok = (w, y, m = '') => { console.log((y ? 'ok   ' : 'BAD  ') + w + '  ' + m); if (!y) bad++; };
Object.defineProperty(globalThis, 'performance', { value: { now: () => now }, configurable: true });
const said = [], men = Array.from({ length: MOST + 9 }, (_, i) => ({ id: i + 1, kind: 'unit', owner: 0, x: i, y: 0 }));
const I = Object.create(Input.prototype); const put = (k, v) => Object.defineProperty(I, k, { value: v, writable: true, configurable: true });
put('app', { ui: { toast: (t) => said.push(t) }, renderer: { project: (x, y) => [x, y], vw: 100, vh: 100 } }); put('view', { selected: new Set() }); put('game', { a: 1 });
ok('no more than can go are chosen', I.few(men).length === MOST); ok('it is said', said.length === 1, said[0]);
for (let i = 0; i < 9; i++) { now += 5000; I.few(men); } ok('nine presses in 45 seconds: silent, and still no more are chosen', said.length === 1 && I.few(men).length === MOST);
now += 15001; I.tellMost(60, 69, ' Press Army again for the others.'); ok('after a minute it is said again', said.length === 2 && /others\.$/.test(said[1]), said[1]);
put('game', { b: 1 }); I.few(men); ok('and in a new match at once', said.length === 3);
process.exitCode = bad ? 1 : 0;
