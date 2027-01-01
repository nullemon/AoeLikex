// 4. The fields below Chittor: reapers, a cart of straw, oxen and white egrets.
module.exports = { battle: 'chittor', seconds: 6.4, before: 3, lay: async (K) => {
  K.empty(); K.noBeasts(); K.C = [107, 215]; K.look(2.8, 0.8, 2.4); K.clear(-15, 15, -16, 16, (e) => e.kind === 'node' && e.type !== 'tree'); if (K.g.task && K.g.task.foe) K.g.task.foe.dress = [];
  K.wild(-16, 16, -12, 16, 0.62); K.sky([[0, 0.2, 0.62, 0, 0, 0, 0, 0]]);
  const at = (l, w, d, what, c, t = 'villager') => K.stand(t, l, w, d, what, { cloth: c });
  at(-3.7, 0.7, 0, 'reap', 11); at(-2.5, 1.9, 0, 'reap', 14, 'villagerw'); at(-1.5, 3, 0, 'reap', 12); at(1.3, 5.6, 0, 'reap', 10); at(2.6, 6.8, 0, 'reap', 13, 'villagerw'); at(3.9, 7.9, 0, 'reap', 15); at(-1.9, -4.5, 2, 'hoe', 13); at(-0.4, -3.1, 2, 'hoe', 11);
  K.walk('villagerw', [[-12, 6.4], [-7, 5.6], [-1, 6.4], [6, 2], [12, 1.4]], 0.7, { cloth: 15, load: 'food', calm: true, d: 7 }); K.walk('villager', [[-13, 7], [-7, 6.2], [-1, 7], [6, 2.6], [12, 2]], 0.7, { cloth: 10, load: 'food', calm: true, d: 5.4 });
  K.decors([['haystack', 9.6, -4.6], ['haystack', 11, -3.4]]); K.beast('cow', 8.6, 6, 3, 'graze', { sheet: 'ox' }); K.beast('cow', 10.6, 7.4, 2, 'lie', { sheet: 'cow_a' }); K.beast('egret', 7.7, 6.6, 3, 'peck'); K.beast('egret', 9.5, 5.1, 1, 'stand');
  const no = await K.trees([['mango_2', -11, 3], ['neem_1', 11.8, -7], ['tamarind_1', -10, -8.6], ['mango_1', 6.6, -9.4], ['shisham_1', 13, 4], ['jamun_1', -9.4, 11]].filter((q) => K.R.sprites.man.nodes[q[0]]));
  K.hour = () => ({ tone: '#ffe6c2', gain: '#201e1a', sun: [0, -0.2, 0.8, 'rgba(255,186,110,1)', 0.2], deep: 0.42 }); K.longShadows(1.9, 0.6, () => 0.42);
  K.glide(TALL ? [[0, 1.12, -120, 0], [6.4, 1, -60, 0]] : [[0, 1, -170, 0], [6.4, 1.1, 60, 0]]); return { no, f: ((await import('/js/flora.js')).flora(K.M).fields || []).map((f) => [f.kind ?? f.crop ?? f.type, f.w, f.h, ...K.Q({ x: f.x + f.w / 2, y: f.y + f.h / 2 }).map((n) => +n.toFixed(1))]).filter((q) => Math.abs(q[3]) < 16 && Math.abs(q[4]) < 18) };
} };
