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
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, go, cheer, near } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.8 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const made = new Map(), like = (type, key, change) => { const k = type + ':' + key; if (!made.has(k)) made.set(k, { ...UNITS[type], ...change(UNITS[type]) }); return made.get(k); }; // the same man, stronger or weaker for a while
const wear = (u, d) => { if (u.def !== d) u.def = d; };

// ================================================================ 4. Haldighati, 18 June 1576, from the side of Man Singh of Amber. The ground: docs/places/haldighati.md.
// It begins with the crossing: the camp lies beyond the Banas, two fords lead over, wading is slow, and a small troop of Mewar comes to disturb it.
// The charge of Mewar has a breath. While it is fresh nobody stands before it, least of all on the broken ground below the pass; on the open plain of Rakt Talai it is spent sooner.
// So the front goes back, the reserve waits, and the drums of the rear guard are beaten once: too early, and nobody believes them.
// Maharana Pratap cannot be killed or caught here. When he is wounded the Jhala chief takes the umbrella, and he gets away. The chief makes his stand before the pass; when he falls the day is over, and it is a victory.
const { marks: AT } = khamnor, MOUTH = spot(...AT.Mouth), HOME = spot(...AT.Balicha), MOLELA = spot(...AT.Molela);
export const PLAIN = spot(35, 16), FRONT = spot(35.5, 33), REAR = spot(29, 5), ROUGH = 25, over = (u) => { const x = u.x - O, y = u.y - O; return y > 12 ? x > 28 : y > -2 ? x > 27.5 : x > 47 || y > 4 - (x - 27) * 0.75; }; // whether somebody is across the river; ROUGH: below this line the ground is broken
export const STAND = spot(36.5, 40);
const CROSS = 170, READY = 20, SCOUTS = 22, AGAIN = 76, HOLDOUT = 100, BREATH = 122, TIRED = 30, LATE = 270; // the crossing may last so long; from the end of the skirmish to the charge; when their scouts come, and when they come again; how long the last stand waits; how long the breath lasts in seconds; below this the drums are believed; when the rear guard comes by itself
const FURY = { easy: 0.7, standard: 1, hard: 1.8 };
const tough = (u, k) => { u.maxHp = Math.round(u.maxHp * k); u.hp = u.maxHp; };
const step = (T) => Math.ceil(Math.max(0, T.breath) / 20); // 5 fresh, 0 spent

