// The campaign of Maharana Pratap of Mewar. Facts and sources: docs/campaigns.md, section 5.
// Here: Haldighati, Gogunda, Mohi, Dewair (chapters 2, 3, 4 and 6). Chittor, Kumbhalgarh and The Last Hunt (1, 5 and 7) are in pratap_sieges.js.
// In all of them Rajputs stand on both sides, unarmed drivers and their oxen run off unharmed, and the horse Chetak carries his master home.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort, alive, atLeast, until, led, among } from './kit.js';
import { many, far, NAMES, off, begin, know, mapped, cheer, wounded, ping, near, calm, groves, beacon, go, force, spot, FLAGS } from './pratap_land.js';
import khamnor from '../lands/haldighati.js';
import basin from '../lands/gogunda.js';
import moor from '../lands/mohi.js';
import naal from '../lands/dewair.js';
import { kumbhalgarh, lasthunt } from './pratap_sieges.js';
export { chittor, kumbhalgarh, lasthunt } from './pratap_sieges.js';

// ================================================================ Haldighati, 18 June 1576
// The real ground, about 71 m to a tile, north up: docs/places/haldighati.md. Their camp is at Molela beyond the Banas; the fight goes from the mouth of the pass over the plain to Rakt Talai.
const { marks: AT } = khamnor, PASS = khamnor.road('the pass'), HOME = spot(...AT.Balicha), CAMP = spot(...AT.Molela), REAR = spot(...khamnor.at(24.9262, 73.7190));
const inPass = (u) => u.x + u.y - 2 * O > AT.Mouth[0] + AT.Mouth[1] - 3 && off(u.x - O, u.y - O, PASS) < 8;
// The bodies on the plain, where they stand, and when they come if they are left alone. The centre waits for the drums.
const BODIES = [
  { name: 'their front line', at: khamnor.at(24.9122, 73.7120), men: { rajput: 6, matchlockman: 4 }, t: 110 },
  { name: 'their left wing', at: khamnor.at(24.9160, 73.7240), men: { mughalhorse: 7, mughalbow: 3 }, t: 220 },
  { name: 'their right wing', at: khamnor.at(24.9188, 73.7105), men: { mughalhorse: 9, mughalbow: 2 }, t: 330 },
  { name: 'their centre', at: khamnor.at(24.9290, 73.7212), men: { mansingh: 1, elephant: 1, rajput: 6, matchlockman: 6 }, t: 1e9 },
];
const MORE = 1.3, TOP = 1.15; // so many times the men written here and below (TOP on Hard, where there are more already): a troop that stands close together is strong
const HARDY = { easy: 1.15, standard: 1.4, hard: 1.3 }, LEADER = { easy: 1.1, standard: 1.22, hard: 1.14 }; // so many times the health of the men of Mewar: fighters who stand loosely are reached from more sides
const hardy = (g, us) => { for (const u of us) u.hp = u.maxHp = Math.round(u.maxHp * (u.def.hero ? LEADER : HARDY)[g.difficulty]); };
// The Sayyids of Barha, who did not run with the others: where they stand, and after how many seconds they come by themselves.
const BARHA = { at: khamnor.at(24.9190, 73.7168), men: { mughalhorse: 8, mughalbow: 4 }, t: 34 };
// After the drums: men and words. Each column comes when the one before is beaten and the men have rested, or after a while. The third is Man Singh's own.
const FRESH = [
  { men: { mughalhorse: 7, mughalbow: 3 }, say: 'Drums! “The emperor himself is coming!” It is not true, but their men turn round and fight again.' },
  { men: { mughalhorse: 5, mughalbow: 3 }, soon: 1, say: 'More riders of the rear guard are right behind them!' },
  { men: { rajput: 8, mughalhorse: 2 }, say: 'Madho Singh brings up the reserve of Amber. Rajput rides against Rajput.' },
  { men: { rajput: 5, mughalhorse: 4 }, soon: 1, say: 'A second line of the men of Amber!' },
  { men: { rajput: 6, mughalbow: 4, matchlockman: 4 }, man: 1, say: 'Now Raja Man Singh himself comes forward on his elephant, with the whole centre.' },
  { men: { mughalhorse: 6, rajput: 3 }, soon: 1, say: 'The last riders of the centre follow Raja Man Singh. After them there is nobody left behind the river.' },
], REST = 42, LATER = 130, SOON = 42; // soon: a line that follows the one before without a rest. Seconds of rest between two columns; the next comes after so many at the latest; a line that follows comes so many seconds later

