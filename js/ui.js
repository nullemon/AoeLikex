// The HTML interface around the map: resources, selection panel, command buttons, messages.
import { UNITS, BUILDINGS, BUILD_MENU, RES, RES_LABEL, PLAYERS } from './data.js';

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

  toast(text, kind = '') {
    const box = this.el.toasts;
    if (box.lastChild && box.lastChild.textContent === text) return;
    const d = document.createElement('div');
    d.className = 'toast ' + kind;
    d.textContent = text;
    box.appendChild(d);
    while (box.children.length > 3) box.firstChild.remove();
    setTimeout(() => d.remove(), 3200);
  }

  act(act, arg) {
    const app = this.app, g = app.game, inp = app.input;
    const sel = inp.selectedEnts();
    if (act === 'build') {
      const miss = g.missing(0, BUILDINGS[arg].cost);
      if (miss) { this.toast('Not enough ' + miss + ' for a ' + BUILDINGS[arg].name); app.audio.play('error'); return; }
      inp.startPlacing(arg);
    } else if (act === 'train') {
      const blds = sel.filter((b) => b.kind === 'building' && b.owner === 0 && b.built && b.def.trains && b.def.trains.includes(arg));
      if (!blds.length) return;
      blds.sort((a, b) => a.queue.length - b.queue.length);
      const err = g.cmdTrain(blds[0], arg);
      if (err) { this.toast(err); app.audio.play('error'); } else app.audio.play('click');
    } else if (act === 'cancel') {
      const b = sel[0];
      if (b && b.kind === 'building') g.cmdCancel(b, +arg);
    } else if (act === 'stop') g.cmdStop(inp.ownUnits());
    else if (act === 'amove') app.view.amove = !app.view.amove;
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
    this.renderPanels();
    this.dirty = false;
  }

  renderPanels() {
    const app = this.app, g = app.game, v = app.view, inp = app.input;
    const sel = inp.selectedEnts();
    const first = sel[0];
    const mine = first && first.owner === 0;
    // ---- command buttons
    const btns = [];
    const sp = app.sprites;
    const btn = (act, arg, img, label, hint, cls = '') =>
      btns.push(`<button class="cmd ${cls}" data-act="${act}" data-arg="${arg || ''}" data-hint="${esc(hint)}" title="${esc(hint)}">` +
        (img ? `<img src="${img}" alt="">` : '') + `<span>${esc(label)}</span></button>`);
    let hint = '';
    if (v.placing) {
      const d = BUILDINGS[v.placing.type];
      hint = 'Choose where to build the ' + d.name + (matchMedia('(pointer: coarse)').matches ? ': tap the map, then Build here.' : ': click the map. Right-click cancels.');
      btn('place', '', sp.icon('building', v.placing.type), 'Build here', 'Build the ' + d.name + ' at the marked spot', v.placing.ok ? 'go' : 'poor');
      btn('cancelPlace', '', '', 'Cancel', 'Stop placing this building', 'text');
    } else if (mine && first.kind === 'unit') {
      const units = sel.filter((e) => e.kind === 'unit');
      if (units.some((u) => u.type === 'villager')) {
        for (const t of BUILD_MENU) {
          const d = BUILDINGS[t];
          btn('build', t, sp.icon('building', t), d.name, `${d.name} (${costText(d.cost)}). ${d.desc}`, g.canAfford(0, d.cost) ? '' : 'poor');
        }
        hint = 'Villagers: pick a building, or send them to trees, groves and mines.';
      }
      if (units.some((u) => u.type !== 'villager')) {
        btn('amove', '', '', 'Attack-move', 'March to a point and fight everything on the way (Q)', 'text' + (v.amove ? ' on' : ''));
        hint = hint || (v.amove ? 'Attack-move: choose where to march.' : 'Soldiers: point at the ground to move, at an enemy to attack.');
      }
      btn('stop', '', '', 'Stop', 'Stop what they are doing (X)', 'text');
      btn('delete', '', '', 'Dismiss', 'Remove the selected units (Delete)', 'text danger');
    } else if (mine && first.kind === 'building') {
      if (first.built && first.def.trains) {
        for (const t of first.def.trains) {
          const d = UNITS[t];
          btn('train', t, sp.icon('unit', t), d.name, `${d.name} (${costText(d.cost)}). ${d.desc}`, g.canAfford(0, d.cost) ? '' : 'poor');
        }
        hint = 'Point at the map to set where new units gather.';
      }
      btn('delete', '', '', 'Demolish', 'Tear down this building (Delete)', 'text danger');
    }
    this.defaultHint = hint;
    const cmdSig = btns.join('');
    if (cmdSig !== this.cmdSig) { this.cmdSig = cmdSig; this.el.cmds.innerHTML = cmdSig; this.el.hint.textContent = hint; }

    // ---- selection info
    let html = '';
    if (!first) {
      html = `<p class="muted">Nothing selected. Pick a villager to build, or the Royal Hall to train more villagers.</p>`;
    } else if (sel.length > 1) {
      const by = {};
      for (const e of sel) by[e.type] = (by[e.type] || 0) + 1;
      html = `<div class="group">` + Object.entries(by).map(([t, n]) =>
        `<button class="chip" data-act="only" data-arg="${t}" title="Keep only ${esc(UNITS[t]?.name || t)}"><img src="${sp.icon('unit', t)}" alt=""><b>${n}</b></button>`).join('') +
        `</div><p class="muted">${sel.length} selected</p>`;
    } else {
      const e = first, d = e.def;
      const owner = e.owner >= 0 ? PLAYERS[e.owner].name : '';
      const icon = e.kind === 'unit' ? sp.icon('unit', e.type, e.owner) : e.kind === 'building' ? sp.icon('building', e.type, e.owner) : sp.icon('node', e.type);
      html = `<div class="card"><img class="portrait" src="${icon}" alt=""><div class="meta"><h3>${esc(d.name)}</h3>`;
      if (owner) html += `<div class="owner p${e.owner}">${owner}</div>`;
      if (e.kind === 'node') html += `<div class="stat">${Math.ceil(e.amount)} ${RES_LABEL[e.res].toLowerCase()} left</div>`;
      else {
        const pc = Math.max(0, (e.hp / e.maxHp) * 100);
        html += `<div class="hp"><i style="width:${pc}%"></i></div><div class="stat">${Math.ceil(e.hp)} / ${e.maxHp} health</div>`;
        if (e.kind === 'unit') {
          html += `<div class="stat">Attack ${d.atk}` + (d.armor ? ` · Armour ${d.armor}` : '') + (d.range > 1 ? ` · Range ${d.range}` : '') + `</div>`;
          if (e.carry && e.carry.n >= 1) html += `<div class="stat">Carrying ${Math.round(e.carry.n)} ${e.carry.res}</div>`;
        } else if (!e.built) html += `<div class="stat">Under construction: ${Math.floor(e.progress * 100)}%</div>`;
        else if (e.type === 'farm') html += `<div class="stat">${Math.ceil(e.amount)} food left before reseeding</div>`;
        else if (d.pop) html += `<div class="stat">Supports ${d.pop} people</div>`;
      }
      html += `</div></div>`;
      if (e.kind === 'building' && e.owner === 0 && e.queue.length) {
        html += `<div class="queue">` + e.queue.map((q, n) => {
          const pc = n === 0 ? Math.min(100, (q.t / UNITS[q.type].time) * 100) : 0;
          return `<button class="chip q" data-act="cancel" data-arg="${n}" title="Cancel ${esc(UNITS[q.type].name)}"><img src="${sp.icon('unit', q.type)}" alt=""><i style="height:${100 - pc}%"></i></button>`;
        }).join('') + (e.popBlocked ? `<span class="warn-text">Build houses: no room for more people</span>` : '') + `</div>`;
      }
    }
    if (html !== this.infoSig) { this.infoSig = html; this.el.info.innerHTML = html; }
  }
}
