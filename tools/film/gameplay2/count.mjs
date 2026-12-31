// node tools/film/gameplay2/count.mjs       the two numbers for the word cards, counted in the game itself: every battle of js/campaigns.js is fetched and laid out by the rules (js/game.js);
// it counts only if that succeeds. A legend counts if at least one of his or her battles does; those of the drawn map (js/campmap.js) that say "Coming soon" have no campaign and are listed apart.
import fs from 'node:fs';
const js = new URL('../../../js/', import.meta.url), { CAMPAIGNS, summon, MISSIONS } = await import(new URL('campaigns.js', js)), { Game } = await import(new URL('game.js', js));
let battles = 0; const legends = [], bad = [];
for (const c of CAMPAIGNS) { let n = 0; for (const q of c.chapters) try { await summon(q.id); const g = new Game({ seed: 7, mission: q.id }); if (!MISSIONS[q.id].judge || g.mission !== MISSIONS[q.id]) throw new Error('no rules'); n++; } catch (e) { bad.push(`${q.id}: ${e.message}`); } battles += n; if (n) legends.push(`${c.legend} (${n})`); }
const soon = [...fs.readFileSync(new URL('campplaces.js', js), 'utf8').matchAll(/"soon":"([^"]+)"/g)].map((m) => m[1]);
console.log(`battles that can be played: ${battles}\nlegends that can be played: ${legends.length}\n${legends.join(', ')}\nnot counted, "Coming soon": ${soon.length}: ${soon.join(', ')}\nfailed: ${bad.length ? bad.join('; ') : 'none'}`);
