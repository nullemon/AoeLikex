// 11. Dusk after the rain: the windows of the great fort of Chittor light up, one after another.
module.exports = { battle: 'chittor', river: 'deep', wade: false, seconds: 8, before: 1, lay: async (K) => {
  const { g } = K; K.empty(); K.noBeasts(); K.C = [161, 163]; K.C = K.P(6, 0.6); K.look(2.15, 2.6, 0.6); g.players.forEach((p) => { p.age = 3; });
  const B = g.ents.filter((e) => { const [l, w] = K.Q(e); return e.kind === 'building' && l > -8 && l < 14 && Math.abs(w) < 15; }); B.filter((e) => !e.def.line && !e.def.door).sort((a, b) => (a.type === 'town' ? 99 : K.Q(a)[0]) - (b.type === 'town' ? 99 : K.Q(b)[0])).forEach((e, k, all) => K.light(e, 0.7 + 5.4 * k / all.length, { k: 1.2 }));
  K.glitter(150, -20, 20, -20, 22, K.ramp([[1.5, 0], [6, 0.8]]), '#ffb768', 1);
  const go = (a, v, c, o = {}, t = 'villager') => K.walk(t, a, v, { cloth: c, calm: true, ...o }); go([[0.2, 11.6], [2.4, 10], [4.6, 9], [7.4, 8.4]], 0.62, 11, { load: 'wood', d: 0 }); go([[10, 4.2], [7.4, 2.6], [6, 0.8], [4.6, 0.4]], 0.6, 14, { pot: true, d: 0.6 }, 'villagerw'); go([[9, 9], [5, 6.4], [3, 2.4]], 0.6, 12, { d: 0.5 }); go([[-7.9, 13], [-8, 11.5], [-7.3, 9.9], [-5.9, 8.6], [-4.4, 7.2]], 0.6, 13, { load: 'food' }, 'villagerw');
  K.beast('cow', 4.6, 7.4, 3, 'lie', { sheet: 'cow_a' }); K.beast('dog', 6.9, 5, 7, 'lie'); K.flock('crow', 7, 14, 6, -1, -0.35, { when: 1.2, h: 2.4, up: 3.4, wide: 3, gap: 0.3 });
  K.sky([[0, 0.3, 0.2, 0, 0, 0.8, 0.8, 0.2]]); K.hour = (s) => ({ tone: K.mix([[0, '#e8a988'], [3.5, '#a987a4'], [8.6, '#7d83ba']])(s), sun: [-0.05, -0.1, 1, 'rgba(255,128,70,1)', K.ramp([[0, 0.42], [6, 0.05]])(s)], deep: 0.3 }); K.longShadows(2.3, 0.75, K.ramp([[0, 0.42], [4.5, 0]]));
  K.glide(TALL ? [[0, 1, 0, 40], [8, 1.1, 0, 0]] : [[0, 1, -60, 60], [8, 1.22, 0, 0]]);
  return B.map((e) => e.type + '@' + K.Q(e).map(Math.round)).join(' ').slice(0, 900);
} };
