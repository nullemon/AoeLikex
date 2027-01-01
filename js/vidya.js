// The Vidyapitha, the seat of learning: what can be studied there, and what each study changes. Open matches only; the battles of the campaign keep their balance.
// A study is bought once for the whole side. Unlike everything else it does not wait in a queue: each one that is begun runs on its own clock, up to MOST of them
// together (b.studies of the building: [{ type, t }]). A finished one is in player.known like the improvements of js/improve.js, so js/save.js keeps it.
// What each rests on: docs/vidyapitha.md. The pictures: tools/blender/studies.py (assets/ui/i_<key>.png). No script is fetched here: js/improve.js and js/data.js use this one.

export const MOST = 15; // studies that can run at the same time
export const HOUSE = 'vidya'; // the building, in js/data.js

// The subjects, as rows of the panel.
export const ROWS = [
  { key: 'bow', name: 'Dhanurveda', says: 'The bow and war' },
  { key: 'heal', name: 'Ayurveda', says: 'Healing, care of animals' },
  { key: 'state', name: 'Arthashastra', says: 'Statecraft' },
  { key: 'stars', name: 'Ganita and Jyotisha', says: 'Numbers, stars' },
  { key: 'craft', name: 'Shilpa', says: 'Crafts and building' },
];

// row: the subject; age: from which age on; needs: a study that must be finished first; time: seconds; short: on the button; does: the same in a sentence; desc: a little more
export const STUDIES = {
  reach1: { name: 'Long Draw', row: 'bow', age: 2, cost: { food: 150, wood: 150 }, time: 60, short: 'Arrows +1 tile', does: 'Arrows of your soldiers fly 1 tile farther', desc: 'Drawn to the ear, as the books on the bow teach it.' },
  reach2: { name: 'Master Bowmen', row: 'bow', age: 3, needs: 'reach1', cost: { food: 250, wood: 200, iron: 100 }, time: 120, short: 'Arrows +1 more', does: 'Arrows of your soldiers fly 1 more tile', desc: 'Years of practice at the far mark.' },
  ranks: { name: 'Closed Ranks', row: 'bow', age: 2, cost: { food: 150, iron: 100 }, time: 60, short: 'Foot armour +1', does: 'Foot soldiers take 1 less from every blow', desc: 'Shield beside shield, in the arrays the old books of war describe.' },
  volley: { name: 'Matchlock Drill', row: 'bow', age: 4, cost: { food: 200, iron: 200 }, time: 75, short: 'Matchlocks 15% quicker', does: 'Matchlock men load 15% faster', desc: 'Powder, ball and match, always in the same order.' },

  physician: { name: 'Village Physician', row: 'heal', age: 2, cost: { food: 100 }, time: 30, short: 'Villagers +10 health', does: 'Villagers have 10 more health', desc: 'Somebody in the village knows herbs and how to set a bone.' },
  surgeons: { name: 'Field Surgeons', row: 'heal', age: 3, cost: { food: 250, iron: 75 }, time: 75, short: 'Rest heals anywhere', does: 'Wounded soldiers who rest away from the fight get well anywhere, not only beside the Royal Hall', desc: 'Surgeons follow the army with knives, needles and clean cloth.' },
  herbs: { name: 'Healing Herbs', row: 'heal', age: 4, needs: 'surgeons', cost: { food: 350, wood: 150 }, time: 90, short: 'Healing twice as fast', does: 'Resting soldiers get well twice as fast', desc: 'A garden of healing plants, and a book that tells which helps against what.' },
  horsecare: { name: 'Horse Care', row: 'heal', age: 2, cost: { food: 175, wood: 75 }, time: 50, short: 'Horses 10% tougher', does: 'Horsemen and chariots have 10% more health', desc: 'Good fodder, clean stalls and a healer for the horses.' },
  elephantcare: { name: 'Elephant Care', row: 'heal', age: 3, cost: { food: 250, wood: 100 }, time: 60, short: 'Elephants 10% faster', does: 'Elephants walk 10% faster', desc: 'Well fed, bathed every day and rested, an elephant walks out willingly.' },

  drums: { name: 'Signal Drums', row: 'state', age: 2, cost: { wood: 100 }, time: 30, short: 'Towers see +3 tiles', does: 'Towers, watchtowers and the Royal Hall see 3 tiles farther', desc: 'Drum by day and fire by night carry the news from post to post.' },
  scouts: { name: 'Scouts', row: 'state', age: 2, cost: { food: 100, iron: 50 }, time: 45, short: 'Riders see +3 tiles', does: 'Horsemen see 3 tiles farther', desc: 'Riders who are taught to look, count and bring news.' },
  measures: { name: 'Weights & Measures', row: 'state', age: 2, cost: { wood: 100, iron: 50 }, time: 45, short: 'Market fee 5 less', does: 'The dealers of the market keep 5 in a hundred less', desc: 'An overseer checks every weight and every measure.' },
  muster: { name: 'War Office', row: 'state', age: 4, cost: { food: 350, iron: 200 }, time: 120, short: 'Soldiers 15% sooner', does: 'Soldiers are trained 15% faster', desc: 'Lists of men, horses, elephants and stores, kept by boards of officers.' },
  roads: { name: 'Royal Roads', row: 'state', age: 3, cost: { wood: 150, stone: 150 }, time: 150, short: 'On foot 12% faster', does: 'Villagers and soldiers on foot walk 12% faster', desc: 'Levelled roads with wells, shade trees and stones that tell the distance.' },

  ghati: { name: 'Water Clock', row: 'stars', age: 2, cost: { wood: 75, stone: 25 }, time: 30, short: 'Studies 15% sooner', does: 'Studies take 15% less time', desc: 'A copper bowl with a small hole sinks in a basin and measures the hours.' },
  geometry: { name: 'Builders’ Geometry', row: 'stars', age: 2, cost: { food: 100, stone: 50 }, time: 60, short: 'Building 25% faster', does: 'Villagers build 25% faster', desc: 'Cord, peg and numbers: a right angle at the first try.' },
  calendar: { name: 'Season Calendar', row: 'stars', age: 2, cost: { food: 100, wood: 75 }, time: 45, short: 'Fields 15% faster', does: 'Fields are harvested 15% faster', desc: 'Sun and stars tell when the rains come and when to sow.' },
  siege: { name: 'Siege Reckoning', row: 'stars', age: 3, cost: { wood: 200, iron: 150 }, time: 90, short: 'Siege hits +15%', does: 'Stone throwers and cannon hit buildings 15% harder', desc: 'How far, how high, how heavy: worked out before the shot.' },
  lead: { name: 'Rule of Three', pic: 'pursue', row: 'stars', age: 3, cost: { wood: 150, iron: 100 }, time: 75, short: 'Heavy shots aim ahead', does: 'Stone throwers and cannon aim at where a marching enemy will be', desc: 'So many steps in one breath, so many in three: worked out before the shot.' },

  fort: { name: 'Fortification', row: 'craft', age: 3, cost: { wood: 150, stone: 200 }, time: 75, short: 'Walls 20% stronger', does: 'Walls, gates, towers and forts are 20% stronger', desc: 'Deep footings, sloped faces, and no wood where fire can reach it.' },
  slits: { name: 'Arrow Slits', row: 'craft', age: 4, needs: 'fort', cost: { stone: 250, iron: 150 }, time: 90, short: 'Towers +1 tile', does: 'Towers, forts and the Royal Hall shoot 1 tile farther', desc: 'Narrow openings high in the wall, wide inside.' },
  mail: { name: 'Mail and Plate', row: 'craft', age: 4, cost: { food: 250, iron: 250 }, time: 100, short: 'Rider armour +1', does: 'Horsemen take 1 less from every blow', desc: 'Coats of rings with plates of steel over breast and back.' },
  founding: { name: 'Gun Founding', row: 'craft', age: 4, cost: { wood: 150, iron: 250 }, time: 100, short: 'Guns 10% harder', does: 'Matchlocks and cannon hit 10% harder', desc: 'Barrels cast and bored true, powder mixed by measure.' },
};

