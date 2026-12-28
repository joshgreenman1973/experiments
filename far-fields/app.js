const $=i=>document.getElementById(i),css=n=>getComputedStyle(document.documentElement).getPropertyValue('--'+n).trim();
const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
const THE=new Set(['United States','Netherlands','Philippines','United Kingdom','United Arab Emirates','Gambia','Bahamas','Maldives','Comoros','Central African Republic','Dominican Republic','Congo','Solomon Islands','Falkland Islands']);
// a view is one food, or several added up: [flow table, cell table, weight]
const GROUP={all:'All crops',produce:'Produce',fish:'Seafood',animals:'Meat, eggs and milk',feed:'Animal feed'},FEED=['maize','soybean','wheat','barley','sorghum'],HERD={eggs:'chicken',milk:'beef'},YR=new Set();
// FAO's major fishing areas
const SEA={18:'the Arctic',21:'the Northwest Atlantic',27:'the Northeast Atlantic',31:'the West Central Atlantic',34:'the East Central Atlantic',37:'the Mediterranean and Black Sea',41:'the Southwest Atlantic',47:'the Southeast Atlantic',48:'the Atlantic off Antarctica',51:'the Western Indian Ocean',57:'the Eastern Indian Ocean',58:'the Indian Ocean off Antarctica',61:'the Northwest Pacific',67:'the Northeast Pacific',71:'the West Central Pacific',77:'the East Central Pacific',81:'the Southwest Pacific',87:'the Southeast Pacific',88:'the Pacific off Antarctica'};
let OCEAN,D,LAND,who,view='all',fg,T={},hits=[];
const lab=k=>D.foods[k].l,animal=k=>k==='animals'||!!D.foods[k]?.p,fishy=k=>k==='fish'||!!D.foods[k]?.f,isP=k=>/^(Fruit|Vegetables)$/.test(D.foods[k].g);
function parts(v){const K=Object.keys(D.foods);return v==='all'?K.filter(k=>D.foods[k].k).map(k=>[k,k,D.foods[k].k,k]):v==='animals'?K.filter(k=>D.foods[k].p).map(k=>[k,HERD[k]||k,D.foods[k].p,k]):v==='feed'?FEED.map(k=>['feed_'+k,k,1,k]):v==='fish'?K.filter(k=>D.foods[k].f).map(k=>[k,k,1,k]):v==='produce'?K.filter(isP).map(k=>[k,k,1,k]):[[v,HERD[v]||v,1,v]]}
function tab(v){if(T[v])return T[v];const t={to:{},from:{},tot:{},world:0,by:{}},m={};
  for(const[f,c,w,k]of parts(v)){const F=D.flows[f];for(let i=0;i<F.length;i+=3){const e=F[i],g=F[i+1],x=F[i+2]*w;if(!x)continue;(m[e]??={})[g]=(m[e][g]||0)+x;((t.by[e]??={})[k]??={})[g]=x;t.tot[e]=(t.tot[e]||0)+x;t.world+=x}}
  for(const e in m){t.to[e]=Object.entries(m[e]).map(([g,x])=>[+g,x]).sort((a,b)=>b[1]-a[1]);for(const[g,x]of t.to[e])(t.from[g]??=[]).push([+e,x])}
  return T[v]=t}
