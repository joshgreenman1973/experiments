const T=window.TRACKER,M=T.meta,$=i=>document.getElementById(i);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MON='January February March April May June July August September October November December'.split(' ');
const month=m=>MON[+m.slice(5,7)-1]+' '+m.slice(0,4);
const r1=v=>v>=100?Math.round(v).toLocaleString('en-US'):String(+v.toFixed(1));
const UN={min:['minute','minutes'],hr:['hour','hours'],day:['day','days'],bday:['work day','work days'],month:['month','months']};
// Seconds and hours are put in the unit a person would say.
function say(v,u){
  if(u==='pct')return r1(v)+'%';
  if(u==='count')return Math.round(v).toLocaleString('en-US');
  if(u==='min'&&v<1)return Math.round(v*60)+' seconds';
  if(u==='hr'&&v<1)return Math.round(v*60)+' minutes';
  const t=r1(v);return t+' '+UN[u][t==='1'?0:1];
}
const day=d=>MON[+d.slice(5,7)-1]+' '+(+d.slice(8))+', '+d.slice(0,4);

/* ---------- opening ---------- */
const N=Object.fromEntries(T.needs.map(n=>[n.id,n])),C=M.counts;
$('asof').textContent='City figures through '+month(M.latest)+' · Built '+day(M.built);
$('built').textContent=day(M.built);
$('finding').textContent=`Households approved for a city housing voucher took ${N.cityfheps.value} on average to get out of shelter in fiscal 2026, and ${100-Math.round(T.charts.shares.find(s=>s.a==='cash').now)} in 100 cash assistance applications missed the legal deadline.`;
$('lede').innerHTML=`This page tracks how long New York City's government takes to deliver <b>${C.needs}</b> things people need. Most are waits a person stands in, such as rent vouchers, food stamps and special education. ${['zero','One','Two','Three','Four','Five','Six','Seven','Eight','Nine'][T.needs.filter(n=>n.g==='keep').length]} are about signing up for a benefit or keeping it, and ${['zero','One','Two','Three','Four','Five','Six','Seven','Eight','Nine'][T.needs.filter(n=>n.g==='build').length].toLowerCase()} are building and business waits that reach people less directly. Below those is one list of <b>${C.small+C.ontime+C.sr}</b> other city waits, from potholes to birth certificates. Of the <b>${C.tr}</b> measures from the Mayor's Management Report with an earlier year to compare, <b>${C.longer}</b> have worsened since fiscal 2019 or the first comparable year after it, with a longer wait or fewer people served on time. <b>${C.shorter}</b> have improved and <b>${C.same}</b> are about the same. The city set a target for <b>${C.goals}</b> of the measures and met <b>${C.hit}</b> in fiscal 2026.`;
$('jump').innerHTML=M.groups.map(([k,t])=>`<a href="#g-${k}">${t}</a>`).join('')+'<a href="#nuance">What these numbers leave out</a><a href="#small">Everything else</a><a href="#other">State and federal</a>';
/* ---------- trend, target and kind of days, used everywhere ---------- */
const AR={longer:'▲',shorter:'▼',same:'=',none:''};
const pct=c=>Math.abs(c)>=100?Math.round(Math.abs(c)).toLocaleString('en-US'):String(+Math.abs(c).toFixed(Math.abs(c)<10?1:0));
function word(t,u,bare){
  if(t.word)return t.word;if(t.d==='none')return 'No earlier figure';
  if(u==='pct')return {longer:'Fewer on time',shorter:'More on time',same:'About the same'}[t.d];
  if(u==='count')return {longer:'Longer list',shorter:'Shorter list',same:'About the same'}[t.d];
  return {longer:'Longer',shorter:'Shorter',same:'About the same'}[t.d];
}
const amt=(x,u)=>(x.ch>0?'up ':x.ch<0?'down ':'')+(x.ch?pct(x.ch)+(u==='pct'?' points':'%'):'no change');
const arrow=(t,u)=>u==='pct'?{longer:'▼',shorter:'▲',same:'='}[t.d]||'':AR[t.d]; // for shares, down means fewer on time
const badge=(t,u)=>`<span class="tr ${t.d}">${arrow(t,u)?`<i aria-hidden="true">${arrow(t,u)}</i> `:''}${esc(word(t,u))}</span>`;
/* ---------- waits whose definition changed ---------- */
const cmpword=c=>c.level==='break'?`Not comparable before ${c.base}`:c.level==='care'?'Compare with care':'May not be comparable across years';
const tgt=(g,u)=>g==null?'no target':say(g,u);
// The city's target over the years, when it has moved.
const moved=(og,u)=>{if(!og)return '';const n=og.length,span=([g,a,b])=>`${tgt(g,u)} ${a===b?'in':'from'} fiscal ${a}${a===b?'':' through '+b}`;
  return `The city has changed its target: ${og.slice(0,-1).map(span).join(', ')}, then ${og[n-1][0]==null?'no target':tgt(og[n-1][0],u)} starting in fiscal ${og[n-1][1]}.`};