export const knows = (p, k) => !!(p && p.known && p.known.includes(k));
const arrow = (d) => !!d.cls && d.cls !== 'villager' && d.projectile === 'arrow';
const powder = (d) => d.projectile === 'ball' && !d.lob && (d.cls === 'archer' || d.cls === 'gun');
const walks = (d) => d.cls === 'villager' || d.cls === 'inf' || d.cls === 'archer';
const posts = (d) => !!(d.atk || d.watch) && !d.cls; // towers, watchtowers, the Royal Hall, the great gun

// ---- what the studies change. Each gives 0 or 1 (nothing) while its study is unknown, so a match without the building is not changed by a hair.
export const reach = (p, d) => (arrow(d) ? (knows(p, 'reach1') ? 1 : 0) + (knows(p, 'reach2') ? 1 : 0) : 0); // tiles
export const slits = (p, type) => ((type === 'tower' || type === 'town' || type === 'fort') && knows(p, 'slits') ? 1 : 0); // tiles
// How far somebody sees. Who shoots farther also sees so much farther, or he could not shoot at what he cannot see. far: for the fog only; riders do not run after what scouts tell them.
export const sight = (p, d, far = false) => d.los + reach(p, d) + (far && d.cls === 'cav' && knows(p, 'scouts') ? 3 : 0) + (far && posts(d) && knows(p, 'drums') ? 3 : 0);
export const plate = (p, d) => (d.cls === 'inf' && knows(p, 'ranks')) || (d.cls === 'cav' && knows(p, 'mail')) ? 1 : 0; // armour
export const powderForce = (p, d) => (powder(d) && knows(p, 'founding') ? 1.1 : 1);
export const breach = (p, d) => (d.cls === 'gun' && d.projectile && knows(p, 'siege') ? 1.15 : 1); // against buildings
export const heavy = (d) => d.projectile === 'ball' && !!(d.splash || d.lob); // cannon balls and thrown stones: in an open match they come down where the enemy stood (shoot in js/game.js); arrows and bullets are sure
export const leads = (p, d) => heavy(d) && knows(p, 'lead');
export const vigour = (p, d) => (d.cls === 'villager' && knows(p, 'physician') ? (d.hp + 10) / d.hp : (d.cls === 'cav' || d.cls === 'chariot') && knows(p, 'horsecare') ? 1.1 : 1); // health
export const stride = (p, d) => (d.cls === 'elephant' && knows(p, 'elephantcare') ? 1.1 : walks(d) && knows(p, 'roads') ? 1.12 : 1);
export const reload = (p, d) => (d.projectile === 'ball' && d.cls === 'archer' && !d.camel && knows(p, 'volley') ? 0.85 : 1); // of the pause between two shots
export const drill = (p) => (knows(p, 'muster') ? 1.15 : 1); // how fast soldiers are trained
export const raise = (p) => (knows(p, 'geometry') ? 1.25 : 1); // how fast a building rises
export const reap = (p) => (knows(p, 'calendar') ? 1.15 : 1); // on a field
export const sturdy = (p, d) => ((d.line || d.door || (d.atk && !d.turns && (!d.dropsite || d.sturdy))) && knows(p, 'fort') ? 1.2 : 1); // walls, gates, towers
export const feeLess = (p) => (knows(p, 'measures') ? 5 : 0);
// A wounded soldier who rests: part of his health in a second. home: he stands beside his own Royal Hall, where he got well before any study.
export const mending = (p, home) => (home || knows(p, 'surgeons') ? 0.003 : 0) * (knows(p, 'herbs') ? 2 : 1);
export const timeOf = (p, k) => STUDIES[k].time * (knows(p, 'ghati') && k !== 'ghati' ? 0.85 : 1);

