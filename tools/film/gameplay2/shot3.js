// 3. A fort on its hill in the Sahyadri (Vajragad beside Purandar), late light: ours climb to the gate over the saddle and along the slope below; archers upon the wall and in the towers shoot down.
module.exports = { battle: 'purandar1665', seconds: 4, before: 2.5, lay: async (K) => {
  const { g } = K, mid = [K.Z / 2, K.Z / 2]; K.C = mid; K.empty(); K.age(4); K.war();
  for (const e of g.ents) if (e.kind === 'building' && K.Q(e)[0] > 16) { e.owner = 1; e.seen = true; } K.gone((e) => e.kind === 'building' && K.Q(e)[0] > 37); // what was the Mughal camp outside the picture
  K.clear(-2, 24, 3.5, 14); for (const e of g.ents) if (e.kind === 'building') g.stand(e, true);
  const T = [[25.5, 3.6], [29.6, -2.4], [21.6, 2.4]].map(([l, w]) => K.house('tower', l, w, { owner: 1, r: 2 })).filter(Boolean), H = [[30, 0.6], [32, 4], [28.5, 3.2]].map(([l, w], k) => K.house('house', l, w, { owner: 1, r: 2, look: k })).filter(Boolean);
  K.scatter(['tree', 'stone'], 2, 15, -6, 2.6, 16, 1.7); K.scatter(['stone', 'tree', 'berry'], 6, 19, 12.5, 17, 9, 1.8);
  const gate = g.ents.find((e) => e.kind === 'building' && e.def.door && e.owner === 1), hero = K.man('tanaji', 0, 18.6, 7.6), up = K.host(['mavala', 'mavala', 'swordsman'], 0, 20.8, 9, 3.4, 11, 0.78, { bend: 0.6 }), A = [...up, ...K.host(['mavala', 'swordsman', 'spearman'], 0, 12.2, 13, 4.2, 11.8, 0.86, { holes: 0.05 })], B = K.host(['mavala', 'spearman'], 0, 26, 10, 10.2, 14.8, 0.82), bow = K.host('archer', 0, 15.4, 5, 10.8, 14, 1.0), S = K.host(['mavala', 'swordsman'], 0, 20, 7, 0.4, 3.4, 0.95);
  const D = [], W = K.onWall(['archer', 'archer', 'archer', 'spearman'], 1, 26, (e, l, w) => w > 2 || l < 25); for (let k = 0; k < 160 && D.length < 34; k++) { const l = 21 + K.rnd() * 13, w = -3 + K.rnd() * 13; if (K.free(...K.P(l, w)) && K.inside(l, w)) D.push(K.man(k % 4 ? 'archer' : 'spearman', 1, l, w)); }
  const guard = K.host(['spearman', 'swordsman', 'guardsman'], 1, 20.8, 3, 5.4, 11.6, 0.8);
  K.tough([...A, ...B, ...S, ...bow, hero], 6); K.tough(guard, 0.6); K.hold(D);
  K.when(-9, () => { K.go([hero, ...A], 9, -0.2, true); K.go(B, 3.2, -3, true); K.go(S, 5, 1.2, true); K.against(bow, W); K.against(W.filter((u) => u.type === 'archer'), A); K.against(D.filter((u) => u.type === 'archer'), A); for (const u of [...W, ...D]) u.firm = 1; K.go(guard, -3, 0, true); });
  K.when(1.4, () => { if (gate) g.cmdAttack(K.live(A).filter((u, k) => k % 3 === 0 && K.I(u)[0] > 17), gate); }); K.fell(A.filter((u, k) => k % 9 === 4), -1.2, 4); K.fell(W.filter((u, k) => k % 8 === 3), 0.5, 3.6);
  for (const u of W) { const y = u.up; K.each(() => { if (u.dead && !u.over) { u.over = 1; } u.up = y; }); }
  K.camera([[-0.4, 1.86, 19.2, 5.8], [0.7, 1.96, 19.6, 5.8], [4.4, 2.8, 21.0, 5.4]]);
  K.light = { tone: ['#ffd3a0', 0.55], sun: [-0.05, 0.05, 1, '#ff7a28', 0.55], edge: 0.3 };
  return { ...K.count(), T: T.length, H: H.length, D: D.length, W: W.length, A: A.length, B: B.length, S: S.length, guard: guard.length };
} };
