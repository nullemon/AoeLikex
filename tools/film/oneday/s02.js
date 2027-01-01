// 2. First sun on the Kaveri: the fisherman throws his net, white egrets rise from the palms' bank.
module.exports = { place: 'kaveri', age: 1, river: 'deep', wade: false, seconds: 7.2, before: 2, lay: async (K) => {
  K.empty(); K.noBeasts(); K.C = [197.6, 99.6]; K.clear(-30, 30, -30, 30, (e) => e.kind === 'node' && e.type !== 'tree'); K.look(2.05, 1.6, 0.8);
  const u = K.stand("fisher", 1.4, 0.4, 0, 'net', { cloth: 13, t: 1.4 });
  K.flock('egret', 11, 7, 4, -1, -0.45, { when: 3, up: 4, wide: 3, gap: 0.16 });
  K.mist({ where: 'water', thick: K.ramp([[0, 0.95], [7.2, 0.62]]), col: '#ffe6c8', under: 0.4, up: 12, blur: 40 });
  const warm = K.ramp([[0.8, 0], [5.4, 1]]); K.glitter(480, -18, 14, -12, 12, warm, '#ffd890'); K.beast('buck', -1.5, -9.6, 7, 'graze'); K.beast('doe', 0.4, -10.6, 3, 'graze'); K.beast('doe', 1.6, -9.2, 7, 'stand'); K.beast('doe', -3.4, -10.4, 1, 'graze'); K.beast('buck', 5, -10.2, 3, 'stand'); const b = K.beast('buffalo', 4.9, 2.1, 3, 'lie'); K.beast('egret', 4.9, 2.1, 3, 'stand', { on: b }); K.beast('buffalo', 3.2, -1.4, 2, 'lie'); K.beast('buffalo', -3.6, 3.9, 7, 'lie'); K.decors([['lotus', -0.8, 2.6], ['pads', 0.2, 3.1], ['reeds1', -5.2, 1], ['reeds2', 2.8, 4.6]]); K.beast('egret', 6.2, 3.8, 3, 'stand'); K.beast('egret', 4.4, 4.9, 3, 'peck');
  K.longShadows(2.2, 0.7, () => 0.4); K.mist({ where: [[-9, -5, 7, 0.8], [6, -6, 8, 0.7], [-7, 7, 7, 0.7]], thick: K.ramp([[0, 0.55], [7.2, 0.3]]), col: '#ffd9bd', speed: 0.7 }); K.hour = (s) => ({ tone: K.mix([[0, '#7f87bd'], [2.4, '#a98fae'], [5.2, '#eab79c']])(s), gain: K.mix([[0, '#0c0c10'], [4.6, '#181414']])(s), sun: [-0.02, -0.14, 1, 'rgba(255,160,84,1)', 0.08 + 0.26 * warm(s)], deep: 0.12 + 0.22 * warm(s), warm: ['#ff9a58', 0.12 * warm(s)] });
  K.glide(TALL ? [[0, 1, 0, 0], [7.2, 1.1, 0, 0]] : [[0, 1.2, 0, 0], [7.2, 1, 0, -10]]);
  return { C: K.C, wet: [[-10, 0], [-5, 0], [0, 0], [5, 0], [10, 0], [0, -6], [0, -3], [0, 3], [0, 6]].map(([l, w]) => K.floor(...K.P(l, w))).join() };
} };