const fine=(c,og,u,x='')=>(c?`<p class="fine"><b>* ${cmpword(c)}.</b> ${esc(c.note)}${c.src?` <a href="${c.src[1]}" target="_blank" rel="noopener">${esc(c.src[0])}</a>`:''}${c.more?' '+c.more.map(esc).join(' '):''}</p>`:'')+(og?`<p class="fine">${moved(og,u)}${x}</p>`:'');
const trendline=(t,u,c)=>`<p class="trend">${badge(t,u)}${c?'*':''} ${t.why?esc(t.why)+'.':t.y?`${amt(t,u)} since ${t.y}`.replace(/^./,c=>c.toUpperCase())+(t.last?`; ${amt(t.last,u)} from 2025.`:'.'):''}</p>`;
const ok=(v,g,u)=>u==='pct'?v>=g:v<=g;
const goal=(n)=>n.goaltxt?`<p class="goal"><b>City estimate:</b> ${esc(n.goaltxt)}</p>`:n.law?'<p class="goal"><b>Legal deadline:</b> all within 60 days.</p>':n.goal?`<p class="goal"><b>City target:</b> ${say(n.goal,n.unit)}. ${ok(n.v26,n.goal,n.unit)?'Met':'Missed'} in fiscal 2026.</p>`:n.g==='other'?'':'<p class="goal"><b>City target:</b> none published in the source.</p>';
const DAYS={calendar:'These are calendar days, weekends and holidays included.',work:'These are work days. Weekends and holidays are left out.',unstated:"The source doesn't say whether these are calendar days or work days. This page treats them as calendar days."};
const SK=['#8a5535','#e0ac86','#5c3622','#c58a5f','#f0c9a8','#74462c'],MIX=[0,1,2,0,3,1,5,0,4,2,1,6,0,2,1,3,5,0];
const CL=["#24407a","#1f5c4d","#5b3a7d","#191713","#1d6b8f","#3d4a2a","#6b2f5c"];
const person=(i,seed,c)=>`<svg class="${c}" viewBox="0 0 22 44" style="--s:${SK[(i*5+seed*3)%6]};${c?'':`color:${CL[(i*3+seed*2+(i/5|0))%7]}`}" aria-hidden="true">${c==='gone'?'<path d="M5.5 12Q11 10 16.500 12L17.500 28H15v15h-3.400V28h-1v15H7V28H4.500zM11 2a4 4 0 1 1 0 8 4 4 0 0 1 0-8z" fill="none" stroke="currentColor" stroke-width="1.200" stroke-dasharray="2.500 1.800"/>':`<use href="#p${MIX[(i*7+seed*5+(i/3|0))%MIX.length]}"/>`}</svg>`;
const dtrend=d=>{const c=d.pct?d.now-d.then:100*(d.now/d.then-1);return {d:Math.abs(c)<(d.pct?2:5)?'same':(c<0)===!!d.pct?'longer':'shorter'}};
const line=(n,f,seed)=>Array.from({length:n},(_,i)=>person(i,seed,f(i))).join('');
const was=d=>d.then==null?'':`${badge(dtrend(d),d.pct?'pct':'day')}${d.flag?'*':''} It was ${Math.round(d.then)}${d.pct?'%':''} in ${d.y}.`;
const since=d=>d.ytd&&Math.abs(d.ytd[1]/d.now-1)>.15?` Since July it has been ${Math.round(d.ytd[1])}${d.pct?'%':''}.`:'';
$('days').innerHTML=T.charts.days.slice().sort((a,b)=>b.now-a.now).map((d,s)=>{
  const now=Math.max(1,Math.round(d.now/7)),then=Math.max(1,Math.round(d.then/7));
  return `<a class="q" href="#${d.a}"><span class="l"><b>${esc(d.label)}</b><span>${Math.round(d.now)} days ${esc(d.span)}. ${was(d)}${since(d)}</span></span><span class="ppl">${line(Math.max(now,then),i=>i>=now?'gone':i>=then?'hot':'',s)}</span></a>`}).join('');
