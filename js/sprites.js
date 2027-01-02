// Loads the Blender-rendered sprite sheets, recolours them per player.
import { stir } from './charge.js';
import { standins } from './standins.js';
import { bigsiege } from './bigsiege.js';
import './boats.js'; // first: so that the boats are among the units when paces and portraits are handed on to those who borrow a picture
import { loadEffects } from './fx.js';
import { GROUND_FILES, GROUND_SHEETS, setGroundImages } from './ground.js';
import { PLAYERS, UNITS, BUILDINGS, faceOf, court } from './data.js';
import { LOOK } from './looks.js';
import { openSheet, LEAN, bitmap } from './sheets.js';
import { forget } from './lately.js';
import { flora } from './flora.js';
import { PICS, aside, clearView } from './grove.js';
import { TREES } from './trees.js';
import { barred } from './kingdoms.js';
import { NEEDS } from './needs.js';
import { nearby } from './nearby.js';
import { FACES, navigable } from './dock.js';
import { clad } from './cloths.js';
import { freshJson, freshImage, fresh, stamped, pic, hoard, later, owe, lain, laid } from './fresh.js';

// What a building is drawn as: a house of the enemy's camp may be drawn as a tent (js/missions/foecamp.js), and then whole, hurt, burning and fallen as that tent.
export const kindOf = (e) => (!e.pitched || (!ROYAL && tentCourt(e)) ? e.type : typeof e.pitched === 'string' ? e.pitched : 'camp');
// The royal tent court stands in the Royal Hall's place in a marching army's camp: the same plot and rules, other pictures. Until they are there, the hall of stone stands.
const tentCourt = (e) => String(e.pitched).startsWith('tentcourt');
let ROYAL = false;
export const royalTent = (e) => !!e.pitched && ROYAL && tentCourt(e);

const BASE = 'assets/sprites/';
const MIRROR = { 0: 2, 7: 3, 6: 4 }; // directions drawn by flipping another one (older sheets only)
const WORK = { chop: 'attack', mine: 'mine', forage: 'forage', build: 'build', hoe: 'hoe', reap: 'reap', carve: 'carve' }; // looping villager work -> frames in the sheet
// A fallen soldier: seconds after death at which each stage of decay begins, then the fade.
const FALL = 0.8;
const NET = [1.4, 2.6, 1.8]; // seconds in which a net is cast, lies, and is hauled in
const TURNED = { 0: 2, 2: 0, 7: 3, 3: 7, 6: 4, 4: 6 }; // the direction that looks like this one in a mirror
const DYES = ['#c9a24a', '#7d8f4a', '#4f5f86', '#d8cdb4', '#8f4a5c', '#b8703a']; // the cloth of people who belong to no side (js/folk.js), as if they were owners 10 to 15: turmeric, green, indigo, plain cotton, madder, henna
const ROT = [FALL, 5, 13, 26, 45]; // blood pool, bigger pool, discoloured body, bones in rags, bare skeleton
export const ROT_BONES = ROT[3], BONES_FADE = 56, BONES_GONE = 60, OLD_FADE = 10, OLD_GONE = 14;

// Memory: how long (seconds) a sheet, a dyed building or a single frame stays after it was last needed, and how much room all single frames may take together.
const REST = 45, SEEN = LEAN ? 20 : REST, FRAME = 20, ROOM = LEAN ? 40e6 : 120e6; // seconds: sheets; pictures made from them, which are back at once. Bytes in single frames

// Blood in the pictures of the fallen is made less: the pool shrinks from its edge, darkens and soon dries into the ground.
const bloody = (v) => { const r = v & 255, g = (v >> 8) & 255, b = (v >> 16) & 255; return v >>> 24 > 200 && r > 39 && g < 23 && b < 19 && r > 3.5 * Math.max(g, b); };
const DRY = [[0.62, 235], [0.5, 190], [0.42, 125], [0.4, 80], [0.4, 60]]; // for each stage of ROT: how much of the red is left, how much covers the ground
function clot(from, to, w, h, stage) {
  const n = w * h, far = new Int16Array(n), seen = new Uint8Array(n), [red, cover] = DRY[Math.max(0, stage)];
  const bare = (i) => from[i] >>> 24 <= 200, near = (i, f) => { const x = i % w; if (x) f(i - 1); if (x < w - 1) f(i + 1); if (i >= w) f(i - w); if (i < n - w) f(i + w); };
  for (let k = 0; k < n; k++) {
    if (seen[k] || !bloody(from[k])) continue;
    const spot = [k]; let open = 0, shut = 0; seen[k] = 1;
    for (let q = 0; q < spot.length; q++) near(spot[q], (j) => { if (bloody(from[j])) { if (!seen[j]) { seen[j] = 1; spot.push(j); } } else if (bare(j)) { open++; far[spot[q]] = 1; } else shut++; });
    const pool = spot.length >= 120 && open > 12; if (!pool && open < 4 * shut) continue; // red cloth stays as it is
    let edge = spot.filter((i) => far[i] === 1), deep = 1;
    while (edge.length) { const next = []; for (const i of edge) near(i, (j) => { if (!far[j] && bloody(from[j])) { far[j] = deep + 1; next.push(j); } }); if (next.length) deep++; edge = next; }
    const cut = pool ? Math.round(deep * 0.32) : 0;
    for (const i of spot) {
      if (far[i] && far[i] <= cut) { to[i] = 0; continue; }
      const v = from[i], L = (far[i] === cut + 1 ? 0.7 : 1) * red, r = (v & 255) * L, g = 6 + ((v >> 8) & 255) * L + (1 - red) * 12, b = 5 + ((v >> 16) & 255) * L + (1 - red) * 6;
      to[i] = ((cover << 24) | (Math.min(255, b) << 16) | (Math.min(255, g) << 8) | Math.min(105, r)) >>> 0;
    }
  }
}

export const COLLAPSE = 1.25, RUIN_FADE = 150, RUIN_GONE = 170; // seconds: the fall, then how long the ruin lies there