export const haldighati_amber = {
  names: ['Amber and the emperor', 'Mewar'], flags: ['mughal', 'mewar'], weather: 'hot', nobuild: true, notrain: true,
  land: khamnor.with({ woods: 'hills', starts: [AT.Molela, AT.Mouth], soil: [1.12, 1.12, 0.52] }),
  story: 'You are <b>Man Singh of Amber</b>, twenty-five years old, a Rajput and a general of the emperor Akbar. Three years ago you sat with Maharana Pratap and asked him to come to court. He refused. Today he stands in the pass of Haldighati with the best riders of Mewar, and you must meet him. There are Rajputs in both armies. Your men still have to wade through the Banas. Then he will come, and his first charge will be terrible. Do not break against it. Give ground, keep your reserve, and wait for the drums.',
  hint: 'Draw the charge onto the open plain. When it is tired, beat the drums.',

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
    for (const u of soldiers(g, 0)) if (!u.def.hero) tough(u, 1.6); // riders in mail on both sides: such a fight lasts
    g.task.all = soldiers(g, 1).filter((u) => u.body < 4).length;
  },

  judge(g) {
    const T = g.task, M = hero(g, 'mansingh', 'Man Singh'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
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
      if ((T.all_over && T.raid && T.vans === 2 && g.time > T.quiet + READY) || g.time > CROSS) { T.go = g.time; T.s = 'charge'; for (const u of own) if (u.type !== 'mansingh') wear(u, UNITS[u.type]); say(g, 'They come! Hakim Khan Sur on one side, Ramshah of Gwalior on the other, all at a gallop.', true); }
    }
    if (T.go && !T.two && g.time > T.go + 46) { T.two = g.time; say(g, 'The royal umbrella! Now Maharana Pratap himself rides out of the pass.', true); ping(g, MOUTH); }
    if (T.go && !T.turn) {
      const at = riders.filter((u) => own.some((o) => far(o, u) < 4)), rough = at.filter((u) => u.y - O > ROUGH).length > at.length * 0.5; // on ground they know they do not tire so fast
      T.breath = Math.max(0, T.breath - (dt * 100) / BREATH * (rough ? 0.7 : 1.5));
      if (T.breath < TIRED && !T.ripe) { T.ripe = g.time; say(g, T.beat ? 'Their horses are tired now, but the drums will not be believed a second time.' : 'Their horses are wet and slow. Now is the time for the drums!'); }
    }
    const f = FURY[g.difficulty] || 1, k = T.turn ? -1 : step(T);
    for (const u of riders) if (u.type !== 'elephant') wear(u, like(u.type, `${g.difficulty}/${k}`, (d) => ({ atk: Math.round(d.atk * (k < 0 ? (T.stand ? 1.3 : 0.78) : 1 + 0.1 * k * f)), armor: (d.armor || 0) + (k > 2 ? 1 : 0), speed: d.speed * (k > 2 ? 1.12 : k > 0 ? 1 : 0.9), ...(u.type === 'pratap' ? { flees: 0.3 } : {}) })));
    for (const u of mine(g, 0, 'mansingh')) wear(u, like('mansingh', 'amber', () => ({ flees: 0.02, desc: 'You: Rajput prince and Akbar’s general, 25 years old. If you fall, the army breaks.' })));

    // whoever is badly hurt while the charge is fresh runs for the river, as the wings did. Only drums that are believed bring him back
    if (T.go && !T.turn && !T.won) for (const u of own) if (!u.def.hero && u.hp < u.maxHp * 0.35 && !(T.beat && T.breath < TIRED)) { u.fled = u.ran = true; u.order = null; if (!T.runs) { T.runs = 1; say(g, 'Your wounded are running for the river. The drums could call them back, but only when the charge is tired.', true); } }
    for (const u of mine(g, 0)) if (u.ran) { if (far(u, MOLELA) > 6) go(g, [u], MOLELA); else if (T.beat && !T.turn) leave(g, u); }

    for (const u of mine(g, 0, 'matchlockman')) wear(u, like('matchlockman', 'volley', (d) => ({ bonus: { ...d.bonus, elephant: 2.6 } }))); // a volley turned the elephants

    // the rear guard: with the drums, or by itself when it is late
    const come = (n) => { T.rear = g.time; for (const u of [...ranks(g, 'mughalhorse', 0, REAR.x, REAR.y, n, 5), ...ranks(g, 'mughalbow', 0, REAR.x + 1, REAR.y - 4, 5, 5)]) tough(u, 1.6); ping(g, REAR); };
    if (T.beat && !T.rear) come(10);
    if (!T.rear && T.go && g.time > T.go + LATE) { T.beat = T.turn = g.time; come(10); say(g, 'Mihtar Khan has waited long enough. The rear guard rides forward, but without drums.'); }

    // until the drums have done their work, their wounded gather at the pass and come again
    for (const u of mine(g, 1)) {
      if (!u.back) { if (T.go && !T.turn && !T.won && u.body < 4 && !u.fled && !u.def.hero && u.type !== 'elephant' && u.hp < u.maxHp * 0.4) { u.back = u.fled = true; u.order = null; if (!T.again) { T.again = 1; say(g, 'Their wounded ride back to the pass, bind their wounds and come again. Only the drums can end this.'); } } else continue; }
      if (T.stand && !T.won) { if (far(u, u.post) > 3) go(g, [u], u.post); else { u.back = u.fled = false; u.hp = Math.max(u.hp, u.maxHp * (u === J ? 1 : 0.9)); u.order = null; } } // they form a last line before the pass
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
      T.won = g.time; say(g, 'The men of Mewar turn back to the hills. Man Singh lifts his hand: nobody rides after them.');
    }
    if (T.won && g.time > T.won + 9) return done('field', 'victory');
    if (T.won) return;
    if (!M) return done('hero', 'defeat');
    if (T.go && own.length < 9) return done('broken', 'defeat');
  },

  acts: (g) => { const T = g.task; return T.s === 'charge' && !T.beat && g.time > T.go + 12 && !T.won ? [{ key: 'drums', label: 'Beat the drums' }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'drums' || T.beat || !T.go || T.won) return;
    T.beat = g.time;
    if (T.breath < TIRED) {
      T.turn = g.time; cheer(g, 0.3); for (const u of mine(g, 0)) if (u.ran) { u.ran = u.fled = false; u.hp = Math.max(u.hp, u.maxHp * 0.7); u.order = null; g.cmdMove([u], PLAIN.x + g.rnd() * 6 - 3, PLAIN.y - 3 - g.rnd() * 4, true); } say(g, 'Drums from the rear! “The emperor himself is coming!” It is not true, but your men turn round, and theirs look behind them.');
    } else say(g, 'The drums roll, but the charge is still fresh. They laugh at the noise and ride on.', true);
  },

  rings: (g) => (g.task.go ? [] : [{ x: PLAIN.x, y: PLAIN.y + 1, r: 5 }]),

  tasks(g) {
    const T = g.task, M = mine(g, 0, 'mansingh')[0], out = [], left = soldiers(g, 1).filter((u) => u.body < 4).length;
    if (T.won) out.push('Mewar is leaving the field');
    else if (!T.go) out.push({ text: `Across the Banas: ${T.here || 0} of ${T.men || 0}`, bar: (T.here || 0) / (T.men || 1) }, T.all_over ? 'Stand together on the plain' : `At the latest they charge in ${clock(Math.max(0, CROSS - g.time))}`);
    else if (T.stand) out.push({ text: 'Break the stand of the Jhala chief', bar: Math.min(1, left / T.all), bad: true });
    else if (!T.turn && !T.ripe) out.push({ text: 'The strength of their charge', bar: T.breath / 100, bad: true }, T.beat ? 'The drums are used up' : 'Give ground, and wait with the drums');
    else out.push(T.beat ? { text: 'Break the riders of Mewar', bar: Math.min(1, left / T.all), bad: true } : 'They are tired: beat the drums!');
    if (T.gone && !T.won) out.push('Maharana Pratap is getting away. Let him go');
    { const n = mine(g, 0).filter((u) => u.ran).length; if (n && !T.beat) out.push({ text: `${n} men have run`, bad: true }); }
    out.push({ text: `Man Singh must live${health(M)}`, bar: M ? M.hp / M.maxHp : 0 }); return out;
  },

  truth: '<b>What happened on 18 June 1576:</b> the first charge of Mewar broke the front and both wings, and many men of the emperor ran. Madho Singh’s reserve held. Then the rear guard came up under Mihtar Khan with drums, and the rumour ran that Akbar himself was near. Maharana Pratap was wounded, and got away; Mewar tells that a Jhala chief took his umbrella and died in his place. Man Singh had won the field, but he did not let his men pursue. Akbar was angry, and for a time Man Singh was not welcome at court. Some say that he spared the Maharana out of respect; nobody knows. Badayuni, who fought on your side, counts about 500 dead, and gives the day as 21 June. He also writes that in the crowd nobody could tell the Rajputs of one army from those of the other.',
  ending(g) {
    const lost = g.stats[0].lost;
    if (g.over === 'victory') return ['The field is yours', `${lost} of your men are dead. The Maharana is in the hills, alive. Someone asks why you did not follow him. You look at the pass and give no answer.`];
    return [g.task.end === 'hero' ? 'Man Singh is struck down' : 'Your army runs', 'The riders of Mewar go through your lines as far as the Banas. The emperor will have to send someone else.'];
  },
};

// ================================================================ 5. Gogunda, summer 1576, from the side of Man Singh. The ground: docs/places/gogunda.md, the same town as in the campaign of Maharana Pratap.
// The winner of Haldighati holds the town and is hungry. The store empties every second, and only the carts on the three roads fill it. Men who go out to meet a cart are missing at the barricades.
// Whoever follows the raiders into the hills loses his men there. Nothing can be won here: he who brings the army out alive when the order to leave comes has done well.
const TOWN = { x0: 42, y0: 42, x1: 68, y1: 68 }, HEART = spot(55, 55), INNER = 14.5; // the stockade; inside this square around the middle a man counts as a guard of the town
const PATHS = [['northern', 'n', [56, 50]], ['eastern', 'e', [60, 56]], ['western', 'w', [50, 56]]].map(([name, side, inn]) => ({ name, side, row: [...basin.road(name).filter(([x, y]) => x > 5 && x < 98 && y > 5), inn] }));
export const EXIT = spot(...basin.marks.North), MEET = [spot(51, 33), spot(80, 50), spot(33, 63)]; // the way out; where the raiders fall on a cart, on the northern, eastern and western road
const LURK = [spot(60, 25), spot(84, 60), spot(26, 58)], WATCH = spot(66, 30); // the woods from which they come; the ridge from which the Maharana looks at his town
export const NEED = 14, STAY = 232, FULL = 14, HUNGER = 0.36; // guards that must stay in the town; when the order comes; what a cart brings; what the army eats in a second
const CARTS = [[14, 2], [50, 0], [84, 1], [116, 2], [146, 0], [172, 1]]; // when a cart comes and on which road
const HOMES = [['house', 44, 44], ['house', 49, 44], ['house', 44, 49], ['storehouse', 49, 49], ['house', 60, 44], ['house', 65, 44], ['house', 65, 49], ['market', 60, 49], ['house', 65, 59], ['house', 59, 65], ['house', 64, 65]];
const home = (u) => Math.max(Math.abs(u.x - HEART.x), Math.abs(u.y - HEART.y)) < INNER;

