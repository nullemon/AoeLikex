// 1. The first 1.2 seconds stand behind the tearing cloth of the shadow theatre (docs/next-work-31-gameplay.md); then straight in: a great war elephant in the middle of the picture, seen from the side, walks to the right into the enemy's line, others behind it on both sides; men are thrown down, a gap opens. Tarain, golden morning. In front of ours: Govind Rai of Delhi on his elephant.
module.exports = { battle: 'tarain', seconds: 5.2, before: 1, lay: async (K) => {
  K.empty(); K.age(3); K.C = [K.Z / 2, K.Z / 2]; K.clear(-24, 28, -26, 26); K.war(); K.wild(-26, 30, -24, 24, 0.6); K.scatter(['tree', 'tree', 'stone'], -11, 15, -13, -8.6, 13, 1.9); K.scatter(['tree', 'stone'], -11, 15, 9.6, 14, 10, 2);
  const lead = K.man('govindrai', 0, -3.2, 0.5), E = [lead, ...[[-5.4, -3.6], [-4.7, 4.6], [-7.6, 0.9], [-6.9, -7.6], [-7.4, 8.7], [-10.4, -4.6], [-10.2, 5.4], [-12.4, 1.6], [-10.6, -11]].map(([l, w]) => K.man('elephant', 0, l - 0.9, w))].filter(Boolean);
  const foot = K.host(['swordsman', 'spearman', 'guardsman', 'archer'], 0, -5.4, 9, -14, 14, 1.12, { bend: 1.3 }), ride = [...K.host(['rajput', 'horseman'], 0, -2.6, 5, -14, -6, 1.7), ...K.host(['horseman', 'rajput'], 0, -2.6, 5, 7, 14, 1.7), ...K.host(['rajput', 'horseman'], 0, -14.6, 6, -14, 14, 1.8)];
  const line = K.host(['spearman', 'swordsman', 'cholaguard', 'spearman'], 1, 2.6, 8, -14, 14, 0.8, { bend: 0.9 }), bows = K.host('archer', 1, 10.6, 2.6, -14, 14, 0.95);
  const back = [...K.host('horseman', 1, 13.6, 4, -14, 14, 1.7), ...K.host(['swordsman', 'spearman', 'archer', 'guardsman'], 1, 14.6, 11, -14, 14, 0.76, { holes: 0.05 }), ...[[14, -5], [15.4, 4.4], [13.6, 10.4]].map(([l, w]) => K.man('elephant', 1, l, w))].filter(Boolean), soft = [...line, ...bows, ...back.filter((u) => u.def.cls === 'inf' || u.def.cls === 'archer')];
  K.tough([...E, ...foot, ...ride], 20); K.hold(line); K.hold(bows);
  K.when(-9, () => { K.go(E, 26); K.go(foot, 9, 0, true); K.go(ride, 14, 0, true); K.go(back, -16, 0, true); K.go(line, -4, 0); });
  K.when(0.5, () => { K.go(line.filter((u, k) => k % 3), -4, 0, true); K.against(line.filter((u, k) => k % 3 === 0), E); K.against(bows, E); }); K.trample(E, soft, { reach: 1.4, side: 0.95 }); K.trample(ride, line, { reach: 0.8, side: 0.4, far: 0.5 });
  K.when(2.4, () => K.against(foot, line)); K.when(3, () => K.against(back.filter((u) => u.type !== 'elephant' && K.I(u)[0] < 15), [...E, ...ride, ...foot])); K.when(3.4, () => K.against(ride, back)); K.lead = lead;
  K.camera([[-0.4, 3, -1.75, -0.7], [0.1, 3, -1.2, -0.6], [1.35, 2.3, 0.4, -0.2], [5.4, 2.95, 4.7, 0]]); // 3 is as near as the game's own zoom goes
  K.light = { tone: ['#ffe6bc', 0.55], sun: [-0.05, -0.15, 0.95, '#ffa23c', 0.62], edge: 0.28 };
  return K.count();
} };