export const haldighati = {
  names: NAMES, flags: FLAGS, weather: 'hot', folk: true,
  village: { camp: { king: ['mansingh'], name: 'the camp of Raja Man Singh' }, most: 90, heed: true, foe: 'Raja Man Singh', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['bhil'], stable: ['horseman', 'rajput'] }, then(g) { g.task.bodies.forEach((b, k) => { b.n = soldiers(g, 1).filter((u) => u.body === k).length; }); } },
  land: khamnor.with({ woods: 'hills', starts: [AT.Mouth, AT.Molela], soil: [1.12, 1.12, 0.52] }), // yellow as turmeric, haldi, from which the place has its name
  story: '<b>Maharana Pratap</b> was the ruler of Mewar. Four times messengers had come from Padshah Akbar, the Mughal emperor, and four times he had refused to stand before the emperor’s throne. Now the emperor’s general Raja Man Singh of Amber waited beyond the pass of Haldighati. He was a Rajput like the Maharana. The Maharana’s first line was led by Hakim Khan Sur, an Afghan who would not serve the Mughals. The Bhil archers waited among the rocks. The Raja had more men. The Maharana had the first charge.',
  hint: 'Gather, build and train soldiers first. Break their wings, then drive Raja Man Singh from the field. Keep Maharana Pratap safe.',

  setup(g) {
    begin(g, { bodies: BODIES.map((b) => ({ n: 0, state: 0 })), drums: 0, fresh: 0, said: 0, firm: 0, next: 0, last: 0 });
    know(g, khamnor.open);
    for (const [k, x, y] of [['house', -3, -3], ['house', 1, -3], ['house', 2, 1], ['house', -3, 2], ['house', -2, -6], ['house', 5, -5], ['house', 6, -1], ['house', -2, -9], ['house', 4, -8]]) calm(raise(g, k, 1, Math.round(O + AT.Khamnor[0]) + x, Math.round(O + AT.Khamnor[1]) + y));
    for (const [x, y] of [[-4, -1], [0, -4], [1, 1]]) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    mapped(g);
    const X = O + AT.Mouth[0], Y = O + AT.Mouth[1] + 1;
    const P = put(g, 'pratap', 0, X, Y)[0]; P.umbrella = true;
    put(g, 'rajput', 0, X, Y + 2, 5, 3);
    put(g, 'hakimkhan', 0, X - 4, Y - 4); put(g, 'horseman', 0, X - 3, Y - 3, 6, 3);
    put(g, 'ramshah', 0, X + 5, Y - 7); put(g, 'rajput', 0, X + 6, Y - 6, 5, 3);
    put(g, 'jhala', 0, X - 7, Y + 5); put(g, 'rajput', 0, X - 6, Y + 6, 5, 3);
    put(g, 'elephant', 0, X + 3, Y - 2); put(g, 'elephant', 0, X - 2, Y + 3);
    put(g, 'ranapunja', 0, X + 3, Y + 3); put(g, 'bhil', 0, X + 4, Y + 4, 10, 4);
    hardy(g, soldiers(g, 0));
    BODIES.forEach((b, k) => {
      for (const [type, n] of Object.entries(b.men)) for (const u of station(put(g, type, 1, O + b.at[0] - (type === 'matchlockman' ? -2 : 0), O + b.at[1] - (type === 'matchlockman' ? -2 : 0), type === 'mansingh' || type === 'elephant' ? 1 : many(g, n * (g.difficulty === 'hard' ? TOP : MORE)), 4))) { u.body = k; g.task.bodies[k].n++; }
    });
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Maharana Pratap'), J = mine(g, 0, 'jhala')[0], man = mine(g, 1, 'mansingh')[0], foes = soldiers(g, 1), had = led(g);
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Raja Man Singh’s army stands in several groups. Strike one at a time. The wounded can rest in the pass behind.'); }

    // who has been let loose, who has broken
    T.bodies.forEach((b, k) => {
      const men = foes.filter((u) => u.body === k), def = BODIES[k];
      if (b.state === 0 && (g.time > def.t || (k < 3 ? men.some((u) => u.lastHit || (u.order && u.order.t === 'attack')) : man && soldiers(g, 0).filter((u) => far(u, man) < 9).length > 2))) b.state = 1; // Raja Man Singh waits until somebody really comes to him
      if (b.state === 1 && !T.drums && !T.firm && k < 3 && men.length <= b.n * 0.4) {
        b.state = 2; const n = T.bodies.filter((q) => q.state === 2).length;
        say(g, `The men of Mewar have broken ${def.name}! ${men.length > 1 ? 'What is left of it runs.' : ''}`);
        for (const u of men) { u.rout = true; u.fled = true; } // nobody can catch them
        if (n === 3) { T.beat = g.time + REST; say(g, 'Their whole front is running! But not everybody runs: call your men back to the pass and gather them there.'); }
      }
    });
    if (T.beat && !T.firm && g.time > T.beat) { // one body of their army did not run that day
      T.firm = g.time; T.beat = 0; const men = Object.entries(BARHA.men).flatMap(([type, n]) => put(g, type, 1, O + BARHA.at[0], O + BARHA.at[1] + (type === 'mughalbow' ? -3 : 0), many(g, n * (g.difficulty === 'hard' ? TOP : MORE)), 5)); for (const u of station(men)) u.body = 5; T.nfirm = men.length;
      hardy(g, put(g, 'rajput', 0, O + AT.Mouth[0] + 2, O + AT.Mouth[1] + 3, 5, 3)); cheer(g, 0.2);
      say(g, 'The Sayyids of Barha have not run with the others. They hold their ground. Break them too!', true); ping(g, spot(...BARHA.at));
    }
    const firm = foes.filter((u) => u.body === 5), awake = T.firm && (T.stirred ||= g.time > T.firm + BARHA.t || firm.some((u) => u.lastHit || (u.order && u.order.t === 'attack')) ? 1 : 0);
    if (T.firm && !T.drums && !T.beat && T.nfirm && T.stirred && firm.length <= T.nfirm * 0.25) { T.beat = g.time + REST; say(g, 'The Sayyids of Barha give way at last. Rest while you can. There is dust behind the river.'); cheer(g, 0.25); }
    if (!T.drums && !T.beat && !T.firm && !T.all && T.bodies[3].state === 1) { // whoever goes straight at Raja Man Singh has everybody round him
      T.all = 1; for (const b of T.bodies) if (!b.state) b.state = 1;
      say(g, 'The charge has struck at Raja Man Singh himself. Now all his groups come at once!', true);
    }
    if (!T.drums && (T.firm ? g.time > (T.beat || T.firm + 170) : g.time > 540)) { // the rear guard comes up with drums, and a rumour runs along the lines
      T.drums = g.time; T.bodies.forEach((b, k) => { if (k < 3) b.state = 1; }); for (const u of mine(g, 1)) if (u.rout) { u.rout = false; u.fled = false; u.hp = Math.max(u.hp, u.maxHp * 0.6); }
      hardy(g, [...put(g, 'bhil', 0, O + AT.Mouth[0] + 1, O + AT.Mouth[1] + 4, 6, 3), ...put(g, 'rajput', 0, O + AT.Mouth[0] + 3, O + AT.Mouth[1] + 1, 4, 2)]); say(g, 'Rana Punja’s last men come down from the rocks to stand with the Maharana.');
    }
    const fresh = T.drums && FRESH[T.fresh], left = foes.filter((u) => u.body !== 3 && !u.def.hero).length;
    if (fresh && T.fresh && !T.next && !fresh.soon && g.time > T.last + 24 && left <= T.count * 0.25) { T.next = g.time + REST; cheer(g, 0.2); }
    if (fresh && (!T.fresh || (fresh.soon ? g.time > T.last + SOON : T.next ? g.time > T.next : g.time > T.last + LATER))) {
      T.fresh++; T.last = g.time; T.next = 0; let q = 0; for (const [type, n] of Object.entries(fresh.men)) for (const u of put(g, type, 1, REAR.x + 4 * (q % 2), REAR.y + 4 * (q++ >> 1), many(g, n * (g.difficulty === 'hard' ? TOP : MORE)), 5)) u.body = 4;
      if (fresh.man) { T.bodies[3].state = 1; T.total = 1; } if (T.fresh === FRESH.length) T.total = soldiers(g, 1).length;
      T.count = soldiers(g, 1).filter((u) => u.body !== 3).length;
      if (T.fresh > 1 && !fresh.soon) { hardy(g, [...put(g, 'rajput', 0, O + AT.Mouth[0] + 3, O + AT.Mouth[1] + 2, 5, 3), ...put(g, 'horseman', 0, O + AT.Mouth[0], O + AT.Mouth[1] + 4, 4, 3)]); say(g, 'More men of Mewar have come through the pass to the Maharana.'); }
      ping(g, REAR); say(g, fresh.say, true);
    }
    for (const u of soldiers(g, 0)) if (inPass(u) && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.015); // rest and water in the pass
    for (const u of soldiers(g, 0)) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.008); // whoever is left alone for a while gets his breath back

    // everybody would like to have the man under the umbrella
    const shade = mine(g, 0).find((u) => u.umbrella) || null;
    if (!T.won) for (const u of mine(g, 1)) if (u.rout && far(u, CAMP) > 5) go(g, [u], CAMP);
    const loose = foes.filter((u) => (T.bodies[u.body] ? T.bodies[u.body].state === 1 : u.body === 5 ? awake || T.drums : true));
    if (!T.drums) for (const u of loose) if (u.x + u.y - 2 * O > 88) { const [x, y] = (BODIES[u.body] || BARHA).at; g.cmdMove([u], O + x, O + y, false); } // before the drums nobody follows you into the pass
    if (!T.won) { const keen = loose.filter((u) => T.given || u.id % 3 === 0); hunt(g, keen, shade, T.given ? 30 : 9); hunt(g, loose.filter((u) => !keen.includes(u))); guard(g, foes.filter((u) => !loose.includes(u)), 12); }
    if (T.given && P) for (const u of loose) if (u.order && u.order.t === 'attack' && u.order.id === P.id && far(u, P) > 2.5) { u.order = null; u.path = null; } // nobody looks for him now

    // until the last act his guard brings Raja Man Singh back when he is pressed; then it keeps the worst from him until his army is spent
    const all = T.fresh === FRESH.length, guarded = !all || foes.length > Math.max(5, T.total * 0.42);
    if (man && !T.total && !man.fled && man.hp < man.maxHp * 0.6) { man.fled = true; man.away = true; say(g, 'His guard leads Raja Man Singh’s elephant back. He will come again, with fresh men.'); }
    if (man && man.away) { if (T.total) { man.away = man.fled = false; man.hp = man.maxHp; } else { const at = soldiers(g, 0).some((u) => far(u, CAMP) < 11) ? REAR : CAMP; if (far(man, at) > 5) go(g, [man], at); } } // led out of the fight: not left standing among the Maharana's men, where nobody could strike him
    if (man && T.total && !man.fled && guarded && man.hp < man.maxHp * 0.55) { man.hp = man.maxHp * 0.55; if (!T.shield) { T.shield = 1; say(g, 'His guard closes round Raja Man Singh’s elephant. Thin out his army first.'); } }
    if (T.shield === 1 && !guarded) { T.shield = 2; say(g, 'His guard is beaten. Now go for Raja Man Singh’s elephant!'); }
    if (all && !T.won && !had) { // the men of Mewar have not had one word: men who only stand there do not drive Man Singh off
      if (man && !man.away) { man.fled = false; man.hp = Math.max(man.hp, man.maxHp * 0.6); }
      if (g.time > T.last + 60 + (T.extra || 0) * 45) { T.extra = (T.extra || 0) + 1; for (const u of put(g, 'mughalhorse', 1, REAR.x, REAR.y, many(g, 10 + 4 * T.extra), 5)) u.body = 4; say(g, 'The men of Mewar only wait, and Raja Man Singh calls up more riders. Give the word, and charge!', true); ping(g, REAR); }
    } else if (((man && man.fled && !man.away) || (all && soldiers(g, 1).length < 4)) && !T.won) {
      T.won = g.time; say(g, 'Raja Man Singh turns his elephant. His army is leaving the field!');
      for (const u of mine(g, 1)) g.cmdMove([u], CAMP.x + g.rnd() * 5, CAMP.y + g.rnd() * 5, false);
    }
    if (T.won) for (const u of mine(g, 1)) if (!u.order || far(u, CAMP) < 6) leave(g, u);

    if (T.drums && !T.given && P && J && P.hp < P.maxHp * 0.5 && !T.offer) { T.offer = 1; say(g, 'The enemy follows the Maharana’s umbrella. Give it to the Jhala chief, and they will hunt him instead of the Maharana.', true); }
    if (T.given && !T.shown && !J) { T.shown = 1; say(g, 'They have closed round the Jhala chief under the umbrella. Do not waste it: ride for the pass!', true); }
    if (all && !T.way && !T.won && had && g.time > T.last + 20 && (g.time > T.last + 110 || foes.filter((u) => !u.lastHit).length < 3)) { // the Maharana does not go before the whole army has come and fought
       T.way = 1; say(g, 'If you cannot win, bring Maharana Pratap back through the pass. Mewar still needs him.'); }
    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; }
    else if (T.won && g.time > T.won + 8) { T.end = 'field'; g.over = 'victory'; }
    else if (T.way && !T.won && far(P, HOME) < 5) { T.end = 'pass'; g.over = 'victory'; }
  },
  acts(g) { // the button under the tasks
    const T = g.task, P = mine(g, 0, 'pratap')[0];
    return T.offer && !T.given && P && mine(g, 0, 'jhala')[0] ? [{ key: 'umbrella', label: 'Give the Jhala chief the umbrella' }] : [];
  },
  act(g, key) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], J = mine(g, 0, 'jhala')[0];
    if (key !== 'umbrella' || T.given || !P || !J) return;
    T.given = g.time; P.umbrella = false; J.umbrella = true; J.hp = Math.min(J.maxHp, J.hp + J.maxHp * 0.4);
    say(g, 'The Jhala chief rides off with the umbrella, and they follow him. Now take Maharana Pratap back through the pass.'); ping(g, HOME);
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], man = mine(g, 1, 'mansingh')[0], left = man && T.total ? Math.max(0, (man.hp / man.maxHp - 0.25) / 0.75) : T.won ? 0 : 1;
    const out = [T.won ? 'Raja Man Singh is leaving the field' : { text: T.drums ? 'Drive Raja Man Singh from the field' : T.beat ? T.firm ? 'A short rest. They will come again' : 'Gather in the pass: not all of them have run' : T.firm ? 'Break the Sayyids of Barha' : `Break their front: ${T.bodies.filter((b) => b.state === 2).length} of 3 groups`, bar: T.drums ? left : undefined, bad: true }];
    if (man && man.away && !T.won) out.push(T.drums ? 'His guard has led Raja Man Singh away. He will come back with the whole centre' : 'His guard has led Raja Man Singh away: break their front');
    if (T.next && !T.won) out.push('A short rest. They will come again');
    if (T.way && !T.won) out.push(`Or bring Maharana Pratap home through the pass${P ? `: ${Math.round(Math.max(0, far(P, HOME) - 5))} steps` : ''}`);
    out.push({ text: `Keep Maharana Pratap safe${health(P)}`, bar: P ? P.hp / P.maxHp : 0 });
    if (T.given) { const J = mine(g, 0, 'jhala')[0]; out.push(J ? `The Jhala chief has the umbrella${health(J)}` : 'The Jhala chief is wounded'); }
    return out;
  },

  truth: '<b>What happened on 18 June 1576:</b> the first charge shook the Mughal army badly, but the field remained with Raja Man Singh. When his rear guard came up with drums, the rumour ran that Padshah Akbar himself had arrived. Maharana Pratap was wounded, and got away. Mewar tells that a Jhala chief took the signs of the king, drew the enemy upon himself and died in his place. Ramshah Tomar fell there, and, it is said, Hakim Khan Sur too. Badayuni, who fought on the Mughal side, counts about 500 dead; other numbers differ. The victory brought little: the Raja did not pursue, the Maharana was not caught, and the Padshah kept Raja Man Singh away from court for a time. No writer of the time names the Maharana’s horse. That he was called Chetak and carried his wounded master to safety is told in later poems of Mewar. Some people today claim a victory for the Maharana. Most historians do not accept it.',
  ending(g) {
    const { won, lost } = { won: g.stats[1].lost, lost: g.stats[0].lost };
    if (g.over !== 'victory') return ['Maharana Pratap is wounded and carried away', 'His horse carried him off the yellow earth. Without him the army of Mewar went back into the hills.'];
    return g.task.end === 'pass' ? ['Maharana Pratap lives', `Raja Man Singh had the field, but not the Maharana. ${lost} men of Mewar were dead. The hills hid the others.`] : ['The charge has broken them', `The Maharana’s charge broke Raja Man Singh’s front and drove him from his place in the line. ${lost} of the Maharana’s men and ${won} of his lay on the plain of Khamnor.`];
  },
};