export const gogunda_amber = {
  names: ['Amber and the emperor', 'Mewar'], flags: ['mughal', 'mewar'], weather: 'monsoon', nobuild: true, notrain: true,
  land: basin.with({ woods: 'hills', starts: [[55, 55], basin.marks.Glade], roads: [...basin.roads, [[56, 42], [56, 56], [68, 56]], [[42, 56], [56, 56], [56, 63], [50, 64]]], sights: [['well', 57.5, 52.5], ['cart', 52.5, 46.4], ['log1', 47.5, 53.5], ['haystack', 47.4, 66.4]], keep: () => true, trees: { slope: 0.5, plain: 0.045 } }),
  story: 'You are <b>Man Singh of Amber</b>. You have won the field at Haldighati, and you sit in the town of Maharana Pratap. It does not feel like winning. Your men have put barricades across the streets, because they fear that he will come by night. The people have gone to the hills and have taken their grain with them. What is left will not last long. Meet the carts on the roads, but do not leave the town empty, and do not follow his men into the hills. They want you to follow.',
  hint: 'Meet the carts outside the town, keep fourteen men inside, and stay out of the hills.',

  setup(g) {
    begin(g, { food: 42, n: 0, night: 0, got: 0, lost: 0, gone: 0, trap: 0, said: 0 }); know(g, basin.open);
    fort(g, { x0: O + TOWN.x0, y0: O + TOWN.y0, x1: O + TOWN.x1, y1: O + TOWN.y1, owner: 0, gates: PATHS.map((r) => [r.side, 12]) });
    calm(raise(g, 'town', 0, O + 59, O + 59)); for (const [k, x, y] of HOMES) calm(raise(g, k, 0, O + x, O + y)); mapped(g);
    const M = put(g, 'mansingh', 0, O + 53, O + 57)[0]; M.umbrella = true;
    ranks(g, 'matchlockman', 0, O + 49, O + 60, 14, 7); ranks(g, 'rajput', 0, O + 49, O + 64, 18, 6); // in the square
    ranks(g, 'mughalhorse', 0, O + 56, O + 48, 14, 3); ranks(g, 'mughalbow', 0, O + 63, O + 56, 8, 4); ranks(g, 'swordsman', 0, O + 47, O + 56, 12, 6);
    g.task.all = soldiers(g, 0).length;
  },

  judge(g) {
    const T = g.task, M = hero(g, 'mansingh', 'Man Singh'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad) => say(g, t, bad);
    T.inside = own.filter(home).length;
    if (!T.said && g.time > 3) { T.said = 1; words('The store is not even half full. Every sack must come over the hills, and he knows every path there.'); }

    // ---- hunger
    if (!T.leave) {
      const before = T.food; T.food = Math.max(0, T.food - dt * HUNGER * (0.35 + 0.65 * own.length / T.all));
      if (before > 20 && T.food <= 20) words('A fifth of the store is left. The men eat once a day.', true);
      if (T.food <= 0) {
        if (!T.empty) { T.empty = g.time; words('The store is empty. The first men climb over the barricades and go home.', true); }
        const run = own.filter((u) => !u.def.hero); if (run.length && g.time > (T.run || 0)) { T.run = g.time + 2; const u = run[Math.floor(g.rnd() * run.length)]; u.fled = u.off = true; u.order = null; T.gone++; }
      } else { T.empty = 0; for (const u of own) if (home(u) && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.025 * dt); } // rest inside the barricades
    }
    for (const u of mine(g, 0)) if (u.off) { if (far(u, EXIT) < 5) leave(g, u); else go(g, [u], EXIT); }

    // ---- the carts. Driver and oxen are never harmed: whoever loses them loses the grain
    const next = CARTS[T.n];
    if (!T.leave && next && !T.warned && g.time > next[0] - 9) { T.warned = 1; words(`Carts are coming on the ${PATHS[next[1]].name} road. Send men to meet them!`); ping(g, MEET[next[1]]); }
    if (!T.leave && next && g.time > next[0]) {
      const k = T.n++, way = next[1], from = spot(...PATHS[way].row[0]), [cart] = put(g, 'supplycart', 0, from.x, from.y), [driver] = put(g, 'carter', 0, from.x + 1, from.y + 1); T.warned = 0;
      Object.assign(cart, { fled: true, load: 1, road: way, leg: 1, driver: driver.id, no: k, def: like('supplycart', 'grain', (d) => ({ name: 'Grain Cart', speed: d.speed * 1.5, desc: 'Grain for the town. Keep your men beside it: whoever stands alone with it has it.' })) }); driver.fled = true; driver.cart = cart.id; driver.def = like('carter', 'grain', (d) => ({ speed: Math.max(d.speed, 1.6) }));
    }
    const carts = mine(g, 0, 'supplycart').filter((c) => c.load);
    for (const c of carts) {
      const row = PATHS[c.road].row, D = g.byId.get(c.driver), foe = near(g, 1, c, 4.5), men = near(g, 0, c, 6.5);
      if (!c.hit && far(c, MEET[c.road]) < 5) { // they were waiting for it
        c.hit = 1; if (g.time > (T.last || 0) + 20) T.last = T.alarm = g.time + 6; const n = many(g, 14 + c.no * 2), at = LURK[c.road], side = Math.round(n * 0.45);
        for (const u of [...put(g, 'mewarhorse', 1, at.x, at.y, n - side, 3), ...put(g, 'bhil', 1, at.x + 2, at.y + 2, side + 2, 4)]) { u.prey = c.id; u.from = c.road; }
        words(near(g, 0, c, 11).length > 5 ? 'Riders from the woods! Stay with the cart.' : 'Riders from the woods, and nobody is with the cart!', true); ping(g, c);
      }
      if (foe.length && !men.length && foe.some((u) => far(u, c) < 3)) { // it is theirs now
        c.load = 0; c.left = g.time + 25; g.cmdStop([c]); T.lost++; g.events.push({ type: 'unhitch', x: c.x, y: c.y, dir: c.dir }); if (D) { D.run = g.time + 9; g.cmdMove([D], HEART.x, HEART.y, false); }
        words('The cart is lost. They take the sacks on their horses and let the driver and his oxen go.', true); continue;
      }
      if (far(c, spot(...row[c.leg])) < 1.6 && ++c.leg >= row.length) { T.got++; T.food = Math.min(100, T.food + FULL); leave(g, c); if (D) leave(g, D); words(T.got === 1 ? 'The first cart is inside. Tonight there is bread.' : 'A cart is inside. The store is a little fuller.'); continue; }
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
      T.alarm = 0; T.night++; if (T.inside >= NEED) words('A noise at the barricades! The guards are awake, and it is quiet again. They only wanted to see whether anybody was there.');
      else { T.food = Math.max(0, T.food - 30); T.fires = (T.fires || 0) + 1; words(`Only ${T.inside} men are in the town. His men were over the barricade and at the store, and they are gone already!`, true); ping(g, spot(50, 50)); }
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
    if (!T.leave && g.time > STAY) { T.leave = g.time; words('An order from the emperor: the army is to leave Gogunda. Lead them out by the northern road, and keep them together.'); ping(g, EXIT); for (const u of foes) { u.fled = u.away = true; u.order = null; } }
    if (T.leave) {
      T.out = own.filter((u) => far(u, EXIT) < 9).length;
      if (!T.rear && M && far(M, spot(...PATHS[0].row.at(-2))) < 9) {
        T.rear = g.time; const [P] = put(g, 'pratap', 1, WATCH.x, WATCH.y); Object.assign(P, { fled: true, away: true, watch: true }); words('On the ridge stands a rider under an umbrella. It is Maharana Pratap. He looks at his town, and he waits until you are gone.'); P.umbrella = true; ping(g, WATCH);
        for (const u of [...put(g, 'mewarhorse', 1, O + 62, O + 33, many(g, 12), 4), ...put(g, 'bhil', 1, O + 60, O + 31, many(g, 12), 4)]) { u.tail = 1; u.from = 0; }
      }
      const tail = foes.filter((u) => u.tail); T.tail = Math.max(T.tail || 0, tail.length); // some of his men cannot wait
      for (const u of tail) if (tail.length < T.tail * 0.5 || g.time > T.rear + 40) { u.fled = u.away = true; u.order = null; } else hunt(g, [u]);
      const P = mine(g, 1, 'pratap')[0]; if (P && T.out > own.length * 0.6 && !near(g, 0, spot(58, 35), 9).length) go(g, [P], spot(58, 37)); // he comes down when you are gone
      if (M && far(M, EXIT) < 9 && T.out >= own.length * 0.8) return done('out', 'victory');
      if (g.time > T.leave + 100) return done('late', 'defeat');
    }
    if (!M) return done('hero', 'defeat');
    if (own.length < T.all * 0.45) return done(T.gone > 12 ? 'hunger' : 'broken', 'defeat');
  },

  rings: (g) => { const T = g.task, n = CARTS[T.n]; if (T.leave) return [{ x: EXIT.x, y: EXIT.y, r: 6 }]; return [...(T.warned && n ? [n[1]] : []), ...mine(g, 0, 'supplycart').filter((c) => c.load && !c.hit).map((c) => c.road)].map((k) => ({ x: MEET[k].x, y: MEET[k].y, r: 4 })); },

  tasks(g) {
    const T = g.task, M = mine(g, 0, 'mansingh')[0], safe = { text: `Man Singh must live${health(M)}`, bar: M ? M.hp / M.maxHp : 0 };
    if (T.leave) return [{ text: `On the northern road: ${T.out || 0} of ${soldiers(g, 0).length}`, bar: (T.out || 0) / Math.max(1, soldiers(g, 0).length) }, `Be gone in ${clock(Math.max(0, T.leave + 100 - g.time))}`, safe];
    const n = CARTS[T.n], on = [...new Set(mine(g, 0, 'supplycart').filter((c) => c.load).map((c) => PATHS[c.road].name))], out = [{ text: T.food > 0 ? `Grain in the town: ${Math.ceil(T.food)}%` : 'The store is empty', bar: T.food / 100, bad: T.food < 20 }];
    out.push(on.length ? `Carts on the ${on.join(' and ')} road` : n ? `Next cart: ${PATHS[n[1]].name} road, ${clock(Math.max(0, n[0] - g.time))}` : 'No more carts are coming');
    out.push({ text: `Guards in the town: ${T.inside || 0} (${NEED} needed)`, bad: (T.inside || 0) < NEED }); if (T.gone) out.push({ text: `${T.gone} men have gone home`, bad: true });
    out.push(safe); return out;
  },

  truth: '<b>What happened in the summer of 1576:</b> Man Singh took Gogunda within a week of the battle at Haldighati. His army was the winner, and yet it sat behind barricades and ran short of grain, because the roads were not safe. So we are told by later writers, who quote Badayuni, a man of that army. The army soon left, and Maharana Pratap came back; the usual date is July 1576, but it is poorly recorded. Akbar was not pleased with Man Singh, and for a time he was not welcome at court. How long that lasted, nobody knows for certain. In October Akbar set out for Mewar himself, with a much larger army. The fights for the carts in this chapter are our own idea of those weeks. No chronicle describes them one by one.',
  ending(g) {
    const T = g.task, n = soldiers(g, 0).length;
    if (g.over === 'victory') return ['You have left Gogunda', `${n} of ${T.all} men are still with you. Behind you Maharana Pratap rides down to his town. You won the battle, and he has his house back.`];
    return { hero: ['Man Singh is struck down', 'Without him nobody keeps the men together. They leave the town by night, each by a different road.'], hunger: ['The army has gone home', 'Nobody was beaten here. They were hungry, and in the end there were too few to guard the barricades.'], late: ['You stayed too long', 'The road is closed again, and there is nothing left to eat. The emperor will ask why his order was not obeyed.'] }[T.end] || ['The army is broken', 'Too many men are lying on the roads and in the hills. The town cannot be held.'];
  },
};

// ================================================================ 6. Ahmadnagar, winter 1595 to 1596, from the side of Prince Murad. The ground: docs/places/ahmednagar.md, the same fort as in the campaign of Sultana Chand Bibi.
// First the tunnels: men stand at their mouths and dig, riders from outside disturb them, and the people in the fort find two of them. The third brings down a piece of wall.
// The fort itself cannot be taken. A storm makes an impression while it is fresh; whoever stays in the gap meets one new guard after the other. Strike, go back, rest, strike again: at last she offers terms.
// To accept them is the victory. Whoever wants everything is still there when the armies of three kingdoms come.
export const HEADS = [[83.5, 45], [84, 49], [83.5, 57.5], [82.5, 63]].map(([x, y]) => spot(x, y)), BREACH = spot(77.5, 54), TENTS = spot(94, 54); // the mouths of the tunnels between the ditch and the stream; the gap; the camp of the prince
const HOLES = [51, 56, 52, 55, 53, 54], YARD = spot(71.5, 54), DIG = 38, DIGGERS = 4, FUSE = 180, FRESH = 24, RESTED = 9, ARMIES = 215, SENDS = [20, 48, 78, 108, 138]; // the gap from both ends to the middle; seconds for a tunnel, and by how many men; when it must be done; how long a storm is fresh; how long they have to be away; when the three kingdoms come, counted from the breach; when riders come during the digging
const WILL = { easy: 1.7, standard: 1.35, hard: 1.2 }; // what a second of fresh storm is worth

export const ahmednagar_murad = {
  names: ['The army of the prince', 'Ahmadnagar'], flags: ['mughal', 'ahmadnagar'], weather: 'fair', nobuild: true, notrain: true,
  land: plain.with({ woods: 'plains', wells: 0, starts: [[94, 54], [65, 57]], sights: [['well', 59.5, 56.5], ['well', 69.5, 51.5], ['well', 70.5, 61.5], ['well', 61.5, 64.5], ['cart', 101.5, 50.5], ['haystack', 100.5, 60.5]] }),
  story: 'You are <b>Prince Murad</b>, a son of the emperor Akbar. One of the parties in Ahmadnagar called you in, and before you came it was sorry. Now the gates are shut, and behind the wall stands Sultana Chand Bibi. Your generals do not speak to each other. Your grain is short, and three kingdoms are sending an army to help her. You cannot starve this fort. Dig under the wall, storm the gap, and show her that you mean it. And when she offers something, think well before you say no.',
  hint: 'Dig three tunnels. Then strike at the gap, go back to rest, and strike again, until she offers peace.',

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
    know(g, plain.open); mapped(g); for (const u of soldiers(g, 0)) if (!u.def.hero) tough(u, 1.9); /* riders and foot in mail: a storm is hard, and most of them come back */ g.task.all = soldiers(g, 0).length; for (const p of g.players) p.popCap = 200;
  },

  judge(g) {
    const T = g.task, M = hero(g, 'murad', 'Prince Murad'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad) => say(g, t, bad), C = mine(g, 1, 'chandbibi')[0];
    if (T.peace) { if (g.time > T.peace + 7) done('peace', 'victory'); return; }
    if (!M) return done('hero', 'defeat');
    if (own.length < T.all * 0.32) return done('broken', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; words('Four places are marked beyond the ditch. Send men to dig there. Three tunnels must be ready.'); for (const h of HEADS) ping(g, h); }
    for (const u of own) if (u.x > O + 90 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 5) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.045 * dt); // rest in the camp
    for (const u of foes) if (u.rider) { if (T.s !== 'dig' && !T.late && g.time > T.t1 + 14) { u.fled = u.away = true; u.order = null; } else hunt(g, [u]); }
    for (const u of mine(g, 1)) if (u.away) { const to = u.y < O + 54 ? spot(92, 26) : spot(96, 86); if (far(u, to) < 5) leave(g, u); else go(g, [u], to); }
    for (const u of foes) if (u.fort) { if (own.some((o) => within(o) || far(o, BREACH) < 6)) { if (T.s !== 'dig') hunt(g, own.some((o) => far(o, u) < 12 && o.x < O + 81) ? [u] : []); } if (u.x > O + 81 && u.order) u.order = null; }
    guard(g, foes.filter((u) => u.fort), 11);

    if (T.s === 'dig') {
      T.heads.forEach((h, k) => {
        if (h.done || T.boom) return; h.n = own.filter((u) => far(u, HEADS[k]) < 3 && !u.def.hero).length; if (h.n >= DIGGERS && !near(g, 1, HEADS[k], 4).length) h.dug += dt * Math.min(1.25, h.n / 8);
        if (h.dug >= DIG) { h.done = g.time; T.ready = (T.ready || 0) + 1; ping(g, HEADS[k]); if (T.ready < 3) { T.lost = Math.max(g.time, T.lost || 0) + 6; words('This tunnel reaches the wall. Bring the powder!'); } else { T.boom = g.time + 9; words('The third one is loaded. The prince does not want to wait for the other generals. Light it! Everybody back!'); } }
      });
      if (T.found < Math.min(2, T.ready || 0) && g.time > T.lost) { T.lost = g.time + 5; T.found++; words(T.found === 1 ? 'They have found it! Somebody in there put an ear to the ground and carried your powder away.' : 'The second one is empty too. They hear every spade. Quickly, the third!', true); }
      if (T.send < SENDS.length && g.time > SENDS[T.send]) { const north = T.send++ % 2 === 0, x = O + (north ? 86 : 84), y = O + (north ? 32 : 76); for (const u of ranks(g, 'savar', 1, x, y, many(g, 10 + T.send), 4)) u.rider = 1; for (const u of ranks(g, 'archer', 1, x, y + (north ? -4 : 4), many(g, 5), 5)) u.rider = 1; words(north ? 'Riders of the Deccan from the north! They want your diggers.' : 'Riders from the south, along the stream! Cover the diggers.', true); ping(g, { x, y }); }
      if (T.boom && g.time > T.boom) {
        T.s = 'storm'; T.t1 = g.time; T.cells = HOLES.map((y) => [77, y]); T.calm = 1; T.next = g.time + 24;
        for (const [x, y] of T.cells) { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); if (b && b.type === 'wall') { b.fled = false; g.kill(b); } }
        ping(g, BREACH); words('The wall is down! Over the filled ditch, and into the gap. When your men grow tired, bring them back.');
      } else if (!T.boom && g.time > FUSE) return done('dig', 'defeat');
      return;
    }

    // ---- the storm
    const t = g.time - T.t1, men = own.filter((u) => within(u) || far(u, BREACH) < 4.5), n = men.length; T.men = n;
    if (n) { if (T.off >= RESTED) { T.dash = 0; T.storms++; T.guard = 0; } T.off = 0; T.dash += dt; } else T.off += dt;
    const fresh = T.dash < FRESH;
    if (n >= 8) T.will = Math.min(100, T.will + dt * (fresh ? WILL[g.difficulty] || WILL.standard : 0.25)); else if (T.will < 100) T.will = Math.max(0, T.will - dt * 0.12);
    if (n && T.dash > FRESH + T.guard * 9 && soldiers(g, 1).length < 90) { T.guard++; for (const u of station(ranks(g, T.guard % 2 ? 'swordsman' : 'spearman', 1, YARD.x - 5, YARD.y - 1 + (T.guard % 2) * 3, many(g, 8), 4))) { u.fort = 1; tough(u, 1.8); } words(T.guard === 1 ? 'Fresh men come out of the houses, and she leads them to the gap. This storm is over. Go back and rest!' : 'More and more of them come. Go back!', true); }
    if (!n && T.off > RESTED && !T.calm) { T.calm = 1; const spare = foes.filter((u) => u.fort), keep = many(g, 45); spare.slice(keep).forEach((u) => leave(g, u)); if (spare.length < keep) for (const u of station(ranks(g, 'swordsman', 1, YARD.x - 5, YARD.y - 2, keep - spare.length, 5))) { u.fort = 1; tough(u, 1.8); } for (const u of foes) if (u.fort) u.hp = u.maxHp; words(T.will < 100 ? 'It is quiet in the gap. Now they are carrying stones. When your men have rested, strike again.' : 'It is quiet in the gap.'); } if (n) T.calm = 0;
    for (const u of foes) if (u.fort) wear(u, far(u, C) < 9 ? like(u.type, 'queen', (d) => ({ atk: d.atk * 0.8, armor: (d.armor || 0) + 1 })) : like(u.type, 'hungry', (d) => ({ atk: d.atk * 0.6 }))); // near her they fight better
    if (!T.scene && n) { T.scene = 1; words('A woman in armour stands in the gap, a sword in her hand and a veil before her face. Your men stop for a moment.'); }
    const place = n ? spot(74, 54) : YARD; if (far(C, place) > 1.5) go(g, [C], place);

    // the masons: they are never touched, and work where nobody fights
    const at = (c) => g.byId.get(g.map.occ[g.map.idx(O + c[0], O + c[1])]), begun = T.cells.map(at).filter((b) => b && b.type === 'wall' && !b.built); T.up = T.cells.filter((c) => { const b = at(c); return b && b.type === 'wall' && b.built; }).length;
    if (!n && g.time > T.next && !begun.length) { const c = T.cells.find((q) => !at(q)); if (c) { const b = g.addBuilding('wall', 1, O + c[0], O + c[1], false); if (b) { g.stepAside([b]); T.next = g.time + 20; } } }
    for (const u of mine(g, 1, 'villager')) { if (n) { if (far(u, spot(67, 58)) > 3) go(g, [u], spot(67, 58)); } else if (begun.length && (!u.order || u.order.t === 'move')) g.cmdBuild([u], begun[0]); }

    // the terms, and the armies of the three kingdoms
    if (T.will >= 100 && !T.offer) { T.offer = g.time; words('A messenger with a white cloth! Sultana Chand Bibi offers you the land of Berar. She keeps Ahmadnagar, and the boy stays king.'); ping(g, BREACH); }
    if (!T.near && t > ARMIES - 45) { T.near = 1; words('Your scouts have seen dust in the south. Three kingdoms are coming together, under Suhail Khan.', true); }
    if (!T.late && t > ARMIES) { T.late = g.time; for (const [type, x, y] of [['savar', 100, 76], ['savar', 94, 78], ['savar', 106, 72], ['archer', 98, 80]]) for (const u of ranks(g, type, 1, O + x, O + y, many(g, 13), 5)) u.rider = 1; words('The armies of the Deccan are here. Nobody in the fort talks about Berar any more.', true); ping(g, spot(100, 74)); }
    if (T.late && g.time > T.late + 60) return done('late', 'defeat');
  },

  acts: (g) => { const T = g.task; return T.offer && !T.peace && !T.late ? [{ key: 'peace', label: 'Accept the peace' }] : []; },
  act(g, key) { const T = g.task; if (key !== 'peace' || !T.offer || T.late || T.peace) return; T.peace = g.time; for (const u of g.ents) if (u.kind === 'unit' && !u.dead && u.type !== 'chandbibi') { u.fled = true; u.order = null; } say(g, 'The drums are silent. On both sides men put down their weapons and ask for water.'); },

  night: (g) => { const T = g.task || {}; return T.t1 ? Math.max(0, Math.min(0.9, (g.time - T.t1) / 25)) : 0; },
  lights: (g) => [{ x: BREACH.x - 4, y: BREACH.y - 3.6, r: 5 }, { x: BREACH.x - 4, y: BREACH.y + 3.8, r: 5 }, { x: BREACH.x + 6, y: BREACH.y, r: 4 }, { x: O + 65, y: O + 57, r: 5 }, ...g.ents.filter((e) => e.type === 'camp' && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 2.8 }))],
  rings: (g) => { const T = g.task; return T.s === 'dig' ? T.heads.flatMap((h, k) => (h.done ? [] : [{ x: HEADS[k].x, y: HEADS[k].y, r: 3 }])) : T.offer ? [] : [{ x: BREACH.x - 2, y: BREACH.y, r: 4.5 }]; },

  tasks(g) {
    const T = g.task, M = mine(g, 0, 'murad')[0], out = [];
    if (T.s === 'dig') {
      out.push(`Tunnels dug: ${T.ready || 0} of 3`); T.heads.forEach((h) => { if (!h.done && h.dug > 0) out.push({ text: h.n >= DIGGERS ? 'Digging' : `A tunnel waits for ${DIGGERS} men`, bar: Math.min(1, h.dug / DIG) }); });
      if (T.found) out.push({ text: `Found by them: ${T.found}`, bad: true }); if (!T.boom) out.push({ text: `The wall must fall within ${clock(Math.max(0, FUSE - g.time))}` });
    } else {
      out.push(T.offer ? 'She offers Berar for peace' : { text: 'She sees that you mean it', bar: T.will / 100 });
      if (!T.offer) out.push(T.men ? { text: T.dash < FRESH ? 'Your storm is fresh' : 'Your storm is spent. Go back!', bar: Math.max(0, 1 - T.dash / FRESH), bad: T.dash >= FRESH } : T.off < RESTED ? 'Let them rest in the camp' : 'Strike again when your men are ready');
      if (!T.late) out.push({ text: `Her allies are here in ${clock(Math.max(0, T.t1 + ARMIES - g.time))}`, bad: g.time > T.t1 + ARMIES - 60 }); else out.push({ text: 'Three kingdoms are upon you', bad: true });
    }
    out.push({ text: `Prince Murad must live${health(M)}`, bar: M ? M.hp / M.maxHp : 0 }); return out;
  },

  truth: '<b>What happened at Ahmadnagar:</b> the army of Prince Murad reached the fort in December 1595. Five mines were dug, and the defenders emptied two. On 20 February 1596 the third blew down about 25 metres of wall. The prince had not waited for his other generals. The storm failed, and by morning the wall stood two metres high again, because Sultana Chand Bibi stood in the gap. Both sides were hungry. In the peace the emperor received Berar, and she kept Ahmadnagar. A writer of the Deccan tells that men of the general Shahbaz Khan had robbed the people of the town, and that the prince had some of them hanged for it. Historians differ about the exact day.',
  ending(g) {
    const T = g.task, n = soldiers(g, 0).length;
    if (g.over === 'victory') return ['Peace', 'You take Berar home to the emperor, a whole country. The fort you do not take. When you ride away, somebody on the wall is still laying stones.'];
    return { hero: ['Prince Murad is struck down', 'Without him the generals agree on nothing at all. The tents are taken down the same night.'], dig: ['The wall still stands', 'The powder is wet, the grain is eaten, and her allies are on the way.'], late: ['Three kingdoms have come', 'You could have had Berar without another shot. Now you have to fight for the road home.'] }[T.end] || ['The army is spent', `Only ${n} men still answer when they are called. The gap is behind them, and it is closing.`];
  },
};

