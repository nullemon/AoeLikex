// Single Player: what can be chosen for a match against the computer, and how the dice fill in what was left on Random. No page here: that is js/singleview.js.
// The kingdoms are those that stood on or beside that land at that time; what is known of each and the sources: docs/places/kingdoms.md. No ruler is named: nobody plays a person.
import { REGIONS, NAMES, regionOf, taleOf } from './regions.js';
import { REALMS } from './data.js';
import { WAYS } from './rivals.js';

export const MOST = 3; // computer kingdoms in one match
export const mostOn = (size) => (size < 170 ? 2 : MOST); // on the small land four halls would stand too near each other: with three kingdoms they are 60 steps apart or more on every land
export const LIMITS = [100, 200, 300], STORES = { normal: null, rich: { food: 750, wood: 750, stone: 450, iron: 400 } };
// The people a kingdom can hold in each age, as a part of the limit that was chosen. The Great Capital (js/improve.js) is not offered then: the limit is the limit.
export const PART = { 1: 0.5, 2: 0.625, 3: 0.75, 4: 1 };

// By land and age: name, seat or place, key of its flag (js/flags.js) if there is one. The first two are the pair of js/regions.js.
const T = (text) => text.split(';').map((s) => { const [name, seat, flag] = s.trim().split('|'); return { name, seat, flag: flag || null }; });
export const LANDS_OF = {
  ganges: {
    1: T('Magadha|Rajagriha|magadha; Vajji|Vaishali|vajji; Kosala|Shravasti|kosala; Malla|Kushinagara; Vatsa|Kaushambi|vatsa'),
    2: T('Magadha|Pataliputra|maurya; Vaishali|on the Gandak; Kaushambi|on the Yamuna; Champa|on the lower Ganges; Kashi|Varanasi'),
    3: T('Magadha|on the Son|magadha; Tirabhukti|Simraungadh; Pala|Bengal and Bihar|pala; Gahadavala|Varanasi and Kannauj|gahadavala; Sena|Vikrampur'),
    4: T('Patna|on the Ganges|sur; Tirhut|north of the Ganges; Bengal|Gaur|bengal; Jaunpur|on the Gomti; Bhojpur|west of the Son'),
  },
  mewar: {
    1: T('Ahar|on the Ahar river; Nagda|in the hills; Avanti|Ujjain|avanti; Matsya|Viratanagara; Surasena|Mathura'),
    2: T('Ahar|on the Ahar river; Nagda|in the hills; Malava|on the Banas; Shibi|Madhyamika; Western Satraps|Ujjain|kshatrapa'),
    3: T('Mewar|Ahar|mewar; Malwa|Dhara|paramara; Shakambhari|Sambhar|chauhan; Gujarat|Anahilapataka|chaulukya; Abu|Chandravati|paramara'),
    4: T('Mewar|Chittor and Udaipur|mewar; Malwa|Mandu|malwa; Marwar|Jodhpur|marwar; Amber|east of the Aravalli|amber; Gujarat|Ahmedabad|gujarat; Mughal Empire|Agra|mughal'),
  },
  kaveri: {
    1: T('Chola|Uraiyur|chola; Chera|the western coast|chera; Pandya|Madurai|pandya; Satiyaputra|the upper country'),
    2: T('Chola|Uraiyur|chola; Chera|Karur|chera; Pandya|Madurai|pandya; Tagadur|the upper country; Tondai|Kanchi'),
    3: T('Chola|Thanjavur|chola; Pallava|Kanchi|pallava; Pandya|Madurai|pandya; Western Ganga|Talakad|wganga; Chera|the western coast|chera'),
    4: T('Tiruchirappalli|on the Kaveri; Mysore|Srirangapatna|mysore; Thanjavur|the delta; Gingee|the northern hills; Vijayanagara|Vellore|vijayanagara'),
  },
  punjab: {
    1: T('Madra|Sagala; Abhisara|the hills; Gandhara|Takshashila|gandhara; Kekaya|on the Jhelum; Trigarta|Kangra'),
    2: T('Sagala|on the plain|greeks; Abhisara|the hills; Takshashila|west of the Jhelum; Trigarta|Kangra; Yaudheya|east of the Sutlej'),
    3: T('Sialkot|on the plain; Jammu|the hills; Kashmir|Srinagar|kashmir; Hindu Shahi|Udabhanda and Nandana; Kangra|above the Beas'),
    4: T('Sialkot|on the plain; Jammu|the hills; Kashmir|Srinagar|kashmir; Kangra|above the Beas; Mughal Empire|Lahore|mughal'),
  },
  narmada: {
    1: T('Avanti|Ujjain and Mahishmati|avanti; Vidarbha|south of the hills; Chedi|on the Ken; Assaka|on the Godavari; Vatsa|Kaushambi|vatsa'),
    2: T('Avanti|Ujjain|avanti; Satavahana|Paithan|satavahana; Western Satraps|the west|kshatrapa; Vidarbha|south of the hills; Malava|on the Banas'),
    3: T('Malwa|Dhara|paramara; Seuna|Sinnar|yadava; Gujarat|Anahilapataka|chaulukya; Chalukya|Kalyani|chalukya; Kalachuri|Tripuri'),
    4: T('Malwa|Mandu|malwa; Khandesh|Burhanpur; Gujarat|Champaner|gujarat; Ahmadnagar|on the Sina|ahmadnagar; Berar|Ellichpur'),
  },
  godavari: {
    1: T('Mulaka|Paithan; Assaka|down the river; Vidarbha|north of the river; Avanti|Ujjain|avanti; Kuntala|the south'),
    2: T('Satavahana|Paithan|satavahana; Western Satraps|Junnar and Nashik|kshatrapa; Vidarbha|the north-east; Kuntala|the south; Aparanta|the coast'),
    3: T('Yadava|Devagiri|yadava; Kakatiya|Warangal|kakatiya; Hoysala|Dvarasamudra|hoysala; Malwa|Dhara|paramara; Shilahara|Kolhapur'),
    4: T('Ahmadnagar|on the Sina|ahmadnagar; Bijapur|the south|bijapur; Golconda|the east|golconda; Berar|Ellichpur; Khandesh|Burhanpur'),
  },
  odisha: {
    1: T('Kalinga|the coast|kalinga; Utkala|the north; Odra|the hills; Magadha|Pataliputra|magadha'),
    2: T('Kalinga|the coast|kalinga; Satavahana|the Deccan|satavahana; Utkala|the north; South Kosala|the upper Mahanadi; Magadha|Pataliputra|magadha'),
    3: T('Eastern Ganga|Kalinganagara|ganga; Utkala|the north; Vengi|Rajahmundry|chalukya; Chola|the south|chola; Ratnapura|the upper Mahanadi'),
    4: T('Odisha|Cuttack; Golconda|the south|golconda; Bengal|Tanda|bengal; Jeypore|the hills; Bastar|the forest'),
  },
  tungabhadra: {
    1: T('Kuntala|on the river; Assaka|on the Godavari; Mulaka|Paithan; Andhra|the east'),
    2: T('Kuntala|on the river; Satavahana|Paithan|satavahana; Banavasi|on the Varada; Western Satraps|the west|kshatrapa; Chera|Karur|chera'),
    3: T('Hoysala|Dvarasamudra|hoysala; Kampili|on the river; Kakatiya|Warangal|kakatiya; Pandya|Madurai|pandya; Delhi|the north|khalji'),
    4: T('Vijayanagara|on the river|vijayanagara; Bijapur|the north|bijapur; Golconda|the east|golconda; Ahmadnagar|on the Sina|ahmadnagar; Odisha|the eastern coast'),
  },
};
const PLAIN = Object.fromEntries(Object.entries(REALMS).map(([age, r]) => [age, r.slice(2).map((name) => ({ name, seat: '', flag: null }))])); // the land without a name
// All kingdoms of an age, each once: for a land that is left to chance, and for own maps, which lie nowhere in particular.
export const allOf = (age) => { const by = new Map(); for (const land of NAMES) for (const k of LANDS_OF[land][age]) if (!by.has(k.name)) by.set(k.name, k); return [...by.values()].sort((a, b) => (a.name < b.name ? -1 : 1)); };
export const kingdomsOf = (land, age) => (LANDS_OF[land] ? LANDS_OF[land][age] : land === 'plain' ? PLAIN[age] : allOf(age));
// The lands on which all of these kingdoms can stand (names; null: any).
export const landsFor = (names, age) => { const asked = names.filter(Boolean); return NAMES.filter((land) => asked.every((n) => LANDS_OF[land][age].some((k) => k.name === n))); };

