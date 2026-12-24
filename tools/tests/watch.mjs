// node tools/tests/watch.mjs <easy|standard|hard> <size> <seconds> <seed ...>: computer against computer, looking for faults in the rules.
// Reports people who stand still though they want to walk, villagers without work, goods below nothing, and what each side did. FOE=hard gives side 1 another level.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js';
const [diff, size, T, ...seeds] = process.argv.slice(2), dt = 1 / 30;
for (const seed of seeds.map(Number)) {
  const g = new Game({ seed, size: +size, difficulty: process.env.FOE || diff }); g.difficulty = diff; const a = [new AI(g, 0)]; g.difficulty = process.env.FOE || diff; a.push(new AI(g, 1));
  const S = [0, 1].map(() => ({ idle: 0, vill: 0, waves: [], ages: {}, blds: {}, units: {}, walls: 0, gates: 0, wonder: 0, float: 0 })), still = new Map(), stuck = {}; let bad = '', n = 0; const t0 = Date.now(), hits = [0, 0];
  try {
    while (g.time < +T && !g.over) {
      g.tick(dt); for (const x of a) x.update(dt);
      for (const e of g.events) { if (e.type === 'age') S[e.owner].ages[e.age] = Math.round(g.time); if (e.type === 'trained') S[e.owner].units[e.unit] = (S[e.owner].units[e.unit] || 0) + 1; }
      g.events.length = 0;
      if (++n % 30) continue;
      for (const p of g.players) for (const r in p.res) if (!(p.res[r] >= 0)) bad = bad || `${r} ${p.res[r]} side ${p.id} at ${g.time | 0}`;
      a.forEach((x, o) => { const w = x.attackers.size, s = S[o]; if (w && x.lastAttack !== s.at) { s.at = x.lastAttack; s.waves.push([Math.round(g.time), w]); } });
      const seen = new Set();
      for (const e of g.ents) {
        if (e.dead || e.owner < 0) continue;
        if (e.kind === 'building') { if (e.built && !e.noted) { e.noted = 1; const s = S[e.owner]; s.blds[e.type] = (s.blds[e.type] || 0) + 1; if (e.def.sacred) s.wonder = Math.round(g.time); } if (e.lastHit && !hits[e.owner]) hits[e.owner] = g.time | 0; continue; }
        const s = S[e.owner]; if (e.type === 'villager') { s.vill++; if (!e.order) s.idle++; }
        if (!g.map.passableAt(e.x, e.y, e.owner)) { e.inT = (e.inT || 0) + 1; if (process.env.LOUD && e.inT === 6) console.log('inside', g.time | 0, e.owner, e.type, e.x.toFixed(1), e.y.toFixed(1), e.anim, JSON.stringify(e.order), g.byId.get(g.map.occ[g.map.idx(Math.floor(e.x), Math.floor(e.y))])?.type, g.byId.get(g.map.occ[g.map.idx(Math.floor(e.x), Math.floor(e.y))])?.built); } else e.inT = 0;
        if (e.inT) stuck['inside ' + (g.byId.get(g.map.occ[g.map.idx(Math.floor(e.x), Math.floor(e.y))])?.type || 'water')] = (stuck['inside ' + (g.byId.get(g.map.occ[g.map.idx(Math.floor(e.x), Math.floor(e.y))])?.type || 'water')] || 0) + 1;
        if (!e.order || e.anim !== 'walk' && !(e.order.hold > 0)) continue;
        seen.add(e.id); const q = still.get(e.id);
        if (!q || Math.hypot(q.x - e.x, q.y - e.y) > 0.8) { still.set(e.id, { x: e.x, y: e.y, t: g.time, told: 0 }); continue; }
        if (g.time - q.t > 12 && !q.told) { q.told = 1; const k = `${e.order.t}${e.order.res ? ' ' + e.order.res : ''}${e.short ? ' no way' : ''}`; stuck[k] = (stuck[k] || 0) + 1; if (process.env.LOUD) console.log('stuck', g.time | 0, e.owner, e.type, e.x.toFixed(1), e.y.toFixed(1), JSON.stringify(e.order), JSON.stringify(e.path?.slice(e.pathI, e.pathI + 2)), g.byId.get(e.order.id)?.type); }
      }
      for (const id of still.keys()) if (!seen.has(id)) still.delete(id);
    }
  } catch (e) { bad = e.stack.split('\n').slice(0, 4).join(' | '); }
  const standing = (o) => { const c = {}; for (const e of g.ents) if (!e.dead && e.owner === o) c[e.type] = (c[e.type] || 0) + 1; return JSON.stringify(c).replace(/"/g, ''); };
  console.log(`== ${diff}${process.env.FOE ? '/' + process.env.FOE : ''} ${size} seed ${seed}: ${g.over || 'open'}${g.wonderWon ? ' (wonder)' : ''} at ${g.time | 0}s; first hurt ${hits}; ${bad ? 'FAULT ' + bad : 'no fault'}; stuck ${JSON.stringify(stuck).replace(/"/g, '')}; ${((Date.now() - t0) / 1000).toFixed(0)}s of work`);
  S.forEach((s, o) => console.log(` side ${o}: ages ${JSON.stringify(s.ages)} idle ${(100 * s.idle / Math.max(1, s.vill)).toFixed(1)}% waves ${s.waves.map((w) => w.join('x')).join(' ')} killed ${g.stats[o].killed} razed ${g.stats[o].razed} wonder ${s.wonder} res ${Object.values(g.players[o].res).map(Math.round)}\n   made ${JSON.stringify(s.units).replace(/"/g, '')}\n   now ${standing(o)}`));
}
