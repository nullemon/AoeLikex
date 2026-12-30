// The town of this film: a walled town in a bend of a river (the ground of the battle before Delhi, without its battle and without its name). One place from the first light to the last night.
// VAR: ages (a few huts grow through four ages in one shot), life (a day in the finished town), host (the enemy comes; both lines stand), battle (day), night (rain, lanterns). Times are in seconds of the scene; CAM and the weather are given here.
(async()=>{const V=window.VAR.split(' ')[0],g=app.game,R=app.renderer,M=g.map,Z=M.size,W=app.weather,L=app.life,K=await import('/js/missions/kit.js'),O=K.O;
g.revealAll();for(const p of g.players){p.visible.fill(1);if(p.explored)p.explored.fill(1)}g.fogVersion++;g.updateFog=()=>{};app.ai=null;app.nudge=app.graze=app.advise=()=>{};R.zoomMin=()=>.1;
Object.defineProperty(g,'over',{get:()=>false,set(){}});if(R.bits)R.bits.bar=()=>{};
window.dark=0;window.LAMPS=[];g.task={};g.mission={id:'delhi',names:['Delhi','Host'],folk:true,night:()=>window.dark,lights:()=>window.LAMPS,rings:()=>[],signs:()=>[],tasks:()=>[],risks:()=>[],judge(){}};
for(const e of g.ents.slice())if(e.kind==='unit'){e.dead=true;g.ents.splice(g.ents.indexOf(e),1);g.byId.delete(e.id)}
g.active=g.ents.filter(e=>e.kind!=='node');if(g.corpses)g.corpses.length=0;for(const p of g.players)p.popCap=900;
const {rng}={rng:mk(77)},town=()=>g.ents.filter(e=>e.kind==='building'&&!e.dead);
for(const e of town()){e.owner=0;e.style=undefined;e.fled=true;if(/wall|gate/.test(e.type)&&e.tx>O+30&&e.ty<O+50){e.dead=true;g.ents.splice(g.ents.indexOf(e),1);g.active.splice(g.active.indexOf(e),1);for(let k=0;k<Z*Z;k++)if(M.occ[k]===e.id)M.occ[k]=0}} // the old fort down the river is not of this town
const put=(t,x,y)=>{const b=K.raise(g,t,0,O+x,O+y);if(b)b.fled=true;return b};
const AGE0=V==='ages'?1:4;g.players[0].age=AGE0;g.players[1].age=4;
// more houses, so that the town is full: yards of soldiers outside the walls, streets inside
for(const [t,x,y] of [['house',-6,50],['house',7,46],['storehouse',9,49],['house',6,54],['tower',-9,60],['tower',10,59],['range',-14,57],['stable',-15,62],['elephantpen',17,48],['house',14,56],['house',17,54]])put(t,x,y);
const away=(f)=>{for(const e of g.ents)if(e.kind==='node'&&f(e)&&e.type!=='tree'||e.kind==='node'&&f(e))g.kill(e);g.ents=g.ents.filter(e=>{if(e.dead)g.byId.delete(e.id);return !e.dead});g.active=g.active.filter(e=>!e.dead)};
const near=(x,y,r)=>g.ents.filter(e=>e.kind==='node'&&Math.hypot(e.x-O-x,e.y-O-y)<r);
away(e=>{const x=e.x-O,y=e.y-O;return x>-16&&x<20&&y>38&&y<66});
const man=(x,y,type='villager',o=0)=>{const u=g.addUnit(type,o,O+x,O+y);if(u)u.stay=null;return u};
const {ownerFolk}={};const people=[];
const walkers=[];const stroll=(way,n,type,speed=1,gap=1)=>{for(let k=0;k<n;k++){const q=k*gap%way.length,u=man(way[q|0][0]+rng()*.8,way[q|0][1]+rng()*.8,type);if(!u)continue;u.at=q|0;u.leg=k%2?1:-1;u.way=way;u.speedK=speed;walkers.push(u)}};
const walk=()=>{for(const u of walkers){if(u.dead||(u.order&&u.order.t==='move'))continue;u.at+=u.leg;if(u.at<0||u.at>=u.way.length){u.leg=-u.leg;u.at+=2*u.leg}const [x,y]=u.way[u.at];if(u.type==='villager')u.carry=u.leg>0?{res:'food',n:10}:null;g.cmdMove([u],O+x+(u.id%3)*.45,O+y+(u.id%2)*.6,false)}};
const animals=(on)=>{if(!L.ready||L.game!==g)return;if(!on){L.groups.length=0;return}};
for(const e of g.ents.filter(e=>e.kind==='beast')){e.dead=true;g.ents.splice(g.ents.indexOf(e),1);const k=g.active.indexOf(e);if(k>=0)g.active.splice(k,1)}
// ---- light in the houses and before the doors
const H=R.hearth,lit=new Map();const homesLit=e=>!e.def.line&&e.type!=='farm'&&e.type!=='tower'&&!/wall|gate/.test(e.type);
{const hd=H.draw.bind(H);let seen=[];H.draw=(c,e,l,w)=>{seen.push([e,l,w]);hd(c,e,l,w)};const d=R.draw.bind(R);R.draw=(...a)=>{seen=[];const now=performance.now()/1000;if(window.LIT!==undefined)for(const e of g.ents)if(e.kind==='building'&&homesLit(e))H.lit.set(e,{v:window.LIT,t:now});d(...a);if(window.dark>.1&&window.LIT>0){const c=R.ctx;c.save();c.setTransform(R.k,0,0,R.k,R.ox,R.oy);for(const [e,l,w] of seen){const q=H.lit.get(e);if(!q)continue;const v=q.v;q.v=v*.5;hd(c,e,l,w);q.v=v}c.restore()}};
 for(const k in app.sprites.man.hearths){const f=app.sprites.man.hearths[k].file;if(!H.sheets.has(f)){const i=new Image();i.src='assets/sprites/'+f;H.sheets.set(f,i)}}
 window.houseLamps=()=>town().filter(homesLit).map(e=>({x:e.x+e.size*.42,y:e.y+e.size*.42,r:e.size*.5}))}
{const A=app.audio,pl=A.play.bind(A);A.play=(n,...r)=>['alarm','trained','built','error','click'].includes(n)?undefined:pl(n,...r)}
const sky=(keys)=>{W.sky.glow=()=>null;return s=>{let i=0;while(i<keys.length-2&&keys[i+1][0]<=s)i++;const a=keys[i],b=keys[i+1],v=Math.max(0,Math.min(1,(s-a[0])/(b[0]-a[0]))),m=a.map((q,n)=>q+(b[n]-q)*v);W.forced=m.slice(1,5);W.soaked={wet:m[5],pool:m[6],run:m[7]};W.cloud=m[1];W.wind=m[2];W.rain=m[3];W.storm=m[4];W.wet=m[5];W.pool=m[6];W.run=m[7]}}; // second, cloud, wind, rain, storm, wet, pools, running water
let step=()=>{},weather=sky([[0,.2,.2,0,0,0,0,0],[99,.2,.2,0,0,0,0,0]]),wild=true;
const did={},once=(k,s,at,f)=>{if(!did[k]&&s>=at){did[k]=1;f()}};
const SMOOTH=q=>q*q*(3-2*q),path=(Q)=>s=>{let z=0;while(z<Q.length-2&&Q[z+1][0]<=s)z++;const a=Q[z],b=Q[z+1],u=Math.max(0,Math.min(1,(s-a[0])/(b[0]-a[0])));return[Math.exp(Math.log(a[1])*(1-u)+Math.log(b[1])*u),O+a[2]+(b[2]-a[2])*u,O+a[3]+(b[3]-a[3])*u]};
window.O=O;

if(V==='ages'){ // one shot of ten seconds: eight huts by the river; at 3, 5 and 7 a new age runs outward from the hall, house by house, and with each age more of the town rises from the ground
 const all=town(),hall=all.find(e=>e.type==='town'),line=e=>/wall|gate/.test(e.type),d=e=>Math.hypot(e.x-hall.x,e.y-hall.y);
 const first=all.filter(e=>!line(e)&&['house','storehouse','market','town'].includes(e.type)).sort((a,b)=>d(a)-d(b)).slice(0,9);
 const plan=new Map();for(const e of all){const r=d(e)/26;if(first.includes(e)){plan.set(e,-1);continue}plan.set(e,line(e)?1.1+r*1.6:e.type==='tower'||['range','stable','elephantpen','barracks'].includes(e.type)?(4.9+r*.9):(2.9+r*1.2+(e.id%3)*.3))}
 const AT=[0,0,3,5,7];for(const e of all)if(plan.get(e)>=0){e.built=false;e.progress=0;e.gone=true}
 const f0=R.building&&0;const list=g.ents;window.HIDE=new Set(all.filter(e=>e.gone));for(const e of window.HIDE){g.ents.splice(g.ents.indexOf(e),1);const k=g.active.indexOf(e);if(k>=0)g.active.splice(k,1)}
 for(const e of all)e.style=1;
 stroll([[-4,58],[-3,53],[-1,48],[1,45]],6,'villager',1,.7);stroll([[8,52],[4,49],[0,47],[-4,49]],6,'villager',1,.7);stroll([[-8,46],[-2,46],[6,44]],5,'villager',1,.6);stroll([[2,60],[1,64],[0,70]],4,'villager',1,.7);
 step=(s)=>{for(const e of all){const p=plan.get(e);if(p>=0&&!e.built){if(s>=p){if(window.HIDE.delete(e)){g.ents.push(e);g.active.push(e)}e.progress=Math.min(1,(s-p)/(line(e)?.55:.95));e.hp=e.maxHp*Math.max(.05,e.progress);if(e.progress>=1){e.built=true;e.hp=e.maxHp}}else e.progress=0}
   const r=d(e)/26*.85;let a=1;for(const k of [2,3,4])if(s>=AT[k]+r)a=k;if(e.style!==a){e.style=a;if(!window.HIDE.has(e)&&!line(e))R.puff&&R.puff(e)}}
  const a=s>=7.3?4:s>=5.3?3:s>=3.3?2:1;if(g.players[0].age!==a)g.players[0].age=a};
 weather=sky([[0,.25,.2,0,0,0,0,0],[10,.15,.2,0,0,0,0,0]]);
 if(window.VAR.split(' ')[1]==='new22'){ // the trailer of order 22: ten seconds, shown in five; four ages, and each by the game's own new age (Version 113, js/town.js): it runs outwards from the hall. A building that comes later stands from the age in which it was built
  for(const e of all){e.style=0;delete e.style}for(const u of walkers)u.speedK=.6;const T=[0,0,1.85,4.85,6.85],rise=new Map();for(const e of all){const p=plan.get(e),r=d(e)/26;rise.set(e,p<0?-1:p<2.9?T[2]+1.5+r*1.5:p<4.9?T[3]+.9+r*1.3+(e.id%3)*.15:T[4]+1+r*1.5)}
  step=s=>{for(const e of all){const p=rise.get(e);if(p>=0&&!e.built){if(s>=p){if(window.HIDE.delete(e)){g.ents.push(e);g.active.push(e)}e.progress=Math.min(1,(s-p)/(line(e)?.6:1));e.hp=e.maxHp*Math.max(.05,e.progress);if(e.progress>=1){e.built=true;e.hp=e.maxHp}}else e.progress=0}}
   const a=s>=T[4]?4:s>=T[3]?3:s>=T[2]?2:1;if(g.players[0].age!==a)g.players[0].age=a};
  window.CAM=path([[-1,2.3,-3.2,45.6],[0,2.25,-3.1,45.7],[1.4,2.12,-2.9,45.9],[9.2,.98,.9,50.4],[11,.95,1,50.6]])}
 window.CAM=path([[-1,1.72,-2.6,45.8],[0,1.7,-2.5,45.9],[10.1,.74,1.5,51.2]]);
 if(window.VAR.split(' ')[1]==='quick'){ // the same quicker, an age every 1.8 seconds or as the third word says (tools/film/films20)
  const q=step,D=+window.VAR.split(' ')[2]||1.8,K=[[-9,-9],[0,0],[D,3],[2*D,5],[3*D,7],[3*D+2.2,10]];step=s=>{let i=0;while(i<K.length-2&&K[i+1][0]<=s)i++;const a=K[i],b=K[i+1];q(a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0]))};window.CAM=path([[-1,1.72,-2.6,45.8],[0,1.7,-2.5,45.9],[7.4,.78,1.4,51]]);
  if(window.VAR.split(' ')[2]==='brief'){K.splice(0,9,[-9,-9],[0,0],[1.9,2.6],[3.8,4.6],[5.4,6.2],[7.4,8.4],[10.4,11]);window.CAM=path([[-1,2.5,-3.4,45.4],[0,2.44,-3.3,45.4],[2.4,1.8,-2.5,45.9],[10.6,.78,1.4,51]])} // the same in 10.4 seconds (the trailer)
  if(window.VAR.split(' ')[2]==='whole'){K.splice(0,9,[-9,-9],[0,0],[6.2,2.6],[8,4.6],[9.6,6.2],[11.4,8.4],[14,11]);window.CAM=path([[-1,2.72,-3.5,45.4],[0,2.7,-3.4,45.4],[6.4,1.8,-2.5,45.9],[14.8,.78,1.4,51]])}} // the quiet village first, then its ages, 14.4 seconds in one shot
}
if(V==='life'){ // a day: market 1-, fields 5-, the beacon 12-
 stroll([[-4,58],[-3,53],[-1,48],[1,45]],8,'villager',1,.7);stroll([[8,52],[4,49],[0,47],[-4,49]],7,'villager',1,.7);stroll([[12,43],[7,43],[3,43]],5,'villager',1,.6);stroll([[1.5,54.5],[5,55],[7,51.5]],7,'villager',.8,.4);stroll([[2,51],[1.6,56]],4,'villager',.8,.5);stroll([[-3,47],[2,50],[-1,52],[-5,50]],10,'villager',.8,.4);stroll([[-5,45],[0,45.5],[0,50]],6,'villager',.9,.5);
 stroll([[16,52],[22,50],[30,49]],5,'villager',1,.6);
 const farms=[];for(const [x,y] of [[21,53],[25,53],[29,53],[21,57],[25,57],[29,57]]){const f=put('farm',x,y);if(f){farms.push(f);f.built=true;for(let k=0;k<3;k++){const u=man(f.tx-O+k,f.ty-O+3);if(u)g.cmdGather([u],f)}}}
 const B=put('beacon',-5,66);window.BEACON=B;const T0=put('lookout',-11,64);for(const [x,y] of [[-3.4,65.4],[-3,66.6]])man(x,y,'guardsman');
 window.PLACES=[...farms,B,T0].map(e=>e&&[e.type,e.tx-O,e.ty-O]);
 weather=sky([[0,.15,.2,0,0,0,0,0],[99,.15,.2,0,0,0,0,0]]);window.CHECK=window.PLACES;
 step=s=>{once('fire',s,13,()=>{B.lit=true})};
}
if(V==='rains22'){ // the great rain breaks over the fields: lightning, everybody runs home
 const F=[];for(const [x,y] of [[21,53],[25,53],[29,53],[21,57],[25,57],[29,57]]){const f=put('farm',x,y);if(f){f.built=true;F.push(f)}}const run=[];for(let k=0;k<22;k++){const u=man(20+(k%8)*1.6,52.5+(k*.37%1)*7,'villager');if(u){u.speedK=2.1;run.push(u)}}
 weather=sky([[0,1,1,.9,.8,1,.5,.9],[99,1,1,1,.9,1,.7,1]]);W.sky.glow=()=>window.now>=.12&&window.now<2.1?[g.time-(window.now-.12),1]:null;wild=false;L.air&&(L.air.length=0);step=s=>{for(const f of F)f.amount=f.def.food*.76;once('run',s,0,()=>run.forEach((u,k)=>g.cmdMove([u],O+9+(k%3),O+50+(k%6)*1.4,false)))}}