const what=v=>v==='all'?'crop calories':v==='animals'?'protein from meat, eggs and milk':v==='feed'?'animal feed':v==='fish'?'fish and seafood':v==='produce'?'fruit and vegetables':lab(v),grew=()=>animal(view)?'was raised':'grew';
const nm=i=>D.names[i],inS=i=>(THE.has(nm(i))?'the ':'')+nm(i),cap=s=>s[0].toUpperCase()+s.slice(1),pos=i=>{const s=cap(inS(i));return s+(s.endsWith('s')?'’':'’s')};
const pct=x=>x>0&&x<.005?'under 1%':Math.round(x*100)+'%';
const ton=t=>t>=1e6?(t/1e6).toFixed(t>=1e7?0:1)+' million':t>=1e4?(Math.round(t/1e3)*1e3).toLocaleString():Math.round(t).toLocaleString();
Promise.all(['data/site.json','data/land.json','data/oceans.json'].map(u=>fetch(u).then(r=>{if(!r.ok)throw u;return r.json()}))).then(([d,l,o])=>{D=d;LAND=l;OCEAN=o;init()}).catch(e=>{$('say').textContent='The data did not load. Reload the page to try again.';console.error(e)});
function init(){
  const h=new URLSearchParams(location.hash.slice(1)),f=h.get('food')||h.get('crop');if(GROUP[f]||D.foods[f])view=f;
  who=D.names.indexOf(h.get('for'));if(who<0)who=D.names.indexOf('Egypt');
  $('groups').innerHTML=Object.entries(GROUP).map(([k,l])=>`<button class="chip" data-v="${k}">${l}</button>`).join('');
  $('groups').onclick=e=>{const v=e.target.dataset.v;if(v)go(v)};
  const G={};for(const k in D.foods)(G[D.foods[k].g]??=[]).push(k);
  $('one').innerHTML='<option value="">One food</option>'+Object.entries(G).map(([g,L])=>`<optgroup label="${g}">${L.map(k=>`<option value="${k}">${cap(lab(k))}</option>`).join('')}</optgroup>`).join('');
  $('one').onchange=e=>{if(e.target.value)go(e.target.value)};
  const t=tab('all');$('who').innerHTML=D.names.map((n,i)=>[n,i]).filter(([n,i])=>(t.tot[i]||0)>=5e7).map(([n,i])=>`<option value="${i}">${n}</option>`).join('');
  $('who').onchange=e=>{who=+e.target.value;fg=null;draw()};
  $('fg').onchange=e=>{fg=+e.target.value;strip();fail();map()};$('loss').oninput=fail;$('ban').onchange=fail;
  $('worst').onclick=()=>{const w=D.worst[view+'|'+fg];if(w){$('loss').value=-w[1];fail()}};
  const m=$('map');m.onmousemove=e=>tip(e);m.onmouseleave=()=>$('tip').style.display='none';
  m.onclick=e=>{const h=near(e);if(h){fg=h.g;$('fg').value=fg;strip();fail();map()}tip(e)};
  addEventListener('resize',()=>{map();strip()});record();draw();
}
function go(v){view=v;fg=null;draw()}
const col=w=>{if(w<0)return'off';const p=D.pts[w];if(!p[1])return'off';return p[0]<10?'dry2':p[0]<25?'dry1':p[0]<=75?'mid':p[0]<=90?'wet1':'wet2'};
// every lit cell for the chosen country: one entry per place, foods added together
function lit(){if(fishy(view))return[];const t=tab(view),B=t.by[who]||{},tot=t.tot[who],M=new Map();
  for(const[f,c,w,k]of parts(view)){const V=B[k];if(!V)continue;const C=D.cells[c];for(let i=0;i<C.length;i+=5){const v=V[C[i+3]];if(!v)continue;const s=v*C[i+2]/1e4/tot,key=C[i]*1000+C[i+1]+C[i+3]*1e7;let o=M.get(key);if(!o)M.set(key,o={la:C[i]+.5,lo:C[i+1]+.5,g:C[i+3],s:0,b:[]});o.s+=s;o.b.push([k,s,C[i+4]])}}
  const L=[...M.values()];for(const o of L)o.b.sort((a,b)=>b[1]-a[1]);return L.sort((a,b)=>b.s-a.s)}
let LIT=[],SRC={sea:{},spot:{},farm:0,inland:0};
// where the chosen country's seafood came from: ocean areas for wild catch, a country for farms and inland waters
function waters(){const t=tab(view),B=t.by[who]||{},tot=t.tot[who],o={sea:{},spot:{},farm:0,inland:0};
  for(const k in B)for(const g in B[k]){const z=D.fish[k][g];if(!z)continue;const v=B[k][g]/tot;for(const a in z){const s=v*z[a];if(a==='farm'||a==='inland'){o[a]+=s;o.spot[g]=(o.spot[g]||0)+s}else o.sea[a]=(o.sea[a]||0)+s}}return o}