function hexRgb(h) {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

// walk frames per tile covered, so that feet do not slide over the ground
const SOON = ['spearman', 'archer', 'horseman', 'elephant']; // whoever a match often begins with, or trains first
const LATER = /^(malik|waterengine|waterjet|beam|dock)/; // fetched only by a match that needs them
const PACE = { ram: 7.4, siegegun: 8.0, mahashila: 4.5, stonethrower: 4.5, caravan: 9.8, vaidya: 6.6, javelin: 5.7, bachari: 2, kosa: 2.2, galbat: 2.2, rivghurab: 1.5, swimmer: 8, packload: 10.5, trader: 9, hunter: 6.6, mastersmith: 6.6, jalnaload: 10.5, camelgun: 10.5, villager: 6.6, villagerw: 6.6, axeman: 6.6, miner: 6.6, elephant: 8.1, scout: 4.7, horseman: 4.5, marathahorse: 4.5, shivajirides: 4.5, fazlkhan: 4.5, chariot: 4.5, companion: 4.5, alexander: 4.5, ashoka: 4.5, warelephant: 8.1, naiki: 8.1, kalingaking: 8.1, porus: 8.1, rajput: 4.5, ghuridarcher: 4.5, ghuridlancer: 4.5, prithviraj: 4.5, savar: 4.5, cannon: 10.05, rathamusala: 6.8, supplycart: 9.8, jinjicart: 9.8 };

// Portraits: direction, then centre, top and size of the square cut from the picture, in map pixels from the feet
const CROPS = { rathamusala: [0, 14, 109, 169], siegegun: [0, -18, 99, 163], caravan: [0, 0, 78, 108], vaidya: [0, 3, 42, 31], javelin: [1, 3, 52, 36],
  bachari: [2, -2, 96, 155], kosa: [2, -2, 96, 155], galbat: [2, 3, 138, 210], rivghurab: [2, -6, 225, 285], fisher: [2, 5, 78, 112], rivferry: [3, 7, 80, 110], // boats: seen aslant, most of the hull with its men
  villager: [0, 1, 41, 27], villagerw: [0, 1, 39, 26], spearman: [0, 1, 47, 30], robber: [0, 1, 46, 31], swordsman: [0, 1, 46, 30], archer: [0, 1, 47, 30],
  scout: [0, 4, 61, 46], horseman: [0, 4, 61, 46], chariot: [0, 8, 104, 106], elephant: [0, 5, 90, 80],
  phalangite: [0, 1, 50, 32], companion: [0, 4, 80, 58], alexander: [0, 4, 82, 58],
  guardsman: [0, 1, 50, 32], ashoka: [2, 5, 76, 44], warelephant: [0, 5, 104, 94], naiki: [2, 2, 101, 40],
  rajput: [2, -3, 62, 46], cholaguard: [0, 1, 54, 34], ghuridarcher: [2, -2, 57, 42], ghuridlancer: [2, -2, 57, 42], prithviraj: [2, 0, 88, 54],
  supplycart: [0, 0, 74, 100], jinjicart: [0, 0, 74, 100], stonethrower: [0, -7, 127, 188], mahashila: [0, -18, 144, 192], ram: [0, 0, 104, 142], caravan: [0, 0, 74, 100],
  mavala: [0, 1, 48, 31], shivaji: [0, 1, 48, 32], bajiprabhu: [0, 1, 49, 32], marathahorse: [0, 4, 66, 48], shivajirides: [0, 4, 62, 46], fazlkhan: [0, 4, 66, 48], murarbaji: [0, 1, 49, 32], litter: [0, 0, 54, 70],
  narahari: [0, 1, 49, 32], abdullahkhan: [0, 1, 50, 33], grainbearer: [0, 1, 46, 32], jalnaload: [3, 0, 66, 70], ranmastkhan: [0, 4, 67, 48],
  matchlockman: [0, 1, 40, 30], savar: [0, 4, 64, 48], cannon: [0, 4, 84, 84],
  lodihorse: [0, 4, 66, 48], gujarathorse: [0, 4, 66, 48], malwahorse: [0, 4, 66, 48], mewatihorse: [0, 4, 66, 48], camelgun: [0, 4, 80, 58],
};
const SMALL = { stonethrower: [0, 0, 84, 92], mahashila: [0, 0, 86, 90] }; // as long as the great pictures (js/bigsiege.js) are not there: else the small machine is lost in the middle of its button
for (const k in UNITS) if (UNITS[k].art && !CROPS[k]) CROPS[k] = CROPS[UNITS[k].art];
for (let n = 0; n < 2; n++) for (const k in UNITS) if (!PACE[k] && PACE[UNITS[k].art]) PACE[k] = PACE[UNITS[k].art]; // heroes who borrow a picture walk at its pace

const KINDS = new Set('villager spearman swordsman archer guardsman horseman scout chariot elephant warelephant matchlockman cannon javelin vaidya caravan ram rathamusala mahashila siegegun stonethrower abdullahkhan axeman bahirji bangash bhil bijapurhorse camelgun carter cholaguard companion countryfolk delhibow delhihorse ferryman forestking ghuridarcher ghuridlancer gondarcher grainbearer gujarathorse hastivarman hunter jalnaload jinjicart kashidlitter khandait killedar ledelephant litter lodihorse longbowman maharajlitter malwaguard malwahorse malwarider marathahorse mastersmith mavala mewarhorse mewatihorse miner mirhasankhan mongolguest mughalbow mughalhorse narahari nizamhorse ownafghan owncamelgun owngujarat ownmalwa ownmaratha ownmavala ownmewati packload pattabaz paychest phalangite puriking qaimkhan rajput ranmastkhan robber sangascars savar shivajiraider shivsingh sidhoji stonecutter supplycart thrower tiredrider tradecart trader traveller trumpeter ugrasena valleyking villagerw vishnugopa watercarrier'.split(' ')); // everybody else with a face in HD (tools/blender/faces.py)
const faced = (type) => BUSTS.has(type) || KINDS.has(type);
const BUSTS = new Set(['husainmirza', 'ikhtiyar', 'azizkoka', 'ramya', 'shadikhan', 'shahbazkhan', 'dewaircommander', 'jalaluddin', 'chhatrasal', 'krishnadevaraya', 'krishnadevarayafoot', 'timmarasu', 'mahmudbahmani', 'yusufadil', 'ismailadil', 'virabhadra', 'rautaraya', 'figueiredo', 'prataprao', 'ikhlaskhan', 'daudkhan', 'suryajikakde', 'kondaji', 'annajidatto', 'chandragupta', 'chandraguptaking', 'chanakya', 'bhaddasala', 'seleucus', 'surjanhada', 'shaistakhan', 'ranamalla', 'duda', 'akbarboy', 'bhoj', 'akbar', 'bairamkhan', 'samrathemu', 'aliquli', 'rustamzaman', 'ashoka', 'alexander', 'udal', 'kadambavasa', 'jhala', 'bhamashah', 'jaimal', 'alauddin', 'ulughkhan', 'ibrahimlodi', 'medini', 'asafkhan', 'mangalesha', 'ajja', 'alha', 'bajiprabhu', 'dharavarsha', 'dilerkhan', 'farmuli', 'fazlkhan', 'firangoji', 'jaja', 'kanhoji', 'kartalabkhan', 'kelhana', 'kirtipala', 'makhan', 'maruf', 'naiki', 'nusratkhan', 'raibagan', 'udaybhan', 'birnarayan', 'hasankhan', 'moropant', 'murarbaji', 'netaji', 'prince', 'porus', 'samudragupta', 'pulakeshin', 'prithviraj', 'hammira', 'pratap', 'sanga', 'durgavati', 'chandbibi', 'shivaji', 'shivajirides', 'shivajiraja', 'hambirrao', 'anandrao', 'bahlolkhan', 'muhammadkhan',
  'abdulaziz', 'achyuta', 'amarsingh', 'babur', 'bajirao', 'bazbahadur', 'bhuvanaika', 'devabhata', 'ganapati', 'govindrai', 'hakimkhan', 'harsha', 'humayun', 'husain', 'jagannath', 'kalingaking', 'khanofkara', 'mahdi', 'mahmudkhalji', 'malharrao', 'mansingh', 'muhammadshah', 'muizz', 'mujahidbeg', 'murad', 'nagarjuna', 'nagasena', 'nilaraja', 'nizam', 'paranjothi', 'patta', 'rahim', 'ramshah', 'ranapunja', 'ranojishinde', 'ratipala', 'skanda', 'suhail', 'suryaji', 'tanaji', 'virama']);
// Whose pictures may stand in for this one, the likest first (meanwhile, unitFrame): those he is made after (`art`), then the plain ones of his kind.
const CARTS = new Set(['supplycart', 'jinjicart', 'litter']), KIN = { cav: ['horseman'], elephant: ['elephant', 'warelephant'], chariot: ['chariot'], villager: ['villager'] };
export function likeHim(type) {
  const out = [type], d = UNITS[type] || {}; if (d.cls === 'gun') return [...new Set([type, ...(d.lob ? ['stonethrower', 'mahashila'] : []), 'thrower', 'mahashila', 'cannon', 'rathamusala'])];
  let k = type; while (!CARTS.has(k) && (k = (UNITS[k] || {}).art) && !out.includes(k)) out.push(k);
  return CARTS.has(out.at(-1)) ? out : [...new Set([...out, ...(KIN[d.cls] || ['spearman'])])];
}

export class Sprites {
  constructor() {
    this.man = null;
    this.raw = {}; // file -> HTMLImageElement: land, trees and sights, which are drawn as they are
    this.sheets = new Map(); // file -> { s: the sheet (js/sheets.js) or null while it is on its way, used, pin: never put away }
    this.faces = new Map(); // file -> the frames in it that serve as portraits, [x, y, w, h]
    this.minis = new Map(); // file|place -> those portraits, kept when the sheet itself is put away
    this.tinted = new Map(); // file|owner -> { c: canvas, used }
    this.frames = new Map(); // file|owner|place in the sheet -> { c: canvas, used, q: its sheet }
    this.full = 0; // bytes in frames
    this.now = 0; this.next = 0; // seconds, by the clock on the wall
    this.icons = new Map(); this.around = {};
    this.ages = [1, 1]; // the age each side has reached decides how its buildings look
  }

  async load(onProgress) {
    this.man = await freshJson(BASE + 'manifest.json');
    // The Royal Hall with its court (SABHA in js/data.js) has pictures of its own, "sabha". As long as they are not all there, the hall keeps its old plot.
    // When they are, they become the first look of the hall, and the old pictures its second: the look of a hall that stands alone (look 1).
    const AGES_ = ['', '_a2', '_a3', '_a4'], sabha = AGES_.every((a) => this.man.buildings['sabha' + a]); court(sabha);
    ROYAL = !!(this.man.buildings.tentcourt_white && this.man.buildings.tentcourt_ochre);
    if (sabha) for (const g of ['buildings', 'falls', 'hurts', 'rises', 'grows', 'wilds', 'cloths']) for (const a of AGES_) {
      const G = this.man[g] || {}; if (G['town' + a]) G['town2' + a] = G['town' + a];
      if (G['sabha' + a]) G['town' + a] = G['sabha' + a]; else delete G['town' + a];
    }
    bigsiege(this.man); standins(this.man); // the sizes first: a picture that is only lent makes nothing great
    UNITS.cannon.unseen = !this.man.units.cannon; // nobody trains one before its pictures are there
    BUILDINGS.fort.unseen = !this.man.buildings.fort_a3 && !this.man.buildings.fort;
    BUILDINGS.vidya.unseen = !this.man.buildings.vidya; // nor builds the Vidyapitha, the computer neither (js/ai.js)
    for (const k in UNITS) if (UNITS[k].own) UNITS[k].unseen = !this.man.units[k] && !(UNITS[k].lent && this.man.units[UNITS[k].art]); else if (UNITS[k].fleet) UNITS[k].unseen = !this.man.units[k] && !this.man.units[UNITS[k].art]; // nor builds a boat that has none
    // things of the battles whose own pictures are not there yet borrow a still one from the sights of the land
    const D = this.man.decor, still = (m) => ({ file: m.file, pixel: m.pixel, dirs: [0, 1, 2, 3, 4, 5, 6, 7], anims: { idle: [0, 1] }, frames: Array(8).fill([0, 0, m.w, m.h, m.ax, m.ay]), top: 40 });
    for (const k in UNITS) if (!this.man.units[k] && !this.man.units[UNITS[k].art] && D[UNITS[k].sight]) this.man.units[k] = still(D[UNITS[k].sight]);
    for (const k in BUILDINGS) if (!this.man.buildings[k] && D[BUILDINGS[k].sight]) this.man.buildings[k] = D[BUILDINGS[k].sight];
    for (let n = 0; n < 2; n++) for (const k in UNITS) if (!this.man.units[k]) this.man.units[k] = this.man.units[UNITS[k].art || (UNITS[k].cls === 'cav' ? 'horseman' : 'spearman')];
    if (!this.man.units.villagerw) this.man.units.villagerw = this.man.units.villager;
    for (const k in UNITS) { // the frame its portrait is cut from
      const m = this.man.units[k], d = (CROPS[k] || CROPS.villager)[0], f = m.frames && m.frames[m.dirs.indexOf(d) * (m.frames.length / m.dirs.length) + m.anims.idle[0]];
      if (f) { const file = this.fileOf(m, f), all = this.faces.get(file) || []; all.push(f.slice(0, 4)); this.faces.set(file, all); }
    }
    // The start screen itself needs the pictures on its own plates and the grass under them. All else that belongs to every match follows behind it (js/fresh.js, the line).
    const trained = new Set(Object.values(BUILDINGS).flatMap((b) => (b.wharf ? [] : b.trains || []))), usual = Object.keys(this.man.buildings).filter((k) => !LATER.test(k)), small = typeof matchMedia === 'function' && !matchMedia('(min-width: 901px) and (min-height: 521px)').matches; // small: there the list of the battles shows an elephant, on a wide screen it is never seen
    const soil = (k) => '../ground/' + k + '.png', first = new Set(['grass', 'drygrass'].map(soil)), plates = new Set();
    for (const i of document.querySelectorAll('#screen-start img[data-pic]')) { const [kind, type, owner, age] = i.dataset.pic.split(':'); if (kind === 'building') plates.add(this.man.buildings[this.looks(type, +age || this.ages[owner] || 1)[0]].file); else if (kind === 'unit' && small && !faced(type)) plates.add(this.faceFile(type)); }
    const pictures = new Map([...GROUND_FILES, ...GROUND_SHEETS].map((k) => [soil(k), 1])), files = new Map(); // file -> its turn
    for (const group of ['nodes', 'decor']) for (const k in this.man[group]) if (!TREES[k] && !pictures.has(this.man[group][k].file)) pictures.set(this.man[group][k].file, 2);
    for (const k of usual) { const f = this.man.buildings[k].file; files.set(f, Math.min(files.get(f) || 9, /_a\d/.test(k) ? 5 : 2)); } if (this.man.decor.umbrella) files.set(this.man.decor.umbrella.file, 5);
    this.pins = [...files.keys()]; const hung = new Set(); for (const [k, m] of Object.entries(this.man.cloths || {})) if (!LATER.test(k)) { files.set(m.file, /_a\d/.test(k) ? 5 : 2); hung.add(m.file); } /* js/cloths.js: kept like the houses, but no match waits in vain for one */ for (const k of ['villager', 'villagerw', 'swordsman']) for (const f of this.sheetsOf(k)) files.set(f, 3); // the swordsman: his face is on the button Army
    this.must = [...pictures.keys()]; // without these no match can be drawn
    const image = (f, more) => freshImage(BASE + f, more).then((img) => { this.raw[f] = img; });
    let done = 0; const all = first.size + plates.size, step = () => { onProgress && onProgress(++done / all); };
    await Promise.all([...[...first].map((f) => image(f).then(step)), ...[...plates].map((f) => this.open(f, this.pins.includes(f)).then((q) => { if (!q) throw new Error('Could not load ' + f); step(); }))]);
    for (const [f, turn] of pictures) if (!first.has(f)) owe(later(turn, (more) => image(f, more)).catch(() => {})); // js/fresh.js has asked three times; whoever begins a match asks once more (land)
    for (const [f, turn] of files) if (!plates.has(f)) owe(later(turn, (more) => this.open(f, this.pins.includes(f) || hung.has(f), more)));
    // Then the soldiers a match may begin with, and the portraits of all others that can be trained, one after the other; the sheets of these are put away again until somebody trains one.
    this.rest = lain().then(async () => {
      this.calmed = true; loadEffects(BASE, this.man.effects);
      for (const k of SOON) for (const f of this.sheetsOf(k)) { await this.calm(); await this.open(f, false, { priority: 'low' }); }
      for (const k of trained) for (const f of this.sheetsOf(k)) if (await this.calm(), !this.sheets.has(f)) { if (this.faces.has(f)) { await this.open(f); const q = this.sheets.get(f); if (q && !q.asked) this.sheets.delete(f); } else await fresh(BASE + f).then((r) => r.arrayBuffer()).catch(() => {}); }
      this.whole = true;
    });
  }
  // Before a match or the map builder begins: everything that every land needs is there. Null when it is, otherwise a promise; told(ready, all): how far it is. Fails when a picture cannot be had.
  land(told) {
    if (this.landed) return null;
    return this.landing ||= (async () => {
      await laid(told); const gone = this.pins.filter((f) => !(this.sheets.get(f) || {}).s);
      await Promise.all([...this.must.filter((f) => !this.raw[f]).map((f) => freshImage(BASE + f).then((img) => { this.raw[f] = img; })), ...gone.map((f) => { if ((this.sheets.get(f) || {}).bad) this.sheets.delete(f); return this.open(f, true).then((q) => { if (!q) throw new Error('Could not load ' + f); }); })]);
      setGroundImages(Object.fromEntries(GROUND_FILES.map((k) => [k, this.raw['../ground/' + k + '.png']])));
      for (const k of GROUND_FILES) if (!/^(dry)?grass$/.test(k)) delete this.raw['../ground/' + k + '.png']; // js/ground.js has its own copy; the grass is also the ground of the buttons
      this.landed = true;
    })().finally(() => { this.landing = null; });
  }
  // The file from which the portrait of somebody is cut.
  faceFile(type) { const m = this.man.units[type], f = m.frames && m.frames[m.dirs.indexOf((CROPS[type] || CROPS.villager)[0]) * (m.frames.length / m.dirs.length) + m.anims.idle[0]]; return f ? this.fileOf(m, f) : m.file || m.files[0]; }

  // coat: also dye the turquoise coat of the spearmen, or both sides would look alike
  recolour(ctx, w, h, owner, coat) {
    const id = ctx.getImageData(0, 0, w, h);
    this.dye(id.data, owner, coat);
    ctx.putImageData(id, 0, 0);
  }
  dye(d, owner, coat) { // d: colours, four numbers each
    const [tr, tg, tb] = owner >= 0 ? hexRgb(DYES[owner - 10] || PLAYERS[owner].color) : [150, 150, 150];
    for (let n = 0; n < d.length; n += 4) {
      if (d[n + 3] < 8) continue;
      const r = d[n], g = d[n + 1], b = d[n + 2], m = r > b ? r : b;
      if (coat && g > r * 1.35 && b > r * 1.25 && g > 24) { const L = Math.min(1, g / 150); d[n] = tr * L; d[n + 1] = tg * L; d[n + 2] = tb * L; continue; }
      if (m < 24 || g > m * 0.62 || Math.abs(r - b) > m * 0.45) continue;
      const L = Math.min(1, (m / 255) * 1.12), grey = g / m;
      d[n] = (tr * (1 - grey) + 255 * grey) * L;
      d[n + 1] = (tg * (1 - grey) + 255 * grey) * L;
      d[n + 2] = (tb * (1 - grey) + 255 * grey) * L;
    }
  }

  // ---------------------------------------------------------------- which sheets are at hand
  fileOf(m, f) { return f[6] ? m.files[f[6]] : m.file; }
  sheetsOf(type) { const m = this.man.units[type]; return m ? m.files || [m.file] : []; }
  // Have a sheet unpacked. Gives its entry once it is there, null if it cannot be had (it is tried again after a while).
  open(file, pin, more) {
    this.now = performance.now() / 1000; let q = this.sheets.get(file);
    if (q && !(q.bad && this.now > q.bad + 5)) { q.used = this.now; if (pin) q.pin = true; return q.come; }
    q = { s: null, used: this.now, pin }; this.sheets.set(file, q);
    q.come = openSheet(BASE + file, more).then((s) => {
      for (const [x, y, w, h] of this.faces.get(file) || []) if (!this.minis.has(file + '|' + x + ',' + y)) this.minis.set(file + '|' + x + ',' + y, { s: s.part(x, y, w, h), mini: true });
      q.s = s; q.used = this.now; return q;
    }).catch(() => { q.bad = this.now || 0.001; return null; });
    return q.come;
  }
  // The entry of a sheet if it is unpacked; if not, it is sent for.
  sheet(file) {
    const q = this.sheets.get(file);
    if (!q || q.bad) { this.open(file); return null; }
    q.used = this.now; q.asked = true;
    return q.s ? q : null;
  }
  // The portraits of the leaders of this battle lie ready before anybody asks for them.
  portraits(game) { return hoard([...new Set(game.ents.filter((e) => e.kind === 'unit' && faced(e.type)).map((e) => `assets/faces/${e.type}.webp`))]); }
  need(type) { let all = true; for (const f of this.sheetsOf(type)) if (!this.sheet(f)) all = false; return all; }
  // Can he be drawn now, in every pose? (Those whose pictures cannot be had are drawn as somebody else.)
  there(type) { return this.sheetsOf(type).every((f) => { const q = this.sheets.get(f); return q && (q.s || q.bad); }); }
  // While a match is being laid out (busy, js/main.js) nothing else is fetched: the line belongs to those who are waited for.
  async calm() { while (this.busy) await new Promise((ok) => setTimeout(ok, 250)); }
  // Before a match is shown: the people who are in it from the start. Null when all are at hand, otherwise a promise. told(ready, all): how far it is.
  prepare(game, told = () => {}) {
    const files = new Set(game.ents.flatMap((e) => (e.kind === 'unit' ? this.sheetsOf(faceOf(e)) : e.kind === 'beast' ? ['life_' + e.def.sheet + '.png'] : []))), pins = new Set(), wait = [...files].filter((f) => { const q = this.sheets.get(f); if (!q || !q.s) return true; this.sheet(f); return false; });
    if (game.players.some((p) => !barred({ players: [p], ents: [], mission: game.mission }, 0, 'malik'))) for (const k in this.man.buildings) if (k.startsWith('malik')) { files.add(this.man.buildings[k].file); wait.push(this.man.buildings[k].file); pins.add(this.man.buildings[k].file); }
    const river = navigable(game); for (const k in this.man.buildings) if (k.startsWith('dock')) { const f = this.man.buildings[k].file, q = this.sheets.get(f); if (!river) { if (q) q.pin = false; continue; } if (!q || !q.s) { wait.push(f); pins.add(f); } else this.open(f, true); } // the Boat Yard: only for a land with a river for boats
    if (game.time < 1) clearView(flora(game.map), game.map, game.ents.filter((e) => e.kind === 'unit'));
    const trees = this.wood(game.map), jobs = [...new Set(wait)].map((f) => () => this.open(f, pins.has(f)).then(() => { const q = this.sheets.get(f); if (q) q.asked = true; })).concat(trees); if (!jobs.length) return null;
    // Six at a time and not all at once: so on a slow line one after the other is ready, and whoever waits sees it go on.
    let next = 0, ready = 0; told(0, jobs.length); const work = async () => { while (next < jobs.length) { await jobs[next++](); told(++ready, jobs.length); } };
    return Promise.all(Array.from({ length: 6 }, work));
  }
  // The trees of this land (js/grove.js): only their pictures are fetched, and those of the land before are let go. Gives a list of jobs, one for each that is missing.
  wood(map) {
    const want = new Set(flora(map).used.filter((k) => TREES[k] && this.man.nodes[k]).map((k) => this.man.nodes[k].file)); for (const k in TREES) { const m = this.man.nodes[k]; if (m && !want.has(m.file)) delete this.raw[m.file]; }
    return [...want].filter((f) => !this.raw[f]).map((f) => () => freshImage(BASE + f).then((img) => { this.raw[f] = img; }).catch(() => {}));
  }
  // Whoever may come into the battles of this campaign later (js/needs.js) is brought from the server while the story is told and while the game is being played, quietly, three at a time,
  // so that he is there when he comes. (Once all the figures of the game were fetched before the first battle: 270 MB, minutes behind the lamp.) Who is not in the list is fetched when he comes.
  async bring(campaign) {
    await lain(); // first what every battle needs
    const asked = this.had ||= new Set(), files = [...new Set((NEEDS[campaign] || []).filter((k) => UNITS[k]).flatMap((k) => this.sheetsOf(k)))].filter((f) => !this.sheets.has(f) && !asked.has(f)); for (const f of files) asked.add(f);
    let next = 0; const work = async () => { while (next < files.length) { const f = files[next++]; await this.calm(); if (!this.sheets.has(f)) { if (!this.faces.has(f)) await fresh(BASE + f, { priority: 'low' }).then((r) => r.arrayBuffer()).catch(() => { asked.delete(f); }); else { await this.open(f, false, { priority: 'low' }); const q = this.sheets.get(f); if (q && q.bad) asked.delete(f); if (q && !q.asked && !q.pin) this.sheets.delete(f); } } } }; // with his portrait in it: that is cut out and kept, so that he can be seen at once when he comes (meanwhile)
    await Promise.all([work(), work(), work()]);
  }
  // What a building may soon have to look like when it is struck: its fall.
  fall(e) { const looks = this.looks(kindOf(e), e.style || (this.ages[e.owner] || 1)), m = (this.man.falls || {})[looks[(e.look ?? e.id) % looks.length]]; if (m) this.sheet(m.file); }
  // Called for every picture of the game; once a second it looks round for what is needed and puts away what is not.
  attend(game) {
    const now = this.now = performance.now() / 1000;
    if (now < this.next && this.game === game) return;
    this.next = now + 1; this.game = game;
    const types = new Set(), wounded = new Set();
    for (const e of game.ents) {
      if (e.kind === 'unit') { if (!nearby(game, e, now)) continue; types.add(faceOf(e)); if ((e.def.boat || e.swim) && this.man.units.swimmer) types.add('swimmer'); if (e.def.boat) for (const k of [e.type, e.def.art].flatMap((t) => (t ? [t + '_laden', t + '_h', t + '_hurt'] : []))) if (this.man.units[k]) types.add(k); }
      else if (e.kind === 'building') {
        if (e.queue) for (const q of e.queue) if (UNITS[q.type]) { types.add(q.type); if (q.type === 'villager') types.add('villagerw'); } else if (q.type.startsWith('age')) this.siteSheets(+q.type.slice(3)); // in training: ready before he steps out
        const looks = this.looks(kindOf(e), e.style || this.ages[e.owner] || 1), key = looks[(e.look ?? e.id) % looks.length], grown = (this.man.grows || {})[key];
        if (grown && this.sheets.has(grown.file)) this.sheet(grown.file);
        if (e.hp < e.maxHp * 0.9 && e.built) wounded.add(key);
      }
    }
    for (const c of game.corpses) types.add(faceOf(c));
    if (LEAN && this.wild) for (const f of this.wild(game)) this.sheet(f); // the animals of this land; those of others are put away
    for (const k of types) this.need(k);
    for (const k of wounded) { const f = (this.man.falls || {})[k], h = this.man.hurts && this.man.hurts[k]; if (f) this.sheet(f.file); if (h) this.hurtSheet(k); }
    for (const age of new Set(this.ages)) this.siteSheets(age);
    this.sweep(now);
  }
  sweep(now) {
    for (const [f, q] of this.sheets) if (!q.pin && now - q.used > REST && (q.s || q.bad)) this.sheets.delete(f);
    for (const [k, q] of this.tinted) if (now - q.used > SEEN) this.tinted.delete(k);
    forget(now); this.full = 0;
    for (const [k, q] of this.frames) if (now - q.used > FRAME) this.frames.delete(k); else this.full += q.c.width * q.c.height * 4;
    if (this.full > ROOM) this.thin();
  }
  // Too many single frames: those not seen for longest go first.
  thin() {
    for (const [k, q] of [...this.frames].sort((a, b) => a[1].used - b[1].used)) { if (this.full < ROOM * 0.75 || this.now - q.used < 1.5) break; this.frames.delete(k); this.full -= q.c.width * q.c.height * 4; }
  }
  // For whoever measures: megabytes in sheets, dyed buildings and frames.
  kept() { let a = 0, b = 0, c = 0; for (const q of this.sheets.values()) if (q.s) a += q.s.bytes; for (const q of this.tinted.values()) b += q.c.width * q.c.height * 4; for (const q of this.frames.values()) c += q.c.width * q.c.height * 4; return [a, b, c].map((x) => Math.round(x / 1e5) / 10); }
  // A whole sheet of a building with the player's colour in place of the magenta marker, keeping the shading. Null while it is on its way.
  tint(file, owner, pixel) {
    const key = file + '|' + owner;
    let q = this.tinted.get(key);
    if (q) { q.used = this.now; return q.c; }
    const from = this.sheet(file); if (!from) return null;
    const w = from.s.width, h = from.s.height, c = document.createElement('canvas'), ctx = c.getContext('2d'); c.width = w; c.height = h;
    const id = ctx.createImageData(w, h);
    from.s.lay(new Uint32Array(id.data.buffer), w, 0, 0, 0, 0, w, h, this.dyeName(owner), (d) => this.dye(d, owner));
    ctx.putImageData(id, 0, 0);
    this.tinted.set(key, (q = { c: this.finish(c, pixel ? 0.5 * pixel : 1), used: this.now }));
    return q.c;
  }
  dyeName(owner, coat) { return (owner === null ? 'plain' : owner >= 0 ? DYES[owner - 10] || PLAYERS[owner].color : 'nobody') + (coat ? '+' : ''); }
  // One frame of a unit in the player's colour (owner null: as it is, without room round it). Only frames in use are kept, so big sheets do not fill a phone's memory.
  // Null while its sheet is on its way.
  tintFrame(file, owner, sx, sy, sw, sh, pixel, edge, blood = -1) {
    const place = '|' + sx + ',' + sy, key = file + '|' + owner + place;
    let q = this.frames.get(key);
    if (q) { q.used = q.q.used = this.now; return q.c; }
    const from = (this.sheets.get(file) || {}).s ? this.sheet(file) : this.minis.get(file + place) || this.sheet(file);
    if (!from) return null;
    if (this.frugal && this.spent > 3) return null; // enough new pictures were made for this frame (milliseconds): the caller shows the last one once more (js/render.js, the figures), so that a charge of a hundred men does not hold the game up
    const began = performance.now();
    const pad = owner === null ? 0 : 1, w = sw + 2 * pad, h = sh + 2 * pad, coat = file.startsWith('spearman'); // room for the dark edge
    const id = new ImageData(w, h), to = new Uint32Array(id.data.buffer), dye = owner === null ? null : (d) => this.dye(d, owner, coat);
    from.s.lay(to, w, pad, pad, from.mini ? 0 : sx, from.mini ? 0 : sy, sw, sh, this.dyeName(owner, coat), dye);
    if (from.under) this.fillIn(from, place, to, w, pad, sw, sh, owner, dye);
    if (blood >= 0) { const bare = new Uint32Array(w * h); from.s.lay(bare, w, pad, pad, from.mini ? 0 : sx, from.mini ? 0 : sy, sw, sh, this.dyeName(null), null); clot(bare, to, w, h, blood); } // seen without the players' colours: some are red
    if (edge) this.standOut(null, w, h, id); let c = bitmap(id); if (!c) { c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').putImageData(id, 0, 0); }
    q = { c: owner === null ? c : this.finish(c, 0.5 * pixel), used: this.now, q: from };
    this.frames.set(key, q); this.full += w * h * 4;
    if (this.full > ROOM) this.thin();
    this.spent = (this.spent || 0) + performance.now() - began;
    return q.c;
  }
  // A frame of a sheet as it is, ready to be drawn. n: which one
  plain(m, n) {
    const [sx, sy, sw, sh, ax, ay] = m.frames[n], img = this.tintFrame(m.file, null, sx, sy, sw, sh, m.pixel);
    return img && { img, pixel: m.pixel, sx: 0, sy: 0, sw, sh, ax, ay };
  }

  // Lift a figure off the ground: a little more light, a lit upper edge, and a dark line around it.
  standOut(ctx, w, h, id = ctx.getImageData(0, 0, w, h)) {
    const d = id.data, solid = new Uint8Array(w * h);
    for (let i = 0; i < w * h; i++) solid[i] = d[i * 4 + 3] > 200 ? 1 : 0;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x, n = i * 4, up = y > 0 && solid[i - w];
      if (solid[i]) {
        const lit = up ? 1.14 : 1.34, L = d[n] * 0.3 + d[n + 1] * 0.59 + d[n + 2] * 0.11;
        for (let c = 0; c < 3; c++) d[n + c] = (L + (d[n + c] - L) * 1.12) * lit + (up ? 3 : 14);
      } else if (up || (y < h - 1 && solid[i + w]) || (x > 0 && solid[i - 1]) || (x < w - 1 && solid[i + 1])) { d[n] = 16; d[n + 1] = 10; d[n + 2] = 8; d[n + 3] = 235; }
    }
    if (ctx) ctx.putImageData(id, 0, 0);
  }

  // Style pass: a dark outline around every sprite, for the looks that ask for one.
  finish(src, k = 1) {
    if (!LOOK.outline) return src;
    const c = document.createElement('canvas');
    c.width = src.width; c.height = src.height;
    const ctx = c.getContext('2d');
    for (const [dx, dy] of [[2, 0], [-2, 0], [0, 2], [0, -2], [1.5, 1.5], [-1.5, 1.5], [1.5, -1.5], [-1.5, -1.5]]) ctx.drawImage(src, dx * k, dy * k);
    ctx.globalCompositeOperation = 'source-in';
    ctx.fillStyle = LOOK.outline; ctx.fillRect(0, 0, c.width, c.height);
    ctx.globalCompositeOperation = 'source-over';
    ctx.drawImage(src, 0, 0);
    return c;
  }
  // Black cut-out of a sprite, used to cast its shadow on the ground.
  shade(file) {
    const key = 'shade|' + file, q = this.tinted.get(key);
    if (q) { q.used = this.now; return q.c; }
    const img = this.raw[file] || this.tint(file, -1), c = document.createElement('canvas');
    c.width = img.width; c.height = img.height;
    const ctx = c.getContext('2d');
    ctx.drawImage(img, 0, 0);
    ctx.globalCompositeOperation = 'source-in';
    ctx.fillStyle = '#0a0f08'; ctx.fillRect(0, 0, c.width, c.height);
    this.tinted.set(key, { c, used: this.now });
    return c;
  }

  // Frame of a unit animation. t is seconds since the animation started. u: the unit itself, for what differs from one to the next.
  // Besides idle, walk, attack, die and rot a sheet can have: guard (between blows), attack2 (every other blow), hurt (struck while on guard),
  // several idle frames, and for villagers hoe and fight. "times" in the manifest gives an animation's length in seconds.
  steps = new WeakMap(); // unit -> { at, run }: how far he is through a round of steps
  unitFrame(type, owner, dir, anim, t, speed = 2.3, u = null, now = 0) {
    let m = this.man.units[type];
    const bow = u && u.type === 'villager' && u.order && u.order.bow && anim !== 'die'; // out hunting with his bow
    if (bow && !m.anims.shoot) m = this.man.units.archer; // until the villagers' own pictures of it are there
    if ((m.files || [m.file]).some((f) => !/_gait\./.test(f) && (this.sheets.get(f) || {}).bad)) m = this.man.units[likeHim(type).slice(1).find((k) => this.man.units[k] && !(this.sheets.get(this.man.units[k].file) || {}).bad) || 'spearman']; // his pictures cannot be had
    let flip = false, d = dir;
    if (u && anim === 'idle' && t > 1.5 && u.def && !u.def.hero && !u.machine) { // a troop that waits is no parade: some stand turned a little, and a man on foot looks round now and then (only the picture)
      const foot = u.def.cls === 'inf' || u.def.cls === 'archer', k = (u.id * 31 + (foot ? Math.floor(now / (8 + (u.id % 6)) + u.id * 0.37) * 17 : 0)) % 11;
      if ((foot || u.def.cls === 'cav') && k < 4) d = (d + (k % 2 ? 1 : 7)) % 8;
    }
    if (!m.dirs.includes(d) && MIRROR[d] !== undefined) { d = MIRROR[d]; flip = true; }
    const fell = anim === 'die' && u && m.anims.rot && (UNITS[type] || {}).cls === 'cav' ? (u.id * 2654435761) >>> 0 : -1; // horsemen do not all fall alike: up to three ways, and half of them to the other side
    if (fell >= 0 && (fell >>> 9) & 1 && m.dirs.length === 8) { d = TURNED[d] ?? d; flip = !flip; }
    if (anim === 'net') { const [c, w, h] = NET; t %= c + w + h; if (!m.anims.cast || !m.anims.haul) anim = 'idle'; else if (t < c + w) { anim = 'cast'; t = Math.min(t, c * 0.99); } else { anim = 'haul'; t -= c + w; } } // a fishing boat: the net is cast, lies in the water, and comes in full
    const row = m.dirs.indexOf(d);
    let name = u && u.left && m.anims.left ? 'left' : anim; // a cart whose oxen have run off, a pack horse that is left behind
    if (anim === 'die' && m.anims.rot && t >= FALL) name = 'rot';
    else if (WORK[anim]) name = m.anims[WORK[anim]] ? WORK[anim] : (anim === 'hoe' || anim === 'reap') && m.anims.forage ? 'forage' : 'attack';
    if (anim === 'carve' && !m.anims.carve) { name = m.anims.reap ? 'reap' : 'guard'; t = 0; } // at a carcass: until his own pictures are there the one harvest picture without corn
    const times = m.times || {}, id = u ? u.id : 0;
    if (anim === 'attack') {
      if (m.anims.fight) name = 'fight'; else if (m.anims.attack2 && u && (u.blow + id) % 2) name = 'attack2';
      const long = times[bow && m.anims.shoot ? 'shoot' : name];
      if (t >= (long || 0.55)) { name = m.anims.wind && t < times.attack + times.wind ? 'wind' : m.anims.guard ? 'guard' : 'idle'; t -= times.attack || 0.55; } // wind: a stone thrower is hauled down again
    }
    if (anim === 'guard' && !m.anims.guard) name = 'idle';
    const laden = u && u.carry && u.carry.n >= 1 && m.heads; // a load on his head
    if (anim === 'build' && m.anims.build2 && (id >> 1) % 2) name = 'build2';
    else if (laden && anim === 'walk') name = 'haul';
    else if (name === 'idle' && m.anims.idle3 && !laden && id % 3 && (t > 2 || now < 9)) name = 'idle' + (id % 3 + 1); // men at rest do not all stand alike
    if (u && m.anims.hurt && (name === 'guard' || name.startsWith('idle')) && u.lastHit && now - u.lastHit < (times.hurt || 0.35)) { name = 'hurt'; t = now - u.lastHit; }
    const own = bow && m.anims.shoot && { fight: 'shoot', guard: 'aim', walk: 'stalk', haul: 'stalk' }[name]; if (own) name = own;
    const base = name === 'walk' ? '' : name === 'haul' && anim === 'walk' ? 'haul' : null, foot = base !== null && (m.anims[base + 'run'] || m.anims[base + 'march']) && m.pace && !!this.sheet(m.files[m.files.length - 1]), step = foot && u && this.steps.get(u); // true walk or true run; `steps` is kept by stride() in js/render.js. While that sheet is on its way he goes in his old walk: without a picture he would glide in the last one, standing
    const way2 = m.anims[base + 'run'] && ((step ? step.run : speed > (m.pace.at || 1.25)) || !m.anims[base + 'march']) ? 'run' : !base && m.anims.amble && (step ? step.slow : speed < m.pace.slow) ? 'amble' : 'march'; if (foot) name = base + way2;
    const way = fell >= 0 && ['', '_a', '_b'][(fell >>> 13) % 3];
    const [start, count] = (way && m.anims[name + way]) || m.anims[name] || m.anims.idle;
    let f = 0;
    if (name === 'rot') { while (f < count - 1 && t >= ROT[f + 1]) f++; }
    else if (WORK[anim]) f = Math.floor((t / 1.1) * count) % count;
    else if (name.startsWith('idle') || name === 'guard' || name === 'aim') f = laden && name === 'idle' ? 0 : Math.floor(((t + id * 1.7) / ((times[name] || (name === 'guard' ? 1.2 : 2.8)) * (u && u.def && u.def.cls !== 'villager' ? 0.86 + (id % 7) * 0.05 : 1))) * count) % count; // nobody breathes in step with the others
    else if ((name === 'cast' || name === 'haul') && anim !== 'walk') f = Math.min(count - 1, Math.floor((t / NET[name === 'cast' ? 0 : 2]) * count));
    else if (name === 'wind') f = Math.min(count - 1, Math.floor((t / times.wind) * count));
    else if (name === 'hurt') f = Math.min(count - 1, Math.floor((t / (times.hurt || 0.35)) * count));
    else if (name === 'land') f = Math.min(count - 1, Math.floor(t * count)); // a swimmer finds ground and wades out: t from 0 to 1 (js/boatview.js)
    else if (foot) f = step ? Math.floor(step.at * count) % count : Math.floor(t * speed * m.pace[way2] + ((id * 0.618) % 1) * count) % count;
    else if (anim === 'walk') f = Math.floor(t * speed * (PACE[type] || 5.7) + ((id * 0.618) % 1) * count) % count; // each at another point of the step
    else if (anim === 'attack') f = Math.min(count - 1, Math.floor((t / (times[name] || 0.55)) * count));
    else if (anim === 'die') f = Math.min(count - 1, Math.floor((t / (m.anims.rot ? FALL : 0.5)) * count));
    if (u && foot && m.anims.rush) { const o = m.anims.walk[0], k = Math.floor(f / 2), g = stir(u, m, 'walk', o, k); if (g !== k) f = o + g - start; } // animals: the last steps of a charge are 8 pictures, and lie where they lay when the walk had 8 too
    else if (u) f = stir(u, m, name, start, f); // the last steps of a charge: js/charge.js
    if (m.frames) { // trimmed frames packed in an atlas, drawn pixel for pixel
      const [sx, sy, sw, sh, ax, ay, part] = m.frames[row * (m.frames.length / m.dirs.length) + start + f], img = this.tintFrame(part ? m.files[part] : m.file, owner, sx, sy, sw, sh, m.pixel, name !== 'rot', anim === 'die' && m.anims.rot ? (name === 'rot' ? f : 0) : -1);
      return img && { img, sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, flip, pixel: m.pixel, head: laden && (m.heads[start + f] || [])[row], row };
    }
    return { img: this.tint(m.file, owner), sx: (start + f) * m.fw, sy: row * m.fh, sw: m.fw, sh: m.fh, ax: m.ax, ay: m.ay, flip };
  }
  // Whoever comes into a battle from one moment to the next, while his sheets are still on their way: until then he stands there as in his portrait, whose picture is always at hand (minis); if even that has never been cut,
  // as somebody like him: a rider as a rider, an elephant as an elephant, never a chariot or a cart as a man on foot. If there is nobody like him either, only his shadow is drawn (js/render.js).
  meanwhile(type, owner) {
    const d = UNITS[type] || {}; if (d.boat) return null; // js/boatview.js
    for (const k of likeHim(type)) {
      const m = k && this.man.units[k]; if (!m || !m.frames) continue; const x = (CROPS[k] || CROPS.villager)[0], f = m.frames[m.dirs.indexOf(x) * (m.frames.length / m.dirs.length) + m.anims.idle[0]]; if (!f) continue;
      const file = this.fileOf(m, f); if (!(this.sheets.get(file) || {}).s && !this.minis.has(file + '|' + f[0] + ',' + f[1])) continue;
      const [sx, sy, sw, sh, ax, ay] = f, img = this.tintFrame(file, owner, sx, sy, sw, sh, m.pixel, true); if (img) return { img, sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel, row: m.dirs.indexOf(x) };
    }
    return null;
  }
  // What a villager carries on his head, seen from the same side as he is.
  headLoad(u, row) {
    const m = this.man.units[faceOf(u)], k = ['food', 'wood', 'stone', 'iron'].indexOf(u.carry.res);
    const [sx, sy, sw, sh, ax, ay, part] = m.frames[row * (m.frames.length / m.dirs.length) + (u.carry.meat && m.anims.bundle ? m.anims.bundle[0] : m.anims.load[0] + k)], img = this.tintFrame(part ? m.files[part] : m.file, u.owner, sx, sy, sw, sh, m.pixel, true);
    return img && { img, sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel };
  }
  decays(type) { return !!this.man.units[type].anims.rot; }
  // height of a unit above its feet, for health bars
  unitTop(type) { const m = this.man.units[type]; return m.top || m.ay / 2 - 2; }
  // height of a building or resource above its centre
  tallness(e) {
    const f = e.kind === 'building' ? this.building(kindOf(e), e.owner, e.look ?? e.id, e.style) : this.node(e);
    return f.pixel ? f.ay / f.pixel : f.ay / 2;
  }
  // Pool of blood for units whose sheets have none of their own.
  bloodPool() {
    if (this.pool) return this.pool;
    const c = document.createElement('canvas');
    c.width = 40; c.height = 20;
    const ctx = c.getContext('2d');
    for (let y = 0; y < 20; y++) for (let x = 0; x < 40; x++) {
      const dx = (x - 19.5) / 18, dy = (y - 9.5) / 8.5, a = Math.atan2(dy, dx);
      const r = Math.hypot(dx, dy) / (0.82 + 0.12 * Math.sin(a * 3 + 1) + 0.09 * Math.sin(a * 7));
      if (r < 1) { ctx.fillStyle = r > 0.86 ? '#350807' : dy < -0.2 && dx < 0.1 ? '#5e120d' : '#4a0d0a'; ctx.fillRect(x, y, 1, 1); }
    }
    return (this.pool = c);
  }
  // The pictures a building can have: its several looks (house, house2, house3) in the style of the age (house_a2), or the older style if there is none.
  looks(type, age) {
    if (BUILDINGS[type] && BUILDINGS[type].wharf) { // one picture for each way it looks out over the water (js/dock.js), in the style of the age; until they are there the hut of the fishermen
      const B = this.man.buildings; return this.around[type + age] ||= FACES.map((f) => { for (const g of [f, '']) for (let a = age; a > 0; a--) { const n = a > 1 ? '_a' + a : '', k = [type + g + n, type + n + g].find((q) => B[q]); if (k) return k; } return B.fisherhut ? 'fisherhut' : 'tower'; });
    }
    if (this.man.buildings[type + 0]) return this.around[type] ||= [0, 1, 2, 3, 4, 5, 6, 7].map((k) => type + k); // the great gun: one for each way it looks
    const all = [type, type + 2, type + 3, type + 4];
    for (let a = age; a > 1; a--) { const l = all.map((k) => k + '_a' + a).filter((k) => this.man.buildings[k]); if (l.length) return l; }
    const l = all.filter((k) => this.man.buildings[k]);
    return l.length ? l : [Object.keys(this.man.buildings).find((k) => k.startsWith(type + '_a')) || 'tower'];
  }
  building(type, owner, variant = 0, age = this.ages[owner] || 1) {
    const looks = this.looks(type, age);
    const end = BUILDINGS[type]?.line && variant > 15 && this.wallEnd(looks[0], owner, variant, 0); if (end) return end;
    const m = this.man.buildings[looks[variant % looks.length]], img = this.tint(m.file, owner, m.pixel);
    if (m.frames) { // a wall: one picture for each way its neighbours can stand (1: west, 2: east, 4: north, 8: south, added up)
      const [sx, sy, sw, sh, ax, ay] = m.frames[variant % m.frames.length];
      return { img, file: m.file, pixel: m.pixel, sx, sy, sw, sh, ax, ay };
    }
    return { img, file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax, ay: m.ay };
  }
  // The end of a wall in open ground (tools/blender/wallends.py): whole, battered, broken for a neighbour in the west, east, north or south. Null while loading or when that wall has none.
  wallEnd(key, owner, look, bad) {
    const m = this.man.buildings[key.replace(/^(wall|fence)/, '$1_end')], way = { 1: 0, 2: 3, 4: 6, 8: 9 }[look & 15], f = m && way !== undefined && this.sheet(m.file) && this.site(m, owner, way + bad); // a wall hit before it was ever drawn has no look yet
    return f ? { ...f, file: m.file + look + bad } : null;
  }
  // Stage of a building's collapse; the last one is the ruin that stays. Null while the picture is still loading.
  ruin(r) {
    const looks = this.looks(kindOf(r), r.age || 1), m = (this.man.falls || {})[looks[r.look % looks.length]];
    if (!m || !this.sheet(m.file)) return null;
    const n = m.frames.length, from = n === 6 && (this.man.hurts || {})[looks[r.look % looks.length]] ? 1 : 0; // the first picture shows it all but whole: it was already broken
    const [sx, sy, sw, sh, ax, ay] = m.frames[m.times ? Math.max(0, m.times.findLastIndex((q) => q <= r.t)) /* a wall of stone: js/marks.js, wallFalls */ : Math.min(n - 1, from + Math.floor((r.t / COLLAPSE) * (n - from)))], img = this.tintFrame(m.file, r.owner, sx, sy, sw, sh, m.pixel);
    return img && { img, sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel };
  }
  // The same stage by stage, for its fall (js/marks.js): how many pictures, and the first that is used; then one of them.
  stagesOf(r) {
    const looks = this.looks(kindOf(r), r.age || 1), key = looks[r.look % looks.length], m = (this.man.falls || {})[key]; if (!m || !this.sheet(m.file)) return null;
    return { m, n: m.frames.length, from: m.frames.length === 6 && (this.man.hurts || {})[key] ? 1 : 0 };
  }
  fallAt(r, i) { const s = this.stagesOf(r); return s && this.site(s.m, r.owner, i); }
  // A building that has suffered (tools/blender/hurt.py): bad is 1 for battered, 2 for broken; ways: how the neighbours of a wall stand.
  // Null while the picture is loading or when there is none: then the whole building is shown.
  hurt(e, variant, bad, open = false) {
    const looks = this.looks(kindOf(e), e.style || this.ages[e.owner] || 1), key = looks[variant % looks.length], end = e.def.line && variant > 15 && this.wallEnd(key, e.owner, variant, bad); if (end) return end;
    const m = this.hurtSheet(key); if (!m) return null;
    const n = m.frames.length;
    return this.site(m, e.owner, e.type === 'farm' ? bad - 1 : m.per ? (variant % (n / m.per)) * m.per + bad - 1 : bad - 1 + (open && n > 2 ? 2 : 0));
  }
  hurtSheet(key) {
    const m = (this.man.hurts || {})[key], q = m && this.sheet(m.file);
    if (!q) return null;
    if (!q.under) { // where the hurt building looks like the whole one its sheet only holds a mark (opacity 2): which part of the whole picture lies under each frame
      q.under = new Map(); const mark = q.s.colours; q.marks = new Set(); if (mark) for (let k = 0; k < 256; k++) if (mark[k * 4 + 3] === 2) q.marks.add(k);
      m.frames.forEach(([sx, sy, , , ax, ay], n) => {
        const b = this.man.buildings[key.startsWith('gate') && n > 1 ? key.replace(/^gate_./, '$&_open') : key]; if (!b) return;
        const f = b.frames ? b.frames[Math.floor(n / (m.per || 1)) % b.frames.length] : [0, 0, b.w, b.h, b.ax, b.ay];
        q.under.set('|' + sx + ',' + sy, { file: b.file, f, dx: ax - f[4], dy: ay - f[5], sx, sy });
      });
    }
    return m;
  }
  fillIn(q, place, to, W, pad, sw, sh, owner, dye) {
    const u = q.under.get(place), whole = u && this.sheet(u.file); if (!whole) return;
    const { f, dx, dy } = u, S = whole.s, all = new Uint32Array(f[2] * f[3]), H = q.s, own = H.raw(u.sx, u.sy, sw, sh);
    S.lay(all, f[2], 0, 0, f[0], f[1], f[2], f[3], this.dyeName(owner), dye);
    for (let j = 0; j < sh; j++) for (let i = 0; i < sw; i++) {
      const mark = H.full ? own[j * sw + i] >>> 24 === 2 : q.marks.has(own[j * sw + i]);
      if (!mark) continue;
      const x = i - dx, y = j - dy; to[(j + pad) * W + i + pad] = x >= 0 && y >= 0 && x < f[2] && y < f[3] ? all[y * f[2] + x] : 0;
    }
  }
  // Where a hurt building burns, in map pixels from its foot: [x, y, size] in the order in which the fires catch. Every place is solid roof or
  // wall in the battered and in the broken picture (tools/fireplaces.py), so a fire that has caught can stay where it is. Null when nothing is known.
  fires(e, variant) {
    const looks = this.looks(kindOf(e), e.style || this.ages[e.owner] || 1), m = (this.man.hurts || {})[looks[variant % looks.length]];
    return (m && m.burns && m.burns.length && m.burns) || null;
  }
  // Pictures of the building site (tools/blender/rise.py): those of the ages now reached are at hand, and of one that is about to begin.
  siteSheets(age) {
    const all = this.man.rises || {}, old = (k) => (k.match(/_a(\d)(_[lur])?$/) || [0, 1])[1], dry = !this.game || !navigable(this.game);
    for (const k in all) if ((+old(k) === age && !(dry && k.startsWith('dock'))) || k.startsWith('mend')) this.sheet(all[k].file);
  }
  fetchRise(m) { return !!this.sheet(m.file); }
  // How far a building has come, as the number of a picture: -1 while its pictures are still loading.
  riseStage(e, look) {
    const age = e.style || this.ages[e.owner] || 1, looks = this.looks(e.type, age), m = (this.man.rises || {})[looks[look % looks.length]];
    if (!m) return -1;
    if (!this.sheet(m.file)) return -1;
    const n = m.per || m.frames.length, from = { 2: [0, 0.45], 4: [0, 0.1, 0.36, 0.68], 6: [0, 0.06, 0.24, 0.43, 0.62, 0.81] }[n];
    let k = 0;
    while (k < n - 1 && e.progress >= from[k + 1]) k++;
    return k;
  }
  // per: a wall has its stages for each of the 16 ways its neighbours can stand, one after the other
  rise(e, look, stage) {
    const looks = this.looks(e.type, e.style || this.ages[e.owner] || 1), m = this.man.rises[looks[look % looks.length]];
    return m && this.sheet(m.file) ? this.site(m, e.owner, m.per ? (look % 16) * m.per + stage : stage) : null;
  }
  // The bit of scaffolding that stands against a building while it is mended.
  mend(e) {
    const m = (this.man.rises || {})['mend' + (e.w && e.w !== e.h ? (e.w > e.h ? 'x' : 'y') : e.size)];
    return m && this.sheet(m.file) ? this.site(m, e.owner, 0) : null;
  }
  site(m, owner, n) {
    const [sx, sy, sw, sh, ax, ay] = m.frames[Math.min(n, m.frames.length - 1)], img = this.tintFrame(m.file, owner, sx, sy, sw, sh, m.pixel);
    return img && { img, sx: 0, sy: 0, sw: sw + 2, sh: sh + 2, ax: ax + 1, ay: ay + 1, pixel: m.pixel };
  }
  treeKind(e) { const k = this.trees && e.tx !== undefined ? this.trees[e.ty * this.across + e.tx] : e.variant; return this.raw[(this.man.nodes[PICS[k]] || {}).file] ? k : [1, 5, 8].includes(e.variant) ? 9 : e.variant; } // js/grove.js
  // Rocks and fruit bushes stand in clusters, and each has three looks (stone, stone2, stone3), so that a row is not one picture again and again.
  nodeName(e) {
    if (e.type === 'tree') return PICS[this.treeKind(e)];
    const n = e.x === undefined ? 0 : ((e.x | 0) + (e.y | 0) + ((e.x | 0) >> 1)) % 3, name = n > 0 ? e.type + (n + 1) : e.type;
    return this.man.nodes[name] ? name : e.type;
  }
  node(e) {
    const m = this.man.nodes[this.nodeName(e)];
    if (!m) return null; // no picture for it
    let img = this.raw[m.file]; const off = e.type === 'tree' && e.tx !== undefined ? aside(e.tx, e.ty) : null; // a little beside the middle of its tile
    if (LOOK.outline) { const key = 'o|' + m.file; let q = this.tinted.get(key); if (!q) this.tinted.set(key, (q = { c: this.finish(img, m.pixel ? 0.5 * m.pixel : 1) })); q.used = this.now; img = q.c; }
    if (e.type === 'stone' && this.crag === 'basalt' && img) img = this.basalt(img, m.file);
    return { img, file: m.file, pixel: m.pixel, sx: 0, sy: 0, sw: m.w, sh: m.h, ax: m.ax - (off ? off[0] * m.pixel : 0), ay: m.ay - (off ? off[1] * m.pixel : 0), cut: LOOK.outline || !TREES[m.file.slice(0, -4)] ? null : TREES[m.file.slice(0, -4)].cut };
  }

  // In the Sahyadri every rock is black basalt: the pale one is darkened there.
  basalt(img, file) {
    const key = 'basalt|' + file; let q = this.tinted.get(key);
    if (!q) {
      const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = img.width; c.height = img.height; x.drawImage(img, 0, 0);
      x.globalCompositeOperation = 'multiply'; x.fillStyle = 'rgb(196,184,178)'; x.fillRect(0, 0, c.width, c.height); x.globalCompositeOperation = 'destination-in'; x.drawImage(img, 0, 0);
      this.tinted.set(key, q = { c });
    }
    q.used = this.now; return q.c;
  }

  // Pictures of things being used up (tools/blender/stages.py): one frame of a tree, rock, fruit bush or rice field. Null while it is still loading.
  stage(name, n, owner = -1) {
    const m = (this.man.stages || {})[name];
    if (!m) return null;
    this.open(m.file, true); // a felled tree must not stand up again: once used, it stays
    return owner >= 0 ? this.site(m, owner, n) : this.plain(m, n);
  }

  // A portrait asked for before its sheet was there: it is put in its places on the page as soon as it can be cut.
  portrait(type) {
    this.awaited ||= new Set(); if (this.awaited.has(type)) return; this.awaited.add(type);
    const f = this.faceFile(type), seen = [...document.querySelectorAll(`img[data-pic^="unit:${type}:"]`)].some((i) => i.checkVisibility?.() ?? true);
    (this.calmed || this.landed ? this.open(f) : later(seen ? 0 : 6, (more) => this.open(f, false, more))).then(() => { this.awaited.delete(type); for (const i of document.querySelectorAll(`img[data-pic^="unit:${type}:"]`)) if (!i.getAttribute('src')) i.src = this.icon(...i.dataset.pic.split(':')); });
  }
  // Square picture for buttons and the selection panel: people from the waist up, buildings on their own ground.
  beast() { return null; }
  icon(kind, type, owner = 0, age = this.ages[owner] || 1, wide = '') {
    if (type === 'sangascars') type = 'sanga'; if (kind === 'unit' && faced(type)) return pic('assets/faces/' + type + '.webp'); // the leaders have a portrait of their own (tools/blender/busts.py)
    const key = kind + type + owner + (kind === 'building' ? 'a' + age : '') + wide;
    if (this.icons.has(key)) return this.icons.get(key);
    const tile = wide === 'tile', S = tile ? 180 : wide ? 272 : 120, T = tile ? 116 : wide ? 88 : S, c = document.createElement('canvas'); // wide: a view across, for a button two tiles long
    c.width = S; c.height = T;
    const ctx = c.getContext('2d'), crop = kind === 'unit' && ((!UNITS[type]?.great && SMALL[UNITS[type]?.art || type]) || CROPS[type] || CROPS.villager);
    let s, x, y, w; // the part of the picture to show, in its own pixels
    if (kind === 'unit') s = this.unitFrame(type, owner, crop[0], 'idle', 0);
    else if (kind === 'beast') s = this.beast(type); // set by js/life.js
    else if (kind === 'building') s = clad(this, type, +owner, BUILDINGS[type]?.line ? 3 : 0, +age, this.building(type, owner, BUILDINGS[type]?.line ? 3 : 0, +age));
    else s = this.node({ type, variant: +owner || 0 }); // for a tree, owner is its kind
    if (!s || !s.img) { if (kind === 'unit') this.portrait(type); return ''; }
    const tmp = document.createElement('canvas');
    tmp.width = s.sw; tmp.height = s.sh;
    const tc = tmp.getContext('2d', { willReadFrequently: true });
    if (s.flip) { tc.translate(s.sw, 0); tc.scale(-1, 1); }
    tc.drawImage(s.img, s.sx, s.sy, s.sw, s.sh, 0, 0, s.sw, s.sh);
    const px = s.pixel || 2;
    if (crop) { w = crop[3] * px; x = (s.flip ? s.sw - s.ax : s.ax) + crop[1] * px - w / 2; y = s.ay - crop[2] * px; }
    else { // all of it, without the shadow, a little above the middle where the name does not cover it
      const d = tc.getImageData(0, 0, s.sw, s.sh).data;
      let x0 = s.sw, y0 = s.sh, x1 = 0, y1 = 0;
      for (let j = 0; j < s.sh; j += 2) for (let i = 0; i < s.sw; i += 2) if (d[(j * s.sw + i) * 4 + 3] > 200) { x0 = Math.min(x0, i); x1 = Math.max(x1, i); y0 = Math.min(y0, j); y1 = Math.max(y1, j); }
      w = Math.max((x1 - x0) * 1.06, (y1 - y0) * 1.18); x = (x0 + x1 - w) / 2; y = (y0 + y1) / 2 - w * 0.47;
      if (tile) { w = Math.max((x1 - x0) * 1.08, (y1 - y0) * 1.12 * S / T); x = (x0 + x1 - w) / 2; y = (y0 + y1) / 2 - w * T / S * 0.5; } // the whole building, roof and all, in a tile that is broader than high
      else if (wide) { w = (y1 - y0) * 0.98 * S / T; x = (x0 + x1 - w) / 2; y = y0 - 4; }
    }
    const k = S / w, ground = this.raw['../ground/' + (kind === 'unit' ? 'drygrass' : 'grass') + '.png'];
    if (ground) ctx.drawImage(ground, 40, 40, S * 1.6, S * 1.6, 0, 0, S, S);
    let g = ctx.createRadialGradient(S * 0.42, S * 0.4, S * 0.1, S * 0.5, S * 0.5, S * 0.78);
    if (kind === 'unit' && UNITS[type] && UNITS[type].boat) { g.addColorStop(0, 'rgba(150,208,220,0.94)'); g.addColorStop(0.55, 'rgba(52,140,168,0.92)'); g.addColorStop(1, 'rgba(14,58,84,0.95)'); } // on the water
    else if (kind === 'unit') { g.addColorStop(0, 'rgba(206,188,128,0.94)'); g.addColorStop(0.55, 'rgba(120,112,62,0.92)'); g.addColorStop(1, 'rgba(38,34,18,0.95)'); }
    else { g.addColorStop(0, 'rgba(255,236,170,0.28)'); g.addColorStop(0.5, 'rgba(90,80,30,0.12)'); g.addColorStop(1, 'rgba(16,14,6,0.72)'); }
    ctx.fillStyle = g; ctx.fillRect(0, 0, S, T);
    // enlarge by a whole number first, then reduce, so that every pixel of the sprite stays the same size
    const n = Math.max(1, Math.ceil(k)), big = document.createElement('canvas');
    big.width = big.height = Math.round(w * n);
    const bc = big.getContext('2d');
    bc.imageSmoothingEnabled = false; bc.drawImage(tmp, -x * n, -y * n, s.sw * n, s.sh * n);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high'; ctx.drawImage(big, 0, 0, S, S);
    const url = c.toDataURL();
    this.icons.set(key, url); if (s.late) s.late.then((q) => { if (!q || this.icons.get(key) !== url) return; this.icons.delete(key); for (const i of document.querySelectorAll(`img[data-pic^="building:${type}:"]`)) i.src = this.icon(...i.dataset.pic.split(':')); }); // its cloth has come (js/cloths.js)
    return url;
  }
}
