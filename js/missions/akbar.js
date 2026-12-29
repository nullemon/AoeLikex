// The campaign of Padshah Akbar. Plan and sources: docs/campaigns.md, section 4a. Stories: docs/writing/akbar.json (they are spoken: whoever changes one must have it recorded again).
// Some of these battles are also played from the other side. Those chapters are not touched here: only their ground is used again.
import { UNITS } from '../data.js';
import { T_FORD } from '../map.js';
import khamnor from '../lands/haldighati.js';
import basin from '../lands/gogunda.js';
import plain from '../lands/ahmednagar.js';
import { RIM, within } from './chandbibi.js';
import ran from '../lands/lastgate.js';
import { FORT4 } from './hammir.js';
import field from '../lands/panipat1556.js';
import sabar from '../lands/ahmedabad1573.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort, alive, atLeast, until, strength } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, go, cheer, near } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.8 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), like = (type, key, change) => { const k = type + ':' + key; if (!made.has(k)) made.set(k, { ...UNITS[type], ...change(UNITS[type]) }); return made.get(k); }; // the same man, stronger or weaker for a while
const wear = (u, d) => { if (u.def !== d) u.def = d; };

// ================================================================ 4. Haldighati, 18 June 1576, from the side of Raja Man Singh of Amber. The ground: docs/places/haldighati.md.
// It begins with the crossing: the camp lies beyond the Banas, two fords lead over, wading is slow, and a small troop of Mewar comes to disturb it.
// The charge of Mewar has a breath. While it is fresh nobody stands before it, least of all on the broken ground below the pass; on the open plain of Rakt Talai it is spent sooner.
// So the front goes back, the reserve waits, and the drums of the rear guard are beaten once: too early, and nobody believes them.
// Maharana Pratap cannot be killed or caught here. When he is wounded the Jhala chief takes the umbrella, and he gets away. The chief makes his stand before the pass; when he falls the day is over, and it is a victory.
const { marks: AT } = khamnor, MOUTH = spot(...AT.Mouth), HOME = spot(...AT.Balicha), MOLELA = spot(...AT.Molela);
export const PLAIN = spot(35, 16), FRONT = spot(35.5, 33), REAR = spot(29, 5), ROUGH = 25, over = (u) => { const x = u.x - O, y = u.y - O; return y > 12 ? x > 28 : y > -2 ? x > 27.5 : x > 47 || y > 4 - (x - 27) * 0.75; }; // whether somebody is across the river; ROUGH: below this line the ground is broken
export const STAND = spot(36.5, 40);
const CROSS = 170, READY = 20, SCOUTS = 22, AGAIN = 76, HOLDOUT = 100, BREATH = 122, TIRED = 30, LATE = 270; // the crossing may last so long; from the end of the skirmish to the charge; when their scouts come, and when they come again; how long the last stand waits; how long the breath lasts in seconds; below this the drums are believed; when the rear guard comes by itself
const FURY = { easy: 0.7, standard: 1, hard: 1.4 }, MAIL = { easy: 1.6, standard: 2, hard: 2.36 }, LAST = { easy: [1, 0.65, 0.7], standard: [1.1, 0.7, 0.75], hard: [1.3, 0.9, 1] }; // how much more his men can bear; the last line before the pass: how hard it strikes, how whole its men and the Jhala chief are when they form it
const tough = (u, k) => { u.maxHp = Math.round(u.maxHp * k); u.hp = u.maxHp; };
const HOMELY = 1.4; // how much harder they hit on the broken ground
const step = (T) => Math.ceil(Math.max(0, T.breath) / 20); // 5 fresh, 0 spent

export const haldighati_amber = {
  names: ['Amber and the emperor', 'Mewar'], flags: ['mughal', 'mewar'], weather: 'hot', nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.6, most: 110, comes: 'The army crosses the river', near: 'The first light. One minute more.', here: 'It is time to cross the Banas.', camp: { at: [-4, 78], king: ['pratap'], name: 'the camp of Mewar' }, /* on the side of Mewar, behind the hills: the land's own place is for the battle seen from the other side, and lies beside this army */ raises: { camp: ['villager'], barracks: ['swordsman', 'matchlockman'], stable: ['mughalhorse', 'mughalbow', 'rajput'] } },
  land: khamnor.with({ woods: 'hills', starts: [AT.Molela, AT.Mouth], soil: [1.12, 1.12, 0.52] }),
  story: '<b>Raja Man Singh of Amber</b> was twenty-five years old, a Rajput and a general of Padshah Akbar. Three years before he had sat with Maharana Pratap and asked him to come to court. The Maharana refused. Now he stood in the pass of Haldighati with the best riders of Mewar, and Raja Man Singh had to meet him. There were Rajputs in both armies. The Raja’s men still had to wade through the Banas. Then the Maharana would come, and his first charge would be terrible. Do not break against it. Give ground, keep the reserve, and wait for the drums.',
  hint: 'Gather, build and train soldiers first. Draw the charge onto the open plain. When it is tired, beat the drums.',

  setup(g) {
    begin(g, { said: 0, breath: 100, s: 'cross', body: 0 }); know(g, (x, y) => (y < 50 ? khamnor.open(x, y) : 9));
    for (const [k, x, y] of [['house', -6, -3], ['house', -8, 1], ['house', -4, -7], ['house', -9, -5], ['house', -11, -1], ['house', -7, 5]]) calm(raise(g, k, 0, Math.round(O + AT.Khamnor[0]) + x, Math.round(O + AT.Khamnor[1]) + y));
    for (const [x, y] of [[-4, -1], [0, -4], [1, 1], [-3, 4]]) calm(raise(g, 'camp', 0, Math.round(MOLELA.x) + x, Math.round(MOLELA.y) + y));
    mapped(g);
    const M = put(g, 'mansingh', 0, O + 33, O - 12)[0]; M.umbrella = true;
    ranks(g, 'mughalbow', 0, PLAIN.x, PLAIN.y + 2, 6, 6); ranks(g, 'mughalhorse', 0, PLAIN.x, PLAIN.y + 5, 6, 6); // the eighty-five skirmishers of Sayyid Hashim are already across
    ranks(g, 'rajput', 0, O + 31, O - 9, 12, 6); ranks(g, 'matchlockman', 0, O + 19, O - 7, 16, 8); ranks(g, 'rajput', 0, O + 17, O - 1, 12, 6); // Jagannath with the front; the guns; Madho Singh with the reserve
    ranks(g, 'mughalhorse', 0, O + 37, O - 14, 10, 5); ranks(g, 'mughalbow', 0, O + 17, O + 4, 6, 3); ranks(g, 'elephant', 0, O + 29, O - 12, 2, 1);
    const body = (k, list) => { for (const u of station(list)) u.body = k; };
    body(1, [...put(g, 'hakimkhan', 1, MOUTH.x - 5, MOUTH.y - 6), ...ranks(g, 'mewarhorse', 1, MOUTH.x - 5, MOUTH.y - 3, many(g, 9), 5)]);
    for (const u of ranks(g, 'mewarhorse', 1, MOUTH.x - 1, MOUTH.y - 9, many(g, 8), 4)) { u.body = 1; u.van = 1; station([u]); } // their scouts
    body(2, [...put(g, 'ramshah', 1, MOUTH.x + 4, MOUTH.y - 5), ...ranks(g, 'rajput', 1, MOUTH.x + 4, MOUTH.y - 2, many(g, 11), 4)]);
    const P = put(g, 'pratap', 1, MOUTH.x, MOUTH.y + 1)[0]; P.umbrella = true;
    body(3, [P, ...put(g, 'jhala', 1, MOUTH.x - 3, MOUTH.y + 2), ...ranks(g, 'rajput', 1, MOUTH.x, MOUTH.y + 4, many(g, 13), 5), ...ranks(g, 'elephant', 1, MOUTH.x - 1, MOUTH.y - 1.5, 2, 2)]);
    body(4, [...put(g, 'ranapunja', 1, MOUTH.x + 2, MOUTH.y + 9), ...ranks(g, 'bhil', 1, MOUTH.x + 2, MOUTH.y + 11, many(g, 14), 5, 1.2)]);
    for (const u of soldiers(g, 1)) if (u.body < 4 && u.type !== 'elephant') tough(u, u.type === 'jhala' ? 2 : u.def.hero ? 1.3 : 1.7);
    for (const u of soldiers(g, 0)) if (!u.def.hero) tough(u, MAIL[g.difficulty]); // riders in mail on both sides: such a fight lasts
    g.task.all = soldiers(g, 1).filter((u) => u.body < 4).length;
  },

  judge(g) {
    const T = g.task, M = hero(g, 'mansingh', 'Raja Man Singh'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), riders = foes.filter((u) => u.body < 4), done = (end, over) => { T.end = end; g.over = over; };
    const P = mine(g, 1, 'pratap')[0], J = mine(g, 1, 'jhala')[0];
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Bring the army over the Banas and gather on the plain of Rakt Talai. There is a ford below Khamnor and one farther east.'); ping(g, PLAIN); }

    // the charge, in two parts, and its breath
    if (!T.go) {
      const wade = (u) => g.map.terrain[g.map.idx(Math.floor(u.x), Math.floor(u.y))] === T_FORD;
      for (const u of own) if (u.type !== 'mansingh') wear(u, wade(u) ? like(u.type, 'wade', (d) => ({ speed: d.speed * 0.3 })) : UNITS[u.type]);
      T.men = own.length; T.here = own.filter(over).length; if (!T.all_over && T.here >= T.men * 0.9) { T.all_over = g.time; say(g, 'The army is across. Now stand together on the plain. Below the pass the ground is all thorns and holes, and they know every hole.'); }
      if (T.vans === 2 && !T.raid && g.time > AGAIN) { // the second time with the best of the first line
        T.raid = 1; T.vans = 1; for (const u of foes) if (u.body === 1 && u.type === 'mewarhorse') u.van = 1; for (const u of mine(g, 1)) if (u.van) { u.back = u.fled = false; u.order = null; u.hp = Math.max(u.hp, u.maxHp * 0.7); }
        say(g, 'They come again, and this time there are more of them. Hold the plain, the real charge is still in the pass!', true); ping(g, spot(36, 26));
      }
      const van = foes.filter((u) => u.van);
      if (!T.vans && g.time > SCOUTS) { T.vans = 1; say(g, 'Riders from the pass! They only want to disturb the crossing. Drive them off, but do not follow them.'); ping(g, spot(36, 24)); }
      if (T.vans === 1) { hunt(g, van); if (van.length < 4 || van.reduce((a, u) => a + u.hp, 0) < van.reduce((a, u) => a + u.maxHp, 0) * 0.55) { T.vans = 2; T.quiet = g.time; for (const u of van) { u.fled = u.back = true; u.order = null; } if (van.length) say(g, T.raid ? 'Beaten off again. Now it is quiet in the pass, and that means he is getting ready.' : 'The scouts turn round and ride for the pass. Let them go!'); } }
      if ((T.all_over && T.raid && T.vans === 2 && g.time > T.quiet + READY) || g.time > CROSS) { T.go = g.time; T.s = 'charge'; for (const u of own) if (u.type !== 'mansingh') wear(u, UNITS[u.type]); say(g, 'They come! Hakim Khan Sur on one side, Raja Ramshah of Gwalior on the other, all at a gallop.', true); }
    }
    if (T.go && !T.two && g.time > T.go + 46) { T.two = g.time; say(g, 'The royal umbrella! Now Maharana Pratap himself rides out of the pass.', true); ping(g, MOUTH); }
    if (T.go && !T.turn) {
      const at = riders.filter((u) => own.some((o) => far(o, u) < 4)), rough = at.filter((u) => u.y - O > ROUGH).length > at.length * 0.5; // on ground they know they do not tire so fast
      T.breath = Math.max(0, T.breath - (dt * 100) / BREATH * (rough ? 0.7 : 1.5)); T.rough = rough; if (rough && T.breath > TIRED && !T.warned) { T.warned = 1; say(g, 'On the broken ground their horses stay fresh, and ours stumble. Back to the open plain!', true); ping(g, PLAIN); }
      if (T.breath < TIRED && !T.ripe) { T.ripe = g.time; say(g, T.beat ? 'Their horses are tired now, but the drums will not be believed a second time.' : 'Their horses are wet and slow. Now is the time for the drums!'); }
    }
    const f = FURY[g.difficulty] || 1, k = T.turn ? -1 : step(T);
    for (const u of riders) if (u.type !== 'elephant') { const home = k > 0 && u.y - O > ROUGH; /* below the plain they know every hole */ wear(u, like(u.type, `${g.difficulty}/${k}${home ? '/home' : ''}`, (d) => ({ atk: Math.round((home ? HOMELY : 1) * d.atk * (k < 0 ? (T.stand ? LAST[g.difficulty][0] : 0.78) : 1 + 0.1 * k * f)), armor: (d.armor || 0) + (k > 2 ? 1 : 0), speed: d.speed * (k > 2 ? 1.12 : k > 0 ? 1 : 0.9), ...(u.type === 'pratap' ? { flees: 0.3 } : {}) }))); }
    for (const u of mine(g, 0, 'mansingh')) wear(u, like('mansingh', 'amber', () => ({ flees: 0.02, desc: 'Rajput prince and the Padshah’s general, 25 years old. Badly wounded, he is carried home and comes back while the camp or the Royal Hall stands.' })));

    // whoever is badly hurt while the charge is fresh runs for the river, as the wings did. Only drums that are believed bring him back
    if (T.go && !T.turn && !T.won) for (const u of own) if (!u.def.hero && u.hp < u.maxHp * 0.35 && !(T.beat && T.breath < TIRED)) { u.fled = u.ran = true; u.order = null; if (!T.runs) { T.runs = 1; say(g, 'Our wounded are running for the river. The drums could call them back, but only when the charge is tired.', true); } }
    for (const u of mine(g, 0)) if (u.ran) { if (far(u, MOLELA) > 6) go(g, [u], MOLELA); else if (T.beat && !T.turn) leave(g, u); }

    for (const u of mine(g, 0, 'matchlockman')) wear(u, like('matchlockman', 'volley', (d) => ({ bonus: { ...d.bonus, elephant: 2.6 } }))); // a volley turned the elephants

    // the rear guard: with the drums, or by itself when it is late
    const come = (n) => { T.rear = g.time; for (const u of [...ranks(g, 'mughalhorse', 0, REAR.x, REAR.y, n, 5), ...ranks(g, 'mughalbow', 0, REAR.x + 1, REAR.y - 4, 5, 5)]) tough(u, MAIL[g.difficulty]); ping(g, REAR); };
    if (T.beat && !T.rear) come(10);
    if (!T.turn && T.go && g.time > T.go + LATE) { const been = T.rear; T.beat = T.turn = g.time; if (!been) come(10); say(g, been ? 'The charge has lost its breath at last. Nobody runs for the river any more.' : 'Mihtar Khan has waited long enough. The rear guard rides forward, but without drums.'); } // also when the drums were beaten too early and nobody believed them

    // until the drums have done their work, their wounded gather at the pass and come again
    for (const u of mine(g, 1)) {
      if (!u.back) { if (T.go && !T.turn && !T.won && u.body < 4 && !u.fled && !u.def.hero && u.type !== 'elephant' && u.hp < u.maxHp * 0.4) { u.back = u.fled = true; u.order = null; if (!T.again) { T.again = 1; say(g, 'Their wounded ride back to the pass, bind their wounds and come again. Only the drums can end this.'); } } else continue; }
      if (T.stand && !T.won) { if (far(u, u.post) > 3) go(g, [u], u.post); else { u.back = u.fled = false; u.hp = Math.max(u.hp, u.maxHp * LAST[g.difficulty][u === J ? 2 : 1]); u.order = null; } } // they form a last line before the pass
      else if (T.turn || T.won) { if (!T.won) u.back = u.fled = false; } else if (far(u, MOUTH) > 5) go(g, [u], MOUTH); else { u.back = u.fled = false; u.hp = Math.max(u.hp, u.maxHp * 0.7); u.order = null; }
    }

    // Mewar rides at whoever is nearest. The Bhils hold the pass, and nobody of yours should go there
    if (!T.won) {
      const last = T.stand && g.time < T.stand + HOLDOUT; hunt(g, riders.filter((u) => !u.away && !last && ((u.body < 3 && T.go) || (u.body === 3 && T.two)))); guard(g, riders.filter((u) => !u.away && !(u.van && T.vans === 1) && (T.stand || (u.body < 3 ? !T.go : !T.two))), 9);
      guard(g, foes.filter((u) => u.body === 4), 7);
    }
    if (!T.rocks && own.some((u) => far(u, MOUTH) < 9)) { T.rocks = 1; say(g, 'Arrows from the rocks! The Bhils sit on both sides of the pass. Bring those men back.', true); }

    // the wounded Maharana gives his umbrella away and leaves; nobody can touch him any more
    const alive = mine(g, 1).filter((u) => u.body < 4 && !u.away).length, guarded = !T.turn && riders.length > T.all * 0.12; if (P && !T.gone && guarded && P.hp < P.maxHp * 0.6) P.hp = P.maxHp * 0.6; if (J && !T.gone && J.hp < J.maxHp * 0.8) J.hp = J.maxHp * 0.8; // their men ride between
    const wait = T.turn && g.time < T.turn + 22 && alive > T.all * 0.3; // the rumour needs a moment
    if (!T.gone && T.go && !guarded && !wait && (!P || P.hp < P.maxHp * 0.5 || alive < T.all * 0.42 || (T.turn && !wait))) {
      T.gone = g.time;
      if (P) { P.umbrella = false; P.fled = P.away = true; P.order = null; }
      if (J) { J.umbrella = true; J.hp = Math.max(J.hp, J.maxHp * 0.7); say(g, 'Maharana Pratap is wounded, and his men lead him away. A Jhala chief has taken the royal umbrella. He gathers the others before the pass, so that his lord can get away.'); T.stand = g.time; let n = 0; for (const u of mine(g, 1)) if (u.body < 4 && !u.away) { u.post = { x: STAND.x - 7.5 + (n % 9) * 1.9, y: STAND.y + Math.floor(n / 9) * 1.9 }; if (u === J) u.post = { x: STAND.x, y: STAND.y - 1 }; else n++; if (u.type !== 'elephant') u.maxHp = Math.round(u.maxHp * 2.7); u.fled = u.back = true; u.order = null; } mine(g, 1).filter((u) => u.body === 4).forEach((u, k) => { u.post = { x: STAND.x - 7 + (k % 8) * 2, y: STAND.y + 7 + Math.floor(k / 8) * 1.4 }; }); ping(g, STAND); } else say(g, 'Maharana Pratap is wounded, and his men lead his horse back into the pass.');
    }
    for (const u of mine(g, 1)) if (u.away || (T.won && u.body)) { u.fled = true; const to = far(u, MOUTH) > 4 && u.y < MOUTH.y ? MOUTH : HOME; if (far(u, HOME) < 6) leave(g, u); else go(g, [u], to); }
    if (T.gone && g.time > T.gone + 6 && !T.won && !J && (T.stand ? g.time > T.stand + 14 && alive < T.all * 0.12 : alive < T.all * 0.4)) {
      T.won = g.time; say(g, 'The men of Mewar turn back to the hills. Raja Man Singh lifts his hand: nobody rides after them.');
    }
    if (T.won && g.time > T.won + 9) return done('field', 'victory');
    if (T.won) return;
    if (!M) return done('hero', 'defeat');
    if (T.go && own.length < 9) { T.thin ??= g.time; if (g.time > T.thin + 25) return done('broken', 'defeat'); } else T.thin = undefined; // the drums can still call the wounded back: there is time to beat them
  },

  acts: (g) => { const T = g.task; return T.s === 'charge' && !T.beat && g.time > T.go + 12 && !T.won ? [{ key: 'drums', label: 'Beat the drums' }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'drums' || T.beat || !T.go || T.won) return;
    T.beat = g.time;
    if (T.breath < TIRED) {
      T.turn = g.time; cheer(g, 0.3); for (const u of mine(g, 0)) if (u.ran) { u.ran = u.fled = false; u.hp = Math.max(u.hp, u.maxHp * 0.7); u.order = null; g.cmdMove([u], PLAIN.x + g.rnd() * 6 - 3, PLAIN.y - 3 - g.rnd() * 4, true); } say(g, 'Drums from the rear! “The emperor himself is coming!” It is not true, but our men turn round, and theirs look behind them.');
    } else say(g, 'The drums roll, but the charge is still fresh. They laugh at the noise and ride on.', true);
  },

  rings: (g) => (g.task.go && !(g.task.rough && !g.task.turn) ? [] : [{ x: PLAIN.x, y: PLAIN.y + 1, r: 5, name: 'Open plain' }]),

  tasks(g) {
    const T = g.task, M = mine(g, 0, 'mansingh')[0], out = [], left = soldiers(g, 1).filter((u) => u.body < 4).length;
    if (T.won) out.push('Mewar is leaving the field');
    else if (!T.go) out.push({ text: `Across the Banas: ${T.here || 0} of ${T.men || 0}`, bar: (T.here || 0) / (T.men || 1) }, T.all_over ? 'Stand together on the plain' : `They charge in ${clock(Math.max(0, CROSS - g.time))} at the latest`);
    else if (T.stand) out.push({ text: 'Break the stand of the Jhala chief', bar: Math.min(1, left / T.all), bad: true });
    else if (!T.turn && !T.ripe) out.push({ text: 'The strength of their charge', bar: T.breath / 100, bad: true }, T.beat ? 'The drums are used up' : T.rough ? { text: 'Back to the open plain!', bad: true } : 'Give ground, and wait with the drums');
    else out.push(T.beat ? { text: 'Break the riders of Mewar', bar: Math.min(1, left / T.all), bad: true } : 'They are tired: beat the drums!');
    if (T.gone && !T.won) out.push('Maharana Pratap is getting away. Let him go');
    { const n = mine(g, 0).filter((u) => u.ran).length; if (n && !T.beat) out.push({ text: `${n} men have run`, bad: true }); }
    out.push({ text: `Keep Raja Man Singh safe${health(M)}`, bar: strength(M) }); return out;
  },
  risks: (g) => { const T = g.task; return T.won ? [] : [alive('Raja Man Singh', mine(g, 0, 'mansingh')[0]), T.go && atLeast(soldiers(g, 0).length, 9, true)]; },

  truth: '<b>What happened on 18 June 1576:</b> the first charge of Mewar broke the front and both wings, and many men of the emperor ran. Madho Singh’s reserve held. Then the rear guard came up under Mihtar Khan with drums, and the rumour ran that Padshah Akbar himself was near. Maharana Pratap was wounded, and got away; Mewar tells that a Jhala chief took his umbrella and died in his place. Raja Man Singh had won the field, but he did not let his men pursue. The Padshah was angry, and for a time the Raja was not welcome at court. Some say that he spared the Maharana out of respect; nobody knows. Badayuni, who fought on the Raja’s side, counts about 500 dead, and gives the day as 21 June. He also writes that in the crowd nobody could tell the Rajputs of one army from those of the other.',
  ending(g) {
    const lost = g.stats[0].lost;
    if (g.over === 'victory') return ['The field is won', `${lost} of Raja Man Singh’s men were dead. The Maharana was in the hills, alive. Someone asked Raja Man Singh why he had not followed him. Raja Man Singh looked at the pass and gave no answer.`];
    return [g.task.end === 'hero' ? 'Raja Man Singh is wounded and carried away' : 'The army runs', 'The riders of Mewar went through the lines of Amber as far as the Banas. Padshah Akbar had to send someone else.'];
  },
};

