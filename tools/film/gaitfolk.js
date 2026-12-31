// The same proof for the villagers (see gait.js): men and women, every second one with a load on the head.
//   node tools/film/gameplay2/film.cjs ../gaitfolk --png --out FOLDER
//   KINDS=khandait,robber node tools/film/gameplay2/film.cjs ../gaitfolk --png --out FOLDER        any other people or animals, up to eight kinds
const base = require('./gait.js'); let src = base.lay.toString();
const own = process.env.KINDS && process.env.KINDS.split(','), eight = own && [0, 1, 2, 3, 4, 5, 6, 7].map((k) => own[k % own.length]);
for (const [a, b] of [
  ["['spearman', 'swordsman', 'archer', 'guardsman', 'cholaguard', 'matchlockman', 'mavala', 'spearman']", own ? JSON.stringify(eight) : "['villager', 'villager', 'villager', 'villager', 'villager', 'villager', 'villager', 'villager']"],
  ['K.all = { fast, slow };', "K.all = { fast, slow }; for (const l of [fast, slow]) l.forEach((u, k) => { if (u.type === 'villager' && k % 4 > 1) u.carry = { res: k > 3 ? 'food' : 'wood', n: 10 }; });"],
  ['run: 0.31', 'run: 0.42']]) { if (!src.includes(a)) throw new Error('gait.js has changed: ' + a); src = src.replace(a, () => b); }
module.exports = { ...base, lay: { toString: () => src } };
