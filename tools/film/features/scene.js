// The scenes of the feature film. Everything is the game's own: houses, growth, weather, people, animals; only times, places and orders are given here.
// VAR: one or more of moss rain grass rice tree rise ages court beasts form gate ruin, joined by +; times are seconds of the scene.
(async()=>{const V=window.VAR.split('+'),none=0,g=app.game,R=app.renderer,M=g.map,Z=M.size,W=app.weather,L=app.life,ORD=await import('/js/orders.js'),TG=await import('/js/tallgrass.js');
g.revealAll();for(const p of g.players){p.visible.fill(1);if(p.explored)p.explored.fill(1);p.popCap=900}g.fogVersion++;g.updateFog=()=>{};app.ai=null;app.nudge=app.graze=app.advise=()=>{};R.zoomMin=()=>.1;
Object.defineProperty(g,'over',{get:()=>false,set(){}});if(R.bits)R.bits.bar=()=>{};{const A=app.audio,pl=A.play.bind(A);A.play=(n,...r)=>['alarm','trained','built','error','click'].includes(n)?undefined:pl(n,...r)}
const gone=(f)=>{for(const e of g.ents)if(f(e)){e.dead=true;g.byId.delete(e.id);if(e.kind!=='unit')for(let j=0;j<(e.h||e.size||1);j++)for(let i=0;i<(e.w||e.size||1);i++){const k=(e.ty+j)*Z+e.tx+i;if(M.occ[k]===e.id)M.occ[k]=0;}if(e.kind==='node'){const k=e.ty*Z+e.tx;M.block[k]=0;if(M.occ[k]===e.id)M.occ[k]=0}}g.ents=g.ents.filter(e=>!e.dead);g.active=g.active.filter(e=>!e.dead)};
gone(e=>e.kind==='unit'||e.kind==='beast');if(g.corpses)g.corpses.length=0;
const clear=(x,y,r,keep)=>gone(e=>e.kind==='node'&&Math.hypot(e.x-x,e.y-y)<r&&!(keep&&keep(e)));
const put=(t,x,y,o={})=>{const b=g.addBuilding(t,o.owner||0,x,y,o.built!==false);if(!b)return null;if(o.look!==undefined)b.look=o.look;if(o.style)b.style=o.style;return b};
const man=(x,y,t='villager',o=0)=>{const u=g.addUnit(t,o,x,y);if(u){u.stay=null}return u};
const walkers=[];const stroll=(way,n,t,sp=1,gap=1,load)=>{for(let k=0;k<n;k++){const q=(k*gap)%way.length|0,u=man(way[q][0]+RA()*.6,way[q][1]+RA()*.6,t);if(!u)continue;u.at=q;u.leg=k%2?1:-1;u.way=way;u.speedK=sp;u.load=load;walkers.push(u)}};
const walk=()=>{for(const u of walkers){if(u.dead||(u.order&&u.order.t==='move'))continue;u.at+=u.leg;if(u.at<0||u.at>=u.way.length){u.leg=-u.leg;u.at+=2*u.leg}const [x,y]=u.way[u.at];if(u.type==='villager'&&u.load)u.carry=u.leg>0?{res:u.load,n:10}:null;g.cmdMove([u],x+(u.id%3)*.4,y+(u.id%2)*.5,false)}};
const sky=(keys)=>{W.sky.glow=()=>null;return s=>{let i=0;while(i<keys.length-2&&keys[i+1][0]<=s)i++;const a=keys[i],b=keys[i+1],v=Math.max(0,Math.min(1,(s-a[0])/(b[0]-a[0]))),m=a.map((q,n)=>q+(b[n]-q)*v);W.forced=m.slice(1,5);W.soaked={wet:m[5],pool:m[6],run:m[7]};W.cloud=m[1];W.wind=m[2];W.rain=m[3];W.storm=m[4];W.wet=m[5];W.pool=m[6];W.run=m[7]}}; // second, cloud, wind, rain, storm, wet, pools, running water
let weather=sky([[0,.2,.22,0,0,0,0,0],[99,.2,.22,0,0,0,0,0]]);const steps=[],did={},once=(k,s,at,f)=>{if(!did[k]&&s>=at){did[k]=1;f()}};
const info={V,Z};const NEED=V.includes('ruin')?/./:V.includes('rise')?/rises/:V.includes('gate')?/hurts|falls/:/grows/,AG=V.includes('rise')?[1]:V.includes('gate')?[3]:[2];const groups=(x,y,...k)=>{for(let t=0;t<40;t++){const a=RA()*6.28,d=t*.12,gx=x+Math.cos(a)*d,gy=y+Math.sin(a)*d;if(L.free(gx,gy,.3)){const q=L.group(gx,gy,k);if(q)return q}}};let later=[];
const grow=(e,t)=>{g.damp??=g.time;e.lush=1;e.clean=g.damp-t}; // the age of a house, in the game's own seconds since it was last clean
const X=148,Y=111;window.SITE=[X,Y];

const at2=Object.fromEntries((window.VAR2||'').split('|').filter(Boolean).map(q=>q.split(':')));
const ease=(s,a,b)=>Math.max(0,Math.min(1,(s-a)/(b-a)));
// the first place: a few houses of the Nagar Age by the river, and a wall before them
const hamlet=()=>{clear(X,Y,9);for(const m of (M.flora||{marks:[]}).marks);
 const A=[put('house',X-3,Y+1,{look:0}),put('house',X+1,Y-3,{look:2}),put('house',X-1,Y-7,{look:0}),put('house',X-7,Y-1,{look:2}),put('house',X+5,Y-6,{look:1})].filter(Boolean);
 return A};
if(V.includes('moss')){const A=hamlet();stroll([[X-5,Y+4.5],[X,Y+3.5],[X+5,Y+3]],4,'villager',1,1,'food'); // one take: seconds 0 to 6 the houses grow old, then a rain comes and goes in the same view
 steps.push(s=>{const t=ease(s,.25,5.4),q=120+t*2000;for(const e of A)grow(e,q-(e.id%3)*40)});
 //          second, cloud, wind, rain, storm, wet, pools, running water
 weather=sky([[0,.2,.22,0,0,0,0,0],[5.6,.25,.25,0,0,0,0,0],[6.9,1,.6,0,0,0,0,0],[7.4,1,.6,.5,0,.15,0,0],[8.8,1,.6,.95,.2,1,.35,.9],[11.8,1,.5,.95,.2,1,1,1],[12.5,.8,.4,.15,0,1,1,.6],[13.1,.35,.3,0,0,.95,1,.2],[15.3,.2,.2,0,0,.1,.15,0],[16,.2,.2,0,0,0,0,0]]);}
if(V.includes('rice')){const x=188,y=148;clear(x,y,12);const F=[[-3,-3],[0,-3],[-3,0],[0,0],[-6,0],[-3,3],[3,-3],[0,-6]].map(([a,b])=>put('farm',x+a,y+b)).filter(Boolean);F.forEach((f,k)=>{const u=man(f.x,f.y+.5);if(u)g.cmdGather([u],f)});
 later.push(()=>{groups(181,152,'egret','egret');groups(196,143,'egret')});
 steps.push(s=>F.forEach((f,k)=>{const q=(s-.45-(k%4)*.09)/.44,n=Math.min(8,Math.floor(q));f.amount=f.def.food*(n<0?.05:[.97,.86,.73,.61,.51,.4,.28,.15,.05][n])}))}
if(V.includes('tree')){const c=[];for(const e of g.ents)if(e.kind==='node'&&e.type==='tree'){let n=0;for(const o of g.ents)if(o.kind==='node'&&o.type==='tree'&&o!==e&&(o.x+o.y)-(e.x+e.y)>-1&&Math.hypot(o.x-e.x,o.y-e.y)<5)n++;const q=R.sprites.nodeName(e);if((R.sprites.man.stages[q+'_s']||{}).frames&&n<2)c.push([n,e.tx,e.ty,q])}info.trees=c.sort((a,b)=>a[0]-b[0]).slice(0,40);
 const [tx,ty]=(at2.tree||'0,0').split(',').map(Number),e=g.ents.find(e=>e.kind==='node'&&e.tx===tx&&e.ty===ty);if(e){for(const [a,b] of [[-.9,.6],[.7,.9]]){const u=man(e.x+a,e.y+b);g.cmdGather([u],e)}steps.push(s=>{const p=s<1.4?.95-.14*Math.max(0,s)/1.4:s<3.2?.69:s<3.8?.5:s<4.4?.3:.12;e.amount=e.def.amount*p})}}
if(V.includes('rise')){const cx=X+2,cy=Y-2;clear(cx,cy,14);window.SITE=[cx,cy];g.players[0].age=1;
 const H=put('town',cx-3,cy-3,{built:false,style:1}),N=[['house',-8,-2,0],['house',-7,3,1],['house',4,-7,2],['market',5,-2,0],['storehouse',-2,-8,0]].map(([t,a,b,l])=>put(t,cx+a,cy+b,{look:l,style:1})).filter(Boolean);info.hall=H&&[H.tx,H.ty,H.size];
 const w=[];for(let k=0;k<6;k++){const u=man(cx-3+k*1.2,cy+4.4);if(u)w.push(u)}g.cmdBuild(w,H);
 stroll([[cx-6,cy+5],[cx,cy+4.6],[cx,cy+1.6]],5,'villager',1,.8,'food');stroll([[cx+5,cy+5],[cx+.5,cy+5],[cx+1,cy+1.8]],4,'villager',1,.8);
 const AT=[0,0,4,6,8];steps.push(s=>{H.progress=s<0?.01:Math.min(1,.02+s/3.4);H.hp=H.maxHp*Math.max(.05,H.progress);if(s>=3.4&&!H.built){H.built=true;H.progress=1;H.hp=H.maxHp;for(const u of w){u.order=null;u.path=null}}
  let a=1;for(const k of [2,3,4])if(s>=AT[k])a=k;[H,...N].forEach((e,i)=>{const d=i*.1;let b=1;for(const k of [2,3,4])if(s>=AT[k]+d)b=k;if(e.style!==b){e.style=b;R.puff(e)}});if(g.players[0].age!==a)g.players[0].age=a})}
if(V.includes('grass')){const T=TG.tallGrass(M),c=new Map();for(let i=0;i<T.n;i++){const k=(T.x[i]/7|0)*1000+(T.y[i]/7|0);c.set(k,(c.get(k)||0)+1)}const near=(x,y)=>g.ents.filter(e=>e.kind==='node'&&Math.hypot(e.x-x,e.y-y)<9).length;info.grass=[...c].sort((a,b)=>b[1]-a[1]).slice(0,30).map(([k,n])=>{const x=(k/1000|0)*7+3,y=k%1000*7+3;return[x,y,n,near(x,y)]});
 const [gx,gy]=(at2.grass||'0,0').split(',').map(Number);if(gx){clear(gx,gy,8);const all=[];for(let k=0;k<5;k++)all.push(['warelephant',gx-11-k*2.6,gy+11+k*2.6]);for(let k=0;k<10;k++)all.push(['horseman',gx-13-k*1.2+(k%2)*1.1,gy+9+k*1.2+(k%2)*1.1]);const U=all.map(([t,x,y])=>man(x,y,t)).filter(Boolean);steps.push(s=>once('go',s,-.3,()=>U.forEach(u=>g.cmdMove([u],u.x+26,u.y-26,false))))}}
if(V.includes('beasts')){later.push(()=>{const p=(at2.beasts||'').split(';').map(q=>q.split(',').map(Number)),n=[['peacock','peahen','peahen','peacock','peacock','peahen'],['langur','langur','langur','langur','langur'],['cow','cow','cow'],['egret','egret','egret'],['hen','hen','cock','hen','hen','dog']];const [a,b,c,d,e]=p;info.w=[];if(a){clear(a[0],a[1],3);groups(a[0],a[1],...n[0])}if(b)groups(b[0],b[1],...n[1]);if(c)groups(c[0],c[1],...n[2]);if(d)groups(d[0],d[1],...n[3]);if(e)groups(e[0],e[1],...n[4])});
 weather=sky([[0,.85,.45,0,0,0,0,0],[99,.85,.45,0,0,0,0,0]]);
 window.PEA=()=>L.groups.flatMap(q=>q.all).filter(c=>c.kind==='peacock');steps.push(s=>{for(const c of PEA())if(s>1&&c.an!=='fan'&&!c.told){c.told=1;c.an='fan';c.dir=[6,7][(window.PN=(window.PN||0)+1)%2];c.t=0;c.f=0;c.goal=null;c.left=18}})}
if(V.includes('form')){const [fx,fy]=(at2.form||'0,0').split(',').map(Number);clear(fx,fy,17);const U=[];const add=(t,n,x,y)=>{for(let k=0;k<n;k++)U.push(man(x+k%8*.9,y+(k/8|0)*.9,t))};add('guardsman',32,fx-6,fy-2);add('archer',20,fx-6,fy+2);add('horseman',12,fx+3,fy-1);add('warelephant',4,fx+3,fy+4);window.U=U.filter(Boolean);
 const [k1,k2,k3]=[0,99,7];steps.push(s=>{once('a',s,k1,()=>ORD.form(g,window.U,'line'));once('b',s,k2,()=>ORD.form(g,window.U,'wedge'));once('c',s,k3,()=>ORD.form(g,window.U,'ring'))})}
if(V.includes('gate')){const [fx,fy]=(at2.gate||'0,0').split(',').map(Number);clear(fx,fy,17);g.players[1].age=3;const wall=[];const gt=put('gate_x',fx-2,fy,{owner:1,style:3});for(let k=-12;k<=12;k++){if(k>=-2&&k<2)continue;const b=put('wall',fx+k,fy,{owner:1,style:3});if(b)wall.push(b)}for(const k of [-5,4])put('tower',fx+k,fy-3,{owner:1,style:3});info.gate=gt&&[gt.tx,gt.ty,gt.w,gt.h,gt.maxHp];window.GATE=gt;
 const E=[-1.2,1.4].map(k=>man(fx+k,fy+2.9,'warelephant')),F=[];for(let k=0;k<20;k++)F.push(man(fx-4+k%10*.9,fy+6.5+(k/10|0)*.9,'swordsman'));for(let k=0;k<10;k++)F.push(man(fx-4+k*.9,fy+9,'archer'));for(let k=0;k<6;k++)man(fx-3+k*1,fy-1.6,'guardsman',1);
 steps.push(s=>{once('go',s,-3,()=>{if(gt)g.cmdAttack(E,gt)});if(gt&&!gt.dead){gt.hp=gt.maxHp*Math.max(.02,1-Math.max(0,s-.8)/2.9);if(s>=3.6){g.kill(gt,0)}}once('in',s,4.1,()=>g.cmdMove(F.concat(E),fx,fy-8,true,true))})}
if(V.includes('ruin')){hamlet().filter(e=>e.def.line).length;const e=g.ents.find(e=>e.kind==='building'&&e.tx===X-3&&e.ty===Y+1);for(const b of g.ents)if(b.kind==='building'&&Math.hypot(b.x-X,b.y-Y)<12)grow(b,1500);stroll([[X+1,Y+3.5],[X+6,Y+1]],2,'villager',1,1,'food');window.HOUSE=e;let n=null,w=[];
 steps.push(s=>{if(!e.dead){if(s>=.2)e.hp=e.maxHp*Math.max(.03,1-(s-.2)/2);if(s>=2.4)g.kill(e)}
  const r=g.ruins[g.ruins.length-1];if(r&&!n){if(s>3.7)r.t=Math.max(r.t,10+(s-3.7)*16);} 
  once('b',s,5.6,()=>{n=g.addBuilding('house',0,X-3,Y+1,false);n.look=0;g.ruins.length=0;w=[[-1,3],[1,3],[2.6,1]].map(([a,b])=>man(X-3+a+.5,Y+1+b));g.cmdBuild(w,n)});
  if(n&&!n.built){n.progress=Math.min(1,(s-5.6)/2.1+.02);n.hp=n.maxHp*n.progress;if(n.progress>=1){n.built=true;n.hp=n.maxHp;g.damp??=g.time;n.clean=g.damp}}})}
if(V.includes('porus')){const [dx0,dy0]=(at2.porus||'0,0').split(',').map(Number),px=M.starts[0].x+dx0,py=M.starts[0].y+dy0;window.MID=[px,py];console.log(px,py);info.mid=[px,py];if(g.mission){g.mission.judge=()=>{};g.mission.rings=g.mission.signs=undefined}clear(px,py,16);g.players[1].age=2;
 const K=man(px,py+2.2,'porus'),E=[-5.2,-2.7,2.7,5.2].map(k=>man(px+k,py+1.6-Math.abs(k)*.1,'elephant')),I=[],J=[];for(let k=0;k<22;k++)I.push(man(px-6.5+k%11*1.25,py+4.4+(k/11|0),k<11?'spearman':'archer'));for(let k=0;k<44;k++)J.push(man(px-6+k%11*1.15,py-3.6-(k/11|0)*.95,'phalangite',1));for(let k=0;k<10;k++)J.push(man(px+(k<5?-11:8)+k%5,py-5,'companion',1));window.KING=K;
 steps.push(s=>{once('go',s,-2.5,()=>{const up=(l,d)=>l.filter(Boolean).forEach(u=>g.cmdMove([u],u.x,u.y+d,true));up(E.concat(K),-7);up(I,-6);up(J,7)});for(const u of E.concat(K))if(u&&!u.dead)u.hp=Math.max(u.hp,u.maxHp*.8);for(const e of g.ents)if(e.kind==='building')e.hp=e.maxHp});
 weather=sky([[0,.55,.5,.25,0,.8,.5,.4],[99,.55,.5,.25,0,.8,.5,.4]])}
window.scene=(s)=>{window.now=s;document.querySelectorAll('.toast').forEach(e=>e.remove());if(later.length&&L.ready&&L.game===g){later.forEach(f=>f());later=[]}weather(s);walk();for(const f of steps)f(s)};
{const m=R.sprites.man,want=new Set(),ages=(window.AGES||[1,2,3,4]);for(const grp of ['grows','wilds','falls','hurts','rises','hearths'])for(const k in m[grp]||{}){const a=+(k.match(/_a(\d)/)||[0,1])[1];if(/^(house|town|sabha|market|storehouse|wall|gate|tower|mend)/.test(k)&&NEED.test(grp)&&(AG.includes(a)||/^mend/.test(k)))want.add(m[grp][k].file)}
 if(V.includes('rice'))want.add(m.stages.farm_s.file);for(let n=0;n<200;n++){let left=0;for(const f of want)if(!R.sprites.sheet(f))left++;info.left=left;if(!left)break;await new Promise(k=>setTimeout(k,150))}info.sheets=want.size;
 if(V.includes('moss'))for(const k in m.hearths){const f=m.hearths[k].file;if(/_a2/.test(k)&&!R.hearth.sheets.has(f)){const i=new Image();i.src='assets/sprites/'+f;R.hearth.sheets.set(f,i)}}}
for(const e of g.ents)if(e.kind==='building')e.seen=true;
window.CHECK='';return JSON.stringify(info)})()