// ================================================================ 5. Gogunda, summer 1576, from the side of Raja Man Singh. The ground: docs/places/gogunda.md, the same town as in the campaign of Maharana Pratap.
// The winner of Haldighati holds the town and is hungry. The store empties every second, and only the carts on the three roads fill it. Men who go out to meet a cart are missing at the barricades.
// Whoever follows the raiders into the hills loses his men there. Nothing can be won here: he who brings the army out alive when the order to leave comes has done well.
const TOWN = { x0: 42, y0: 42, x1: 68, y1: 68 }, HEART = spot(55, 55), INNER = 14.5; // the stockade; inside this square around the middle a man counts as a guard of the town
const PATHS = [['northern', 'n', [56, 50]], ['eastern', 'e', [60, 56]], ['western', 'w', [50, 56]]].map(([name, side, inn]) => ({ name, side, row: [...basin.road(name).filter(([x, y]) => x > 5 && x < 98 && y > 5), inn] }));
export const EXIT = spot(...basin.marks.North), MEET = [spot(51, 33), spot(80, 50), spot(33, 63)]; // the way out; where the raiders fall on a cart, on the northern, eastern and western road
const LURK = [spot(60, 25), spot(84, 60), spot(26, 58)], WATCH = spot(66, 30); // the woods from which they come; the ridge from which the Maharana looks at his town
export const NEED = 14, STAY = 288, FULL = { easy: 18, standard: 18, hard: 14 }, HUNGER = 0.33, BANDS = { easy: 1, standard: 1.25, hard: 1.38 }, GRIT = { easy: 1, standard: 1.1, hard: 1.08 }; // guards that must stay in the town; when the order comes; what a cart brings; what the army eats in a second
const SLOW = { easy: 1.5, standard: 1.5, hard: 1.3 }, EARLY = { easy: 14, standard: 14, hard: 9 }, TOGETHER = { easy: 0.7, standard: 0.7, hard: 0.8 }; // how much more time lies between the carts, and before the order to leave; so many seconds before a cart its road is called out; the share of the army that must be on the northern road at the end
const CARTS = [[14, 2], [50, 0], [84, 1], [116, 2], [146, 0], [172, 1], [202, 2], [230, 0]]; // when a cart comes and on which road
const HOMES = [['house', 44, 44], ['house', 49, 44], ['house', 44, 49], ['storehouse', 49, 49], ['house', 60, 44], ['house', 65, 44], ['house', 65, 49], ['market', 60, 49], ['house', 65, 59], ['house', 59, 65], ['house', 64, 65]];
const home = (u) => Math.max(Math.abs(u.x - HEART.x), Math.abs(u.y - HEART.y)) < INNER;