const SOILLESS=v=>!GROUP[v]&&D.foods[v].n;
function draw(){
  if(!tab(view).to[who])view='all';const t=tab(view),L=t.to[who],tot=t.tot[who];
  document.querySelectorAll('#groups .chip').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===view));$('one').value=GROUP[view]?'':view;$('one').classList.toggle('on',!GROUP[view]);
  $('who').value=who;history.replaceState(null,'','#'+new URLSearchParams({for:nm(who),food:view}));
  $('legend').hidden=animal(view)||fishy(view);$('herd').hidden=!animal(view);$('sea').hidden=!fishy(view);
  LIT=lit();if(fishy(view))SRC=waters();const own=(L.find(x=>x[0]===who)||[0,0])[1],ab=1-own/tot,f=L.filter(x=>x[0]!==who).slice(0,3).filter(x=>x[1]/tot>=.01);
  const list=f.map(x=>`${inS(x[0])} (${pct(x[1]/tot)})`),j=list.length>1?list.slice(0,-1).join(', ')+' and '+list.at(-1):list[0];
  let on=0,dry=0;for(const o of LIT)for(const[k,s,w]of o.b){if(w<0||!D.pts[w][1]||animal(view))continue;on+=s;if(D.pts[w][0]<25)dry+=s}
  const waterline=()=>{const f=SRC.farm,S=Object.entries(SRC.sea).sort((a,b)=>b[1]-a[1]),w=S.reduce((s,x)=>s+x[1],0)+SRC.inland;return f>.97?'Nearly all of it was farmed.':(f<.03?'Nearly all of it was caught wild':`${cap(pct(f))} was farmed. The rest was caught wild`)+(S[0]&&S[0][1]>=.02?`, ${S[0][1]>w/2?'mostly':'the largest part'} in ${SEA[S[0][0]]}.`:'.')};
  const P=THE.has(nm(who))&&/s$/.test(nm(who))&&!/^(United States|Netherlands)$/.test(nm(who)),W=cap(inS(who)),far=ab<.03||!f.length,mostly=f.reduce((s,x)=>s+x[1],0)/tot>ab/2?'mostly':'led by';
  const lead=view==='all'?(far?`Nearly all the crop calories ${inS(who)} ${P?'use':'uses'} grow at home.`:`${cap(pct(ab))} of the crop calories ${inS(who)} ${P?'use':'uses'} grew abroad, ${mostly==='mostly'?'mostly in':'led by'} ${j}.`)
   :view==='produce'?`${W} ${P?'use':'uses'} about ${ton(tot)} tonnes a year of the 18 fruits and vegetables covered here. `+(far?'Nearly all of it grew at home.':`${cap(pct(ab))} grew abroad, ${mostly==='mostly'?'mostly in':'led by'} ${j}.`)
   :fishy(view)?`${W} ${P?'use':'uses'} about ${ton(tot)} tonnes of ${what(view)} a year, counted as whole live weight. `+(far?'Nearly all of it was caught or farmed by its own producers. ':`${cap(pct(ab))} was caught or farmed by other countries, ${mostly==='mostly'?'mostly':'led by'} ${j}. `)+waterline()
   :view==='animals'?(far?`Nearly all of ${pos(who).replace(/^The /,'the ')} meat, eggs and milk is raised at home.`:`${cap(pct(ab))} of the protein in ${pos(who).replace(/^The /,'the ')} meat, eggs and milk was raised abroad, ${mostly==='mostly'?'mostly in':'led by'} ${j}.`)
   :view==='feed'?`The animals behind ${pos(who).replace(/^The /,'the ')} meat, eggs and milk ate about ${ton(tot)} tonnes of grain and soybeans a year. `+(far?'Nearly all of it grew at home.':`${cap(pct(ab))} grew abroad, ${mostly==='mostly'?'mostly in':'led by'} ${j}.`)
   :`${W} ${P?'use':'uses'} about ${ton(tot)} tonnes of ${lab(view)} a year. `+(far?`Nearly all of it is ${animal(view)?'raised':'grown'} at home.`:`${cap(pct(ab))} ${grew()} abroad, ${mostly==='mostly'?'mostly in':'led by'} ${j}.`);
  $('say').textContent=lead+(animal(view)||fishy(view)?'':SOILLESS(view)?' Vegetables, strawberries and watermelons have no season calendar, so there is no soil reading.':on>.05?` Weighted by how much they supply, ${pct(dry/on)} of the fields with something growing in November had unusually dry soil.`:' Few of the fields that supply it had anything growing in November.');
  if(fg==null||!t.from[fg]){const a=L.find(x=>x[0]!==who);fg=(a&&ab>.03?a:L[0])[0]}
  const G=Object.keys(t.from).map(Number).filter(g=>t.from[g].reduce((s,x)=>s+x[1],0)>t.world/4000).concat(fg);
  $('fg').innerHTML=[...new Set(G)].sort((a,b)=>nm(a)<nm(b)?-1:1).map(g=>`<option value="${g}">${nm(g)}</option>`).join('');$('fg').value=fg;
  strip();map();plate();fail();outlook();
}
// every food for this country: how much came from abroad, and the main outside source
function plate(){
  $('ph').textContent=`Every food, for ${inS(who)}`;const R=[];
  for(const k in D.foods){const t=tab(k),tot=t.tot[who];if(!tot||tot<1000)continue;const L=t.to[who],own=(L.find(x=>x[0]===who)||[0,0])[1],a=L.find(x=>x[0]!==who);R.push([k,1-own/tot,a&&a[1]/tot>=.005?`${nm(a[0])} ${pct(a[1]/tot)}`:''])}
  R.sort((a,b)=>b[1]-a[1]);
  const SEC=[['Staples, oils and drinks',k=>D.foods[k].g&&!isP(k)&&!fishy(k)&&!animal(k)],['Fruit and vegetables',isP],['Fish and seafood',fishy],['Meat, eggs and milk',animal]];
  $('plate').innerHTML=SEC.map(([h,f])=>{const L=R.filter(x=>f(x[0]));return L.length?`<div class="psec"><h4>${h}</h4>`+L.map(([k,s,a])=>`<button class="prow${k===view?' on':''}" data-k="${k}"><span>${cap(lab(k))}</span><span class="tr"><i style="width:${s*100}%"></i></span><b>${pct(s).replace('under 1%','&lt;1%')}</b><em>${a}</em></button>`).join('')+'</div>':''}).join('');
  $('plate').onclick=e=>{const k=e.target.closest('button')?.dataset.k;if(k){go(k);$('bar').scrollIntoView({behavior:'smooth'})}};
}
function strip(){
  const L=tab(view).to[who],tot=tab(view).tot[who],W=$('strip').clientWidth,b=L.filter(x=>x[1]/tot>=.02).slice(0,W<500?5:12),rest=1-b.reduce((s,x)=>s+x[1],0)/tot;
  $('strip').innerHTML=b.map(([g,v])=>{const s=v/tot,w=s*W;return`<button class="${g===fg?'on':''}" data-g="${g}" title="${nm(g)} ${pct(s)}" aria-label="${nm(g)} ${pct(s)}" style="flex:${s} 1 0;${w<46?'padding:0':''}">${w>nm(g).length*7.6+18?nm(g):''}<span>${w>46?pct(s):''}</span></button>`}).join('')+(rest>.015?`<button disabled style="flex:${rest} 1 0;cursor:default;${rest*W<60?'padding:0':''}" title="Everywhere else ${pct(rest)}">${rest*W>110?'Elsewhere':''}<span>${rest*W>46?pct(rest):''}</span></button>`:'');
  $('strip').onclick=e=>{const g=e.target.closest('button')?.dataset.g;if(g){fg=+g;$('fg').value=fg;strip();fail();map()}};
}
let S=1,W0=0;const X=l=>(l+170)/350*W0,Yy=l=>(78-l)/134*W0*.44;
function map(){
  const c=$('map');W0=c.parentElement.clientWidth-2*parseFloat(getComputedStyle(c.parentElement).paddingLeft);const H=W0*.44,r=devicePixelRatio||1;c.width=W0*r;c.height=H*r;c.style.height=H+'px';const x=c.getContext('2d');x.scale(r,r);
  const me=D.iso[who],fi=D.iso[fg],drawn=i=>LAND.some(l=>l[0]===D.iso[i]);
  const ol=(c,s)=>`<span class="key"><i class="ol" style="border-color:var(--${c})"></i>${s}</span>`;
  $('lines').innerHTML=(who!==fg&&drawn(who)?ol('fg',`${cap(inS(who))}, the country being fed`):'')+(drawn(fg)?ol('sun',who===fg?`${cap(inS(fg))}, both the country being fed and the supplier you can cut off below`:`${cap(inS(fg))}, the supplier you can cut off below`):'');
  const path=rs=>{x.beginPath();for(const q of rs)q.forEach(([a,b],i)=>i?x.lineTo(X(a),Yy(b)):x.moveTo(X(a),Yy(b)))};
  if(fishy(view)){const mx=Math.max(...Object.values(SRC.sea),.02);x.fillStyle=css('sea');for(const[n,rs]of OCEAN){const s=SRC.sea[n];if(!s||s<.002)continue;x.globalAlpha=.06+.86*(s/mx)**.8*Math.min(1,Math.sqrt(mx/.12));path(rs);x.fill('evenodd')}x.globalAlpha=1}
  for(const[n,rs]of LAND){path(rs);x.fillStyle='#222622';x.fill()}
  for(const[n,rs]of LAND)if(n===me||n===fi){path(rs);x.lineWidth=n===fi?1.6:1.2;x.strokeStyle=n===fi?css('sun'):css('fg');x.stroke()}
  const C={};for(const k of['dry2','dry1','mid','wet1','wet2','off'])C[k]=css(k);C.herd=css('lilac');
  hits=[];const base=W0/350,an=animal(view);
  for(const o of LIT){const R=Math.max(W0<600?.6:1,Math.min(base*2.8,Math.sqrt(o.s)*W0*.042)),k=an?'herd':col(o.b[0][2]);if(o.s<2e-6)continue;x.globalAlpha=k==='off'?.75:.92;x.fillStyle=C[k];x.beginPath();x.arc(X(o.lo),Yy(o.la),R,0,7);x.fill();hits.push({x:X(o.lo),y:Yy(o.la),g:o.g,o})}
  if(fishy(view)){x.fillStyle=css('sun2');for(const[g,s]of Object.entries(SRC.spot).sort((a,b)=>b[1]-a[1])){const p=D.at[g];if(!p||s<.001)continue;x.globalAlpha=.8;x.beginPath();x.arc(X(p[1]),Yy(p[0]),Math.max(1.5,Math.sqrt(s)*W0*.034),0,7);x.fill();hits.push({x:X(p[1]),y:Yy(p[0]),g:+g,spot:s})}}
  x.globalAlpha=1;
}
const inRing=(r,a,b)=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++)if((r[i][1]>b)!==(r[j][1]>b)&&a<(r[j][0]-r[i][0])*(b-r[i][1])/(r[j][1]-r[i][1])+r[i][0])c=!c;return c};
function seaAt(e){const b=$('map').getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let lo=x/W0*350-170,la=78-y/(W0*.44)*134;for(const[n,rs]of OCEAN)if(rs.reduce((c,r)=>c!==inRing(r,lo,la),false))return{n,mx:x,my:y}}
function place(t,x,y){t.style.display='block';const tw=t.offsetWidth,o=$('map').offsetLeft;t.style.left=Math.max(4,Math.min(x+o+14,W0+o-tw-4))+'px';t.style.top=(y>t.offsetHeight+16?y-t.offsetHeight-12:y+16)+'px'}
function near(e){const b=$('map').getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let m=196,h;for(const p of hits){const d=(p.x-x)**2+(p.y-y)**2;if(d<m){m=d;h=p}}return h&&{...h,mx:x,my:y}}
function tip(e){const h=near(e),t=$('tip');if(!h&&fishy(view)){const a=seaAt(e);if(a){t.innerHTML=`<b>${cap(SEA[a.n].replace('the ',''))}</b><br>${SRC.sea[a.n]?pct(SRC.sea[a.n]):'None'} of ${pos(who).replace(/^The /,'the ')} ${what(view)} was caught here`;return place(t,a.mx,a.my)}}
  if(!h){t.style.display='none';return}
  if(h.spot){const v=new Map(tab(view).to[who]).get(h.g)/tab(view).tot[who];t.innerHTML=`<b>${nm(h.g)}</b><br>Supplies ${pct(v)} of ${pos(who).replace(/^The /,'the ')} ${what(view)}<br>${pct(h.spot)} comes from its farms and inland waters`;return place(t,h.x,h.y)}
  const v=new Map(tab(view).to[who]).get(h.g)/tab(view).tot[who],[k,,w]=h.o.b[0],p=w<0?null:D.pts[w],top=h.o.b.filter(b=>b[1]>h.o.s*.12).slice(0,3).map(b=>lab(b[0]));
  t.innerHTML=`<b>${nm(h.g)}</b><br>Supplies ${pct(v)} of ${pos(who).replace(/^The /,'the ')} ${what(view)}<br>`+(GROUP[view]?`Here, mostly ${top.join(', ').replace(/, ([^,]*)$/,' and $1')}<br>`:'')+(animal(view)?'Herds and flocks, about 2020':p?(p[1]?(p[0]<=0?'Driest November there since 1981<br>':p[0]>=100?'Wettest November there since 1981<br>':`Soil moisture higher than in ${p[0]}% of past Novembers<br>`):'Nothing in the ground in November<br>')+(p[2]?`${cap(lab(k))} ripens around ${MON[p[2]-1]}`:'In the ground all year'):D.foods[k].n?'No season calendar for this crop, so no soil reading':'No weather reading for this country');
  place(t,h.x,h.y)}
