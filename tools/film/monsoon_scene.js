// "Monsoon": the quiet film (for rain.cjs with SCENE=monsoon_scene.js AGE=4): one evening, one night and one morning in a town by the river. The land, the people, the beasts, the rain,
// the puddles, the lantern light in the houses (js/hearth.js) and the blue of the night with its lights (js/render.js, as in the night battles) are the game's own; only the times are chosen.
(()=>{const g=app.game,R=app.renderer,M=g.map,Z=M.size,W=app.weather,L=app.life;g.revealAll();g.players[0].visible.fill(1);if(g.players[0].explored)g.players[0].explored.fill(1);g.fogVersion++;g.updateFog=()=>{};app.ai=null;app.nudge=app.graze=app.advise=()=>{};
const COURSE=[[0,.25,.2,0,0],[60,.3,.25,0,0],[130,.75,.4,0,0],[165,.95,.8,0,0],[195,1,.6,.08,0],[240,1,.45,.22,0],[300,1,.45,.5,0],[420,1,.6,.85,.2],[620,1,.55,.85,.3],[680,1,.4,.45,0],[720,.9,.3,.15,0],[765,.7,.25,0,0],[845,.28,.2,0,0],[1300,.22,.2,0,0],[1e7,.22,.2,0,0]];
//          seconds, weather from, its pace, people at work before, camera from, camera to [zoom, x, y]
const SHOTS={ // seconds, weather from, its pace, people at work before, camera from, camera to [zoom, x, y], seconds of rest, night from, night to
 map:[1,62,1,45,[.36,94,127],[.36,94,127],0,0,0],
 river:[8.5,62,6,45,[1.0,101,131],[1.12,97.5,128.5],0,.05,.25],       // the last light; clouds come up over the town
 drops:[7,206,1,60,[1.75,99.5,127.5],[1.9,99,126.8],0,.3,.38],       // the first drops on the river, the bank and the palace steps
 street:[9.5,285,3,90,[1.5,90.5,130.5],[1.72,90.5,129.5],0,.45,.7],  // it rains; one house after another lights its lamps
 puddle:[8,470,1,140,[2.0,84.5,130.5],[2.12,85.5,130],0,.72,.74],     // people with baskets go home through the puddles
 tuskers:[9,520,1,150,[2.0,82.9,140.8],[1.95,83.6,133.6],0,.7,.72],   // the elephants come home
 palace:[8,540,1,165,[1.75,100.5,116.5],[1.95,101,115.8],0,.78,.78],    // the palace by the river, its lamps in the rain
 storm:[9,560,1,170,[1.0,93.5,126],[1.16,94.5,125],0,.86,.86],        // the whole town in the night, far lightning
 shelter:[7.5,640,1,185,[1.95,89,130],[2.05,89.3,129.6],0,.78,.72],   // the lit market, water from the eaves
 dawn:[12,775,8,205,[1.35,88,128.5],[.86,94,127],0,.5,0]};            // the rain is over, the lamps go out, the puddles shine
let secs,w0,pace,prep,c0,c1,rest,n0=0,n1=0,dark=0;const C=new W.sky.constructor(7,'open');C.keys=COURSE;
window.setShot=(n)=>{window.SHOT=n;[secs,w0,pace,prep,c0,c1,rest,n0,n1]=SHOTS[n];window.SECS=secs;window.PREP=prep;C.back();t0=null};let t0=null;setShot(window.SHOT);
const SIZE={house:2,storehouse:2,tower:2,farm:3},B={},made=[];
const MARKS=(M.flora||{marks:[]}).marks,r0=m=>/baoli|step|kund|well|peepal|banyan|cart|ghat|pond/.test(m.name)?2.2:.6;
const put=(k,type,x,y,r=4)=>{const n=SIZE[type]||3;let best=null,bd=1e9;for(let j=y-r;j<=y+r;j++)for(let i=x-r;i<=x+r;i++){let ok=true;for(let b=-1;b<=n&&ok;b++)for(let a=-1;a<=n&&ok;a++){const q=(j+b)*Z+i+a;ok=M.terrain[q]<2&&!M.occ[q]&&!M.block[q]}if(ok&&MARKS.some(m=>m.x>i-r0(m)&&m.x<i+n+r0(m)&&m.y>j-r0(m)&&m.y<j+n+r0(m)))ok=false;const d=Math.hypot(i-x,j-y);if(ok&&d<bd){bd=d;best=[i,j]}}if(!best){made.push('NO '+k);return}const e=g.addBuilding(type,0,best[0],best[1],true);B[k]=e;made.push(k+'@'+best);return e};
// the neighbour's first town stands here: it becomes the player's own, and nobody is left to fight
Object.defineProperty(g,'over',{get:()=>false,set(){}});const v=[];for(const e of g.ents)if(e.owner===1){e.owner=0;e.order=null;if(e.type==='villager')v.push(e);else if(e.kind==='unit'){e.x=e.px=M.starts[0].x+4+Math.random()*4;e.y=e.py=M.starts[0].y+4+Math.random()*3}}
put('store','storehouse',92,121);put('market','market',92,131);
for(const [k,x,y] of [['h1',88,129],['h2',93,136],['h3',95,111],['h4',91,115],['h5',98,117],['h6',98,137],['h7',101,133],['h8',79,116]])put(k,'house',x,y);
put('f1','farm',88,139);put('f2','farm',103,127);put('f3','farm',74,132);put('f4','farm',95,141);put('f5','farm',102,120);
put('palace','wonder',101,112,9);put('pen','elephantpen',84,122,6);put('stable','stable',78,124,6);put('vidya','vidya',104,136,6);
// elephants and riders come home through the town, one behind the other, slowly
const herd=[['elephant',0],['elephant',2.6],['elephant',5.2],['horseman',7.4],['horseman',8.8],['horseman',10.2]].map(([k,q])=>{const u=g.addUnit(k,0,78.5+q*.2,146+q);if(u){u.home=q;u.speedK=.5}return u}).filter(Boolean);
const man=(x,y)=>{const u=g.addUnit('villager',0,x+.5,y+.5);if(u)v.push(u);return u};
const trees=g.ents.filter(e=>e.kind==='node'&&e.type==='tree').map(e=>[Math.hypot(e.x-97,e.y-126),e]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]);
for(let k=0;k<8;k++){const u=man(92+k%3,125+(k>>2));if(u)g.cmdGather([u],trees[k*2])}
['f1','f2','f3','f4','f5'].forEach((f)=>{{const e=B[f],u=e&&man(Math.round(e.x)-1,Math.round(e.y)+2);if(u)g.cmdGather([u],e)}});
{const near=(t,x,y)=>g.ents.filter(e=>e.kind==='node'&&e.type===t).map(e=>[Math.hypot(e.x-x,e.y-y),e]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]),F=near('berry',87,118);v.slice(0,5).forEach((u,k)=>F[k]&&g.cmdGather([u],F[k]))}
{const rock=g.ents.filter(e=>e.kind==='node'&&e.res==='stone'&&Math.hypot(e.x-96,e.y-125)<5);for(let k=0;k<4&&rock.length;k++){const u=man(95+k%2,121+k);if(u)g.cmdGather([u],rock[k%rock.length])}for(let k=0;k<4;k++){const u=man(95+k%2,128);if(u)g.cmdGather([u],trees[k*2+1])}} // four at the rocks, four more in the wood
// seven who carry baskets from the southern fields to the hall and go back empty, along the cart track
const way=[[84,144],[82,140],[82,134.5],[83.3,128.5]],bear=[0,1,2,3,1,2,0].map((q,k)=>{const u=man(80+k%2,140-q*3);if(u){u.leg=k%2?1:-1;u.at=q}return u});
const walk=()=>{for(const u of bear){if(!u||(u.order&&u.order.t==='move'))continue;u.at+=u.leg;if(u.at<0||u.at>3){u.leg=-u.leg;u.at+=2*u.leg}u.carry=u.leg>0?{res:'food',n:10}:null;const [x,y]=way[u.at];g.cmdMove([u],x+(u.id%3)*.5,y+(u.id%2)*.6,false)}};
g.ents.filter(e=>e.kind==='building').forEach((e,k)=>{e.look=k*7+3}); // every house keeps its face from shot to shot
// the townsfolk of the battles (js/folk.js) live here too: they fetch water, sit before the houses, sell and buy, and go in when it rains
const homes=new Set(Object.values(B).filter(e=>e&&['house','market','storehouse'].includes(e.type)));
{const F=app.folk,as=new Proxy(g,{get:(t,k)=>k==='mission'?{folk:true}:k==='ents'?t.ents.map(e=>homes.has(e)?new Proxy(e,{get:(q,n)=>n==='fled'?true:q[n]}):e):typeof t[k]==='function'?t[k].bind(t):t[k]});
 const u=F.update.bind(F),sg=F.sights.bind(F);let first=true;F.update=(dt)=>{if(!L.ready||L.game!==g)return;if(first){first=false;F.begin(as);for(const [h,a,b,n] of [['h1',1.7,.3,3],['h2',.3,1.7,8]])if(B[h]){const f={e:B[h],x:B[h].x+a,y:B[h].y+b,n,pot:true};F.fires.push(f);F.goods.push({x:f.x,y:f.y,name:'campfire',e:f.e})}}u(dt,as)};F.sights=(q,...r)=>sg(as,...r)}
