// The first line of the panel says what to DO now, in a short plain command; the number or the state stands below it.
// A battle whose own first line is already such a command is not listed. Each rule gets the battle's notes (g.task) and `has`,
// which finds a line the battle itself wrote: that line is moved up. A rule may also give words of its own, or nothing.
const words = (l) => (typeof l === 'string' ? l : l.text);

const RULES = {
  ahmedabad_akbar: (T) => !T.won && !T.woke && 'Strike their camps while they still sit there',
  ahmednagar: (T) => (T.s !== 'dig' ? 'Hold the gap while the masons build' : T.mines.some((q) => q.heard && !q.done) ? 'Carry the powder out of the mine' : T.found < 2 && 'Find their mines: let a man stand still'),
  ahmednagar_murad: (T, has) => (T.s === 'dig' ? 'Dig the three tunnels' : T.offer ? 'Answer her offer of peace' : has(/Call them back|Go back!/) ? 'Call the men back to the camp' : has(/rest/i) ? 'Let the men rest in the camp' : has(/Strike again/) ? 'Strike at the gap again' : 'Fight at the gap'),
  bayana: (T, has) => (has(/^Dust/) ? 'Ride to the dust and beat the riders' : has(/^(Riders on|Beat Abdul|Out of the)/) ? 'Beat them before they reach the fort' : 'Watch the four roads for dust'),
  bazbahadur: (T, has) => has(/^Attack .* in /) && 'Get your men to the pass',
  bhopal: (T) => (T.phase === 'shut' ? 'Take their grass and grain. Avoid the guns' : T.phase === 'march' && 'Ride round him. Keep out of the gun fire'),
  dholpur: (T, has) => (T.rear ? has(/^On the road/) && 'Clear the road to Bayana' : 'Break their three camps'),
  dindori: () => 'Ride beside the pack train and guard it',
  diwani: (T, has, g) => (T.sultan === 2 ? null : T.back ? 'Beat the last men at Kovilkonda' : T.joined ? 'Beat the lords, though they have joined' : g.time < T.watch ? 'Rest until they quarrel again' : 'Beat the next lord before they agree'),
  forestkings: (T, has) => has(/^(Wound|Beat the men)/) || 'Win the forest kings, one after another',
  gagron: (T, has) => (has(/^Out of the ring/) ? 'Get your men out of the ring' : has(/^He yields/) && 'Keep your men back. He is yielding'),
  gogunda: (T, has) => !T.gone && (has(/^Carts now on/) ? 'Take the carts on the road' : 'Wait by the roads for the next cart'),
  gogunda_amber: (T, has) => (T.leave ? has(/^Drive off/) || 'Lead everybody out by the northern road' : has(/^Carts on/) ? 'Meet the carts and bring them in' : has(/^Guards in the town.*\(/) && T.inside < 14 ? 'Keep fourteen men in the town' : 'Guard the town until the next cart'),
  haldighati: (T, has) => has(/^A short rest/) && 'Rest, and close your ranks',
  haldighati_amber: (T, has) => (T.won ? null : !T.go ? 'Bring your men over the Banas' : has(/^(Back to the open|Give ground)/) || (has(/^They are tired/) ? 'Beat the drums now!' : null)),
  hinduvat: () => null,
  hotdish: (T, has) => has(/^In the hills/) && 'Bring your men back to the hills',
  hydaspes: (T, has) => (has(/^Next crossing/) ? 'Meet Alexander where he crosses' : 'Beat back the last attack'),
  kalinga: (T, has) => !T.fell && (has(/still stand$/) ? 'Beat the men who stand against you' : has(/^Gather your men/) || has(/^Bring down/)),
  kanchi: (T, has) => (has(/^Decide about/) ? 'Decide what becomes of the king' : has(/^Beat Prince/) || has(/^Take /)),
  kasahrada: (T, has) => (!T.came ? 'Set your men by the narrow way' : has(/^(Let them all|Close the narrow)/)),
  khanwa: (T, has) => (T.won ? null : has(/^(Break one|Go round)/) || (has(/household troops/) ? 'Beat Padshah Babur’s household troops' : 'Beat the men who are left')),
  khatoli: (T, has) => has(/^(They are coming|Attack \d|A short rest)/) && 'Hold your ground at the banner',
  kolhapur: () => null,
  kondavidu: (T, has) => (T.open ? has(/^Take Prince/) : !T.deal ? has(/^A chest is on/) ? 'Ride beside the chest' : 'Hold the camp and gather the gold' : has(/^(Hold the camp|Wait for)/) || (has(/^At the door/) ? 'Bring eight men on foot to the door' : 'Send men to make noise at the ditch')),
  lastgate: (T, has) => (T.blaze ? 'Hold the walls while the ramp burns' : has(/burn the ramp!$/) || (has(/^They set the ramp/) ? 'Guard the men at the western tower' : 'Hold the gate and watch the ramp')),
  lasthunt: (T, has) => (has(/^Smoke of the camp/) ? 'Gather food, and move before they see you' : has(/^On the way/) && 'Ride with the families to the new camp'),
  mahoba: (T, has) => has(/^Home to the west/) && 'Lead your men home to the west',
  mohi: (T, has) => has(/^Wait/) && 'Stay hidden. Do not strike yet',
  narmada: (T, has) => has(/^Drive/) || (has(/^Dust behind/) ? 'See who is coming at the pass' : has(/pass: /) ? 'Meet the real attack on the steep path' : 'Keep a few men at each pass'),
  palkhed: (T) => T.phase !== 'ride' && 'Keep his army away from the water',
  panhala1673: (T, has) => (T.won ? null : has(/^(First defeat|Bring everybody|Hold the gate)/) || (has(/^They climb/) ? 'Wait while your men climb up' : has(/^The trumpeters draw/) ? 'Move each trumpeter to a new spot' : T.alarm ? 'Beat the soldiers in the fort' : 'Spread your trumpeters round the fort')),
  panipat_vanguard: (T, has) => (T.arrow || T.s === 'guns' ? null : has(/: stop him$/) || has(/meet him at the ring$/) || (T.open ? 'Ride round to his back with eight riders' : has(/losing their breath/) ? 'Wait, then ride round to his back' : 'Wait behind the ravine till they tire')),
  pataliputra: () => null,
  ponda: (T, has) => !T.won && (has(/Ladders forward/) ? has(/^“Ladders/) ? 'Make ladders' : has(/^Soldiers on foot/) : has(/^Way to the/) ? 'Make ladders and bring up the men' : 'Cut wood, and open a way at a wall'),
  puri: (T, has) => (T.lord ? 'Take the harbours before he sails' : has(/^Take the/) ? 'Take the two harbours' : has(/^Beat the lord/)),
  raichur: (T, has) => (T.rout ? (!T.town ? null : !T.clear ? 'Shoot the archers off the wall' : 'Bring twenty men to the gate') : T.adv ? 'Hold your line against theirs' : has(/guns: silent/) ? 'Charge the guns while they load' : 'Draw their fire, then charge the guns'),
  ranthambore_akbar: (T, has) => (T.offer ? has(/^Receive/) || 'Wait for the sons of Rao Surjan' : has(/^A gun is nailed/) ? has(/^A gun is nailed/) : has(/^(Piece|Clearing)/) ? 'Send six men to clear the way' : 'Guard the guns up to the edge'),
  salher: (T, has) => !T.path && !T.won && 'Strike their camp with both armies',
  seleucus: (T, has) => !T.talk && (has(/^He holds/) ? 'Drive him back from the ford' : has(/^(Upper|Middle|Lower): (needs|seen|strength|he comes)/) ? 'Send elephants where he tries to cross' : 'Watch the three crossings'),
  sinhagad: (T, has) => (has(/rope is broken/) ? 'Hold on until the rope is mended' : has(/^Uday Bhan is guarded/) && 'First beat the men round Uday Bhan'),
  sonpet: (T, has) => has(/^Your men gathered/) && 'Gather your men',
  stone: (T) => T.s === 'hit' && 'Get ready to ride out',
  threekings: (T, has) => has(/Drive them out!$/) || has(/^Drive the last/) || (has(/(is on|storms|is on the field)/) ? 'Beat the king who has come' : 'Get ready for the next king'),
  umberkhind: (T, has) => (T.truce ? 'Answer Rai Bagan: press the button' : T.sign && 'Hold the barrier, the pool and the way back'),
  umrani: (T, has) => (T.part !== 3 ? null : !T.down ? 'Wait. Nobody can call Prataprao back' : 'Hold the line and keep the men’s courage'),
  uncle: (T, has) => has(/^They are at the store/) ? 'Drive them from the store' : has(/^Beat King/) || 'Send grain carts to the villages',
  vellore: (T, has) => (T.won ? null : T.asks ? has(/^Press the button/) : has(/^Light in/) ? 'Build the towers now, while it is night' : 'Hold the hills, and build by night'),
};
RULES.delhi = (T, has) => has(/(is|are) beaten$/) && has(/^(Gather|Send|Show|Beat|Now)/);
RULES.dewair = (T, has) => has(/^They are lighting/) && 'Reach the beacon and stop them';
RULES.vatapi = (T, has) => has(/^They are in the town/) && 'Drive them out of the town';

RULES.udayagiri = (T, has) => has(/^Rock \d/) && 'Break the rocks that block the road';
RULES.mahoba = ((old) => (T, has, g, lines) => old(T, has) || (/^The strength of your men/.test(words(lines[0])) && 'Hold your men together and fight on'))(RULES.mahoba);
RULES.narrai = (T, has) => has(/shows herself/) && 'Draw the riders into the gorge';
RULES.purandar = (T, has) => (has(/^Soldiers on the/) ? 'Let the stones go when the bend is full' : T.wave && !T.beaten && T.heaps.some(Boolean) && 'Hold the bends against the attack');

export function firstLine(g, lines) {
  const rule = g.mission && RULES[g.mission.id]; if (!rule || g.over || (g.task.village && (g.task.village.t0 === null || g.task.village.free))) return lines; // in the war for the camps the battle's own command is over
  const say = rule(g.task, (re) => lines.find((l) => re.test(words(l))), g, lines); if (!say || say === lines[0]) return lines;
  return [say, ...lines.filter((l) => l !== say)];
}