T.charts.shares.forEach(d=>d.pct=1);
$('shares').innerHTML=T.charts.shares.slice().sort((a,b)=>a.now-b.now).map((d,s)=>{const ok=Math.round(d.now/5);
  return `<a class="q" href="#${d.a}"><span class="l"><b>${esc(d.label)}</b><span>${Math.round(d.now)}% ${esc(d.span)}. ${was(d)}${since(d)}</span></span><span class="ppl">${line(20,i=>i>=ok?'hot':'',s+4)}</span></a>`}).join('');

// Twenty people split by how long they waited; the slowest group is red.
const split=(d,s)=>{let left=20;const k=d.parts.map(p=>Math.floor(p[0]/5));left-=k.reduce((a,b)=>a+b,0);
  d.parts.map((p,i)=>[p[0]/5-k[i],i]).sort((a,b)=>b[0]-a[0]).slice(0,left).forEach(x=>k[x[1]]++);let o=0;
  return `<a class="q" href="#${d.a.startsWith('sr-')?'small':d.a}"><span class="l"><b>${esc(d.label)}</b><span>${esc(d.end)}</span></span><span class="cl">${d.parts.map((p,i)=>{const h=i===d.parts.length-1?'hot':'',g=Array.from({length:k[i]},(_,j)=>person(o+j,s+9,h)).join('');o+=k[i];return `<span class="c ${h}"><span class="ppl">${g}</span><span class="cap"><b>${Math.round(p[0])}%</b> ${esc(p[1])}</span></span>`}).join('')}</span></a>`};
$('spread').innerHTML=T.charts.spread.map(split).join('');

/* ---------- small column chart, one bar a year ---------- */
function bars(c,name,days){
  const ys=M.years,pts=ys.map((y,i)=>({y,v:c.v[i]})),first=pts.findIndex(p=>p.v!=null);
  const show=pts.slice(first);
  const now=c.now,n=show.length+(now?1:0),W=310,H=124,top=34,bw=W/Math.max(n,6);
  const vals=show.filter(p=>p.v!=null).map(p=>p.v).concat(now?[now[1]]:[]),max=c.unit==='pct'?100:Math.max(...vals);
  const h=v=>(H-top)*v/max,short=v=>c.unit==='count'?(v>=1000?Math.round(v/1000)+'k':v):r1(v);
  const cap=(c.cap||{pct:'Percent on time',count:'Number',month:'Months',day:days==='calendar'?'Calendar days':'Days',bday:'Work days',min:'Minutes',hr:'Hours'}[c.unit])+' by fiscal year';
  const li=show.map(p=>p.v!=null).lastIndexOf(true),fi=show.findIndex(p=>p.v!=null);
  const label=(v,x,y)=>`<text class="v" x="${x}" y="${y}" text-anchor="middle">${short(v)}</text>`;
  let g=show.map((p,i)=>{const x=i*bw,m=x+bw/2,yy=`<text x="${m}" y="${H+16}" text-anchor="middle">’${String(p.y).slice(2)}</text>`;
    if(p.v==null)return yy;
    const tip=`${p.y}: ${say(p.v,c.unit)}`;
    const pre=c.base&&p.y<c.base?' pre':'';
    return `<g data-t="${tip}${pre?' (not comparable)':''}"><rect class="hit" x="${x}" y="0" width="${bw}" height="${H}"/><rect class="b${pre}${i===li?' last':''}" x="${x+2}" y="${H-h(p.v)}" width="${bw-4}" height="${Math.max(1,h(p.v))}"/><title>${tip}</title></g>${i===li||i===fi?label(p.v,m,H-h(p.v)-5):''}${yy}`}).join('');
  if(now){const x=show.length*bw,m=x+bw/2,tip=`July through ${month(now[0])}: ${say(now[1],c.unit)}`;
    const near=li>=0&&Math.abs(h(now[1])-h(show[li].v))<14;
    g+=`<g data-t="${tip}"><rect class="hit" x="${x}" y="0" width="${bw}" height="${H}"/><rect class="b ytd" x="${x+3}" y="${H-h(now[1])+1}" width="${bw-6}" height="${Math.max(1,h(now[1])-1)}"/><title>${tip}</title></g>${label(now[1],m,Math.min(H-h(now[1]),near?H-h(show[li].v)-13:1e9)-5)}<text x="${m}" y="${H+16}" text-anchor="middle">now</text>`}
  if(c.base&&c.base>show[0].y){const x=(c.base-show[0].y)*bw;g+=`<line class="brk" x1="${x}" x2="${x}" y1="14" y2="${H}"/><text class="brkt" x="${x>W/2?x-4:x+4}" y="11" text-anchor="${x>W/2?'end':'start'}">Not comparable before ${c.base}</text>`}
  const sum=show.filter(p=>p.v!=null).map(p=>`${p.y} ${say(p.v,c.unit)}`).join('; ');
  return `<figure class="ch"><figcaption data-c="${cap}">${cap}</figcaption><svg viewBox="0 0 ${W} ${H+20}" role="img" aria-label="${esc(name+', '+cap.toLowerCase()+': '+sum)}"><line x1="0" x2="${W}" y1="${H}" y2="${H}" stroke="var(--line)"/>${g}</svg></figure>`;
}
document.addEventListener('pointerover',e=>{const g=e.target.closest?.('.ch g');
  document.querySelectorAll('.ch figcaption[data-on]').forEach(f=>{f.textContent=f.dataset.c;f.removeAttribute('data-on')});
  if(g){const f=g.closest('.ch').querySelector('figcaption');f.textContent=g.dataset.t;f.dataset.on=1}});

