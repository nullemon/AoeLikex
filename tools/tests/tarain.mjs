// node tools/tests/tarain.mjs <easy|standard|hard> <mode> <seed ...>: a simple practice player. Modes: hold (the centre stands, the wings too),
// wings (the centre stands, the wings ride round when the lancers have charged), early (the wings ride out at 45 s), charge (everybody, at once).
// In all of them the king is led back when he is badly hurt, as the game tells the player to do.
import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js'; await summon('tarain');
import { freeze, thaw } from '../../js/save.js';
const [diff = 'standard', mode = 'wings', ...seeds] = process.argv.slice(2);
if (!seeds.length) seeds.push('1'); // without words it still plays one battle
for (const seed of seeds) {
let g = new Game({ seed: +seed, difficulty: diff, mission: 'tarain' }), n=0, S1; const log=[];
const T0=Date.now();
while (g.time < 900 && !g.over && Date.now()-T0<60000) {
  g.tick(1/30); for (const e of g.events) if (e.type==='say') log.push(Math.round(g.time)+' '+e.text.slice(0,40)); g.events.length=0;
  if (++n%60===0) { const K=g.ents.find(e=>e.type==='prithviraj'); if(K&&K.hp<K.maxHp*.55){ g.cmdMove([K],91,91,false);}  const m=g.ents.filter(e=>!e.dead&&!e.fled&&e.owner===0&&e.kind==='unit'), foes=g.ents.filter(e=>!e.dead&&!e.fled&&e.owner===1);
    if(mode==='charge'||(mode==='early'&&g.time>45)||(mode==='wings'&&g.task.stage>=2&&g.time>g.task.next-36)) for(const u of m) if(!u.order&&(mode==='charge'||u.type==='rajput'||g.task.stage>=4)){let b=null,bd=1e9;for(const e of foes){const d=Math.hypot(e.x-u.x,e.y-u.y);if(d<bd){bd=d;b=e}} if(b&&!(u.def.hero&&bd>9)) g.cmdMove([u],b.x,b.y,true);} }
  if (n===1800&&!S1){S1=freeze(g,null);const r=thaw(S1).game,o=JSON.parse(S1),p=JSON.parse(freeze(r,null));for(const k in o)if(!['at','luck','players'].includes(k)&&JSON.stringify(o[k])!==JSON.stringify(p[k]))log.push('DIFF '+k+' '+JSON.stringify(o[k]).slice(0,330)+' // '+JSON.stringify(p[k]).slice(0,330))}
}
console.log(diff,mode,seed,g.over,Math.round(g.time),JSON.stringify(g.stats.map(s=>[s.killed,s.lost])),mode==='hold'&&seed===seeds[0]?log:log.filter(x=>/DIFF/.test(x)));
}
