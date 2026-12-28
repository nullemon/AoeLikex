// The leaders with whom a battle is lost, always in sight: under the lintel on the right a small plate for each, with the picture, the name and what is left of their strength.
// A click takes the view to them. Who they are is noted by hero() and lead() in js/missions/kit.js in g.task.leaders. Not on a phone, where the first task says the same in words.
import { strength } from './missions/kit.js';

export class Leaders {
  constructor(app) {
    this.app = app; this.t = 0; this.sig = '';
    this.at = Object.assign(document.createElement('div'), { id: 'leaders', hidden: true }); document.getElementById('hud').append(this.at);
    this.at.addEventListener('click', (e) => { const b = e.target.closest('[data-id]'), u = b && app.game && app.game.byId.get(+b.dataset.id); if (!u) return; app.audio.play('click'); app.renderer.centerOn(u.x, u.y); if (u.owner === 0 && !u.fled) app.input.setSelection([u]); b.blur(); });
  }
  update(g, dt) {
    if ((this.t -= dt) > 0 && this.game === g) return; this.t = 0.2; this.game = g;
    const all = g.mission && !g.over ? (g.task?.leaders || []).filter((l) => !l.away && !l.out).slice(0, 3) : [], sig = all.map((l) => l.type + l.id).join();
    if (sig !== this.sig) {
      this.sig = sig; this.at.hidden = !all.length;
      this.at.replaceChildren(...all.map((l) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'cmd plate'; b.dataset.id = l.id; b.title = l.soft ? `${l.name}. Click to choose and go there.` : `${l.name}${g.task.village ? ': carried home when badly wounded. The battle is lost only when the Royal Hall has fallen too.' : ': if badly wounded, the battle is lost.'} Click to choose and go there.`; b.innerHTML = `<img data-pic="unit:${l.type}:0" alt=""><span><b></b><u class="gauge"><i></i></u></span>`; b.querySelector('b').textContent = l.name; return b; }));
      this.app.ui.fillPics(this.at);
    }
    all.forEach((l, k) => {
      const u = g.byId.get(l.id), s = u && !u.dead ? strength(u) : l.now, b = this.at.children[k]; if (!b) return;
      b.querySelector('i').style.width = Math.ceil(s * 100) + '%'; b.classList.toggle('hurt', s < 0.6); b.classList.toggle('dire', s < 0.3);
    });
  }
}
