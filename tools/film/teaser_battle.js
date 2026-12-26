// The battle of the teaser: battle_scene2.js (Marathas before the red wall of a town, a Mughal army over the meadow) with four changes for short shots:
// the rain comes later (from second 30), there are no cannon (oxen draw them, and no ox may stand near a fight in this film): the house before the wall is burnt by the riders and the camel guns turn on the southern tower of the wall from second 19, which burns by 26, no named man can fall, no cattle or other sacred animal stands near the field, and the conch does not sound
// (the teaser lays it once itself). The camera of every shot is given to teaser_rec.cjs.
//   node tools/film/teaser_rec.cjs <outdir> teaser_battle.js 4 38 march:0.8:4.64:.5,110,100:.62,111,100 ...
(()=>{const g=app.game,W=app.weather,R=app.renderer,M=g.map,Z=M.size;g.revealAll();g.players[0].visible.fill(1);if(g.players[0].explored)g.players[0].explored.fill(1);g.fogVersion++;g.updateFog=()=>{};app.ai=null;app.nudge=app.graze=()=>{};
const WX=121,CY=100,FX=108; // the wall stands on x = WX and runs along y, before the houses of Sialkot; the middle of the field
for(const e of g.ents.slice())if((e.kind==='beast'||(e.kind==='unit'&&e.owner<2))&&Math.abs(e.x-FX)<60&&Math.abs(e.y-CY)<60){e.x=e.owner===1?40:150;e.y=e.owner===1?80:150;if(e.home){e.home.x=e.x;e.home.y=e.y}} // no herd and no shepherd on the field
const B={},bld=(k,type,i,j)=>{const b=g.addBuilding(type,0,i,j,true);if(k)B[k]=b;return b};
const put=(k,type,x,y)=>{const d=app.game.constructor,n={house:2,storehouse:2,tower:2,elephantpen:4}[type]||3;let best=null,bd=1e9;for(let j=y-5;j<y+5;j++)for(let i=x-5;i<x+5;i++){let ok=true;for(let b=-1;b<=n&&ok;b++)for(let a=-1;a<=n&&ok;a++){const q=(j+b)*Z+i+a;ok=M.terrain[q]<2&&!M.occ[q]}const r=Math.hypot(i-x,j-y);if(ok&&r<bd){bd=r;best=[i,j]}}return best&&bld(k,type,best[0],best[1])};
for(let j=86;j<=114;j++){if((j>=93&&j<=94)||(j>=105&&j<=106)||(j>=98&&j<=101))continue;bld(0,'wall',WX,j)}
bld('gate','gate_y',WX,98);bld('t1','tower',WX,93);bld('t2','tower',WX,105);
for(const [k,t,i,j] of [['bar','barracks',128,102],['sta','stable',124,105],[0,'house',124,90],[0,'house',128,92],[0,'house',130,107],[0,'storehouse',129,97],
 ['A','house',108,87],[0,'house',113,85],['C','storehouse',107,109],[0,'house',113,111]])put(k,t,i,j);
const own=[],foe=[],G={};const add=(grp,t,o,x,y)=>{const u=g.addUnit(t,o,x,y);if(!u)return null;(o?foe:own).push(u);(G[grp]=G[grp]||[]).push(u);g.face(u,o?1:-1,0);u.stay={x,y};return u};
const row=(grp,t,o,n,x,y0,gap,cols=1,dx=.9)=>{for(let k=0;k<n;k++)add(grp,t,o,x+(k%cols)*dx*(o?-1:1),y0+Math.floor(k/cols)*gap)};
// ---- Marathas (magenta), 60: the foot in two rows, bows and guns behind, light horse on both wings, the Maharaj behind the middle
row('line','mavala',0,20,114,94,1.3,2,1.0);row('bows','archer',0,7,116.8,94.6,1.75);row('guns','matchlockman',0,4,116.8,95.5,3.5);
row('north','marathahorse',0,6,114,87.2,.95);row('south','marathahorse',0,6,114,108.2,.95);
add('h','shivajirides',0,118.4,100);add('north','netaji',0,115.4,90);add('south','prataprao',0,115.4,110.5);add('line','tanaji',0,113,99.8);add('line','moropant',0,115.9,103.4);
row('t1m','archer',0,3,123.5,93,.8);row('t2m','archer',0,3,123.5,105,.8);
row('res','marathahorse',0,4,122.7,99.2,.95);row('res','warelephant',0,2,124.6,100.4,2);
// ---- Mughals, 49: guards in two rows with matchlocks behind, camel guns before the wings, savars on the left, horse and horse archers on the right, elephants and cannon behind
row('front','guardsman',1,16,102,95.4,1.3,2,1.0);row('shot','matchlockman',1,6,99.6,96,1.7);
row('camN','camelgun',1,3,103.5,89.2,1.5);row('camS','camelgun',1,3,103.5,107.2,1.5);
row('sav','savar',1,6,99,107.4,.95,2,1.1);row('hor','mughalhorse',1,5,99.5,84.6,.95);row('hbow','mughalbow',1,5,98,87.4,.95);
row('ele','warelephant',1,2,97.4,98.2,3.4);add('gen','dilerkhan',1,98.2,104);
[...G.ele,...G.res,...G.gen,...G.h].forEach(u=>{u.firm=1});
R.cam.zoom=.5;R.centerOn(FX+2,CY);R.zoomTo=null;app.audio.vol.cries=.55;
// the sky: [second, cloud, wind, rain, storm, wet, pools, running water]
const K=[[0,.25,.2,0,0,0,0,0],[24,.35,.25,0,0,0,0,0],[28.5,.95,.7,0,0,0,0,0],[30,1,.6,.1,0,.05,0,.03],[31.5,1,.5,.42,0,.55,.1,.35],[33,1,.65,.85,.35,1,.35,.8],[35,1,.8,1,.8,1,.7,1],[60,1,.75,1,.8,1,1,1]];
W.sky.glow=()=>{const s=window.now;for(const [a,f] of [[35.6,.8]])if(s>=a&&s<a+3)return[app.game.time-(s-a),f];return null};
// the camera: [second, zoom, x, y]
const Q=[[0,.5,FX+2,CY],[3,.5,FX+2,CY],[9.5,1.15,FX-1,CY-1],[17,1.2,FX-1,CY-5],[25,1.2,FX-1,CY+3],[31,1.05,FX,CY],[38,.52,FX+2,CY],[99,.52,FX+2,CY]];
const alive=(l)=>(l||[]).filter(u=>!u.dead),each=(l,f)=>alive(l).forEach(f),on=(l,dx,dy=0)=>each(l,u=>g.cmdMove([u],u.x+dx,u.y+dy,true)),to=(l,x,y,am)=>each(l,(u,k,a)=>g.cmdMove([u],x+((k%2)-.5)*1.2,y+(k-(a.length-1)/2)*.95,am));
{const A=app.audio,pl=A.play.bind(A);A.play=(n,...r)=>n==='alarm'?undefined:pl(n,...r)}
const did={};window.scene=(s)=>{window.now=s;document.querySelectorAll('.toast').forEach(e=>e.remove());
 let z=0;while(Q[z+1][0]<=s)z++;const a0=Q[z],b0=Q[z+1],zu=(s-a0[0])/(b0[0]-a0[0]),ze=zu*zu*(3-2*zu);R.cam.zoom=Math.exp(Math.log(a0[1])*(1-ze)+Math.log(b0[1])*ze);R.zoomTo=null;R.centerOn(a0[2]+(b0[2]-a0[2])*ze,a0[3]+(b0[3]-a0[3])*ze);
 let i=0;while(i<K.length-2&&K[i+1][0]<=s)i++;const a=K[i],b=K[i+1],v=Math.min(1,(s-a[0])/(b[0]-a[0])),m=a.map((q,n)=>q+(b[n]-q)*v);W.forced=m.slice(1,5);W.soaked={wet:m[5],pool:m[6],run:m[7]};W.wet=m[5];W.pool=m[6];W.run=m[7];
 const once=(k,at,f)=>{if(!did[k]&&s>=at){did[k]=1;f()}};
 once('towers',.1,()=>{g.cmdEnter(alive(G.t1m),B.t1);g.cmdEnter(alive(G.t2m),B.t2)});
 once('march',.6,()=>{on(G.front,6.5);on(G.shot,5);on(G.camN,3.5);on(G.camS,3.5);}); // the cannon fire at the houses before the wall
 once('meet',3.5,()=>{on(G.line,-4.5);on(G.bows,-3.5);on(G.guns,-3.5)});
 once('raid',2,()=>{to(G.hor,104.5,86,false);to(G.hbow,105,90.5,true)});                         // the Mughal right goes for the houses before the wall
 once('burn',7,()=>{g.cmdAttack(alive(G.hor),B.A)});
 once('north',8.5,()=>{on(G.north,-5.5,-1)});                                                   // Netaji Palkar meets them
 once('sav1',9,()=>to(G.sav,104.5,109.5,false));once('sav2',13,()=>{g.cmdAttack(alive(G.sav).slice(0,3),B.C);to(alive(G.sav).slice(3),111,108,true)}); // the savars swing round the southern wing
 once('south2',16,()=>to(G.south,108,108.5,true)); // and Prataprao Gujar rides round them
 once('ele',22,()=>{each(G.ele,u=>{delete u.firm});on(G.ele,8);each(G.gen,u=>{delete u.firm});on(G.gen,6)});
 once('gate',19,()=>{each(G.res,u=>{delete u.firm});to(G.res,112,CY,true);each(G.h,u=>{delete u.firm});on(G.h,-5)});
 const A=B.A,C=B.C;if(A&&!A.dead){if(s<=6)A.hp=A.maxHp;else A.hp=Math.min(A.hp,A.maxHp*Math.max(.04,1-(s-6)/6))}                                            // the house in the north falls to the cannon
 if(C&&!C.dead){if(s<=12)C.hp=C.maxHp;else C.hp=Math.max(C.maxHp*.22,Math.min(C.hp,C.maxHp*Math.max(.3,1-(s-12)/12)))} // the storehouse in the south burns on and stands
 once('guns',19,()=>{g.cmdAttack(alive(G.camS),B.t2)});const T=B.t2;if(T&&!T.dead){if(s>21)T.hp=Math.max(T.maxHp*.3,Math.min(T.hp,T.maxHp*Math.max(.3,1-(s-21)/7)))}
 for(const u of g.ents)if(u.kind==='unit'&&u.def.hero&&!u.dead)u.hp=u.maxHp; // no legend falls
 {const L=app.life,no=/^(cow|buffalo|peacock|peahen|langur|buck|doe|dog|egret|crow)$/,q=window.CHECK=window.CHECK||{near:999,named:0,cannon:0};if(L&&L.groups){L.groups=L.groups.filter(q=>!q.all.some(c=>Math.hypot(c.x-FX,c.y-CY)<45)); // no animal of the land, sacred or not, anywhere near the fight
  for(const w of L.groups)for(const c of w.all)if(no.test(c.kind))q.near=Math.min(q.near,Math.round(Math.hypot(c.x-FX,c.y-CY)))}
  if(g.corpses.some(c=>/shivaji|netaji|prataprao|tanaji|moropant|dilerkhan/.test(c.type)))q.named++;if(g.ents.some(e=>/cannon|trebuchet|cart/.test(e.type||'')))q.cannon++} // what the recorder prints: how near the nearest came, a named man on the ground, anything drawn by oxen
};return JSON.stringify([own.length,foe.length,Object.keys(B).map(k=>[k,B[k]&&B[k].x,B[k]&&B[k].y]),Object.keys(G).map(k=>k+':'+G[k].length).join(' ')])})()