export const gogunda_amber = {
  names: ['Amber and the emperor', 'Mewar'], flags: ['mughal', 'mewar'], weather: 'monsoon', nobuild: true, notrain: true,
  village: { camp: { king: ['pratap'], hall: 'camp', men: ['bhil', 'swordsman'], name: 'the camp of Maharana Pratap in the hills' }, hall: 'own', guard: 0.6, most: 100, comes: 'The hills close round the town', near: 'The last carts have come in. One minute more.', here: 'No more carts are coming. The hills have closed round the town.', raises: { town: ['villager'], barracks: ['swordsman', 'matchlockman'], stable: ['mughalhorse', 'mughalbow', 'rajput'] } },
  land: basin.with({ woods: 'hills', starts: [[55, 55], basin.marks.Glade], roads: [...basin.roads, [[56, 42], [56, 56], [68, 56]], [[42, 56], [56, 56], [56, 63], [50, 64]]], sights: [['well', 57.5, 52.5], ['cart', 52.5, 46.4], ['log1', 47.5, 53.5], ['haystack', 47.4, 66.4]], keep: () => true, trees: { slope: 0.5, plain: 0.045 } }),
  story: '<b>Raja Man Singh of Amber</b> had won the field at Haldighati. Now he sat in the town of Maharana Pratap. It did not feel like winning. His men had closed the streets with carts and beams, because they feared that the Maharana would come by night. The people had gone to the hills and had taken their grain with them. What was left would not last long. Meet the carts on the roads, but do not leave the town empty, and do not follow the Maharana’s men into the hills. They want to be followed.',
  hint: 'Gather, build and train soldiers first. Meet the carts outside the town, keep fourteen men inside, and stay out of the hills.',

  setup(g) {
    begin(g, { food: 42, n: 0, night: 0, got: 0, lost: 0, gone: 0, trap: 0, said: 0 }); know(g, basin.open);
    fort(g, { x0: O + TOWN.x0, y0: O + TOWN.y0, x1: O + TOWN.x1, y1: O + TOWN.y1, owner: 0, gates: PATHS.map((r) => [r.side, 12]) });
    calm(raise(g, 'town', 0, O + 59, O + 59)); for (const [k, x, y] of HOMES) calm(raise(g, k, 0, O + x, O + y)); mapped(g);
    const M = put(g, 'mansingh', 0, O + 53, O + 57)[0]; M.umbrella = true; if (g.difficulty !== 'hard') M.hp = M.maxHp = Math.round(M.maxHp * 1.4);
    ranks(g, 'matchlockman', 0, O + 49, O + 60, 14, 7); ranks(g, 'rajput', 0, O + 49, O + 64, 18, 6); // in the square
    ranks(g, 'mughalhorse', 0, O + 56, O + 48, 14, 3); ranks(g, 'mughalbow', 0, O + 63, O + 56, 8, 4); ranks(g, 'swordsman', 0, O + 47, O + 56, 12, 6);
    g.task.all = soldiers(g, 0).length;
  },

  judge(g) {
    const T = g.task, M = hero(g, 'mansingh', 'Raja Man Singh'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad) => say(g, t, bad);
    T.inside = own.filter(home).length;
    if (!T.said && g.time > 3) { T.said = 1; words('The store is not even half full. Every sack must come over the hills, and he knows every path there.'); }

    // ---- hunger
    if (!T.leave) {
      const before = T.food; T.food = Math.max(0, T.food - (dt * HUNGER / SLOW[g.difficulty]) * (0.35 + 0.65 * own.length / T.all));
      if (before > 20 && T.food <= 20) words('A fifth of the store is left. The men eat once a day.', true);
      if (T.food <= 0) {
        if (!T.empty) { T.empty = g.time; words('The store is empty. The first men climb over the barriers and go home.', true); }
        const run = own.filter((u) => !u.def.hero); if (run.length && g.time > (T.run || 0)) { T.run = g.time + 2; const u = run[Math.floor(g.rnd() * run.length)]; u.fled = u.off = true; u.order = null; T.gone++; }
      } else { T.empty = 0; for (const u of own) if (home(u) && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.025 * dt); } // rest inside the barricades
    }
    for (const u of mine(g, 0)) if (u.off) { if (far(u, EXIT) < 5) leave(g, u); else go(g, [u], EXIT); }

    // ---- the carts. Driver and oxen are never harmed: whoever loses them loses the grain
    const next = CARTS[T.n] && [CARTS[T.n][0] * SLOW[g.difficulty], CARTS[T.n][1]];
    if (!T.leave && next && !T.warned && g.time > next[0] - EARLY[g.difficulty]) { T.warned = 1; words(`Carts are coming on the ${PATHS[next[1]].name} road. Send men to meet them!`); ping(g, MEET[next[1]]); }
    if (!T.leave && next && g.time > next[0]) {
      const k = T.n++, way = next[1], from = spot(...PATHS[way].row[0]), [cart] = put(g, 'supplycart', 0, from.x, from.y), [driver] = put(g, 'carter', 0, from.x + 1, from.y + 1); T.warned = 0;
      Object.assign(cart, { fled: true, load: 1, road: way, leg: 1, driver: driver.id, no: k, def: like('supplycart', 'grain', (d) => ({ name: 'Grain Cart', speed: d.speed * 1.5, desc: 'Grain for the town. Keep men beside it: whoever stands alone with it has it.' })) }); driver.fled = true; driver.cart = cart.id; driver.def = like('carter', 'grain', (d) => ({ speed: Math.max(d.speed, 1.6) }));
    }
    const carts = mine(g, 0, 'supplycart').filter((c) => c.load);
    for (const c of carts) {
      const row = PATHS[c.road].row, D = g.byId.get(c.driver), foe = near(g, 1, c, 4.5), men = near(g, 0, c, 6.5);
      if (!c.hit && far(c, MEET[c.road]) < 5) { // they were waiting for it
        c.hit = 1; if (g.time > (T.last || 0) + 20) T.last = T.alarm = g.time + 6; const n = many(g, (14 + Math.min(5, c.no) * 2) * BANDS[g.difficulty]), at = LURK[c.road], side = Math.round(n * 0.45);
        for (const u of [...put(g, 'mewarhorse', 1, at.x, at.y, n - side, 3), ...put(g, 'bhil', 1, at.x + 2, at.y + 2, side + 2, 4)]) { u.prey = c.id; u.from = c.road; tough(u, GRIT[g.difficulty]); }
        words(near(g, 0, c, 11).length > 5 ? 'Riders from the woods! Stay with the cart.' : 'Riders from the woods, and nobody is with the cart!', true); ping(g, c);
      }
      if (foe.length && !men.length && foe.some((u) => far(u, c) < 3)) { // it is theirs now
        c.load = 0; c.left = g.time + 25; g.cmdStop([c]); T.lost++; g.events.push({ type: 'unhitch', x: c.x, y: c.y, dir: c.dir }); if (D) { D.run = g.time + 9; g.cmdMove([D], HEART.x, HEART.y, false); }
        words('The cart is lost. They take the sacks on their horses and let the driver and his oxen go.', true); continue;
      }
      if (far(c, spot(...row[c.leg])) < 1.6 && ++c.leg >= row.length) { T.got++; T.food = Math.min(100, T.food + FULL[g.difficulty]); leave(g, c); if (D) leave(g, D); words(T.got === 1 ? 'The first cart is inside. Tonight there is bread.' : 'A cart is inside. The store is a little fuller.'); continue; }
      if (foe.length) { if (c.order) g.cmdStop([c]); } else if (!c.order) { const to = spot(...row[c.leg]); g.cmdMove([c], to.x, to.y, false); }
      if (D && !D.run && far(D, c) > 1.8) go(g, [D], c);
    }
    for (const c of mine(g, 0, 'supplycart')) if (c.left && g.time > c.left) leave(g, c);
    for (const d of mine(g, 0, 'carter')) if ((d.run && g.time > d.run) || (!d.run && !g.byId.get(d.cart))) leave(g, d);

    // ---- the men of Mewar: they strike, and they are gone
    for (const u of mine(g, 1)) {
      if (u.away) { const to = LURK[u.from] || WATCH; if (u.watch) continue; if (far(u, to) < 4) leave(g, u); else go(g, [u], to); continue; }
      if (u.prey) {
        const c = g.byId.get(u.prey), band = foes.filter((q) => q.prey === u.prey); T.band ||= {}; T.band[u.prey] = Math.max(T.band[u.prey] || 0, band.length);
        if (!c || c.dead || !c.load || band.length < T.band[u.prey] * 0.45 || home(u)) { for (const q of band) { q.fled = q.away = true; q.order = null; } if (c && c.load && !c.dead) words('They turn round and ride off. Let them go! The cart is what counts.'); continue; }
        const men = near(g, 0, u, 7); if (men.length) hunt(g, [u]); else { if (u.order && u.order.t === 'attack') u.order = null; if (far(u, c) > 2) go(g, [u], c); }
      } else if (u.trap) { if (!near(g, 0, u, 16).length) { u.fled = u.away = true; u.order = null; } else hunt(g, [u]); }
    }

    // ---- at the barricades, always while others are out at a cart
    if (!T.leave && T.alarm && g.time > T.alarm) {
      T.alarm = 0; T.night++; if (T.inside >= NEED) words('A noise at the barriers! The guards are awake, and it is quiet again. They only wanted to see whether anybody was there.');
      else { T.food = Math.max(0, T.food - ({ easy: 12, standard: 15 }[g.difficulty] || 30)); T.fires = (T.fires || 0) + 1; words(`Only ${T.inside} men are in the town. His men were over the barriers and at the store, and they are gone already!`, true); ping(g, spot(50, 50)); }
    }

    // ---- whoever stands idle outside, with no cart and no enemy near him, comes back to the town by himself (not on Hard)
    if (!T.leave && g.difficulty !== 'hard') for (const u of own) {
      const busy = u.order || home(u) || carts.some((c) => far(c, u) < 16 || far(MEET[c.road], u) < 12) || (CARTS[T.n] && T.warned && far(MEET[CARTS[T.n][1]], u) < 14) || foes.some((v) => !v.away && far(v, u) < 12);
      u.idle = busy ? 0 : (u.idle || 0) + dt; if (u.idle > 5) { u.idle = 0; g.cmdMove([u], HEART.x + u.id % 7 - 3, HEART.y + (u.id >> 3) % 7 - 3, false); }
    }

    // ---- whoever follows them into the hills
    if (!T.leave && g.time > T.trap) {
      const lost = own.filter((u) => far(u, HEART) > 25 && !carts.some((c) => far(c, u) < 14 || far(MEET[c.road], u) < 11) && !(CARTS[T.n] && T.warned && far(MEET[CARTS[T.n][1]], u) < 12));
      const deep = lost.filter((u) => lost.filter((q) => far(q, u) < 8).length >= 4); T.deep = deep.length ? (T.deep || 0) + 1 : 0;
      if (T.deep > 9) { // seconds in which somebody could have turned back
        const u = deep[0]; T.trap = g.time + 24; T.deep = 0; T.traps = (T.traps || 0) + 1; const n = many(g, 9 + lost.length * 0.35);
        for (let k = 0; k < 3; k++) { const a = k * 2.1 + 0.4; for (const q of put(g, k === 2 ? 'mewarhorse' : 'bhil', 1, u.x + Math.cos(a) * 9, u.y + Math.sin(a) * 9, Math.round(n / 2), 3)) { q.trap = 1; q.from = 0; } }
        words('Arrows from all sides! This is what they wanted. Back to the town!', true); ping(g, u);
      }
    }

    // ---- the order to leave, and the way out
    if (!T.leave && g.time > STAY * SLOW[g.difficulty]) { T.leave = g.time; words('An order from the emperor: the army is to leave Gogunda. Lead them out by the northern road, and keep them together.'); ping(g, EXIT); for (const u of foes) { u.fled = u.away = true; u.order = null; } }
    if (T.leave) {
      T.out = own.filter((u) => far(u, EXIT) < 9).length;
      if (!T.rear && M && !home(M)) { // by whichever gate he leaves the town
        T.rear = g.time; const [P] = put(g, 'pratap', 1, WATCH.x, WATCH.y); Object.assign(P, { fled: true, away: true, watch: true }); words('On the ridge stands a rider under an umbrella. It is Maharana Pratap. He looks at his town, and he waits until the army is gone.'); P.umbrella = true; ping(g, WATCH);
        for (const u of [...put(g, 'mewarhorse', 1, O + 62, O + 33, many(g, 12), 4), ...put(g, 'bhil', 1, O + 60, O + 31, many(g, 12), 4)]) { u.tail = 1; u.from = 0; }
      }
      const tail = foes.filter((u) => u.tail); T.tail = Math.max(T.tail || 0, tail.length); // some of his men cannot wait
      for (const u of tail) if (tail.length < T.tail * 0.5 || g.time > T.rear + 40) { u.fled = u.away = true; u.order = null; } else { hunt(g, [u]); if (u.order && u.order.t === 'attack' && M && u.order.id === M.id) { const q = near(g, 0, u, g.difficulty === 'hard' ? 14 : 60).filter((v) => v !== M && !v.fled && own.includes(v)).sort((a, b) => far(a, u) - far(b, u))[0]; if (q) g.cmdAttack([u], q); } } // they strike at the end of the column, not at its leader
      const P = mine(g, 1, 'pratap')[0]; if (P && T.out > own.length * 0.6 && !near(g, 0, spot(58, 35), 9).length) go(g, [P], spot(58, 37)); // he comes down when you are gone
      if (M && far(M, EXIT) < 9 && T.out >= own.length * TOGETHER[g.difficulty] && T.rear && g.time > T.rear + 3 && !foes.some((u) => u.tail && !u.fled)) return done('out', 'victory');
      if (g.time > T.leave + 100) return done('late', 'defeat');
    }
    if (!M) return done('hero', 'defeat');
    if (own.length < T.all * 0.45) return done(T.gone > 12 ? 'hunger' : 'broken', 'defeat');
  },

  rings: (g) => { const T = g.task, n = CARTS[T.n]; if (T.leave) return [{ x: EXIT.x, y: EXIT.y, r: 6, name: 'The way out' }]; return [...(T.warned && n ? [n[1]] : []), ...mine(g, 0, 'supplycart').filter((c) => c.load && !c.hit).map((c) => c.road)].map((k) => ({ x: MEET[k].x, y: MEET[k].y, r: 4, name: 'Cart road' })); },

  tasks(g) {
    const T = g.task, M = mine(g, 0, 'mansingh')[0], safe = { text: `Keep Raja Man Singh safe${health(M)}`, bar: strength(M) };
    if (T.leave) return [...(soldiers(g, 1).some((u) => u.tail) ? [{ text: 'Drive off the riders behind the column', bad: true }] : []), { text: `On the northern road: ${T.out || 0} of ${soldiers(g, 0).length}`, bar: (T.out || 0) / Math.max(1, soldiers(g, 0).length) }, `Be gone in ${clock(Math.max(0, T.leave + 100 - g.time))}`, safe];
    const n = CARTS[T.n], on = [...new Set(mine(g, 0, 'supplycart').filter((c) => c.load).map((c) => PATHS[c.road].name))], out = [{ text: T.food > 0 ? `Grain in the town: ${Math.ceil(T.food)}%` : 'The store is empty', bar: T.food / 100, bad: T.food < 20 }];
    out.push(on.length ? `Carts on the ${on.join(' and ')} road` : n ? `Next cart: ${PATHS[n[1]].name} road, ${clock(Math.max(0, n[0] * SLOW[g.difficulty] - g.time))}` : 'No more carts are coming');
    out.push({ text: `Guards in the town: ${T.inside || 0} (${NEED} needed)`, bad: (T.inside || 0) < NEED }); if (T.gone) out.push({ text: `${T.gone} men have gone home`, bad: true });
    out.push(safe); return out;
  },
  risks: (g) => { const T = g.task; return [alive('Raja Man Singh', mine(g, 0, 'mansingh')[0]), atLeast(soldiers(g, 0).length, Math.ceil(T.all * 0.45), true), T.leave && until('Be gone in', T.leave + 100 - g.time)]; },

  truth: '<b>What happened in the summer of 1576:</b> Raja Man Singh took Gogunda within a week of the battle at Haldighati. His army was the winner, and yet it sat behind its barriers and had too little grain, because the roads were not safe. So we are told by later writers, who quote Badayuni, a man of that army. The army soon left, and Maharana Pratap came back; the usual date is July 1576, but it is poorly recorded. Padshah Akbar was not pleased with Raja Man Singh, and for a time he was not welcome at court. How long that lasted, nobody knows for certain. In October the Padshah set out for Mewar himself, with a much larger army. The fights for the carts in this chapter are our own idea of those weeks. No chronicle describes them one by one.',
  ending(g) {
    const T = g.task, n = soldiers(g, 0).length;
    if (g.over === 'victory') return ['The army has left Gogunda', `${n} of ${T.all} men were still with Raja Man Singh. Behind the army Maharana Pratap rode down to his town. Raja Man Singh had won the battle, and the Maharana had his house back.`];
    return { hero: ['Raja Man Singh is wounded and carried away', 'Without him nobody kept the men together. They left the town by night, each by a different road.'], hunger: ['The army has gone home', 'Nobody was beaten here. The men were hungry, and in the end there were too few to guard the barriers.'], late: ['The army stayed too long', 'The road was closed again, and there was nothing left to eat. The emperor would ask why his order had not been obeyed.'] }[T.end] || ['The army is broken', 'Too many men were lying on the roads and in the hills. The town could not be held.'];
  },
};

// ================================================================ 6. Ahmadnagar, winter 1595 to 1596, from the side of Prince Murad. The ground: docs/places/ahmednagar.md, the same fort as in the campaign of Sultana Chand Bibi.
// First the tunnels: men stand at their mouths and dig, riders from outside disturb them, and the people in the fort find two of them. The third brings down a piece of wall.
// The fort itself cannot be taken. A storm makes an impression while it is fresh; whoever stays in the gap meets one new guard after the other. Strike, go back, rest, strike again: at last she offers terms.
// To accept them is the victory. Whoever wants everything is still there when the armies of three kingdoms come.
export const HEADS = [[83.5, 45], [84, 49], [83.5, 57.5], [82.5, 63]].map(([x, y]) => spot(x, y)), BREACH = spot(77.5, 54), TENTS = spot(94, 54); // the mouths of the tunnels between the ditch and the stream; the gap; the camp of the prince
const HOLES = [51, 56, 52, 55, 53, 54], YARD = spot(71.5, 54), DIG = 38, DIGGERS = 4, FUSE = 180, FRESH = { easy: 42, standard: 40, hard: 24 }, SPARE = { easy: 15, standard: 14, hard: 9 }, RESTED = 9, ARMIES = { easy: 620, standard: 570, hard: 420 }, LEAST = { easy: 0.12, standard: 0.15, hard: 0.18 }, FRESHMEN = { easy: 5, standard: 6, hard: 8 }, SENDS = [20, 48, 78, 108, 138]; // the gap from both ends to the middle; seconds for a tunnel, and by how many men; when it must be done; how long a storm is fresh; after how many seconds more fresh men come against it, again and again; how long they have to be away; when the three kingdoms come, counted from the breach; with less than this share of his men the prince gives up; when riders come during the digging
const RELIEF = [{ at: [112, 40], men: { savar: 10, archer: 6 }, say: 'Abhang Khan comes out of the night with his riders. He wants to break through to the fort!' }, { at: [112, 70], men: { savar: 11, swordsman: 7 }, say: 'Shah Ali tries it from the other side. Stop him before he reaches the ditch!' }]; // so near came the friends of the fort during the siege
const WILL = { easy: 1.15, standard: 0.95, hard: 1.25 }; // what a second of fresh storm is worth

