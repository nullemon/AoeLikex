// The hand of the gameplay film: what is clicked, and where (tools/film/films20/play.cjs). Every piece begins from a moment of one and the same match (seed 3, the banks of the Ganga, enemy on Medium), saved while the game played on
// between the pieces (FILMS.md says how). Nothing is given to the player and nobody is set down by the film: only clicks, boxes and keys on the page.
const hall="own('town')[0]",men=(x,y)=>`near(own('villager'),${x},${y})`,cmd=(a,b)=>`#cmds [data-act=${a}]`+(b?`[data-arg=${b}]`:'');
const spot=(h,type,x,y)=>h.ask(([t,x,y])=>{let b=null,d=99;for(let i=x-9;i<x+9;i++)for(let j=y-9;j<y+9;j++){const q=Math.hypot(i-x,j-y);if(q<d&&app.game.canPlace(0,t,i,j)){d=q;b=[i+1,j+1]}}return b},[type,x,y]);
const wall=(x)=>`foe().filter(e=>e.def.line&&Math.floor(e.x)===${x}&&Math.floor(e.y)===96)[0]`;
module.exports={
 // the first minute: villagers are called, one of those who are there builds a house
 begin:{save:'sim2/3_ganges_0.sav',eye:[1.62,172,163],from:[1240,700],hand:async h=>{h.film();await h.wait(1);await h.click({e:hall},.9);await h.wait(.5);for(let k=0;k<4;k++){await h.click(cmd('train','villager'),k?.08:.8);await h.wait(.14)}await h.wait(.5);
  await h.click({e:men(174,167)},.9);await h.wait(.5);await h.click(cmd('build','house'),.8);const s=await spot(h,'house',176,153);await h.wait(.2);await h.to({w:s},.9);await h.wait(.35);await h.press();await h.to([1180,640],1);await h.wait(4)}},
 // four minutes later: the village is at work; a field more
 work:{save:'sim2/3_ganges_240.sav',eye:[1.62,170,163],from:[700,420],hand:async h=>{h.film();await h.to([860,560],1.6);await h.wait(1);await h.click({e:men(169,166)},.7);await h.wait(.35);await h.click(cmd('build','farm'),.8);const s=await spot(h,'farm',163,171);await h.to({w:s},.9);await h.wait(.3);await h.press();await h.to([1050,420],1.1);await h.wait(2.2)}},
 // a new age is ordered at the Royal Hall ...
 order:{save:'sim2/3_ganges_480.sav',eye:[1.35,171,160],from:[1300,640],hand:async h=>{h.film();await h.wait(.5);await h.click({e:hall},.9);await h.wait(.5);await h.to(cmd('train','age2'),.9);await h.wait(.9);await h.press();await h.to([1130,560],.9);await h.wait(1.2)}},
 // ... and a minute later the town rises again in brick
 nagar:{save:'sim4/nagar2.sav',eye:[1.35,171,160],from:[1130,560],hand:async h=>{h.film();await h.wait(8)}},
 // soldiers are called in the barracks
 train:{save:'sim2/3_ganges_720.sav',eye:[1.6,168,157],from:[800,700],hand:async h=>{h.film();await h.wait(.4);await h.click({e:"own('barracks')[0]"},.8);await h.wait(.4);for(let k=0;k<4;k++){await h.click(cmd('train','spearman'),k?.08:.7);await h.wait(.14)}await h.wait(.3);await h.click({e:"own('range')[0]"},.8);await h.wait(.3);for(let k=0;k<3;k++){await h.click(cmd('train','archer'),k?.08:.7);await h.wait(.14)}await h.to([1000,500],.8);await h.wait(1.4)}},
 // the Shahi Age
 shahi:{save:'sim4/shahi.sav',eye:[1.0,169,160],from:[1000,520],hand:async h=>{h.film();await h.wait(8.5)}},
 // the army is chosen with one button and drawn up in a line
 form:{save:'sim3/3_ganges_1440.sav',eye:[1.0,166,146],from:[1150,300],hand:async h=>{h.film();await h.wait(.4);await h.click('#btn-army',.8);await h.wait(.6);await h.click(cmd('form','line'),.8);await h.to([1040,480],.7);await h.wait(3.6);await h.click(cmd('form','ring'),.8);await h.to([1040,480],.7);await h.wait(5)}},
 raid:{save:'sim4/raid_4.sav',eye:[1.3,146,97],from:[1500,420],hand:async h=>{h.film();await h.wait(.5);await h.box([900,470],[1440,850],.9,.6);await h.wait(.4);await h.order({e:"near(foe('siegeyard'),146,95)"},.8);await h.to([1330,560],.9);await h.wait(10)}},
 guns:{save:'sim4/yard.sav',eye:[1.6,160,154],from:[1150,600],hand:async h=>{h.film();await h.wait(.4);await h.click({e:"own('siegeyard')[0]"},.8);await h.wait(.4);await h.click(cmd('train','cannon'),.8);await h.wait(.15);await h.click(cmd('train','cannon'),.08);await h.wait(1);await h.to([1120,560],.9);await h.wait(4)}},
 // before the wall: a double click chooses all guns, a right click on the wall
 siege:{save:'sim4/front.sav',eye:[1.25,131.5,101],from:[1250,700],hand:async h=>{h.film();await h.wait(.7);await h.click({e:"near(own('cannon'),132,104)"},.9);await h.wait(.05);await h.press();await h.wait(.5);await h.order({e:wall(131)},.9);await h.to([1150,560],1);await h.wait(13)}},
 storm:{save:'sim4/hole.sav',eye:[1.2,131,100],from:[500,250],hand:async h=>{h.film();await h.wait(.5);await h.box([330,330],[1500,840],1.1,.5);await h.wait(.4);await h.order({w:[131,88]},.8);await h.wait(7)}},
 fall:{save:'sim4/storm_7.sav',eye:[1.35,123,73],from:[1200,640],hand:async h=>{h.film();await h.wait(13)}},
};