// ---- the building
const house = (game, owner) => game.ents.find((e) => e.kind === 'building' && e.type === HOUSE && e.owner === owner && e.built && !e.dead);
export const running = (game, owner) => game.ents.flatMap((e) => (e.kind === 'building' && e.owner === owner && !e.dead && e.studies) || []);
// How it stands with study k for this side: { state: 'done' | 'runs' | 'age' | 'needs' | 'full' | 'free', left: seconds, part: 0 to 1 }. `age` and `needs` are locked.
export function stateOf(game, owner, k) {
  const p = game.players[owner], s = STUDIES[k], run = running(game, owner), r = run.find((q) => q.type === k), all = timeOf(p, k);
  if (knows(p, k)) return { state: 'done' };
  if (r) return { state: 'runs', left: Math.max(0, all - r.t), part: Math.min(1, r.t / all) };
  if (s.age > p.age) return { state: 'age' };
  if (s.needs && !knows(p, s.needs)) return { state: 'needs' };
  return { state: run.length >= MOST ? 'full' : 'free' };
}
// Begin study k in building b. Returns what stands in the way, in words, or null.
export function begin(game, b, k) {
  const s = STUDIES[k], p = game.players[b.owner];
  if ((game.mission && !game.mission.learns) || !s || b.type !== HOUSE) return 'Not here';
  if (!b.built) return 'Not built yet';
  const st = stateOf(game, b.owner, k).state;
  if (st === 'done') return 'You have that already';
  if (st === 'runs') return 'That is being studied already';
  if (st === 'age') return 'That belongs to a later age';
  if (st === 'needs') return `First study ${STUDIES[s.needs].name}`;
  if (st === 'full') return `${MOST} studies are running, and that is as many as the teachers can lead at once`;
  const miss = game.missing(b.owner, s.cost); if (miss) return 'Not enough ' + (miss === 'iron' ? 'gold' : miss);
  game.pay(b.owner, s.cost); (b.studies ||= []).push({ type: k, t: 0 });
  return null;
}
// Call a running study off: what was paid comes back, the time is lost.
export function drop(game, b, k) {
  const n = (b.studies || []).findIndex((q) => q.type === k); if (n < 0) return;
  game.pay(b.owner, STUDIES[k].cost, 1); b.studies.splice(n, 1);
}
export function dropAll(game, b) { for (const q of [...(b.studies || [])]) drop(game, b, q.type); }
// A step of time in the building: every study goes on by itself. Gives back those that are finished now.
export function studied(game, b, dt) {
  const p = game.players[b.owner], out = [];
  for (const q of b.studies) { q.t += dt; if (q.t >= timeOf(p, q.type)) out.push(q.type); }
  if (out.length) b.studies = b.studies.filter((q) => !out.includes(q.type));
  return out;
}

