const {chromium}=require('playwright');(async()=>{const S=(process.env.SHOTS||'./');const b=await chromium.launch();
const a=process.argv.slice(2);const [name,w,h,js]=a;const p=await b.newPage({viewport:{width:+w,height:+h}});p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,300)));
await p.goto('http://localhost:8123/?seed=7');await p.waitForFunction(()=>!document.getElementById('btn-start').disabled,{},{timeout:60000});
if(name==='title'){await p.waitForTimeout(1500)}else{
await p.evaluate(([j])=>{eval(j);document.getElementById('btn-start').click()},[js]);await p.waitForFunction(()=>app.game,{},{timeout:30000});await p.waitForTimeout(1200);
if(name!=='home')await p.evaluate(()=>{const g=app.game;g.revealAll();app.renderer.zoomTo=.01>app.renderer.zoomMin()?1:app.renderer.zoomMin()});await p.waitForTimeout(6000);}
await p.screenshot({path:S+'L_'+name+'.png'});console.log(name,await p.evaluate(()=>app.game?[app.renderer.cam,app.game.map.starts,app.game.map.size]:0));await b.close()})()