if(V==='far'){weather=sky([[0,.3,.25,0,0,0,0,0],[99,.3,.25,0,0,0,0,0]])}
if(['host','battle','night','form','siege'].includes(V)){ // ---- the war. Nobody here is a named man, nothing is drawn by oxen, and no animal of the land is on the field
 wild=false;for(const e of town())if(e.type==='house'&&e.ty>O+63&&e.tx<O+22){const keep=e.tx-O===11||e.tx-O===13;if(!keep){e.dead=true;g.ents.splice(g.ents.indexOf(e),1);g.active.splice(g.active.indexOf(e),1);for(let k=0;k<Z*Z;k++)if(M.occ[k]===e.id)M.occ[k]=0}}
 away(e=>{const x=e.x-O,y=e.y-O;return x>-30&&x<30&&y>60&&y<142});
 const G={},all=[];const add=(k,t,o,x,y)=>{const u=man(x,y,t,o);if(!u)return;(G[k]=G[k]||[]).push(u);all.push(u);g.face(u,0,o?-1:1);return u};
 const siege=()=>{for(const [k,l] of Object.entries(G)){for(const u of l){u.dead=true;g.ents.splice(g.ents.indexOf(u),1);g.active.splice(g.active.indexOf(u),1);g.byId.delete(u.id)}delete G[k]}all.length=0;block('se','warelephant',1,-7,66,4,1,3.6);block('sm','swordsman',1,-8,65,16,2,1);block('sb','archer',1,-8,70,16,2,1.05);block('sr','mughalhorse',1,-14,75,16,2,1.3,1.7);block('sg','archer',0,-6,57.5,10,1,1)};
 // a block: n men in rows of w along x, the first row at y0, the others behind
 var block=(k,t,o,x0,y0,w,rows,dx=.9,dy=.95)=>{for(let r=0;r<rows;r++)for(let c=0;c<w;c++)add(k,t,o,x0+c*dx,y0+(o?1:-1)*r*dy)};
 const alive=l=>(l||[]).filter(u=>!u.dead),on=(l,dx,dy,am=true)=>alive(l).forEach(u=>g.cmdMove([u],u.x+dx,u.y+dy,am)),slow=(l,k)=>alive(l).forEach(u=>u.speedK=k),fresh=(l,q)=>alive(l).forEach(u=>{u.hp=u.maxHp*q});
 const oy=V==='siege'?30:V==='night'?68:74,fy=V==='siege'?160:V==='host'?104:V==='battle'?93:V==='form'?112:75.5;
 // our own: spears in front, swords, bows behind, riders on both wings, elephants behind the middle
 if(V==='form'){block('foot','guardsman',0,-6,72,12,2);block('sword','swordsman',0,-6,69.6,12,2);block('bow','archer',0,-6,67.2,12,2);block('horseL','horseman',0,-13,71,5,3,1.1,1.5);block('horseR','horseman',0,8,71,5,3,1.1,1.5);block('ele','warelephant',0,-4,64.4,4,1,2.6)}
 else{block('foot','guardsman',0,-9,oy,18,2,1);block('sword','swordsman',0,-9,oy-2.2,18,1,1);block('bow','archer',0,-9,oy-3.8,18,2,1);block('horseL','horseman',0,-17,oy-.4,6,2,1.1,1.6);block('horseR','horseman',0,11,oy-.4,6,2,1.1,1.6);block('ele','warelephant',0,-6,oy-6.6,V==='night'?2:4,1,3.4)}
 for(const e of town())if(e.type==='tower')for(let k=0;k<3;k++){const u=man(e.x-O,e.y-O+2,'archer',0);if(u)g.cmdEnter([u],e)}
 // the host: broad blocks with lanes between them, riders on the wings, elephants in the second line
 const big=V==='host'||V==='form';
 block('f1','swordsman',1,-10,fy,9,3,.95);block('f2','swordsman',1,1,fy,9,3,.95);block('fb','archer',1,-10,fy+3.6,20,2,.95);
 block('fl','mughalhorse',1,-19,fy+.4,6,3,1.15,1.7);block('fr','mughalhorse',1,12,fy+.4,6,3,1.15,1.7);block('fe','warelephant',1,-8,fy+7.6,V==='night'?3:5,1,4);
 if(big){block('f3','matchlockman',1,-10,fy+11,9,4,.95);block('f4','matchlockman',1,1,fy+11,9,4,.95);block('fl2','horseman',1,-20,fy+9,7,4,1.15,1.7);block('fr2','horseman',1,12,fy+9,7,4,1.15,1.7);block('fe2','warelephant',1,-8,fy+17.5,5,1,4);block('f5','swordsman',1,-10,fy+21,20,3,.95);block('f6','guardsman',1,-10,fy+25.5,20,3,.95);block('fl3','mughalhorse',1,-20,fy+17,7,4,1.15,1.7);block('fr3','mughalhorse',1,12,fy+17,7,4,1.15,1.7)}
 if(V==='siege')siege();
 const own=()=>all.filter(u=>!u.owner),foe=()=>all.filter(u=>u.owner===1);
 const slowBeat=0;
 if(V==='host'){ // one slow, even step for the whole host
  step=s=>{once('go',s,-9,()=>{for(const u of foe()){u.speedK=.62/(u.def.speed||1);g.cmdMove([u],u.x,u.y-24,false);u.firm=1}});once('halt',s,7.6,()=>{for(const u of foe()){u.order=null;u.path=null}})};
  weather=sky([[0,.75,.45,0,0,0,0,0],[99,.75,.45,0,0,0,0,0]]);
 }
 if(V==='form'){const pl=g.players[0];Object.assign(pl.res,{food:1840,wood:1260,stone:720,iron:960});Object.defineProperty(pl,'popCap',{get:()=>200,set(){}});app.ui.kindSlots&&app.ui.kindSlots.clear();weather=sky([[0,.7,.4,0,0,0,0,0],[99,.7,.4,0,0,0,0,0]]);
  step=s=>{once('sel',s,.35,()=>{for(const u of own())if(['foot','sword','bow'].some(k=>G[k].includes(u)))app.view.selected.add(u.id)});once('walk',s,.9,()=>{on(G.foot,0,5,false);on(G.sword,0,5,false);on(G.bow,0,5,false)})}}
 if(V==='battle'){weather=sky([[0,.85,.5,0,0,0,0,0],[14,1,.7,0,0,0,0,0],[17,1,.7,.05,0,.05,0,0],[30,1,.8,.4,.3,.5,.1,.3]]);
  step=s=>{ // before second 3 both lines stand; then they run at each other
   once('hurt',s,-9,()=>{for(const k of ['foot','sword','f1','f2','fb','bow'])G[k].forEach(u=>u.speedK=1.35);fresh(G.foot,.7);fresh(G.sword,.7);fresh(G.f1,.6);fresh(G.f2,.6);fresh(G.fl,.6);fresh(G.fr,.6);fresh(G.horseL,.7);fresh(G.horseR,.7)});
   once('run',s,3,()=>{on(G.foot,0,9);on(G.sword,0,9);on(G.horseL,0,13);on(G.horseR,0,13);on(G.f1,0,-10);on(G.f2,0,-10);on(G.fl,0,-14);on(G.fr,0,-14)});
   once('bows',s,3.6,()=>{on(G.bow,0,5);on(G.fb,0,-7)});once('ele',s,6.5,()=>{on(G.ele,0,14);on(G.fe,0,-13)});
   for(const e of town())if(e.tx-O>=8&&e.tx-O<16&&e.ty-O>62&&e.type==='house')e.hp=s<9?e.maxHp:Math.max(e.maxHp*.2,e.maxHp*(1-(s-9)/6));
  }}
 if(V==='siege'){ // the southern gates: foot, bows and elephants of the host against the wall; what burns is wall, tower, stable and a house, set by the scene
  weather=sky([[0,1,.8,.05,0,.1,0,0],[8,1,.8,.35,.2,.4,.1,.3]]);
  step=s=>{once('go',s,-9,()=>{for(const u of G.sf||[])u.firm=1;const w=n=>town().filter(e=>e.def.line||/gate/.test(e.type)).sort((a,b)=>Math.hypot(a.x-O-n[0],a.y-O-n[1])-Math.hypot(b.x-O-n[0],b.y-O-n[1]))[0];
    const a=w([-3,61.5]),b=w([2,61.5]),c=w([5,58.5]);G.se.forEach((u,k)=>g.cmdAttack([u],[a,a,b,c][k%4]));G.sm.forEach((u,k)=>g.cmdAttack([u],[a,b,b,c][k%4]));g.cmdAttack(G.sb,b)});
   for(const e of town()){const x=e.tx-O,y=e.ty-O,D=Math.hypot(x-1,y-60);if(e.def.line&&D<4.5&&!/gate/.test(e.type))e.hp=e.maxHp*.42;else if(/gate/.test(e.type)&&D<5)e.hp=e.maxHp*(.62);else if(e.type==='house'&&(x===1&&y===59||x===-6&&y>55))e.hp=e.maxHp*.3;else if(e.owner===0)e.hp=e.maxHp}
   for(const u of all)if(!u.dead)u.hp=Math.max(u.hp,u.maxHp*.5)}}
 if(V==='night'){if(window.VAR.split(' ')[1]==='guns'){for(const k of ['foot','sword','horseL','horseR'])G[k].forEach(u=>{u.y-=2.2;u.hold=u.firm=1});for(const k of ['f1','f2','fl','fr','fb'])G[k].forEach(u=>{u.y+=2});block('gun','cannon',0,-9,69.2,9,1,2.2);G.gun.forEach(u=>{u.firm=1;u.maxHp=u.hp=9000})}window.LIT=1;const lamps=houseLamps();const torch=[];
  weather=sky([[0,1,.8,.85,.8,1,.4,.8],[99,1,.8,.85,.8,1,.4,.8]]);
  W.sky.glow=()=>{for(const [a,f] of [[2.0,.85],[7.2,.9]])if(window.now>=a&&window.now<a+3)return[g.time-(window.now-a),f];return null};
  for(const k of ['foot','sword','bow','f1','f2','fb'])(G[k]||[]).forEach((u,n)=>{if(n%7===3)torch.push(u)});
  step=s=>{window.dark=.84;window.LAMPS=[...lamps,...torch.filter(u=>!u.dead).map(u=>({x:u.x,y:u.y,r:2.3})),...town().filter(e=>e.hp<e.maxHp*.6).map(e=>({x:e.x,y:e.y,r:4.5}))];
   once('go',s,-9,()=>{fresh(all,.95);if(!G.gun)for(const k of ['foot','sword','horseL','horseR'])on(G[k],0,3);for(const k of ['f1','f2','fl','fr'])on(G[k],0,G.gun?-1.5:-3)});
   if(G.gun)once('guns',s,1.9,()=>{const T=alive(G.f1).concat(alive(G.f2));G.gun.forEach((u,k)=>{u.cool=0;g.cmdAttack([u],T.slice().sort((a,b)=>Math.hypot(a.x-u.x,a.y-u.y-5)-Math.hypot(b.x-u.x,b.y-u.y-5))[0])})});once('ele',s,1,()=>{on(G.fe,0,-9);on(G.ele,0,6)});
   for(const e of town())if(e.type==='house'&&e.tx-O===11&&e.ty-O>62)e.hp=e.maxHp*.35}}
}
if(app.folk&&L.ready){try{app.folk.begin(g)}catch(e){}for(const e of town())e.fled=false}
window.scene=(s)=>{window.now=s;document.querySelectorAll('.toast').forEach(e=>e.remove());if(!wild)animals(false);weather(s);walk();step(s);
 if(!wild){const q=window.CHECK=window.CHECK||{named:0};if(g.corpses&&g.corpses.some(c=>c.type&&app.game.constructor&&/ashoka|pratap|shivaji/.test(c.type)))q.named++;q.own=g.active.filter(e=>e.kind==='unit'&&!e.dead&&e.owner===0).length;q.foe=g.active.filter(e=>e.kind==='unit'&&!e.dead&&e.owner===1).length;q.beasts=L.groups?L.groups.length:0}};
return JSON.stringify({V,O,n:town().length})})()
