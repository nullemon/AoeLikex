// ACCESSIBILITY (the owner, 29 December 2026): no words stand on the screen for what is spoken, unless somebody wants them. All of this is off until it is chosen, and is remembered in the browser.
// The page is reached from the menu of a battle and from the page Sound of the first screen. js/audio.js and js/cries.js tell heard() of every sound before they ask whether the sound is on: whoever has it off can still read it.
//   captions   what is said and heard, in English, with the side it comes from      flash    a steady light at the edge of the window on the side where your people are attacked
//   longer     messages stay three times as long                                      aloud    messages are read out by the voice of the computer
//   calm       less movement: as if the system had asked for it                       hold     Backspace stops the time: look and give orders in peace, again Backspace goes on
//   edge       the pointer at the edge of the window does not move the view
const KEY = 'age-of-india-access', $ = (id) => document.getElementById(id);
export const ACCESS = { captions: 0, flash: 0, longer: 0, aloud: 0, calm: 0, hold: 0, edge: 0 };
try { const was = JSON.parse(localStorage.getItem(KEY)); for (const k in ACCESS) if (was && was[k]) ACCESS[k] = 1; } catch (e) { /* storage unavailable, or no browser */ }

// Less movement: whoever asks whether the system wants it hears of this choice as well, also those who asked at the start.
if (typeof matchMedia === 'function') { const real = matchMedia.bind(globalThis); globalThis.matchMedia = (q) => { const m = real(q); return /reduced-motion: *reduce/.test(q) ? new Proxy(m, { get: (t, k) => (k === 'matches' ? !!ACCESS.calm || t.matches : typeof t[k] === 'function' ? t[k].bind(t) : t[k]) }) : m; }; }

const SAID = { // what the words of js/cries.js mean
  abhidravata: 'Attack!', tishtha: 'Stand!', praharata: 'Strike!', grihnita: 'Take them!', jahi: 'Strike him!', maro: 'Strike!', aagebadho: 'Forward!', hamla: 'Attack!', edu: 'Take up arms!', vidu: 'Let fly!', gir: 'Take them!', bikoshid: 'Fight on!', alala: 'War cry', eleleu: 'War cry',
  kim: 'What is it?', ajna: 'Your orders?', karyam: 'What is to be done?', hukm: 'Your orders?', kyahukm: 'What are your orders?', hazirhun: 'I am here', kahiye: 'Please say', kyakarna: 'What is to be done?', enna: 'What is it?', anai: 'Your orders?', farman: 'Your orders?', amade: 'Ready', keleue: 'Command!', tidei: 'What is needed?',
  gacchami: 'I am going', astu: 'So be it', yathajna: 'As you order', johukm: 'As you command', chaltehain: 'We are going', abhichale: 'Going at once', jatahun: 'I am going', jatihun: 'I am going', thikhai: 'All right', celvom: 'We are going', nandru: 'Good', avvare: 'So be it', baram: 'I am going', ravim: 'We are going', kunam: 'I will do it', chalo: 'Come on!', taiyar: 'Ready!', meresath: 'With me!', iomen: 'We are going', estai: 'It will be done', poiesomen: 'We will do it',
  karomi: 'I am doing it', anayami: 'I will bring it', latahun: 'I will bring it', latihun: 'I will bring it', kartahun: 'I am doing it', kartihun: 'I am doing it', jiabhi: 'Yes, at once', racayami: 'I am building', karishyami: 'I will do it', banate: 'We are building', banjaega: 'It will be built',
};
const SOUND = { alarm: 'Conch: you are attacked', tutari: 'War horn', cannon: 'Cannon fire', greatgun: 'A great gun fires', collapse: 'A building falls', clothfall: 'A tent falls', ramming: 'A gate is being broken', matchlock: 'Gunshots', shoot: 'Arrows', sword: 'Swords', sabre: 'Swords', built: 'Building finished', trained: 'A new soldier is ready', learned: 'A study is finished', lookout: 'Bell: strangers seen', bell: 'A bell', thunder: 'Thunder', elephantfall: 'An elephant falls', horsefall: 'A horse falls', gate_open: 'A gate opens', coins: 'Coins', victory: 'Drums of victory', defeat: 'Sad drums', error: 'That is not possible', peacock: 'A peacock calls', tusk: 'An elephant trumpets' };
const LOUD = new Set(['alarm', 'tutari', 'greatgun', 'collapse', 'lookout', 'victory', 'defeat']), last = {}; let app = null, box = null, light = null;