// ================================================================ 2. Ranthambore, 8 February to 21 March 1569, from the side of Akbar. The ground: docs/places/lastgate.md, the rock of Hammir Dev Chauhan 268 years later.
// Nobody climbs this rock. The guns have to go up the hill of Ran, which looks the fort in the face, and there is no road for them: men have to open it, block after block, while riders come out of the gorge.
// Oxen draw the guns, so a gun halts as soon as an enemy is near, and the oxen are led away. Nobody ever shoots at them.
// Once the guns speak the fort answers, wherever many men stand close together at the edge. Rao Surjan Hada loses heart slowly; then he sends his two sons. To receive them as guests is the victory.
export const VALE = spot(12, 52), HILL = spot(48, 80), EDGE = 73.5; // the lower camp; the camp on the hill of Ran; nearer to the fort than this line its guns reach everybody
export const BLOCKS = [[19.5, 58.5], [27, 64.2], [35, 68], [42, 72.5]].map(([x, y]) => spot(x, y)), BATTERY = [[40.5, 70.5], [46.5, 70.5], [52.5, 71]].map(([x, y]) => spot(x, y)); // where the way is closed; where the guns are to stand
const WORK = 30, HANDS = 6, ROLL = 1.15, SETOUT = [6, 30, 54], SALLY = [26, 58, 92, 126, 160, 194, 228], HEAT = 330, GORGE = spot(35, 57.6), DOORS = [GORGE, spot(58, 62)], SHAKE = { easy: 0.36, standard: 0.29, hard: 0.27 }; // seconds of work for a block, and by how many men; pace of a gun; when the guns set out and when riders come; when the hot season ends it; where they come out; what one gun takes from his heart in a second
const lord = (g, name, x, y) => { const u = put(g, 'rajput', 1, x, y)[0]; u.fled = true; u.lord = name; u.def = like('rajput', name, () => ({ name, desc: 'A Hada of Bundi. Nobody harms him here.' })); return u; };

