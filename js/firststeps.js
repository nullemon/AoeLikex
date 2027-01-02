// First Steps on the screen: the button under How to Play, the word to a newcomer who opens Single Player, the light on the button that is to be pressed, and the last page.
// The lesson itself - its land, its tasks, what counts as done - is js/missions/firststeps.js, and is fetched when it is wanted.
import { stamped } from './fresh.js';
import { CAMPAIGNS, winsOf } from './campaigns.js';
import { AUTOS, look, forgetMatch } from './save.js';

const $ = (id) => document.getElementById(id), KEY = 'age-of-india-first-steps', GOTO = 'age-of-india-open', ID = 'firststeps';
const NEXT = ['Keep everybody at work: the button Idle finds villagers who have nothing to do.', 'Houses make room for more people. A Storehouse near the trees makes the way short.', 'Spears beat horses and elephants, archers beat foot soldiers, horsemen beat archers.', 'The game saves by itself, and the Menu pauses it.', 'Easy is a good first match. All the keys stand under How to Play.']; // on the last page, one on each leaf
const get = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } }, keep = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* storage unavailable: then it is asked again at the next visit */ } };
const button = (text, onclick, cls = 'plain') => Object.assign(document.createElement('button'), { type: 'button', className: cls, textContent: text, onclick });

