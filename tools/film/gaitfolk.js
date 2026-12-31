// The same proof for the villagers (see gait.js): men and women, every second one with a load on the head.
//   node tools/film/gameplay2/film.cjs ../gaitfolk --png --out FOLDER
const base = require('./gait.js'); let src = base.lay.toString();
for (const [a, b] of [
  ["['spearman', 'swordsman', 'archer', 'guardsman', 'cholaguard', 'matchlockman', 'mavala', 'spearman']", "['villager', 'villager', 'villager', 'villager', 'villager', 'villager', 'villager', 'villager']"],
  ['K.all = { fast, slow };', "K.all = { fast, slow }; for (const l of [fast, slow]) l.forEach((u, k) => { if (k % 4 > 1) u.carry = { res: k > 3 ? 'food' : 'wood', n: 10 }; });"],
  ['run: 0.31', 'run: 0.42']]) { if (!src.includes(a)) throw new Error('gait.js has changed: ' + a); src = src.replace(a, () => b); }
module.exports = { ...base, lay: { toString: () => src } };