export const ranthambore_akbar = {
  names: ['Mughals', 'Hadas of Bundi'], flags: ['mughal', 'chauhan'], weather: 'fair', nobuild: true, notrain: true,
  land: ran.with({ woods: 'hills', wells: 0, starts: [[14, 53], [58.4, 49.4]], sights: [['pavilion', 55.5, 47.5], ['well', 73.5, 51.5], ['cart', 67.5, 53.6], ['haystack', 78.5, 47], ['cart', 13.5, 45.6], ['haystack', 7.5, 47.5]] }),
  story: 'You are <b>Akbar</b>, twenty-six years old, and emperor since you were thirteen. A year ago you took Chittor, and thousands of country people were killed there by your order. On this rock everybody knows it. Now you stand before Ranthambore, which Rao Surjan Hada of Bundi holds. Nobody climbs these walls. But across the gorge lies the hill of Ran, and from there guns can look into the fort. There is no road up that hill. Make one. And if Rao Surjan wants to talk, remember Chittor, and let it end differently.',
  hint: 'Clear the way up the hill, guard the guns, and keep your men back from the edge. Receive his sons when they come.',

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
    for (const u of soldiers(g, 0)) if (!u.def.hero) tough(u, 1.4);
    const R = lord(g, 'Rao Surjan Hada', O + 62, O + 53.5); R.umbrella = true; for (const [type, x, y, n] of [['swordsman', 68, 54, 8], ['archer', 74, 53, 8], ['rajput', 70, 47, 8]]) for (const u of ranks(g, type, 1, O + x, O + y, n, 4)) u.fled = true; // the watch on the rock, out of reach
    know(g, ran.open); mapped(g); g.task.all = soldiers(g, 0).length; for (const p of g.players) p.popCap = 200;
  },

  judge(g) {
    const T = g.task, A = hero(g, 'akbar', 'Akbar'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0).filter((u) => u.type !== 'cannon'), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, words = (t, bad) => say(g, t, bad);
    if (T.peace) { if (g.time > T.peace + 8) done('peace', 'victory'); return; }
    if (!A) return done('hero', 'defeat');
    if (own.length < T.all * 0.35) return done('broken', 'defeat');
    if (g.time > HEAT && !T.offer) return done('heat', 'defeat');
    if (T.said < 1 && g.time > 3) { T.said = 1; words('The hill of Ran is full of rocks and thorns. Send men to the rings and let them clear the way.'); for (const b of BLOCKS) ping(g, b); }
    if (T.said < 2 && g.time > HEAT - 70 && !T.offer) { T.said = 2; words('It grows hot, and the wells in the valley are low. This siege cannot last much longer.', true); }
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
      } else if (G.nail) { if (!foe.length && men) G.nail = Math.max(0, G.nail - dt); if (!G.nail) words('The gun is clean again.'); } else if (foe.length && !men) { G.wait = (G.wait || 0) + dt; if (G.wait > 4) { G.nail = 20; G.wait = 0; words('They have driven a nail into the touch-hole of a gun! Send men to clear it.', true); ping(g, c); } } else {
        G.wait = 0; T.heart = Math.max(0, T.heart - dt * (SHAKE[g.difficulty] || SHAKE.standard)); G.load -= dt; if (G.load <= 0) { G.load = 7 + n; const goal = g.ents.filter((e) => e.kind === 'building' && e.owner === 1 && (e.type === 'wall' || e.type === 'tower') && e.y > O + 52 && e.x > O + 33 && e.x < O + 70); if (goal.length) g.shoot(c, goal[Math.floor(g.rnd() * goal.length)], UNITS.cannon); }
      }
    });

    // ---- the answer of the fort: it aims where many stand together near the edge
    if (T.next && !T.offer && g.time > T.next) {
      if (!T.mark) { const edge = own.filter((u) => u.y < O + EDGE && u.y > O + 64), n = (u) => edge.filter((q) => far(q, u) < 2.6).length, best = edge.reduce((b, u) => (!b || n(u) > n(b) ? u : b), null); if (best && n(best) > 3) { T.mark = { x: best.x, y: best.y, at: g.time + 4.5 }; if (!T.told) { T.told = 1; words('The guns of the fort are aiming at the ring. Away from there!', true); } } else T.next = g.time + 3; }
      else if (g.time > T.mark.at) {
        const m = T.mark, tower = g.ents.find((e) => e.type === 'tower' && e.owner === 1); if (tower) g.shoot({ x: O + 48, y: O + 55, kind: 'building', owner: 1, id: tower.id }, { x: m.x, y: m.y, id: -1 }, { ...UNITS.cannon, atk: 0 });
        for (const u of own) { const d = far(u, m); if (d < 2.8) { u.hp -= u.def.hero ? 40 : d < 1.3 ? 110 : 70; if (u.hp <= 0) { if (u.def.hero || d >= 1.3) u.hp = 1; else g.kill(u); } } }
        T.mark = null; T.next = g.time + 12;
      }
    }

    // ---- they come out of the gorge
    if (T.sally < SALLY.length && !T.offer && g.time > SALLY[T.sally]) {
      const n = T.sally++, D = DOORS[n % 2], list = [...ranks(g, 'rajput', 1, D.x, D.y, many(g, 11 + n * 1.5), 5), ...ranks(g, 'archer', 1, D.x + 3, D.y + 1.5, many(g, 6 + n * 0.6), 4)]; for (const u of list) u.band = n + 1; T.size = list.length;
      words(n ? ['Riders from the gorge again!', 'They come once more. The Hadas do not wait behind their wall.', 'Riders in the gorge!'][n % 3] : 'Riders of the Hadas come out of the gorge. They want your workers!', true); ping(g, D);
    }
    const goals = T.guns.map((G) => G.id && G.s === 2 && g.byId.get(G.id)).filter(Boolean), prize = k >= 0 && !goals.length ? BLOCKS[k] : goals.length ? goals[Math.floor(g.time / 40) % goals.length] : HILL;
    for (const u of foes) if (u.band) { const mates = foes.filter((q) => q.band === u.band).length; if (T.offer || (u.band === T.sally && mates < T.size * 0.35)) { u.fled = u.away = true; u.order = null; } else if (near(g, 0, u, 8).length) hunt(g, [u]); else { if (u.order && u.order.t === 'attack') u.order = null; if (far(u, prize) > 1.8) go(g, [u], prize); } }
    for (const u of mine(g, 1)) if (u.away) { if (far(u, GORGE) < 3.5) leave(g, u); else go(g, [u], GORGE); }

    // ---- his sons
    if (T.heart <= 0 && !T.offer) { T.offer = g.time; T.mark = null; words('The guns of the fort are silent. A small door opens in the gorge, and two young men ride out without weapons: Duda and Bhoj, the sons of Rao Surjan.'); for (const [i, name] of ['Duda, son of Rao Surjan', 'Bhoj, son of Rao Surjan'].entries()) lord(g, name, GORGE.x + i * 1.4, GORGE.y).son = 1; ping(g, GORGE); }
    const sons = mine(g, 1).filter((u) => u.son), tent = { x: A.x + 2, y: A.y + 1 };
    if (T.offer && !T.gone) { for (const u of sons) if (far(u, tent) > 3) go(g, [u], tent); if (!T.here && sons.some((u) => far(u, tent) < 4.5)) { T.here = g.time; words('They stand before you. They are very young, and they have heard about Chittor.'); } }
    if (T.here && !T.gone && g.time > T.here + 45) { T.gone = 1; words('They have waited in vain, and ride back to their father. The gates of the rock stay shut.', true); }
    if (T.gone) { for (const u of sons) if (far(u, GORGE) < 3.5) leave(g, u); else go(g, [u], GORGE); if (g.time > T.here + 80) return done('proud', 'defeat'); }
  },

  acts: (g) => { const T = g.task; return T.here && !T.gone && !T.peace ? [{ key: 'guests', label: 'Receive them as guests' }] : []; },
  act(g, key) { const T = g.task; if (key !== 'guests' || !T.here || T.gone || T.peace) return; T.peace = g.time; for (const u of g.ents) if (u.kind === 'unit' && !u.dead) { u.fled = true; u.order = null; } say(g, 'You give them robes of honour and send them home. Their father will come down to you himself, with his sword at his side.'); },

  rings: (g) => { const T = g.task; if (T.offer) return []; const k = T.blocks.findIndex((b) => b < 1); return [...(k >= 0 ? [{ x: BLOCKS[k].x, y: BLOCKS[k].y, r: 3.4 }] : []), ...(T.mark ? [{ x: T.mark.x, y: T.mark.y, r: 2.8, bad: true }] : [])]; },

  tasks(g) {
    const T = g.task, A = mine(g, 0, 'akbar')[0], out = [], k = T.blocks.findIndex((b) => b < 1), nails = T.guns.filter((G) => G.nail).length;
    if (T.offer) out.push(T.here ? 'Receive the sons of Rao Surjan' : 'The sons of Rao Surjan are on their way');
    else { if (k >= 0) out.push({ text: T.hands >= HANDS ? `Clearing the way: piece ${k + 1} of ${BLOCKS.length}` : `Piece ${k + 1} of ${BLOCKS.length} of the way needs ${HANDS} men`, bar: T.blocks[k] }); out.push(`Guns at the edge: ${T.stand || 0} of 3`); if (nails) out.push({ text: 'A gun is nailed up. Send men to it', bad: true }); if (T.stand) out.push({ text: 'The heart of Rao Surjan', bar: T.heart / 100, bad: true }, { text: 'Keep your men back from the edge', bad: !!T.mark }); if (g.time > 150) out.push({ text: `The heat comes in ${clock(Math.max(0, HEAT - g.time))}`, bad: g.time > HEAT - 70 }); }
    out.push({ text: `Akbar must live${health(A)}`, bar: A ? A.hp / A.maxHp : 0 }); return out;
  },

  truth: '<b>What happened at Ranthambore:</b> Akbar lay before the rock from 8 February to 21 March 1569. Covered ways were dug, and guns were brought to the rocks that face the fort. No wall was stormed. Rao Surjan Hada sent his sons Duda and Bhoj, Akbar received them kindly, and then the Rao came himself and gave up the fort. The singers of Bundi know a long list of conditions which he made: that he would never have to lay down his arms before the emperor, for example. Nobody can prove that list. Rao Surjan was sent home to Bundi with honour. His son Duda later stood on the side of Maharana Pratap, and Bhoj became ruler of Bundi. At Chittor, a year earlier, it had ended in a massacre. The riders from the gorge are our idea.',
  ending(g) {
    const T = g.task;
    if (g.over === 'victory') return ['The gates are open', 'Rao Surjan Hada comes down the path with his sword at his side. Nobody on the rock is harmed. You have taken a fort that was never stormed.'];
    return { hero: ['Akbar is struck down', 'The siege ends the same evening. An emperor who aims the guns himself is easy to hit.'], heat: ['The hot season has come', 'The wells are dry, and the oxen must go to better grass. Behind you the rock stands as it always stood.'], proud: ['You let them wait', 'Two boys rode home without an answer. Now nobody on the rock believes that you ever wanted peace.'] }[T.end] || ['The army is too weak', 'Too many men lie on the hill of Ran. The guns are brought down again.'];
  },
};
