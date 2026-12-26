// The campaigns: one for each legend, from the first battle to the last. Here is only what the menu needs to know; the battles themselves, with the opening story and the
// true story of each, are in js/missions/<id>.js and are fetched when a legend is chosen. How to add a chapter: HANDOFF.md, "Campaigns".
// No browser code here except the guarded storage, so that tests can run it.
//
// id: also the name of the file. legend: as the player reads it. age: which age the pictures belong to. flag: key of the house's flag. face: the picture in the menu, kind:type.
// chapters: in the order of the life. id: name of the battle in the file and in saved games (never change it). Only battles that can be played belong here.
// part: only for a life told in several campaigns (docs/campaigns.md): the name of the campaign, on its first chapter. Then the menu says "Campaign 2, chapter 6".

export const CAMPAIGNS = [
  { id: 'porus', legend: 'King Porus', house: 'Paurava', age: 1, flag: 'paurava', face: 'unit:elephant', chapters: [
    { id: 'hydaspes', title: 'The Hydaspes', place: 'Punjab', year: 'May 326 BCE' },
  ] },
  { id: 'chandragupta', legend: 'Samrat Chandragupta Maurya', house: 'Maurya', age: 2, flag: 'maurya', face: 'unit:chandraguptaking', chapters: [
    { id: 'hotdish', title: 'The Hot Dish', place: 'Bihar', year: 'about 322 BCE' },
    { id: 'pataliputra', title: 'From the Edge', place: 'Bihar', year: 'about 321 BCE' },
    { id: 'seleucus', title: 'Five Hundred Elephants', place: 'Punjab', year: '305 to 303 BCE' },
  ] },
  { id: 'ashoka', legend: 'Samrat Ashoka', house: 'Maurya', age: 2, flag: 'maurya', face: 'unit:guardsman', chapters: [
    { id: 'kalinga', title: 'Kalinga', place: 'Odisha', year: 'about 261 BCE' },
  ] },
  { id: 'samudragupta', legend: 'Samrat Samudragupta', house: 'Gupta', age: 2, flag: 'gupta', face: 'unit:horseman', chapters: [
    { id: 'threekings', title: 'Three Kings', place: 'Uttar Pradesh', year: 'about 340 CE' },
    { id: 'forestkings', title: 'The Kings of the Forest', place: 'Madhya Pradesh', year: 'about 345 CE' },
    { id: 'kanchi', title: 'Kanchi', place: 'Tamil Nadu', year: 'about 350 CE' },
  ] },
  { id: 'skandagupta', legend: 'Samrat Skandagupta', house: 'Gupta', age: 2, flag: 'gupta', face: 'unit:skandagupta', chapters: [
    { id: 'bareearth', title: 'A Night on the Bare Earth', place: 'Uttar Pradesh', year: 'about 455 CE' },
    { id: 'granaries', title: 'The Grain of the Empire', place: 'Uttar Pradesh', year: 'about 455 to 457 CE' },
  ] },
  { id: 'yashodharman', legend: 'King Yashodharman', house: 'Aulikara', age: 2, flag: 'malava', face: 'unit:yashodharman', chapters: [
    { id: 'risthal', title: 'The Elephants of Toramana', place: 'Malwa', year: 'about 515' },
    { id: 'sondani', title: 'Three Friends and One Enemy', place: 'Malwa', year: 'about 528' },
  ] },
  { id: 'pulakeshin', legend: 'Pulakeshin II', house: 'Chalukya', age: 3, flag: 'chalukya', face: 'unit:horseman', chapters: [
    { id: 'uncle', title: 'The Uncle', place: 'Andhra Pradesh', year: 'about 610 CE' },
    { id: 'puri', title: 'Puri of the Western Sea', place: 'Maharashtra', year: 'about 615 CE' },
    { id: 'narmada', title: 'The Narmada', place: 'Madhya Pradesh', year: 'winter 618 CE' },
    { id: 'vatapi', title: 'Vatapi', place: 'Karnataka', year: '642 CE' },
  ] },
  { id: 'naiki', legend: 'Rani Naiki Devi', house: 'Chaulukya', age: 3, flag: 'chaulukya', face: 'unit:naiki', chapters: [
    { id: 'kasahrada', title: 'Kasahrada', place: 'Mount Abu', year: '1178 CE' },
  ] },
  { id: 'prithviraj', legend: 'Prithviraj Chauhan', house: 'Chauhan', age: 3, flag: 'chauhan', face: 'unit:horseman', chapters: [
    { id: 'gudapura', title: 'The Cousin', place: 'Haryana', year: 'about 1180 CE' },
    { id: 'mahoba', title: 'Mahoba', place: 'Bundelkhand', year: 'about 1182 CE' },
    { id: 'tarain', title: 'First Tarain', place: 'Haryana', year: '1191 CE' },
    { id: 'tarain2', title: 'Second Tarain', place: 'Haryana', year: '1192 CE' },
  ] },
  { id: 'rudrama', legend: 'Rani Rudrama Devi', house: 'Kakatiya', age: 3, flag: 'kakatiya', face: 'unit:rudrama', chapters: [
    { id: 'orugallu', title: 'The Lords Who Would Not', place: 'Telangana', year: 'about 1262' },
    { id: 'warangal', title: 'Fifteen Days', place: 'Telangana', year: 'the 1260s' },
    { id: 'chandupatla', title: 'The Old Queen', place: 'Telangana', year: 'November 1289' },
  ] },
  { id: 'hammir', legend: 'Hammir Dev Chauhan', house: 'Chauhan', age: 3, flag: 'chauhan', face: 'unit:rajput', chapters: [
    { id: 'ranthambore', title: 'The First Siege', place: 'Rajasthan', year: 'spring 1291' },
    { id: 'hinduvat', title: 'The Guests', place: 'Rajasthan', year: 'about 1300' },
    { id: 'stone', title: 'The Stone', place: 'Rajasthan', year: '1300 to 1301' },
    { id: 'lastgate', title: 'The Last Gate', place: 'Rajasthan', year: 'July 1301' },
  ] },
  { id: 'krishnadevaraya', legend: 'Emperor Krishnadevaraya', house: 'Vijayanagara', age: 4, flag: 'vijayanagara', face: 'unit:krishnadevaraya', chapters: [
    { id: 'diwani', title: 'The First Year', place: 'Telangana', year: '1509' },
    { id: 'udayagiri', title: 'The Road Up the Rock', place: 'Andhra Pradesh', year: '1513 to 1514' },
    { id: 'kondavidu', title: 'The Eastern Gate', place: 'Andhra Pradesh', year: '1515' },
    { id: 'raichur', title: 'Raichur', place: 'Karnataka', year: 'May 1520' },
  ] },
  { id: 'sanga', legend: 'Maharana Sanga', house: 'Mewar', age: 3, flag: 'mewar', face: 'unit:rajput', chapters: [
    { id: 'khatoli', title: 'Khatoli', place: 'Rajasthan', year: '1517' },
    { id: 'dholpur', title: 'Dholpur', place: 'Rajasthan', year: '1518 or 1519' },
    { id: 'gagron', title: 'Gagron', place: 'Rajasthan', year: '1519' },
    { id: 'bayana', title: 'Bayana', place: 'Rajasthan', year: 'February 1527' },
    { id: 'khanwa', title: 'Khanwa', place: 'Rajasthan', year: 'March 1527' },
  ] },
  { id: 'durgavati', legend: 'Rani Durgavati', house: 'Garha', age: 3, flag: 'gondwana', face: 'unit:warelephant', chapters: [
    { id: 'bazbahadur', title: 'Baz Bahadur', place: 'Madhya Pradesh', year: 'between 1555 and 1560' },
    { id: 'narrai', title: 'Narrai', place: 'Madhya Pradesh', year: 'June 1564' },
    { id: 'narrai2', title: 'The Second Day', place: 'Madhya Pradesh', year: 'June 1564' },
  ] },
  { id: 'pratap', legend: 'Maharana Pratap', house: 'Mewar', age: 3, flag: 'mewar', face: 'unit:rajput', chapters: [
    { id: 'chittor', title: 'Chittor', place: 'Rajasthan', year: 'winter 1567', part: 'The Pass' },
    { id: 'haldighati', title: 'Haldighati', place: 'Rajasthan', year: '18 June 1576' },
    { id: 'gogunda', title: 'Gogunda', place: 'Rajasthan', year: 'summer 1576' },
    { id: 'mohi', title: 'Mohi', place: 'Rajasthan', year: '1577' },
    { id: 'kumbhalgarh', title: 'Kumbhalgarh', place: 'Rajasthan', year: 'spring 1578', part: 'The Hills' },
    { id: 'dewair', title: 'Dewair', place: 'Rajasthan', year: 'autumn 1582' },
    { id: 'lasthunt', title: 'The Last Hunt', place: 'Rajasthan', year: '1584 to 1586' },
  ] },
];
CAMPAIGNS.push({ id: 'shivaji', legend: 'Chhatrapati Shivaji Maharaj', house: 'Maratha', age: 4, flag: 'maratha', face: 'unit:shivaji', chapters: [
  { id: 'purandar', title: 'Purandar', place: 'Maharashtra', year: '1648', part: 'The Hills' },
  { id: 'pratapgad', title: 'Pratapgad', place: 'Maharashtra', year: '10 November 1659' },
  { id: 'kolhapur', title: 'Kolhapur', place: 'Maharashtra', year: '28 December 1659' },
  { id: 'panhala', title: 'Out of Panhala', place: 'Maharashtra', year: 'summer 1660' },
  { id: 'pavankhind', title: 'The Pass', place: 'Maharashtra', year: 'summer 1660' },
  { id: 'chakan', title: 'Chakan', place: 'Maharashtra', year: 'June to August 1660' },
  { id: 'umberkhind', title: 'Umberkhind', place: 'Maharashtra', year: 'early 1661', part: 'The Storm' },
  { id: 'pune', title: 'A Night in Pune', place: 'Maharashtra', year: '5 April 1663' },
  { id: 'purandar1665', title: 'Purandar Again', place: 'Maharashtra', year: '31 March to 11 June 1665' },
  { id: 'sinhagad', title: 'Sinhagad', place: 'Maharashtra', year: '4 February 1670', part: 'The Crown' },
  { id: 'dindori', title: 'The Road from Surat', place: 'Maharashtra', year: '17 October 1670' },
  { id: 'salher', title: 'Salher', place: 'Maharashtra', year: 'early 1672' },
  { id: 'panhala1673', title: 'Sixty Men', place: 'Maharashtra', year: '6 March 1673' },
  { id: 'umrani', title: 'The Lake and the Seven', place: 'Karnataka border', year: 'April 1673 and February 1674' },
  { id: 'ponda', title: 'Ponda', place: 'Goa', year: 'April to May 1675', part: 'The Far Roads' },
  { id: 'vellore', title: 'Vellore', place: 'The far south', year: 'May 1677 to summer 1678' },
  { id: 'lastride', title: 'The Last Ride', place: 'Hills near Sangamner', year: 'November 1679' },
] });
CAMPAIGNS.push({ id: 'bajirao', legend: 'Peshwa Bajirao', house: 'Maratha', age: 4, flag: 'peshwa', face: 'unit:bajirao', chapters: [
    { id: 'palkhed', title: 'Palkhed', place: 'Maharashtra', year: '1728' },
    { id: 'jaitpur', title: 'The Ring Around the Ring', place: 'Uttar Pradesh', year: '1729' },
    { id: 'delhi', title: 'Before Delhi', place: 'Delhi', year: '1737' },
    { id: 'bhopal', title: 'Bhopal', place: 'Madhya Pradesh', year: '1737' },
  ] });
