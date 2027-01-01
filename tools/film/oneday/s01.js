// 1. Blue before dawn on the Ganges: one lamp; a boat glides through the mist of the river.
const bank = require('./bank.js');
module.exports = { place: 'ganges', age: 1, river: 'deep', wade: false, seconds: 7.6, before: 2, lay: `async (K) => { const q = await (${bank.toString()})(K, false);
  K.light(q.home, 1.5, { r: 4.6, k: 1.5, up: 1.3 }); K.walk('villagerw', [[1.2, 9], [2.6, 7.9], [3.9, 7.1]], 0.9, { cloth: 13, calm: true, from: -1.9, look: 5, d: 0, rest: '' }); K.beast('hen', 6.6, 8.2, 2, 'stand');
  K.walk('fisher', [[-10, -6.6], [-4, -5], [4, -3.4], [20, -2.8]], 1.35, { cloth: 12, calm: true });
  K.mist({ where: 'water', thick: () => 0.62, col: '#a9bedb', under: 0.4, up: 14, blur: 40 }); K.mist({ where: [[-9, 3, 7, 0.7], [11, 2.4, 7, 0.6], [1, 1.6, 5, 0.4]], thick: () => 0.5, col: '#a9bedb', speed: 0.7 });
  K.hour = (s) => ({ grey: 0.18, tone: K.mix([[0, '#4a62a0'], [8.6, '#6478b0']])(s), lift: ['#14203c', 0.4], deep: 0.25 });
  K.glide(TALL ? [[0, 1.1, 30, 0], [7.6, 1, -10, 0]] : [[0, 1.2, -60, 0], [7.6, 1, 60, 30]]);
  K.flock('egret', 9, 1.6, -0.2, 1, -0.5, { when: 3.3, up: 3.4, wide: 2.2, gap: 0.13 }); delete q.home; delete q.left; delete q.far; delete q.low; delete q.under; return q; }` };
