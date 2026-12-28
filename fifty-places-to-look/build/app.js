(function(){
'use strict';
var D=JSON.parse(document.getElementById('data').textContent),P=D.planets,NX=D.next,ALL=P.concat(NX);
var $=function(i){return document.getElementById(i)},el=function(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e};
var css=getComputedStyle(document.documentElement),tok=function(n){return css.getPropertyValue('--'+n).trim()};
var still=matchMedia('(prefers-reduced-motion:reduce)').matches;
var KEYS=['temp','rock','air','sure','reach'],
NAME={temp:'Starlight',rock:'Rock',air:'Air',sure:'Measurement',reach:'Reach'},
COL={temp:tok('light'),rock:tok('rock'),air:tok('air'),sure:tok('sure'),reach:tok('reach')},
BASE={temp:25,rock:25,air:20,sure:15,reach:15},W=Object.assign({},BASE),strict=false;
P.forEach(function(p,i){p.i=i;p.pub=i+1});NX.forEach(function(p,i){p.i=50+i;p.pub=51+i});
ALL.forEach(function(p){p.n=p.n.replace("'",'’')});var byId={};P.forEach(function(p){byId[p.id]=p});
var order=[],LINE=D.meta.X;
function airOf(p){return strict?Math.max(0,Math.min(1,1-Math.log(p.X)/Math.log(LINE['LTT 1445 A b']))):p.sc.air}
function part(p,k){return k=='air'?airOf(p):p.sc[k]}
function score(p){var s=0,w=0;KEYS.forEach(function(k){s+=W[k]*part(p,k);w+=W[k]});return w?s/w*100*p.dock:0}
function isPub(){return !strict&&KEYS.every(function(k){return W[k]==BASE[k]})}
function rerank(){
  ALL.forEach(function(p){p.s=score(p)});
  order=isPub()?ALL.slice().sort(function(a,b){return a.i-b.i}):ALL.slice().sort(function(a,b){return b.s-a.s||a.i-b.i});
  order.forEach(function(p,i){p.r=i+1});
}
function seq(){return ['start','chosen','tests'].concat(order.filter(function(p){return p.id}).map(function(p){return p.id}),['air','left-off','method'])}
var LABEL={start:'Start',chosen:'How they were chosen',tests:'The five tests',air:'Do they have air?','left-off':'Left off',method:'Method'};
function fmt(n){return n.toString().replace(/\B(?=(\d{3})+(?!\d))/g,',')}
function pct(s){return Math.round(s*100)+'%'}
function ly(d){return d<10?d.toFixed(1):fmt(Math.round(d))}

/* ---- opening: every sun at one scale ---- */
// Sparse, repeatable sky and a shared surface texture. No external image requests.
function skyTextures(){
  var c=el('canvas'),ctx=c.getContext('2d'),seed=71;
  function rand(){seed=seed*16807%2147483647;return seed/2147483647}
  function save(name){document.documentElement.style.setProperty(name,'url('+c.toDataURL()+')')}
  c.width=c.height=600;
  for(var i=0;i<240;i++){
    ctx.fillStyle='rgba(212,229,255,'+(.12+rand()*.48)+')';
    ctx.beginPath();ctx.arc(rand()*600,rand()*600,.3+rand()*.67,0,Math.PI*2);ctx.fill();
  }
  save('--stars');
  c.width=c.height=128;
  for(var j=0;j<128*128;j++){
    ctx.fillStyle=rand()>.5?'#fffee8':'#983500';ctx.globalAlpha=rand()*.12;ctx.fillRect(j%128,Math.floor(j/128),1,1);
  }
  save('--grain');
}
skyTextures();
var sunIntro=$('floorcap').innerHTML;
function resetSunCaption(){$('floorcap').innerHTML=sunIntro}
$('suns').addEventListener('mouseleave',resetSunCaption);
$('suns').addEventListener('focusout',resetSunCaption);
function drawSuns(){
  resetSunCaption();
  var box=$('suns'),w=innerWidth,h=box.clientHeight-48,cw=box.clientWidth-(w>760?96:32),gap=w>760?10:7,u;
  var profiles=order.filter(function(p){return p.id});
  var ws=profiles.map(function(p){return p.sun});
  var fill=1;function rowsH(u){var x=0,rh=0,t=0;[0].concat(ws).forEach(function(s,i){var d=i?s*u:u+138;if(x+d>cw){t+=rh+gap;x=0;rh=0}x+=d+gap;rh=Math.max(rh,i?d:u)});fill=x/cw;return t+rh}
  for(u=36;u>7;u-=.25)if(rowsH(u)<=Math.max(h,w>760?250:230)&&fill>.6)break;
  box.innerHTML='';
  var o=el('span','oursun','<i style="width:'+u+'px;height:'+u+'px"></i>Our Sun, from Earth');box.appendChild(o);
  profiles.forEach(function(p){
    var a=el('a');a.href='#'+p.id;a.style.cssText='width:'+p.sun*u+'px;height:'+p.sun*u+'px;background-color:'+p.col;
    a.setAttribute('aria-label','No. '+p.r+', '+p.n+': its sun looks '+p.sun.toFixed(1)+' times as wide as ours');
    var on=function(){$('floorcap').innerHTML='<b>No. '+p.r+', '+p.n+'.</b> '+p.tag+'. Its sun would look '+p.sun.toFixed(1)+' times as wide as ours. It is '+ly(p.d)+' light-years away.'};
    a.addEventListener('mouseenter',on);a.addEventListener('focus',on);box.appendChild(a)});
}

/* ---- bottom strip ---- */
function drawStrip(){
  var s=$('strip'),sum=P.reduce(function(t,p){return t+p.sun},0),u=innerWidth>760?Math.min(5.6,Math.max(3,(innerWidth-430-50*5)/sum)):5;s.innerHTML='';
  order.filter(function(p){return p.id}).forEach(function(p){
    var a=el('a'),d=Math.max(5,p.sun*u);a.href='#'+p.id;a.dataset.id=p.id;a.title='No. '+p.r+', '+p.n;a.setAttribute('aria-label',a.title);
    a.innerHTML='<i style="width:'+d+'px;height:'+d+'px;background:'+p.col+'"></i>';s.appendChild(a)});
}

/* ---- planet scenes ---- */
function shade(hex,k){return 'rgb('+[1,3,5].map(function(i){return Math.round(parseInt(hex.substr(i,2),16)*k)}).join(',')+')'}
var starEl=null;
function moon(deg){var r=deg/.52;
  return r>=1.15?r.toFixed(1)+' times as wide as our Moon':r>.88?'about as wide as our Moon':r>.62?'about three-quarters as wide as our Moon':r>.42?'about half as wide as our Moon':r>.29?'about a third as wide as our Moon':r>.21?'about a quarter as wide as our Moon':r>.08?'a small disc, about '+Math.round(r*100)+'% as wide as our Moon':'a bright dot'}
function short(p,s){return s}
function drawSky(p){
  var st=$('stage'),w=st.clientWidth,h=st.clientHeight,wide=innerWidth>760,u=(h-46)/5.45,D0=p.sun*u,cy=(h-28)/2+2;
  var capL=wide?w-Math.max(16,Math.min(48,w*.04))-w*0-300:w,cx=wide?Math.max(D0/2+40,Math.min(w*.2,230)):Math.max(D0/2+18,w*.27);
  if(!starEl){st.innerHTML='';starEl=el('div','disc star');st.appendChild(starEl)}
  [].slice.call(st.children).forEach(function(c){if(c!==starEl)c.remove()});
  starEl.style.cssText='left:'+cx+'px;top:'+cy+'px;width:'+D0+'px;height:'+D0+'px;background-color:'+p.col;
  function lab(x,t){var l=el('span','lab',t);l.style.left=x+'px';st.appendChild(l)}
  lab(cx,'Its sun');
  var ox=wide?capL-90:w-52,o=el('div','disc ours');o.style.cssText='left:'+ox+'px;top:'+cy+'px;width:'+u+'px;height:'+u+'px';st.appendChild(o);lab(ox,wide?'Our Sun, from Earth':'Our Sun');
  var x=cx+D0/2+(wide?44:20),end=ox-(wide?85:42),shown=[];
  p.sib.slice(0,3).forEach(function(s){var d=Math.max(2.5,s[1]/.533*u),slot=Math.max(d,wide?52:44);
    if(x+slot>end)return;var c=el('div','disc sib');c.style.cssText='left:'+(x+slot/2)+'px;top:'+cy+'px;width:'+d+'px;height:'+d+'px'+(d<5?';background:'+tok('fg2'):'');
    st.appendChild(c);lab(x+slot/2,'Planet '+s[0]);x+=slot+(wide?26:10);shown.push(s)});
  var t='A calculated view from the ground. The sun would look '+(Math.abs(p.sun-1)<.05?'about as wide as ours':p.sun.toFixed(1)+' times as wide as ours')+' and '+(p.lock?'would probably hang in one spot, because one side of the planet always faces it.':'would probably rise and set.');
  if(p.sib.length)t+=' At its closest, planet\u00a0'+p.sib[0][0]+' would be '+moon(p.sib[0][1])+'.';
  $('skycap').textContent=t;
}
function times(v){return Math.abs(v-1)<.005?'the same as Earth’s':v+' times Earth’s'}
function facts(p){
  var f=[],R=+p.R.toFixed(2),M=Math.round((p.M+1e-9)*100)/100;
  f.push(['Light',pct(p.S)+' of Earth’s']);
  f.push(['Width',p.Rm?times(R)+', measured':(Math.abs(p.R-1)<.05?'about the same as Earth’s':'about '+(+p.R.toFixed(1))+' times Earth’s')+', estimated from its mass']);
  f.push(['Mass',p.mt||(p.mk=='mass'?times(M)+', measured':p.mk=='min'?'at least '+times(M):p.mk=='max'?'under '+times(M):'about '+(+p.M.toFixed(1))+' times Earth’s, estimated from its width')]);
  f.push(['Year',(p.P<20?p.P.toFixed(1):Math.round(p.P))+' days']);
  f.push(['Place',ly(p.d)+' light-years away, in '+p.con]);
  f.push(['Star',(p.T<3900?'Red dwarf':'Orange dwarf')+', '+fmt(Math.round(((p.T-273.15)*1.8+32)/100)*100)+'°F (Sun: 9,900°F)']);
  if(p.age)f.push(['Age','About '+p.age.toFixed(1)+' billion years, by <a href="'+p.ageRef[1]+'">'+p.ageRef[0]+'</a>']);
  f.push(['Found',p.yr+', '+(p.met=='Transit'&&p.tr?'when it crossed its star':p.met=='Transit'?'by its pull on sibling planets':'by its pull on its star')]);
  var c=[];if(p.bohl)c.push('<a href="https://arxiv.org/abs/2501.14054">Cornell</a>');if(p.hwc)c.push('<a href="https://phl.upr.edu/hwc">Arecibo</a>');
  f.push(['Listed by',c.length?c.join(' and '):'Neither Cornell nor Arecibo']);
  var seen={},r=[];[p.disc,p.refS,p.refR,p.refM].forEach(function(x){if(x&&/^http/.test(x[1])&&!seen[x[1]]){seen[x[1]]=1;r.push('<a href="'+x[1]+'">'+x[0]+'</a>')}});
  f.push(['Data',r.join(', ')+', via <a href="https://exoplanetarchive.ipac.caltech.edu/overview/'+encodeURIComponent(p.n.replace('’',"'"))+'">NASA</a>']);
  return f.map(function(x){x[1]=x[1].charAt(0).toUpperCase()+x[1].slice(1);return '<dt>'+x[0]+'</dt><dd>'+x[1]+'</dd>'}).join('');
}
function showPlanet(p){
  drawSky(p);
  $('ground').style.backgroundColor=shade(p.col,.76+.24*Math.max(0,Math.min(1,(p.S-.25)/1.1)));
  $('prank').innerHTML='No. '+p.r+' of '+(isPub()?P.length:ALL.length)+', with '+p.s.toFixed(1)+' points'+
    (isPub()?'':' (<a href="#tests">published rank '+p.pub+'</a>)');
  $('pname').textContent=p.n;$('ptag').textContent=p.tag;$('pwhy').innerHTML=p.why;$('pdoubt').innerHTML=p.doubt;
  $('ptests').innerHTML=KEYS.map(function(k){var v=part(p,k);return '<tr><td>'+NAME[k]+'</td><td><i><b style="width:'+(v*100)+'%"></b></i></td><td>'+Math.round(v*W[k])+' of '+W[k]+'</td></tr>'}).join('');
  $('pcut').textContent=p.dock<1?'Total cut by '+Math.round((1-p.dock)*100)+'% for doubt that it exists.':'';
  $('pfacts').innerHTML=facts(p);
}

/* ---- how they were chosen ---- */
var bin=atob(D.dots.b),DOTS=[],box=D.dots.box,q=0,m=D.meta;
P.forEach(function(p){[p.ageRef,p.disc,p.refS,p.refR,p.refM].forEach(function(x){if(x&&x[0])x[0]=x[0].replace(' & ',' and ').replace(' &amp; ',' and ')})});
D.dots.n.forEach(function(n,k){for(var i=0;i<n;i++,q+=3){var a=bin.charCodeAt(q),b=bin.charCodeAt(q+1),c=bin.charCodeAt(q+2);
  DOTS.push([box[0]+(a<<4|b>>4)/4095*(box[1]-box[0]),box[2]+((b&15)<<8|c)/4095*(box[3]-box[2]),k,i])}});
var STEPS=[
 ['All known planets','NASA listed '+fmt(m.total)+' planets around other stars on Dec. 24, 2026. The '+fmt(m.plotted)+' with a known or estimated size and amount of starlight are plotted here. Most are far hotter than Earth, because planets that hug their stars are the easiest to find.'],
 ['Small enough','A planet passes if it is at most twice as wide as Earth or, if its width hasn’t been measured, at most five times as heavy. Bigger planets tend to be wrapped in deep gas. That leaves '+fmt(m.small)+'.'],
 ['The right light','A planet passes if its light falls between the amounts that Venus got when it may last have had oceans and that Mars got when rivers ran there, <a href="https://arxiv.org/abs/1404.5292">adjusted for the color of the star</a>, plus a 15% margin. That leaves '+ALL.length+'.'],
 ['The top 50','Five tests rank those '+ALL.length+', and the top 50 make the list. Each dot is drawn in the color of the planet’s sun. Hover over one or tap it for its name.']];
var step=0,view=null,anim=0,V0=[-3,4.6,-.55,1.5],V1=[-.85,.45,-.2,.36];
function drawScatter(){
  var c=$('scatter'),w=c.parentNode.clientWidth,h=Math.max(300,Math.min(560,innerHeight-(innerWidth>760?356:446)));if(!w)return;
  var dpr=Math.min(2,devicePixelRatio||1);c.style.height=h+'px';c.width=w*dpr;c.height=h*dpr;
  var g=c.getContext('2d');g.scale(dpr,dpr);var v=view||(view=(step>1?V1:V0).slice());
  var L=innerWidth>760?46:44,B=44,T=8,Rr=10,X=function(x){return L+(v[1]-x)/(v[1]-v[0])*(w-L-Rr)},Y=function(y){return h-B-(y-v[2])/(v[3]-v[2])*(h-B-T)};
  c._X=X;c._Y=Y;
  g.font='13px "Helvetica Neue",Helvetica,Arial,sans-serif';g.textBaseline='middle';
  var fg2=tok('fg2');
  var zoom=v[1]-v[0]<3,xt=zoom?[.2,.3,.5,.75,1,1.5,2]:[.01,.1,1,10,100,1000,10000],yt=zoom?[.75,1,1.25,1.5,2]:[.5,1,2,5,10,20];
  g.strokeStyle='rgba(255,255,255,.11)';g.lineWidth=1;g.fillStyle=fg2;g.textAlign='center';
  xt.forEach(function(t){var x=X(Math.log10(t));if(x<L-1||x>w-Rr+1)return;g.beginPath();g.moveTo(x,T+18);g.lineTo(x,h-B);g.stroke();g.fillText(t<1?pct(t):fmt(t)+'×',Math.min(w-24,Math.max(L+14,x)),h-B+13)});
  g.textAlign='right';yt.forEach(function(t){var y=Y(Math.log10(t));if(y<T+18||y>h-B)return;g.beginPath();g.moveTo(L,y);g.lineTo(w-Rr,y);g.stroke();g.fillText(t+'×',L-7,y)});
  g.textAlign='left';g.fillText(innerWidth>760?'← More starlight, compared with Earth':'← More starlight than Earth',L,h-9);g.textAlign='right';g.fillText('Less →',w-Rr,h-9);g.textAlign='left';g.fillText('Width, compared with Earth',L,T+6);
  g.save();g.beginPath();g.rect(L,T+18,w-L-Rr,h-B-T-18);g.clip();
  var need=[0,1,2,3][step];
  DOTS.forEach(function(d){var keep=d[2]>=need,x=X(d[0]),y=Y(d[1]);
    if(d[2]==3){var p=P[d[3]];g.globalAlpha=1;g.fillStyle=step<2?'#f2f3ef':p.col;var r=step<1?1.8:step<2?2.2:zoom?6.5:3;g.beginPath();g.arc(x,y,r,0,7);g.fill();if(zoom){g.strokeStyle=tok('bg');g.lineWidth=1.5;g.stroke()}return}
    if(!keep&&step>1)return;
    g.globalAlpha=keep?(step==0?.5:.8):.13;g.fillStyle=step==2&&keep?'#7e857d':'#f2f3ef';g.beginPath();g.arc(x,y,zoom&&keep?5:step==0?1.5:1.8,0,7);g.fill()});
  g.globalAlpha=1;
  [['Venus',1.911,.95],['Earth',1,1],['Mars',.431,.532],['Jupiter',.037,11.2]].forEach(function(s){var x=X(Math.log10(s[1])),y=Y(Math.log10(s[2]));if(y>h-B-4||y<T||x>w-Rr||x<L)return;
    g.strokeStyle=tok('sun');g.lineWidth=2;g.beginPath();g.arc(x,y,zoom?9:5.5,0,7);g.stroke();g.fillStyle=tok('sun');var lf=s[0]=='Venus',o=zoom?14:9,lx=x+(lf?-o:o),ly=y;g.textAlign=lf?'right':'left';if(lf&&x-o-40<L){g.textAlign='center';lx=x;ly=y+20}g.lineWidth=4;g.lineJoin='round';g.strokeStyle=tok('bg');g.strokeText(s[0],lx,ly);g.fillText(s[0],lx,ly)});
  g.restore();
}
function goStep(i){
  step=i;[].forEach.call($('steps').children,function(b,j){b.setAttribute('aria-pressed',j==i)});$('stepcap').innerHTML=STEPS[i][1];$('tip').style.display='none';
  var to=(i>1?V1:V0),from=(view||V0).slice(),t0=performance.now();cancelAnimationFrame(anim);
  if(still||from.every(function(a,k){return Math.abs(a-to[k])<1e-6})){view=to.slice();drawScatter();return}
  (function f(now){var t=Math.min(1,(now-t0)/900),e=t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;view=from.map(function(a,k){return a+(to[k]-a)*e});drawScatter();if(t<1)anim=requestAnimationFrame(f)})(t0);
}
STEPS.forEach(function(s,i){var b=el('button','btn',s[0]);b.onclick=function(){goStep(i)};$('steps').appendChild(b)});
function hit(e){var c=$('scatter'),r=c.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,best=null,bd=18;if(!c._X)return null;
  DOTS.forEach(function(d){if(d[2]<3)return;var a=Math.hypot(c._X(d[0])-x,c._Y(d[1])-y);if(a<bd){bd=a;best=d}});return best}
function tipAt(t,wrap,x,y,h){t.innerHTML=h;t.style.display='block';var w=wrap.clientWidth;t.style.left=Math.max(0,Math.min(w-t.offsetWidth,x-t.offsetWidth/2))+'px';t.style.top=(y-t.offsetHeight-12)+'px'}
$('scatter').addEventListener('pointermove',function(e){var d=hit(e),c=$('scatter');if(!d){$('tip').style.display='none';c.style.cursor='';return}var p=P[d[3]];c.style.cursor='pointer';tipAt($('tip'),c.parentNode,c._X(d[0]),c._Y(d[1]),'No. '+p.r+', '+p.n)});
$('scatter').addEventListener('pointerleave',function(){$('tip').style.display='none'});
$('scatter').addEventListener('click',function(e){var d=hit(e);if(!d)return;if(matchMedia('(hover:none)').matches&&$('tip').dataset.p!=d[3]){$('tip').dataset.p=d[3];tipAt($('tip'),this.parentNode,this._X(d[0]),this._Y(d[1]),'No. '+P[d[3]].r+', '+P[d[3]].n);return}location.hash=P[d[3]].id});

/* ---- tests ---- */
var EXPL={temp:'Full marks if the planet gets an amount of light at which <a href="https://arxiv.org/abs/1404.5292">standard climate models</a> allow lasting oceans.',
rock:'How likely it is to be solid, from its width, its mass or both. <a href="https://arxiv.org/abs/1407.4457">Most planets wider than 1.6 Earths</a> aren’t rocky.',
air:'Gravity against <a href="#air">the air-stripping light</a> from its star. Zero means no better off than TRAPPIST-1 c, where Webb found no thick air.',
sure:'Full marks if both width and mass have been measured. Only six of the 50 qualify.',
reach:'How close it is. Planets beyond about 1,000 light-years get nothing, because nobody can check them soon.'};
KEYS.forEach(function(k){var d=el('div','test','<div class="h"><i style="background:'+COL[k]+'"></i><h3><label for="w-'+k+'">'+NAME[k]+'</label></h3><output id="o-'+k+'"></output></div><p>'+EXPL[k]+'</p><input type="range" id="w-'+k+'" min="0" max="50" step="5" style="--c:'+COL[k]+'">');
  $('sliders').appendChild(d);d.querySelector('input').addEventListener('input',function(){W[k]=+this.value;
    var empty=KEYS.every(function(key){return !W[key]});
    if(empty)W[k]=+this.step;
    update();
    if(empty)$('rankstatus').textContent='Keep at least one test above zero.'})});
var PRE=[['As published',BASE,false,'The order used in this presentation.'],
['Ignore air',Object.assign({},BASE,{air:0}),false,'If red dwarfs don’t strip their planets as badly as feared, the small planets of the nearest red dwarfs move up.'],
['Double the air test',Object.assign({},BASE,{air:40}),false,'Heavier planets and those of warmer stars move up.'],
['Stricter air test',BASE,true,'This sets the air test’s zero at LTT 1445 A b, a hot planet found to have no substantial air, instead of TRAPPIST-1 c.'],
['Ignore distance',Object.assign({},BASE,{reach:0}),false,'Far-off planets of orange stars move up. They may be better homes, but nobody can check them soon.'],
['Equal weights',{temp:20,rock:20,air:20,sure:20,reach:20},false,'Every test counts for 20 points.']];
PRE.forEach(function(p){var b=el('button','btn',p[0]);b.onclick=function(){W=Object.assign({},p[1]);strict=p[2];update()};$('presets').appendChild(b)});
var RH=25,cutEl;
var online=/^https?:$/.test(location.protocol);
function readWeights(){
  var raw=new URL(location.href).searchParams.get('weights')||'';
  W=Object.assign({},BASE);strict=false;
  var parts=raw.split('-'),flag=parts.pop();
  if(parts.length!==KEYS.length||!/^([01])$/.test(flag))return;
  var valid=parts.every(function(v){return /^\d{1,2}$/.test(v)&&+v<=50&&+v%5===0});
  if(!valid||!parts.some(Number))return;
  KEYS.forEach(function(k,i){W[k]=+parts[i]});strict=flag==='1';
}
function rankURL(clean){
  var url=new URL(location.href);
  if(clean)url.search='';
  if(isPub())url.searchParams.delete('weights');
  else url.searchParams.set('weights',KEYS.map(function(k){return W[k]}).concat(+strict).join('-'));
  return url;
}
function changes(){
  var box=$('changes');box.textContent='';
  if(isPub())return;
  var entered=order.filter(function(p){return p.r<=P.length&&p.pub>P.length});
  if(!entered.length){box.textContent='The same 50 planets make the cut.';return}
  function line(label,planets){
    var row=el('p');
    row.appendChild(el('strong','',label+' '));
    planets.forEach(function(p,i){
      var item=el('span');
      item.textContent=p.n+' ('+p.pub+' → '+p.r+')'+(i<planets.length-1?',':'');
      row.appendChild(item);row.appendChild(document.createTextNode(' '));
    });
    box.appendChild(row);
  }
  line('Into the top 50',entered);
  line('Out of the top 50',order.filter(function(p){return p.r>P.length&&p.pub<=P.length}));
}
if(!online)$('copyrank').textContent='Copy top 10';
$('copyrank').onclick=async function(){
  var url=rankURL(true);url.hash='tests';
  var text=online?url.href:['Fifty places to look for life',KEYS.map(function(k){return NAME[k]+' '+W[k]}).join(', ')+(strict?' (stricter air test)':'')]
    .concat(order.slice(0,10).map(function(p){return p.r+'. '+p.n+' ('+p.s.toFixed(1)+')'})).join('\n');
  var field=$('manualcopy');field.hidden=true;
  try{
    await navigator.clipboard.writeText(text);
    $('rankstatus').textContent=online?'Link copied.':'Top 10 copied.';
  }catch(e){
    field.hidden=false;field.value=text;field.focus();field.select();
    $('rankstatus').textContent='Copy the selected text below.';
  }
};
$('downloadrank').onclick=function(){
  var rows=[['rank','planet','score','published_rank','places_gained','air_test','doubt_multiplier']
    .concat(KEYS.map(function(k){return NAME[k].toLowerCase()+'_weight'}))];
  order.forEach(function(p){
    rows.push([p.r,'"'+p.n.replace(/"/g,'""')+'"',p.s.toFixed(1),p.pub,p.pub-p.r,strict?'strict':'standard',p.dock]
      .concat(KEYS.map(function(k){return W[k]})));
  });
  var csv=rows.map(function(row){return row.join(',')}).join('\r\n')+'\r\n';
  var a=el('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
  a.download='fifty-places-'+(isPub()?'published':'custom')+'.csv';a.click();
  setTimeout(function(){URL.revokeObjectURL(a.href)},30000);
};

function buildList(){var L=$('list');ALL.forEach(function(p){var li=el('li');li.innerHTML='<span class="n"></span>'+(p.id?'<a href="#'+p.id+'">'+p.n+'</a>':'<span>'+p.n+'</span>')+'<span class="stack">'+KEYS.map(function(k){return '<b style="background:'+COL[k]+'"></b>'}).join('')+'</span><span class="s"></span><span class="m"></span>';p.li=li;L.appendChild(li)});
  cutEl=el('li','cutline','');cutEl.style.cssText='display:block;height:'+RH+'px;padding-top:5px';cutEl.textContent='Below the top 50';L.appendChild(cutEl);L.style.height=((ALL.length+1)*RH+4)+'px';cutEl.style.transform='translateY('+50*RH+'px)'}
function update(){
  rerank();var tot=KEYS.reduce(function(a,k){return a+W[k]},0)||1,pub=isPub();
  KEYS.forEach(function(k){$('w-'+k).value=W[k];$('o-'+k).textContent=W[k]+(W[k]==1?' point':' points')});
  var cap='Your own weights. The total is scaled to 100 points.'+(strict?' The stricter air test applies.':'');
  [].forEach.call($('presets').children,function(b,i){var p=PRE[i],on=strict==p[2]&&KEYS.every(function(k){return W[k]==p[1][k]});b.setAttribute('aria-pressed',on);if(on)cap=p[3]});
  if(!pub){var o=order.slice(0,3).map(function(p){return p.n});cap+=' The top three are now '+o[0]+', '+o[1]+' and '+o[2]+'.'}
  $('presetcap').textContent=cap;
  $('rankstatus').textContent='';$('manualcopy').hidden=true;
  changes();
  ALL.forEach(function(p){var li=p.li,y=(p.r-1+(p.r>50?1:0))*RH,c=li.children;li.style.transform='translateY('+y+'px)';li.className=p.r>50?'miss':'';
    c[0].textContent=p.r;c[3].textContent=p.s.toFixed(1);var mv=p.pub-p.r;c[4].textContent=pub||!mv?'':(mv>0?'↑':'↓')+Math.abs(mv);
    KEYS.forEach(function(k,j){c[2].children[j].style.width=(W[k]*part(p,k)/tot*100*p.dock)+'%'})});
  drawStrip();
  if(cur==='tests')updateNav(cur);
}

/* ---- air plot ---- */
function drawAir(){
  var s=$('airplot'),w=s.parentNode.clientWidth;if(!w)return;var wide=w>620,r=wide?7:5.5,x0=Math.log10(.06),x1=Math.log10(600),pad=wide?14:8,X=function(v){return pad+(Math.log10(v)-x0)/(x1-x0)*(w-2*pad)};
  var marks=[['Earth',1],['Venus',LINE.Venus],['Mars',LINE.Mars],['LTT 1445 A b',LINE['LTT 1445 A b']],['TRAPPIST-1 c',LINE['TRAPPIST-1 c']],['TRAPPIST-1 b',LINE['TRAPPIST-1 b']]];
  var rowsX=[],o='',tx='',lh=19;
  marks.forEach(function(m){var x=X(m[1]),tw=m[0].length*6.9+10,left=x+tw>w?x-tw:x,k=0;while(rowsX[k]!=null&&rowsX[k]>left-4)k++;rowsX[k]=left+tw;m[2]=k;m[3]=left<x-1});
  var top=rowsX.length*lh+10,H,pts=P.map(function(p){return {p:p,x:X(Math.max(.07,p.X))}}).sort(function(a,b){return a.x-b.x}),done=[],mx=0;
  pts.forEach(function(a){for(var k=0;;k++){var y=(k%2?1:-1)*Math.ceil(k/2)*(r*2+1.5)*.5;if(done.every(function(b){return Math.hypot(b.x-a.x,b.y-y)>=r*2+1})){a.y=y;break}}done.push(a);mx=Math.max(mx,Math.abs(a.y))});
  var mid=top+mx+r+12,bot=mid+mx+r+12;H=bot+44;
  marks.forEach(function(m){var x=X(m[1]),ty=12+m[2]*lh,sol=['Earth','Venus','Mars'].indexOf(m[0])>=0,c=sol?tok('sun'):tok('fg');
    o+='<line x1="'+x+'" x2="'+x+'" y1="'+(ty-9)+'" y2="'+bot+'" stroke="'+c+'" stroke-width="1.25"'+(sol?'':' stroke-dasharray="4 3"')+'/>';tx+='<text x="'+(m[3]?x-5:x+5)+'" y="'+ty+'" text-anchor="'+(m[3]?'end':'start')+'" style="fill:'+c+'">'+m[0]+'</text>'});
  o+=tx+'<line x1="'+pad+'" x2="'+(w-pad)+'" y1="'+bot+'" y2="'+bot+'" stroke="'+tok('line')+'"/>';
  [.1,1,10,100].forEach(function(t){o+='<text x="'+X(t)+'" y="'+(bot+17)+'" text-anchor="middle">'+(t<1?'a tenth':t==1?'Earth’s dose':t+'×')+'</text>'});
  o+='<text x="'+pad+'" y="'+(bot+38)+'">← Better odds of keeping air</text><text x="'+(w-pad)+'" y="'+(bot+38)+'" text-anchor="end">Worse →</text>';
  pts.forEach(function(a){o+='<circle class="d" data-i="'+a.p.i+'" cx="'+a.x+'" cy="'+(mid+a.y)+'" r="'+r+'" fill="'+a.p.col+'" stroke="'+tok('bg')+'"/>'});
  s.setAttribute('viewBox','0 0 '+w+' '+H);s.style.height=H+'px';s.innerHTML=o;
  $('aircap').innerHTML=P.filter(function(p){return p.X<LINE.Mars}).length+' of the 50 take a lower dose than Mars, which has thin air. Solid lines are planets in our solar system. Dashed lines are hot planets of red dwarfs where Webb found no thick atmosphere. Masses are estimated for planets that haven’t been weighed.';
}
$('airplot').addEventListener('pointerover',function(e){var i=e.target.dataset&&e.target.dataset.i;if(i==null){$('airtip').style.display='none';return}var p=P[i];tipAt($('airtip'),this.parentNode,+e.target.getAttribute('cx'),+e.target.getAttribute('cy')+10,p.n+': '+(p.X<1?p.X.toFixed(1):p.X<10?p.X.toFixed(1):Math.round(p.X))+' times Earth’s dose')});
$('airplot').addEventListener('pointerleave',function(){$('airtip').style.display='none'});
$('airplot').addEventListener('click',function(e){var i=e.target.dataset&&e.target.dataset.i;if(i!=null&&!matchMedia('(hover:none)').matches)location.hash=P[i].id});

/* ---- index ---- */
var F=[['All 50',function(){return 1},'In rank order.'],
['Cross their stars',function(p){return p.tr},'These pass in front of their stars as seen from Earth, which is how Webb looks for air on small, cool planets.'],
['Within 25 light-years',function(p){return p.d<=25},'These are the likeliest targets for the giant telescopes now being built.'],
['Size and mass measured',function(p){return p.sc.sure==1},'These have a known density, the best clue to what a planet is made of.'],
['Orange stars',function(p){return p.T>=3900},'These stars are warmer than red dwarfs, and all of their planets on this list are more than 900 light-years away.']],fi=0;
function drawIdx(){[].forEach.call($('filters').children,function(b,j){b.setAttribute('aria-pressed',j==fi)});
  var L=order.filter(function(p){return p.id&&F[fi][1](p)});$('filtercap').textContent=(fi?L.length+' of the 50. ':'')+F[fi][2];
  $('idxlist').innerHTML=L.map(function(p){var d=p.sun*6;return '<li><a href="#'+p.id+'"><span class="n">'+p.r+'</span><i style="width:'+d+'px;height:'+d+'px;background:'+p.col+'"></i><div><b>'+p.n+'</b><span>'+p.tag+'</span></div></a></li>'}).join('')}
F.forEach(function(f,i){var b=el('button','btn',f[0]);b.onclick=function(){fi=i;drawIdx()};$('filters').appendChild(b)});
var dlg=$('idx');
function openIdx(e){if(e)e.preventDefault();drawIdx();if(dlg.showModal)dlg.showModal();else dlg.setAttribute('open','')}
$('openidx').addEventListener('click',openIdx);$('closeidx').onclick=function(){dlg.close()};
dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close();if(e.target.closest&&e.target.closest('a'))dlg.close()});

/* ---- moving between scenes ---- */
var cur=null;
function route(first){
  var h=location.hash.slice(1)||'start';if(h=='index'){history.replaceState(null,'','#'+(cur||'start'));openIdx();return}
  if(!byId[h]&&!LABEL[h])h='start';
  var p=byId[h],id=p?'planet':h,was=cur;cur=h;
  [].forEach.call(document.querySelectorAll('.scene'),function(s){s.classList.toggle('on',s.id=='s-'+id)});
  [].forEach.call(document.querySelectorAll('.top nav a'),function(a){var on=a.getAttribute('href')=='#'+h;if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  document.title=(p?p.n+' | ':h=='start'?'':LABEL[h]+' | ')+'Fifty places to look for life';
  document.body.classList.toggle('opening',h=='start');if(p)showPlanet(p);if(h=='start')drawSuns();if(h=='chosen')goStep(step);if(h=='air')drawAir();
  updateNav(h);
  mark(h);
  if(!first){scrollTo(0,0);var hd=document.querySelector('.scene.on h2');if(hd)hd.focus({preventScroll:true})}
}
function updateNav(h){
  var s=seq(),i=s.indexOf(h),nm=function(x){return byId[x]?byId[x].n:LABEL[x]};
  $('prev').disabled=i<=0;$('next').disabled=i>=s.length-1;
  $('prev').firstElementChild.textContent=i>0?' '+nm(s[i-1]):'';$('next').firstElementChild.textContent=i<s.length-1?nm(s[i+1])+' ':'';
  $('prev').setAttribute('aria-label','Previous: '+(i>0?nm(s[i-1]):''));$('next').setAttribute('aria-label','Next: '+(i<s.length-1?nm(s[i+1]):''));
}
function mark(h){[].forEach.call($('strip').children,function(a){var on=a.dataset.id==h;if(on){a.setAttribute('aria-current','page');var st=$('strip');st.scrollLeft=a.offsetLeft-st.offsetLeft-st.clientWidth/2+a.offsetWidth/2}else a.removeAttribute('aria-current')})}
function go(d){var s=seq(),i=s.indexOf(cur)+d;if(i>=0&&i<s.length)location.hash=s[i]}
$('prev').onclick=function(){go(-1)};$('next').onclick=function(){go(1)};
addEventListener('keydown',function(e){if(dlg.open||e.altKey||e.ctrlKey||e.metaKey||/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName))return;if(e.key=='ArrowRight'||e.key=='PageDown'&&0)go(1);if(e.key=='ArrowLeft')go(-1)});
addEventListener('hashchange',function(){route()});
var rz;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){drawStrip();mark(cur);if(byId[cur])drawSky(byId[cur]);if(cur=='start')drawSuns();if(cur=='chosen')drawScatter();if(cur=='air')drawAir()},120)});
if(online){
  function saveWeights(){history.replaceState(history.state,'',rankURL())}
  $('sliders').addEventListener('change',saveWeights);
  $('presets').addEventListener('click',saveWeights);
  addEventListener('popstate',function(){
    var before=rankURL().href;
    readWeights();
    if(before!==rankURL().href){update();route(true)}
  });
  readWeights();
}
buildList();update();route(true);
})();
