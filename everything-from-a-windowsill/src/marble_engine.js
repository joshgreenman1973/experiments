// "If the Earth Were a Marble": the first film's city and sky, plus a movable focus point and a set of balls drawn to scale.
// Units are metres of model New York. One Earth = 1.5 cm, so 1 m here is SC metres out there.
const SC=12742e3/.015, km=1e3/SC, LYm=9.4607e15/SC, AUm=1.495979e11/SC;
const uv2=(u,v,z)=>[Uu[0]*u+Vv[0]*v,Uu[1]*u+Vv[1]*v,z];
(function patch(){ // every city shader measures from the origin; let them measure from FOC instead
 const F='uniform vec3 foc;\n',rep=(n,part,a,b)=>{if(!S[n][part].includes(a))throw Error('patch '+n+': '+a);S[n][part]=S[n][part].split(a).join(b)};
 for(const n of['mesh','eye','fur','box','ground','pts','snow','glow','tube'])for(const p of['v','f'])S[n][p]=S[n][p].replace('uniform mat3 V;',F+'uniform mat3 V;');
 rep('mesh','v','vp=V*(M*p*U/W)','vp=V*(M*p*U/W-foc/W)');rep('eye','v','*U/W);d0','*U/W-foc/W);d0');rep('box','v','vp=V*(M*p/W)','vp=V*(M*p/W-foc/W)');
 rep('box','f','(vec3(0,0,1)*V*M)*W','((vec3(0,0,1)*V*W+foc)*M)');rep('ground','v','vp=V*(M*vec3(p,gz)/W)','vp=V*(M*vec3(p,gz)/W-foc/W)');
 rep('pts','v','vec3 v=V*(p*U/W);','vec3 v=V*(p*U/W-foc/W);');rep('glow','v','V*(p*U/W)','V*(p*U/W-foc/W)');rep('snow','v','vec3 cam=vec3(0,0,1)*V*W;','vec3 cam=vec3(0,0,1)*V*W+foc;');rep('snow','v','V*(p/W)','V*(p/W-foc/W)');
 for(const n of['fur','tube']){const k=S[n].v.split('/W)').length-1;if(!k)throw Error('patch '+n);S[n].v=S[n].v.split('/W)').join('/W-foc/W)')}
 // the first film's sill glowed white; here it is a dark stone ledge with a dusting of snow at the lip, so small things read
 rep('box','f','al=vec3(.80,.82,.86);em=vec3(.16,.10,.055);','float sg=vn2(p.xy*260.),sb=vn2(p.xy*38.);al=vec3(.30,.27,.25)*(.72+.35*sg+.25*sb);em=vec3(.030,.018,.010)*(.7+.5*sb);float sn=smoothstep(.0,.012,(-.262-p.y)+.010*(sb-.5));al=mix(al,vec3(.80,.84,.92),sn);');
})();
S.orb={v:VQ,f:HEAD+GOUT+`in vec2 uv;uniform vec3 foc,c0,sun;uniform float R,em,spin;uniform int kind;uniform sampler2D tx;
void main(){vec2 q=(uv*2.-1.)*vec2(.5,.5/asp);vec3 d=normalize(vec3(q,-1.)),o=vec3(0,0,1);vec3 c=V*((c0-foc)/W);float r=R/W;vec3 m=o-c;float b=dot(m,d),D=b*b-dot(m,m)+r*r;
 float px=1./res.x*length(c-o);if(D<0.){discard;}float t=-b-sqrt(D);if(t<.04)discard;vec3 p=o+d*t;vec3 n=normalize(p-c);vec3 w=n*V; // world normal (V is a rotation)
 float cs=cos(spin),sn=sin(spin);vec3 a=vec3(cs*w.x+sn*w.y,-sn*w.x+cs*w.y,w.z);float z=1.-p.z;float nv=max(0.,dot(n,-d));float edge=smoothstep(0.,px*1.6/r,nv*nv);
 vec3 al=vec3(.5),e=vec3(0);
 if(kind==0){vec3 k=a;float th=acos(clamp(k.z,-1.,1.))*6371000.;vec2 tc=vec2(fract(atan(k.y,k.x)/6.2831853),log(max(th,3000.)/3000.)/8.7796);vec4 g=textureLod(tx,tc,0.);
  float cl=smoothstep(.50,.74,fbm(k*vec3(3.2,4.4,5.2)+vec3(fbm(k*4.)*1.6)));vec3 land=mix(vec3(.10,.20,.06),vec3(.46,.34,.18),smoothstep(.28,.6,g.b));land=mix(land,vec3(.9),smoothstep(.75,.95,g.b));al=mix(vec3(.015,.085,.26),land,g.g);al=mix(al,vec3(.88,.9,.92),cl*.85);
  e=al*.16+vec3(.10,.28,.75)*pow(1.-nv,3.)*.30;vec3 h=normalize(normalize(V*sun)-d);e+=vec3(1.,.95,.85)*pow(max(0.,dot(n,h)),180.)*1.1;}
 else if(kind==1){float f=fbm(a*2.6+3.),g=fbm(a*9.);al=vec3(.60,.58,.55)*mix(.45,1.05,smoothstep(.36,.6,f))*(.6+.75*g);e=al*.09;}
 else if(kind==2){float f=fbm(a*3.1+7.);al=mix(vec3(.62,.24,.09),vec3(.30,.12,.07),smoothstep(.45,.65,f));al=mix(al,vec3(.9,.88,.85),smoothstep(.90,.93,abs(a.z)+.03*f));e=al*.10;}
 else if(kind==3){float f=fbm(a*vec3(1.5,1.5,7.));al=mix(vec3(.08,.20,.62),vec3(.22,.46,.88),f);al=mix(al,vec3(.9),smoothstep(.62,.72,vn(a*vec3(3.,3.,17.)+5.))*.35);e=al*.10+vec3(.1,.25,.7)*pow(1.-nv,3.)*.2;}
 else if(kind==4){float wv=fbm(a*vec3(5.,5.,11.));float y=a.z+.045*(wv-.5)+.012*sin(atan(a.y,a.x)*9.+a.z*30.);float bd=.5+.5*sin(y*21.+1.3*sin(y*9.));vec3 k=mix(vec3(.52,.27,.13),vec3(.90,.80,.64),smoothstep(.25,.7,bd));k=mix(k,vec3(.62,.56,.52),smoothstep(.72,.95,abs(a.z)));k*=.78+.45*fbm(a*vec3(9.,9.,46.));
   vec3 sp=normalize(vec3(-.42,-.82,-.38));vec3 dl=a-sp;float el=length(vec2(length(dl.xy)*.62,dl.z*1.25));k=mix(k,vec3(.72,.23,.10)*(.8+.5*wv),smoothstep(.17,.12,el));al=k*.72;e=al*.09;}
 else if(kind==6){float f=fbm(a*4.+1.);al=vec3(.36,.34,.32)*(.6+.8*f);e=al*.12;}
 else if(kind==9){al=vec3(0);e=vec3(1.,.50,.16)*pow(1.-nv,9.)*1.9+vec3(1.,.8,.5)*pow(1.-nv,38.)*3.;}
 else{ // stars: 5 the sun, 7 Arcturus, 8 Betelgeuse
  float fr=kind==5?16.:kind==7?8.:2.6;float g=fbm(a*fr+vec3(0,0,T*.05))*.62+fbm(a*fr*2.7+vec3(T*.07,0,4.))*.38;float ld=.30+.70*pow(nv,.55);vec3 hot=kind==5?vec3(1.,.80,.46):kind==7?vec3(1.,.55,.20):vec3(1.,.36,.12),cool=kind==5?vec3(1.,.50,.13):kind==7?vec3(.85,.24,.05):vec3(.50,.07,.02);
  float k=smoothstep(kind==8?.34:.36,kind==8?.66:.64,g);vec3 c=mix(cool,hot,k)*(.55+.9*k);if(kind==5){float s2=smoothstep(.80,.86,vn(a*vec3(7.,7.,9.)+2.))*smoothstep(.6,.3,abs(a.z));c*=1.-.6*s2;}al=vec3(0);e=c*ld*em;}
 gl_FragDepth=((z-.04)/z)*.5+.5;g0=vec4(al*edge,1);g1=vec4(n,z);g2=vec4(e,1);}`};
