// The rain film of docs/next-work-20-films.md (for rain.cjs with SCENE=quiet_scene.js AGE=4), after monsoon_scene.js: a fair evening, the rain and the clear sky after it, in a town by the river. No music, no fight, no word. The land, the people, the beasts, the rain,
// the puddles, the lantern light in the houses (js/hearth.js) and the blue of the night with its lights (js/render.js, as in the night battles) are the game's own; only the times are chosen.
(()=>{const g=app.game,R=app.renderer,M=g.map,Z=M.size,W=app.weather,L=app.life;g.revealAll();g.players[0].visible.fill(1);if(g.players[0].explored)g.players[0].explored.fill(1);g.fogVersion++;g.updateFog=()=>{};app.ai=null;app.nudge=app.graze=app.advise=()=>{};
const COURSE=[[0,.25,.2,0,0],[60,.3,.25,0,0],[130,.75,.4,0,0],[165,.95,.8,0,0],[195,1,.6,.08,0],[240,1,.45,.22,0],[300,1,.45,.5,0],[420,1,.6,.85,.2],[620,1,.55,.85,.3],[680,1,.4,.45,0],[720,.9,.3,.15,0],[765,.7,.25,0,0],[845,.28,.2,0,0],[1300,.22,.2,0,0],[1e7,.22,.2,0,0]];
//          seconds, weather from, its pace, people at work before, camera from, camera to [zoom, x, y]
const SHOTS={ // seconds, weather from, its pace, people at work before, camera from, camera to [zoom, x, y], seconds of rest, dusk from, dusk to (only in the rain), lamps: 0 none, 1 all, 2 they are lit one after another, 3 they go out
 map:[1,62,1,45,[.5,94,127],[.5,94,127],0,0,0,0],
 evening:[13,60,1,45,[.86,99,129],[1.0,96.5,127.5],0,0,0,0],
 grass:[11,64,1,45,[1.9,82,143],[1.9,84,141],0,0,0,0],
 well:[11,70,1,60,[2.0,104,126],[2.0,103,125],0,0,0,0],
 boat:[13,84,3,60,[1.75,105.8,125.5],[1.75,105.2,128.5],0,0,0,0],
 drops:[11,200,1,60,[1.8,101.5,130],[1.95,101,129.3],0,.04,.14,0],
 puddle:[12,285,4,90,[2.1,84.5,133],[2.1,84.5,133],0,.16,.24,0],
 street:[12,330,3,90,[1.45,91,130],[1.68,91,129],0,.26,.44,2],
 buffalo:[11,440,1,120,[1.85,105.5,130],[1.85,104.8,131],0,.40,.40,1],
 roofs:[11,520,1,150,[1.9,90,127],[2.0,90.6,126.4],0,.46,.46,1],
 storm:[13,560,1,170,[1.0,93.5,126],[1.14,94.5,125],0,.50,.50,1],
 shelter:[11,640,1,185,[2.0,90,130],[2.1,90.3,129.7],0,.46,.36,1],
 lamps:[9,540,1,170,[2.75,89.4,128.4],[2.45,89.8,128.2],0,.52,.52,1], // the silence in the trailer (films20/trailer.py)
 easing:[11,712,2,200,[1.9,84.5,137],[2.05,84.5,136.5],0,.30,.12,1],
 clear:[14,775,7,205,[1.3,97,127],[1.0,96,127.5],0,.12,0,3],
 name:[13,905,2,230,[1.0,96,130],[.84,95.5,129.5],0,0,0,0]};
// The film to be let run (docs/next-work-23-rain.md): eight long shots that stand still, 78 seconds each, one every 75 seconds. How hard it rains, and when it lightens, comes from the sound (tools/sound/rain_film.py writes window.SKYTAB).
//          camera [zoom, x, y], blue of the night from, to
const LONGS={dusk:[[1.2,96,128],.05,.16],river:[[1.75,106,127],.16,.26],spring:[[2.6,105,119.4],.26,.36],lane:[[2.3,96.5,116.5],.36,.46],door:[[2.75,89.4,128.4],.47,.50],porch:[[2.7,93.2,137.4],.50,.50],pen:[[2.6,79,127],.50,.44],late:[[2.1,107.6,136],.42,.08]},LONG=Object.keys(LONGS);
LONG.forEach((k,n)=>{const [c,a,b]=LONGS[k];SHOTS[k]=[78,440+n*10,.2,150,c,c,0,a,b,n?1:2]});
const TAB=window.SKYTAB,longAt=(s)=>LONG.indexOf(window.SHOT)*75-1.5+s,rainAt=(t)=>{t=((t%600)+600)%600;const i=Math.floor(t);return TAB.rain[i]+(TAB.rain[(i+1)%600]-TAB.rain[i])*(t-i)};
let secs,w0,pace,prep,c0,c1,rest,n0=0,n1=0,lm=0,dark=0;const C=new W.sky.constructor(7,'open');C.keys=COURSE;
window.setShot=(n)=>{window.SHOT=n;[secs,w0,pace,prep,c0,c1,rest,n0,n1,lm]=SHOTS[n];if(window.FERRY)FERRY.gone=0;window.SECS=secs;window.PREP=prep;C.back();t0=null};let t0=null;setShot(window.SHOT);
const SIZE={house:2,storehouse:2,tower:2,farm:3},B={},made=[];
const MARKS=(M.flora||{marks:[]}).marks,r0=m=>/baoli|step|kund|well|peepal|banyan|cart|ghat|pond/.test(m.name)?2.2:.6;
const put=(k,type,x,y,r=4)=>{const n=SIZE[type]||3;let best=null,bd=1e9;for(let j=y-r;j<=y+r;j++)for(let i=x-r;i<=x+r;i++){let ok=true;for(let b=-1;b<=n&&ok;b++)for(let a=-1;a<=n&&ok;a++){const q=(j+b)*Z+i+a;ok=M.terrain[q]<2&&!M.occ[q]&&!M.block[q]}if(ok&&MARKS.some(m=>m.x>i-r0(m)&&m.x<i+n+r0(m)&&m.y>j-r0(m)&&m.y<j+n+r0(m)))ok=false;const d=Math.hypot(i-x,j-y);if(ok&&d<bd){bd=d;best=[i,j]}}if(!best){made.push('NO '+k);return}const e=g.addBuilding(type,0,best[0],best[1],true);B[k]=e;made.push(k+'@'+best);return e};
// the neighbour's first town stands here: it becomes the player's own, and nobody is left to fight
Object.defineProperty(g,'over',{get:()=>false,set(){}});const v=[];for(const e of g.ents)if(e.owner===1){e.owner=0;e.order=null;if(e.type==='villager')v.push(e);else if(e.kind==='unit'){e.x=e.px=M.starts[0].x+4+Math.random()*4;e.y=e.py=M.starts[0].y+4+Math.random()*3}}
put('store','storehouse',92,121);put('market','market',92,131);
for(const [k,x,y] of [['h1',88,129],['h2',93,136],['h3',95,111],['h4',91,115],['h5',98,117],['h6',98,137],['h7',101,133],['h8',79,116]])put(k,'house',x,y);
put('f1','farm',88,139);put('f2','farm',103,127);put('f3','farm',74,132);put('f4','farm',95,141);put('f5','farm',102,120);
put('palace','wonder',101,112,9);put('pen','elephantpen',84,122,6);put('stable','stable',78,124,6);put('vidya','vidya',104,136,6);
// one fishing boat on the deep water above the shallows: it glides down with the stream, slowly
const {T_WATER}=window.MAPKIND||{T_WATER:3},ferry=g.addUnit('fisher',0,110.6,121.5),herd=[];if(ferry){ferry.speedK=.35;ferry.hold=1;window.FERRY=ferry}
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
for(let k=0;k<9;k++)app.sprites.stage('farm_s',k,0);
{const f=R.using.field.bind(R.using),P=[.76,.5,.62,.5,.86];R.using.field=(c,e)=>f(c,Object.create(e,{amount:{value:e.def.food*P[(e.look||0)%5]}}))} // the rice stands green and ripe the whole evening: nobody has reaped it yet
{const A=app.audio,pl=A.play.bind(A);A.play=(n,...r)=>['alarm','trained','built','error','click'].includes(n)?undefined:pl(n,...r)}
W.sky.glow=()=>{if(LONGS[window.SHOT])return null;return window.SHOT==='storm'&&window.now>=2.6&&window.now<5.6?[g.time-(window.now-2.6),.5]:null};
const SAYS={};let said=false;app.audio.vol.cries=0; // nobody speaks
window.scene=(s)=>{window.now=s;if(window.SHOT==='tuskers'&&!herd.gone&&s>=(window.STILL?0:-.04)){herd.gone=1;herd.forEach((u,k)=>{u.x=u.px=82.6+(k%2)*.3;u.y=u.py=140.5+u.home*1.15;u.order=null;u.path=null;g.cmdMove([u],84.4,126+u.home*1.15,false)})}if(!said&&!window.STILL&&s>=SAYS[window.SHOT]){said=true;app.cries.answer(g,[v[9]],'work')}walk();if(ferry&&window.SHOT==='boat'&&!ferry.gone&&s>=-.04){ferry.gone=1;ferry.x=ferry.px=110.4;ferry.y=ferry.py=120.8;ferry.path=null;ferry.order=null;g.cmdMove([ferry],107.2,132.6,false)}if(ferry&&window.SHOT==='river'&&!ferry.gone){ferry.gone=1;ferry.path=ferry.order=null;const k=()=>Math.max(0,Math.min(1,window.now/78)),pin=(n,f)=>Object.defineProperty(ferry,n,{get:f,set(){},configurable:true});for(const n of ['x','px'])pin(n,()=>112.6-2.6*k());for(const n of ['y','py'])pin(n,()=>116.5+9.8*k());pin('dir',()=>2)} /* it drifts with the stream; the game would swing it away from the bank */if(ferry&&window.SHOT==='buffalo'&&!ferry.gone&&s>=-.04){ferry.gone=1;ferry.x=ferry.px=107.4;ferry.y=ferry.py=128;g.cmdMove([ferry],106.2,135,false)}if(beasts&&L.ready&&L.game===g){beasts();beasts=null}
 const w=w0+(s<0?s:s*pace),q=C.at(w),a=C.water(w);if(LONGS[window.SHOT]){const v=rainAt(longAt(s)),l=rainAt(longAt(s)-9);q[0]=1;q[1]=.35+.5*Math.max(0,TAB.gust?TAB.gust[((Math.floor(longAt(s))%600)+600)%600]:0);q[2]=.30+.70*v;q[3]=0;a.wet=1;a.pool=.75+.2*l;a.run=.15+.8*l}W.forced=q.slice();W.soaked={wet:a.wet,pool:a.pool,run:a.run};if(t0===null||s===0){t0=1;W.wet=a.wet;W.pool=a.pool;W.run=a.run}
 const u=Math.max(0,Math.min(1,(s-(rest||0))/(secs-(rest||0)))),e=rest?u*u*u*(u*(u*6-15)+10):u*u*(3-2*u)*.35+u*.65;R.zoomTo=null;R.cam.zoom=c0[0]===c1[0]?c0[0]:Math.exp(Math.log(c0[0])*(1-e)+Math.log(c1[0])*e); /* the very same number: a last digit that wavers is a zoom to the game, and the picture trembles by half a pixel */R.centerOn(c0[1]+(c1[1]-c0[1])*e,c0[2]+(c1[2]-c0[2])*e);
 dark=n0+(n1-n0)*Math.max(0,Math.min(1,s/secs));
 window.lampsAt(Math.max(0,s));for(const e of g.ents){if(e.type==='farm'&&e.def)e.amount=Math.max(e.amount,e.def.food*.6);else if(e.type==='tree')e.amount=Math.max(e.amount,60)}for(const e of g.ents)if(e.owner===0&&e.kind==='building'&&!e.built){e.built=true;e.progress=1;e.hp=e.maxHp}
 window.CHECK={wet:+a.wet.toFixed(2),pool:+a.pool.toFixed(2),run:+a.run.toFixed(2),sky:q.map(n=>+n.toFixed(2)),people:v.filter(u=>!u.dead).length,folk:app.folk.all.length,ferry:ferry&&[+ferry.x.toFixed(1),+ferry.y.toFixed(1),ferry.dead],carry:v.filter(u=>u.carry&&u.carry.n).length}};
// the puddles are kept one pixel to a map pixel; so near they would show their squares: here they are blended (only the long shots)
if(LONGS[window.SHOT]){const P=W.pools,d=P.draw;P.draw=function(c,...r){const S=c.imageSmoothingEnabled,Q=c.imageSmoothingQuality;c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';try{return d.call(this,c,...r)}finally{c.imageSmoothingEnabled=S;c.imageSmoothingQuality=Q}}}
// the night: the game's own, given to the picture only while it is drawn; the lanterns in the houses shine over the dark, and light the ground before the doors
{const d=R.draw.bind(R),night={night:()=>dark,lights:()=>g.ents.filter(e=>e.kind==='building'&&e.built&&homesLit(e)&&H.lit.get(e)?.v>.5).map(e=>({x:e.x+e.size*.42,y:e.y+e.size*.42,r:e.size*.42}))};const H=R.hearth,hd=H.draw.bind(H);let seen=[];H.draw=(c,e,l,w)=>{seen.push([e,l,w]);hd(c,e,l,w)};window.lampsAt=(s)=>{const now=performance.now()/1000;let k=0;for(const e of g.ents){if(e.kind!=='building')continue;k++;const v=!lm?0:lm===2?Math.max(0,Math.min(1,(s-1.5-(k*2.7%7.2))/1.4)):lm===3?Math.max(0,Math.min(1,1.35-s/(5+k*1.7%4))):1;H.lit.set(e,{v,t:now})}};window.lamps=()=>{const c=R.ctx,far=Math.max(0,Math.min(1,(dark-.05)/.15)),glow=LONGS[window.SHOT]?far*far*(3-2*far):1;if(glow<=0)return;c.save();c.setTransform(R.k,0,0,R.k,R.ox,R.oy);for(const [e,l,w] of seen){const q=H.lit.get(e);if(!q||(dark<.1&&!LONGS[window.SHOT]))continue;const v=q.v;q.v=v*.5*glow;hd(c,e,l,w);q.v=v}c.restore()};
 for(const k in app.sprites.man.hearths){const f=app.sprites.man.hearths[k].file;if(!H.sheets.has(f)){const i=new Image();i.src='assets/sprites/'+f;H.sheets.set(f,i)}}
 const homesLit=(e)=>!e.def.line&&e.type!=='farm'&&e.type!=='tower';
 R.draw=(...a)=>{seen=[];if(dark<=0)return d(...a);const m=g.mission;g.mission=night;try{d(...a)}finally{g.mission=m}window.lamps&&window.lamps()}}
window.RIV=(()=>{let o='';for(let y=120;y<142;y++){o+=y+':';for(let x=90;x<122;x++)o+=M.terrain[y*Z+x];o+='\n'}return o})();window.MARKS=MARKS.filter(m=>m.x>70&&m.x<118&&m.y>108&&m.y<150).map(m=>m.name+'@'+m.x.toFixed(0)+','+m.y.toFixed(0)).join(' ');
return JSON.stringify([made.join(' '),v.length,window.MARKS,window.RIV,!!ferry,ferry&&ferry.def.speed])})()