// ================================================================ Gogunda, summer 1576
const TOWN = { x0: 42, y0: 42, x1: 68, y1: 68 };
// The real basin of Gogunda, north up: docs/places/gogunda.md. Each road runs from the edge of the land to the gate, and on into the town
const ROADS = [['northern', 'n', [56, 50]], ['eastern', 'e', [60, 56]], ['western', 'w', [50, 56]]].map(([name, side, inn]) => ({ name, row: [...basin.road(name), inn], gate: [side, 12] }));
const GLADE = basin.marks.Glade;
const ORDER = [2, 0, 1, 2, 1, 0], GRAIN = { easy: 0.23, standard: 0.20, hard: 0.195 }, THROUGH = 8; // part of the store eaten in a second, in hundredths
// The town, docs/places/gogunda.md: two streets four tiles wide from gate to gate, houses in the north and beside the hall, and in the south-west a free square (44 to 53, 59 to 67) where the army of Man Singh stands.
const GOGUNDA = [
  ['house', 44, 44], ['house', 49, 44], ['house', 44, 49], ['storehouse', 49, 49], ['house', 60, 44], ['house', 65, 44], ['house', 65, 49], ['market', 60, 49], ['house', 65, 59], ['house', 59, 65], ['house', 64, 65],
  ['tower', 65, 62], ['tower', 65, 52], ['tower', 44, 58],
];

// An order from one road to another would lead along the wall of the town, before the garrison: the men take the hidden path round it instead. Who is sent to the town goes to the town
const round_ = (g, us) => {
  const C = spot(55, 55), R = 30; let told = false;
  for (const u of us) {
    const o = u.order; if (!o || o.t !== 'move') { u.by = null; continue; }
    let to = { x: o.x, y: o.y }, w = u.by && Math.hypot(o.x - u.by.x, o.y - u.by.y) < 0.6 ? u.by : null; if (w) { if (far(u, w) > 4) continue; to = w.to; } u.by = null;
    const dx = to.x - u.x, dy = to.y - u.y, L = dx * dx + dy * dy || 1, f = Math.max(0, Math.min(1, ((C.x - u.x) * dx + (C.y - u.y) * dy) / L)), past = Math.hypot(u.x + dx * f - C.x, u.y + dy * f - C.y);
    if (past > 21 || far(to, C) < 21 || far(u, C) < 17) { if (w) g.cmdMove([u], to.x, to.y, false); continue; }
    const a = Math.atan2(u.y - C.y, u.x - C.x), b = Math.atan2(to.y - C.y, to.x - C.x), d = Math.atan2(Math.sin(b - a), Math.cos(b - a)), at = a + Math.max(-0.7, Math.min(0.7, d));
    g.cmdMove([u], C.x + Math.cos(at) * R, C.y + Math.sin(at) * R, false); if (u.order) { u.by = { x: u.order.x, y: u.order.y, to }; told = true; }
  }
  return told;
};