function fail(){
  const l=+$('loss').value/100,ban=$('ban').checked,t=tab(view),w=D.worst[view+'|'+fg],min=t.world/8000;$('lossv').textContent=$('loss').value+'%';
  $('worst').style.display=w&&w[1]<=-5&&w[1]>=-60?'':'none';if(w)$('worst').textContent=`Worst since 2000: ${w[0]}, ${-w[1]}% below trend`;
  $('fwhat').textContent=view==='all'?'Choose a growing country and how much of all its crops is lost.':view==='animals'?'Choose a country and how much of its meat, egg and milk output is lost.':view==='feed'?'Choose a growing country and how much of its feed crops is lost.':view==='produce'?'Choose a growing country and how much of its fruit and vegetables is lost.':view==='fish'?'Choose a country and how much of its catch and farmed fish is lost.':`Choose a country and how much of its ${lab(view)} is lost.`;
  $('lossl').textContent=animal(view)||fishy(view)?'Output lost: ':'Harvest lost: ';$('fh').textContent=fishy(view)?'Lose a country’s catch':animal(view)?'Lose a country’s herds':'Fail a harvest';
  const R=t.from[fg].map(([e,v])=>[e,v/t.tot[e]*(ban&&e!==fg?1:l)]),big=R.filter(r=>t.tot[r[0]]>=min).sort((a,b)=>b[1]-a[1]),top=big.slice(0,12),me=R.find(r=>r[0]===who);
  if(me&&!top.includes(me))top.push(me);const mx=Math.max(top[0]?.[1]||0,.05),n=big.filter(r=>r[1]>=.05).length;
  $('lh').textContent=`Share of ${what(view)} lost`;
  $('losers').innerHTML=top.map(r=>`<div class="lrow${r[0]===who?' me':''}"><span>${nm(r[0])}</span><i style="width:${Math.max(.4,r[1]/mx*100)}%"></i><u>${pct(r[1])}</u></div>`).join('');
  $('fsay').textContent=`${n===0?'No country loses':n===1?'One country loses':n+' countries lose'} at least 5% of ${n<2?'its':'their'} ${what(view)}. ${cap(inS(who))} would lose ${me?pct(me[1]):'almost none'}.`;
}
function outlook(){
  const F=D.fc,lo=F.filter(f=>f[4]<=-5).length,ok=Object.keys(D.gate).filter(c=>D.gate[c].ok),no=Object.keys(D.gate).filter(c=>!D.gate[c].ok).map(lab),feeds=c=>new Set((tab(c).to[who]||[]).filter(x=>x[1]/tab(c).tot[who]>=.02).map(x=>x[0]));
  $('oin').textContent=`Official 2026 yields aren’t in the FAO data yet. Given the season’s weather, ${lo} of ${F.length} harvests look at least 5% below trend. Only calls of 3% or more either way are listed. Countries that supply ${inS(who)} are in yellow.`;
  $('out').innerHTML=ok.map(c=>{const a=F.filter(f=>f[0]===c),L=a.filter(f=>Math.abs(f[4])>=3).sort((x,y)=>x[4]-y[4]),fs=feeds(c);
    return`<div><h4>${cap(lab(c))}, yield against trend</h4>`+L.map(f=>{const v=f[4],w=Math.min(50,Math.abs(v)*1.3);return`<div class="orow${fs.has(f[1])?' feeds':''}"><span>${nm(f[1])}</span><div class="ax"><i style="${v<0?'right:50%':'left:50%'};width:${w}%;background:var(--${v<0?'vermilion':'cobalt'})"></i></div><u>${v<0?'−':'+'}${Math.abs(v).toFixed(0)}%</u></div>`}).join('')+`<p class="hint">${a.length-L.length} others within 3% of trend.</p></div>`}).join('');
  $('nof').textContent=`No forecast for ${no.slice(0,-1).join(', ')} or ${no.at(-1)}: weather did not predict those yields well enough to pass our test. Crops that stay in the ground all year, such as coffee and apples, were not tested. Neither were vegetables, strawberries and watermelons, which have no season calendar.`;
}
function record(){
  const g=D.gate,ok=Object.keys(g).filter(c=>g[c].ok);
  $('recs').innerHTML='<tr><th>Crop</th><th class="n">Warnings</th><th class="n">Came true</th><th class="n">Usual odds</th></tr>'+ok.map(c=>`<tr><td>${cap(lab(c))}</td><td class="n">${g[c].alarms}</td><td class="n">${pct(g[c].hit/g[c].alarms)}</td><td class="n">${pct(g[c].fails/g[c].n)}</td></tr>`).join('');
  const x=v=>50+(Math.max(-40,Math.min(20,v))+40)/60*550,y=v=>20+(40-Math.max(-60,Math.min(40,v)))/100*400;let s=`<rect x="${x(-40)}" y="${y(-10)}" width="${x(-5)-x(-40)}" height="${y(-60)-y(-10)}" fill="#ff6a45" opacity=".16"/>`;
  for(const v of[-60,-40,-20,0,20,40])s+=`<line x1="50" x2="600" y1="${y(v)}" y2="${y(v)}" stroke="rgba(255,255,255,${v?.1:.45})"/><text x="42" y="${y(v)+4}" text-anchor="end">${v>0?'+':v<0?'−':''}${Math.abs(v)}%</text>`;
  for(const v of[-40,-20,0,20])s+=`<text x="${x(v)}" y="440" text-anchor="middle">${v>0?'+':v<0?'−':''}${Math.abs(v)}%</text>`;s+=`<line x1="${x(0)}" x2="${x(0)}" y1="20" y2="420" stroke="rgba(255,255,255,.45)"/>`;
  for(const q of D.score)s+=`<circle cx="${x(q[3])}" cy="${y(q[4])}" r="2.8" fill="${q[3]<=-5&&q[4]<-10?'#ff6a45':'#a2a8a1'}" opacity=".75"><title>${nm(q[1])} ${lab(q[0])} ${q[2]}: predicted ${q[3]}%, actual ${q[4]}%</title></circle>`;
  s+=`<text x="58" y="${y(-60)-8}" style="fill:#ff6a45">Warned, and it failed</text><text x="58" y="14">Actual yield against trend</text><text x="600" y="462" text-anchor="end">Predicted yield against trend</text>`;$('sc').innerHTML=s;
}