/* ---------- big needs ---------- */
const GROUND={home:'#ffb3a1',income:'#a9dfb4',kids:'#a8d3f5',care:'#ffc27a',safe:'#d5c3f7',info:'#f6dd7a',build:'#f7bcd9',keep:'#d3e07c'};
// Which levels of government have a hand in the decision, and what each does.
const LV=[['city','City'],['state','State'],['fed','Federal']];
const chips=b=>LV.filter(([k])=>b[k].length).map(([k,t])=>`<i class="lv ${k}">${t}</i>`).join(' ');
const bylist=b=>`<div class="by"><b>Who decides</b>${LV.filter(([k])=>b[k].length).map(([k,t])=>`<div><i class="lv ${k}">${t}</i><span>${b[k].map(([n,r])=>esc(n)+(r?(n.includes(', ')&&!n.includes(' and ')?', ':' ')+esc(r):'')).map(x=>x+'.').join(' ')}</span></div>`).join('')}${b.city.length&&!b.state.length&&!b.fed.length?'<div class="alone">I found no state or federal agency with a part in this decision.</div>':''}</div>`;
const card=n=>`
<article class="need" id="${n.id}"><h3>${esc(n.name)}</h3><p class="who">${esc(n.who)}.</p>
<p class="val"><b>${esc(n.value)}</b> ${esc(n.vtext)}</p>${trendline(n.trend,n.unit,n.cmp)}${goal(n)}${n.days?`<p class="dd">${DAYS[n.days]}</p>`:''}<p class="eq">${esc(n.eq)}</p>${bylist(n.by)}${n.reach?`<p><b>Who else it reaches.</b> ${esc(n.reach)}</p>`:''}<p>${esc(n.body)}</p><p><b>How much it varies.</b> ${esc(n.vary)}</p>${n.chart?bars(n.chart,n.name,n.days):''}${fine(n.cmp,n.og,n.unit,n.id==='nycharepair'?' In its place are targets of 75% of repairs within 15 days and all within 60.':'')}
<details><summary>How it's counted, and sources</summary><p>${esc(n.clock)}</p>${n.note?`<p>${esc(n.note)}</p>`:''}<p>${n.src.map(([a,u])=>`<a href="${u}" target="_blank" rel="noopener">${esc(a)}</a>`).join('<br>')}</p></details></article>`;
// Builders and businesses wait first here. One person stands for a month, since these run long.
const buildlines=`<p class="how">Builders, shop owners and nonprofits wait in these lines first. Everyone else gets the result later: the apartment, the playground, the restaurant, the open sidewalk. Here each person stands for <b>one month</b>.</p>${T.charts.build.slice().sort((a,b)=>b.months-a.months).map((d,s)=>`<a class="q" href="#${d.a}"><span class="l"><b>${esc(d.label)}</b><span>${esc(d.say)} ${esc(d.span)}.</span></span><span class="ppl">${line(Math.round(d.months),()=>'',s+2)}</span></a>`).join('')}`;
const keeplines=`<p class="how">Getting a benefit is the first wait. Then there are renewals, reports and interviews, and missing one can end it. Each line is 20 cases. The ones in <i class="sw hot"></i> red ended over a missed step.</p>${T.charts.keep.map(split).join('')}`;
$('needs').innerHTML=M.groups.map(([k,t])=>`<section class="band grp" id="g-${k}" style="--bg:${GROUND[k]}"><div class="in"><h2>${t}</h2>${k==='build'?buildlines:k==='keep'?keeplines:''}<div class="g">${T.needs.filter(n=>n.g===k).map(card).join('')}</div></div></section>`).join('');
$('othercards').innerHTML=T.needs.filter(n=>n.g==='other').map(card).join('');

