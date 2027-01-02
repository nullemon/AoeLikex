// The proof that no horse slides, as tools/film/gait.js and gaitfolk.js, but for walk, trot and gallop together: behind eight at full speed, in front four at the slow walk of an army with a cannon (1.1 tiles a second) and four at the trot beside men on foot (1.84).
//   KINDS=azizkoka,pratap node tools/film/gameplay2/film.cjs ../../blender/gait_film --png --out FOLDER/a/b        (the pictures are then in FOLDER/blender/gait_film: two steps back because of the way to this file)
//   CHANGE=1: the four at the trot go slower and faster again, so that the change from trot to walk and back is seen; then the list `turns` says who changed when, and how far through the round
//   EXACT=1 (the same as FINE=1): measures with the exact place in the round instead of the number of the picture shown. At 2.56 tiles a second a gallop round is 21 looks long, so the rounding to one of 16 pictures repeats itself and alone gives up to 5 %
//   SPEEDS=1.1,2.8: the two speeds of the eight in front, tiles a second: 2.8 shows the gallop of one whose own speed is below it until his stables have studied
//   FINE=1: the foot is taken where the round really stands, not at the last whole picture. In a gallop a picture lasts two frames, so one frame early or late is already 7 % of a footfall; over the few footfalls of a film that need not even out
const base = require('../film/gait.js'), own = (process.env.KINDS || 'azizkoka').split(','), eight = [0, 1, 2, 3, 4, 5, 6, 7].map((k) => own[k % own.length]); let src = base.lay.toString();
const change = !!process.env.CHANGE, speed = change ? '(k < 4 ? 1.1 : t < 1 ? 1.84 : t < 2.3 ? 1.1 : 1.84)' : `(k % 4 > 1 ? ${+(process.env.SPEEDS || '1.1').split(',')[0]} : ${+(process.env.SPEEDS || '1.1,1.84').split(',')[1]})`;
for (const [a, b] of [
  ["['spearman', 'swordsman', 'archer', 'guardsman', 'cholaguard', 'matchlockman', 'mavala', 'spearman']", JSON.stringify(eight)],
  ['K.steps.push(() => { for (const u of slow) if (u.order) u.order.pace = K.g.quick(u) * 0.5;', `K.steps.push((t) => { slow.forEach((u, k) => { if (u.order) u.order.pace = ${speed}; });`],
  ['DUTY = { run: 0.31, march: 0.6 }', 'DUTY = { run: 0.31, march: 0.46, amble: 0.62 }, LAND = { run: [0, 0.5], march: [0, 0.5], amble: [0.375, 0.875] }, turns = (window.TURNS = [])'],
  ["const g = q.run ? 'run' : 'march'", "const g = q.run ? 'run' : q.slow ? 'amble' : 'march'; if (r.g && r.g !== g) { turns.push(`${u.type} ${u.id} ${r.g} > ${g} at ${t.toFixed(2)} s, round ${q.at.toFixed(2)}`); r.now = [null, null]; } const nix = 0"],
  ...(process.env.FINE || process.env.EXACT ? [['f = Math.floor(q.at * n) / n', 'f = q.at']] : []),
  ['(f + k / 2) % 1', '(f - LAND[g][k] + 1) % 1'],
  ['slip: [...log]', 'turns: window.TURNS, slip: [...log]']]) { if (!src.includes(a)) throw new Error('gait.js has changed: ' + a); src = src.replace(a, () => b); }
module.exports = { ...base, lay: { toString: () => src } };