export const gogunda = {
  names: NAMES, flags: FLAGS, weather: 'monsoon',
  village: { standard: { war: { tire: 400, camp: 0.16, least: 6, most: 18, more: 0.26 } }, camp: { hall: 'own', king: ['mansingh'], name: 'the hall of Gogunda, where Raja Man Singh sits' }, most: 80, comes: 'The first carts come', near: 'Dust far away on the roads: the first carts will soon set out.', here: 'The first carts are on their way to the town.', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['bhil'], stable: ['horseman', 'rajput'] } },
  land: basin.with({ woods: 'hills', starts: [GLADE, [55, 55]], roads: [...basin.roads, [[56, 42], [56, 56], [68, 56]], [[42, 56], [56, 56], [56, 63], [50, 64]]], sights: [['well', 57.5, 52.5], ['cart', 52.5, 46.4], ['cart', 62.4, 53.4], ['log1', 47.5, 53.5], ['haystack', 47.4, 66.4]], keep: () => true, trees: { slope: 0.5, plain: 0.045 } }),
  story: 'The field was lost, and strangers sat in the house of Maharana Pratap at Gogunda. They had closed the streets with carts and beams, for fear that he would come by night. Let them wait. There was little grain in the town, and every sack had to come over the hills. The Maharana knew each path, and the Bhils knew each tree. Do not attack the town. Take the roads away from it, and the army will have to leave.',
  hint: 'Gather, build and train soldiers in the glade first. Take the supply carts on the three roads. Do not go near the town with a small army.',

  setup(g) {
    begin(g, { grain: 100, n: 0, next: 28, through: 0, taken: 0, said: 0 });
    know(g, basin.open); const t = TOWN; fort(g, { x0: O + t.x0, y0: O + t.y0, x1: O + t.x1, y1: O + t.y1, gates: ROADS.map((r) => r.gate) });
    raise(g, 'town', 1, O + 59, O + 59); for (const [k, x, y] of GOGUNDA) raise(g, k, 1, O + x, O + y);
    const n = (k) => Math.round(k * Math.max(0.9, force(g)));
    station([...put(g, 'mughalhorse', 1, O + 55, O + 46, n(6), 3), ...put(g, 'matchlockman', 1, O + 48, O + 62, n(7), 4), ...put(g, 'swordsman', 1, O + 63, O + 55, n(6), 3), ...put(g, 'rajput', 1, O + 52, O + 55, n(5), 3)]);
    const X = O + GLADE[0], Y = O + GLADE[1]; put(g, 'pratap', 0, X, Y - 2); put(g, 'ranapunja', 0, X + 2, Y - 2);
    put(g, 'horseman', 0, X - 1, Y, 12, 4); put(g, 'bhil', 0, X + 3, Y, 8, 3); mapped(g);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Maharana Pratap'), say_ = (t, bad) => say(g, t, bad), carts = mine(g, 1, 'supplycart'), foes = soldiers(g, 1);
    if (!T.said && g.time > 4) { T.said = 1; say_('The hidden path crosses all three roads to the town. Wait at the crossings and take the carts there.'); }
    // a day passes in the town
    const dt = g.time - (T.at ?? g.time); T.at = g.time;
    if (!T.gone) T.grain = Math.max(0, T.grain - dt * (GRAIN[g.difficulty] || GRAIN.standard));
    if (T.said === 1 && T.grain < 50) { T.said = 2; say_('The men in the town are down to half their grain. Deserters say that nobody dares to go out for more.'); }

    // the next convoy: first the dust is seen, then it comes
    const road = ROADS[ORDER[T.n % ORDER.length]], from = spot(...road.row[0]);
    if (!T.gone && !T.warned && g.time > T.next - 18) { T.warned = 1; say_(`Dust over the hills: carts are coming on the ${road.name} road.`); ping(g, spot(...road.row[1])); }
    if (!T.gone && g.time > T.next) {
      const k = T.n++, pair = k > 3 && k % 2 ? 2 : 1, guards = Math.min(9, many(g, 2.6 + k * 0.36)); T.next = g.time + Math.max(43, 54 - k); T.warned = 0;
      for (let q = 0; q < pair; q++) {
        const [cart] = put(g, 'supplycart', 1, from.x, from.y + q * 2), [driver] = put(g, 'carter', 1, from.x + 1, from.y + q * 2 + 1);
        Object.assign(cart, { fled: true, road: ROADS.indexOf(road), leg: 1, driver: driver.id, dir: 1 }); driver.fled = true; driver.cart = cart.id;
        const kinds = k < 2 ? ['swordsman'] : k % 3 === 2 ? ['mughalhorse', 'mughalbow'] : ['swordsman', 'mughalhorse', k > 5 ? 'matchlockman' : 'swordsman'], own = q ? 1 : guards;
        for (let i = 0; i < own; i++) put(g, kinds[i % kinds.length], 1, from.x - 1 + (i % 3), from.y - 1 - Math.floor(i / 3)).forEach((u) => { u.cart = cart.id; });
      }
    }

    for (const c of carts) {
      if (c.left) { if (g.time > c.left) leave(g, c); continue; } // empty, by the side of the road
      const row = ROADS[c.road].row, aim = spot(...row[c.leg]), D = g.byId.get(c.driver), foe = near(g, 0, c, 4.5), own = foes.filter((u) => far(u, c) < 6.5);
      if (foe.length && !own.length && foe.some((u) => far(u, c) < 3)) { // yours: the driver runs, the oxen run off, and there is supper
        c.left = g.time + 45; g.cmdStop([c]); c.anim = 'idle'; T.taken++; g.events.push({ type: 'unhitch', x: c.x, y: c.y, dir: c.dir });
        if (D) { D.run = g.time + 9; g.cmdMove([D], c.x + (c.x - foe[0].x) * 3, c.y + (c.y - foe[0].y) * 3, false); }
        cheer(g, 0.3); const join = mine(g, 0, 'bhil').length < 14 ? put(g, 'bhil', 0, c.x + 2, c.y + 2, 2) : []; if (mine(g, 0, 'horseman').length < 12) put(g, 'horseman', 0, c.x - 2, c.y - 2, 1);
        say_(`The cart is ours. ${T.taken === 1 ? 'The oxen are unharmed. ' : ''}The men eat well${join.length ? ', and new men join them' : ''}.`);
        continue;
      }
      if (far(c, aim) < 1.6 && ++c.leg >= row.length) {
        T.through++; T.grain = Math.min(100, T.grain + 9); leave(g, c); if (D) leave(g, D);
        say_(`A cart has reached the town: ${T.through} of ${THROUGH}. ${THROUGH - T.through <= 2 ? 'It must not happen again!' : ''}`, true); continue;
      }
      if (foe.length) { if (c.order) g.cmdStop([c]); } else if (!c.order) { const to = spot(...row[c.leg]); g.cmdMove([c], to.x, to.y, false); }
      if (D && !D.run && far(D, c) > 1.8) go(g, [D], c);
    }
    for (const d of mine(g, 1, 'carter')) if ((d.run && g.time > d.run) || (!d.run && !g.byId.get(d.cart))) leave(g, d);
    // the guards keep beside their cart; when it is gone they make for the town, or fight on
    for (const u of foes) if (u.cart) {
      const c = g.byId.get(u.cart);
      if (c && !c.dead && !c.left) { if ((!u.order || u.order.t === 'move') && far(u, c) > 3.2) { const to = spot(...ROADS[c.road].row[c.leg]), L = Math.max(1, far(c, to)); g.cmdMove([u], c.x + ((to.x - c.x) / L) * 1.8, c.y + ((to.y - c.y) / L) * 1.8, false); } } else if (!u.order) { if (far(u, spot(55, 55)) < 8) leave(g, u); else g.cmdMove([u], O + 55, O + 55, true); }
    }
    if (!T.gone && round_(g, soldiers(g, 0)) && !T.round) { T.round = 1; say_('They take the hidden path round the town, out of sight of the walls.'); }
    guard(g, foes, 13);
    if (!T.close && P && near(g, 0, spot(55, 55), 18).length) { T.close = 1; say_('Too close! The town is full of soldiers and has towers. Stay among the trees.', true); }
    const storm = T.gone ? 0 : near(g, 0, spot(55, 55), 14.5).length; T.storm = storm > 5 ? (T.storm || 0) + dt : 0; // whoever attacks the town has the whole army of Raja Man Singh against him, not only the watch at the gates
    if (T.storm > 5 && g.time > (T.sally || 0) && foes.length < 110) { if (!T.sally) say_('The gates open, and the whole army of Raja Man Singh comes out of the streets. Away from the town!', true); T.sally = g.time + 11; const n = many(g, 9); station([...put(g, 'rajput', 1, O + 55, O + 53, n, 4), ...put(g, 'mughalhorse', 1, O + 56, O + 57, n, 4), ...put(g, 'matchlockman', 1, O + 53, O + 55, Math.round(n * 0.6), 4)]); }

    if (!T.gone && T.grain <= 0) { T.gone = g.time; say_('Their store is empty. The gates open, and the army marches off along the northern road!'); for (const u of mine(g, 1)) { u.post = null; u.cart = 0; u.fled = true; } }
    if (T.gone) for (const u of mine(g, 1)) { const out = spot(...ROADS[0].row[1]); if (far(u, out) < 5) leave(g, u); else go(g, [u], out); }
    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.through >= THROUGH) { T.end = 'fed'; g.over = 'defeat'; } else if (T.gone && g.time > T.gone + 12) g.over = 'victory';
  },

  rings(g) { return g.task.gone ? [] : ROADS.map((q) => ({ ...spot(...q.row[Math.floor(q.row.length / 2)]), r: 4, name: `${q.name[0].toUpperCase()}${q.name.slice(1)} road` })); }, // the three roads the carts come on
  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], road = ROADS[ORDER[T.n % ORDER.length]], on = [...new Set(mine(g, 1, 'supplycart').filter((c) => !c.left).map((c) => ROADS[c.road].name))];
    if (T.gone) return ['The army is leaving Gogunda'];
    return [
      { text: `Grain left in the town: ${Math.ceil(T.grain)}%`, bar: T.grain / 100, bad: true },
      on.length ? `Carts now on: ${on.join(', ')} road` : `Next cart: ${road.name} road, ${clock(Math.max(0, T.next - g.time))}`,
      `Got through: ${T.through} of ${THROUGH}. Taken: ${T.taken}`,
      `Keep Maharana Pratap safe${health(P)}`,
    ];
  },

  truth: '<b>What happened in the summer of 1576:</b> Raja Man Singh took Gogunda within a week of the battle at Haldighati. His army was the winner, and yet it sat behind barriers and had too little grain, because the roads were not safe. So we are told by later writers, who quote Badayuni, a man of that army. It soon left, and Maharana Pratap returned; the usual date is July 1576, but it is poorly recorded. In October Padshah Akbar set out for Mewar himself with a much larger army. Gogunda, Udaipur and Kumbhalgarh passed into Mughal hands for a time, and the Maharana went deeper into the hills. From now on he avoided big battles.',
  ending(g) {
    if (g.over === 'victory') return ['Gogunda is free again', `They held every street and had nothing to eat. The Maharana’s men took ${g.task.taken} carts and never touched the wall.`];
    return g.task.end === 'fed' ? ['The town is fed', 'Eight carts had come through. With full stores the army could stay as long as it liked.'] : ['Maharana Pratap is wounded and carried away', 'His men carried him away through the trees. Without him, nobody held the roads.'];
  },
};

