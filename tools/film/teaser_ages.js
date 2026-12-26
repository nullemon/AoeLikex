// The four ages of one village, for the teaser: an open match begun in the Gram Age (seed 7); houses and workshops are set round the player's hall,
// and every 0.96 seconds (half a bar of the music) the next age begins, by the game's own enterAge: the same houses in timber and tile, in carved stone, in red sandstone and marble.
//   node tools/film/teaser_rec.cjs <outdir> teaser_ages.js 1 4.2 ages:0.3:4.14
(()=>{const g=app.game,R=app.renderer,M=g.map,Z=M.size;g.revealAll();g.players[0].visible.fill(1);if(g.players[0].explored)g.players[0].explored.fill(1);g.fogVersion++;g.updateFog=()=>{};app.ai=null;
const H=g.ents.find(e=>e.kind==='building'&&e.type==='town'&&e.owner===0),hx=Math.round(H.x),hy=Math.round(H.y),made=[];
const put=(type,x,y)=>{const n={house:2,storehouse:2,tower:2,elephantpen:4,farm:3}[type]||3;let best=null,bd=1e9;for(let j=y-4;j<y+4;j++)for(let i=x-4;i<x+4;i++){let ok=true;for(let b=-1;b<=n&&ok;b++)for(let a=-1;a<=n&&ok;a++){const q=(j+b)*Z+i+a;ok=M.terrain[q]<2&&!M.occ[q]}const r=Math.hypot(i-x,j-y);if(ok&&r<bd){bd=r;best=[i,j]}}if(best)made.push(type);return best&&g.addBuilding(type,0,best[0],best[1],true)};
for(const [t,dx,dy] of [['house',-7,-3],['house',-7,1],['house',-4,-7],['house',1,-8],['storehouse',5,-6],['barracks',7,-1],['market',-1,6],['range',5,5],['stable',-7,6],['tower',9,-7],['house',-11,-2],['house',3,10],['farm',-4,11],['elephantpen',11,4]])put(t,hx+dx,hy+dy);
R.zoomTo=null;R.cam.zoom=+(window.AGEZOOM||.9);R.centerOn(hx-1.2,hy-1.2);{const st=window.setTimeout;window.setTimeout=(f,ms,...a)=>ms===5500?0:st(f,ms,...a)} // the plaque of an age stays until the next comes (its own clock is not the film's)
app.weather.forced=[.2,.2,0,0];app.weather.soaked={wet:0,pool:0,run:0};
document.head.appendChild(Object.assign(document.createElement('style'),{textContent:'#toasts{display:none}'})); // the plaque says it; no line of text under it
const did={};window.scene=(s)=>{window.now=s;if(!window.AGEWORDS)document.querySelectorAll('.toast').forEach(e=>e.remove());R.zoomTo=null;R.cam.zoom=+(window.AGEZOOM||.9)*Math.exp(.03*s);R.centerOn(hx-1.2,hy-1.2);
 for(const a of [2,3,4])if(!did[a]&&s>=.3+.96*(a-1)){did[a]=1;g.enterAge(0,a);app.ui.t=0;app.ui.dirty=true}};
return JSON.stringify([hx,hy,made.join(' ')])})()