export const ahmednagar_murad = {
  names: ['The army of the prince', 'Ahmadnagar'], flags: ['mughal', 'ahmadnagar'], weather: 'fair', nobuild: true, notrain: true,
  village: { camp: { king: [], name: 'the camp of the Deccan armies' }, hall: 'camp', guard: 0.6, grace: 420, most: 100, comes: 'The work on the tunnel begins', near: 'The trenches are ready. One minute more.', here: 'The trenches are ready, and the digging begins.', raises: { camp: ['villager'], barracks: ['swordsman', 'spearman', 'matchlockman'], stable: ['mughalhorse', 'mughalbow'] } },
  land: plain.with({ woods: 'plains', wells: 0, starts: [[94, 54], [65, 57]], sights: [['well', 59.5, 56.5], ['well', 69.5, 51.5], ['well', 70.5, 61.5], ['well', 61.5, 64.5], ['cart', 101.5, 50.5], ['haystack', 100.5, 60.5]] }),
  story: '<b>Prince Murad</b> was a son of Padshah Akbar. One of the parties in Ahmadnagar had called him in, and before he came it wished that it had not. Now the gates were shut, and behind the wall stood Sultana Chand Bibi. The prince’s generals did not speak to each other. His grain was short, and three kingdoms were sending an army to help her. Nobody could starve this fort. Dig under the wall, storm the gap, and show her that the prince means it. And when the Sultana offered something, the prince had to think well before he said no.',
  hint: 'Gather, build and train soldiers first. Dig three tunnels. Then strike at the gap, go back to rest, and strike again, until she offers peace.',

  setup(g) {
    begin(g, { s: 'dig', said: 0, send: 0, will: 0, dash: 0, off: 99, guard: 0, storms: 0, found: 0, heads: HEADS.map(() => ({ dug: 0, done: 0 })) });
    clear(g, (e) => within(e) || far(e, BREACH) < 13 || far(e, TENTS) < 11 || RIM.some(([x, y]) => far(e, spot(x, y)) < 3));
    calm(g.addBuilding('gate_y', 1, O + 52, O + 55, true));
    RIM.forEach(([x, y], i) => { const [a, b] = RIM[(i + 1) % RIM.length]; for (let n = Math.max(Math.abs(a - x), Math.abs(b - y)), k = 0; k < n; k++) { const X = O + x + Math.sign(a - x) * k, Y = O + y + Math.sign(b - y) * k; if (g.canPlace(1, 'wall', X, Y, true)) calm(g.addBuilding('wall', 1, X, Y, true)); } });
    for (const [k, x, y] of [['town', 62, 54], ['house', 57, 60], ['house', 60, 61], ['house', 57, 52], ['house', 64, 64], ['house', 67, 61], ['house', 61, 49], ['storehouse', 66, 50], ['barracks', 64, 67]]) calm(raise(g, k, 1, O + x, O + y));
    for (const [x, y] of [[92, 44], [96, 46], [100, 47], [102, 54], [101, 58], [97, 62], [92, 63]]) calm(raise(g, 'camp', 0, O + x, O + y));
    const M = put(g, 'murad', 0, TENTS.x + 4, TENTS.y)[0]; M.umbrella = true;
    ranks(g, 'swordsman', 0, O + 93, O + 50, 16, 8); ranks(g, 'spearman', 0, O + 93, O + 53.4, 12, 6); ranks(g, 'rajput', 0, O + 93, O + 57, 10, 5); ranks(g, 'matchlockman', 0, O + 94, O + 60, 12, 6); ranks(g, 'mughalbow', 0, O + 99, O + 50.5, 8, 2);  ranks(g, 'mughalhorse', 0, O + 98, O + 57, 8, 2);
    const C = put(g, 'chandbibi', 1, YARD.x - 1, YARD.y)[0]; C.umbrella = true; C.fled = true; // she stands in the gap and nobody can harm her
    for (const [type, x, y, n, wide] of [['swordsman', 72.5, 50.5, many(g, 16), 4], ['spearman', 72.5, 56, many(g, 13), 4], ['archer', 69, 51, many(g, 13), 3], ['matchlockman', 69, 57, many(g, 5), 3]]) for (const u of station(ranks(g, type, 1, O + x, O + y, n, wide))) { u.fort = 1; tough(u, 1.8); }
    put(g, 'villager', 1, O + 70, O + 59, 8, 4).forEach((u) => { u.fled = true; u.mason = 1; });
    know(g, plain.open); mapped(g); for (const u of soldiers(g, 0)) tough(u, u.def.hero ? 1.3 : { easy: 2.5, standard: 2.6, hard: 2.75 }[g.difficulty]); /* riders and foot in mail: a storm is hard, and most of them come back */ g.task.all = soldiers(g, 0).length; for (const p of g.players) p.popCap = 200;
  },

  judge(g) {
    const T = g.task, M = hero(g, 'murad', 'Prince Murad'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad) => say(g, t, bad), C = mine(g, 1, 'chandbibi')[0];
    if (T.peace) { if (g.time > T.peace + 7) done('peace', 'victory'); return; }
    if (!M) return done('hero', 'defeat');
    if (own.length < T.all * LEAST[g.difficulty]) return done('broken', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; words('Four places are marked beyond the ditch. Send men to dig there. Three tunnels must be ready.'); for (const h of HEADS) ping(g, h); }
    for (const u of own) if (u.x > O + 90 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.045 * dt); // rest in the camp
    for (const u of foes) if (u.rider) { if (T.s !== 'dig' && !T.late && g.time > T.t1 + 14) { u.fled = u.away = true; u.order = null; } else hunt(g, [u]); }
    for (const u of mine(g, 1)) if (u.away) { const to = u.y < O + 54 ? spot(92, 26) : spot(96, 86); if (far(u, to) < 5) leave(g, u); else go(g, [u], to); }
    for (const u of foes) if (u.fort) { if (own.some((o) => within(o) || far(o, BREACH) < 6)) { if (T.s !== 'dig') hunt(g, own.some((o) => far(o, u) < 12 && o.x < O + 81) ? [u] : []); } if (u.x > O + 81 && u.order) u.order = null; }
    guard(g, foes.filter((u) => u.fort), 11);

    if (T.s === 'dig') {
      T.heads.forEach((h, k) => {
        if (h.done || T.boom) return; h.n = own.filter((u) => far(u, HEADS[k]) < 3 && !u.def.hero && !u.housed).length; if (h.n >= DIGGERS && !near(g, 1, HEADS[k], 4).length) h.dug += dt * Math.min(1.25, h.n / 8);
        if (h.dug >= DIG) { h.done = g.time; T.ready = (T.ready || 0) + 1; ping(g, HEADS[k]); if (T.ready < 3) { T.lost = Math.max(g.time, T.lost || 0) + 6; words('This tunnel reaches the wall. Bring the powder!'); } else { T.boom = g.time + 9; words('The third one is loaded. The prince does not want to wait for the other generals. Light it! Everybody back!'); } }
      });
      if (T.found < Math.min(2, T.ready || 0) && g.time > T.lost) { T.lost = g.time + 5; T.found++; words(T.found === 1 ? 'They have found it! Somebody in there put an ear to the ground and carried our powder away.' : 'The second one is empty too. They hear every spade. Quickly, the third!', true); }
      if (T.send < SENDS.length && g.time > SENDS[T.send]) { const north = T.send++ % 2 === 0, x = O + (north ? 86 : 84), y = O + (north ? 32 : 76); for (const u of ranks(g, 'savar', 1, x, y, many(g, 10 + T.send), 4)) u.rider = 1; for (const u of ranks(g, 'archer', 1, x, y + (north ? -4 : 4), many(g, 5), 5)) u.rider = 1; words(north ? 'Riders of the Deccan from the north! They want our diggers.' : 'Riders from the south, along the stream! Cover the diggers.', true); ping(g, { x, y }); }
      if (T.boom && g.time > T.boom) {
        T.s = 'storm'; T.t1 = g.time; T.cells = HOLES.map((y) => [77, y]); T.calm = 1; T.next = g.time + 24;
        for (const [x, y] of T.cells) { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); if (b && b.type === 'wall') { b.fled = false; g.kill(b); } }
        ping(g, BREACH); words('The wall is down! Over the filled ditch, and into the gap. When the men grow tired, bring them back.');
      } else if (!T.boom && g.time > FUSE) return done('dig', 'defeat');
      return;
    }

    // ---- the storm
    const t = g.time - T.t1, men = own.filter((u) => !u.housed && (within(u) || far(u, BREACH) < 4.5)), n = men.length; T.men = n;
    if (n) { if (T.off >= RESTED) { T.dash = 0; T.storms++; T.guard = 0; } T.off = 0; T.dash += dt; } else T.off += dt;
    const fresh = T.dash < FRESH[g.difficulty]; if (n && T.dash > FRESH[g.difficulty] - 9 && T.called !== T.storms) { T.called = T.storms; words('The men are growing tired. Call them back to the camp now.'); }
    if (n >= 8) T.will = Math.max(0, Math.min(100, T.will + dt * (fresh ? WILL[g.difficulty] || WILL.standard : g.difficulty === 'easy' ? 0.1 : -0.2))); /* a storm that is spent only gives her courage */ else if (T.will < 100) T.will = Math.max(0, T.will - dt * 0.12);
    if (n && T.dash > FRESH[g.difficulty] + T.guard * SPARE[g.difficulty] && soldiers(g, 1).length < 90) { T.guard++; for (const u of station(ranks(g, T.guard % 2 ? 'swordsman' : 'spearman', 1, YARD.x - 5, YARD.y - 1 + (T.guard % 2) * 3, many(g, FRESHMEN[g.difficulty] || 6), 4))) { u.fort = 1; tough(u, 1.8); } words(T.guard === 1 ? 'Fresh men come out of the houses, and she leads them to the gap. This storm is over. Go back and rest!' : 'More and more of them come. Go back!', true); }
    if (!n && T.off > RESTED && !T.calm) { T.calm = 1; const spare = foes.filter((u) => u.fort), keep = many(g, 45); spare.slice(keep).forEach((u) => leave(g, u)); if (spare.length < keep) for (const u of station(ranks(g, 'swordsman', 1, YARD.x - 5, YARD.y - 2, keep - spare.length, 5))) { u.fort = 1; tough(u, 1.8); } for (const u of foes) if (u.fort) u.hp = u.maxHp; words(T.will < 100 ? 'It is quiet in the gap. Now they are carrying stones. When the men have rested, strike again.' : 'It is quiet in the gap.'); } if (n) T.calm = 0;
    for (const u of foes) if (u.fort) wear(u, far(u, C) < 9 ? like(u.type, 'queen', (d) => ({ atk: d.atk * 0.8, armor: (d.armor || 0) + 1 })) : like(u.type, 'hungry', (d) => ({ atk: d.atk * 0.6 }))); // near her they fight better
    if (!T.scene && n) { T.scene = 1; words('A woman in armour stands in the gap, a sword in her hand and a veil before her face. The men stop for a moment.'); }
    const place = n ? spot(74, 54) : YARD; if (far(C, place) > 1.5) go(g, [C], place);

    // the masons: they are never touched, and work where nobody fights
    const at = (c) => g.byId.get(g.map.occ[g.map.idx(O + c[0], O + c[1])]), begun = T.cells.map(at).filter((b) => b && b.type === 'wall' && !b.built); T.up = T.cells.filter((c) => { const b = at(c); return b && b.type === 'wall' && b.built; }).length;
    if (!n && g.time > T.next && !begun.length) { const c = T.cells.find((q) => !at(q)); if (c) { const b = g.addBuilding('wall', 1, O + c[0], O + c[1], false); if (b) { g.stepAside([b]); T.next = g.time + 20; } } }
    for (const u of mine(g, 1, 'villager')) { if (n) { if (far(u, spot(67, 58)) > 3) go(g, [u], spot(67, 58)); } else if (begun.length && (!u.order || u.order.t === 'move')) g.cmdBuild([u], begun[0]); }

    // between the storms friends of the fort try to break through to it by night, past the camp of the prince: Abhang Khan, then Shah Ali
    const band = foes.filter((u) => u.relief), came = T.relief || 0;
    if (came < RELIEF.length && !T.late && !T.offer && !band.length && (T.reliefAt ? g.time > T.reliefAt : T.calm && T.off > RESTED && T.storms > came)) { if (!T.reliefAt) T.reliefAt = g.time + 6; else {
      const R = RELIEF[came], at = spot(...R.at), k = { easy: 0.8, standard: 1, hard: 0.7 }[g.difficulty]; T.relief = came + 1; T.reliefAt = 0; let row = 0; for (const [type, n] of Object.entries(R.men)) for (const u of ranks(g, type, 1, at.x, at.y + 3 * row++, many(g, n * k), 5)) u.relief = 1; words(R.say, true); ping(g, at); } }
    if (band.length > 0 && !T.met) T.met = band.length; T.met = band.length ? Math.max(T.met, band.length) : 0;
    if (band.length && band.length <= T.met * 0.35) { for (const u of band) { u.fled = u.away = true; u.order = null; } words(T.through ? 'The rest turn back into the dark.' : 'They turn back into the dark. Nobody has got through to the fort.'); T.through = 0; }
    else for (const u of band) { // they want to get in, not to win here: they fight whoever bars their way, and leave the prince alone
      if (u.x < O + 81) { u.relief = 0; u.fort = 1; u.post = { x: YARD.x, y: YARD.y }; T.will = Math.max(0, T.will - 2); if (!T.through) { T.through = 1; words('Some of them are through, and the fort cheers.', true); } continue; }
      const foe = near(g, 0, u, 7).filter((v) => v !== M && !v.fled)[0]; if (foe) { if (!u.order || u.order.t !== 'attack' || u.order.id === M.id) g.cmdAttack([u], foe); } else { if (u.order && u.order.t === 'attack') u.order = null; go(g, [u], BREACH); }
    }

    // the terms, and the armies of the three kingdoms
    if (T.will >= 100 && (came < RELIEF.length || band.length)) T.will = 99; // she still hopes for them
    if (T.will >= 100 && !T.offer) { T.offer = g.time; words('A messenger with a white cloth! Sultana Chand Bibi offers the prince the land of Berar. She keeps Ahmadnagar, and the boy stays king.'); ping(g, BREACH); }
    if (!T.near && t > ARMIES[g.difficulty] - 45) { T.near = 1; words('The scouts have seen dust in the south. Three kingdoms are coming together, under Suhail Khan.', true); }
    if (!T.late && t > ARMIES[g.difficulty]) { T.late = g.time; for (const [type, x, y] of [['savar', 100, 76], ['savar', 94, 78], ['savar', 106, 72], ['archer', 98, 80]]) for (const u of ranks(g, type, 1, O + x, O + y, many(g, 13), 5)) u.rider = 1; words('The armies of the Deccan are here. Nobody in the fort talks about Berar any more.', true); ping(g, spot(100, 74)); }
    if (T.late && g.time > T.late + 60) return done('late', 'defeat');
  },

  acts: (g) => { const T = g.task; return T.offer && !T.peace && !T.late ? [{ key: 'peace', label: 'Accept the peace' }] : []; },
  act(g, key) { const T = g.task; if (key !== 'peace' || !T.offer || T.late || T.peace) return; T.peace = g.time; for (const u of g.active) if (u.kind === 'unit' && !u.dead && u.type !== 'chandbibi') { u.fled = true; u.order = null; } say(g, 'The drums are silent. On both sides men put down their weapons and ask for water.'); },

  night: (g) => { const T = g.task || {}; return T.t1 ? Math.max(0, Math.min(0.9, (g.time - T.t1) / 25)) : 0; },
  lights: (g) => [{ x: BREACH.x - 4, y: BREACH.y - 3.6, r: 5 }, { x: BREACH.x - 4, y: BREACH.y + 3.8, r: 5 }, { x: BREACH.x + 6, y: BREACH.y, r: 4 }, { x: O + 65, y: O + 57, r: 5 }, ...g.ents.filter((e) => e.type === 'camp' && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 2.8 }))],
  rings: (g) => { const T = g.task; return T.s === 'dig' ? T.heads.flatMap((h, k) => (h.done ? [] : [{ x: HEADS[k].x, y: HEADS[k].y, r: 3, name: 'Tunnel' }])) : T.offer ? [] : [{ x: BREACH.x - 2, y: BREACH.y, r: 4.5, name: 'The gap' }]; },

  tasks(g) {
    const T = g.task, M = mine(g, 0, 'murad')[0], out = [];
    if (T.s === 'dig') {
      out.push(`Tunnels dug: ${T.ready || 0} of 3`); T.heads.forEach((h) => { if (!h.done && h.dug > 0) out.push({ text: h.n >= DIGGERS ? 'Digging' : `A tunnel waits for ${DIGGERS} men`, bar: Math.min(1, h.dug / DIG) }); });
      if (T.found) out.push({ text: `Found by them: ${T.found}`, bad: true }); if (!T.boom) out.push({ text: `The wall must fall within ${clock(Math.max(0, FUSE - g.time))}` });
    } else {
      out.push(T.offer ? 'She offers Berar for peace' : { text: 'She sees that the prince means it', bar: T.will / 100 });
      if (!T.offer) out.push(T.men ? { text: T.dash < FRESH[g.difficulty] - 9 ? 'The storm is fresh' : T.dash < FRESH[g.difficulty] ? 'The men grow tired. Call them back' : 'The storm is spent. Go back!', bar: Math.max(0, 1 - T.dash / FRESH[g.difficulty]), bad: T.dash >= FRESH[g.difficulty] - 9 } : T.off < RESTED ? 'Let them rest in the camp' : 'Strike again when the men are ready');
      if (!T.late) out.push({ text: `Her allies are here in ${clock(Math.max(0, T.t1 + ARMIES[g.difficulty] - g.time))}`, bad: g.time > T.t1 + ARMIES[g.difficulty] - 60 }); else out.push({ text: 'Three kingdoms are here', bad: true });
    }
    out.push({ text: `Keep Prince Murad safe${health(M)}`, bar: strength(M) }); return out;
  },
  risks: (g) => { const T = g.task; return T.peace || T.offer ? [] : [alive('Prince Murad', mine(g, 0, 'murad')[0]), T.s === 'dig' ? !T.boom && until('Wall down by', FUSE - g.time) : until(T.late ? 'Go in' : 'Her allies', (T.late ? T.late + 60 : T.t1 + ARMIES[g.difficulty]) - g.time), atLeast(soldiers(g, 0).length, Math.ceil(T.all * LEAST[g.difficulty]), true)]; },

  truth: '<b>What happened at Ahmadnagar:</b> the army of Prince Murad reached the fort in December 1595. Five mines were dug, and the defenders emptied two. On 20 February 1596 the third blew down about 25 metres of wall. The prince had not waited for his other generals. The storm failed, and by morning the wall stood two metres high again, because Sultana Chand Bibi stood in the gap. Both sides were hungry. In the peace the emperor received Berar, and she kept Ahmadnagar. A writer of the Deccan tells that men of the general Shahbaz Khan had robbed the people of the town, and that the prince had some of them hanged for it. Historians differ about the exact day.',
  ending(g) {
    const T = g.task, n = soldiers(g, 0).length;
    if (g.over === 'victory') return ['Peace, and Berar', 'Prince Murad took Berar home to the emperor, a whole country. The fort he did not take. When he rode away, somebody on the wall was still laying stones.'];
    return { hero: ['Prince Murad is wounded and carried away', 'Without him the generals agreed on nothing at all. The tents were taken down the same night.'], dig: ['The wall still stands', 'The powder was wet, the grain was eaten, and her allies were on the way.'], late: ['Three kingdoms have come', 'Prince Murad could have had Berar without another shot. Now his men had to fight for the road home.'] }[T.end] || ['The army is spent', `Only ${n} men still answered when they were called. The gap was behind them, and it was closing.`];
  },
};