// ================================================================ Mohi, 1577
const POST = { x0: 28, y0: 28, x1: 43, y1: 43 }, HEART = spot(36, 36), AWAY = spot(...moor.road('north-eastern').at(-1)); // the real plain between the hills of Rajnagar and the Banas, north up: docs/places/mohi.md
const LAIR = moor.marks.Lair, COLUMNS = [[42, 17], [33, 16], [24, 20], [54, 27]], EVERY = 78, LATE = 420; // seconds between the columns
const RIDES = [[[26, 52], [30, 58], [38, 56], [33, 51]], [[20, 40], [23, 45], [20, 48], [16, 43]], [[52, 48], [58, 46], [56, 56], [50, 56]]]; // where the patrols go

export const mohi = {
  names: NAMES, flags: FLAGS, weather: 'fair',
  village: { camp: { king: ['mujahidbeg'], name: 'the camp of Mujahid Beg' }, most: 80, comes: 'The first column makes ready', near: 'Horns on the plain. The first column is making ready.', here: 'The first column is making ready to march.', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['bhil'], stable: ['horseman', 'rajput'] } },
  land: moor.with({ woods: 'hills', starts: [LAIR, [36, 36]], soil: [1.02, 0.97, 0.9], trees: { plain: 0.05 }, keep: (x, y) => Math.hypot(x - 36, y - 36) < 15 || off(x, y, moor.road('north-eastern')) < 5 || Math.hypot(x - LAIR[0], y - LAIR[1]) < 9 }),
  story: 'Padshah Akbar himself had come to look for Maharana Pratap, and he did not find him. He went on, for his empire was large. Now the armies that he had left in Mewar were called away too, one column after another. Three thousand horsemen stayed behind at Mohi to guard the plain, under an officer named Mujahid Beg. If the Maharana struck while the columns were near, they would turn round. If he waited too long, Mohi would have walls. Choose the hour well.',
  hint: 'Gather, build and train soldiers first. Stay hidden and count the columns. When the last one has gone, strike Mohi.',

  setup(g) {
    begin(g, { left: 0, next: EVERY, alarm: 0, burn: 0, said: 0, wall: [] });
    know(g, moor.open); clear(g, (e) => Math.hypot(e.x - O - LAIR[0], e.y - O - LAIR[1]) < 6 || COLUMNS.some(([x, y]) => Math.hypot(e.x - O - x, e.y - O - y) < 4)); const t = POST; clear(g, (e) => Math.hypot(e.x - HEART.x, e.y - HEART.y) < 14);
    // half the stockade stands; the rest is built while you wait. The gap in the middle of the south side stays for the gate
    const ring = [];
    for (let k = t.x0; k <= t.x1; k++) ring.push([k, t.y0]); for (let k = t.y0 + 1; k <= t.y1; k++) ring.push([t.x1, k]); for (let k = t.x1 - 1; k >= t.x0; k--) ring.push([k, t.y1]); for (let k = t.y1 - 1; k > t.y0; k--) ring.push([t.x0, k]);
    const gate = (x, y) => (x > 33 && x < 38 && (y === t.y1 || y === t.y0));
    ring.forEach(([x, y], k) => { if (gate(x, y)) return; if (k < 34) { if (g.canPlace(1, 'wall', O + x, O + y, true)) g.addBuilding('wall', 1, O + x, O + y, true); } else g.task.wall.push([O + x, O + y]); });
    g.addBuilding('gate_x', 1, O + 34, O + t.y0, true); g.task.todo = g.task.wall.length;
    raise(g, 'stable', 1, O + 30, O + 30); raise(g, 'barracks', 1, O + 38, O + 30); raise(g, 'house', 1, O + 40, O + 36); raise(g, 'house', 1, O + 40, O + 39); raise(g, 'storehouse', 1, O + 30, O + 39);
    for (const [x, y] of [[30, 35], [24, 30], [24, 34], [21, 32]]) calm(raise(g, 'house', 1, O + x, O + y)); // the people of the village, one house inside the stockade and three before it: nobody attacks them
    g.task.fire = beacon(g, 36, 35).id;
    const all = (list) => list.flatMap(([type, x, y, n]) => put(g, type, 1, O + x, O + y, type === 'mujahidbeg' ? 1 : many(g, n), 3));
    for (const u of station(all([['mujahidbeg', 36, 38, 1], ['mughalhorse', 33, 36, g.difficulty === 'hard' ? 7 : 9], ['mughalbow', 38, 38, 5], ['swordsman', 35, 41, g.difficulty === 'hard' ? 6 : 7], ['matchlockman', 33, 33, 6]]))) u.at = 'post';
    COLUMNS.forEach(([x, y], k) => { for (const u of station(all([['elephant', x, y, 1], ['mughalhorse', x - 1, y + 2, 4], ['matchlockman', x + 2, y - 2, 3], ['rajput', x + 2, y + 2, 2]]))) u.column = k; });
    RIDES.forEach((r, k) => { for (const u of all([['mughalhorse', ...r[0], 2], ['mughalbow', r[0][0] + 1, r[0][1] + 1, 2]])) { u.ride = k; u.leg = 1; } });
    put(g, 'pratap', 0, O + LAIR[0], O + LAIR[1]); put(g, 'rajput', 0, O + LAIR[0] - 2, O + LAIR[1], 8, 3); put(g, 'horseman', 0, O + LAIR[0] + 2, O + LAIR[1] + 1, 7, 3);
    put(g, 'bhil', 0, O + LAIR[0], O + LAIR[1] + 3, 8, 4); put(g, 'swordsman', 0, O + LAIR[0] + 1, O + LAIR[1] - 3, 7, 3); mapped(g);
    if (g.difficulty === 'standard') for (const u of soldiers(g, 0)) u.hp = u.maxHp = Math.round(u.maxHp * 1.2);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Maharana Pratap'), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time;
    const cols = foes.filter((u) => u.column !== undefined), post = foes.filter((u) => u.at === 'post'), beg = mine(g, 1, 'mujahidbeg')[0], fire = g.byId.get(T.fire);
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Four armies stand on the plain. Hide until they have gone. Small patrols you may catch, if no army is near.'); }
    // the columns leave one after another
    if (T.left < 4 && g.time > T.next) { T.next = g.time + EVERY; T.left++; say(g, T.left < 4 ? `Column ${T.left} of 4 marches off to the north-east.` : 'The last column is leaving. Let it get out of hearing.'); }
    for (const u of cols) if (u.column < T.left && !fire.lit) { u.post = null; if (far(u, AWAY) < 5) leave(g, u); else if (!u.order || u.order.t === 'move') go(g, [u], AWAY); }
    if (T.left === 4 && !cols.length && !T.free) { T.free = g.time; say(g, 'They are gone. Nobody will hear Mohi now. Strike, before the stockade is closed and a new army comes!'); ping(g, HEART); }
    const come = T.early ? cols : fire.lit ? cols.filter((u) => far(u, HEART) < 24 && near(g, 0, u, 20).length) : []; hunt(g, come); guard(g, cols.filter((u) => !come.includes(u)), 11); // the columns that are still here come to help
    guard(g, post, 14);
    // the patrols ride their rounds
    for (const u of foes) if (u.ride !== undefined && !u.order) { const r = RIDES[u.ride], to = spot(...r[u.leg % r.length]); if (far(u, to) < 3) u.leg++; g.cmdMove([u], ...Object.values(spot(...r[u.leg % r.length])), true); }
    RIDES.forEach((r, k) => { // a patrol that is caught leaves its horses
      if ((T.caught ||= []).includes(k) || foes.some((u) => u.ride === k)) return; T.caught.push(k); cheer(g, 0.4);
      if (P) put(g, 'horseman', 0, P.x + 1, P.y + 1, 3); say(g, `A patrol is caught: ${T.caught.length} of ${RIDES.length}. Three of our men ride its horses now. Mohi knows nothing.`);
    });
    // the stockade grows
    if (T.wall.length && g.time > 150 + (T.todo - T.wall.length) * 13) {
      const [x, y] = T.wall.shift();
      if (g.canPlace(1, 'wall', x, y, true)) { let on = false; g.forUnitsNear(x + 0.5, y + 0.5, 1.2, (u) => { if (!u.dead && Math.floor(u.x) === x && Math.floor(u.y) === y) on = true; }); if (on && (T.skip = (T.skip || 0) + 1) < 40) T.wall.push([x, y]); else g.addBuilding('wall', 1, x, y, true); }
      if (!T.wall.length) { if (g.canPlace(1, 'gate_x', O + 34, O + POST.y1, true)) g.addBuilding('gate_x', 1, O + 34, O + POST.y1, true); raise(g, 'tower', 1, O + 31, O + 40); say(g, 'The stockade of Mohi is closed. You will have to break it now.', true); }
    }
    // the alarm fire: lit when the post is attacked, or men are killed where the others can hear it
    const heard = foes.some((u) => u.lastHit && g.time - u.lastHit < 2 && far(u, HEART) < 26 && (u.at === 'post' || u.column !== undefined || far(u, HEART) < 14 || cols.some((c) => far(c, u) < 13)));
    if (heard && !T.fled) T.stir = (T.stir || 0) + dt; else if (!heard) T.stir = 0;
    if (heard && !fire.lit && T.stir > 3 && post.length > 2) { fire.lit = true; say(g, cols.length ? 'The alarm fire of Mohi is burning, and a column is still near. Get away, before it turns round!' : 'The alarm fire is burning, but nobody is left to see it.', !!cols.length); ping(g, fire); }
    if (heard) T.loud = g.time;
    if (T.down && !post.length && cols.length && !T.early) { T.early = 1; fire.lit = true; ping(g, fire); say(g, 'Mohi has fallen, but the columns are still near. They have seen the fire, and they turn round!', true);
      if (g.difficulty === 'easy') for (const k of new Set(cols.map((u) => u.column))) { const c = cols.find((u) => u.column === k); for (const [type, n] of [['mughalhorse', 8], ['rajput', 5]]) for (const u of put(g, type, 1, c.x, c.y, n, 4)) u.column = k; } // the rest of the column comes too: on Easy its head alone was beaten by the army of a village
    }
    if (fire.lit && !(T.early && cols.length) && (g.time - (T.loud || 0) > 25 || !post.length)) fire.lit = false;
    if (fire.lit && cols.length) T.alarm = Math.min(1, T.alarm + dt / ({ easy: 75, hard: 45 }[g.difficulty] || 60));

    else if (T.alarm > 0) T.alarm = Math.max(0, T.alarm - dt / 200);
    if (!beg && !T.down) { T.down = 1; say(g, 'Mujahid Beg is beaten. Drive the last of them out of the stockade.'); }
    if (T.down && post.length && post.length <= 3) for (const u of post) { u.at = ''; u.post = null; u.fled = true; u.off = 1; } // they give it up
    for (const u of mine(g, 1)) if (u.off) { if (far(u, AWAY) < 5 || g.time - (T.offAt ||= g.time) > 14) leave(g, u); else go(g, [u], AWAY); }
    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.alarm >= 1) { T.end = 'back'; g.over = 'defeat'; } else if ((T.free && g.time > T.free + LATE) || soldiers(g, 0).length < 4) { T.end = 'late'; g.over = 'defeat'; } else if (T.down && !post.length && !cols.length) g.over = 'victory'; // not while an army that can turn round is still near
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], beg = mine(g, 1, 'mujahidbeg')[0], near_ = soldiers(g, 1).some((u) => u.column !== undefined), done = 1 - T.wall.length / T.todo, men = soldiers(g, 1).filter((u) => u.at === 'post').length;
    const out = [T.early && !T.free ? 'You struck too early. Beat the columns before all of them are here' : T.free ? (beg ? `Defeat Mujahid Beg${health(beg)}` : `Clear the stockade: ${men} left`) : T.left < 4 ? `Wait. Columns gone: ${T.left} of 4. Next in ${clock(Math.max(0, T.next - g.time))}` : 'Wait until the last column is out of sight'];
    if (!T.free) out.push(`Catch patrols far from the others: ${(T.caught || []).length} of ${RIDES.length}`);
    if (T.alarm > 0 && near_) out.push({ text: 'The column hears the alarm', bar: T.alarm, bad: true });
    if (T.free) out.push({ text: `A new army is on the road: ${clock(Math.max(0, T.free + LATE - g.time))}`, bar: (g.time - T.free) / LATE, bad: true });
    out.push({ text: T.wall.length ? 'Their stockade' : 'Their stockade is closed', bar: 0.5 + done / 2, bad: true }, `Keep Maharana Pratap safe${health(P)}`);
    return out;
  },
  risks: (g) => { const T = g.task; return [T.alarm > 0 && { text: `Alarm ${Math.round(T.alarm * 100)}%`, bad: true }, alive('Maharana Pratap', mine(g, 0, 'pratap')[0]), T.free && until('New army', T.free + LATE - g.time), atLeast(soldiers(g, 0).length, 4, true)]; },

  truth: '<b>What happened at Mohi:</b> in October 1576 Padshah Akbar came to Mewar himself, and on his way he left officers with 3,000 horsemen at Mohi. While other armies stood near, nothing happened. When Raja Man Singh and his colleagues had been withdrawn, Maharana Pratap’s men attacked, and Mujahid Beg was killed. One history of Mewar says that the place was taken in September 1577. We found no second account, and nobody tells how many fell. It did not free Mewar: that same autumn the Padshah sent Shahbaz Khan, one of his most stubborn generals. But the pattern was now clear to both sides. The emperor’s army could take any place in Mewar, and could not keep it once it left.',
  ending(g) {
    if (g.over === 'victory') return ['Mohi is empty', 'When they heard of it, the Maharana was back in the hills. The emperor ruled only where his army stood.'];
    if (g.task.end === 'late') return ['Mohi holds out', 'Too few men were left, or it had taken too long. A new army was coming, and the Maharana went back to the hills.'];
    return g.task.end === 'back' ? ['The column has turned round', 'The attack came too early. The plain was full of horsemen, and there was nowhere to hide on it.'] : ['Maharana Pratap is wounded and carried away', 'His horse carried him out of the fight. The attack was over.'];
  },
};

