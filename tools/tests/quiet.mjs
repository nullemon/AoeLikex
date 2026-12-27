// node tools/tests/quiet.mjs: the animals of js/life.js and js/herds.js keep out of the fighting and off the foot of buildings.
// The real battle is played with stand-ins for picture and sound; every half second it is counted who stands among fighting men, and who on somebody's steps.
import { readFileSync } from 'node:fs';
globalThis.fetch ||= () => Promise.reject(new Error('no')); 
const { Game } = await import('../../js/game.js'), { AI } = await import('../../js/ai.js'), { summon } = await import('../../js/campaigns.js'), { Life } = await import('../../js/life.js'), { TILE_W, TILE_H } = await import('../../js/data.js'), HW = TILE_W / 2, HH = TILE_H / 2;
const man = JSON.parse(readFileSync(new URL('../../assets/sprites/life.json', import.meta.url)));
let bad = 0; const ok = (what, yes, more = '') => { if (!yes) bad++; console.log(yes ? 'ok  ' : 'BAD ', what, more); };
let seed = 5; Math.random = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }; // the same every time
const life = (g) => { const R = { cam: { x: 0, y: 0, zoom: 1 }, vw: 1600, vh: 900, sprites: { open: () => Promise.resolve(null) } }, l = new Life(R, { play() {}, place() {}, muted: true }); l.man = man; for (const k in man) l.raw[k] = true; l.begin(g); return l; };
const tell = (l, g) => { for (const ev of g.events) { if (ev.x !== undefined && (ev.type === 'hit' || ev.type === 'shoot' || ev.type === 'collapse')) l.noise(ev.x, ev.y, 1); if (ev.type === 'unhitch' || (ev.type === 'death' && ev.drawn)) l.unhitch(ev.x, ev.y, ev.dir); } g.events.length = 0; };
// How far from the nearest building. Of the Royal Hall only what is built counts (# in its plan): its court and the open corners of its plot are ground like any other.
const far = (x, y, X, Y, w, h) => Math.hypot(Math.max(X - x, 0, x - X - w), Math.max(Y - y, 0, y - Y - h)), off = (e, x, y) => e.plan ? Math.min(...e.plan.flatMap((r, j) => [...r].map((c, i) => c === '#' ? far(x, y, e.tx + i, e.ty + j, 1, 1) : 9))) : far(x, y, e.tx, e.ty, e.def.w || e.def.size, e.def.h || e.def.size);
const steps = (g, x, y) => { let n = 9; for (const e of g.ents) if (e.kind === 'building' && !e.dead && !e.def.walkable) n = Math.min(n, off(e, x, y)); return n; };
const LIMIT = +(process.argv[2] || 300), sum = { seen: 0, in: 0, on: 0 };
const watch = (l, g, count, look) => {
  const f = g.ents.filter((u) => u.kind === 'unit' && !u.dead && u.lastHit !== undefined && g.time - u.lastHit < 3); // the men who are being struck now
  if (f.length || look) { const c = look || f[Math.floor(f.length / 2)]; l.R.cam.x = (c.x - c.y) * HW; l.R.cam.y = (c.x + c.y) * HH; }
  for (const q of l.live || []) for (const c of q.all) { if (c.gone || c.kind === 'buffalo' || c.rider) continue; count.seen++; if (!c.goal && steps(g, c.x, c.y) < 0.4) count.on++; if (f.some((u) => Math.hypot(u.x - c.x, u.y - c.y) < 3)) { count.in++; count[c.kind] = (count[c.kind] || 0) + 1; } }
};
for (const [id, file, mode] of [['ranthambore', 'hammir', 'good'], ['haldighati', 'pratap', 'good'], ['khanwa', 'sanga', 'good']]) {
  await summon(id); let robot; try { robot = await import(`./${file}_play.mjs`); } catch { continue; }
  const g = new Game({ seed: 7, mission: id }), l = life(g), n = { seen: 0, in: 0, on: 0 }; let slow = 0, t0 = 0;
  for (let k = 0; k < LIMIT * 30 && !g.over; k++) { g.tick(1 / 30); if (k % 45 === 0) robot.PLAY[id](g, mode, robot.men ? robot.men(g, 0) : g.ents.filter((u) => u.kind === 'unit' && !u.dead && !u.fled && u.owner === 0)); tell(l, g); t0 = performance.now(); l.update(1 / 30, g); if (k > 30) slow = Math.max(slow, performance.now() - t0); if (k % 15 === 0) watch(l, g, n); }
  console.log('     ', id, `${Math.round(g.time)} s, slowest picture ${slow.toFixed(1)} ms`, JSON.stringify(n)); for (const k in sum) sum[k] += n[k];
}
for (const age of [1, 4]) { // open match, two computers, watched at the first hall
  const g = new Game({ seed: 7, age, size: 100 }), a = [new AI(g, 0), new AI(g, 1)], l = life(g), n = { seen: 0, in: 0, on: 0 }, s = g.map.starts[0]; let herd = 0, foot = 0;
  for (let k = 0; k < LIMIT * 2 * 30 && !g.over; k++) { g.tick(1 / 30); for (const x of a) x.update(1 / 30); tell(l, g); l.update(1 / 30, g); if (k % 15 === 0) { watch(l, g, n, s); for (const e of g.ents) if (e.kind === 'beast' && !e.body && !e.path) { herd++; if (steps(g, e.x, e.y) < 0.4) foot++; } } }
  console.log('      open match, age', age, JSON.stringify(n), `deer and sheep ${herd}, on steps ${foot}`); for (const k in sum) sum[k] += n[k];
}
ok('animals keep out of the fighting', sum.in < sum.seen * 0.004, `${sum.in} of ${sum.seen} looks`);
ok('no animal stands on the foot of a building', sum.on < sum.seen * 0.002, `${sum.on} of ${sum.seen} looks`);
{ // a quiet meadow, then blows beside the cattle, then peace again
  const g = new Game({ seed: 3, size: 100 }), l = life(g), q = l.groups.find((q) => q.all[0].kind === 'cow') || l.group(...(() => { for (;;) { const x = 20 + Math.random() * 60, y = 20 + Math.random() * 60; if (l.free(x, y, 1)) return [x, y]; } })(), ['cow', 'cow']), x = q.x, y = q.y; q.sure = true; const fowl = q.all.length;
  const go = (s, f) => { for (let k = 0; k < s * 30; k++) { if (f && k % 20 === 0) l.noise(x, y); l.R.cam.x = (x - y) * HW; l.R.cam.y = (x + y) * HH; l.update(1 / 30, g); } };
  go(3); go(25, true); const d = Math.min(...q.all.map((c) => Math.hypot(c.x - x, c.y - y))); ok('cattle walk away from blows', d > 7, `${fowl} cattle, nearest ${d.toFixed(1)} tiles away after 25 s`);
  go(30); ok('they do not come back at once', Math.min(...q.all.map((c) => Math.hypot(c.x - x, c.y - y))) > 6); go(110); ok('they come home when it is over', Math.max(...q.all.map((c) => Math.hypot(c.x - x, c.y - y))) < 6, q.all.map((c) => Math.hypot(c.x - x, c.y - y).toFixed(1)).join(' '));
}
console.log(bad ? bad + ' FAILED' : 'all is well'); process.exit(bad ? 1 : 0);
