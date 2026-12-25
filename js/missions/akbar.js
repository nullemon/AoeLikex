// The campaign of Padshah Akbar. Plan and sources: docs/campaigns.md, section 4a. Stories: docs/writing/akbar.json (they are spoken: whoever changes one must have it recorded again).
// Some of these battles are also played from the other side. Those chapters are not touched here: only their ground is used again.
import { UNITS } from '../data.js';
import { T_FORD } from '../map.js';
import khamnor from '../lands/haldighati.js';
import { O, put, raise, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, go, cheer } from './pratap_land.js';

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
