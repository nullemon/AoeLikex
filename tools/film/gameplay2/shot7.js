// 7. Night: lanterns, torches, a camp; riders fall upon it. The country round Narrai; Rani Durgavati had wished to go against the camp by night.
module.exports = { battle: 'narrai2', seconds: 4.5, before: 2.2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); K.C = K.P(-24, -36); K.gone((e) => e.kind === 'building' && Math.hypot(e.x - K.C[0], e.y - K.C[1]) < 34); K.clear(-26, 20, -20, 20); K.war(); K.marks((m) => Math.hypot(m.x - K.C[0], m.y - K.C[1]) < 30); if (g.task && g.task.foe) g.task.foe.dress = [];
  const tents = []; for (const [l, w] of [[0, -8], [5.5, -10.5], [11, -7], [-1.5, 8.5], [4.5, 6], [10.5, 9.5], [6.5, -2.6], [12.5, 1.5], [17, -3], [17, 6], [1, 15], [8, 15.5], [-3, -14.5], [3, -17], [10, -15]]) { const t = K.house('camp', l, w, { owner: 1, r: 1 }); if (t) tents.push(t); }
  const lamps = [], fire = (l, w, r = 3.4) => { const [x, y] = K.P(l, w); lamps.push({ x, y, r }); }; for (const [l, w] of [[2.4, -4.6], [2, 2.6], [8, 2.4], [8.4, -6.4], [13.6, -2.2], [6.4, 10.4], [-2.4, -11], [13.6, 6], [1, 11.6], [14, -11]]) { K.decor(K.rnd() < 0.5 ? 'cookplace_ochre' : 'cookplace_white', l, w); fire(l, w, 5); }
  for (const [n, l, w] of [['campspears', 3.4, -6.4], ['campbales', 7.4, 5], ['armsrack_ochre', 9.6, -4.4], ['campspears', 10.4, 4], ['armsrack_white', 0.6, 5], ['campbales', 3.8, -12.6], ['campspears', 14.8, 1.4], ['armsrack_ochre', 5, 12.6], ['woodpile', 9.4, 0.6], ['lamp', 1.2, -1.2], ['lamp', 6, 1.2], ['lamp', 11, -2.4], ['pots', 3.2, -3.4]]) K.decor(n, l, w); fire(1.2, -1.2, 4); fire(6, 1.2, 4); fire(11, -2.4, 4);
  const lead = K.man('durgavati', 0, -0.4, 0.4), R = [...K.host(['rajput', 'horseman'], 0, -1.6, 11, -11, 11, 1.62).filter((u) => Math.hypot(u.x - lead.x, u.y - lead.y) > 1.6 || (K.gone((e) => e === u), false))], foot = K.host(['swordsman', 'spearman'], 0, -9, 9, -13, 13, 1.15);
  const D = []; for (let k = 0; k < 500 && D.length < 150; k++) { const l = 1.4 + K.rnd() * 19, w = -15 + K.rnd() * 31, p = K.P(l, w); if (!K.free(...p) || D.some((u) => Math.hypot(u.x - p[0], u.y - p[1]) < 0.7)) continue; D.push(K.man(['spearman', 'swordsman', 'archer', 'matchlockman', 'guardsman'][k % 5], 1, l, w)); }
  K.tough([lead, ...R, ...foot], 6); K.tough(D, 0.45);
  K.when(-9, () => { K.go(R, 17, 0, true); K.go([lead], 12, 0, true); K.go(foot, 16, 0, true); const near = D.filter((u) => K.I(u)[0] < 9), far = D.filter((u) => K.I(u)[0] >= 9); K.against(near.filter((u, k) => k % 3), R); K.go(near.filter((u, k) => !(k % 3)), 9, 0); K.go(far, -7, 0, true); });
  K.trample(R, D, { reach: 0.85, side: 0.42, far: 0.5 });
  K.each((s) => { for (const [k, t] of [[4, -1.5], [0, 0.6]]) { const e = tents[k]; if (e && !e.dead && s > t) e.hp = e.maxHp * Math.max(0.12, 0.6 - (s - t) * 0.12); } });
  K.rules.night = () => 1; K.rules.lights = () => [...lamps, ...R.filter((u, k) => !(k % 5) && !u.dead).map((u) => ({ x: u.x, y: u.y, r: 3 })), ...[4, 0].map((k) => tents[k]).filter((e) => e && e.hp < e.maxHp * 0.6).map((e) => ({ x: e.x, y: e.y, r: 4.6 }))];
  K.camera([[-0.4, 1.5, 3, 0], [0.8, 1.6, 3, 0], [4.6, 3, 4.0, 0.2]]);
  K.light = { gain: '#3c3c3c', tone: ['#8ea4ee', 0.5], edge: 0.35 };
  return { ...K.count(), tents: tents.length };
} };
