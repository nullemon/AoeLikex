// The course of every battle as one number: node course.mjs <tree> <seconds> [part parts | ids]. Same seed, same orders (none): two trees that print the same lines play the same battle.
globalThis.location = { search: '?shivaji' };
const [tree, T, ...rest] = process.argv.slice(2), { pathToFileURL } = await import('node:url'), at = (f) => import(pathToFileURL((tree[0] === "." ? process.cwd() + "/" : "") + tree + '/js/' + f).href);
const { Game } = await at('game.js'), C = await at('campaigns.js'), { freeze } = await at('save.js');
const nums = rest.filter((a) => /^\d+$/.test(a)).map(Number), only = rest.filter((a) => !/^\d+$/.test(a)), all = C.CAMPAIGNS.flatMap((c) => c.chapters.map((x) => x.id)), ids = only.length ? only : all.filter((_, i) => i % (nums[1] || 1) === (nums[0] || 0));
const hash = (s) => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0).toString(16); };
let luck = 1; Math.random = () => { luck = (Math.imul(luck, 1103515245) + 12345) & 0x7fffffff; return luck / 0x7fffffff; };
for (const id of ids) { luck = 7; try { await C.summon(id); const g = new Game({ seed: 3, mission: id, difficulty: 'standard' }), out = [], say = [];
  for (let q = 0; q < T * 30 && !g.over; q++) { g.tick(1 / 30); for (const e of g.events) say.push(e.type); g.events.length = 0; if (q % 450 === 449) out.push(hash(g.ents.map((e) => [e.id, e.type, e.owner, e.x, e.y, e.hp, e.anim].join()).join(';'))); }
  console.log(id, g.ents.length, out.join(' '), 'events', hash(say.join()), 'goods', hash(JSON.stringify(g.players.map((p) => [p.res, p.pop, p.popCap]))), 'over', g.over); } catch (e) { console.log(id, 'FAULT', e.message); } }
