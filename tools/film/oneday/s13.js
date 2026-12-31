// 12. Night on the Ganges again: the same lamp, fireflies, the boat comes home; the name.
const bank = require('./bank.js');
module.exports = { place: 'ganges', age: 1, river: 'deep', wade: false, seconds: 10, before: 2, lay: `async (K) => { const q = await (${bank.toString()})(K, true);
  K.light(q.home, -99, { r: 5.6, k: 1.6 }); K.light(q.left, -99, { k: 1.4, r: 4.4 }); K.light(q.far, -99, { k: 1.4, r: 4 }); K.shine([[5.6, -1.2, 60, 3, 2.2]]);
  K.walk('fisher', [[16, -3.6], [9, -4.4], [2, -3.2], [-0.6, -1.6]], (s, d) => 1.0 * Math.max(0.12, 1 - Math.max(0, d - 13) / 5), { cloth: 12, calm: true });
  K.stand('villagerw', 3.4, 7.6, 5, 'idle', { cloth: 13, rest: '' }); K.stand('villager', 6.6, 7.9, 3, 'idle', { cloth: 11, rest: 3 });
  K.mist({ where: 'water', thick: () => 0.3, col: '#8fa6d0', under: 0.5, up: 12, blur: 40 }); K.fireflies(70, -17, 17, -1, 15, K.ramp([[0, 0.7], [3, 1]])); K.fireflies(22, -14, 16, -14, -8);
  K.hour = () => ({ grey: 0.2, tone: '#39488a', lift: ['#141f40', 0.5], bloom: 1.2 });
  K.glide(TALL ? [[0, 1, 300, 20], [10, 1.12, 260, 60]] : [[0, 1.02, 60, -10], [10, 1.2, -60, 20]]);
  return q.no; }` };