// ---- the rival: what it would begin next with what it can spare, or null. It runs only `most` at a time, so that soldiers can still be paid.
// It takes first what pays early: the fields, the bows and the ranks of the army it has, then building and roads; what only helps to see or to trade comes last.
const FIRST = ['calendar', 'reach1', 'ranks', 'horsecare', 'geometry', 'roads', 'muster', 'reach2', 'ghati', 'fort', 'elephantcare', 'surgeons', 'herbs', 'slits', 'lead', 'siege', 'mail', 'founding', 'volley', 'physician', 'measures', 'scouts', 'drums'];
// Each study is worth beginning when the army or the town has what it is for: [what is counted, how many at least].
const FOR = {
  reach1: ['arrow', 4], reach2: ['arrow', 6], ranks: ['inf', 6], volley: ['matchlockman', 3], physician: ['villager', 12], surgeons: ['army', 10], herbs: ['army', 14], horsecare: ['cav', 4], elephantcare: ['elephant', 2],
  drums: ['tower', 1], scouts: ['cav', 5], measures: ['market', 1], muster: ['army', 8], roads: ['villager', 12], ghati: ['villager', 0], geometry: ['villager', 12], calendar: ['farm', 3], siege: ['gun', 2], lead: ['gun', 2], fort: ['wall', 8], slits: ['tower', 2], mail: ['cav', 5], founding: ['powder', 3],
};
// It never lays out more for learning than a twelfth of all it has gathered: soldiers come first. What pays (the first eight) is saved for.
export function wishStudy(game, blds, units, spare, most) {
  const b = blds.find((e) => e.type === HOUSE && e.built && !e.dead); if (!b || (b.studies || []).length >= most) return null;
  const p = game.players[b.owner], total = (c) => Object.values(c).reduce((a, v) => a + v, 0), paid = [...(p.known || []), ...(b.studies || []).map((q) => q.type)].filter((k) => STUDIES[k]).reduce((a, k) => a + total(STUDIES[k].cost), 0), purse = total(p.got || {}) / 12 - paid;
  const n = { army: 0 };
  for (const u of units) { const d = u.def; n[d.cls] = (n[d.cls] || 0) + 1; n[u.type] = (n[u.type] || 0) + 1; if (d.cls !== 'villager') n.army++; if (arrow(d)) n.arrow = (n.arrow || 0) + 1; if (powder(d)) n.powder = (n.powder || 0) + 1; }
  for (const e of blds) if (e.built) { const k = e.def.line || e.def.door ? 'wall' : e.type; n[k] = (n[k] || 0) + 1; }
  let best = null;
  for (const k of FIRST) {
    if (stateOf(game, b.owner, k).state !== 'free' || (n[FOR[k][0]] || 0) < FOR[k][1]) continue;
    const s = STUDIES[k], sum = Object.values(s.cost).reduce((a, c) => a + c, 0);
    if (sum <= purse && Object.entries(s.cost).every(([r, c]) => spare(r) >= c)) { best = { b, k, sum }; break; }
    if (FIRST.indexOf(k) < 8) break;      // one that pays is saved for; it does not spend on a lesser one meanwhile
  }
  return best;
}
