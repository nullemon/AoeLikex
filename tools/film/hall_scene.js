(()=>{const g=app.game,R=app.renderer;g.revealAll();g.players[0].visible.fill(1);if(g.players[0].explored)g.players[0].explored.fill(1);g.fogVersion++;g.updateFog=()=>{};app.ai=null;app.nudge=app.graze=()=>{};
const H=g.ents.find(e=>e.type==='town'&&e.owner===0),X=H.tx,Y=H.ty,own=[],foe=[],vs=g.ents.filter(e=>e.type==='villager'&&e.owner===0);
for(let k=0;k<4;k++){const v=g.addUnit('villager',0,X+1+k*1.2,Y+11+(k%2));if(v)vs.push(v)}
vs.forEach((v,n)=>{v.x=v.px=X+.5+n*.8;v.y=v.py=Y+9.5+(n%3)*.9;v.carry={res:['wood','food','stone'][n%3],n:10};v.order=null;v.path=null});
for(let k=0;k<6;k++){const u=g.addUnit(k%2?'spearman':'archer',0,X+8.5+(k%2),Y+2+k*.8);if(u)own.push(u)}
const did={};window.scene=(s)=>{window.now=s;const z=1+.25*Math.min(1,s/6);R.cam.zoom=z;R.zoomTo=null;R.centerOn(X+3,Y+3.6);
 const once=(k,at,f)=>{if(!did[k]&&s>=at){did[k]=1;f()}};
 once('bring',.2,()=>{for(const v of vs){v.order={t:'return'};v.path=null}});
 once('march',.6,()=>g.cmdMove(own,X+3,Y+9,true));
 once('foe',4,()=>{for(let k=0;k<14;k++){const u=g.addUnit(['swordsman','swordsman','archer'][k%3],1,X-4+(k%5)*1.1,Y+10+Math.floor(k/5)*1.1);if(u)foe.push(u)}g.cmdAttack(foe,H)});
 if(!H.dead){if(s<7)H.hp=H.maxHp;else H.hp=H.maxHp*Math.max(.04,1-(s-7)/4.5);if(s>11.6)g.kill(H)}
};return JSON.stringify([X,Y,vs.length,own.length])})()
