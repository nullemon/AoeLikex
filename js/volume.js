// How loud each part of the game is: ten bars in the menu. 1 is as loud as it was mixed (js/audio.js), 0 is silent. Kept in the browser.
// The battle cries of single soldiers start at 0 (the owner's choice: twenty men shouting at once are a headache; the conch tells that somebody is attacked). Rain at 1 is the owner's first version, unchanged.
export const PARTS = [
  ['all', 'Everything', 1], ['alarm', 'Attack alarm', 1], ['cries', 'Battle cries', 0], ['answer', 'Answers to orders', 1], ['fight', 'Weapons', 1],
  ['sky', 'Rain and thunder', 1], ['wild', 'Animals and wind', 1], ['work', 'Work and signals', 1], ['music', 'Music', 1], ['teller', 'Storyteller', 1],
];
const KEY = 'aoi-volume', TRY = { alarm: 'alarm', fight: 'sword', sky: 'thunder', wild: 'peacock', work: 'chop', all: 'click' }; // what is heard when a bar is moved
export function levels() {
  let own = {}; try { own = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { /* storage may be unavailable */ }
  return Object.fromEntries(PARTS.map(([k, , v]) => [k, own[k] >= 0 && own[k] <= 1 ? own[k] : v]));
}
export const keep = (vol) => { try { localStorage.setItem(KEY, JSON.stringify(vol)); } catch (e) { /* storage may be unavailable */ } };
// A bar of ten steps goes evenly for the ear.
export const strength = (v) => v * v;
// Which bar a sound of the game belongs to.
export const partOf = (name, kind) => (name === 'alarm' ? 'alarm' : name === 'death' ? 'cries' : /^(thunder|rain)/.test(name) ? 'sky' : kind === 'wild' ? 'wild' : kind === 'fight' || kind === 'feet' || name === 'battle' || kind === 'big' || kind === 'beast' ? 'fight' : 'work');

import { PIECES } from './music.js';
export function volumePanel(app, box) {
  const show = {}, set = (k, v) => {
    v = Math.round(Math.max(0, Math.min(1, v)) * 10) / 10; if (v === app.audio.vol[k]) return;
    app.audio.setVolume(k, v); if (k === 'music') app.music.setMuted(!v); show[k]();
    if (TRY[k] && v) app.audio.play(TRY[k]);
    if ((k === 'cries' || k === 'answer') && v && app.cries) app.cries.voice(k === 'cries' ? 'maro_matchlock0' : 'johukm_sword0', undefined, 0, 1, 1, false, k);
  };
  for (const [k, name] of PARTS) {
    const row = document.createElement('div'); row.className = 'loud';
    row.innerHTML = `<span>${name}</span><button type="button" class="less" aria-label="${name}: softer"></button><div class="bar" role="slider" tabindex="0" aria-label="${name}" aria-valuemin="0" aria-valuemax="10"><i></i></div><button type="button" class="more" aria-label="${name}: louder"></button><b></b>`;
    const bar = row.querySelector('.bar'), at = (e) => { const r = bar.getBoundingClientRect(); set(k, (e.clientX - r.left) / r.width); };
    show[k] = () => { const v = app.audio.vol[k], n = Math.round(v * 10); bar.style.setProperty('--v', n * 10 + '%'); bar.setAttribute('aria-valuenow', n); row.querySelector('b').textContent = n || 'off'; };
    row.querySelector('.less').addEventListener('click', () => set(k, app.audio.vol[k] - 0.1)); row.querySelector('.more').addEventListener('click', () => set(k, app.audio.vol[k] + 0.1));
    bar.addEventListener('pointerdown', (e) => { bar.setPointerCapture(e.pointerId); at(e); }); bar.addEventListener('pointermove', (e) => { if (bar.hasPointerCapture(e.pointerId)) at(e); });
    bar.addEventListener('keydown', (e) => { const d = { ArrowLeft: -0.1, ArrowDown: -0.1, ArrowRight: 0.1, ArrowUp: 0.1 }[e.key]; if (d) { e.preventDefault(); e.stopPropagation(); set(k, app.audio.vol[k] + d); } });
    box.append(row); show[k]();
  }
  // Which piece is played: an arrow on each side of its name. Whoever goes through them hears each at once.
  const row = document.createElement('div'), step = (d) => { const n = PIECES.findIndex(([k]) => k === app.music.pick); app.audio.start(); app.music.choose(PIECES[(n + d + PIECES.length) % PIECES.length][0]); show.piece(); };
  row.className = 'loud piece'; row.innerHTML = '<span>Music piece</span><button type="button" class="arrow back" aria-label="The piece before"></button><b class="name" role="status"></b><button type="button" class="arrow" aria-label="The next piece"></button><b class="of"></b>';
  row.querySelector('.back').addEventListener('click', () => step(-1)); row.querySelector('.arrow:not(.back)').addEventListener('click', () => step(1));
  show.piece = () => { const n = Math.max(0, PIECES.findIndex(([k]) => k === app.music.pick)); row.querySelector('.name').textContent = PIECES[n][1]; row.querySelector('.of').textContent = n || ''; };
  box.append(row); show.piece();
  return () => { for (const k in show) show[k](); };
}