// ================================================================ 2. Ranthambore, 8 February to 21 March 1569, from the side of Akbar. The ground: docs/places/lastgate.md, the rock of Hammir Dev Chauhan 268 years later.
// Nobody climbs this rock. The guns have to go up the hill of Ran, which looks the fort in the face, and there is no road for them: men have to open it, block after block, while riders come out of the gorge.
// Oxen draw the guns, so a gun halts as soon as an enemy is near, and the oxen are led away. Nobody ever shoots at them.
// Once the guns speak the fort answers, wherever many men stand close together at the edge. Rao Surjan Hada loses heart slowly; then he sends his two sons. To receive them as guests is the victory.
export const VALE = spot(12, 52), HILL = spot(48, 80), EDGE = 73.5; // the lower camp; the camp on the hill of Ran; nearer to the fort than this line its guns reach everybody
export const BLOCKS = [[19.5, 58.5], [27, 64.2], [35, 68], [42, 72.5]].map(([x, y]) => spot(x, y)), BATTERY = [[40.5, 70.5], [46.5, 70.5], [52.5, 71]].map(([x, y]) => spot(x, y)); // where the way is closed; where the guns are to stand
const WORK = 38, HANDS = 6, ROLL = 1.15, SETOUT = [6, 30, 54], SALLY = [26, 58, 92, 128, 166, 206, 248, 292, 336, 380], HEATS = { easy: 640, standard: 610, hard: 510 }, heat = (g) => HEATS[g.difficulty] || 610, GORGE = spot(35, 57.6), DOORS = [GORGE, spot(58, 62)], SHAKE = { easy: 0.2, standard: 0.15, hard: 0.2 }; // seconds of work for a block, and by how many men; pace of a gun; when the guns set out and when riders come; when the hot season ends it; where they come out; what one gun takes from his heart in a second

export const ranthambore_akbar = {
  names: ['Mughals', 'Hadas of Bundi'], flags: ['mughal', 'chauhan'], weather: 'fair', folk: true, nobuild: true, notrain: true,
  village: { camp: { king: [], name: 'the camp of Rao Surjan Hada' }, hall: 'camp', guard: 0.6, most: 100, comes: 'The siege begins', near: 'The camps are pitched. One minute more.', here: 'The camps are pitched, and the siege begins.', raises: { camp: ['villager'], barracks: ['swordsman', 'spearman', 'matchlockman'], stable: ['mughalhorse', 'mughalbow'] } },
  land: ran.with({ woods: 'hills', wells: 0, starts: [[14, 53], [58.4, 49.4]], sights: [['pavilion_g', 55.5, 47.5], ['well', 73.5, 51.5], ['cart', 67.5, 53.6], ['haystack', 78.5, 47], ['cart', 13.5, 45.6], ['haystack', 7.5, 47.5], ['kund_sand', 59.5, 53.5], ['kund_sand', 68.5, 51.5], ['kund_sand', 84.5, 52.5]] }),
  story: '<b>Padshah Akbar</b> was twenty-six years old, and had been emperor since he was thirteen. A year before he had taken Chittor, and thousands of country people were killed there by his order. On this rock everybody knew it. Now he stood before Ranthambore, which Rao Surjan Hada of Bundi held. Nobody could climb these walls. But across the deep valley lay the hill of Ran, and from there guns could look into the fort. There was no road up that hill. Make one. And if Rao Surjan wants to talk, let there be peace. Too many died at Chittor.',
  hint: 'Gather, build and train soldiers first. Clear the way up the hill, guard the guns, and keep the men back from the edge. Receive his sons when they come.',

  setup(g) {
    begin(g, { said: 0, heart: 100, sally: 0, blocks: BLOCKS.map(() => 0), guns: SETOUT.map(() => ({ id: 0, leg: 0, s: 0, nail: 0 })), mark: null, next: 0 });
    const P = FORT4, [X, Y] = P.door; clear(g, (e) => P.within(e) || far(e, P.gate) < 6 || far(e, HILL) < 9 || far(e, VALE) < 9 || BATTERY.some((b) => far(e, b) < 3) || BLOCKS.some((b) => far(e, b) < 3.5));
    const wall = (x, y) => { if (g.canPlace(1, 'wall', O + x, O + y, true)) calm(g.addBuilding('wall', 1, O + x, O + y, true)); };
    calm(g.addBuilding('gate_x', 1, O + X, O + Y, true));
    P.rim.forEach(([x, y], i) => { const [a, b] = P.rim[(i + 1) % P.rim.length]; for (let n = Math.max(Math.abs(a - x), Math.abs(b - y)), k = 0; k < n; k++) { const p = x + Math.sign(a - x) * k, q = y + Math.sign(b - y) * k; if (q !== Y || p < X || p > X + 3) wall(p, q); } });
    calm(raise(g, 'town', 1, O + P.hall[0], O + P.hall[1])); for (const [x, y] of P.towers) if (g.canPlace(1, 'tower', O + x, O + y, true)) calm(g.addBuilding('tower', 1, O + x, O + y, true)); for (const [k, x, y] of P.town) calm(raise(g, k, 1, O + x, O + y));
    for (const [x, y] of [[5, 47], [9, 45], [5, 52], [8, 57], [13, 59]]) calm(raise(g, 'camp', 0, O + x, O + y)); for (const [x, y] of [[43, 84], [48, 86], [53, 84], [56, 80]]) calm(raise(g, 'camp', 0, O + x, O + y));
    const A = put(g, 'akbar', 0, VALE.x - 1, VALE.y)[0]; A.umbrella = true;
    ranks(g, 'swordsman', 0, O + 14, O + 49, 16, 8); ranks(g, 'spearman', 0, O + 15, O + 54, 14, 7); ranks(g, 'matchlockman', 0, O + 15, O + 57.5, 14, 7); ranks(g, 'mughalhorse', 0, O + 22, O + 49, 12, 3); ranks(g, 'mughalbow', 0, O + 20, O + 53, 8, 4);
    for (const u of soldiers(g, 0)) if (!u.def.hero) tough(u, { easy: 1.55, standard: 1.7, hard: 2.05 }[g.difficulty]);
    const R = put(g, 'surjanhada', 1, O + 63.2, O + 51.6)[0]; R.fled = true; R.umbrella = true; for (const [type, x, y, n] of [['swordsman', 68, 54, 8], ['archer', 74, 53, 8], ['rajput', 70, 47, 8]]) for (const u of ranks(g, type, 1, O + x, O + y, n, 4)) u.fled = true; // the watch on the rock, out of reach
    know(g, ran.open); mapped(g); g.task.all = soldiers(g, 0).length; for (const p of g.players) p.popCap = 200;
  },

  judge(g) {
    const T = g.task, A = hero(g, 'akbar', 'Padshah Akbar'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0).filter((u) => u.type !== 'cannon'), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad) => say(g, t, bad);
    if (T.peace) { if (A) for (const u of mine(g, 1)) if (u.son) { const at = { x: A.x + (u.son > 1 ? 1.3 : -1.3), y: A.y + 0.5 }; if (far(u, at) > 0.7) go(g, [u], at); else u.dir = A.dir; } if (g.time > T.peace + 10) done('peace', 'victory'); return; } // the two stand at his side
    if (!A) return done('hero', 'defeat');
    if (own.length < T.all * 0.35) return done('broken', 'defeat');
    if (g.time > heat(g) && !T.offer) return done('heat', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; words('The hill of Ran is full of rocks and thorns. Send men to the rings and let them clear the way.'); for (const b of BLOCKS) ping(g, b); }
    if (T.said < 2 && g.time > heat(g) - 70 && !T.offer) { T.said = 2; words('It grows hot, and the wells in the valley are low. This siege cannot last much longer.', true); }
    for (const u of own) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 7 && !near(g, 1, u, 8).length) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt);

    // ---- the way up the hill, one block after the other
    const k = T.blocks.findIndex((b) => b < 1); T.open = k < 0 ? BLOCKS.length : k; T.hands = 0;
    if (k >= 0) {
      T.hands = own.filter((u) => far(u, BLOCKS[k]) < 3.4 && !u.def.hero && u.def.cls !== 'cav').length;
      if (T.hands >= HANDS && !near(g, 1, BLOCKS[k], 5).length) { T.blocks[k] += (dt / WORK) * Math.min(1.5, T.hands / 12); if (T.blocks[k] >= 1) { words(['The first piece of the way is open.', 'The second piece is open. The slope is steeper here.', 'Only one more piece, then the guns are on the hill.', 'The way is open to the edge of the gorge!'][k]); if (k + 1 < BLOCKS.length) ping(g, BLOCKS[k + 1]); } }
    }

    // ---- the guns. s: 0 not yet, 1 on the way, 2 in its place
    T.guns.forEach((G, n) => {
      if (!G.s && g.time > SETOUT[n]) { G.s = 1; const c = put(g, 'cannon', 0, VALE.x - 4, VALE.y + 2)[0]; c.fled = true; c.keeps = 1; c.def = like('cannon', 'rolls', () => ({ speed: ROLL, unarmed: true })); G.id = c.id; }
      const c = G.id && g.byId.get(G.id); if (!c || !G.s) return;
      const foe = near(g, 1, c, G.s === 1 ? 10 : 3.2), men = near(g, 0, c, 6).length;
      if (G.s === 1) {
        const row = [...BLOCKS, BATTERY[n]], to = row[G.leg], shut = G.leg < BLOCKS.length && G.leg >= T.open;
        if (foe.length) { if (c.order) { g.cmdStop([c]); g.events.push({ type: 'unhitch', x: c.x, y: c.y, dir: c.dir }); } if (!T.halt) { T.halt = 1; words('A gun halts, and the oxen are led out of the way. Drive the riders off!', true); } return; }
        if (far(c, to) < (G.leg < BLOCKS.length ? 1.8 + (shut ? 2 + n * 1.6 : 0) : 0.9)) { if (shut) { if (c.order) g.cmdStop([c]); return; } if (++G.leg >= row.length) { G.s = 2; g.cmdStop([c]); c.dir = 5; G.load = 3; T.stand = (T.stand || 0) + 1; T.next ||= g.time + 14; words(['The first gun stands at the edge. Now they hear us.', 'The second gun is in its place.', 'All three guns are in their places.'][T.stand - 1]); ping(g, c); return; } c.order = null; }
        const at = row[G.leg]; if (!c.order) g.cmdMove([c], at.x, at.y, false);
      } else if (G.nail) { if (!foe.length && men) G.nail = Math.max(0, G.nail - dt); if (!G.nail) words('The gun is clean again.'); } else if (foe.length && !men) { G.wait = (G.wait || 0) + dt; if (G.wait > 4) { G.nail = 20; G.wait = 0; words('They have put a nail into the small hole where a gun is lit. Send men to clear it!', true); ping(g, c); } } else {
        G.wait = 0; T.heart = Math.max(0, T.heart - dt * (SHAKE[g.difficulty] || SHAKE.standard)); G.load -= dt; if (G.load <= 0) { G.load = 7 + n; const goal = g.active.filter((e) => e.kind === 'building' && e.owner === 1 && (e.type === 'wall' || e.type === 'tower') && e.y > O + 52 && e.x > O + 33 && e.x < O + 70); if (goal.length) g.shoot(c, goal[Math.floor(g.rnd() * goal.length)], UNITS.cannon); }
      }
    });

    // ---- the answer of the fort: it aims where many stand together near the edge
    if (T.next && !T.offer && g.time > T.next) {
      if (!T.mark) { const edge = own.filter((u) => u.y < O + EDGE && u.y > O + 64), n = (u) => edge.filter((q) => far(q, u) < 2.6).length, best = edge.reduce((b, u) => (!b || n(u) > n(b) ? u : b), null); if (best && n(best) > 3) { T.mark = { x: best.x, y: best.y, at: g.time + 4.5 }; if (!T.told) { T.told = 1; words('The guns of the fort are aiming at the ring. Away from there!', true); } } else T.next = g.time + 3; }
      else if (g.time > T.mark.at) {
        const m = T.mark, tower = g.active.find((e) => e.type === 'tower' && e.owner === 1); if (tower) g.shoot({ x: O + 48, y: O + 55, kind: 'building', owner: 1, id: tower.id }, { x: m.x, y: m.y, id: -1 }, { ...UNITS.cannon, atk: 0 });
        for (const u of own) { const d = far(u, m); if (d < 2.8) { u.hp -= u.def.hero ? 40 : d < 1.3 ? 110 : 70; if (u.hp <= 0) { if (u.def.hero || d >= 1.3) u.hp = 1; else g.kill(u); } } }
        T.mark = null; T.next = g.time + 12;
      }
    }

    // ---- they come out of the gorge
    if (T.sally < SALLY.length && !T.offer && g.time > SALLY[T.sally]) {
      const n = T.sally++, D = DOORS[n % 2], list = [...ranks(g, 'rajput', 1, D.x, D.y, many(g, 11 + Math.min(n, 6) * 1.5), 5), ...ranks(g, 'archer', 1, D.x + 3, D.y + 1.5, many(g, 6 + Math.min(n, 6) * 0.6), 4)]; for (const u of list) u.band = n + 1; T.size = list.length;
      words(n ? ['Riders from the gorge again!', 'They come once more. The Hadas do not wait behind their wall.', 'Riders in the gorge!'][n % 3] : 'Riders of the Hadas come out of the gorge. They want our workers!', true); ping(g, D);
    }
    const goals = T.guns.map((G) => G.id && G.s === 2 && g.byId.get(G.id)).filter(Boolean), prize = k >= 0 && !goals.length ? BLOCKS[k] : goals.length ? goals[Math.floor(g.time / 40) % goals.length] : HILL;
    for (const u of foes) if (u.band) { const mates = foes.filter((q) => q.band === u.band).length; if (T.offer || (u.band === T.sally && mates < T.size * 0.35)) { u.fled = u.away = true; u.order = null; } else if (near(g, 0, u, 8).length) hunt(g, [u]); else { if (u.order && u.order.t === 'attack') u.order = null; if (far(u, prize) > 1.8) go(g, [u], prize); } }
    for (const u of mine(g, 1)) if (u.away) { if (far(u, GORGE) < 3.5) leave(g, u); else go(g, [u], GORGE); }

    // ---- his sons
    if (T.heart <= 0 && !T.offer) { T.offer = g.time; T.mark = null; words('The guns of the fort are silent. The great gate opens, and two young men ride out without weapons: Kunwar Duda and Kunwar Bhoj, the sons of Rao Surjan.'); for (const [i, type] of ['duda', 'bhoj'].entries()) for (const u of put(g, type, 1, FORT4.gate.x + i * 1.4, FORT4.gate.y)) { u.son = i + 1; u.fled = true; } ping(g, FORT4.gate); }
    const sons = mine(g, 1).filter((u) => u.son), tent = { x: A.x + 2, y: A.y + 1 };
    if (T.offer && !T.gone) { for (const u of sons) if (far(u, tent) > 3) go(g, [u], tent); if (!T.here && sons.some((u) => far(u, tent) < 4.5)) { T.here = g.time; words('They stand before Padshah Akbar. They are very young, and they have heard about Chittor.'); } }
    if (T.here && !T.gone && g.time > T.here + 45) { T.gone = 1; words('They have waited in vain, and ride back to their father. The gates of the rock stay shut.', true); }
    if (T.gone) { for (const u of sons) if (far(u, GORGE) < 3.5) leave(g, u); else go(g, [u], GORGE); if (g.time > T.here + 80) return done('proud', 'defeat'); }
  },

  acts: (g) => { const T = g.task; return T.here && !T.gone && !T.peace ? [{ key: 'guests', label: 'Receive them as guests' }] : []; },
  act(g, key) { const T = g.task; if (key !== 'guests' || !T.here || T.gone || T.peace) return; T.peace = g.time; for (const u of g.active) if (u.kind === 'unit' && !u.dead) { u.fled = true; u.order = null; } say(g, 'The Padshah gives them robes of honour and sends them home. Their father will come down himself, with his sword at his side.'); },

  rings: (g) => { const T = g.task; if (T.offer) return []; const k = T.blocks.findIndex((b) => b < 1); return [...(k >= 0 ? [{ x: BLOCKS[k].x, y: BLOCKS[k].y, r: 3.4, name: 'Clear the way' }] : []), ...(T.mark ? [{ x: T.mark.x, y: T.mark.y, r: 2.8, bad: true }] : [])]; },

  tasks(g) {
    const T = g.task, A = mine(g, 0, 'akbar')[0], out = [], k = T.blocks.findIndex((b) => b < 1), nails = T.guns.filter((G) => G.nail).length;
    if (T.offer) out.push(T.here ? 'Receive the sons of Rao Surjan' : 'The sons of Rao Surjan are on their way');
    else { if (k >= 0) out.push({ text: T.hands >= HANDS ? `Clearing the way: piece ${k + 1} of ${BLOCKS.length}` : `Piece ${k + 1} of ${BLOCKS.length} of the way needs ${HANDS} men`, bar: T.blocks[k] }); out.push(`Guns at the edge: ${T.stand || 0} of 3`); if (nails) out.push({ text: 'A gun is blocked. Send men to clear it', bad: true }); if (T.stand) out.push({ text: 'The heart of Rao Surjan', bar: T.heart / 100, bad: true }, { text: 'Keep the men back from the edge', bad: !!T.mark }); }
    out.push({ text: `Keep Padshah Akbar safe${health(A)}`, bar: strength(A) }); return out;
  },
  risks: (g) => { const T = g.task; return T.peace ? [] : [alive('Padshah Akbar', mine(g, 0, 'akbar')[0]), T.offer ? T.here && until('Sons wait', T.here + 80 - g.time, true) : until('Great heat', heat(g) - g.time, true), atLeast(soldiers(g, 0).filter((u) => u.type !== 'cannon').length, Math.ceil(T.all * 0.35), true)]; },

  truth: '<b>What happened at Ranthambore:</b> Padshah Akbar lay before the rock from 8 February to 21 March 1569. Covered ways were dug, and guns were brought to the rocks that face the fort. No wall was stormed. Rao Surjan Hada sent his sons Duda and Bhoj, the Padshah received them kindly, and then the Rao came himself and gave up the fort. The singers of Bundi know a long list of conditions which he made: that he would never have to lay down his arms before the emperor, for example. Nobody can prove that list. Rao Surjan was sent home to Bundi with honour. His son Duda later stood on the side of Maharana Pratap, and Bhoj became ruler of Bundi. At Chittor, a year earlier, it had ended in a massacre. The riders from the gorge are our idea.',
  ending(g) {
    const T = g.task;
    if (g.over === 'victory') return ['The gates are open', 'Rao Surjan Hada came down the path with his sword at his side. Nobody who was still in the fort was harmed. Padshah Akbar had taken a fort that was never stormed.'];
    return { hero: ['Padshah Akbar is wounded and carried away', 'The siege ended the same evening. He had been too near the fighting, and his guards had been too far away.'], heat: ['The hot season has come', 'The wells were dry, and the oxen had to go to better grass. Behind the army the rock stood as it had always stood.'], proud: ['Nobody received them', 'Two boys rode home without an answer. Now nobody on the rock believed that the Padshah had ever wanted peace.'] }[T.end] || ['The army is too weak', 'Too many men lay on the hill of Ran. The guns were brought down again.'];
  },
};

