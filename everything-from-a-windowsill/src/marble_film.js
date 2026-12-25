// schedule, camera, labels. All positions are metres of model New York: (u uptown, v crosstown east, z up), window at the origin.
const FPS=24,END=160;
const CUE=[1.6,8.64,14.09,19.99,30.29,37.65,45.68,54.3,59.78,67.21,78.64,82.7,91.04,97.51,104.11,112.44,120.2,128.55,137.14,145.46,149.83];
const TOP=-.205,SV=-.236,rE=.0075,E0=[.25,SV,TOP+rE];
const P3=(u,v,z)=>uv2(u,v,z),vd=(a,b,c)=>nrm(uv2(a,b,c));
const MOON=[.25-.4525,SV,TOP+.00205],SUNP=[176.1,-12,0];
const pol=(r,b)=>[r*Math.sin(b*Math.PI/180),r*Math.cos(b*Math.PI/180),0];
const JUP=pol(924,29),NEP=pol(5315,29),VOY=pol(30610,48);
const cE=()=>P3(...E0);
// shots: each is a list of [time, log10 width, focus, direction to camera, up]
let SHOTS;function shots(){const gc=fromGal([1,0,0]),N=[0,1,0],u=[0,0,1];const S0=P3(...SUNP),sill=(a,b=.02)=>P3(a,SV,TOP+b);
 SHOTS=[
 [[0,-1.02,sill(.25,.012),vd(-.25,-1,.32)],[7.4,-.80,sill(.24,.014),vd(-.12,-1,.28)],[10,-.16,sill(.02,.10),vd(0,-1,.16)],[13.2,-.10,sill(.02,.12),vd(0,-1,.14)],[17,2.52,P3(92,-10,0),vd(-.55,-.8,.62)],[19.6,2.50,P3(92,-10,0),vd(-.5,-.8,.6)],[22.4,.98,P3(174.2,-12,0),vd(-.35,-1,.22)],[28.8,.93,P3(174.2,-12,0),vd(-.2,-1,.18)],[31.8,3.36,P3(350,0,0),vd(-.6,-.5,.95)],[33.2,3.38,P3(350,0,0),vd(-.6,-.45,1)],[35.4,4.13,P3(1900,0,0),nrm([-.25,-.5,1]),N],[37.2,4.16,P3(1900,0,0),nrm([-.22,-.45,1]),N],[40.4,5.10,[0,0,0],nrm([-.05,-.25,1]),N],[44.8,5.12,[0,0,0],nrm([-.02,-.18,1]),N],[48,7.52,[0,0,0],nrm([.35,-.55,1]),N],[53.2,7.56,[0,0,0],nrm([.55,-.5,1]),N]],
 [[53.2,11.55,[0,0,0],'ec'],[59.0,11.98,[0,0,0],'ec'],[61.6,14.02,[0,0,0],'av'],[66.4,14.08,[0,0,0],'av'],[70.6,18.32,[0,0,0],'st'],[77.6,18.42,[0,0,0],'st2']],
 [[77.6,-.62,sill(.27,.03),vd(-.1,-1,.22)],[82,-.80,sill(.225,.012),vd(-.05,-1,.26)],[84.4,-1.12,sill(.2275,.007),vd(0,-1,.30)],[90.2,-1.16,sill(.2275,.007),vd(.05,-1,.30)],[92.8,-1.98,P3(.1885,SV,TOP+.0006),vd(.05,-1,.36)],[96.6,-2.02,P3(.1885,SV,TOP+.0006),vd(.05,-1,.36)],[99.2,-.42,sill(.34,.09),vd(-.1,-1,.20)],[103.6,-.32,sill(.29,.10),vd(-.05,-1,.18)],[106.4,.80,P3(1.0,-1.5,-.05),vd(-.18,-1,.10)],[111.8,.86,P3(1.0,-1.5,-.05),vd(-.28,-1,.10)],[114.6,2.16,P3(24,-20,2),vd(-.42,-1,.22)],[119.4,2.20,P3(24,-20,2),vd(-.52,-1,.20)],[122.6,3.56,[60,2050,470],nrm([.12,-1,.20])],[128,3.585,[60,2050,470],nrm([.26,-1,.19])],[131.4,5.0,[0,0,0],nrm([.02,-.42,1]),N],[136.6,5.03,[0,0,0],nrm([.08,-.34,1]),N]],
 [[136.6,12.02,[0,0,0],'ec'],[144.6,12.22,[0,0,0],'ec']],
 [[144.6,-.20,sill(.07,.155),vd(.05,-1,.13)],[152,-.27,sill(.075,.135),vd(0,-1,.12)],[160,-.25,sill(.075,.14),vd(0,-1,.12)]]];
 const ec=sky.ecl,sd=nrm(sky.sun),sp=nrm(cross(ec,sd)),mix=(...a)=>nrm([0,1,2].map(i=>a.reduce((t,[v,k])=>t+v[i]*k,0)));
 const an0=nrm(raDec(10.68,41.27,1)),vo0=nrm(sky.voyager);const D={av:[nrm(cross(an0,vo0)),mix([an0,.3],[vo0,-1])],ec:[mix([ec,.85],[sp,.55],[sd,-.15]),ec],st:[camDir(18.1)],st2:[camDir(18.3)]};
 for(const S of SHOTS)for(const k of S){let d=k[3],up=k[4]??u;if(typeof d==='string'){[d,up]=D[d].length>1?D[d]:[D[d][0].c,D[d][0].up]}k.q=quat(d,up)}
 for(const S of SHOTS)for(let i=1;i<S.length;i++)if(S[i].q.reduce((t,x,j)=>t+x*S[i-1].q[j],0)<0)S[i].q=S[i].q.map(x=>-x)}
