// 1. Five hundred elephants, about 305 BCE: the war elephants of Magadha go into the line of spears and pikes. It opens round the first of them; those before it leap aside, nobody lies on the ground.
module.exports = { battle: 'seleucus', colours: [0, 1], seconds: 3, before: 3.4, lay: async (K) => {
  const { g } = K; K.empty(); K.age(2, 2); K.C = [197, 185]; K.war(); K.face(7);
  K.gone((e) => { const [l, w] = K.Q(e); return e.kind === 'building' && Math.abs(l) < 13 && Math.abs(w) < 15; }); K.clear(-9, 9.5, -9.5, 9.5);
  K.wild(-22, -5, -16, -5, 0.5); K.wild(5, 22, 6, 18, 0.6); K.wild(-20, -8, 5, 18, 0.5);
  for (const [l, w, look] of [[7.6, -9.4, 0], [10.4, -7.6, 1], [11.6, -11.4, 2]]) K.house('house', l, w, { owner: 1, look, r: 2 });
  await K.trees([['mango_1', -8.5, -7], ['mango_2', 5.4, -10.6], ['jamun_1', -10.8, 6.4], ['mango_3', -3.4, 11.4], ['palash_1', 9.6, 8.8], ['palash_2', 7.4, 10.8], ['arjuna_1', 10.2, 5.4]]);
  // ---- ours, from the left: the king's elephant ahead, six more in a wedge, foot between them
  const lead = K.man('chandraguptaking', 0, -5, -0.6), E = [lead, ...K.set('elephant', 0, [[-6.2, -4.6], [-6.6, 3.4], [-9.4, -8], [-9.6, 7], [-10.6, 0.4], [-12.8, -4.6]])];
  const foot = K.set(['swordsman', 'spearman', 'swordsman'], 0, [[-6.2, -2.4], [-7.2, -1.2], [-7.4, 0.9], [-8.4, -2.8], [-8.8, 2.1], [-8, -6.2], [-9.2, -5], [-8.3, 5.2], [-9.7, 4.4], [-10.9, 2.3], [-11.2, -1.7], [-10.6, -3], [-12.1, 5.2], [-13, 1.8], [-13.2, -1.4], [-11.6, -6.7], [-12.3, 3.7], [-12.8, 0.2], [-14.2, 4.4], [-14.4, -3], [-11, 9], [-8.2, -9.6], [-10, -10.4], [-9.4, -11.4], [-11.6, -9.2], [-7.4, -8.4], [-11.4, -7.8]], 7);
  const bows = K.set('archer', 0, [[-9.4, 8.8], [-8.4, 9.8], [-10.4, 10.1], [-7.4, 8.9], [-9.1, 11.2], [-7.4, 11]], 7);
  // ---- theirs: spears in front, the long pikes behind, bent; bows behind
  const line = []; for (let r = 0; r < 4; r++) for (let k = -7; k <= 7; k++) { const w = k * 1.18 + (r % 2) * 0.55 + (K.rnd() - 0.5) * 0.3, l = 1.2 + r * 1.2 + w * w * 0.02 + (K.rnd() - 0.5) * 0.45; if (r === 3 && Math.abs(k) < 3) continue; line.push(...K.set(r > 1 && Math.abs(k) < 6 ? 'phalangite' : 'spearman', 1, [[l, w]], 3, 0.1)); }
  const post = K.set('archer', 1, [[7.4, -4.4], [8.4, -3.2], [7.7, -1.7], [8.9, -5.4], [8.9, -0.6]], 3);
  for (const u of [...post, ...bows]) u.def = Object.assign(Object.create(u.def), { range: 14, los: 16 });
  for (const u of line) u.def = Object.assign(Object.create(u.def), { space: 0.44 }); K.immortal(); K.brace(line, 3); K.brace(post, 3); K.brace(bows, 7); K.pace(E, 1.95); K.pace(foot, 2);
  K.when(-9, () => { K.go(E, 22, 0); K.go(foot, 20, 0); }); K.when(-1.5, () => { K.against(bows, line.slice(9, 15)); K.against(post, foot); for (const u of [...bows, ...post]) u.firm = 1; });
  K.flee(E, line, { reach: 2.3, side: 1.3, far: 5 });
  K.when(0.4, () => { const near = line.filter((u) => !K.off.has(u)); K.against(foot.slice(0, 13), near); });
  K.camera([[-1, 2.3, 0.6, -0.2], [4, 2.3, 0.6, -0.2]]);
  K.lead = lead;
  return K.count();
} };
