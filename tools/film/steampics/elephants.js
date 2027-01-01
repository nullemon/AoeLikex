// 1. Five hundred elephants, about 305 BCE: the war elephants of Magadha go into the line of spears and pikes, seen as near as the game goes. The line is close and it breaks: round the first elephant the men leap aside. Nobody lies on the ground.
module.exports = { battle: 'seleucus', colours: [0, 1], seconds: 3, before: 2.6, lay: async (K) => {
  const { g } = K; K.empty(); K.age(2, 2); K.C = [197, 185]; K.war(); K.face(7);
  K.gone((e) => { const [l, w] = K.Q(e); return e.kind === 'building' && Math.abs(l) < 13 && Math.abs(w) < 15; }); K.clear(-12, 12, -12, 12);
  K.trodden((l, w) => (Math.abs(l) < 12 && Math.abs(w) < 12 ? 1.5 - Math.abs(l - 0.6) * 0.32 - Math.abs(w) * 0.05 + K.wave(l, w) * 0.55 : -1)); K.wild(-16, -4.5, -12, -4, 0.45); K.wild(4, 16, 4.5, 14, 0.6);
  await K.trees([['mango_1', -5.4, -5.2], ['tamarind_1', -7.4, -4.4], ['mango_2', -6.6, -7], ['neem_1', 6.4, 8.4], ['jamun_1', 7.8, 7], ['palash_1', -7.4, 8.6]]);
  const lead = K.man('chandraguptaking', 0, -3.4, 0.1), E = [lead, ...K.set('elephant', 0, [[-5.1, -3.7], [-5.5, 3.5], [-7.8, -0.6], [-9, 6]], 7, 0)];
  const foot = K.set(['swordsman', 'spearman', 'swordsman'], 0, [[-4.6, -1.7], [-5.2, 1.5], [-6, -2], [-6.3, 1], [-4.5, 5.6], [-5.5, 6.4], [-6.9, 2.2], [-7.2, -2.7], [-4.3, -5.6], [-5.4, -6.4], [-6.6, 5.4], [-8.3, 1.4], [-8.6, -3.4], [-9.2, 3]], 7, 0.3);
  // theirs: four ranks, man beside man, bent and uneven as men stand
  const line = []; for (let r = 0; r < 4; r++) for (let k = -8; k <= 8; k++) { if (r === 3 && k * k % 5 === 1) continue; const w = k * 1.05 + (r % 2) * 0.5 + (K.rnd() - 0.5) * 0.3, l = 1 + r * 1.12 + w * w * 0.014 + 0.38 * Math.sin(k * 0.9 + r * 2.1) + (K.rnd() - 0.5) * 0.5; line.push(...K.set(r > 1 && (k * 3 + r * 5 + 40) % 7 > 1 ? 'phalangite' : 'spearman', 1, [[l, w]], 3, 0)); }
  const post = K.set('archer', 1, [[6, -4.2], [6.3, -2.8], [6, -1.2], [6.4, 0.4], [6, 1.9], [6.4, 3.4]], 3); for (const u of post) u.def = Object.assign(Object.create(u.def), { range: 14, los: 16 }); for (const u of line) u.def = Object.assign(Object.create(u.def), { space: 0.44 });
  K.immortal(); K.brace(line, 3); K.brace(post, 3); K.pace(E, 1.75); K.pace(foot, 1.8);
  K.when(-9, () => { K.go(E, 22, 0); K.go(foot, 20, 0); }); K.when(-1, () => { K.against(post, foot); for (const u of post) u.firm = 1; });
  K.flee(E, line, { reach: 1.75, side: 1.15, far: 3.4, v: 2.9 }); K.when(0.3, () => K.against(foot.slice(0, 9), line.slice(0, 17).filter((u) => !K.off.has(u))));
  K.camera([[-1, 3, 0.2, -0.4], [4, 3, 0.2, -0.4]]); K.lead = lead;
  return K.count();
} };