/* ---------- smaller waits ---------- */
$('smalllede').textContent='The rest of what the city reports, in one list. Select a name for its trend and how the city counts it.';
const i19=M.years.indexOf(2019),i26=M.years.indexOf(2026);
// 311 trend: time to close nine in 10 when both years are inside the follow-up window, else the share past 30 days.
function srtrend(s){if(s.odd)return {d:'none',txt:'The fiscal 2022 closing times look unreliable'};const o=s.old,big=c=>c>0?'longer':'shorter';
  if(s.p90!=null&&o.p90!=null&&s.p90<=150&&o.p90<=150){const c=o.p90?100*(s.p90/o.p90-1):s.p90?999:0;return {d:Math.abs(c)<5?'same':big(c),y:2022,txt:`${say(o.p90,'day')} in 2022`,ch:c}}
  const c=100*(s.over30-o.over30);return {d:Math.abs(c)<2?'same':big(c),y:2022,txt:`${Math.round(s.over30*100)}% took over 30 days, ${o.over30>.995&&o.over30<1?'over 99':Math.round(o.over30*100)}% in 2022`,ch:c}}
// 311: a complaint type whose volume more than doubled or fell by more than half may be recorded differently now.
const srcmp=s=>{if(s.odd)return null;const k=s.n/s.old.n;return k>=2||k<=.5?{level:'maybe',note:`The city logged ${s.n.toLocaleString('en-US')} of these complaints in fiscal 2026 and ${s.old.n.toLocaleString('en-US')} in fiscal 2022. With a change that large, 311 may be sorting complaints differently. I found no explanation from the city.`}:null};
const TABS={
 time:{t:'Waiting times',note:'Fiscal years run July through June. "Since July" covers July 2026 through the latest month posted. Change compares fiscal 2026 with 2019, or with the first year on record since. Under 5% counts as about the same. Work days leave out weekends and holidays; the calendar-day equivalent is in gray.',
  rows:T.waits.map(w=>({...w,cat:w.sec,a:w.v[i19],b:w.v[i26],c:w.ytd&&w.ytd[1],m:w.mult})),
  cols:[['label','Waiting for'],['b','2026','n'],['tr','Longer or shorter?'],['goal','City target','n hm'],['a','2019','n hm'],['c','Since July','n hm'],['days','Kind of days','hm'],['agency','Who decides','hm']]},
 share:{t:'Share done on time',note:'The percentage that met the target. Deadlines marked required are set by law. A change of less than two points counts as about the same.',
  rows:T.ontime.map(w=>({...w,unit:'pct',m:1,a:w.v[i19],b:w.v[i26],c:w.ytd&&w.ytd[1]})),
  cols:[['label','Waiting for'],['b','2026','n'],['tr','Better or worse?'],['goal','City target','n hm'],['std','Deadline','hm'],['a','2019','n hm'],['c','Since July','n hm'],['agency','Who decides','hm']]},
 sr:{t:'311 complaints',note:`Complaints made July 2025 through June 2026, followed to ${day(M.last311)}. Complaints still open count as longer than the figure shown. An agency can close a complaint without fixing the problem, and many end that way. Select one to see how they ended. All times are calendar days. The comparison is with complaints made July 2021 through June 2022, because the city's current 311 file starts in 2020. That year overlapped with the pandemic, so some services may have been slower than usual. It uses the time to close nine in 10, or the share taking more than 30 days where that time is past 150 days.`,
  rows:T.sr.map(s=>({...s,m:1,trend:srtrend(s),cmp:srcmp(s)})),
  cols:[['label','Waiting for'],['p90','Nine in 10 closed within','n'],['tr','Longer or shorter?'],['p50','Half closed within','n hm'],['open','Still open','n hm'],['n','Complaints','n hm'],['agency','Who decides','hm']]}};