CAMPAIGNS.push({ id: 'chandbibi', legend: 'Sultana Chand Bibi', house: 'Ahmadnagar', age: 4, flag: 'ahmadnagar', face: 'unit:chandbibi', chapters: [
  { id: 'ahmednagar', title: 'The Gap in the Wall', place: 'Maharashtra', year: 'February 1596' },
  { id: 'sonpet', title: 'Sonpet', place: 'Maharashtra', year: 'February 1597' },
] });

// The other side of battles we already have (docs/campaigns.md, section 4a)
CAMPAIGNS.push({ id: 'akbar', legend: 'Padshah Akbar', house: 'Mughals', age: 4, flag: 'mughal', face: 'unit:akbar', chapters: [
  { id: 'panipat_vanguard', title: 'Panipat: The Vanguard', place: 'Haryana', year: '5 November 1556' },
  { id: 'ranthambore_akbar', title: 'Ranthambore: The Guns of Ran', place: 'Rajasthan', year: 'February to March 1569' },
  { id: 'ahmedabad_akbar', title: 'The Ride to Gujarat', place: 'Gujarat', year: '2 September 1573' },
  { id: 'haldighati_amber', title: 'Haldighati: Man Singh', place: 'Rajasthan', year: '18 June 1576' },
  { id: 'gogunda_amber', title: 'Gogunda: The Hungry Winner', place: 'Rajasthan', year: 'Summer 1576' },
  { id: 'ahmednagar_murad', title: 'Ahmadnagar: Prince Murad', place: 'Maharashtra', year: 'Winter 1595–1596' },
] });

