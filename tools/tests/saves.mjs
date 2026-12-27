// node tools/tests/saves.mjs: the games that are kept by themselves (js/save.js, storeAuto), in a store of a set size. No browser.
let room = 5e6; const box = new Map(), full = () => [...box].reduce((n, [k, v]) => n + k.length + v.length, 0);
globalThis.localStorage = { getItem: (k) => (box.has(k) ? box.get(k) : null), removeItem: (k) => { box.delete(k); }, setItem: (k, v) => { const was = box.get(k); box.delete(k); if (full() + k.length + v.length > room) { if (was !== undefined) box.set(k, was); throw new Error('full'); } box.set(k, String(v)); }, get length() { return box.size; } };
const { Game } = await import('../../js/game.js'), { summon } = await import('../../js/campaigns.js'), S = await import('../../js/save.js');
let faults = 0; const check = (ok, what, more = '') => { console.log(ok ? '  ok   ' : '  FAULT', what, ok ? '' : more); if (!ok) faults++; };
const all = () => S.AUTOS.map(S.look).filter(Boolean), names = () => all().map((s) => `${s.slot}:${s.mission || 'open'}@${Math.round(s.time)}`).join(' ');
let clock = 1.7e12; Date.now = () => (clock += 1000);
const make = async (id, time) => { await summon(id); const g = new Game({ seed: 3, difficulty: 'easy', mission: id }); g.time = time; return g; };
const [a, b, c, d] = [await make('threekings', 700), await make('bazbahadur', 20), await make('hydaspes', 3), await make('threekings', 30)];

let r = S.storeAuto(a, null); check(!r.why && !r.gone.length && all().length === 1, 'the first game lies in the first slot', names());
r = S.storeAuto(b, null); r = S.storeAuto(c, null); check(!r.gone.length && all().length === 3, 'young games are kept too, and push out nobody', names());
check(S.leftOf('bazbahadur')?.level === 'easy' && Math.round(S.leftOf('threekings').time) === 700, 'each battle finds its own game, with its level');
check(!!S.thaw(S.fetchSlot(S.leftOf('threekings').slot).text).game && Math.abs(S.thaw(S.fetchSlot(S.leftOf('threekings').slot).text).game.time - 700) < 1, 'and it can be opened');
r = S.storeAuto(d, null); check(all().filter((s) => s.mission === 'threekings').length === 2 && Math.round(S.leftOf('threekings').time) === 30, 'begun again: for a minute both are there, the page offers the new one', names());
d.time = 61; r = S.storeAuto(d, null); check(r.gone.length === 1 && r.gone[0].because === 'again' && all().length === 3, 'after a minute the earlier one goes, and is named', names());
r = S.storeAuto(b, null); check(all().length === 3 && S.look('auto').mission === 'bazbahadur' && S.leftOf('threekings').time === 61, 'going on with another one changes the places, nobody is lost', names());
S.forgetMatch(b); check(all().length === 2 && !S.leftOf('bazbahadur'), 'a game that is over is forgotten', names());

for (let i = 0; i < 14; i++) { const g = new Game({ seed: 100 + i, difficulty: 'hard', size: 161 }); g.time = 5 + i; r = S.storeAuto(g, null); if (i === 9) check(!r.gone.length && all().length === 12, 'twelve are kept', names()); if (i === 10) check(r.gone.length === 1 && r.gone[0].because === 'many' && r.gone[0].mission === 'hydaspes', 'the thirteenth: the oldest goes, and is named', JSON.stringify(r.gone)); }
check(all().length === 12, 'never more than twelve', names()); console.log(`       twelve games take ${Math.round(full() / 1000)} thousand letters, the longest ${Math.round(Math.max(...[...box.values()].map((v) => v.length)) / 1000)} thousand`);

// little room
room = full() + 100; a.match = null; a.time = 900; const n = all().length; r = S.storeAuto(a, null); check(!r.why && r.gone.length >= 1 && S.look('auto').mission === 'threekings', 'the store is full: the oldest make room, and are named', JSON.stringify([r.why, r.gone.length]) + names());
check(r.gone.every((s) => s.time !== undefined && s.fits), 'with what they were');
box.set('something else', 'x'.repeat(200000)); for (const s of all()) S.forget(s.slot); room = 5e6; S.storeAuto(b, null); { S.store('before', S.fetchSlot('auto').text); S.forget('auto'); box.set('age-of-india-save-auto', box.get('age-of-india-save-before')); S.forget('before'); } room = full() + 10; const before = JSON.stringify([...box]); b.time = 100; const extra = await make('khatoli', 50); extra.task.long = Array.from({ length: 9000 }, () => Math.random()).join(); r = S.storeAuto(extra, null);
check(r.why === 'full' && !r.gone.length && JSON.stringify([...box].sort()) === JSON.stringify(JSON.parse(before).sort()), 'no room at all: it says so, and everything is as it was', JSON.stringify([r, names()]));
box.clear(); room = 0; r = S.storeAuto(b, null); check(r.why === 'closed', 'a browser that keeps nothing: it says so', r.why);
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
