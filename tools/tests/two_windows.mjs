// node tools/tests/two_windows.mjs: the same game open in two windows at once, and games that cannot be read (js/save.js). Each window has its own copy of the program, the store is one. No browser.
let room = 5e6; const box = new Map(), full = () => [...box].reduce((n, [k, v]) => n + k.length + v.length, 0);
globalThis.localStorage = { get length() { return box.size; }, getItem: (k) => (box.has(k) ? box.get(k) : null), removeItem: (k) => { box.delete(k); }, setItem: (k, v) => { const was = box.get(k); box.delete(k); if (full() + k.length + v.length > room) { if (was !== undefined) box.set(k, was); throw new Error('full'); } box.set(k, v); } };
const { Game } = await import('../../js/game.js'), { summon } = await import('../../js/campaigns.js'), S = await import('../../js/save.js');
let faults = 0; const check = (ok, what, more = '') => { console.log(ok ? '  ok   ' : '  FAULT', what, ok ? '' : more); if (!ok) faults++; };
const all = () => S.AUTOS.map(S.look).filter(Boolean), times = () => all().map((s) => Math.round(s.time)).sort((a, b) => a - b).join(' ');
let clock = 1.7e12; Date.now = () => (clock += 1000); await summon('threekings');
const open = (slot) => S.thaw(S.fetchSlot(slot).text).game;

for (const mission of [null, 'threekings']) {
  const what = mission ? 'a battle' : 'an open match'; box.clear();
  const first = new Game(mission ? { seed: 3, difficulty: 'easy', mission } : { seed: 5, size: 161, difficulty: 'easy' }); first.time = 1200; S.storeAuto(first, null);
  const a = open('auto'), b = open('auto'); // "Continue" in two windows
  b.time = 3600; S.storeAuto(b, null); S.storeAuto(a, null); // the window that was forgotten in the background is closed
  check(times() === '3600', `${what}: a window that only stood open takes nothing away`, times());
  b.time = 3660; S.storeAuto(b, null); a.time = 1260; S.storeAuto(a, null); check(times() === '1260 3660', `${what}: played on in both, both are kept`, times());
  for (let n = 1; n < 5; n++) { b.time += 60; S.storeAuto(b, null); a.time += 60; S.storeAuto(a, null); } check(times() === '1500 3900', `${what}: and it stays at these two`, times());
  S.forgetMatch(a); check(times() === '3900', `${what}: one that is over takes only its own away`, times());
}
{ // an earlier state of the same match, opened from a place of the player's, in the same window: as always, one save for the match
  box.clear(); const g = new Game({ seed: 5, size: 161, difficulty: 'easy' }); g.time = 600; S.storeAuto(g, null); S.store('mine', S.freeze(g, null)); g.time = 1800; S.storeAuto(g, null);
  const back = open('mine'); back.time = 660; S.storeAuto(back, null); check(times() === '660', 'an earlier place opened again goes on as the same match', times());
}
{ // a game that cannot be opened is put aside. If there is no room for that, it stays where it is
  box.clear(); box.set('age-of-india-save-auto', 'x'.repeat(1000)); room = full(); S.aside('auto'); check([...box.values()].some((v) => v.length === 1000), 'a broken game is not lost when the store is full', JSON.stringify([...box.keys()]));
  room = 5e6; S.aside('auto'); check(box.has('age-of-india-save-aside') && !box.has('age-of-india-save-auto'), 'with room it lies aside');
}
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
