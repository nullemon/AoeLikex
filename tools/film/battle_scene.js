(()=>{const g=app.game,W=app.weather,R=app.renderer,M=g.map,Z=M.size;g.revealAll();g.players[0].visible.fill(1);if(g.players[0].explored)g.players[0].explored.fill(1);g.fogVersion++;g.updateFog=()=>{};app.ai=null;app.nudge=app.graze=()=>{};
const s0=g.ents.find(e=>e.type==='town'&&e.owner===0),cx=s0.x+7,cy=s0.y+5;const put=(type,x,y)=>{const n={house:2,storehouse:2,tower:2}[type]||3;let best=null,bd=1e9;for(let j=Math.floor(y)-9;j<y+9;j++)for(let i=Math.floor(x)-9;i<x+9;i++){let ok=true;for(let b=-1;b<=n&&ok;b++)for(let a=-1;a<=n&&ok;a++){const k=(j+b)*Z+i+a;ok=M.terrain[k]<2&&!M.occ[k]}const d=Math.hypot(i-x,j-y);if(ok&&d<bd){bd=d;best=[i,j]}}return best&&g.addBuilding(type,0,best[0],best[1],true)};
const B=[['house',cx-2,cy-6],['house',cx+3,cy-5],['barracks',cx-4,cy+4],['house',cx+5,cy-1],['tower',cx+1,cy-2],['house',cx+4,cy+5],['storehouse',cx-1,cy+7],['house',cx-6,cy+1],['tower',cx-3,cy+8],['house',cx-11,cy-2],['house',cx-10,cy+6],['market',cx-14,cy+3],['house',cx-15,cy-4],['stable',cx-8,cy+12],['house',cx-1,cy-13],['house',cx+7,cy-10],['farm',cx+9,cy-14],['farm',cx+13,cy-12],['farm',cx-13,cy+11],['house',cx-4,cy+15]].map(a=>put(...a)).filter(Boolean);
const near=B.filter(b=>b.type==='house').sort((a,b)=>(b.x-b.y*0-a.x));const A=near[0],C=near[1];
const own=[],foe=[];const add=(l,t,o,x,y)=>{const u=g.addUnit(t,o,x,y);if(u)l.push(u)};
for(let k=0;k<46;k++)add(own,['spearman','spearman','swordsman','archer','archer','horseman'][k%6],0,cx-3+(k%7)*1.05,cy-1+Math.floor(k/7)*1.1);
for(let k=0;k<42;k++)add(foe,['spearman','swordsman','swordsman','horseman','archer','spearman'][k%6],1,cx+19+(k%6)*1.05,cy-4+Math.floor(k/6)*1.1);
for(let k=0;k<2;k++)add(foe,'elephant',1,cx+21+k*1.5,cy+5);
for(let k=0;k<6;k++)add([],'villager',0,cx-7+k*1.6,cy+5);
R.cam.zoom=.6;R.centerOn(cx+2,cy);R.zoomTo=null;app.audio.vol.cries=.55;document.querySelectorAll('.toast').forEach(e=>e.remove());
const K=[[0,.3,.2,0,0,0,0,0],[8,.35,.25,0,0,0,0,0],[13,.95,.8,0,0,0,0,0],[15,1,.6,.12,0,.05,0,.03],[18,1,.5,.42,0,.6,.1,.4],[22,1,.65,.85,.4,1,.35,.85],[26,1,.85,1,1,1,.7,1],[60,1,.75,1,1,1,1,1]];
W.sky.glow=()=>{const s=window.now;for(const [a,f] of [[25.5,.75],[35,.95]])if(s>=a&&s<a+3)return[app.game.time-(s-a),f];return null};
const did={};window.scene=(s)=>{window.now=s;const Q=[[0,.6],[4.5,.6],[9,1.3],[23,1.3],[30,.6],[99,.6]];let z=0;while(Q[z+1][0]<=s)z++;const zu=(s-Q[z][0])/(Q[z+1][0]-Q[z][0]),ze=zu*zu*(3-2*zu),zm=Math.exp(Math.log(Q[z][1])*(1-ze)+Math.log(Q[z+1][1])*ze),zk=(zm-.6)/.7;R.cam.zoom=zm;R.zoomTo=null;R.centerOn(cx+2+2*zk,cy+1.2*zk);let i=0;while(i<K.length-2&&K[i+1][0]<=s)i++;const a=K[i],b=K[i+1],v=Math.min(1,(s-a[0])/(b[0]-a[0])),m=a.map((q,n)=>q+(b[n]-q)*v);W.forced=m.slice(1,5);W.soaked={wet:m[5],pool:m[6],run:m[7]};W.wet=m[5];W.pool=m[6];W.run=m[7];
 const once=(k,at,f)=>{if(!did[k]&&s>=at){did[k]=1;f()}};
 once('go',.2,()=>{g.cmdMove(foe.filter(u=>!u.dead),cx+3,cy,true);const w=foe.filter(u=>u.type==='swordsman');g.cmdAttack(w.slice(0,6),A);g.cmdAttack(w.slice(6,11),C)});
 once('own',2.2,()=>g.cmdMove(own.filter(u=>!u.dead),cx+7,cy,true));
 if(A&&!A.dead&&s<=5)A.hp=A.maxHp;if(C&&!C.dead&&s<=12)C.hp=C.maxHp;if(A&&!A.dead&&s>5){A.hp=A.maxHp*Math.max(.03,1-(s-5)/14.5);if(s>20)g.kill(A)}
 if(C&&!C.dead&&s>12){C.hp=C.maxHp*Math.max(.03,1-(s-12)/21);if(s>33.5)g.kill(C)}
 once('more',21,()=>{for(let k=0;k<12;k++)add(own,k%4?'horseman':'elephant',0,cx-8-(k%3)*1.3,cy+Math.floor(k/3)*1.4);g.cmdMove(own.filter(u=>!u.dead),cx+7,cy+1,true)});once('wave',22.5,()=>{const w=[];for(let k=0;k<26;k++)add(w,['swordsman','horseman','spearman','swordsman','archer'][k%5],1,cx+20+(k%5)*1.05,cy-1+Math.floor(k/5)*1.1);add(w,'elephant',1,cx+21,cy+6);g.cmdMove(w,cx+4,cy+2,true)});
};return JSON.stringify([B.length,cx,cy,own.length,foe.length,A&&[A.x,A.y],C&&[C.x,C.y]])})()