// ================================================================ 1. Panipat, 5 November 1556, from the side of the vanguard under Ali Quli Khan Shaibani. The ground: docs/places/panipat1556.md.
// First the guns of Samrat Hemu, which travel ahead with few guards: whoever takes them has no cannon against him.
// Then his elephants come round both ends of the ravine. While they are fresh nobody stands before them; behind the ravine they lose their breath, and from the sides they can be driven off.
// Last the ride round to his back. Nobody can defeat him: a chance arrow does it, as it is told. He is led away, and the battle is over. His death is not shown and is no goal.
const { marks: PM } = field;
export const POST = spot(50, 38), PARK = spot(...PM.Guns), KING = spot(...PM.Hemu), REARROAD = spot(...PM.Rear), LEFTEND = spot(23, 50), RIGHTEND = spot(77, 38); // behind the ravine; his guns; where he stands; the road to the camp of Akbar; the two ends of the ravine
const PATIENT = { easy: 55, standard: 40, hard: 25 }, RIDE = { easy: 60, standard: 60, hard: 30 }; // a wing nobody meets: seconds until it rides on, and until it is at the camp of Akbar. The warning comes after 8: whoever is away has time to come back
const TAKEN = 78, BREATHE = 26, CLOSE = 28, OFFMAP = spot(116, 66); // until then his guns can be taken; seconds a fresh elephant charge lasts; seconds at his back until the arrow; the road to Delhi
const WINGS = [{ who: 'ramya', name: 'Ramya', at: PM.HemuLeft, by: LEFTEND }, { who: 'shadikhan', name: 'Shadi Khan Kakar', at: PM.HemuRight, by: RIGHTEND }];

const wingOf = (g, k) => { const W = WINGS[k]; const at = spot(...W.at), lead = put(g, W.who, 1, at.x, at.y - 3)[0]; lead.lead = 1; for (const u of station([lead, ...ranks(g, 'elephant', 1, at.x, at.y, many(g, 6), 6), ...ranks(g, 'lodihorse', 1, at.x, at.y + 4, many(g, 18), 6)])) { u.wing = k + 1; if (!u.lead) tough(u, u.type === 'elephant' ? 1.7 : 1.4); } }; // a wing forms up