// What the player asks for. Everything that is null is left to chance. foes: one for each computer kingdom; ally: it stands with the player (only where there are two teams).
export const ASK = () => ({ land: null, own: null, mine: null, limit: 200, stores: 'normal', teams: false, foes: [{ name: null, way: null, ally: false }] });
// Kingdoms that cannot stand on that land, or stand there twice, go back to chance. Returns true when something was changed.
export function tidy(ask, age, most = MOST) {
  let was = JSON.stringify(ask); if (ask.foes.length > most) { ask.foes.length = most; if (ask.foes.every((f) => f.ally)) ask.foes[0].ally = false; } const free = new Set(kingdomsOf(ask.own ? null : ask.land, age).map((k) => k.name));
  for (const [o, key] of [[ask, 'mine'], ...ask.foes.map((f) => [f, 'name'])]) if (o[key] && !free.delete(o[key])) o[key] = null;
  if (!ask.land && !ask.own && !landsFor([ask.mine, ...ask.foes.map((f) => f.name)], age).length) for (const f of ask.foes) if (!landsFor([ask.mine, f.name], age).length) f.name = null;
  if (!ask.land && !ask.own) while (!landsFor([ask.mine, ...ask.foes.map((f) => f.name)], age).length) { const f = ask.foes.findLast((q) => q.name); if (!f) break; f.name = null; }
  return was !== JSON.stringify(ask);
}
// The dice. last: the land of the match before this one, which chance does not take again. Returns { place, rules }, for new Game.
export function deal(ask, age, seed, last = null) {
  let n = seed >>> 0; const roll = (m) => { n = (Math.imul(n, 1664525) + 1013904223) >>> 0; return Math.floor((n / 4294967296) * m); }, pick = (list) => list[roll(list.length)];
  const names = [ask.mine, ...ask.foes.map((f) => f.name)], can = landsFor(names, age), first = regionOf(seed);
  const place = ask.own ? null : ask.land || (can.includes(first) && first !== last ? first : pick(can.filter((l) => l !== last).length ? can.filter((l) => l !== last) : can));
  const all = kingdomsOf(ask.own ? null : place, age), taken = new Set(names.filter(Boolean)), left = () => all.filter((k) => !taken.has(k.name));
  const got = names.map((name, i) => { if (!name) { name = i || ask.own || !left().some((k) => k === all[0]) ? pick(left()).name : all[0].name; taken.add(name); } return name; });
  const kings = got.map((name) => all.find((k) => k.name === name));
  return { place: place === 'plain' ? null : place, own: ask.own, rules: { limit: ask.limit, rich: ask.stores === 'rich', names: got, flags: kings.map((k) => k.flag), ways: [null, ...ask.foes.map((f) => f.way || pick(WAYS))], told: [true, ...ask.foes.map((f) => !!f.way)],
    ...(ask.foes.length > 1 ? { teams: ask.teams ? [0, ...ask.foes.map((f) => (f.ally ? 0 : 1))] : [0, ...ask.foes.map((_, i) => i + 1)] } : {}) } };
}
export { taleOf, REGIONS };
