// node tools/tests/kalinga.mjs <difficulty> <seed> [smart | east | rush | map] [army]: smart goes in by a southern gate, east round to the gates that are not watched, over the ford to the right
import { Game } from '../../js/game.js';
import { summon } from '../../js/campaigns.js'; await summon('kalinga'); import { O as OFF } from '../../js/missions/kit.js'; const O = OFF - 29; // the places below were written when the field lay 29 tiles from the corner
import { AI } from '../../js/ai.js';
import { freeze, thaw } from '../../js/save.js';
const [diff, seed, mode='smart'] = process.argv.slice(2);
let g = new Game({ seed: +seed, difficulty: diff, mission: 'kalinga' });
if (mode==='map') { const N=g.map.size; for (let j=24+O;j<70+O;j++){ let r=''; for(let i=66+O;i<110+O;i++){ const b=g.map.occ[j*N+i], e=b&&g.byId.get(b); r+= e? ({wall:'#',tower:'T',town:'H',house:'h',barracks:'B',range:'R',stable:'S',elephantpen:'E',storehouse:'s'}[e.type]||'t'):'.'; } console.log(r);} process.exit(); }
g.difficulty = 'standard'; const a = new AI(g, 0); a.cfg = { ...a.cfg, firstAttack: 1e9, raid: 0, villagers: 16 }; a.command = () => {}; a.train = (b, army, keep, p) => { a.wave = 99; AI.prototype.train.call(a, b, army, keep, p); }; g.difficulty = diff;
const cnt = (o) => { const c = {}; g.ents.filter((e) => e.owner === o && !e.dead && e.type!=='wall').forEach((e) => { c[e.type] = (c[e.type] || 0) + 1; }); return JSON.stringify(c); };
const home = { ...g.map.starts[0] }, within = (u) => u.x > O + 72 && u.x < O + 101 && u.y > O + 32 && u.y < O + 61; // the city: js/missions/ashoka.js
let n = 0, t0=Date.now(), attack = false;
while (g.time < 1800 && !g.over && Date.now()-t0<540000) { g.tick(1 / 30); a.update(1 / 30);
  const army = g.ents.filter((e) => e.owner===0 && !e.dead && e.kind==='unit' && e.type!=='villager' && e.type!=='ashoka');
  const A=g.ents.find(e=>e.type==='ashoka'&&!e.dead); if(A&&mode!=='rush'&&!A.order&&Math.hypot(A.x-home.x,A.y-home.y)>5) g.cmdMove([A],home.x+1,home.y+4,false);
  const size=army.reduce((s,u)=>s+u.def.pop,0);
  if (Math.round(g.time*30)%150===0) {
    // the army gathers between the river and the city, out of reach of the towers, and goes in together
    if (!attack && (size >= (mode==='rush' ? 0 : +(process.argv[5]||44)) || (g.time > 1200 && size >= 34))) attack = 'gather'; else if (attack && size < 8) attack = false;
    const meet = mode === 'east' ? { x: O + 108, y: O + 54 } : { x: O + 93, y: O + 74 }, door = mode === 'east' ? { x: O + 97, y: O + 53 } : { x: O + 93, y: O + 57 };
    if (attack === 'gather') { const far = army.filter((u) => Math.hypot(u.x - meet.x, u.y - meet.y) > 5 + Math.sqrt(army.length) * 1.3); if (far.length <= army.length * 0.15) attack = 'storm'; else { const idle = far.filter((u) => !u.order); if (idle.length) g.cmdMove(idle, meet.x, meet.y, true); } }
    if (attack === 'storm') { const idle=army.filter(u=>!u.order); const inside=idle.filter(within), out=idle.filter(u=>!within(u)); if(out.length) g.cmdMove(out, door.x, door.y, true); const hall=g.ents.find(e=>e.owner===1&&e.type==='town'&&!e.dead); const mil=g.ents.find(e=>e.owner===1&&['tower','barracks'].includes(e.type)&&!e.dead&&Math.hypot(e.x-door.x,e.y-door.y)<8)||hall; if (inside.length&&mil) g.cmdAttack(inside, mil); }
  }
  for (const e of g.events) if (e.type === 'say') console.log(Math.round(g.time), e.text.slice(0, 60)); g.events.length = 0;
  if (g.time > n * 240) { n++; console.log(diff, Math.round(g.time), g.mission.tasks(g).join(' | '), cnt(0), cnt(1)); }
  if (n===2&&!globalThis.S1) { globalThis.S1=freeze(g,null); const s2=freeze(thaw(S1).game,null), st=(s)=>{const o=JSON.parse(s);delete o.at;delete o.luck;return JSON.stringify(o)}; console.log('save same', st(S1)===st(s2), S1.length); if(st(S1)!==st(s2)){const A=JSON.parse(S1),B=JSON.parse(s2);for(const k in A)if(!['at','luck'].includes(k)&&JSON.stringify(A[k])!==JSON.stringify(B[k])){ if(k==='ents')A.ents.forEach((e,i)=>{const x=JSON.stringify(e),y=JSON.stringify(B.ents[i]);if(x!==y)console.log('DIFF',x,'\n    ',y)});else console.log('DIFF',k,JSON.stringify(A[k]).slice(0,200),JSON.stringify(B[k]).slice(0,200))}} } }
console.log('END', diff, seed, mode, g.over, Math.round(g.time), g.task.end, JSON.stringify(g.stats), 'ms', Date.now()-t0);
