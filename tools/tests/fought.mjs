// node tools/tests/fought.mjs <battle> <easy|standard|hard> <plan> <seed>: plays one battle and writes one line of JSON: which enemies came, when, with which word, whether they fought, and what became of them.
// Plans: good, any plan of the practice player, and two of the quickest: "head" (after the village everybody goes for the enemy's leader, or the nearest enemy) and "snipe" (the good plan, and whenever a leader can be reached everybody goes for him).
// The table over many runs: tools/tests/fought_table.mjs. What it is for: docs/writing/FOUGHT.md (every battle is fought fully).
import { readdirSync } from 'node:fs';
import { Game } from '../../js/game.js';
import { summon, find } from '../../js/campaigns.js';
const [id, difficulty = 'standard', how = 'good', seed = '1'] = process.argv.slice(2), LIMIT = +(process.env.LIMIT || 1800);
await summon(id); const legend = find(id).campaign.id; let robot = null;
for (const f of [`${legend}_play.mjs`, ...readdirSync(new URL('.', import.meta.url)).filter((q) => q.endsWith('_play.mjs') && q !== 'village_play.mjs' && q !== 'levels_play.mjs')]) { try { const m = await import(`./${f}`); if (m.PLAY && m.PLAY[id]) { robot = m; break; } } catch { /* another legend's */ } }
if (!robot) throw new Error(`no practice player for ${id}`);
const g = new Game({ seed: +seed, difficulty, mission: id }), good = robot.GOOD[id][0], mode = how === 'good' || how === 'snipe' || how === 'head' ? good : how, far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const V = () => g.task && g.task.village, begun = () => !V() || V().t0 !== null, clock = () => g.time - (V() && V().t0 ? V().t0 : 0);
const mine = () => (robot.men ? robot.men(g, 0) : g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 0));
const foes = new Map(), groups = [], fought = new Set(), killed = new Set(), says = [], seen = new Set(); let n = 0, start = null;
const damage = g.damage.bind(g); g.damage = (def, owner, src, t, scale) => { if (src && src.owner === 1) fought.add(src.id); if (t && t.owner === 1 && owner !== 1) fought.add(t.id); return damage(def, owner, src, t, scale); };
const kill = g.kill.bind(g); g.kill = (e, by) => { if (e.owner === 1) killed.add(e.id); return kill(e, by); };
const chase = () => { const us = mine().filter((u) => u.type !== 'villager' && !u.def.unarmed), L = g.ents.filter((e) => e.kind === 'unit' && e.owner === 1 && !e.dead && !e.fled); const lords = L.filter((u) => u.def.hero), t0 = how === 'snipe' ? lords : lords.length ? lords : L;
  for (const u of us) { const t = t0.sort((a, b) => far(u, a) - far(u, b))[0]; if (!t) continue; if (how === 'snipe' && far(u, t) > 45) continue; if (!u.order || u.order.t !== 'attack' || u.order.id !== t.id) g.cmdAttack([u], t); } };
while (!g.over && g.time < LIMIT) {
  g.tick(1 / 30); n++;
  const said = g.events.filter((e) => e.type === 'say').map((e) => e.text); for (const t of said) says.push([Math.round(clock()), t]); g.events.length = 0;
  const fresh = []; for (const e of g.ents) if (!seen.has(e.id)) { seen.add(e.id); if (e.kind === 'unit' && e.owner === 1 && !e.def.unarmed) { foes.set(e.id, { type: e.type, at: clock(), u: e, hero: !!e.def.hero }); fresh.push(e); } }
  if (fresh.length) { const kinds = {}; for (const e of fresh) kinds[e.type] = (kinds[e.type] || 0) + 1; groups.push({ at: Math.round(clock()), n: fresh.length, kinds, say: said.join(' / '), ids: fresh.map((e) => e.id), first: n === 1 }); }
  if (start === null && begun()) start = g.time;
  if (n % 45 === 0 && mode !== 'idle') { if (how !== 'head' || !begun() || !start) robot.PLAY[id](g, mode, mine()); if (begun() && (how === 'head' || how === 'snipe')) chase(); }
}
const fate = (i) => { const q = foes.get(i), u = q.u; return killed.has(i) ? 'fell' : u.dead ? 'left' : u.fled ? 'fled' : 'stands'; }, end = clock(), out = { id, difficulty, how, seed: +seed, over: g.over || 'none', end: g.task.end || '', secs: Math.round(end), village: Math.round(start || 0), own: mine().length, says };
out.groups = groups.map((q) => { const f = { fell: 0, left: 0, fled: 0, stands: 0 }; let struck = 0, idle = 0; for (const i of q.ids) { const w = fate(i); f[w]++; if (fought.has(i)) struck++; else if (w === 'stands') idle++; } return { at: q.at, n: q.n, kinds: q.kinds, say: q.say, first: q.first, fought: struck, ...f, unmet: idle }; });
const all = [...foes.keys()]; out.all = all.length; out.fought = all.filter((i) => fought.has(i)).length; out.stands = all.filter((i) => fate(i) === 'stands').length; out.heroes = all.filter((i) => foes.get(i).hero).map((i) => `${foes.get(i).type}:${fate(i)}${fought.has(i) ? '' : ' unmet'}`);
console.log('JSON ' + JSON.stringify(out));
