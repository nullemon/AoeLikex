// 4. The guns of Ranthambore, 1569: great siege guns before the pale wall; smoke rolls from them, and a piece of it comes down, the men who wait beside them begin to run.
module.exports = { battle: 'ranthambore_akbar', colours: [0, 1], seconds: 3, before: 2.4, roll: 3.2, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4, 3); K.war(); K.need = /^wall/; K.rules.aim = undefined; K.C = [185, 178.5]; K.face(6); // forward: from the field up into the fort; w along the wall, down to the right
  const at = (x) => g.ents.find((e) => e.kind === 'building' && !e.dead && e.tx === x && e.ty === 178), W = [183, 184, 185, 186].map(at); for (const e of g.ents) if (e.kind === 'building') e.fled = false; // in the battle itself they can only be struck later
  K.gone((e) => { const [l, w] = K.I(e); return e.kind === 'node' && l < 0 && l > -14 && w > -14 && w < 14; });
  { const own = (l, w) => K.I({ x: K.P(l, w)[0], y: K.P(l, w)[1] }); K.green((l, w) => { const [f, s] = own(l, w); return f < -1 && f > -24 && s > -24 && s < 22; }, false); K.green((l, w) => { const [f, s] = own(l, w); return f < -2 && f > -24 && K.wave(l, w) > -0.75; }); } K.wild(-22, 6, 3, 18, 0.5); K.wild(-22, -12, -14, 3, 0.45);
  await K.trees([['tamarind_1', -9.6, 11.4], ['jamun_1', 7, 12.4], ['arjuna_1', 9.6, 11]]);
  const G = K.set('siegegun', 0, [[-8.2, -6], [-8, -1.9], [-8.4, 2.2]], 6, 0); K.hold(G); 
  const guns = K.set('matchlockman', 0, [[-4.6, -9.4], [-4.9, -10.7], [-4.5, -12], [-5, -13.2], [-6.3, -10], [-6.5, -11.4], [-6.2, -12.7]], 6, 0.35), run = K.set(['swordsman', 'spearman', 'swordsman'], 0, [[-3.4, 5.2], [-4.4, 6.6], [-3.6, 8], [-5.2, 5], [-6.2, 6.6], [-5.6, 8.2], [-7.2, 5.4], [-7.6, 7.4], [-7, 9], [-9.2, 6.2], [-9, 8.2], [-4.6, 9.6]], 6, 0.5);
  const wait = K.set(['guardsman', 'swordsman', 'spearman'], 0, [[-9.4, -9.4], [-9.8, -10.9], [-9.2, -12.3], [-11.1, -8.7], [-11.3, -10.2], [-11, -11.7], [-12.8, -9.4], [-12.9, -11], [-12.6, -7.8]], 6, 0.5), ride = K.set(['rajput', 'horseman'], 0, [[-13.4, -4.6], [-13.6, -2.4], [-13, 0.2], [-15.4, -3.8], [-15.6, -1.6]], 6, 0.4), E = K.set('elephant', 0, [[-12.6, 5], [-10.8, 8.8]], 6);
  const wall = K.onWall(['archer', 'archer', 'spearman'], 1, 15, (e) => !W.includes(e) && e.ty === 178 && e.tx > 173, 0.34, [74, 62]), foe = K.set(['guardsman', 'swordsman', 'spearman'], 1, [[1.4, -1.6], [1.7, -0.3], [1.3, 0.9], [2.8, -1.8], [3, 0.4], [2.7, 1.6], [4.2, -0.8], [4.4, 1.2]], 2, 0.3);
  for (const u of [...wall, ...guns]) u.def = Object.assign(Object.create(u.def), { range: 15, los: 18 }); for (const u of G) u.def = Object.assign(Object.create(u.def), { range: 15, los: 18 }); K.immortal(); K.brace(foe, 2); K.brace(guns, 6);
  K.when(-1.5, () => { K.against(guns, wall.slice(0, 7)); K.against(wall.filter((u) => u.type === 'archer'), [...guns, ...run]); for (const u of [...guns, ...wall]) u.firm = 1; });
  K.each((s) => { if (s < 1.45) for (const u of run) { u.firm = 1; u.home0 ||= [u.x, u.y]; [u.x, u.y] = u.home0; u.px = u.x; u.py = u.y; u.path = null; u.order = null; u.dir = 6; } else if (u0) { u0 = 0; for (const u of run) u.firm = 0; } }); let u0 = 1;
  for (const e of g.ents) if (e.kind === 'building' && e.owner === 1 && !W.includes(e)) e.maxHp = e.hp = 1e6;
  K.each((s) => { for (const e of W) if (e && !e.dead) e.hp = e.maxHp * (s < 1.0 ? 1 : 0.4); });
  for (const u of G) u.at0 = [u.x, u.y]; K.each((s) => { for (const u of G) { [u.x, u.y] = u.at0; u.px = u.x; u.py = u.y; u.path = null; u.dir = 6; if (s < 0.3) { u.cooldown = 5; u.order = null; } } });
  G.forEach((u, k) => K.when([0.5, 0.75, 1.3][k], () => { u.cooldown = 0; u.cd = 0; g.cmdAttack([u], W[1 + (k % 2)]); })); K.when(1.9, () => { for (const u of G) { u.order = null; u.cooldown = 99; } });
  [[1, 1.3], [2, 1.42], [0, 1.6], [3, 1.72]].forEach(([k, t]) => K.when(t, () => { if (W[k] && !W[k].dead) g.kill(W[k], 0); }));
  run.forEach((u, k) => K.when(1.5 + k * 0.05, () => g.cmdMove([u], ...K.T(2.4 - (k % 3) * 0.7, 0.1 + (k % 2) * 0.6), false))); K.when(0.6, () => K.go(ride, 1.5, 0));
  K.camera([[-1, 2.3, -3.2, -0.5], [4, 2.3, -3.2, -0.5]]);
  return K.count();
} };