// ================================================================ Dewair, autumn 1582
// The real Naal, the valley that climbs from the foot of the hills to the village of Dewair on the edge of Mewar, north up: docs/places/dewair.md
const START = naal.marks.Start, EDGE = naal.marks.Edge, POSTS = ['Post 1', 'Post 2', 'Post 3', 'Dewair'].map((k) => naal.marks[k]), LINKS = [naal.road('to 2'), naal.road('to 3'), [...naal.road('to 4'), ...naal.road('up')]]; // the way from one to the next
const HOLD = [{ swordsman: 5, mughalbow: 3, mughalhorse: 3 }, { swordsman: 6, mughalhorse: 5, matchlockman: 4 }, { swordsman: 7, mughalhorse: 7, matchlockman: 3, mughalbow: 3 }, { swordsman: 8, mughalhorse: 7, matchlockman: 5, elephant: 1 }];
const LIGHT = { easy: 13, standard: 10, hard: 8 }, DUSK = 470, IDLE = 900, TROOPS = [4, 6, 8, 9, 9], GAP = 75; // seconds to get a beacon to burn; seconds the last post must be held; seconds until the valley knows of them, if no post falls; the troops from the plain, and the seconds between them

export const dewair = {
  names: NAMES, flags: FLAGS, weather: 'haze',
  village: { camp: { name: 'the main camp of the posts' }, guard: 0.55, most: 85, comes: 'The time for the attack comes', near: 'The scouts are back: the first post sleeps. One minute more.', here: 'The scouts are back, and the first post is asleep. It is time.', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['bhil'], stable: ['horseman', 'rajput'] } },
  land: naal.with({ woods: 'hills', starts: [START, EDGE], keep: () => true, trees: { edge: 0.24, hill: 0.24, forest: 0.42 }, grow: groves(naal) }),
  story: 'For four years they had hunted Maharana Pratap. Now Padshah Akbar’s eyes were on Bengal and the Punjab, and his posts in Mewar were far from help. Bhamashah had opened his treasure, and there was an army again. At Dewair the road ran through a long valley, with post after post, and at each a beacon, an alarm fire, to call for help. The Maharana’s son, Prince Amar Singh, rode beside him. Go quickly from one to the next. Let nobody light the fires.',
  hint: 'Gather, build and train soldiers first. Take the four posts. Send riders to each beacon first, so that nobody can light it.',

  setup(g) {
    begin(g, { posts: POSTS.map(() => ({ n: 0, alert: 0, light: 0 })), at: 0, freed: 0, said: 0 });
    know(g, naal.open);
    POSTS.forEach(([x, y], k) => {
      const b = beacon(g, x + (k === 1 ? 3 : k === 3 ? 2 : 4), y - (k === 1 ? -3 : 3)); b.beacon = k; g.task.posts[k].fire = b.id;
      raise(g, 'house', 1, O + Math.round(x) - 4, O + Math.round(y) - 4); if (k) raise(g, 'tower', 1, O + Math.round(x) - (k === 2 ? 0 : 3), O + Math.round(y) + 3); if (k === 3) { raise(g, 'barracks', 1, O + Math.round(x) + 3, O + Math.round(y) + 1); raise(g, 'stable', 1, O + Math.round(x) - 1, O + Math.round(y) - 7); for (const [i, j] of [[6, -5], [9, -3], [10, 1], [8, 5], [6, -10]]) calm(raise(g, 'house', 1, O + Math.round(x) + i, O + Math.round(y) + j)); } // the village of Dewair, on the far side of the post
      man(g, k, 1); if (k === 3) { const c = station(put(g, 'dewaircommander', 1, O + x + 1, O + y + 2))[0], u = mine(g, 1).find((u) => u.at === 3 && u !== c); c.at = 3; if (u) { c.hp = c.maxHp = u.maxHp; leave(g, u); } } // he takes the place of one of his men and is no stronger than he, so that the post stays as it was
    });
    const [x, y] = START.map((v) => v + O - 1);
    put(g, 'pratap', 0, x + 2, y - 1); put(g, 'amarsingh', 0, x + 3, y + 1); put(g, 'rajput', 0, x, y - 1, 7, 3); put(g, 'horseman', 0, x + 1, y + 2, 6, 3); put(g, 'bhil', 0, x - 1, y, 8, 3); put(g, 'swordsman', 0, x + 4, y, 6, 3); if (g.difficulty === 'hard') for (const u of mine(g, 0)) if (u.def.hero) u.hp = u.maxHp = Math.round(u.maxHp * 1.6); mapped(g);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Maharana Pratap'), A = hero(g, 'amarsingh', 'Prince Amar Singh'), foes = soldiers(g, 1), dt = g.time - (T.now ?? g.time); T.now = g.time;
    among(g, P, 'Maharana Pratap'); among(g, A, 'Prince Amar Singh');
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'The first post is asleep. Put riders beside its beacon, the alarm fire, and nobody can light it.'); }
    T.posts.forEach((p, k) => {
      if (p.taken) return;
      const at = spot(...POSTS[k]), men = foes.filter((u) => u.at === k), fire = g.byId.get(p.fire);
      if (!p.alert && men.some((u) => u.lastHit || (u.order && u.order.t === 'attack'))) { p.alert = g.time; if (!fire.lit) say(g, `Post ${k + 1} is awake. A man runs to the beacon!`, true); }
      if (p.alert && !fire.lit) { // somebody runs to the fire, unless your men stand there
        const held = near(g, 0, fire, 3.4).length > 0, runner = men.filter((u) => !u.def.hero && u.def.cls !== 'elephant').sort((a, b) => far(a, fire) - far(b, fire))[0];
        if (held) p.light = Math.max(0, p.light - dt * 2);
        else if (runner) {
          if (far(runner, fire) < 2.2) { p.light += dt; g.cmdStop([runner]); runner.anim = 'idle'; } else go(g, [runner], { x: fire.x + 1, y: fire.y + 1 });
          if (p.light >= (LIGHT[g.difficulty] || 10)) { fire.lit = true; p.call = g.time + 6; ping(g, fire); say(g, k < 3 ? `The beacon of post ${k + 1} is burning! The next post will call in more men.` : 'The last beacon is burning, and help is coming down the valley!', true); }
        }
        if (!p.rider && k < 3 && g.time > p.alert + 22 && men.length > 2) { // and later one rides to tell them
          const u = men.filter((q) => q.def.cls === 'cav').sort((a, b) => far(b, P || at) - far(a, P || at))[0];
          p.rider = 1; if (u) { u.at = -1; u.post = null; u.news = k + 1; u.leg = 0; g.cmdStop([u]); say(g, 'A rider breaks away to warn the next post. Catch him!', true); }
        }
      }
      if (p.call && g.time > p.call) { p.call = 0; warn(g, k + 1); }
      guard(g, men.filter((u) => !u.order || u.order.t !== 'move'), 15);
      // those who are left lay down their arms, the sooner the more have been let go before
      if (p.alert && men.length && men.length <= p.n * (0.3 + 0.08 * T.freed)) {
        T.freed++; for (const u of men) { u.fled = true; u.home = g.time + 10; g.cmdStop([u]); }
        say(g, T.freed === 1 ? 'They lay down their arms. Let them go home: the others will hear of it, and give up sooner.' : `${men.length === 1 ? 'One man lays' : `${men.length} men lay`} down their arms and may go home.`); men.length = 0;
      }
      if (p.alert && !men.length) {
        p.taken = T.mark = g.time; T.late = 0; T.at = T.posts.filter((q) => q.taken).length; cheer(g, 0.5); put(g, 'rajput', 0, at.x, at.y, T.at < 4 ? 3 : 6); /* men of the valley */ p.call = 0; if (!fire.lit) T.quiet = (T.quiet || 0) + 1;
        for (const b of g.active) if (b.kind === 'building' && b.owner === 1 && !b.dead && b.def.atk && far(b, at) < 12) g.kill(b); // they pull the tower down
        if (T.at < 4) say(g, `Post ${k + 1} is taken${fire.lit ? '' : ', and no fire was lit'}. Three riders of the valley join us. On to the next!`);
      }
    });
    // Up to four riders beside a beacon that does not burn stay there when Army is pressed. Whoever is sent elsewhere is free again.
    for (const u of soldiers(g, 0)) if (u.beside !== undefined) { const p = T.posts[u.beside], f = g.byId.get(p.fire); if (p.taken || f.lit || far(u, f) > 5) { delete u.beside; delete u.keeps; } }
    T.posts.forEach((p, k) => {
      const f = g.byId.get(p.fire); if (p.taken || f.lit) return; let n = soldiers(g, 0).filter((u) => u.beside === k).length;
      for (const u of near(g, 0, f, 3.4)) if (n < 4 && !u.order && !u.keeps && !u.def.hero && u.def.cls === 'cav') { u.beside = k; u.keeps = 1; if (!n++ && !T.stay) { T.stay = 1; say(g, 'The riders beside the beacon stay there, also when Army is pressed. Nobody can light it now.'); } }
    });
    for (const u of mine(g, 1)) {
      if (u.fled && !u.home && u.type === 'dewaircommander') { u.home = g.time + 12; say(g, 'Their commander is wounded. He leaves the post.'); }
      if (u.home) { if (g.time > u.home) leave(g, u); else if (!u.order) { g.cmdMove([u], O + EDGE[0], O + EDGE[1], false); } }
      if (u.news && !u.dead) { const way = [...LINKS[u.news - 1], POSTS[u.news]], to = spot(...way[u.leg]); if (far(u, to) < 5 && ++u.leg >= way.length) { u.at = u.news; station([u]); u.news = 0; warn(g, u.at); } else if (!u.order || u.order.t === 'attack') go(g, [u], spot(...way[Math.min(u.leg, way.length - 1)])); }
    }
    hunt(g, foes.filter((u) => u.at === 4));
    if (!T.friends && (T.at || g.time > 200)) { // the new army
      T.friends = 1; const [x, y] = START; const came = [...put(g, 'bhamashah', 0, O + x + 2, O + y - 2), ...put(g, 'swordsman', 0, O + x + 2, O + y, 5, 3), ...put(g, 'horseman', 0, O + x + 1, O + y - 1, 4, 2)];
      const to = P || A; if (to) g.cmdMove(came, to.x, to.y, true); say(g, 'Bhamashah is here with the company that his treasure has raised.');
    }
    if (!T.hold && g.time > (T.mark || 0) + IDLE - 150 && !T.late) { T.late = 1; say(g, 'Shepherds have seen the men of Mewar, and the news is on its way. In two and a half minutes the whole valley knows. Go to the next post now!', true); }
    const free = () => { for (const u of soldiers(g, 0)) if (u.beside !== undefined) { delete u.beside; delete u.keeps; } }; // the war for the camps knows no beacons
    if (!T.hold && g.time > (T.mark || 0) + IDLE) { T.end = 'late'; g.over = 'defeat'; free(); return; }
    mend(g); wounded(g);
    for (const u of soldiers(g, 0)) if (u.hp < u.maxHp && !u.def.hero && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.006); // whoever is left alone for a while gets his breath back
    // the last act: horsemen from the plain, the more of them the more fires they have seen
    if (T.at === 4 && !T.hold) { T.hold = g.time + DUSK; T.lit = T.posts.filter((p) => g.byId.get(p.fire).lit).length; T.wave = 0; say(g, T.lit ? `All four posts are taken, but ${T.lit === 1 ? 'one fire was' : `${T.lit} fires were`} seen. Horsemen are coming. Hold the last post until evening!` : 'All four posts are taken, and nobody saw a fire. Few enemies come. Hold the last post until evening!'); }
    if (T.hold && T.wave < TROOPS.length && g.time > T.hold - DUSK + 40 + T.wave * GAP) {
      const [x, y] = EDGE, n = TROOPS[T.wave] + T.lit, last = ++T.wave === TROOPS.length; ping(g, spot(x, y)); if (last) for (const u of put(g, 'elephant', 1, O + x, O + y, 1)) u.at = 4;
      if (T.wave > 2) { const [i, j] = POSTS[3]; put(g, 'rajput', 0, O + i, O + j, 4, 2); cheer(g, 0.2); }
      say(g, last ? 'The last troop from the plain, and an elephant with it. Beat them, and the valley is free!' : T.wave > 2 ? `Troop ${T.wave} is coming from the plain. More men of the valley stand with us now.` : `Troop ${T.wave} is coming from the plain!`, true);
      for (const [type, share] of [['mughalhorse', 0.6], ['mughalbow', 0.4]]) for (const u of put(g, type, 1, O + x, O + y, many(g, n * share), 3)) u.at = 4;
    }
    if (!P || !A) { T.end = P ? 'prince' : 'fallen'; g.over = 'defeat'; } else if (T.hold && T.wave === TROOPS.length && (!soldiers(g, 1).some((u) => u.at === 4) || (g.time > T.hold && !foes.some((u) => u.at === 4 && !u.lastHit && g.time < T.hold + 60) && near(g, 0, spot(...POSTS[3]), 14).length))) g.over = 'victory';
    if (g.over) free();
  },

  rings(g) { // the beacon to be reached next, and a rider who carries the warning
    const T = g.task, q = T.posts.find((p) => !p.taken), b = q && g.byId.get(q.fire), r = soldiers(g, 1).find((u) => u.news);
    const last = spot(...POSTS[3]); return [...(T.hold ? [{ x: last.x, y: last.y, r: 8, name: 'The last post' }] : []), ...(b && !T.hold ? [{ x: b.x, y: b.y, r: 3, bad: true, name: 'Beacon' }] : []), ...(r ? [{ x: r.x, y: r.y, r: 2, bad: true, name: 'Rider' }] : [])];
  },

  tasks(g) {
    const T = g.task, k = T.posts.findIndex((p) => !p.taken), p = T.posts[k], foes = soldiers(g, 1), rider = foes.some((u) => u.news), out = [{ text: `Posts taken: ${T.at} of 4`, bar: T.at / 4 }];
    if (T.hold) { out.length = 0; out.push({ text: `Hold the last post until evening: ${clock(Math.max(0, T.hold - g.time))}`, bar: 1 - (T.hold - g.time) / DUSK }, `Troops from the plain: ${T.wave} of ${TROOPS.length} have come`); }
    if (T.late && !T.hold) out.unshift({ text: `The whole valley is warned in ${clock(Math.max(0, (T.mark || 0) + IDLE - g.time))}`, bad: true });
    if (p && !T.hold) out.unshift(`Take post ${k + 1}. Send riders to its beacon first`);
    if (rider) out.unshift('Catch the rider before he warns the next post');
    const lit = T.posts.findIndex((q, n) => !q.taken && q.light > 0 && !g.byId.get(q.fire).lit);
    if (lit >= 0) out.unshift({ text: `They are lighting the beacon of post ${lit + 1}`, bar: T.posts[lit].light / (LIGHT[g.difficulty] || 10), bad: true });
    else if (p) out.push(`Post ${k + 1}: ${g.byId.get(p.fire).lit ? 'the beacon burns' : p.warned ? 'warned, and stronger' : p.alert ? 'awake' : 'asleep'}`);
    out.push(`Keep Maharana Pratap${health(mine(g, 0, 'pratap')[0])} and Prince Amar Singh${health(mine(g, 0, 'amarsingh')[0])} safe`);
    return out;
  },
  risks: (g) => [alive('Maharana Pratap', mine(g, 0, 'pratap')[0]), alive('Prince Amar Singh', mine(g, 0, 'amarsingh')[0])],

  truth: '<b>What happened at Dewair:</b> we know little. By the accounts we have, all from Mewar’s side or later, Maharana Pratap’s men stormed the Mughal post at the pass of Dewair in the autumn of 1582, and many other posts were then given up. Some put it a year later. Tradition gives Prince Amar Singh the deed of the day, a spear thrust that went through the Mughal commander. But the same deed is told of a battle at the same place in 1606, and one of the two stories has probably borrowed from the other. Tradition also gives great numbers of dead and prisoners. They cannot be trusted. What is certain is the end: by the time he died in 1597, the Maharana had most of Mewar back, but neither Chittor nor Mandalgarh.',
  ending(g) {
    if (g.over === 'victory') return ['The valley is free', g.task.quiet >= 4 ? 'Four posts, and not one fire was lit. The soldiers in the other forts heard of it, and packed.' : 'Four posts had fallen, one after another. The soldiers in the other forts heard of it, and packed.'];
    if (g.task.end === 'late') return ['The valley was warned', 'The men of Mewar had waited too long at the edge of the forest. Fires burned on every hill, and the posts of Dewair were ready.'];
    return g.task.end === 'prince' ? ['Prince Amar Singh is wounded and carried away', 'His father broke off the attack to bring him home. The posts of Dewair remained.'] : ['Maharana Pratap is wounded and carried away', 'His son led him out of the valley. The posts of Dewair remained.'];
  },
};
// The men of a post. times: how many of them, 1 for the usual watch
function man(g, k, times) {
  const at = spot(...POSTS[k]); let q = 0;
  for (const [type, n] of Object.entries(HOLD[k])) for (const u of station(put(g, type, 1, at.x + [-2, 2, 0, 3][q % 4], at.y + [1, -1, 3, 2][q++ % 4], type === 'elephant' ? 1 : many(g, n * times), 3))) { u.at = k; g.task.posts[k].n++; }
}
// News has reached a post: it wakes and calls in half as many men again. Beyond the last one stands the relief from the plain.
function warn(g, k) {
  if (k === 4) { const [x, y] = EDGE; for (const [type, n] of [['mughalhorse', 6], ['mughalbow', 3]]) for (const u of put(g, type, 1, O + x, O + y, many(g, n), 3)) u.at = 4; ping(g, spot(x, y)); return; }
  const p = g.task.posts[k]; if (p.warned || p.taken) return;
  p.warned = 1; man(g, k, 0.5); say(g, `Post ${k + 1} has been warned and calls in more men.`, true);
}

// On Hard the men of Mewar can bear less in the four battles that a good plan nearly always wins: so much of their health is left. Heroes are as they were.
for (const [m, part] of [[gogunda, 0.82], [mohi, 0.95], [kumbhalgarh, 0.95], [lasthunt, 0.82]]) {
  const setup = m.setup;
  m.setup = function (g) { setup.call(this, g); if (g.difficulty === 'hard') for (const u of soldiers(g, 0)) if (!u.def.hero) u.hp = u.maxHp = Math.round(u.maxHp * part); };
}
