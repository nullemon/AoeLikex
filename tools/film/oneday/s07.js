// 7. An elephant and its keeper's boy walk through the tall silver grass by the Kaveri; it parts and closes behind them.
module.exports = { place: 'kaveri', age: 2, river: 'deep', seconds: 7, before: 3, lay: async (K) => {
  K.empty(); K.noBeasts(); K.C = [150, 124]; K.look(2.8, 1.6, 0); K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 16 && Math.abs(w) < 18 && e.kind !== 'unit'; }); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 18 && Math.abs(w) < 18; });
  K.wild(-22, 22, -20, 20, 0.95);
  const way = (d) => [[-12.6, -12.6 + d], [6, 6 + d], [16, 16 + d]]; K.walk('harsha', way(-0.6), 1.1, { cloth: 11, d: 14 }); K.walk('elephant', way(-0.9), 1.1, { cloth: 11, d: 9.5 });
  K.flock('egret', 6, 4, -1, 1, -0.5, { when: 2.8, up: 3.4, wide: 2.4, gap: 0.2 });
  const no = await K.trees([['palmyra_1', -9, -9], ['palmyra_2', 7.6, -8.4], ['coconut_1', 11, -5], ['banyan_2', -12.6, 9.6]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.hour = () => ({ tone: '#fff2de', gain: '#1e1c18', sun: [1, -0.2, 0.8, 'rgba(255,206,140,1)', 0.16], deep: 0.32 }); K.sky([[0, 0.2, 0.42, 0, 0, 0, 0, 0]]);
  K.glide(TALL ? [[0, 1.1, 0, 0], [7, 1, 60, 60]] : [[0, 1.1, -130, -80], [7, 1, 200, 110]]); return { no };
} };