function camDir(s){const m=camera(s);return{c:[m[2],m[5],m[8]],up:[m[1],m[4],m[7]]}}
const q2m=([w,x,y,z])=>[1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y),2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x),2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)];
const qmat=q2m;
const ease=x=>x*x*x*(x*(x*6-15)+10);
function cam(t){let n=SHOTS.findIndex(S=>t<S.at(-1)[0]);if(n<0)n=SHOTS.length-1;const S=SHOTS[n];let i=0;while(i<S.length-2&&t>=S[i+1][0])i++;const a=S[i],b=S[i+1],x=cl((t-a[0])/(b[0]-a[0]));const big=Math.abs(b[1]-a[1])>.3;const e=big?ease(x):x*.6+.4*ss(0,1,x);
 const s=lerp(a[1],b[1],e),W=10**s,Wa=10**a[1],Wb=10**b[1];const f=big?(W-Wa)/(Wb-Wa):e;return{n,s,f:a[2].map((v,j)=>lerp(v,b[2][j],f)),V:qmat(nrm4(a.q.map((v,j)=>lerp(v,b.q[j],e)))),t0:S[0][0],t1:S.at(-1)[0]}}
const pop=(t,a,d=.7)=>{const x=cl((t-a)/d);return x<=0?0:1-(1-x)**3*(1+0*x)},bump=(t,a,b,d=.45)=>ss(a,a+d,t)*(1-ss(b-d,b,t));
let LAB=[];const label=(p,a,b,k,o={})=>{if(k>.004)LAB.push({q:toScreen(p),a,b,k,...o})};
const AMB=[1.,.62,.22],ICE=[.45,.75,1.];
// the marble leaves the sill at the end
const GO=152.55;function marble(t){const x=t-GO;let[u,v,z]=E0;let spin=2.9+t*.05;if(t>=144.6){u=.115;if(x>0){const roll=Math.min(x,.62);const d=.115*roll*roll;v-=d;u+=.05*roll*roll;spin+=d/rE*2;if(x>.62){const y=x-.62;v-=.143*y;u+=.062*y;z-=4.9*y*y}}}return{p:P3(u,v,z),spin,z}}
async function setup(w,h,sup){await init(document.getElementById('c'),'/data/',w,h,sup);await Promise.all(['400 20px Inst','500 20px Inst','400 20px News'].map(f=>document.fonts.load(f)));o.width=w;o.height=h;gl.bindTexture(gl.TEXTURE_2D,X.earth);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);shots()}
function scene(t){const C=cam(t),s=C.s,W=10**s;LAB=[];const T=20+t;const O={orbs:[]},orbs=O.orbs;const c=i=>CUE[i];begin(s,T,C.V,C.f);cW=W;
 const M=marble(t);
 if(C.n===0){
  orbs.push({p:M.p,r:rE,kind:0,spin:M.spin,k:s<2?1:0});if(t>8)orbs.push({p:P3(...MOON),r:.00205*pop(t,8.5),kind:1,k:s<2&&t>8.5?1:0});
  if(t>12)orbs.push({p:P3(...SUNP),r:.819,kind:5,em:lerp(1.35,5,ss(1.0,1.7,s)),k:s<3.2?1:0});
  if(s<1.6&&t>19)O.light={k:.75*(1-ss(1.2,1.9,s)),d:vd(0,-.2,.1),c:[1.3,.75,.34]};
  if(s>4.35)space(s,T,V);if(s<5.1)town(T,O);
  const ap=(p,U,col,size,core)=>{bind(RT.acc,false);depth(false);add();glow(p,U,col,size,core,.0)};
  if(t>14&&s<3.3){const k=ss(14,15.5,t)*(1-ss(2.9,3.3,s));ap(P3(...SUNP),1,[1.6*k,.95*k,.4*k],cl(8/W,.02,.5),.10)}
  // the light, at its true model speed: 35 cm a second
  const LT=21.6;if(t>LT&&t<31){const k=bump(t,LT,30.4,.5),x=.82+.3532*(t-LT),u=SUNP[0]-x;ap(P3(u,-12,0),1,[1.2*k,1.05*k,.7*k],.035,.10);path('beam',()=>[...Array(121)].map((_,i)=>P3(SUNP[0]-.8-i*.05,-12,0)),[1,.85,.5],.55*k,(x-.8)/6,3);
   path('foot',()=>{const a=[];for(let i=0;i<=16;i++){const f=SUNP[0]-.82-i*.3048;a.push(P3(f,-12,-1.0),P3(f,-12,i%5?-1.06:-1.14),P3(f,-12,-1.0))}return a},[.8,.8,.8],.45*k*(1-ss(1.1,1.5,s)),1,1.6)}
  const Rk=(key,r,k,col=AMB)=>path(key,ring(r,-10),col,.62*k,1,2);
  Rk('rs',176.1,bump(t,15.2,19.9)*1);Rk('rj',924,bump(t,31.2,35.2));Rk('rn',5315,bump(t,33.8,38.8));Rk('rv',30610,bump(t,38.8,46.2));
  const near=ss(1.7,2.2,s);
  label(P3(E0[0],SV,TOP+.015),'Earth','a marble, six-tenths of an inch',bump(t,2.4,12.6),{dy:-52});label(P3(...MOON),'the moon','about 18 inches away',bump(t,9.2,13.6),{dy:-70});
  if(s>1.9&&s<7){const k=near*(1-ss(6.2,6.8,s))*ss(14.5,16,t);const g5=ss(4.75,5.05,s);ap([0,0,0],1,[lerp(.35,1.1,g5)*k,lerp(.65,1.3,g5)*k,lerp(1.1,1.6,g5)*k],lerp(.012,.035,g5),lerp(.16,.34,g5));label([0,0,0],'Earth','on the windowsill',k,{dy:s>4?60:64,dx:0})}
  label(P3(...SUNP),'the sun','about 575 feet away',bump(t,15.4,20.6),{dy:-70});if(t>21){const q=Math.max(0,t-LT);label(P3(SUNP[0]-.82-.3532*q,-12,0),'light','1 foot 2 inches a second',bump(t,22.2,30),{dy:-84})}
  const dot=(p,k,col)=>ap(p,1,col.map(x=>x*k),.016,.14);
  let k=bump(t,31.0,35);dot(JUP,k,[1.2,.85,.5]);label(JUP,'Jupiter','about half a mile',k,{dy:-64});k=bump(t,33.9,39);dot(NEP,k,[.4,.65,1.4]);label(NEP,'Neptune','3.3 miles',k,{dy:-64});k=bump(t,39.2,46);dot(VOY,k,[1.3,1.1,.7]);label(VOY,'Voyager 1','19 miles',k,{dy:-58});
  if(t>45.5&&s>6){const kk=ss(47,48.2,t)*(1-ss(52.6,53.2,t)),cut=ease(cl((t-47.2)/4.6)),turns=47.29/40.03,R=6.371e6,b=70*Math.PI/180;const at=x=>{const g=x*turns*2*Math.PI,r=R*(1.025+.05*x*turns);return[r*Math.sin(g)*Math.sin(b),r*Math.sin(g)*Math.cos(b),r*Math.cos(g)-R]};
   path('wrap',()=>[...Array(481)].map((_,i)=>at(i/480)),AMB,1.5*kk,cut,4,R);const p=at(cut);const vis=viewOf(p.map((x,i)=>(x-[0,0,-R][i])/W))[2]>-.02;dot(p,kk*(vis?1:.0),[1.6,1.1,.5]);label(at(1),'Proxima Centauri, the next star','29,400 miles',bump(t,51.2,53.2,.35),{dy:-60})}
 }else if(C.n===1){space(s,T,V);const g=(p,k,col,z=.016)=>{bind(RT.acc,false);depth(false);add();glow(p,1,col.map(x=>x*k),z,.12)};
  const gc=fromGal([2.974e11,0,0]),sn=sky.sun.map(x=>x*AU);let k=bump(t,54,61.2);path('gc',()=>[[0,0,0],gc],AMB,1.1*k,ease(cl((t-54.4)/2.4)),3);g(gc,k*ss(56.4,57,t),[1.6,1.,.5],.02);label([0,0,0],'Earth','',bump(t,54,59.9),{dy:62});label(sn,'the real sun','93 million miles',bump(t,54.6,59.9),{dy:70});label(gc,'the middle of the galaxy','at marble scale: 185 million miles',bump(t,56.6,59.9),{dy:-66});
  const an=raDec(10.68,41.27,2.784e13);k=bump(t,60.8,69);path('an',()=>[[0,0,0],an],AMB,1.1*k,ease(cl((t-61.2)/2.4)),3);path('vo',()=>[[0,0,0],sky.voyager],ICE,.7*k,ease(cl((t-61)/1.6)),2.4);g(an,k*ss(63.4,63.8,t),[1.6,1.,.5]);g(sky.voyager,k,[.6,.9,1.4]);label(an,'Andromeda','at marble scale: 17 billion miles',bump(t,63.4,67.0),{dy:66});label(sky.voyager,'the real Voyager 1','16 billion miles',bump(t,62.2,67.0),{dy:-60});label([0,0,0],'the sun and planets','',bump(t,62,67.0),{dy:-8,dx:190,mid:1});
  k=bump(t,69.6,77.6,.9);const RR=5.09e17;const G=sky.enu2gal,ax=[fromGal([1,0,0]),fromGal([0,1,0]),fromGal([0,0,1])];for(const[i,a,b]of[[0,0,1],[1,1,2],[2,0,2]])path('ol'+i,()=>[...Array(361)].map((_,j)=>{const h=j/360*2*Math.PI;return[0,1,2].map(m=>RR*(Math.cos(h)*ax[a][m]+Math.sin(h)*ax[b][m]))}),i?[1.,.45,.2]:AMB,(i?.4:.8)*k,ease(cl((t-69.8)/3)),i?1.8:2.6);label([0,0,0],'Earth','',bump(t,70.6,77.2),{dy:58});label(ax[0].map(x=>x*RR),'the oldest light','at marble scale: 54 light-years',bump(t,72,77.2),{dy:-60});
 }else if(C.n===2){
  const on=s<2.2;orbs.push({p:M.p,r:rE,kind:0,spin:M.spin,k:on?1:0});const add1=(u,r,kind,a,x={})=>{if(t>a&&on)orbs.push({p:P3(u,SV,TOP+r),r:r*pop(t,a),kind,...x})};
  add1(.2015,.000553,6,83.2);add1(.2125,.002045,1,86.0);add1(.2280,.00399,2,88.4,{spin:1});add1(.303,.02899,3,97.8);add1(.425,.0823,4,99.6,{spin:-1.45+(t-102)*.09});
  if(s<-.9)orbs.push({p:P3(.1885,SV,TOP+.00002),r:.0000141*pop(t,91.4),kind:5,em:7});
  const SP=P3(2.05,-2.3,-.1),AP=P3(50,-31,-14+20.8),BP=[620,1950,-14+625.5];
  if(t>104.2&&s<2.6)orbs.push({p:SP,r:.819*pop(t,104.4,1.2),kind:5,em:1.25});if(t>111.5&&s<4)orbs.push({p:AP,r:20.8*pop(t,112.7,1.3),kind:7,em:.95,k:t>112.7?1:0});if(t>120&&s<5)orbs.push({p:BP,r:625.5*pop(t,120.9,1.7),kind:8,em:1.1,k:t>120.9?1:0});
  const lk=(p,c0,k)=>O.light={k,d:nrm(p.map((x,i)=>x-C.f[i]*.0)),c:c0};O.lamps=ss(3.30,3.52,s);if(t>104.4&&t<112.7)O.light={k:.8*ss(104.4,105.6,t)*(1-ss(111.5,112.7,t)),d:vd(.65,-.8,.1),c:[1.25,.72,.32]};else if(t>112.7&&s<3)O.light={k:.8*ss(112.7,113.9,t)*(1-ss(2.5,3,s)),d:vd(.4,-.8,.45),c:[.85,.36,.12]};else if(t>120.9&&s<5)O.light={k:.75*ss(120.9,122.5,t),d:nrm([.3,-.3,.9]),c:[.75,.18,.06]};
  if(s>4.35)space(s,T,V);if(s<5.1)town(T,O);
  {const k=bump(t,122.8,128.6);for(const[n,w,z0,z1]of[['a',44,-14,250],['b',30,250,306],['c',13,306,367],['d',4,367,429]])path('esb'+n,()=>[[-566,2469,z0],[-566,2469,z1]],[1.05,.86,.60],.75*k,1,w/cW*1920/(1-viewOf([-566,2469,200].map((x,i)=>(x-FOC[i])/cW))[2]))}
  if(t>128.8){const r=22575*pop(t,129.6,2.0);if(r>1&&s>4){gb();orb({p:[0,0,0],r,kind:9});resolve({kd:[0,0,1],kc:[0,0,0],fd:[0,0,1],fc:[0,0,0],ac:[0,0,0],spec:0,aoS:0,bga:0});over(RT.l.t[0],1);label([0,0,0],'the black hole in M87','about 28 miles wide',bump(t,131.4,136.4),{dy:0,mid:1})}}
  const L=(u,r,a,b,t0,t1,o)=>label(P3(u,SV,TOP+2*r),a,b,bump(t,t0,t1),{dy:-52,...o});
  L(.25,rE,'Earth','',79.4,83.8);L(.2015,.00055,'Ceres','0.07 Earths wide',84.6,91.2,{dy:-210});L(.2125,.002,'the moon','0.27 Earths wide',86.6,91.2,{dy:-60});L(.228,.004,'Mars','0.53 Earths wide',88.8,91.2,{dy:-56});L(.25,rE,'Earth','',84.6,91.2,{dy:-50});
  L(.1885,0,'neutron star','really about 15 miles wide',93,97,{dy:-120});if(t>92&&t<98){const k=bump(t,93.4,97.2);path('hair',()=>[...Array(61)].map((_,i)=>{const x=i/60;return P3(.1975-.020*x,SV-.0026+.0006*Math.sin(x*6),TOP+.0001)}),[.30,.24,.18],k*ss(-1.6,-1.9,s),1,13.5);label(P3(.1865,SV-.0026,TOP),'a human hair','',k,{dy:70})}
  L(.303,.029,'Neptune','3.9 Earths wide',98.6,104.4);L(.425,.0823,'Jupiter','11 Earths wide',100.4,104.4,{dy:-40});L(.25,rE,'Earth','',99,104.4,{dy:-60});
  label([SP[0],SP[1],SP[2]+.82],'the sun','109 Earths wide',bump(t,105.8,112.6),{dy:-40});label(P3(E0[0],E0[1],E0[2]),'Earth','',bump(t,106,112.4),{dy:80});
  label([AP[0],AP[1],AP[2]+20.8],'Arcturus','about 2,800 Earths wide',bump(t,114,120.6),{dy:-34});label([0,0,0],'Earth','',bump(t,114.2,120.2),{dy:80});
  label([BP[0],BP[1],BP[2]+626],'Betelgeuse','roughly 80,000 Earths wide',bump(t,122.4,129),{dy:-24});label([-566,2469,443],'Empire State Building','',bump(t,122.8,128.6),{dy:-56});label([0,0,0],'Earth','',bump(t,122.8,128.6),{dy:56});
 }else if(C.n===3){space(s,T,V);const k=ss(137.4,139.4,t)*(1-ss(143.8,144.6,t)),g=sky.enu2gal,GI=[g[0][0],g[0][1],g[0][2],g[1][0],g[1][1],g[1][2],g[2][0],g[2][1],g[2][2]];bind(RT.acc,false);depth(false);blend('over');const sn=sky.sun.map(x=>x*AU);use('disc',{U:1,M:GI,one:1,c0:sn,n0:sky.ecl,r0:.557e12*1.11*pop(t,137.4,2),sd:.1,gain:1.0*k});inst({v:X.empty},4,1);
  const gg=(p,col)=>glow(p,AU,col.map(x=>x*k),.012,.1);add();gg(sky.sun,[1.4,1.2,.8]);X.orb.forEach((b,i)=>{if(i>4)return;use('line',{U:AU,gain:.8*k,px:1.7*WW/1920,col:i===4?[1,.72,.48]:i===3?[1,.38,.18]:[.5,.65,.9],seg:720});inst(b,4)});gg(sky.planets.Mars,[1.2,.4,.2]);gg(sky.planets.Jupiter,[1.2,.85,.5]);
  label(sky.planets.Mars.map(x=>x*AU),"Mars's orbit",'',bump(t,139.6,144.5),{dy:62});label(sky.planets.Jupiter.map(x=>x*AU),"Jupiter's orbit",'',bump(t,139.8,144.5),{dy:60});label(sn,'the Milky Way','about 74 trillion Earths wide',bump(t,139.2,144.5),{dy:-120});
 }else{const b=Math.max(bump(t,147.6,147.95,.17),0);O.blink=b;O.dil=lerp(.62,.95,ss(149.5,151.5,t));if(M.z>-1.2)orbs.push({p:M.p,r:rE,kind:0,spin:M.spin});paw(t,O);town(T,O);label(cE().map((x,i)=>x+(M.p[i]-x)),'','',0)}
 const f=Math.min(ss(0,1.6,t),1-ss(158,159.7,t));let dip=1;for(const S of SHOTS.slice(1))dip=Math.min(dip,ss(.0,S===SHOTS[2]?.55:.30,Math.abs(t-S[0][0])));post({fade:1});return{fade:f*dip}}