export class FirstSteps {
  constructor(app, begin) { // begin: starts app.play (js/main.js)
    addEventListener('pointerup', (e) => { if (e.target === app.input?.canvas) this.put = app.view.placing; }); // the place of a building was touched: right or not
    this.app = app; this.begin = begin; document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: stamped('css/firststeps.css') }));
    const b = button('Play your first steps', () => this.play(), 'primary'); b.id = 'btn-first'; const foot = document.createElement('div'); foot.id = 'help-foot'; $('help-close').before(foot); foot.append(b, $('help-close'));
    this.offer(); this.arrive();
  }
  play() {
    const { app } = this; if ($('btn-start').disabled) return; // the pictures are still on their way
    keep(KEY, 'begun'); this.slip?.remove(); this.slip = null; app.play = ID; app.lot = { seed: 7, place: null }; app.difficulty = 'easy'; app.told.add(ID); this.begin(); // easy only for this match: the level that was chosen stays kept on the device
  }
  // Once, to whoever has never played: a slip in the panel of Single Player. It covers nothing and stops nobody.
  offer() {
    if (get(KEY) || get('age-of-india-land') || AUTOS.some(look) || CAMPAIGNS.some(winsOf)) return;
    const at = $('rivals'), s = this.slip = document.createElement('div'); if (!at) return; s.id = 'first-offer'; const p = document.createElement('p'); p.textContent = 'New to the game? A short calm match shows how to play, one step at a time.';
    s.append(p, button('Play your first steps', () => this.play(), 'primary'), button('Later', () => { keep(KEY, 'later'); s.remove(); this.slip = null; }));
    const put = () => { if (this.slip && this.slip.parentNode !== at) at.prepend(this.slip); }; put(); new MutationObserver(put).observe(at, { childList: true }); // the panel is written anew at every choice
  }
  // From the last page to the board that was pressed there.
  arrive() {
    let to = null; try { to = sessionStorage.getItem(GOTO); sessionStorage.removeItem(GOTO); } catch (e) { /* storage unavailable */ } if (!to) return;
    let n = 0; const t = setInterval(() => { const b = document.querySelector(`#boards:not([inert]) [data-board="${to}"]`); if (!b && n++ < 300) return; clearInterval(t); if (b && !this.app.game) b.click();
      if (b && to === 'open' && !get('age-of-india-level')) document.querySelector('[data-diff="easy"]')?.click(); }, 200); // the last page says that Easy is a good first match: then it stands chosen there, unless a level was chosen before
  }
  // Called with every picture: what only the screen knows.
  watch(g) {
    if (!g.mission?.lesson) return; const { app } = this, T = g.task, M = g.mission, { cam } = app.renderer, all = [...app.view.selected].map((id) => g.byId.get(id)).filter(Boolean);
    if (this.of !== g) { this.of = g; this.from = [cam.x, cam.y]; this.at = T.at; this.lit = null; }
    if (g.over) { this.light(''); return; }
    const many = (type) => all.filter((e) => e.type === type && e.owner === 0 && !e.dead).length, pl = app.view.placing, h = { villager: many('villager'), spearman: many('spearman'), town: many('town'), barracks: many('barracks'), men: all.filter((e) => e.type === 'spearman').map((e) => e.id), box: !!app.view.boxMode, plan: pl ? pl.type : '', put: !!pl && this.put === pl, fits: !!pl && pl.ok }, was = g.hand; // what the player holds just now: the words of the task follow it
    document.getElementById('hud').classList.add('lesson'); g.hand = h; if (!was || Object.keys(h).some((k) => String(h[k]) !== String(was[k]))) app.ui.dirty = true;
    if (Math.hypot(cam.x - this.from[0], cam.y - this.from[1]) > 260) M.tick(g, 'look');
    if (all.some((e) => e.type === 'villager' && e.owner === 0)) M.tick(g, 'pick');
    if (all.filter((e) => e.type === 'spearman' && e.owner === 0).length >= 3) M.tick(g, 'box');
    const q = M.rings(g)[0], [x, y] = q ? app.renderer.project(q.x, q.y) : [0, 0], away = !!q && !app.renderer.way && (x < 30 || y < 70 || x > innerWidth - 30 || y > innerHeight - app.renderer.padBottom - 20); if (away !== !!g.away) { g.away = away; app.ui.dirty = true; } // the ring is out of sight: then a button leads there (not saved: it belongs to the screen)
    if (g.lead) { g.lead = false; if (q) app.ui.show([q.x, q.y]); }
    if (T.at !== this.at) { this.at = T.at; app.audio.play('built'); app.ui.dirty = true; }
    this.light(app.paused ? '' : M.press(g));
  }
  light(which) { // the panel is written anew all the time, so the light is put on again where it is missing
    if (which) app.ui.openTray((/"build".*data-arg="(\w+)"/.exec(which) || [])[1]); // the building asked for may be in a tray that is not open
    const b = which && document.querySelector(which); if (this.lit !== b) { this.lit?.classList.remove('glows'); this.lit = b || null; } if (b && !b.classList.contains('glows')) { b.classList.add('glows'); if (this.near !== which) { this.near = which; b.scrollIntoView({ block: 'nearest', inline: 'center' }); } } if (!which) this.near = ''; // on a phone the row of buttons may have to be moved
  }
  finish(g) {
    const page = $('screen-end'), [title, line] = g.mission.ending(g), stack = page.querySelector('.stack'); keep(KEY, g.task.end); forgetMatch(g); this.light('');
    $('end-title').textContent = title; $('end-text').textContent = line; page.dataset.kind = 'lesson'; page.dataset.end = g.task.end; page.classList.remove('lost', 'quiet'); $('end-title').classList.remove('long');
    for (const id of ['end-why', 'btn-truth', 'end-history', 'end-tally', 'btn-next', 'btn-again', 'btn-stay', 'btn-tale']) $(id).hidden = true; page.querySelector('.leafs').hidden = true;
    $('first-next')?.remove(); const list = document.createElement('section'); list.id = 'first-next'; list.append(...NEXT.map((text) => Object.assign(document.createElement('p'), { textContent: text }))); $('end-paper').append(list);
    const go = (to) => () => { try { sessionStorage.setItem(GOTO, to); } catch (e) { /* storage unavailable: then the menu opens */ } this.app.leave(); };
    for (const b of stack.querySelectorAll('.onward')) b.remove(); const [a, b] = [button('Single Player', go('open'), 'primary onward'), button('Campaigns', go('legends'), 'primary onward')]; stack.prepend(a, b);
    page.style.pointerEvents = 'none'; setTimeout(() => { page.style.pointerEvents = ''; a.focus({ focusVisible: false }); }, 700); page.hidden = false; this.app.audio.hush(); this.app.audio.play('victory');
  }
}