for(const e of g.ents)if(e.kind==='beast'&&g.ents.some(b=>b.kind==='building'&&e.x>b.tx-.6&&e.x<b.tx+b.size+.6&&e.y>b.ty-.6&&e.y<b.ty+b.size+.6)){e.x=e.px=77+Math.random()*3;e.y=e.py=138+Math.random()*2;if(e.home){e.home.x=e.x;e.home.y=e.y}e.order=null;e.path=null}
const near=(x,y,...k)=>{for(let t=0;t<30;t++){const a=Math.random()*6.28,d=t*.12,gx=x+Math.cos(a)*d,gy=y+Math.sin(a)*d;if(L.free(gx,gy,.3)){made.push(k[0]);return L.group(gx,gy,k)}}};
let beasts=()=>{near(86,133,'cow','cow');near(97,140,'cow');near(82,130,'hen','hen','cock','hen');near(90,127,'hen','hen','hen');near(100,130,'peacock','peahen','peahen');near(78,134,'goat','goat','goat','goat');near(105,130,'egret','egret');near(105,122,'egret');near(86,130,'dog');near(91,139,'goat','goat','goat')};
R.zoomMin=()=>.1;
{const A=app.audio,pl=A.play.bind(A);A.play=(n,...r)=>['alarm','trained','built','error','click'].includes(n)?undefined:pl(n,...r)}
W.sky.glow=()=>window.SHOT==='storm'&&window.now>=2.6&&window.now<5.6?[g.time-(window.now-2.6),.85]:null;
const SAYS={dawn:8};let said=false;app.audio.vol.cries=(app.audio.vol.cries||1)*.4;
window.scene=(s)=>{window.now=s;if(window.SHOT==='tuskers'&&!herd.gone&&s>=(window.STILL?0:-.04)){herd.gone=1;herd.forEach((u,k)=>{u.x=u.px=82.6+(k%2)*.3;u.y=u.py=140.5+u.home*1.15;u.order=null;u.path=null;g.cmdMove([u],84.4,126+u.home*1.15,false)})}if(!said&&!window.STILL&&s>=SAYS[window.SHOT]){said=true;app.cries.answer(g,[v[9]],'work')}walk();if(beasts&&L.ready&&L.game===g){beasts();beasts=null}
 const w=w0+(s<0?s:s*pace),q=C.at(w),a=C.water(w);W.forced=q.slice();W.soaked={wet:a.wet,pool:a.pool,run:a.run};if(t0===null||s===0){t0=1;W.wet=a.wet;W.pool=a.pool;W.run=a.run}
 const u=Math.max(0,Math.min(1,(s-(rest||0))/(secs-(rest||0)))),e=rest?u*u*u*(u*(u*6-15)+10):u*u*(3-2*u)*.35+u*.65;R.zoomTo=null;R.cam.zoom=Math.exp(Math.log(c0[0])*(1-e)+Math.log(c1[0])*e);R.centerOn(c0[1]+(c1[1]-c0[1])*e,c0[2]+(c1[2]-c0[2])*e);
 dark=n0+(n1-n0)*Math.max(0,Math.min(1,s/secs));
 window.lampsAt(Math.max(0,s));for(const e of g.ents){if(e.type==='farm'&&e.def)e.amount=Math.max(e.amount,e.def.food*.6);else if(e.type==='tree')e.amount=Math.max(e.amount,60)}for(const e of g.ents)if(e.owner===0&&e.kind==='building'&&!e.built){e.built=true;e.progress=1;e.hp=e.maxHp}
 window.CHECK={wet:+a.wet.toFixed(2),pool:+a.pool.toFixed(2),run:+a.run.toFixed(2),sky:q.map(n=>+n.toFixed(2)),people:v.filter(u=>!u.dead).length,folk:app.folk.all.length,carry:v.filter(u=>u.carry&&u.carry.n).length}};
