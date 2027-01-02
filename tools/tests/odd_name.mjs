// node tools/tests/odd_name.mjs: a map of the player may bear any name, also one that the saving itself uses as a mark (js/save.js). No browser.
const box = new Map(); globalThis.localStorage = { get length() { return box.size; }, getItem: (k) => (box.has(k) ? box.get(k) : null), removeItem: (k) => { box.delete(k); }, setItem: (k, v) => { box.set(k, String(v)); } };
const root = process.argv[2] ? new URL(`file://${process.argv[2]}/js/`) : new URL('../../js/', import.meta.url), get = (n) => import(new URL(n, root).href);
const { Game } = await get('game.js'), O = await get('ownmap.js'), S = await get('save.js'); let faults = 0;
for (const name of ['@ents@', 'My map', '"ents":"@ents@"']) {
  let why = ''; try {
    const s = new O.Sketch(O.SIZES[0], 'ganges', name), g = new Game({ ownMap: s.data ? s.data() : O.write(s), seed: 3 }); g.time = 90; const text = S.freeze(g, null), b = S.thaw(text).game;
    if (b.ents.length !== g.ents.length || b.players.length !== g.players.length) why = 'not the same match'; if (S.store('mine', text) || !S.look('mine').fits || S.thaw(S.fetchSlot('mine').text).game.ents.length !== g.ents.length) why ||= 'not kept in a place';
  } catch (e) { why = String(e.message).slice(0, 120); }
  console.log(why ? '  FAULT' : '  ok   ', `a match on a map named ${name} is saved and opened`, why); if (why) faults++;
}
console.log(faults ? `${faults} FAULTS` : 'all well'); process.exit(faults ? 1 : 0);