// the paw: a tapered tube with a rounded foot, then real strands of fur on it, like the rest of her
function paw(t,O){const k=ss(151.3,152.45,t)*(1-ss(152.95,154.0,t));if(k<=0)return;const tap=Math.exp(-(((t-152.55)/.12)**2)),mx=(a,b,x)=>a.map((v,i)=>lerp(v,b[i],x));
 const A=[.070,-.075,-.150],B=[.092,-.212,-.045],C=[.113,SV+.020-.010*tap,TOP+.0125],bz=x=>mx(mx(A,B,x),mx(B,C,x),x);const p=[0,.25,.5,.75,1].map(i=>P3(...bz(i*k)));O.arm={p,k}}
const CARDS=[[.6,0],[78.0,0]];
function frame(i,q=.93){const t=i/FPS,r=scene(t),c=o.getContext('2d');const e=gl.getError();if(e)console.log('glerr',t,e);c.globalAlpha=1;c.fillStyle='#000';c.fillRect(0,0,WW,HH);c.globalAlpha=r.fade;c.drawImage(document.getElementById('c'),0,0);draw(c,t,r.fade);return o.toDataURL('image/jpeg',q).slice(23)}
function draw(c,t,fade){const k=WW/1920;c.save();c.fillStyle='#fff';c.strokeStyle='#fff';c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=12*k;c.textAlign='center';
 for(const l of LAB){if(!l.q)continue;const x=l.q[0]+(l.dx??0)*k,y=l.q[1];if(x<-50*k||x>WW+50*k||y<-60*k||y>HH+60*k)continue;const up=l.dy<=0,dy=l.dy*k;let ty=y+dy,h=l.b?37*k:0;c.globalAlpha=l.k*fade;if(l.mid){ty=y+10*k}else{c.globalAlpha=.55*l.k*fade;c.lineWidth=1.6*k;c.beginPath();c.moveTo(x,y+(up?-10:10)*k);c.lineTo(x,ty+(up?6:-34)*k);c.stroke();c.globalAlpha=l.k*fade;if(up)ty-=h+4*k}
  c.font=`500 ${38*k}px Inst`;let w=c.measureText(l.a).width/2;if(l.b){c.font=`400 ${29*k}px Inst`;w=Math.max(w,c.measureText(l.b).width/2)}w+=30*k;c.font=`500 ${38*k}px Inst`;const tx=Math.min(WW-w-20*k,Math.max(w+20*k,x));c.fillText(l.a,tx,ty);if(l.b){c.globalAlpha*=.8;c.font=`400 ${29*k}px Inst`;c.fillText(l.b,tx,ty+37*k)}}
 c.textAlign='left';const card=(a,b,x,y,al)=>{if(al<=0)return;c.globalAlpha=al*fade;c.font=`400 ${84*k}px News`;c.fillText(a,x*k,y*k);if(b){c.font=`400 ${84*k}px News`;c.fillText(b,x*k,(y+92)*k)}};
 card('How far','',96,200,bump(t,1.2,7.6,.8));card('How big','',96,200,bump(t,78.2,83.2,.8));card('If the Earth','Were a Marble',96,200,ss(154.8,156.2,t));c.restore()}