const side = (x, y) => { const R = app && app.renderer; if (x === undefined || !R || !app.game) return ''; const [sx, sy] = R.project(x, y); return sx < 0 ? ', to the left' : sx > R.vw ? ', to the right' : sy < 0 ? ', above' : sy > R.vh ? ', below' : ''; };
function line(text, kind = '', stay = 3400) {
  const same = [...box.children].find((c) => c.textContent === text); if (same) return;
  const d = document.createElement('p'); d.textContent = text; d.className = kind; box.append(d); while (box.children.length > 3) ([...box.children].find((c) => !c.className) || box.firstChild).remove();
  setTimeout(() => d.remove(), stay * (ACCESS.longer ? 2 : 1));
}
export function heard(name, x, y) { // a sound of the game
  if (!ACCESS.captions || !box || !app.game || app.paused || !SOUND[name]) return; const t = performance.now(), where = side(x, y); if (!LOUD.has(name) && where) return; // small noises only where one looks
  if (t - (last[name] || -1e9) < (LOUD.has(name) ? 3000 : 9000)) return; last[name] = t; line(SOUND[name] + where, LOUD.has(name) ? 'great' : '', LOUD.has(name) ? 6000 : 3000);
}
export function said(word, who, x, y) { if (ACCESS.captions && box && SAID[word]) line(`${who}: “${SAID[word]}”`, '', 2600); }
export function struck(x, y) { // your people are attacked there
  if (!ACCESS.flash || !light) return; const R = app.renderer, [sx, sy] = R.project(x, y), dx = sx / R.vw - 0.5, dy = sy / R.vh - 0.5, at = Math.max(Math.abs(dx), Math.abs(dy)) < 0.5 ? 'all' : Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'left' : 'right') : dy < 0 ? 'top' : 'bottom';
  light.className = at; light.hidden = false; clearTimeout(light.off); light.off = setTimeout(() => { light.hidden = true; }, 5000); // it comes and stays and goes: nothing blinks, for the sake of those whom blinking makes ill
}
export const slow = (stay) => (ACCESS.longer ? stay * 3 : stay);
export function read(text, bad) { if (!ACCESS.aloud || !globalThis.speechSynthesis) return; const s = speechSynthesis; if (bad) s.cancel(); if (s.pending) return; const u = new SpeechSynthesisUtterance(text); u.lang = 'en'; s.speak(u); }

const ROWS = [['captions', 'Captions for voices and sounds', 'What is said and heard, in English'], ['flash', 'Light when you are attacked', 'A red edge shows from which side'], ['longer', 'Messages stay longer', 'Three times as long'], ['aloud', 'Read messages aloud', 'By the voice of your computer'],
  ['large', 'Large letters and buttons', ''], ['clear', 'Clear colours', 'For the colour-blind'], ['calm', 'Less movement', 'Pictures and pages stand still'], ['hold', 'Stop the time with Backspace', 'Give orders in peace, then go on'], ['edge', 'Window edge does not move the map', 'Use the keys or the small map']];
export function accessPage(a, front) {
  app = a; box = document.createElement('div'); box.id = 'captions'; box.setAttribute('role', 'log'); light = document.createElement('i'); light.id = 'struck'; light.hidden = true; $('hud').append(box, light);
  const at = document.createElement('div'); at.id = 'menu-access'; at.className = 'sheet closed'; at.hidden = true; at.innerHTML = '<h2>Accessibility</h2><div class="tale"></div><button id="btn-access-back" class="primary" type="button">Back</button>'; $('menu-sound').after(at);
  const on = (k) => (k === 'large' ? !!app.large : k === 'clear' ? document.documentElement.classList.contains('eyes') : !!ACCESS[k]), all = [];
  const show = () => { for (const [b, k] of all) { b.setAttribute('aria-checked', on(k)); b.lastChild.textContent = on(k) ? 'on' : 'off'; } document.documentElement.classList.toggle('calm', !!ACCESS.calm); if (!ACCESS.hold) hold(false); if (!ACCESS.captions) box.replaceChildren(); };
  for (const [k, name, says] of ROWS) {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'plain'; b.setAttribute('role', 'switch'); b.dataset.access = k; const t = document.createElement('span'); t.textContent = name; if (says) t.append(Object.assign(document.createElement('small'), { textContent: says })); b.append(t, document.createElement('b'));
    b.addEventListener('click', () => { if (k === 'large') $('btn-text').click(); else if (k === 'clear') $('btn-eyes').click(); else { ACCESS[k] = ACCESS[k] ? 0 : 1; try { localStorage.setItem(KEY, JSON.stringify(ACCESS)); } catch (e) { /* storage unavailable */ } } show(); if (k === 'aloud') read('Messages are read aloud.'); });
    at.querySelector('.tale').append(b); all.push([b, k]);
  }
  let from = null; app.showAccess = (open) => { if (open) { from = $('menu-sound').hidden ? null : 'sound'; if (from) $('menu-sound').hidden = true; show(); front(app, false); at.hidden = false; at.querySelector('button').focus({ focusVisible: false }); } else if (!at.hidden) { at.hidden = true; if (from) $('menu-sound').hidden = false; else front(app, true); } };
  $('btn-access-back').addEventListener('click', () => app.showAccess(false));
  const door = (where, put) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'plain'; b.textContent = 'Accessibility'; b.dataset.door = 1; b.addEventListener('click', () => app.showAccess(true)); where[put](b); };
  door($('btn-eyes'), 'after'); door($('btn-sound-back'), 'before'); show();
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !at.hidden) { e.stopImmediatePropagation(); app.showAccess(false); } else if (e.key === 'Backspace' && ACCESS.hold && app.game && !app.paused && !app.game.over && !app.story.on && !e.repeat && !e.target.closest('input, textarea')) { e.preventDefault(); hold(!app.held); } }, true);
}
function hold(on) { if (!app || !!app.held === on) return; app.held = on; $('held')?.remove(); if (on) { const p = document.createElement('p'); p.id = 'held'; p.textContent = 'The time stands still. Backspace: go on'; $('hud').append(p); } }