// the night: the game's own, given to the picture only while it is drawn; the lanterns in the houses shine over the dark, and light the ground before the doors
{const d=R.draw.bind(R),night={night:()=>dark,lights:()=>g.ents.filter(e=>e.kind==='building'&&e.built&&homesLit(e)&&H.lit.get(e)?.v>.5).map(e=>({x:e.x+e.size*.42,y:e.y+e.size*.42,r:e.size*.42}))};const H=R.hearth,hd=H.draw.bind(H);let seen=[];H.draw=(c,e,l,w)=>{seen.push([e,l,w]);hd(c,e,l,w)};window.lampsAt=(s)=>{const now=performance.now()/1000;let k=0;for(const e of g.ents){if(e.kind!=='building')continue;k++;const n=window.SHOT,v=n==='river'||n==='drops'||n==='map'?0:n==='street'?Math.max(0,Math.min(1,(s-1-(k*2.7%5.2))/1.1)):n==='dawn'?Math.max(0,Math.min(1,1.35-s/(5+k*1.7%4))):1;H.lit.set(e,{v,t:now})}};window.lamps=()=>{const c=R.ctx;c.save();c.setTransform(R.k,0,0,R.k,R.ox,R.oy);for(const [e,l,w] of seen){const q=H.lit.get(e);if(!q||dark<.1)continue;const v=q.v;q.v=v*.5;hd(c,e,l,w);q.v=v}c.restore()};
 for(const k in app.sprites.man.hearths){const f=app.sprites.man.hearths[k].file;if(!H.sheets.has(f)){const i=new Image();i.src='assets/sprites/'+f;H.sheets.set(f,i)}}
 const homesLit=(e)=>!e.def.line&&e.type!=='farm'&&e.type!=='tower';
 R.draw=(...a)=>{seen=[];if(dark<=0)return d(...a);const m=g.mission;g.mission=night;try{d(...a)}finally{g.mission=m}window.lamps&&window.lamps()}}
return JSON.stringify([made.join(' '),v.length])})()
