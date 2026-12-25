// The same battle with many random starts: node tools/tests/seeds.mjs [<seeds> [<part> <parts>]] [battle ...]. Do all walls, gates, houses and heroes stand every time, on their places? Says "same", or what differs.
globalThis.location = { search: '?shivaji' }; // before the list of battles is read
const { Game } = await import('../../js/game.js'), C = await import('../../js/campaigns.js');
const args = process.argv.slice(2), nums = args.filter((a) => /^\d+$/.test(a)).map(Number), N = nums[0] || 20, part = nums[1] || 0, of = nums[2] || 1, only = args.filter((a) => !/^\d+$/.test(a));
const ids = C.CAMPAIGNS.flatMap((c) => c.chapters.map((x) => x.id)).filter((id, i) => (only.length ? only.includes(id) : i % of === part)); let bad = 0; if (!ids.length) { console.log('no such battle'); process.exit(1); }
for (const id of ids) {
  try { await C.summon(id); } catch (e) { console.log(id, 'no summon', e.message); continue; }
  const tab = {}, line = {}, says = new Set();
  for (let seed = 1; seed <= N; seed++) {
    const g = new Game({ seed, mission: id, difficulty: 'standard' }), c = {};
    for (const e of g.ents) if (e.kind === 'building' || (e.def && e.def.hero)) { const k = (e.kind === 'building' ? '' : '*') + e.type + '/' + e.owner; c[k] = (c[k] || 0) + 1; if (e.kind === 'building' && (e.def.line || e.def.door)) (line[`${e.type} ${e.tx - 29},${e.ty - 29}`] ??= []).push(seed); }
    for (const k in c) (tab[k] ??= Array(N).fill(0))[seed - 1] = c[k];
    for (let i = 0; i < 40; i++) g.tick(1 / 30); for (const e of g.events) if (e.type === 'say') says.add(seed + ':' + e.text.slice(0, 60));
  }
  const off = Object.entries(tab).filter(([, v]) => new Set(v).size > 1).map(([k, v]) => k + ' ' + v.join(',')).concat(Object.entries(line).filter(([, v]) => v.length < N).map(([k, v]) => `${k} only in ${v.length}`)); if (off.length) bad++;
  console.log(id, off.length ? 'VARIES ' + off.slice(0, 12).join(' ; ') : 'same', says.size && says.size < N ? [...says].join(' | ') : '');
}
process.exitCode = bad ? 1 : 0;
