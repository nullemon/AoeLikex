import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js'; await summon('kalinga');
import { AI } from '../../js/ai.js';
import { freeze, thaw } from '../../js/save.js';
const [diff, seed, mode='smart'] = process.argv.slice(2);
let g = new Game({ seed: +seed, difficulty: diff, mission: 'kalinga' });
if (mode==='map') { const N=72; for (let j=0;j<32;j++){ let r=''; for(let i=0;i<32;i++){ const b=g.map.block[j*N+i], e=b&&g.byId.get(b); r+= e? ({wall:'#',tower:'T',town:'H',house:'h',barracks:'B',range:'R',stable:'S',elephantpen:'E',storehouse:'s'}[e.type]||'t'):'.'; } console.log(r);} process.exit(); }
g.difficulty = 'standard'; const a = new AI(g, 0); a.cfg = { ...a.cfg, firstAttack: 1e9, raid: 0, villagers: 16 }; a.command = () => {}; a.train = (b, army, keep, p) => { a.wave = 99; AI.prototype.train.call(a, b, army, keep, p); }; g.difficulty = diff;
const cnt = (o) => { const c = {}; g.ents.filter((e) => e.owner === o && !e.dead && e.type!=='wall').forEach((e) => { c[e.type] = (c[e.type] || 0) + 1; }); return JSON.stringify(c); };
let n = 0, t0=Date.now(), attack = false;
while (g.time < 2000 && !g.over && Date.now()-t0<280000) { g.tick(1 / 30); a.update(1 / 30);
  const army = g.ents.filter((e) => e.owner===0 && !e.dead && e.kind==='unit' && e.type!=='villager' && e.type!=='ashoka');
  const A=g.ents.find(e=>e.type==='ashoka'&&!e.dead); if(A&&mode!=='rush'&&!A.order&&Math.hypot(A.x-87,A.y-87)>4) g.cmdMove([A],88,88,false);
  const size=army.reduce((s,u)=>s+u.def.pop,0);
  if (Math.round(g.time*30)%150===0) { if (!attack && size>=(mode==='rush'?0:+(process.argv[5]||44))) attack = true; else if (attack && size<8) attack=false;
    if (attack) { const idle=army.filter(u=>!u.order); const inside=idle.filter(u=>u.x<55&&u.y<55), out=idle.filter(u=>!(u.x<55&&u.y<55)); if(out.length) g.cmdMove(out, 52, 50, true); const hall=g.ents.find(e=>e.owner===1&&e.type==='town'&&!e.dead); const mil=g.ents.find(e=>e.owner===1&&['tower','barracks'].includes(e.type)&&!e.dead&&Math.hypot(e.x-49,e.y-49)<9)||hall; if (inside.length&&mil) g.cmdAttack(inside, mil); } }
  for (const e of g.events) if (e.type === 'say') console.log(Math.round(g.time), e.text.slice(0, 60)); g.events.length = 0;
  if (g.time > n * 240) { n++; console.log(diff, Math.round(g.time), g.mission.tasks(g).join(' | '), cnt(0), cnt(1)); }
  if (n===2&&!globalThis.S1) { globalThis.S1=freeze(g,null); const s2=freeze(thaw(S1).game,null), st=(s)=>{const o=JSON.parse(s);delete o.at;delete o.luck;return JSON.stringify(o)}; console.log('save same', st(S1)===st(s2), S1.length); if(st(S1)!==st(s2)){const A=JSON.parse(S1),B=JSON.parse(s2);for(const k in A)if(!['at','luck'].includes(k)&&JSON.stringify(A[k])!==JSON.stringify(B[k])){ if(k==='ents')A.ents.forEach((e,i)=>{const x=JSON.stringify(e),y=JSON.stringify(B.ents[i]);if(x!==y)console.log('DIFF',x,'\n    ',y)});else console.log('DIFF',k,JSON.stringify(A[k]).slice(0,200),JSON.stringify(B[k]).slice(0,200))}} } }
console.log('END', diff, seed, mode, g.over, Math.round(g.time), g.task.end, JSON.stringify(g.stats), 'ms', Date.now()-t0);