// where a battle stands: { campaign, n, chapter }, or null
export function find(id) {
  for (const campaign of CAMPAIGNS) { const n = campaign.chapters.findIndex((c) => c.id === id); if (n >= 0) return { campaign, n, chapter: campaign.chapters[n] }; }
  return null;
}

// ---------------------------------------------------------------- the battles that have been fetched
export const MISSIONS = {};
// Fetches the battles of the campaign this one belongs to. The game itself (js/game.js) needs them to be here before it begins.
export async function summon(id) {
  if (MISSIONS[id]) return MISSIONS[id];
  const at = find(id);
  if (!at) throw new Error(`there is no battle called ${id}`);
  if (globalThis.freshScript) await globalThis.freshScript(new URL(`./missions/${at.campaign.id}.js`, import.meta.url).href).catch(() => {}); // never an outdated copy: index.html
  const file = await import(`./missions/${at.campaign.id}.js`);
  for (const c of at.campaign.chapters) if (file[c.id]) MISSIONS[c.id] = { id: c.id, title: c.title, ...file[c.id] };
  for (const c of at.campaign.chapters) if (MISSIONS[c.id] && typeof MISSIONS[c.id].land === 'string') await import(`./lands/${MISSIONS[c.id].land}.js`);
  if (!MISSIONS[id]) throw new Error(`${id} is missing from js/missions/${at.campaign.id}.js`);
  return MISSIONS[id];
}