export const panipat_vanguard = {
  names: ['The vanguard', 'Samrat Hemu'], flags: ['mughal', 'none'], weather: 'fair', nobuild: true, notrain: true,
  village: { camp: { king: ['samrathemu'], name: 'the camp of Samrat Hemu' }, hall: 'camp', guard: 0.6, most: 100, foe: 'Samrat Hemu', raises: { camp: ['villager'], barracks: ['swordsman', 'spearman', 'matchlockman'], stable: ['mughalhorse', 'mughalbow'] } },
  land: field.with({ starts: [[50, 28], PM.Hemu], sights: [['well', 88.5, 50.5], ['well', 101.5, 57.5], ['cart', 87.5, 80.5], ['cart', 93.5, 74.5], ['haystack', 84.5, 47.5], ['haystack', 36.5, 25.5]] }),
  story: '<b>Ali Quli Khan Shaibani</b> led the vanguard of the Mughals. Padshah Akbar was fourteen years old. He waited eight miles behind with his guardian Bairam Khan. Against them came Samrat Hemchandra Vikramaditya, who is often called Samrat Hemu. He came from a simple house and had once sold saltpetre. It was said that he had won twenty-two battles between Punjab and Bengal. Agra had emptied before him, a month before he had taken Delhi, and he had never lost. He had five hundred elephants. Ali Quli Khan had horses, bows, and a ravine. Samrat Hemu’s guns were travelling ahead of him, with few guards.',
  hint: 'Gather, build and train soldiers first. Take his guns first. Then wait behind the ravine until his elephants are tired, and ride round to his back.',

  setup(g) {
    begin(g, { said: 0, s: 'guns', took: 0, wings: WINGS.map(() => ({ s: 0, hit: 0 })), close: 0 }); know(g, field.open);
    const [px, py] = PM.Panipat.map(Math.round); clear(g, (e) => far(e, PARK) < 6 || far(e, KING) < 8);
    for (const [k, x, y] of [['market', 2, 3], ['house', -5, -4], ['house', -1, -6], ['house', 4, -5], ['house', -6, 2], ['house', -3, 6], ['house', 6, 0], ['house', 7, 5], ['house', 2, 8], ['house', -8, -1], ['storehouse', 9, -3]]) calm(raise(g, k, 1, O + px + x, O + py + y)); // the town: nobody fights there
    for (const [x, y] of [[-6, 2], [-3, 6], [3, 7], [7, 3]]) calm(raise(g, 'camp', 1, Math.floor(KING.x) + x, Math.floor(KING.y) + y)); mapped(g);
    const A = put(g, 'aliquli', 0, O + 52, O + 29)[0];
    ranks(g, 'mughalhorse', 0, O + 57, O + 30, 15, 5); ranks(g, 'mughalhorse', 0, O + 43, O + 32, 15, 5); ranks(g, 'mughalbow', 0, O + 50, O + 35, 28, 7);
    for (const u of soldiers(g, 0)) if (!u.def.hero) tough(u, { easy: 1.4, standard: 2.25, hard: 2.1 }[g.difficulty]); // on Standard a slow hand has too few riders left for the last ride with less
    [[-3, -3], [2.5, -2.5], [-2.5, 2.5], [3, 3]].forEach(([x, y]) => { const c = put(g, 'cannon', 1, PARK.x + x, PARK.y + y)[0]; c.park = 1; c.fled = true; c.known = 1; }); for (const u of station(ranks(g, 'lodihorse', 1, PARK.x, PARK.y, many(g, 10), 4))) u.parkguard = 1;
    const H = put(g, 'samrathemu', 1, KING.x, KING.y)[0]; H.umbrella = true; H.core = 1; station([H]);
    for (const [t, x, y, n, w] of [['elephant', 0, -5, many(g, 6), 6], ['lodihorse', -5, 0, many(g, 13), 4], ['lodihorse', 6, 0, many(g, 13), 4], ['archer', 0, 4, many(g, 12), 6]]) for (const u of station(ranks(g, t, 1, KING.x + x, KING.y + y, n, w))) { u.core = 1; tough(u, u.type === 'elephant' ? 1.7 : 1.4); }
    g.task.all = soldiers(g, 0).length; for (const p of g.players) p.popCap = 240;
  },

  judge(g) {
    const T = g.task, A = hero(g, 'aliquli', 'Ali Quli Khan'), H = mine(g, 1, 'samrathemu')[0], dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad, at) => say(g, t, bad, at);
    for (const u of mine(g, 1)) if (u.away) { if (far(u, OFFMAP) < 5) leave(g, u); else go(g, [u], OFFMAP); }
    if (T.arrow) { // the end: the guardian and the boy ride in
      if (!T.came && g.time > T.arrow + 4) { T.came = 1; for (const u of [...put(g, 'bairamkhan', 0, REARROAD.x + 5, REARROAD.y + 6), ...put(g, 'akbarboy', 0, REARROAD.x + 3, REARROAD.y + 5), ...ranks(g, 'mughalhorse', 0, REARROAD.x + 3, REARROAD.y + 2, 8, 4)]) { u.fled = true; u.guest = 1; } words('Bairam Khan comes from the north, and beside him rides a boy of fourteen. It is Padshah Akbar. He asks what has happened here.'); ping(g, REARROAD); }
      for (const u of mine(g, 0)) if (u.guest && far(u, spot(47, 33)) > 4) go(g, [u], spot(47, 33));
      if (g.time > T.arrow + 19) done('arrow', 'victory'); return;
    }
    if (!A) return done('hero', 'defeat');
    if (own.length < T.all * 0.3) return done('broken', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; words('His guns stand south of Panipat, and hardly anybody is with them. Ride past the eastern end of the ravine, before the army is up!', false, PARK); ping(g, PARK); }
    for (const u of own) if (u.y < O + 47 && u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02 * dt);

    // ---- the guns. The gunners run, and the oxen are led away
    const park = mine(g, 1, 'cannon').filter((c) => c.park);
    if (T.s === 'guns') {
      for (const c of park) if (near(g, 0, c, 3.4).length >= 4 && !near(g, 1, c, 4).length) { leave(g, c); T.took++; g.events.push({ type: 'unhitch', x: c.x, y: c.y, dir: c.dir }); words(['One gun is ours. The gunners have run away.', 'The second gun!', 'The third. One more!', 'All his guns are ours. Now back behind the ravine, quickly!'][T.took - 1]); }
      if (T.took === 4 || g.time > TAKEN) { T.s = 'battle'; T.t1 = g.time; if (T.took < 4) { words(`Too late. ${4 - T.took === 1 ? 'One gun is' : 4 - T.took + ' guns are'} in his line now.`, true); for (const c of park) { c.park = 0; c.fled = false; c.core = 1; const n = park.indexOf(c); c.post = { x: O + 44 + n * 5, y: O + 53 }; c.def = like('cannon', 'far', (d) => ({ range: 17, los: 18, atk: Math.round(d.atk * 1.4) })); /* they reach over the ravine */ } } }
      for (const u of foes) if (u.parkguard) { if (near(g, 0, u, 9).length) hunt(g, [u]); }
      guard(g, foes.filter((u) => u.parkguard), 9);
    }

    // ---- the two wings with the elephants
    T.wings.forEach((w, k) => {
      const W = WINGS[k], due = T.t1 ? T.t1 + (k ? 112 : 46) : 1e9; if (!w.up && g.time > due - 18) { w.up = 1; wingOf(g, k); return; }
      const men = foes.filter((u) => u.wing === k + 1), lead = men.find((u) => u.lead);
      if (!w.s && w.up && g.time > due) { w.s = 1; w.n = men.length; words(k ? 'Now the other wing too, under Shadi Khan Kakar. They come round the eastern end!' : 'The elephants! Ramya, his sister’s son, brings them round the western end of the ravine. Do not stand before them! Draw back a bowshot, let them run themselves out of breath, and then ride at them.', true); ping(g, W.by); }
      if (w.s !== 1) return;
      if (!w.hit && men.some((u) => u.type === 'elephant' && near(g, 0, u, 5).length)) w.hit = g.time;
      w.breath = w.hit ? Math.max(0, 1 - (g.time - w.hit) / BREATHE) : g.time > due + 60 ? 0 : 1; // whoever waits long without an enemy is tired as well
      if (!w.breath && !w.told) { w.told = 1; words('These elephants are out of breath. Now ride at them from both sides!'); }
      for (const u of men) {
        if (u.type === 'elephant') wear(u, w.breath ? like('elephant', 'fresh', (d) => ({ atk: d.atk * 1.7, armor: 6, speed: 2.5 })) : like('elephant', 'tired', (d) => ({ atk: d.atk * 0.6, armor: 0, speed: 1.2, bonus: {} })));
        if (near(g, 0, u, 9).length) hunt(g, [u]); else { if (u.order && u.order.t === 'attack') u.order = null; const to = w.on ? REARROAD : !u.past && far(u, W.by) > 6 ? W.by : (u.past = 1, POST); if (far(u, to) > 3) go(g, [u], to); }
      }
      if (men.some((u) => u.past && far(u, POST) < 6 && !near(g, 0, u, 14).length)) w.idle = (w.idle || 0) + dt; // nobody meets them: they ride on
      else if (!w.on) w.idle = Math.max(0, (w.idle || 0) - dt);
      if (w.idle > 8 && !w.near) { w.near = 1; words(`Nobody stands before ${W.name}. Send men to the red ring, or he rides on to the camp of the Padshah!`, true); ping(g, POST); }
      if (w.idle > PATIENT[g.difficulty] && !w.on) { w.on = g.time; words(`${W.name} rides for the camp of the Padshah! Catch him on the road behind the army, within ${RIDE[g.difficulty] > 30 ? 'a minute' : 'half a minute'}.`, true); ping(g, REARROAD); }
      if (w.on && men.some((u) => near(g, 0, u, 9).length)) { w.on = 0; w.idle = 0; w.near = 0; words(`${W.name} has turned to fight.`); } // caught: he must fight where he is
      if (w.on && g.time > w.on + RIDE[g.difficulty] && men.some((u) => far(u, REARROAD) < 15)) return done('road', 'defeat');
      if (men.length <= w.n * (lead ? 0.3 : 0.45)) { w.s = 2; T.beaten = (T.beaten || 0) + 1; for (const u of men.concat(mine(g, 1).filter((q) => q.wing === k + 1))) { u.fled = u.away = true; u.order = null; } words(`${W.name} is beaten, and his wing turns back. ${T.beaten < 2 ? 'The other one is still there.' : 'But Samrat Hemu does not turn back.'}`); }
    });

    // ---- the centre: he leads it himself
    if (H && T.beaten !== 2 && H.hp < H.maxHp * 0.7) { H.hp = H.maxHp * 0.7; if (!T.shield) { T.shield = 1; words('His riders close round the elephant Hawai. As long as his wings fight, nobody comes near him.'); } }
    const core = foes.filter((u) => u.core), t2 = T.beaten === 2;
    if (t2 && !T.open) { T.open = g.time; words('He comes himself, on his elephant Hawai, and strikes wherever his line is weak. The golden ring goes with him. Ride round behind his line, and bring at least 8 riders into that ring!', true, H || KING); ping(g, H || KING); }
    if (T.s === 'battle' && !T.up && g.time > T.t1 + 22) { T.up = 1; for (const u of core) if (u.type !== 'cannon') u.post = { x: u.post.x - 8 , y: u.post.y - 20 }; words('His centre stands at the edge of the ravine and cannot cross it.'); }
    for (const u of core) {
      const reach = u === H ? 7 : T.open ? 11 : 7, close = near(g, 0, u, reach).filter((q) => T.open || u.def.projectile || q.y > O + 51).length;
      if (close && (T.s === 'battle' || near(g, 0, u, 6).length)) hunt(g, [u]);
    }
    guard(g, core, T.open ? 15 : 9);
    if (T.open && H) {
      if (T.open + (g.difficulty === 'hard' ? 72 : 62) < g.time && !T.march) { T.march = 1; for (const u of core) u.post = { x: O + 76 + (u.post.x - H.post.x) * 0.6, y: O + 40 + (u.post.y - H.post.y) * 0.6 }; words('He leads the centre round the ravine. If he gets through here, nothing stands between him and the young Padshah!', true); }
      if (T.march && far(H, RIGHTEND) < 8 && !T.on) { T.on = 1; words('He is round the end of the ravine, and rides for the camp of the Padshah! Everybody back to the road behind the army!', true, REARROAD); ping(g, REARROAD); for (const u of core) u.post = { x: REARROAD.x + 10 + (u.post.x - H.post.x) * 0.6, y: REARROAD.y + 9 + (u.post.y - H.post.y) * 0.6 }; }
      if (T.on && far(H, REARROAD) < 17) return done('road', 'defeat');
      T.behind = own.filter((u) => far(u, H) < 9).length;
      T.core0 ||= core.length; const thick = core.length > T.core0 * 0.8; if (T.behind >= 8 && !(thick && T.close > 6)) T.close += dt; else if (T.behind >= 8) { if (!T.press) { T.press = 1; words('His men stand close round him. Ride at them!'); } } else T.close = Math.max(0, T.close - dt * 0.3);
      if (T.close > 6 && !T.nearly) { T.nearly = 1; words('He strikes back again and again. His men are shouting that the day is theirs, and it nearly is.', true); }
    }
    if (T.open && (!H || H.fled || T.close >= CLOSE)) {
      T.arrow = g.time; for (const u of mine(g, 1)) { u.fled = u.away = true; u.order = null; } for (const u of own) { u.order = null; }
      words('An arrow out of the crowd strikes Samrat Hemu in the eye. Nobody knows who shot it. He sinks down in his seat, his men no longer see him, and the whole army turns.');
    }
  },

  rings: (g) => { const T = g.task, raid = T.wings.some((w) => w.on && w.s === 1); return T.s === 'guns' ? [{ x: PARK.x, y: PARK.y, r: 6, name: 'His guns' }] : T.arrow ? [] : [...mine(g, 1, 'cannon').map((c) => ({ x: c.x, y: c.y, r: 2, bad: true })), ...(T.open && !T.wings.some((w) => w.s === 1) ? [] : [{ x: POST.x, y: POST.y, r: 6, name: 'Our line', bad: T.wings.some((w) => w.s === 1 && w.idle > 0) }]), ...(raid || T.on ? [{ x: REARROAD.x, y: REARROAD.y, r: 15, name: 'Road to the camp', bad: true }] : []), ...(T.open ? mine(g, 1, 'samrathemu').map((H) => ({ x: H.x, y: H.y, r: 8 })) : [])]; }, // the place to hold, and the road that nobody of theirs may reach

  tasks(g) {
    const T = g.task, A = mine(g, 0, 'aliquli')[0], out = [];
    if (T.arrow) return ['The battle is over'];
    if (T.s === 'guns') out.push({ text: `Take his guns at the golden ring, south of Panipat: ${T.took} of 4`, bar: T.took / 4 }, { text: `His army is up in ${clock(Math.max(0, TAKEN - g.time))}`, bad: g.time > TAKEN - 25 });
    const left = T.s === 'battle' ? mine(g, 1, 'cannon').length : 0; if (left) out.push({ text: `Guns in his line: ${left}. Stay behind the ravine and away from the red rings`, bad: true });
    T.wings.forEach((w, k) => { if (w.s === 1 && (w.on || w.idle > 0)) out.push(w.on ? { text: `${WINGS[k].name} rides for the camp: stop him`, bar: Math.min(1, (g.time - w.on) / 30), bad: true } : { text: `${WINGS[k].name} must not pass: meet him at the ring`, bar: w.idle > 0 ? w.idle / 25 : undefined, bad: w.idle > 0 }); if (w.s === 1 && !w.on && !(w.idle > 0)) out.push({ text: w.breath > 0.4 ? `${WINGS[k].name}: elephants fresh, keep away` : w.breath ? `${WINGS[k].name}: elephants losing their breath, wait` : `${WINGS[k].name}: elephants tired, ride at them`, bar: w.breath, bad: !!w.breath }); });
    if (T.s === 'battle' && !T.open) out.push(`Wings beaten: ${T.beaten || 0} of 2`); if (T.open) out.push({ text: `Riders in the ring round Samrat Hemu: ${T.behind || 0}, need 8`, bar: Math.min(1, T.close / CLOSE) }); if (T.march) out.push({ text: 'He is on his way to the camp of the Padshah', bad: true });
    out.push({ text: `Keep Ali Quli Khan safe${health(A)}`, bar: strength(A) }); return out;
  },
  risks: (g) => { const T = g.task, raid = T.march || T.wings.some((w) => w.on && w.s === 1); return T.arrow ? [] : [alive('Ali Quli Khan', mine(g, 0, 'aliquli')[0]), raid && { text: 'They ride for the Padshah’s camp!', bad: true }, atLeast(soldiers(g, 0).length, Math.ceil(T.all * 0.3), true)]; },

  truth: '<b>What happened on 5 November 1556:</b> Ali Quli Khan had taken the guns before the battle. The elephants of Samrat Hemu drove back both wings, and a deep ravine saved the centre. The riders came round to his back, and still he led one attack after another. His victory was near when an arrow struck him in the eye. His army saw the empty seat and fled. He was captured, unconscious, and put to death. One writer of the time says that the young Padshah struck the blow himself, another that he refused to strike a dying man; historians mostly doubt the second story. Nobody counted his victories exactly, but even Padshah Akbar’s own chronicler praised his high spirit and his courage. He had risen from a simple house to the throne of Delhi, and many people in India honour him as a hero to this day. A memorial stands for him at Panipat.',
  ending(g) {
    const T = g.task, lost = g.stats[0].lost; // who came later is not in T.all
    if (g.over === 'victory') return ['The field is quiet', `${lost} of the riders were dead. Ali Quli Khan looked for a man who had never lost, and it was an arrow that found him. The road to Delhi was open. Nobody there said that it had been easy.`];
    return { hero: ['Ali Quli Khan is wounded and carried away', 'The vanguard looked for its leader and did not find him. Samrat Hemu had won his twenty-third battle.'], road: ['He is through', 'Samrat Hemu rode north, and only eight miles lay between him and the young Padshah. It was his twenty-third victory.'] }[T.end] || ['The vanguard is broken', 'The elephants had gone over everything that stood before them. It was the twenty-third victory of Samrat Hemu.'];
  },
};

// ================================================================ 3. Ahmedabad, 2 September 1573, from the side of Akbar. The ground: docs/places/ahmedabad1573.md.
// He has ridden about six hundred miles in nine days (some say eleven), and nobody expects him. His riders come in one group after another: whoever waits for all of them loses the surprise.
// Whoever strikes while they still sit in their camps meets men without order for a while. The trumpets are blown once: they open the gate of the city, but they wake every camp.
// Then Muhammad Husain Mirza looks for the man under the umbrella, and Ikhtiyar-ul-Mulk comes with those who watched the city, and the Fuladi Afghans from the east.
const { marks: SM } = sabar;
export const BANK = spot(...SM.Arrival), WADE = spot(...SM.Ford), NORTHCAMP = spot(...SM.CampNorth), MIRZA = spot(...SM.Mirza), IKH = spot(...SM.Ikhtiyar), EASTCAMP = spot(...SM.CampEast), GATE = spot(54, 79); // where he arrives; the ford; the camp before the city; the prince; the men on the far side of the city; the Afghans of the house of Fuladi; before the Delhi Gate
const PAUSE = 42, WAKE = 92, UNREADY = 36, LASTS = 330, ARRIVE = [[13, 11], [27, 10], [44, 10], [66, 9]]; // a lull between two bodies; when their scouts have seen everything; how long men without order need; how long the city holds; when the next riders come, and how many
const CITY = [[17, 94], [17, 85], [22, 85], [22, 79], [28, 79], [28, 75], [34, 75], [34, 71], [43, 71], [43, 73], [49, 73], [49, 75], [52, 75], [52, 85], [54, 85], [54, 91], [57, 91], [57, 101], [55, 101], [55, 107], [50, 107], [50, 113], /* on the wide lands the wall goes all round; before, it ended where the field ended */ [50, 115], [42, 115], [42, 112], [34, 112], [34, 108], [28, 108], [28, 102], [25, 102], [25, 97], [20, 97], [20, 94], [17, 94]];

