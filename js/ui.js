// The HTML interface around the map: resources, selection panel, command buttons, messages.
import { LOOK } from './looks.js';
import { UNITS, BUILDINGS, BUILD_MENU, RES, RES_LABEL, PLAYERS, AGES, queued } from './data.js';

const $ = (id) => document.getElementById(id);
const costText = (cost) => Object.entries(cost).map(([k, v]) => v + ' ' + k).join(', ');
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export class UI {
  constructor(app) {
    this.app = app;
    this.dirty = true;
    this.sig = '';
    this.t = 0;
    this.el = { info: $('info'), cmds: $('cmds'), hint: $('hint'), toasts: $('toasts'), clock: $('clock'), pop: $('pop') };
    this.resEl = {};
    for (const r of RES) this.resEl[r] = $('res-' + r);
    this.el.cmds.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-act]');
      if (b) this.act(b.dataset.act, b.dataset.arg);
    });
    const showHint = (e) => {
      const b = e.target.closest('button[data-hint]');
      if (b) this.el.hint.textContent = b.dataset.hint;
    };
    this.el.cmds.addEventListener('pointerover', showHint);
    this.el.cmds.addEventListener('focusin', showHint);
    this.el.cmds.addEventListener('pointerout', () => { this.el.hint.textContent = this.defaultHint || ''; });
    this.el.info.addEventListener('click', (e) => {
      const b = e.target.closest('[data-act]');
      if (b) this.act(b.dataset.act, b.dataset.arg);
    });
    $('btn-idle').addEventListener('click', () => app.nextIdle());
    $('btn-army').addEventListener('click', () => app.selectArmy());
    $('btn-box').addEventListener('click', () => { app.view.boxMode = !app.view.boxMode; this.dirty = true; });
    $('btn-home').addEventListener('click', () => app.goHome());
    $('btn-in').addEventListener('click', () => app.renderer.zoomStep(1));
    $('btn-out').addEventListener('click', () => app.renderer.zoomStep(-1));
    $('btn-menu').addEventListener('click', () => app.togglePause());
  }

  toast(text, kind = '', stay = 3200) {
    const box = this.el.toasts;
    if (box.lastChild && box.lastChild.textContent === text) return;
    const d = document.createElement('div');
    d.className = 'toast ' + kind;
    d.textContent = text;
    box.appendChild(d);
    while (box.children.length > (innerHeight < 520 ? 1 : 2)) box.firstChild.remove();
    setTimeout(() => d.remove(), stay);
  }

  act(act, arg) {
    const app = this.app, g = app.game, inp = app.input;
    const sel = inp.selectedEnts();
    if (act === 'build') {
      const miss = g.missing(0, BUILDINGS[arg].cost);
      if (miss) { this.toast('Not enough ' + miss + ' for a ' + BUILDINGS[arg].name); app.audio.play('error'); return; }
      inp.startPlacing(arg);
    } else if (act === 'train') {
      const blds = sel.filter((b) => b.kind === 'building' && b.owner === 0 && b.built && (g.trains(b).includes(arg) || (b.type === 'town' && arg.startsWith('age'))));
      if (!blds.length) return;
      blds.sort((a, b) => a.queue.length - b.queue.length);
      const err = g.cmdTrain(blds[0], arg);
      if (err) { this.toast(err); app.audio.play('error'); } else app.audio.play('click');
    } else if (act === 'cancel') {
      const b = sel[0];
      if (b && b.kind === 'building') g.cmdCancel(b, +arg);
    } else if (act === 'stop') g.cmdStop(inp.ownUnits());
    else if (act === 'amove') app.view.amove = !app.view.amove;
    else if (act === 'gather') app.view.gather = !app.view.gather;
    else if (act === 'delete') app.deleteSelected();
    else if (act === 'place') inp.place();
    else if (act === 'cancelPlace') inp.stopPlacing();
    else if (act === 'deselect') inp.setSelection([]);
    else if (act === 'only') inp.setSelection(sel.filter((e) => e.type === arg));
    this.dirty = true;
  }

  update(dt) {
    this.t -= dt;
    if (this.t > 0 && !this.dirty) return;
    this.t = 0.2;
    const app = this.app, g = app.game, p = g.players[0];
    for (const r of RES) this.resEl[r].textContent = Math.floor(p.res[r]);
    this.el.pop.textContent = p.pop + '/' + p.popCap;
    this.el.pop.parentElement.classList.toggle('warn', p.pop >= p.popCap);
    const m = Math.floor(g.time / 60), s = Math.floor(g.time % 60);
    this.el.clock.textContent = m + ':' + String(s).padStart(2, '0');
    let idle = 0, army = 0;
    for (const e of g.ents) {
      if (e.kind !== 'unit' || e.owner !== 0 || e.dead) continue;
      if (e.type === 'villager') { if (!e.order) idle++; } else army++;
    }
    $('idle-count').textContent = idle;
    $('btn-idle').classList.toggle('alert', idle > 0);
    $('army-count').textContent = army;
    $('btn-box').classList.toggle('on', app.view.boxMode);
    if (g.mission) this.setHtml($('tasks'), `<b>${g.mission.title}</b>` + g.mission.tasks(g).map((t) => esc(t)).join('<br>'), {});
    this.renderPanels();
    this.dirty = false;
  }

  // Portraits are cut from the sprite sheets, so they are filled in after the markup is on the page.
  fillPics(root) {
    for (const i of root.querySelectorAll('img[data-pic]')) i.src = this.app.sprites.icon(...i.dataset.pic.split(':'));
  }
  // Put markup on the page only when it changed; numbers that change all the time are set apart, so buttons are not replaced under a finger.
  setHtml(el, html, values) {
    const sig = LOOK.key + this.app.sprites.ages + html;
    if (el.sig !== sig) { el.sig = sig; el.innerHTML = html; this.fillPics(el); el.vals = {}; }
    for (const k in values) {
      if (el.vals[k] === values[k]) continue;
      el.vals[k] = values[k];
      const t = el.querySelector(`[data-v="${k}"]`);
      if (t) { if (t.tagName === 'I') t.style.setProperty('--v', values[k] + '%'); else t.textContent = values[k]; }
    }
  }

  renderPanels() {
    const app = this.app, g = app.game, v = app.view, inp = app.input;
    const sel = inp.selectedEnts();
    const first = sel[0];
    const mine = first && first.owner === 0;
    const look = LOOK.key + app.sprites.ages;
    if (this.look !== look) { this.look = look; this.fillPics($('quick')); }
    const pic = (kind, type, owner = 0) => `<img data-pic="${kind}:${type}:${owner}" alt="">`;
    const ico = (name) => `<img src="assets/ui/i_${name}.png" alt="">`;
    // ---- command buttons
    const btns = [], vals = {};
    const btn = (act, arg, img, label, hint, cls = '') =>
      btns.push(`<button class="cmd ${cls}" type="button" data-act="${act}" data-arg="${arg || ''}" data-hint="${esc(hint)}" title="${esc(hint)}">` +
        img + `<span>${esc(label)}</span></button>`);
    let hint = '';
    if (v.placing) {
      const d = BUILDINGS[v.placing.type];
      hint = 'Choose where to build the ' + d.name + (matchMedia('(pointer: coarse)').matches ? ': tap the map, then Build here.' : ': click the map. Right-click cancels.');
      btn('place', '', ico('build'), 'Build here', 'Build the ' + d.name + ' at the marked spot', v.placing.ok ? 'plate go' : 'plate poor');
      btn('cancelPlace', '', ico('cancel'), 'Cancel', 'Stop placing this building', 'plate');
    } else if (mine && first.kind === 'unit') {
      const units = sel.filter((e) => e.kind === 'unit');
      if (units.some((u) => u.type === 'villager')) {
        for (const t of BUILD_MENU) {
          const d = BUILDINGS[t];
          btn('build', t, pic('building', t), d.name, `${d.name} (${costText(d.cost)}). ${d.desc}`, g.canAfford(0, d.cost) ? '' : 'poor');
        }
        hint = 'Villagers: pick a building, or send them to trees, groves and mines.';
      }
      if (units.some((u) => u.type !== 'villager')) {
        btn('amove', '', ico('amove'), 'Attack-move', 'March to a point and fight everything on the way (Q)', 'plate' + (v.amove ? ' on' : ''));
        hint = hint || (v.amove ? 'Attack-move: choose where to march.' : 'Soldiers: point at the ground to move, at an enemy to attack.');
      }
      btn('stop', '', ico('stop'), 'Stop', 'Stop what they are doing (X)', 'plate');
      btn('delete', '', ico('dismiss'), 'Dismiss', 'Remove the selected units (Delete)', 'plate danger');
    } else if (mine && first.kind === 'building') {
      if (first.built && first.def.trains) {
        for (const t of g.trains(first)) {
          const d = UNITS[t];
          btn('train', t, pic('unit', t), d.name, `${d.name} (${costText(d.cost)}). ${d.desc}`, g.canAfford(0, d.cost) ? '' : 'poor');
        }
        const next = g.players[0].age + 1, a = AGES[next];
        if (first.type === 'town' && a && !g.advancing(0)) {
          const ready = g.readyToAdvance(0);
          btn('train', 'age' + next, `<img data-pic="building:town:0:${next}" alt="">`, a.name, `Enter Age ${a.roman}, ${a.name} (${costText(a.cost)}). ${ready ? a.desc : 'First build a Barracks and one more building that trains soldiers.'}`, ready && g.canAfford(0, a.cost) ? 'age' : 'age poor');
        }
        hint = 'Point at the map to set where new units gather.';
        if (first.queue.length && sel.length === 1) {
          btns.push(`<div class="queue">` + first.queue.map((q, n) => {
            const what = queued(q.type), name = esc(what.name);
            vals['q' + n] = n === 0 ? Math.round(100 - Math.min(100, (q.t / what.time) * 100)) : 100;
            return `<button class="chip q" type="button" data-act="cancel" data-arg="${n}" data-hint="Cancel ${name}" title="Cancel ${name}">${UNITS[q.type] ? pic('unit', q.type) : `<img data-pic="building:town:0:${q.type.slice(3)}" alt="">`}<i data-v="q${n}"></i></button>`;
          }).join('') + `</div>`);
          if (first.popBlocked) hint = 'Build houses: no room for more people';
        }
        btn('gather', '', ico('gather'), 'Gather point', 'Point at the map to set where new units gather.', 'plate' + (v.gather ? ' on' : ''));
      }
      btn('delete', '', ico('demolish'), 'Demolish', 'Tear down this building (Delete)', 'plate danger');
    }
    if (hint !== this.defaultHint) { this.defaultHint = hint; this.el.hint.textContent = hint; this.el.hint.classList.toggle('warn-text', !!(first && first.popBlocked)); }
    this.setHtml(this.el.cmds, btns.join(''), vals);

    // ---- selection info
    let html = '';
    const now = {};
    if (!first) {
      html = `<p class="muted">Nothing selected. Pick a villager to build, or the Royal Hall to train more villagers.</p>`;
    } else if (sel.length > 1) {
      const by = {};
      for (const e of sel) by[e.type] = (by[e.type] || 0) + 1;
      html = `<div class="group">` + Object.entries(by).map(([t, n]) =>
        `<button class="chip" type="button" data-act="only" data-arg="${t}" title="Keep only ${esc((UNITS[t] || BUILDINGS[t])?.name || t)}">${pic(first.kind, t)}<b>${n}</b></button>`).join('') +
        `</div><p class="muted">${sel.length} selected</p>`;
    } else {
      const e = first, d = e.def;
      const owner = e.owner >= 0 ? (g.mission ? g.mission.names : PLAYERS.map((p) => p.name))[e.owner] : '';
      const stat = (k, text) => { now[k] = text; return `<div class="stat ${k}" data-v="${k}"></div>`; };
      const num = (label, n) => `<span class="num">${label} <b>${n}</b></span>`;
      html = `<div class="card"><div class="portrait">${pic(e.kind, e.type, Math.max(0, e.owner))}</div><div class="meta"><h3>${esc(d.name)}</h3>`;
      if (owner) html += `<div class="owner p${e.owner}">${owner}</div>`;
      if (e.kind === 'node') html += stat('left', `${Math.ceil(e.amount)} ${RES_LABEL[e.res].toLowerCase()} left`);
      else {
        now.hp = Math.round(Math.max(0, (e.hp / e.maxHp) * 100));
        html += `<div class="hp ${now.hp < 30 ? 'low' : now.hp < 60 ? 'mid' : ''}"><i data-v="hp"></i></div>` + stat('health', `${Math.ceil(e.hp)} / ${e.maxHp} health`);
        if (d.atk || d.armor) html += `<div class="nums">` + (d.atk ? num('Attack', d.atk) : '') + num('Armour', d.armor || 0) + (d.range > 1 ? num('Range', d.range) : '') + `</div>`;
        if (e.kind === 'unit') {
          if (e.carry && e.carry.n >= 1) html += stat('extra', `Carrying ${Math.round(e.carry.n)} ${e.carry.res}`);
        } else if (!e.built) html += stat('extra', `Under construction: ${Math.floor(e.progress * 100)}%`);
        else if (e.type === 'farm') html += stat('extra', `${Math.ceil(e.amount)} food left before reseeding`);
        else if (e.type === 'town' && e.owner === 0) html += stat('extra', `Age ${AGES[g.players[0].age].roman}: ${AGES[g.players[0].age].name}`);
        else if (d.pop) html += stat('extra', `Supports ${d.pop} people`);
      }
      html += `</div></div>`;
    }
    this.setHtml(this.el.info, html, now);
  }
}