const AG={DOT:'Department of Transportation',DSNY:'Department of Sanitation',DEP:'Department of Environmental Protection',DOHMH:'Department of Health and Mental Hygiene',DPR:'Parks Department'};
TABS.sr.rows.forEach(r=>r.agency=AG[r.agency]||r.agency);
let tab='time',sort=['b',-1],openRow=null;
const key=(r,k)=>k==='tr'?(r.trend.d==='none'?null:r.unit==='pct'?-r.trend.ch:r.trend.ch):k==='goal'?(r.goal?r.goal*r.m:null):['a','b','c'].includes(k)&&r[k]!=null?r[k]*r.m:(k==='p50'||k==='p90')&&r[k]==null?1e9:r[k];
function cell(r,k){
  if(k==='label')return `<button class="rowb" aria-expanded="${openRow===r.label}" data-r="${esc(r.label)}">${esc(r.label)}</button>${r.who?`<small>${esc(r.who)}</small>`:''}<small class="mb">${chips(r.by)} ${esc(r.by.city[0][0].replace(/^The /,''))}</small>`;
  if(k==='tr')return badge(r.trend,r.unit)+(r.cmp?'*':'')+`<small>${r.trend.txt?esc(r.trend.txt):r.trend.y?`${amt(r.trend,r.unit)} since ${r.trend.y}`:''}</small>`;
  if(k==='goal')return r.goal?`${say(r.goal,r.unit)}<small>${ok(r.b,r.goal,r.unit)?'Met':'<b class="miss">Missed</b>'}</small>`:'<small>None</small>';
  if(k==='days')return {calendar:'Calendar',work:'Work days',unstated:'Not stated'}[r.days]||'';
  if(k==='n')return r.n.toLocaleString('en-US');
  if(k==='open')return r.open>0&&r.open<.01?'Under 1%':Math.round(r.open*100)+'%';
  if(k==='p50'||k==='p90')return r[k]==null?'Still open':r[k]===0?'Under a day':say(r[k],'day');
  if('abc'.includes(k)&&k.length===1)return r[k]==null?'':(k==='a'&&r.cmp&&r.cmp.level==='break')?`${say(r[k],r.unit)}*<small>Not comparable</small>`:say(r[k],r.unit)+(r.unit==='bday'&&k==='b'?`<small>about ${Math.round(r[k]*1.4)} calendar days</small>`:'');
  if(k==='agency')return `${chips(r.by)}<small>${esc(r.by.city[0][0].replace(/^The /,''))}</small>`;
  return esc(r[k]);
}
function detail(r){
  if(tab==='sr')return bylist(r.by)+fine(r.cmp)+`<p>Of ${r.n.toLocaleString('en-US')} complaints, ${Math.round(r.over30*100)}% took longer than 30 days to close or were still open. How the closed ones ended: ${esc(r.end)}${r.odd?' No trend is shown because many fiscal 2022 complaints of this kind were recorded as closed at the moment they were made, or before it.':''}${r.bad?` Another ${r.bad} with a closing date before the opening date were left out.`:''}</p><p><a href="https://data.cityofnewyork.us/d/erm2-nwe9" target="_blank" rel="noopener">311 service requests, New York City Open Data</a></p>`;
  return `<div class="xg"><div>${bylist(r.by)}${fine(r.cmp,r.og,r.unit)}${r.note?`<p>${esc(r.note)}</p>`:''}${r.days?`<p>${DAYS[r.days]}</p>`:''}${r.trend.last?`<p>Against fiscal 2025: ${amt(r.trend.last,r.unit)}.</p>`:''}${r.defn?`<p><span style="color:var(--fg2)">The city's definition:</span> ${esc(r.defn)}</p>`:''}<p><span style="color:var(--fg2)">The city's title:</span> ${esc(r.title)}</p><p><a href="https://data.cityofnewyork.us/d/rbed-zzin" target="_blank" rel="noopener">Mayor's Management Report data</a>, indicator ${esc(r.id)}${r.page?`; printed fiscal 2026 report, page ${r.page}`:''}</p></div>${bars({unit:r.unit,v:r.v,now:r.ytd,base:r.cmp&&r.cmp.base},r.label,r.days)}</div>`;
}
function draw(){
  const t=TABS[tab],q=$('q').value.trim().toLowerCase(),cat=$('cat').value;
  $('tabs').innerHTML=Object.entries(TABS).map(([k,x])=>`<button data-t="${k}" class="${k===tab?'on':''}" aria-pressed="${k===tab}">${x.t} (${x.rows.length})</button>`).join('');
  $('cat').hidden=tab!=='time';$('tabnote').textContent=t.note;
  let rs=t.rows.filter(r=>(tab!=='time'||!cat||r.cat===cat)&&(!q||q.split(/\s+/).every(w=>[r.label,r.who,r.agency,r.title].join(' ').toLowerCase().includes(w))));
  rs.sort((x,y)=>{const a=key(x,sort[0]),b=key(y,sort[0]);if(a==null||b==null)return(a==null)-(b==null);return(typeof a==='string'?a.localeCompare(b):a-b)*sort[1]});
  $('tbl').innerHTML=`<thead><tr>${t.cols.map(([k,l,c])=>`<th class="${c||''}" ${k===sort[0]?`aria-sort="${sort[1]>0?'ascending':'descending'}"`:''}><button data-k="${k}">${l}${k===sort[0]?(sort[1]>0?' ↑':' ↓'):''}</button></th>`).join('')}</tr></thead><tbody>${rs.map(r=>`<tr>${t.cols.map(([k,,c])=>`<td class="${c||''}">${cell(r,k)}</td>`).join('')}</tr>${openRow===r.label?`<tr class="x"><td colspan="${matchMedia('(max-width:1020px)').matches?t.cols.filter(c=>!/hm/.test(c[2]||'')).length:t.cols.length}">${detail(r)}</td></tr>`:''}`).join('')||`<tr><td colspan="${t.cols.length}">Nothing matches. Try another word.</td></tr>`}</tbody>`;
}
$('cat').innerHTML='<option value="">Every subject</option>'+Object.entries(M.sections).filter(([k])=>T.waits.some(w=>w.sec===k)).map(([k,t])=>`<option value="${k}">${t}</option>`).join('');
$('tabs').onclick=e=>{const b=e.target.closest('button');if(!b)return;tab=b.dataset.t;openRow=null;sort=tab==='sr'?['open',-1]:tab==='share'?['b',1]:['b',-1];draw();$('tabs').querySelector('.on').focus()};
$('tbl').onclick=e=>{const b=e.target.closest('button');if(!b)return;
  if(b.dataset.k)sort=sort[0]===b.dataset.k?[sort[0],-sort[1]]:[b.dataset.k,['label','agency','std'].includes(b.dataset.k)?1:-1];
  else openRow=openRow===b.dataset.r?null:b.dataset.r;
  const sel=b.dataset.k?`[data-k="${b.dataset.k}"]`:`[data-r="${CSS.escape(b.dataset.r)}"]`;draw();$('tbl').querySelector(sel)?.focus({preventScroll:true})};