// ---------------------------------------------------------------- progress, kept on the device
const KEY = 'age-of-india-campaigns', RANK = ['easy', 'standard', 'hard'];
let kept = {}; // battle -> hardest level it was won at. Also serves when the browser keeps nothing: then it lasts until the page is closed.
function read() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY));
    if (s && s.won && typeof s.won === 'object') for (const id in s.won) if (RANK.indexOf(s.won[id]) > RANK.indexOf(kept[id])) kept[id] = s.won[id];
  } catch (e) { /* storage unavailable or unreadable */ }
  return kept;
}
export function win(id, level = 'standard') {
  if (RANK.indexOf(level) > RANK.indexOf(read()[id])) kept[id] = level;
  try { localStorage.setItem(KEY, JSON.stringify({ v: 1, won: kept })); return true; } catch (e) { return false; }
}
export const won = (id) => read()[id] || null;
export const winsOf = (campaign) => campaign.chapters.filter((c) => won(c.id)).length;
// The first chapter is always open; each of the others when the one before it is won, or when it was itself won before.
export const isOpen = (campaign, n) => n === 0 || !!won(campaign.chapters[n - 1].id) || !!won(campaign.chapters[n].id);
// where to go on: the first chapter not yet won, or the first of all when everything is won
export const current = (campaign) => campaign.chapters.find((c) => !won(c.id)) || campaign.chapters[0];
// what follows this battle, if it is open
export function following(id) { const at = find(id), n = at ? at.n + 1 : 0; return at && at.campaign.chapters[n] && isOpen(at.campaign, n) ? at.campaign.chapters[n] : null; }
