// 1. Blue before dawn on the Ganges: one lamp; a boat glides through the mist of the river.
const bank = require('./bank.js');
module.exports = { place: 'ganges', age: 1, river: 'deep', wade: false, seconds: 7.6, before: 2, lay: `async (K) => { const q = await (${bank.toString()})(K, false);
  K.light(q.home, 0.9, { r: 5, k: 1.5, up: 1.6 });
  K.walk('fisher', [[-9.6, -12.2], [-5.6, -10.2], [0, -7.4], [9, -5.2], [20, -4.2]], 1.35, { cloth: 12, calm: true });
  K.mist({ where: 'water', thick: () => 0.62, col: '#a9bedb', under: 0.4, up: 14, blur: 40 }); K.mist({ where: [[-9, 3, 7, 0.7], [11, 2.4, 7, 0.6], [1, 1.6, 5, 0.4]], thick: () => 0.5, col: '#a9bedb', speed: 0.7 });
  K.hour = (s) => ({ grey: 0.18, tone: K.mix([[0, '#4a62a0'], [8.6, '#6478b0']])(s), lift: ['#1c2c50', 0.5] });
  K.glide(TALL ? [[0, 1.1, 30, 0], [7.6, 1, -10, 0]] : [[0, 1.2, -60, 20], [8.6, 1.02, 60, -10]]);
  delete q.home; delete q.left; delete q.far; delete q.low; delete q.under; return q; }` };