$('q').oninput=$('cat').onchange=()=>{openRow=null;draw()};
draw();

/* ---------- gaps, method ---------- */
const flagged=l=>{const seen=new Set(),a=[...T.needs,...T.waits,...T.ontime,...TABS.sr.rows].filter(x=>x.cmp&&x.cmp.level===l).map(x=>(x.name||x.label)).filter(x=>!seen.has(x)&&seen.add(x));return a.join('; ')};
$('nuancetext').innerHTML=T.nuance.map(([a,b,c])=>`<p><b>${esc(a)}.</b> ${esc(b)}${c?` <a href="${c[1]}" target="_blank" rel="noopener">${esc(c[0])}</a>`:''}</p>`).join('');
$('gaps').innerHTML=T.gaps.map(([a,b])=>`<p><b>${esc(a)}.</b> ${esc(b)}</p>`).join('');
$('methodtext').innerHTML=[
 `Most city waits come from the Mayor's Management Report, which agencies fill in themselves. The figures are on <a href="https://data.cityofnewyork.us/d/rbed-zzin">New York City Open Data</a>, and the annual number is the full fiscal year, July through June.`,
 `Each wait is marked longer, shorter or about the same by comparing fiscal 2026 with fiscal 2019, the last full year before the pandemic, or with the first year on record since. A change under 5% counts as about the same. For shares done on time, the line is two points.`,
 `An asterisk marks a wait where years may not be comparable. To find them, the notes in each year's report from fiscal 2019 through 2026 were searched for changes, and the figures printed in the 2019, 2021, 2023 and 2025 reports were checked against today's data. The city's fiscal 2019 definitions were also compared with today's for 24 agencies, where both listed the measure. The six agencies left out of that count, Children's Services, Education, Investigation, Parks, Sanitation and the School Construction Authority, were then checked the same way. Where the city changed what it counts, the trend starts over in the first comparable year: ${flagged('break')}. Where something else changed that could affect the comparison, the trend stays with a note: ${flagged('maybe')}. Where the count looks the same but the comparison is tricky for another reason, such as a trend that starts during the pandemic or one that would change with a different starting year, the fine print explains it: ${flagged('care')}. A change in how the city counts that it never wrote down wouldn't be caught this way.`,
 `Compare each wait with its own past. Comparing one wait with another is harder: some are averages and some are medians, some count work days, and each starts and stops at a different point. A figure since July covers only a few months, and some waits rise and fall with the seasons.`,
 `City targets are the fiscal 2026 targets in the same data. Agencies help set them, so meeting one isn't proof of good service.`,
 `Where the city's definition says calendar days or work days, this page repeats it. ${[...T.waits].filter(w=>w.days==='unstated').length} of the waits in the longer list don't say. Those are treated as calendar days. Work days are multiplied by 1.4 to compare them with calendar days, which ignores holidays.`,
 `Who decides lists the levels of government that decide a case, set rules the decision turns on or hear the appeal. It was written for this page from how each program works, and no agency has reviewed it. Laws that apply to every agency aren't listed.`,
 `State and federal waits come from the agencies that run them. Social Security, citizenship and veterans' figures are national averages, and the unemployment figure is for New York State. Federal fiscal years run October through September.`,
 `An average can sit far from what one person goes through. Where a source gives a median, the text says so. Most sources don't say how long the slowest cases take. Where one does, or where it can be worked out, the entry gives it.`,
 `The comparisons to school years, rent and paychecks are arithmetic on the published figure. The school year is 291 days, the first through last day for students in 2026-27, weekends and holidays included. A month is 30.4 days.`,
 `Each wait starts and stops at a different point. Some leave out the longest part, such as the search for an apartment or the months before an application is accepted. The note under each entry gives the start and stop.`,
 `Most measures count people who got an answer. People who gave up, were turned away or are still waiting are often missing.`,
 `Three waits in the longer list differ between the printed fiscal 2026 report and the live data: sewer backups (3.4 hours in print, 3.3 online), water restored after a main break (3 hours 54 minutes in print, 3 hours 56 minutes online) and leaks in city water pipes (9.8 days in print, 9 online). This page uses the live data.`,
 `The report labels several office waits as time to speak with a customer service agent. The definitions say they are in-person waits, so they are listed that way here.`,
 `Public records figures were worked out for this page from the city's log of requests. Each year's requests are followed to the latest date in the log, and those still open count as longer than the median.`,
 `Park project times were worked out for this page from the Parks Department's project tracker. Each project counts once, in the year its construction ended.`,
 `311 figures were worked out for this page from individual complaint records on <a href="https://data.cityofnewyork.us/d/erm2-nwe9">New York City Open Data</a>.`].map(p=>`<p>${p}</p>`).join('');
$('cautionbtn').onclick=e=>{const o=$('caution').classList.toggle('open');e.target.setAttribute('aria-expanded',o)};
if(location.hash)document.querySelector(location.hash)?.scrollIntoView();
