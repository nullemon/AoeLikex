// A match by mouse from the first screen (serve the game on port 8123): node tools/tests/single_mouse.cjs <folder for the pictures>
const {chromium}=require('playwright');(async()=>{const out=process.argv[2];const b=await chromium.launch();let bad=0;const ok=(w,y,m='')=>{console.log((y?'ok   ':'BAD  ')+w+' '+m);if(!y)bad++;};try{
const p=await b.newPage({viewport:{width:1366,height:768}});p.setDefaultTimeout(60000);let errs=0;p.on('pageerror',e=>{errs++;console.log('ERR',e.stack.slice(0,500))});
await p.goto('http://127.0.0.1:'+(process.env.PORT||8123)+'/?seed=7&fullboard');await p.waitForFunction(()=>document.getElementById('btn-start')&&!document.getElementById('btn-start').disabled&&document.querySelector('.view.there'));
await p.click('[data-board="open"]');await p.waitForTimeout(900);
await p.click('#where .battle');await p.click('#choices .battle:has-text("Punjab")');
await p.click('#rivals > .battle');await p.click('#choices .battle:has-text("Madra")');
await p.click('#rivals .row.pick button:has-text("3")');await p.click('#rivals button:has-text("Two teams")');
await p.click('#rivals .foe >> nth=0 >> .battle >> nth=1');await p.click('#choices .battle:has-text("Elephant lord")');
await p.click('#rules button:has-text("300")');await p.click('#rules button:has-text("Rich")');
ok('the warning is shown',await p.isVisible('#rules .warn'));ok('what was asked',true,JSON.stringify(await p.evaluate(()=>app.single.ask)));
await p.screenshot({path:out+'/m1.jpg',type:'jpeg',quality:85});
await p.click('#btn-start');await p.waitForFunction(()=>app.game&&!app.hold&&document.getElementById('screen-start').hidden);await p.waitForTimeout(4000);
await p.screenshot({path:out+'/m2.jpg',type:'jpeg',quality:85});
const st=()=>p.evaluate(()=>({t:app.game.time,pop:app.game.players.map(q=>q.pop),names:app.game.players.map(q=>q.realm),teams:app.game.team,rules:app.game.rules,cap:app.game.popMostOf(0)}));let s=await st();ok('four kingdoms, 150 people in the first age',s.pop.length===4&&s.cap===150&&s.names[0]==='Madra',JSON.stringify(s));
// a villager to the trees by mouse
const at=(sel)=>p.evaluate((sel)=>{const g=app.game,R=app.renderer,t=g.ents.find(e=>e.owner===0&&e.type==='town');let e;if(sel==='villager')e=g.ents.find(q=>q.owner===0&&q.type==='villager'&&!q.dead);else e=g.ents.filter(q=>q.kind==='node'&&q.type===sel).sort((a,b)=>Math.hypot(a.x-t.x,a.y-t.y)-Math.hypot(b.x-t.x,b.y-t.y))[0];R.centerOn(e.x,e.y);return [e.id,e.x,e.y]},sel);
const scr=(id)=>p.evaluate((id)=>{const e=app.game.byId.get(id),R=app.renderer,r=R.canvas.getBoundingClientRect(),[x,y]=R.project(e.x,e.y);return [r.left+x*r.width/R.vw,r.top+y*r.height/R.vh]},id);
const v=await at('villager');await p.waitForTimeout(600);let xy=await scr(v[0]);await p.mouse.click(xy[0],xy[1]-8);await p.waitForTimeout(400);ok('a villager is chosen by a click',await p.evaluate(()=>[...app.view.selected].some(i=>app.game.byId.get(i).type==='villager')));
await p.evaluate(()=>{const s=document.querySelectorAll('#speed button');});
await p.evaluate(()=>app.renderer.centerOn(94,94)); /* with the hall in view the first press chooses it at once */ await p.keyboard.press('h');await p.waitForTimeout(200);ok('H goes home, and who was chosen stays chosen',await p.evaluate(()=>[...app.view.selected].some(i=>app.game.byId.get(i).type==='villager')));await p.keyboard.press('h');await p.waitForTimeout(500);ok('H a second time at once: the hall',await p.evaluate(()=>[...app.view.selected].some(i=>app.game.byId.get(i).type==='town')));
await p.keyboard.press('e');await p.waitForTimeout(600);ok('a villager is trained by the first key',await p.evaluate(()=>app.game.ents.find(e=>e.owner===0&&e.type==='town').queue.length>0));
// friends: their men are seen, and the right button does not strike them
const pal=await p.evaluate(()=>app.game.team.findIndex((t,o)=>o&&t===app.game.team[0]));ok('one of the three stands with the player',pal>0);
ok('the friend is seen from the start',await p.evaluate((o)=>app.game.shown(app.game.ents.find(e=>e.owner===o&&e.type==='villager'))&&!app.game.shown(app.game.ents.find(e=>app.game.foe(0,e.owner)&&e.type==='villager')),pal));
await p.evaluate((o)=>{const t=app.game.ents.find(e=>e.owner===o&&e.type==='town');app.renderer.centerOn(t.x,t.y)},pal);await p.waitForTimeout(1500);await p.screenshot({path:out+'/m3.jpg',type:'jpeg',quality:85});
await p.evaluate(()=>{for(let i=0;i<3600;i++){app.game.tick(1/30);app.ai.update(1/30);app.game.events.length=0}app.goHome()});await p.waitForTimeout(1500);
const f=await p.evaluate(()=>{app.autosave();return app.game.ents.filter(e=>!e.dead).length});await p.reload();await p.waitForFunction(()=>document.getElementById('btn-start')&&!document.getElementById('btn-start').disabled&&document.querySelector('.view.there'));
ok('Continue says Single Player',/Single Player/.test(await p.textContent('#btn-continue')));await p.evaluate(()=>document.getElementById('btn-continue').click());await p.waitForFunction(()=>app.game&&!app.hold&&document.getElementById('screen-start').hidden);await p.waitForTimeout(2500);
s=await st();ok('opened again: the same rules and teams',s.pop.length===4&&s.rules.limit===300&&s.teams.length===4,JSON.stringify(s.teams));
await p.evaluate(()=>{const g=app.game;g.again=3;for(const o of g.against[0])for(const e of [...g.active])if(e.owner===o&&e.kind==='building')g.kill(e);});await p.waitForFunction(()=>!document.getElementById('screen-end').hidden);await p.waitForTimeout(1500);
ok('the end page',true,await p.textContent('#end-title')+' | '+await p.textContent('#end-text'));await p.screenshot({path:out+'/m4.jpg',type:'jpeg',quality:85});ok('no errors on the page',!errs);console.log(bad?bad+' BAD':'all well');
}finally{await b.close()}})().catch(e=>{console.log('STOPPED',e.message.slice(0,500));process.exit(1)})