S.path={v:HEAD+`layout(location=0) in vec4 a;layout(location=1) in vec4 b;uniform vec3 foc;uniform float px,cut,Re;out float e;flat out float al,dimm;void main(){vec3 A=V*(a.xyz/W-foc/W),B=V*(b.xyz/W-foc/W);float k=float(gl_VertexID>>1);e=float(gl_VertexID&1)*2.-1.;vec4 pa=proj(A),pb=proj(B);vec2 d=normalize((pb.xy/pb.w-pa.xy/pa.w)*vec2(1.,1./asp)+1e-9);vec4 p=k<.5?pa:pb;p.xy+=vec2(-d.y,d.x*asp)*e*px/res.x*2.*p.w;al=a.w<=cut?1.:0.;dimm=1.;if(Re>0.){vec3 o=vec3(0,0,1),c=V*(vec3(0,0,-Re)/W),d=A-o;float L=length(d);d/=L;float b=dot(c-o,d);vec3 n=o+d*b-c;if(b<L&&length(n)<Re/W)dimm=.10;}gl_Position=p;if(pa.w<.03||pb.w<.03||al<.5)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+`in float e;flat in float al,dimm;uniform vec3 col;out vec4 o;void main(){o=vec4(col*dimm*exp(-e*e*3.),0);}`};
S.arm={v:VQ,f:HEAD+GOUT+`in vec2 uv;uniform vec3 foc,p0,p1,p2,p3,p4;uniform float k;
float cap(vec3 p,vec3 a,vec3 b,float r,float q){vec3 x=p-a,y=b-a;float h=clamp(dot(x,y)/dot(y,y),0.,1.);return length(x-y*h)-mix(r,q,h);}
float sm(float a,float b,float w){float h=clamp(.5+.5*(b-a)/w,0.,1.);return mix(b,a,h)-w*h*(1.-h);}
float map(vec3 p){float d=cap(p,p0,p1,.0145,.0125);d=sm(d,cap(p,p1,p2,.0125,.0108),.004);d=sm(d,cap(p,p2,p3,.0108,.0098),.004);d=sm(d,cap(p,p3,p4,.0098,.0098),.004);vec3 f=vec3(normalize((p4-p2).xy)*.75,-.66),sd=normalize(cross(f,vec3(0,0,1)));d=sm(d,length((p-p4)*vec3(1.,1.,1.25))-.0128,.005);for(int i=0;i<4;i++){float o=(float(i)-1.5)*.0074;d=sm(d,length(p-p4-f*(.0098-abs(o)*.30)-sd*o)-.0056,.0016);}return d;}
void main(){vec2 q=(uv*2.-1.)*vec2(.5,.5/asp);vec3 rd=normalize(vec3(q,-1.))*V,ro=foc+vec3(0,0,1)*V*W;float t=length(p2-ro)-.16;bool hit=false;float d;for(int i=0;i<90;i++){d=map(ro+rd*t);if(d<.0002){hit=true;break;}t+=d*.9;if(t>length(p2-ro)+.2)break;}if(!hit)discard;
 vec3 p=ro+rd*t;vec2 e=vec2(.0006,0);vec3 n=normalize(vec3(map(p+e.xyy)-map(p-e.xyy),map(p+e.yxy)-map(p-e.yxy),map(p+e.yyx)-map(p-e.yyx)));vec3 v=V*((p-foc)/W);float z=1.-v.z;
 vec3 ax=normalize(p4-p0);vec3 s1=normalize(cross(ax,vec3(0,0,1))),s2=cross(ax,s1);vec3 g=vec3(dot(p,s1),dot(p,s2),dot(p,ax));float hr=vn(g*vec3(1500.,1500.,190.))*.6+vn(g*vec3(3200.,3200.,420.))*.4;n=normalize(n+(hr-.5)*.55*s1+(hr-.5)*.35*s2);
 float nv=max(0.,dot(n,-rd));vec3 al=vec3(.004,.004,.005)*(.4+1.3*hr);vec3 em=vec3(.011,.014,.026)*(.2+1.2*hr)*(.3+.7*max(0.,n.z*.6+.4));n=normalize(n*.2-rd);
 gl_FragDepth=((z-.04)/z)*.5+.5;g0=vec4(al,1);g1=vec4(V*n,z);g2=vec4(em,1);}`};
let FOC=[0,0,0];const use0=use;use=function(n,u={}){use0(n,{foc:FOC,...u})};
function polyline(p){const a=new Float32Array((p.length-1)*8),n=p.length-1;for(let i=0;i<n;i++)a.set([...p[i],i/n,...p[i+1],(i+1)/n],i*8);const v=vao(vb(a),8,[[4,0],[4,4]],1);return{v,n}}
const LINES={};function path(key,mk,col,k,cut=1,px=2.2,Re=0){if(k<=0)return;const l=LINES[key]||(LINES[key]=polyline(mk()));bind(RT.acc,false);depth(false);add();use('path',{col:col.map(x=>x*k),px:px*WW/1920,cut,Re});inst(l,4)}
const ring=(r,z,n=360)=>()=>[...Array(n+1)].map((_,i)=>[r*Math.sin(i/n*2*Math.PI),r*Math.cos(i/n*2*Math.PI),z]);
function toScreen(p){const v=viewOf(p.map((x,i)=>(x-FOC[i])/cW)),z=1-v[2];return z<.05?null:[(v[0]*2/z*.5+.5)*WW,(.5-v[1]*2*(WW/HH)/z*.5)*HH,z]}
function lookFrom(c,up=[0,0,1]){const z=nrm(c),x=nrm(cross(up,z)),y=cross(z,x);return[x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2]]}
function orb(o){use('orb',{c0:o.p,R:o.r,kind:o.kind,em:o.em??1,spin:o.spin??0,sun:o.sun??nrm(uv2(-.5,-.6,.75)),tx:X.earth});quad()}
// strands on the paw, in the cat's own coordinates (centimetres), drawn with the cat's fur shader
let AF;function armFur(p){const N=9000;if(!AF){let r=1;const R=()=>(r=r*16807%2147483647)/2147483647;AF={q:[...Array(N)].map(()=>[R(),R()*6.2832,R(),R(),R()]),a:new Float32Array(N*12),b:gl.createBuffer()};gl.bindBuffer(gl.ARRAY_BUFFER,AF.b);gl.bufferData(gl.ARRAY_BUFFER,AF.a.byteLength,gl.DYNAMIC_DRAW);AF.v=vao(AF.b,12,[[4,0],[4,4],[4,8]],1)}
 const cc=v=>[-(v[0]*Uu[0]+v[1]*Uu[1])*100,v[2]*100,-(v[0]*Vv[0]+v[1]*Vv[1])*100],P=p.map(cc),rad=[1.45,1.25,1.08,.98,1.0];AF.q.forEach(([x,h,a,b,c],i)=>{const y=x*4.35,j=Math.min(3,Math.floor(y)),f=Math.min(1.25,y-j),o=P[j].map((v,k)=>lerp(v,P[j+1][k],f)),d=nrm(P[j+1].map((v,k)=>v-P[j][k])),s1=nrm(cross(d,[1,.1,0])),s2=cross(d,s1),n=s1.map((v,k)=>v*Math.cos(h)+s2[k]*Math.sin(h)),r=lerp(rad[j],rad[j+1],Math.min(1,f))*(y>4?1.25*Math.sqrt(Math.max(.1,1-((y-4)/.36)**2)):y>3.6?lerp(1,1.25,(y-3.6)/.4):1);
  AF.a.set([...o.map((v,k)=>v+n[k]*r*.97),.42+.4*a,...nrm(d.map((v,k)=>v*.92+n[k]*.42+(b-.5)*.3)),c,...n,0],i*12)});gl.bindBuffer(gl.ARRAY_BUFFER,AF.b);gl.bufferSubData(gl.ARRAY_BUFFER,0,AF.a);use('fur',{M:Mcat,U:.01,wd:.021,Lk:nrm([-.45,.65,.65]),Lr:nrm([-.75,.35,-.55]),whisk:0});inst({v:AF.v},10,N)}
// the first film's city(), with balls in the scene and light that can be recoloured
function town(T,o){const s=cs,W=cW;gb();const fo=.16,off=[0,-fo,GZ],near=W<9;
 if(s<2.1){use('mesh',{M:Mcat,U:.01});gl.bindVertexArray(B.cat.v);gl.drawElements(gl.TRIANGLES,B.cat.n,gl.UNSIGNED_INT,0);
  if(s<1.6){const lk=o.look??0;for(const [ec,side] of [[[0,0,0],1],[[-4.1,0,0],-1]]){use('eye',{M:Mcat,U:.01,ec,side,blink:o.blink??0,see:0,dil:o.dil??.62});inst({v:X.empty},4,1)}
   const n=s>.9?60000:s>.35?160000:B.fur.n,Lk=nrm([-.45,.65,.65]),Lr=nrm([-.75,.35,-.55]);use('fur',{M:Mcat,U:.01,wd:s>.9?.05:s>.35?.034:.021,Lk,Lr,whisk:0});inst(B.fur,10,n);if(s<.8){use('fur',{M:Mcat,U:.01,wd:.016,Lk,Lr,whisk:1});inst(B.whisk,10)}}}
 use('box',{M:Muv,off,gz:GZ});gl.disable(gl.CULL_FACE);gl.bindVertexArray(B.boxes.v);gl.drawArraysInstanced(gl.TRIANGLES,0,30,B.boxes.n);
 if(s>.3){use('ground',{M:Muv,gz:GZ,nyc:X.nyc,su:[0,-fo]});inst({v:X.empty},4,1)}
 if(s>.0&&s<3.6){const up=viewOf([0,0,1]);use('tube',{U:1,zoff:GZ,M:Muv,col:[.055,.042,.036],snow:.9,upv:up});inst(B.trees,4);if(s<2.4){use('tube',{U:1,zoff:0,M:Muv,col:[.02,.02,.022],snow:.9,upv:up});inst(B.ladder,4)}}
 for(const q of o.orbs??[])if(q.k!==0)orb(q);if(o.arm){const p=o.arm.p;use('arm',{p0:p[0],p1:p[1],p2:p[2],p3:p[3],p4:p[4],k:o.arm.k});quad();armFur(p)}
 const hz=ss(2.0,3.4,s),fogk=s<.3?0:W<2000?lerp(.20,.10,hz)*ss(.3,1.2,s):.06,L=o.light??{k:0};
 const mixv=(a,b,k)=>a.map((x,i)=>lerp(x,b[i],k)); const lamp=1-ss(-.1,.9,s),base=nrm(mixv(nrm([-.35,-.45,.8]),nrm(uv2(-.45,-.75,.7)),lamp)),kd=L.k?nrm(mixv(base,nrm(L.d),L.k)):base; // close in, the window lamp and the street give the balls a warm key
 let kc=mixv([.10,.135,.225],[.62,.55,.50],lamp);if(L.k)kc=mixv(kc,L.c,L.k);
 resolve({kd:nrm(viewOf(kd)),kc,fd:nrm(viewOf([0,0,1])),fc:mixv([.030,.042,.080],[.07,.08,.13],lamp),ac:[.020,.023,.036],aoR:.035,aoS:s<-.6?.7:.95,spec:.12,bg0:[.045,.040,.050],bg1:[.026,.028,.044],fog:fogk*(o.fog??1),fz0:s<1.5?1.1:.8,fogc:[.052,.043,.050],bga:1});
 bind(RT.l,false);depth(true);add();
 if(s>1.2){use('pts',{mode:3,M:ID,off:[0,0,GZ+5.5],U:1,gain:(o.lamps??1)*ss(2.25,2.7,s)*lerp(.85,1.7,ss(2.6,3.7,s))*lerp(1,.55,ss(4.2,4.8,s)),tile:[0,0,0],mlim:0,scl:0});pts(B.lamps);if(s<4.3){use('pts',{mode:4,M:Muv,off:[0,0,GZ+5.8],U:1,gain:.9*(1-ss(3.5,4.3,s)),tile:[0,0,0],mlim:0,scl:0});pts(B.cars)}}
 if(s>-.75&&s<3.4){blend('over');for(const e of[0,1,2]){const L0=Math.pow(3,Math.floor(Math.log(W*1.2)/Math.log(3))+e),ph=Math.log(W*1.2)/Math.log(3),fr=ph-Math.floor(ph),al=(e===0?1-fr:e===2?fr:1);use('snow',{M:ID,box:L0*1.5,alpha:.8*al*ss(-.75,-.1,s)*(1-ss(2.7,3.4,s))});gl.bindVertexArray(X.empty);gl.drawArrays(gl.POINTS,0,Math.max(0,Math.round((e+1-fr)*5000-2400)))}}
 gl.depthMask(true);over(s<.6||s>1.2&&s<2.9?dof(s<.6?.010:.008,o.fz??1):RT.l.t[0],1-ss(4.75,5.1,s))}
function begin(s,T,Vm,f){cs=s;cT=T;cW=10**s;V=Vm;FOC=f;bind(RT.acc);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT)}
