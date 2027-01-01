// The row of everything the player's kingdom is training and studying, small pictures at the left edge under the goals (docs/next-work-8.md, C1). A click goes there and chooses the building. It can be hidden like the goals; what was chosen is remembered.
//   running(game)    what runs just now, plain data: [{ key, id, kind, name, part, left, more }]. key: which picture; part: 0 to 1; left: seconds; more: how many wait behind it in the same building
//   class Works      the row itself (js/ui.js makes one)
import { UNITS, queued } from './data.js';
import { IMPROVEMENTS } from './improve.js';
import { STUDIES, timeOf, drill } from './vidya.js';
import { swift } from './missions/village_life.js';
import { pic } from './fresh.js';

const KEPT = 'age-of-india-works', $ = (id) => document.getElementById(id);
export function running(g) {
  const out = [], p = g.players[0];
  for (const b of g.active) {
    if (b.kind !== 'building' || b.owner !== 0 || b.dead || !b.built) continue;
    if (b.queue.length) {
      const q = b.queue[0], d = queued(q.type), folk = UNITS[q.type], fast = folk && q.type !== 'villager' ? drill(p) * swift(g) : 1;
      out.push({ key: `${b.id}:q`, id: b.id, type: q.type, kind: folk ? 'unit' : IMPROVEMENTS[q.type] ? 'step' : 'age', name: d.name, at: b.def.name, part: Math.min(1, q.t / d.time), left: Math.max(0, (d.time - q.t) / fast), more: b.queue.length - 1, stuck: !!b.popBlocked });
    }
    for (const s of b.studies || []) out.push({ key: `${b.id}:${s.type}`, id: b.id, type: s.type, kind: 'study', name: STUDIES[s.type].name, at: b.def.name, part: Math.min(1, s.t / timeOf(p, s.type)), left: Math.max(0, timeOf(p, s.type) - s.t), more: 0 });
  }
  const rank = { age: 0, study: 1, step: 2, unit: 3 }; return out.sort((a, b) => rank[a.kind] - rank[b.kind] || a.id - b.id); // an age first; soldiers, who come and go, last: so the others keep their places
}

export class Works {
  constructor(ui) {
    this.ui = ui; const box = this.box = document.createElement('div'); box.id = 'works'; box.hidden = true; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'In training and study'); $('tasks').after(box);
    try { const was = localStorage.getItem(KEPT); this.shut = was ? was === 'hidden' : innerHeight < 520 || innerWidth < 560; } catch (e) { this.shut = false; }
    box.innerHTML = '<div class="line"></div><i class="fold" role="button" tabindex="0"></i>'; const [row, fold] = this.parts = [...box.children];
    const turn = () => { this.shut = !this.shut; try { localStorage.setItem(KEPT, this.shut ? 'hidden' : 'shown'); } catch (e) { /* storage unavailable */ } this.update(ui.app.game); };
    fold.addEventListener('click', turn); fold.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); turn(); } });
    row.addEventListener('click', (e) => { const c = e.target.closest('[data-id]'), g = ui.app.game, b = c && g && g.byId.get(+c.dataset.id); if (!b || b.dead || ui.app.view.placing) return; ui.app.input.setSelection([b]); ui.app.renderer.centerOn(b.x, b.y); ui.app.audio.play('click'); });
    box.addEventListener('contextmenu', (e) => e.preventDefault());
  }
  update(g) {
    const box = this.box, [row, fold] = this.parts, all = g && !g.over ? running(g) : [], off = !all.length; if (box.hidden !== off) box.hidden = off; if (off) return;
    if (box.classList.contains('shut') !== this.shut || !fold.title) { box.classList.toggle('shut', this.shut); fold.title = this.shut ? 'Show what is being trained and studied' : 'Hide what is being trained and studied'; fold.setAttribute('aria-label', fold.title); }
    const goals = $('tasks'), z = this.ui.app.scale || 1, top = goals.hidden ? 0 : goals.offsetTop + goals.offsetHeight + 12, foot = $('panel').offsetTop; if (top && this.top !== top) { this.top = top; box.style.top = top + 'px'; }
    const wide = box.clientWidth || 200, each = (row.firstChild && row.firstChild.offsetWidth + 6) || 46, rows = Math.max(1, Math.min(z > 0 && innerHeight / z > 560 ? 3 : 1, Math.floor((foot - (top || 60) - 10) / each))), most = Math.max(2, Math.floor((wide - 30) / each) * rows), shown = all.length > most ? all.slice(0, most - 1) : all, rest = all.length - shown.length, vals = {};
    const html = this.shut ? `<span class="n">${all.length}</span>` : shown.map((w, n) => { vals['w' + n] = Math.round(100 - w.part * 100); vals['m' + n] = w.more ? w.more + 1 : '';
      const face = w.kind === 'unit' ? `data-pic="unit:${w.type}:0"` : w.kind === 'age' ? `data-pic="building:town:0:${w.type.slice(3)}"` : `src="${pic(`assets/ui/i_${(IMPROVEMENTS[w.type] || STUDIES[w.type] || {}).pic || w.type}.png`)}"`, say = `${w.name}, at the ${w.at}${w.stuck ? ': waits for room, build houses' : ''}. Click to go there.`;
      return `<button class="chip q${w.kind === 'step' || w.kind === 'study' ? ' sign' : ''}${w.stuck ? ' stuck' : ''}" type="button" data-id="${w.id}" title="${say}" aria-label="${say}"><img ${face} alt=""><i data-v="w${n}"></i><b data-v="m${n}"${w.more ? '' : ' hidden'}></b></button>`; }).join('') + (rest ? `<span class="n">+${rest}</span>` : '');
    this.ui.setHtml(row, html, vals);
  }
}