export const ahmedabad_akbar = {
  names: ['Padshah Akbar', 'The besiegers'], flags: ['mughal', 'gujarat'], weather: 'monsoon', nobuild: true,
  village: { hall: 'camp', guard: 1, gift: 1, folk: [], most: 100, comes: 'The ride to the river begins', near: 'The horses have eaten. One minute more.', here: 'The horses have eaten. It is time to ride to the river.', raises: { camp: ['villager'], barracks: ['swordsman', 'matchlockman'], stable: ['mughalhorse', 'mughalbow'] }, camp: { name: 'the camp of the Mirzas' } },
  land: sabar.with({ starts: [SM.Arrival, SM.Mirza], roads: [...sabar.roads, [[51, 79], [44, 84], [36, 92]]], sights: [['well', 46.5, 82.5], ['well', 58.5, 12.5], ['cart', 48.5, 91.5], ['haystack', 70.5, 88.5]] }),
  story: '<b>Padshah Akbar</b> was thirty years old. The winter before he had won Gujarat, and at Sarnal he had nearly lost his life, with only two hundred men around him. He had hardly come home when the news arrived: the Mirzas, distant cousins of his, had risen again, and his foster brother Aziz Koka was shut up in Ahmedabad. An army needed six weeks to get there. The Padshah took his fastest riders and was there in nine days. Now the men had hardly slept, the horses were thin, and the others were many more than his riders. But nobody knew that he was here.',
  hint: 'Gather, build and train soldiers first. Then do not wait for the last rider. Strike while they sit in their camps, and blow the trumpets when the riders are among them.',

  setup(g) {
    begin(g, { said: 0, s: 'ride', got: 0 }); know(g, sabar.open);
    clear(g, (e) => [NORTHCAMP, MIRZA, IKH, EASTCAMP, GATE, WADE, BANK].some((p) => far(e, p) < 7));
    calm(g.addBuilding('gate_y', 0, O + 52, O + 78, true));
    CITY.forEach(([x, y], i) => { const b = CITY[i + 1]; if (!b) return; const [x0, x1] = [Math.min(x, b[0]), Math.max(x, b[0])], [y0, y1] = [Math.min(y, b[1]), Math.max(y, b[1])]; clear(g, (e) => e.kind === 'node' && e.x - O > x0 - 0.6 && e.x - O < x1 + 1.6 && e.y - O > y0 - 0.6 && e.y - O < y1 + 1.6); for (let n = Math.max(Math.abs(b[0] - x), Math.abs(b[1] - y)), k = 0; k < n; k++) { const X = O + x + Math.sign(b[0] - x) * k, Y = O + y + Math.sign(b[1] - y) * k; if (g.map.inside?.(X, Y) !== false && g.canPlace(0, 'wall', X, Y, true)) calm(g.addBuilding('wall', 0, X, Y, true)); } });
    for (const [k, x, y] of [['market', 43, 89], ['house', 37, 80], ['house', 42, 77], ['house', 46, 87], ['house', 37, 86], ['house', 31, 84], ['house', 30, 91], ['house', 48, 95], ['house', 42, 96], ['house', 36, 98], ['storehouse', 47, 78], ['house', 25, 89], ['house', 50, 101], ['house', 43, 103]]) calm(raise(g, k, 0, O + x, O + y));
    for (const [at, list] of [[NORTHCAMP, [[4, 3], [-2, 5]]], [MIRZA, [[5, 0], [4, 5], [-1, 6], [6, -5]]], [IKH, [[4, 0], [-4, 3], [1, -5]]], [EASTCAMP, [[5, 1], [-1, 6], [5, -4]]]]) for (const [x, y] of list) calm(raise(g, 'camp', 1, Math.floor(at.x) + x, Math.floor(at.y) + y)); mapped(g);
    const A = put(g, 'akbar', 0, BANK.x, BANK.y)[0]; A.umbrella = true; tough(A, 1.35); this.riders(g, 15, 0);
    const own = (us, body) => { for (const u of station(us)) { u.body = body; if (!u.def.hero) tough(u, g.difficulty === 'hard' ? 1.8 : 1.5); } };
    own([...ranks(g, 'lodihorse', 1, NORTHCAMP.x, NORTHCAMP.y, many(g, 9), 3), ...ranks(g, 'archer', 1, NORTHCAMP.x - 5, NORTHCAMP.y + 2, many(g, 9), 3), ...ranks(g, 'swordsman', 1, NORTHCAMP.x - 3, NORTHCAMP.y - 5, many(g, 9), 3)], 1);
    const lord_ = (who, at) => { const u = put(g, who, 1, at.x, at.y)[0]; u.lead = 1; return u; };
    own([lord_('husainmirza', MIRZA), ...ranks(g, 'lodihorse', 1, MIRZA.x, MIRZA.y + 3, many(g, 30), 8), ...ranks(g, 'mughalbow', 1, MIRZA.x + 1, MIRZA.y - 4, many(g, 10), 5)], 2); for (const u of soldiers(g, 1)) if (u.lead && u.body === 2) u.umbrella = true;
    own([lord_('ikhtiyar', IKH), ...ranks(g, 'lodihorse', 1, IKH.x, IKH.y + 3, many(g, 16), 6), ...ranks(g, 'swordsman', 1, IKH.x, IKH.y - 3, many(g, 18), 6), ...ranks(g, 'archer', 1, IKH.x - 4, IKH.y, many(g, 10), 3)], 3);
    own([...ranks(g, 'lodihorse', 1, EASTCAMP.x, EASTCAMP.y + 1, many(g, 18), 6), ...ranks(g, 'mughalbow', 1, EASTCAMP.x, EASTCAMP.y - 4, many(g, 7), 4)], 4);
    g.task.all = soldiers(g, 1).length; for (const p of g.players) p.popCap = 240;
  },
  riders(g, n, late) { const x = BANK.x + (late ? 1 : 0), y = BANK.y - (late ? 9 : -3), bows = Math.round(n * 0.35); const us = [...ranks(g, 'mughalhorse', 0, x, y, n - bows, 5), ...ranks(g, 'mughalbow', 0, x, y - 3, bows, 5)]; for (const u of us) tough(u, { easy: 1.3, standard: 1.65, hard: 1.5 }[g.difficulty]); g.task.got += n; return us; },

  judge(g) {
    const T = g.task, A = hero(g, 'akbar', 'Padshah Akbar'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad) => say(g, t, bad);
    for (const u of mine(g, 1)) if (u.away) { const to = u.body === 3 ? spot(70, 122) : spot(80, 108); if (far(u, to) < 6) leave(g, u); else go(g, [u], to); }
    if (T.won) { if (g.time > T.won + 10) done('field', 'victory'); return; }
    if (!A) return done('hero', 'defeat');
    if (T.wave > 3 && own.length < 9) return done('broken', 'defeat');
    if (!T.said && g.time > 3) { T.said = 1; words('The river is the Sabarmati, and behind it lies Ahmedabad. The others are still far back on the road.'); ping(g, WADE); }
    if (T.said === 1 && g.time > 18) { T.said = 2; words('The Padshah’s horse lies down under him. Raja Bhagwant Das calls out: “That means victory!”'); }

    // ---- the riders come in, one group after another
    T.wave ||= 0; const next = ARRIVE[T.wave]; if (next && g.time > next[0]) { T.wave++; for (const u of this.riders(g, next[1], 1)) g.cmdMove([u], BANK.x + g.rnd() * 6 - 3, BANK.y + g.rnd() * 5 - 2, false); words(T.woke ? (T.wave === 4 ? 'The last riders are here. They ride straight on to the battle.' : 'More riders come in and hear the noise across the river.') : ['The next riders come in, grey with dust.', 'More riders. They have slept in the saddle.', 'Another group. How long will this stay a secret?', 'These were the last. All are here.'][T.wave - 1]); }

    // ---- who knows it
    if (!T.woke) {
      const met = foes.find((u) => near(g, 0, u, 11).length > 2), late = g.time > WAKE;
      if (met || late || T.blown) {
        T.woke = g.time; T.sharp = !met; // sharp: they had time to form up
        words(met ? 'They stare at the riders. Everybody here believed that the Padshah was in Fatehpur Sikri, six weeks away! They run for their horses.' : T.blown ? 'Trumpets on the empty bank! Every camp around the city is awake now, and they form up before the riders are there.' : 'Riders on the other bank! They have seen us, and they form up. The surprise is gone.', !met); ping(g, met || MIRZA);
      }
    }
    const raw = T.woke && !T.sharp ? Math.max(0, 1 - (g.time - T.woke) / UNREADY) : 0, keen = T.woke && T.sharp;
    for (const u of foes) if (u.body < 3 && !u.lead) wear(u, raw > 0 || !T.woke ? like(u.type, 'unready', (d) => ({ atk: Math.round(d.atk * 0.5), armor: 0, speed: d.speed * 0.8 })) : keen ? like(u.type, 'formed', (d) => ({ atk: Math.round(d.atk * 1.35), armor: (d.armor || 0) + 1 })) : UNITS[u.type]);
    if (T.three || T.four) for (const u of foes) if (u.body > 2 && !u.lead) wear(u, T.koka ? UNITS[u.type] : like(u.type, 'free', (d) => ({ atk: Math.round(d.atk * 1.7), armor: (d.armor || 0) + 2 }))); // nobody in the city holds them back
    if (T.woke && !T.sharp && !raw && !T.order) { T.order = 1; words('Now they have found their places. From here on it is a battle.'); }

    // ---- the trumpets: the city hears them
    if (T.blown && !T.koka && g.time > T.blown + 7) {
      T.koka = 1; const at = spot(56, 79), K = put(g, 'azizkoka', 0, at.x, at.y)[0];
      const us = [...ranks(g, 'mughalhorse', 0, at.x + 1, at.y + 3, 7, 4), ...ranks(g, 'spearman', 0, at.x + 1, at.y - 3, 8, 4), ...ranks(g, 'mughalbow', 0, at.x - 1, at.y + 6, 5, 5)]; for (const u of us) tough(u, 1.5); g.cmdMove([K, ...us], NORTHCAMP.x, NORTHCAMP.y, true);
      words('The Delhi Gate opens! Mirza Aziz Koka comes out with the men of the city. They thought that nobody would come.'); ping(g, GATE);
    }

    // ---- the three bodies
    if (T.woke) {
      const t = g.time - T.woke, on = (b) => foes.filter((u) => u.body === b);
      const north = on(1), prince = on(2), last = on(3), east = on(4); hunt(g, north, null, 40);
      if (t > (T.sharp ? 4 : 20) && !T.two) { T.two = 1; words('Muhammad Husain Mirza has seen the umbrella. He rides straight at the Padshah!', true); ping(g, MIRZA); }
      if (T.two) { hunt(g, prince.filter((u) => u.id % 3 === 0 || u.lead), A, 60); hunt(g, prince.filter((u) => !(u.id % 3 === 0 || u.lead)), null, 60); } else guard(g, prince, 9);
      // Whoever has surprised them and called the city meets one body after the other; otherwise all come at once. The order is ours.
      const calmly = T.koka && !T.sharp, early = north.length + prince.length; T.early = Math.max(T.early || 0, early);
      const lull = (key, text) => { if (!T[key]) { T[key] = T.pause = g.time; words(text); } return g.time > T[key] + PAUSE; }; // true when it is over
      if (calmly && T.pause && g.time < T.pause + PAUSE) for (const u of own) if (!u.def.hero && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.016 * dt);
      if (!T.four && t > (calmly ? 60 : 40) && (!calmly || ((early < Math.max(5, T.early * 0.15) || t > 200) && lull('rest1', 'The road to the Delhi Gate is free. The first camps are empty. Gather the riders round the Padshah before the others find their horses.')))) { T.four = 1; words('Afghan riders of the house of Fuladi come from the east. They have found their horses now.', true); ping(g, EASTCAMP); T.dust = { at: EASTCAMP, t: g.time }; }
      if (T.four) { for (const u of east) if (near(g, 0, u, 14).length) hunt(g, [u]); else { if (u.order && u.order.t === 'attack') u.order = null; go(g, [u], A); } } else guard(g, east, 9);
      if (!T.three && (calmly ? T.four && (early + east.length <= Math.max(6, T.all * 0.1) || t > 420) && lull('rest2', 'It grows quiet. Many get down from their horses and lie in the grass. Bind the wounds and stay together: nobody has seen Ikhtiyar-ul-Mulk yet.') : t > 46)) { T.three = 1; T.held = 1; words(T.koka ? 'Dust in the south! Ikhtiyar-ul-Mulk comes round the city with fresh men. Into the saddle!' : 'Ikhtiyar-ul-Mulk sees that the gate stays shut. He comes with every man he has!', true); ping(g, IKH); T.dust = { at: IKH, t: g.time }; }
      if (T.three) { for (const u of last) if (near(g, 0, u, 14).length) hunt(g, [u]); else { if (u.order && u.order.t === 'attack') u.order = null; go(g, [u], A); } } else guard(g, last, 9);
      if (calmly && T.three && (T.back || 0) < 2 && last.length + on(5).length < (T.back ? 5 : many(g, 45) * 0.12) && lull('rest' + (3 + (T.back || 0)), T.back ? 'They ride off again. Not everybody has gone home yet: keep together.' : 'The men of Ikhtiyar-ul-Mulk ride away. But there is new dust in the east. Gather the riders once more.')) {
        T.back = (T.back || 0) + 1; T.lastBack = g.time; const at = T.back === 1 ? EASTCAMP : MIRZA, n = (k) => Math.max(1, Math.round(many(g, k) * (g.difficulty === 'hard' ? 0.6 : 1))); for (const u of [...ranks(g, 'lodihorse', 1, at.x, at.y - 2, n(T.back === 1 ? 16 : 20), 6), ...ranks(g, 'mughalbow', 1, at.x, at.y - 7, n(6), 5)]) { u.body = 5; tough(u, 1.5); }
        words(T.back === 1 ? 'Riders of the Mirza who had fled have found one another again. They come back from the east!' : 'The last of them come once more, from the north-east. They want to get their lord back.', true); ping(g, at); T.dust = { at, t: g.time };
      }
      if (T.back) for (const u of on(5)) if (near(g, 0, u, 14).length) hunt(g, [u]); else { if (u.order && u.order.t === 'attack') u.order = null; go(g, [u], A); }
      const M = prince.find((u) => u.lead); if (!T.caught && T.two && !M) { T.caught = 1; words('Muhammad Husain Mirza is wounded, and his horse can go no farther. They bring him before the Padshah.'); for (const u of prince) if (u.hp < u.maxHp * 0.5) { u.fled = u.away = true; u.order = null; } }
      for (const u of mine(g, 1)) if (u.lead && u.fled && !u.away) leave(g, u);
      const I = last.find((u) => u.lead); if (T.three && !T.fell && !I) { T.fell = 1; words('Ikhtiyar-ul-Mulk is struck from his horse. His men look round for him.'); }
      if (T.three && ((T.back > 1 && g.time > T.lastBack + 3) || !calmly) && on(5).length < 6 && (foes.length < T.all * 0.1 || (T.caught && T.fell && foes.length < T.all * 0.3))) { T.won = g.time; for (const u of mine(g, 1)) { u.fled = u.away = true; u.order = null; } words('They turn and ride away to the east. Ahmedabad is free.'); }
    } else guard(g, foes, 9);

    T.city = Math.max(0, 1 - g.time / LASTS); if (g.time > LASTS * 0.6 && !T.koka && !T.weak) { T.weak = 1; words('There is little bread left in the city. Mirza Aziz Koka cannot hold it much longer.', true); }
    if (T.city <= 0 && !T.koka) return done('city', 'defeat');
  },

  acts: (g) => { const T = g.task; return !T.blown && !T.won && g.time > 5 ? [{ key: 'trumpets', label: 'Blow the trumpets' }] : []; },
  act(g, key) { const T = g.task; if (key === 'trumpets' && !T.blown && !T.won) { T.blown = g.time; say(g, T.woke ? 'Trumpets and drums! Now everybody hears who is here, in the camps and in the city.' : 'Trumpets and drums!'); } },
  rings: (g) => { const q = g.task.dust; return g.task.village && g.task.village.t0 === null ? [] : !g.task.woke ? [{ x: NORTHCAMP.x, y: NORTHCAMP.y, r: 7, name: 'Strike this camp first' }] : q && g.time < q.t + 30 ? [{ x: q.at.x, y: q.at.y, r: 5, bad: true, name: 'They come from here' }] : []; }, // north is not at the top of this land: where the next body comes from is marked, too

  tasks(g) {
    const T = g.task, A = mine(g, 0, 'akbar')[0], out = [], left = soldiers(g, 1).length;
    if (T.won) return ['Ahmedabad is free'];
    if (!T.woke) out.push({ text: `Riders here: ${T.got} of ${15 + ARRIVE.reduce((a, r) => a + r[1], 0)}`, bar: T.got / 55 }, { text: 'Nobody knows that the Padshah is here', bar: Math.max(0, 1 - g.time / WAKE), bad: g.time > WAKE * 0.6 });
    else out.push({ text: 'Beat the besiegers', bar: Math.min(1, left / T.all), bad: true });
    if (T.pause && g.time < T.pause + PAUSE) out.push({ text: 'Gather round the Padshah and rest', bar: Math.min(1, (g.time - T.pause) / PAUSE) });
    if (!T.koka) out.push({ text: T.woke ? 'The city does not know yet that help is here' : 'The city still holds', bar: T.city });
    out.push({ text: `Keep Padshah Akbar safe${health(A)}`, bar: strength(A) }); return out;
  },
  risks: (g) => { const T = g.task; return T.won ? [] : [alive('Padshah Akbar', mine(g, 0, 'akbar')[0]), !T.koka && { text: `City ${Math.ceil((T.city ?? 1) * 100)}%`, bad: T.city < 0.35 }, T.wave > 3 && atLeast(soldiers(g, 0).length, 9, true)]; },

  truth: '<b>What happened on 2 September 1573:</b> Padshah Akbar rode about six hundred miles to Ahmedabad. Some books say nine days, others eleven; an army needed about six weeks. He was outnumbered, and he won. Muhammad Husain Mirza and Ikhtiyar-ul-Mulk lost their lives. On the Padshah’s side Saif Khan Koka fell. It is told that a man had read in the bones of a sheep that the battle would be won, but would cost one noble his life, and that Saif Khan had asked to be that man. The horse that lay down is told in a later history of Gujarat. After the battle the Padshah had a tower made of the heads of the dead, as his ancestors had done. That belongs to the story too. Eleven days later he rode home. Gujarat, with its ports and its cloth, stayed in his empire.',
  ending(g) {
    const T = g.task, left = soldiers(g, 0).length;
    if (g.over === 'victory') return ['Ahmedabad is free', `The gates stood open. ${left} riders were still in the saddle, and most of them were asleep there. Nine days before, nobody there would have believed it.`];
    return { hero: ['Padshah Akbar is wounded and carried away', 'He had been faster than every message, and now a message rode the other way.'], city: ['The city opens its gates', 'Mirza Aziz Koka had no more bread, and nobody told him that help stood across the river.'] }[T.end] || ['Too few', 'The riders had come so far and so fast, and there were not enough of them. The Mirzas kept the field.'];
  },
};
