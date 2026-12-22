// Shared GLSL
const HEAD=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;
uniform mat3 V;uniform float s,W,T,asp;uniform vec2 res;
#define PI 3.14159265
float h1(float n){return fract(sin(n)*43758.5453);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);vec4 a=vec4(h31(i),h31(i+vec3(1,0,0)),h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0))),b=vec4(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)));a=mix(a,b,f.z);a.xy=mix(a.xz,a.yw,f.x);return mix(a.x,a.y,f.y);}
float vn2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec3 p){float a=.5,r=0.;for(int i=0;i<5;i++){r+=a*vn(p);p=p*2.03+vec3(1.7,9.2,3.1);a*=.5;}return r;}
float fbm2(vec2 p){float a=.5,r=0.;for(int i=0;i<5;i++){r+=a*vn2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return r;}
vec4 proj(vec3 v){float z=1.-v.z;return vec4(v.x*2.,v.y*2.*asp,(z-.04),z);}
`;
const FS=`in vec2 uv;void ray(out vec3 o,out vec3 d){vec2 q=(uv*2.-1.)*vec2(.5,.5/asp);d=normalize(vec3(q,-1.))*V;o=vec3(0,0,1)*V;}
`;
const VQ=HEAD+`out vec2 uv;void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;uv=p;gl_Position=vec4(p*2.-1.,0,1);}`;
const GOUT=`layout(location=0) out vec4 g0;layout(location=1) out vec4 g1;layout(location=2) out vec4 g2;
`;
// noise that looks the same at every zoom level
const ZN=`float zn(vec3 p,float z){float k=floor(z),f=z-k,a=exp2(k);return mix(vn(p*a*2.+k*17.),vn(p*a*4.+k*17.+17.),f);}
float zfbm(vec3 p,float z){return .70*zn(p,z)+.26*zn(p.yzx+4.1,z+1.)+.04*zn(p.zxy+7.7,z+1.7);}
`;
// the same idea with no seams: every octave is fixed in space, fades in, shrinks and fades out
const ZS=`float zs(vec3 p,float z,vec3 d){float k=floor(z),f=z-k,n=0.;for(int i=0;i<3;i++){float x=float(i)+f,b=sin(x*PI/3.);n+=b*b*vn(p*exp2(x)+(float(i)-k)*17.+d);}return n/1.5;}
float zf(vec3 p,float z,vec3 d){return clamp(.5+1.22*(.72*zs(p*2.,z,d)+.28*zs(p.yzx*4.6,z,d.zxy+31.)-.5),0.,1.);}
`;
const S={};
S.fire={v:VQ,f:HEAD+FS+ZN+ZS+`out vec4 o;uniform float R,mode,gain;   // mode 0: inside the proton, 1: the first light
void main(){vec3 ro,rd;ray(ro,rd);float z=mode<.5?s*3.3219:T*.22;vec3 c=vec3(0);float a=0.;float j=h21(gl_FragCoord.xy+fract(T)*71.);
 for(int i=0;i<44;i++){float t=(float(i)+.3+j*.4)/44.*2.1;vec3 p=ro+rd*t;float r=length(p)/R;if(mode<.5&&r>1.25)continue;
  vec3 q=p+vec3(0,T*.05,T*.09);float w,n;if(mode<.5){w=zf(p*1.5,z,vec3(0,T*.15,T*.27));n=zf(p*2.2+(w-.5)*2.4,z+.5,vec3(T*.3));}else{w=zfbm(q*1.5,1.3);n=zfbm(q*2.2+w*2.4+T*.12,1.2);}
  float d=smoothstep(.44,.74,n);float e=mode<.5?smoothstep(1.02,.55,r):1.;d*=e;
  vec3 k=mix(vec3(.34,.018,.02),vec3(1.,.20,.02),smoothstep(.0,.45,d));k=mix(k,vec3(1.,.64,.22),smoothstep(.55,1.,d));k=mix(k,vec3(.45,.06,.35),.22*smoothstep(.62,.3,w)*e);
  float A=(1.-a)*d*.24;c+=k*(.05+1.25*d*d*d)*A;a+=A;}
 if(mode<.5)for(int i=0;i<3;i++){float f=float(i);vec3 q=R*.42*vec3(sin(T*.9+f*2.1+.4),cos(T*.7+f*2.4),sin(T*.5+f*4.));vec3 m=ro-q;float b=dot(m,rd);float d2=dot(m,m)-b*b;float g=R*R*.004/(d2+R*R*.0025);
  c+=(i==0?vec3(1,.35,.25):i==1?vec3(.4,1,.55):vec3(.4,.55,1))*g*.5*smoothstep(.08,.5,R)*smoothstep(12.,2.,R);}
 o=vec4(c*gain,mode<.5?clamp(a*1.6,0.,1.):1.);}`};
S.murk={v:VQ,f:HEAD+FS+ZN+`out vec4 o;void main(){vec2 q=(uv-.5)*vec2(1.,1./asp);float z=fract(-s*3.3219*1.),k=0.;vec3 p=vec3(q*3.,T*.12);float f=fract(s*3.3219);float n=0.,w=0.;for(int i=0;i<4;i++){float x=s*3.3219*.7+float(i)*.25,h=fract(x),b=sin(h*PI);b*=b;n+=b*fbm2(q*exp2(5.-h*3.)+floor(x)*5.1+float(i)*13.+T*.05);w+=b;}n/=w;vec3 c=mix(vec3(.10,.004,.006),vec3(.42,.035,.022),smoothstep(.30,.68,n));c+=vec3(.5,.12,.06)*pow(smoothstep(.5,.75,n),2.)*.5;o=vec4(c,1);}`};
S.sph={v:HEAD+`layout(location=0) in vec4 a;layout(location=1) in vec4 b;uniform float U;uniform vec3 off;uniform int mode;out vec2 q;out vec3 vc;out float vr;flat out vec4 c;flat out float em;
uniform float grow;
void main(){vec3 p=a.xyz;float r=1.;c=vec4(.5);em=0.;float k=a.w;
 if(mode==0){p+=.10*sin(T*3.+float(gl_InstanceID)*vec3(1.3,2.1,3.7));r=.93;c=k>.5?vec4(.95,.20,.05,1):vec4(.30,.42,.62,0);em=k>.5?.32:.08;}
 if(mode==1){float hm=b.y;r=k==0.?1.7:k==1.?1.55:k==2.?1.5:k==3.?1.8:1.35;
  c.rgb=k==0.?vec3(.30,.29,.31):k==1.?vec3(.12,.27,.85):k==2.?vec3(.85,.10,.07):k==3.?vec3(.95,.72,.12):vec3(1.,.30,.045);
  if(hm<.5){float d=length(p);float g=smoothstep(d*.034-.25,d*.034+.12,grow*1.55)*smoothstep(0.,.16,grow);float fr=smoothstep(-4.5,-1.5,p.z);g=min(g,mix(1.,smoothstep(.72,1.,grow),fr));r*=g;
   vec3 ch=b.x<.5?vec3(.62,.07,.07):b.x<1.5?vec3(.74,.24,.17):b.x<2.5?vec3(.50,.04,.09):vec3(.80,.32,.24);c.rgb=mix(ch,c.rgb,.13+.0*k);}
  else {r*=mix(.30,.95,smoothstep(.25,.9,grow));if(k==4.){r=mix(.62,1.3,grow);em=.55;}else if(b.y<1.5)c.rgb=mix(c.rgb,vec3(.75,.16,.05),.5);else c.rgb=mix(c.rgb,vec3(.95,.55,.25),k==0.?.45:0.);}
 }
 vec3 v=V*((p+off)*U/W);r*=U/W;vc=v;vr=r;q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q*=1.03;vec3 cp=v+vec3(q*r,0);gl_Position=proj(cp);if(r<=0.||1.-v.z-r<.05)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+GOUT+`in vec2 q;in vec3 vc;in float vr;flat in vec4 c;flat in float em;void main(){float d=dot(q,q);if(d>1.)discard;vec3 n=vec3(q,sqrt(1.-d));float z=1.-(vc.z+n.z*vr);gl_FragDepth=((z-.04)/z)*.5+.5;g0=vec4(c.rgb,1);g1=vec4(n,z);float f=pow(1.-n.z,2.);g2=vec4(c.rgb*em*(.35+1.3*f),1);}`};
// a crowd of hemoglobins: instance = molecule x blob
S.crowd={v:HEAD+`layout(location=0) in vec4 a;uniform sampler2D mol;uniform int nb;uniform float U;uniform vec3 com;uniform float br;out vec2 q;out vec3 vc;out float vr;flat out vec4 c;flat out float em;
void main(){int j=gl_InstanceID%nb,i=gl_InstanceID/nb;vec4 m=texelFetch(mol,ivec2(i%256,i/256),0);vec3 p=nb==1?vec3(0):a.xyz;
 if(i>0&&nb>1){vec3 t=(h33(vec3(i,3,7))*6.2832+T*.15*(h33(vec3(i,1,2))-.5));float x=cos(t.x),y=sin(t.x);p.xy=mat2(x,y,-y,x)*p.xy;x=cos(t.y);y=sin(t.y);p.yz=mat2(x,y,-y,x)*p.yz;x=cos(t.z);y=sin(t.z);p.xy=mat2(x,y,-y,x)*p.xy;}
 vec3 w=m.xyz+(i>0?2.5*sin(T*(.7+h1(float(i)))+m.zxy):vec3(0));p+=w+com;vec3 v=V*(p*U/W);float r=br*U/W;float cut=smoothstep(.12,.02,v.z);if(i==0)cut=1.;r*=cut;
 float h=h1(float(i)*7.1);vec3 k=mix(vec3(.46,.03,.05),vec3(.80,.20,.13),h);if(nb>1)k*=.8+.3*mod(a.w,2.);c=vec4(i==0?mix(k,vec3(.95,.36,.2),smoothstep(-6.9,-7.6,s)):k,1);em=.0;vc=v;vr=r;q=(vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.)*1.03;gl_Position=proj(v+vec3(q*r,0));if(r<=0.||1.-v.z-r<.05)gl_Position=vec4(2,2,2,1);}`,f:S.sph.f};
S.tube={v:HEAD+`layout(location=0) in vec3 a;layout(location=1) in vec3 b;layout(location=2) in vec2 w;uniform float U,zoff;uniform vec3 col;uniform mat3 M;uniform float fade;out vec2 q;out vec3 vc,ax;out float vr;flat out vec3 c;
void main(){float t=float(gl_VertexID>>1),e=float(gl_VertexID&1)*2.-1.;vec3 A=V*(M*(a+vec3(0,0,zoff))*U/W),B=V*(M*(b+vec3(0,0,zoff))*U/W);vec3 p=mix(A,B,t);float r=mix(w.x,w.y,t)*U/W;vec3 d=normalize(B-A+1e-9);vec3 to=normalize(vec3(0,0,1)-p);vec3 sd=normalize(cross(d,to));float mn=s>2.5?.00018:.00030;r=max(r,mn*(1.-p.z));vr=r;ax=d;vc=p+sd*e*r;q=vec2(e,t);c=col;gl_Position=proj(vc);if(1.-p.z<.05)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+GOUT+`in vec2 q;in vec3 vc,ax;in float vr;flat in vec3 c;uniform float snow;uniform vec3 upv;void main(){vec3 to=normalize(vec3(0,0,1)-vc);vec3 sd=normalize(cross(ax,to));vec3 n=normalize(sd*q.x+cross(sd,ax)*sqrt(max(0.,1.-q.x*q.x)));float z=1.-vc.z;gl_FragDepth=((z-.04)/z)*.5+.5;vec3 k=mix(c,vec3(.75,.8,.9),snow*smoothstep(.25,.7,dot(n,upv)));g0=vec4(k,1);g1=vec4(n,z);g2=vec4(0,0,0,1);}`};
S.rbc={v:HEAD+`uniform sampler2D cells;uniform float U;out vec3 n,vp,lp;flat out float id;
float prof(float r){return .5*sqrt(max(0.,1.-r*r))*(.34+.95*r*r-.62*r*r*r*r)*1.15;}
void main(){int i=gl_InstanceID;const int NU=72,NV=28;int q=gl_VertexID/6,k=gl_VertexID%6;ivec2 g=ivec2(q%NU,q/NU)+(k==0?ivec2(0):k==1||k==3?ivec2(1,0):k==2||k==5?ivec2(0,1):ivec2(1));float th=float(g.x)/float(NU)*2.*PI,ph=float(g.y)/float(NV)*PI;float r=sin(ph);float y=prof(r)*sign(cos(ph));if(g.y*2==NV)y=0.;
 vec3 p=vec3(r*cos(th),r*sin(th),y);float e=.02,r0=max(r-e,0.),r1=min(r+e,.9995);float dy=(prof(r1)-prof(r0))/(r1-r0)*sign(cos(ph));vec3 N=normalize(vec3(-dy*cos(th),-dy*sin(th),1.)*(cos(ph)>0.?1.:-1.));if(r>.985)N=normalize(vec3(cos(th),sin(th),cos(ph)));
 vec4 c=texelFetch(cells,ivec2(i,0),0),d=texelFetch(cells,ivec2(i,1),0);lp=p;id=float(i);
 vec3 t=d.xyz+(i==0?vec3(0):.12*sin(T*.6+d.yzx*5.));mat3 X=mat3(1,0,0,0,cos(t.x),sin(t.x),0,-sin(t.x),cos(t.x)),Y=mat3(cos(t.y),0,-sin(t.y),0,1,0,sin(t.y),0,cos(t.y));mat3 M=X*Y;p.z+=.10*p.x*p.x*(i==0?.6:d.w);
 p=M*p*2.9;N=M*N;vec3 o=c.xyz;if(i>0)o+=.35*sin(T*.5+c.yzx);vp=V*((p+o)*U/W);n=V*N;gl_Position=proj(vp);}`,
f:HEAD+GOUT+`in vec3 n,vp,lp;flat in float id;void main(){vec3 N=normalize(n);if(N.z<0.&&!gl_FrontFacing)N=N;float z=1.-vp.z;if(z<.06)discard;float b=fbm(lp*9.+id*3.);float fine=smoothstep(-5.1,-5.9,s);N=normalize(N+fine*.5*(vec3(vn(lp*140.),vn(lp*140.+9.),.5)-.5)+.12*(b-.5));float f=pow(1.-abs(N.z),2.5);vec3 c=mix(vec3(.50,.022,.02),vec3(.72,.08,.05),b);g0=vec4(c,1);g1=vec4(N,z);g2=vec4(vec3(.9,.16,.07)*f*.5+vec3(.10,.004,.002),1);}`};
S.mesh={v:HEAD+`layout(location=0) in vec3 p;layout(location=1) in vec3 n;uniform mat3 M;uniform float U;out vec3 N,vp,lp;void main(){lp=p;N=V*(M*n);vp=V*(M*p*U/W);gl_Position=proj(vp);}`,
f:HEAD+GOUT+`in vec3 N,vp,lp;void main(){float z=1.-vp.z;if(z<.05)discard;vec3 n=normalize(N);vec3 q=lp+vec3(2.05,0,0);float nw=.50*sqrt(clamp((lp.y+1.62)/.52,0.,1.));float nose=smoothstep(nw+.05,nw-.04,abs(q.x))*smoothstep(-1.02,-1.10,lp.y)*step(1.2,lp.z);
 float ear=smoothstep(3.2,4.4,lp.y)*step(1.,abs(q.x));g0=vec4(mix(vec3(.012,.011,.012),vec3(.060,.040,.045),nose)+vec3(.03,.012,.01)*ear,1);g1=vec4(n,z);g2=vec4(vec3(.10,.028,.012)*ear*.5+nose*vec3(.035,.036,.050)*(.35+pow(max(0.,dot(n,normalize(vec3(-.3,.7,.7)))),9.)*3.),1);}`};
S.fur={v:HEAD+`layout(location=0) in vec4 a;layout(location=1) in vec4 b;layout(location=2) in vec4 c;uniform mat3 M;uniform float U,wd;uniform vec3 Lk,Lr,upc;uniform int whisk;out vec3 vp,nn,col,em;
void main(){float t=float(gl_VertexID>>1)/4.,e=float(gl_VertexID&1)*2.-1.;vec3 d=b.xyz,n=c.xyz;float L=a.w;vec3 br=vec3(0);br.z=.05*sin(T*1.7)*smoothstep(-5.,-12.,a.y);
 vec3 p=a.xyz+br*n+d*L*t+(whisk==1?vec3(0,-1.,.12)*L*.16*t*t:-n*L*.20*t*t+vec3(0,-.06,0)*L*t*t);vec3 tg=normalize(d-n*.4*t*(whisk==1?0.:1.));
 vec3 P=V*(M*p*U/W),tv=normalize(V*(M*tg));vec3 to=normalize(vec3(0,0,1)-P);vec3 sd=normalize(cross(tv,to)+1e-6);float w=wd*(1.-t*.88)*U/W;w=max(w,.00042*(1.-P.z)*(1.-.6*t));vp=P+sd*e*w;nn=normalize(V*(M*n)*.9+to*.2);
 float dk=dot(tg,Lk),dr=dot(tg,Lr);vec3 vw=vec3(0,0,1);float sk=sqrt(max(0.,1.-dk*dk)),sr=sqrt(max(0.,1.-dr*dr));float nk=clamp(dot(n,Lk)*.6+.4,0.,1.),nr=clamp(dot(n,Lr)*.75+.25,0.,1.);float vt=dot(tg,vw),sv=sqrt(max(0.,1.-vt*vt));
 float sp1=pow(max(0.,sk*sv-dk*vt),26.),sp2=pow(max(0.,sr*sv-dr*vt),7.);float ro=mix(.25,1.,t);float rnd=b.w;float rim=pow(1.-clamp(dot(n,vw),0.,1.),2.2);
 col=vec3(.016,.014,.016)*(.6+.8*rnd);em=ro*(vec3(.36,.50,.80)*(nk*(.018*sk+.20*sp1*(.4+rnd)))+vec3(1.,.50,.18)*(nr*rim*(.10*sr+.75*sp2)));
 if(whisk==1){col=vec3(.3);em=mix(vec3(.75,.78,.85),vec3(1.,.8,.6),.4)*(.30+.5*sp1)*(1.-.5*t);}gl_Position=proj(vp);if(1.-P.z<.06)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+GOUT+`in vec3 vp,nn,col,em;void main(){g0=vec4(col,1);g1=vec4(normalize(nn),1.-vp.z);g2=vec4(em,1);}`};
S.eye={v:HEAD+`uniform mat3 M;uniform vec3 ec;uniform float U;out vec2 q;out float d0;void main(){q=(vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.)*1.25;vec3 v=V*(M*(ec+vec3(q,.15))*U/W);d0=1.-v.z;gl_Position=proj(v);}`,
f:HEAD+GOUT+`in vec2 q;in float d0;uniform float side,blink,see,dil;
void main(){vec2 p=q;p.x*=side;float r=length(p);if(r>1.2)discard;float x=p.x,y=p.y-.22*x;float up=.80*pow(clamp(1.-pow(abs(x/1.10),2.2),0.,1.),.8),dn=.66*pow(clamp(1.-x*x/1.21,0.,1.),.8);up=mix(up,-dn*.86,blink);
 float lid=max(y-up,-y-dn);if(lid>.16&&blink<.01)discard;
 float a=atan(p.y,p.x);vec2 pp=p/vec2(mix(.13,.50,dil),mix(.60,.70,dil));float pr=length(pp);float R=length(p*vec2(1.02,.98));
 float k=clamp((R-length(p)/pr)/(1.06-length(p)/pr),0.,1.);
 float w=vn(vec3(p*3.,1.))*.5;float f1=vn(vec3(cos(a)*26.,sin(a)*26.,R*2.2+w)),f2=vn(vec3(cos(a)*70.,sin(a)*70.,R*3.)),f3=vn(vec3(cos(a)*11.,sin(a)*11.,R*5.)),f4=vn(vec3(p*34.,2.)),f5=vn(vec3(cos(a)*170.,sin(a)*170.,R*7.));
 float fb=.42*f1+.26*f2+.18*f3+.14*f5;vec3 c=mix(vec3(.80,.50,.05),vec3(.42,.52,.10),smoothstep(.05,.75,k+.35*(f3-.5)));c=mix(c,vec3(.95,.40,.03),.65*smoothstep(.28,.0,k));c*=.16+2.5*fb*fb;c+=vec3(.9,.75,.25)*pow(f1*f2,3.)*1.4;c*=1.-.35*smoothstep(.55,.75,f4)*f3;
 c*=mix(1.,.06,smoothstep(.72,1.07,R));float ed=smoothstep(1.0,1.045,pr);c*=mix(.35,1.,smoothstep(1.02,1.3,pr));
 vec3 N=normalize(vec3(p*.92,sqrt(max(.05,1.35-dot(p,p)*.8))));vec3 lt=normalize(vec3(-.45,.75,.9));float cau=.55+.9*pow(clamp(dot(N,normalize(vec3(.5*side,-.6,.8))),0.,1.),3.);c*=cau;
 vec3 pc=vec3(.03,.15,.09)*(.25+.75*smoothstep(1.,.1,pr))*mix(1.,.16,smoothstep(-1.7,-1.0,s));vec3 co=mix(pc,c,ed);
 // the world in the cornea: a cold window of sky, street lamps, falling snow
 vec3 rf=reflect(vec3(0,0,-1),N);vec2 e=rf.xy/(1.2+rf.z);e.x*=side;float sky=smoothstep(-.02,.45,e.y)*smoothstep(.62,.5,abs(e.x))*smoothstep(.72,.55,e.y);float hz=e.y+.03-.055*h21(vec2(floor(e.x*31.),5.))-.03*h21(vec2(floor(e.x*13.),8.));sky*=smoothstep(0.,.02,hz);
 vec2 wq=fract(vec2(e.x*150.,e.y*150.))-.5;float win=smoothstep(.42,.15,length(wq))*step(.80,h21(floor(vec2(e.x*150.,e.y*150.))))*smoothstep(.0,-.02,hz)*smoothstep(-.28,-.06,e.y)*smoothstep(.6,.45,abs(e.x));
 vec3 rx=vec3(.20,.29,.46)*sky*.62+vec3(1.,.55,.20)*win*.40*smoothstep(-2.0,-1.45,s);for(int i=0;i<4;i++){vec2 l=vec2(float(i)*.21-.33,-.10-.035*float(i%2));rx+=vec3(1.,.75,.42)*.00035/(dot(e-l,e-l)+.00012);}
 for(int i=0;i<26;i++){float f=float(i);vec2 l=vec2(h1(f)*1.1-.55+.03*sin(T+f),fract(h1(f+9.)-T*.10*(.6+h1(f+3.)))*.95-.33);rx+=vec3(.8,.88,1.)*.00004/(dot(e-l,e-l)+.00004);}
 float fr=.16+.84*pow(1.-N.z,3.);co+=rx*(.55+fr)*mix(1.,.8,see);co+=vec3(1.,.72,.45)*.5*smoothstep(.985,.999,dot(N,normalize(vec3(.55*side,.35,1.))))*0.;
 float sh=smoothstep(.0,.34,up-y);co*=mix(.22,1.,sh);float L=smoothstep(-.03,.03,lid);co=mix(co,vec3(.010,.008,.009)+vec3(.05,.06,.09)*smoothstep(.02,.05,lid)*smoothstep(.10,.05,lid)*step(p.y,0.),L);
 if(blink>.01&&y>up){float g=vn(vec3(p.x*42.,p.y*7.,3.));co=vec3(.026,.033,.052)*(.35+1.1*g)*(1.+.5*N.y);}
 float al=1.-see*(1.-ed)*(1.-L);g0=vec4(0,0,0,al);g1=vec4(0,0,1,d0);g2=vec4(co*1.15,al);}`};
S.box={v:HEAD+`layout(location=0) in vec4 a;layout(location=1) in vec4 b;uniform vec3 off;uniform mat3 M;out vec3 p,vp;flat out vec3 n,lo,sz;flat out vec2 sk;
void main(){int f=gl_VertexID/6,k=gl_VertexID%6;vec2 q=k==0?vec2(0):k==1||k==3?vec2(1,0):k==2||k==5?vec2(0,1):vec2(1);vec3 c;if(f==0){c=vec3(0,q);n=vec3(-1,0,0);}else if(f==1){c=vec3(1,q);n=vec3(1,0,0);}else if(f==2){c=vec3(q.x,0,q.y);n=vec3(0,-1,0);}else if(f==3){c=vec3(q.x,1,q.y);n=vec3(0,1,0);}else{c=vec3(q,1);n=vec3(0,0,1);}
 sz=vec3(a.w,b.x,b.y);lo=a.xyz-vec3(sz.xy*.5,0)+off;p=lo+c*sz;sk=b.zw;vp=V*(M*p/W);gl_Position=proj(vp);}`,
f:HEAD+GOUT+`in vec3 p,vp;flat in vec3 n,lo,sz;flat in vec2 sk;uniform mat3 M;uniform float gz;
vec3 room(vec3 q,vec3 d,vec3 R,float h,out float t,bool hero){ // q in room box [0,R], z into the room
 vec3 i=1./d,k=max((vec3(0)-q)*i,(R-q)*i);t=min(k.x,min(k.y,k.z));vec3 x=q+d*t;vec3 u=x/R;float hh=h1(h*91.);
 vec3 w=hero?vec3(.80,.47,.26):mix(mix(vec3(.85,.70,.50),vec3(.55,.66,.60),step(.6,hh)),vec3(.80,.55,.5),step(.85,hh));
 vec3 L=vec3(R.x*(.2+.6*h1(h*7.)),R.y*.86,R.z*.5);if(hero)L=vec3(R.x*.14,R.y*.55,R.z*.75);float dl=length(x-L);vec3 c=w*(hero?.9:1.)*(.10+1.35/(1.+dl*dl*.9));
 if(t==k.z){float b=step(.5,fract(u.x*3.+hh))*step(u.y,.62)*step(.1,u.y);vec2 sh=vec2(u.x*R.x*22.,u.y*5.5);if(hero){b=smoothstep(.40,.42,u.x)*step(u.x,.98)*step(u.y,.86);}
   vec3 bk=.35*mix(vec3(.45,.12,.08),vec3(.1,.22,.28),h21(floor(sh)))*step(.12,fract(sh.y))*(.5+h21(floor(sh)+3.));c=mix(c,bk*(.3+1.6/(1.+dl*dl*.5)),b*.9);
   if(!hero){vec2 a=abs(u.xy-vec2(.3+.4*hh,.62))-vec2(.09,.10);c*=1.-.6*step(max(a.x,a.y),0.);}}
 if(t==k.y&&d.y<0.)c*=vec3(.55,.38,.26);
 vec3 pl=L-q;float b=dot(pl,d);float d2=dot(pl,pl)-b*b;c+=vec3(1.,.70,.36)*(hero?.05:.02)/(d2+.012)*step(b,t+.2);return c;}
void main(){float z=1.-vp.z;if(z<.05||(s>4.0&&lo.z+sz.z-gz<45.))discard;vec3 al=vec3(.2),em=vec3(0),N=n;float px=z*W/res.x*1.1;float k=sk.y,h=sk.x;vec3 w=p-vec3(0,0,gz);
 bool hero=k==1.;
 if(k==3.){al=vec3(.018);if(n.z>.5)al=mix(al,vec3(.8,.85,.95),.8);}
 else if(k==4.){al=vec3(.55,.53,.50)*.7;em=vec3(.050,.034,.022);if(n.z>.5){al=vec3(.80,.82,.86);em=vec3(.16,.10,.055);}}
 else if(n.z>.5){float d=min(min(p.x-lo.x,lo.x+sz.x-p.x),min(p.y-lo.y,lo.y+sz.y-p.y));al=vec3(.60,.66,.78)*(.65+.35*vn2(p.xy*.4))*mix(1.,.26,smoothstep(2.5,3.6,s))*(.5+.9*h);if(d<.35)al*=.55;vec2 g=floor(p.xy/5.+h*9.);if(h21(g)>.86&&px<.6){vec2 f=fract(p.xy/5.+h*9.);if(all(greaterThan(f,vec2(.3)))&&all(lessThan(f,vec2(.55))))al*=.35;}
   if(lo.z+sz.z-gz>120.&&k!=2.)em+=vec3(1,.05,.02)*.6*step(length(p.xy-lo.xy-sz.xy*.5),1.6);}
 else{ vec2 u=vec2(n.x!=0.?p.y-lo.y:p.x-lo.x,w.z);float wdt=n.x!=0.?sz.y:sz.x;bool front=hero&&n.y<-.5;
  bool tow=sz.z>42.||k==2.||lo.z>gz+5.;vec2 cs=tow?vec2(3.1,3.7):vec2(2.4,3.2);float m=floor(wdt/cs.x);cs.x=wdt/max(m,1.);if(front){u.x=p.x+.1+cs.x*50.5;cs.x=2.4;u.x=p.x+.06+2.4*50.5;}
  float zb=front?1.0:.9;vec2 g=vec2(u.x,u.y-(tow?0.:zb-.75))/cs;if(front)g.y=(p.z+1.10)/3.2+20.;vec2 id=floor(g),f=(fract(g)-.5)*cs;vec2 hs=tow?vec2(1.15,1.25):vec2(.50,.86);
  float hw=h21(id+h*173.+n.xy*31.);bool H=front&&id==vec2(50,20);
  vec2 aw=abs(f-vec2(0,front?.16:0.))-hs;f-=vec2(0,front?.16:0.);float in_=max(aw.x,aw.y);
  vec3 brick=mix(vec3(.21,.088,.062),vec3(.25,.18,.135),step(.5,h1(h*3.3)));brick=mix(brick,vec3(.36,.33,.30),step(.78,h1(h*5.1)));if(tow)brick=mix(vec3(.20,.21,.24),vec3(.34,.31,.27),h1(h*8.));if(hero)brick=vec3(.23,.083,.056);
  vec2 bq=vec2(u.x/.21,w.z/.072);bq.x+=.5*mod(floor(bq.y),2.);vec2 bf=abs(fract(bq)-.5);float mor=max(smoothstep(.46,.49,bf.x),smoothstep(.40,.47,bf.y));float bl=smoothstep(.03,.006,px);float bn=h21(floor(bq));
  al=brick*mix(1.,.62+.75*bn,bl)*(.75+.5*fbm2(u*1.3));al=mix(al,vec3(.30,.27,.25),mor*bl*.8);if(bl>0.)N=normalize(N+bl*.25*vec3(0,0,(fract(bq.y)-.5))*mor);
  bool ok=u.x>.0&&u.x<wdt||front;float roofd=lo.z+sz.z-p.z;if(roofd<.7&&!tow)ok=false;if(roofd<.55&&!tow){al=vec3(.20,.16,.13);if(roofd<.12)al=vec3(.8,.85,.95);}
  bool shop=!tow&&w.z<3.2&&n.x==0.;
  if(ok&&w.z>(tow?2.:1.)){
   float fr=.075;vec2 a2=abs(f);
   if(in_<.12&&f.y<-hs.y+.02&&f.y>-hs.y-.12){al=vec3(.45,.40,.36);if(f.y>-hs.y-.03)al=vec3(.86,.91,1.);}
   else if(in_<.14&&in_>0.&&f.y>hs.y&&!tow){al=vec3(.40,.35,.30);}
   if(in_<0.&&!H){vec3 D=normalize(p-(vec3(0,0,1)*V*M)*W);   // ray in building space
     float lit=step(tow?.60:.52,hw);float late=h1(hw*77.);if(in_>-fr&&!tow||(!tow&&abs(f.y)<.03)){al=vec3(.42,.40,.37);}
     else{al=vec3(.01);vec3 R=vec3(3.2,2.7,3.6);vec3 q=vec3(f.x+1.6,f.y+1.35,.02);vec3 d=vec3(n.x!=0.?D.y:D.x,D.z,abs(n.x!=0.?D.x:D.y)+1e-3);float t;
      vec3 c=px<.12?room(q,d,R,hw,t,false):mix(vec3(1.,.66,.34),vec3(.75,.85,1.),step(.8,late))*.42;if(tow)c=mix(c,vec3(.75,.80,.85)*.5,step(.45,late)*.8);
      float cur=step(h1(hw*13.),.45);float cx=abs(f.x)/hs.x;vec3 cc=mix(vec3(.9,.62,.36),vec3(.75,.5,.42),h1(hw*5.));if(cur>.5&&cx>.45&&px<.12)c=cc*.35*(.7+.3*sin(f.x*60.));if(h1(hw*19.)>.72&&f.y>hs.y*(1.-1.5*h1(hw*23.)))c=vec3(.95,.72,.45)*.42;
      if(late>.94)c=vec3(.25,.42,1.)*.5*(.6+.4*vn2(vec2(T*4.,hw*99.)));
      em=c*lit*(.55+.7*h1(hw*41.));float fre=pow(1.-clamp(abs(dot(D,n)),0.,1.),3.);em+=vec3(.030,.045,.075)*(.4+3.*fre);}
   }
   if(H&&in_<0.){ // our window: look through, write true depth
     if(in_>-.055&&a2.y>hs.y-.055||in_>-.055){al=vec3(.52,.50,.46);N=n;}
     else if(abs(f.y-.12)<.028){al=vec3(.5,.48,.45);}
     else{vec3 D=normalize(p-(vec3(0,0,1)*V*M)*W);vec3 R=vec3(3.6,2.7,4.2);vec3 q=vec3(f.x+1.5,f.y+hs.y+.55,.25);vec3 d=vec3(D.x,D.z,D.y);float t;vec3 c;
      // window reveal and inner sill first
      vec3 i=1./d;float tz=.30/max(d.z,1e-3);vec2 e=f+d.xy*tz;if(max(abs(e.x)-hs.x,abs(e.y)-hs.y)>0.){float tx=(sign(d.x)*hs.x-f.x)*i.x,ty=(sign(d.y)*hs.y-f.y)*i.y;t=min(tx,ty);vec3 y=vec3(f,0)+d*t;c=vec3(.50,.36,.25)*(.10+.75*smoothstep(-.1,.3,y.z));if(ty<tx&&d.y<0.){c=vec3(.62,.42,.27)*(.16+.6*smoothstep(-.1,.3,y.z));c*=1.-.65*exp(-dot((y.xz-vec2(.0,.16))*vec2(1.,1.4),(y.xz-vec2(.0,.16))*vec2(1.,1.4))*22.);}}
      else{ // blurred room when the camera is close
       float bw=.12*smoothstep(.3,-1.2,s);c=vec3(0);for(int j=0;j<5;j++){float t2;vec2 o=bw*vec2(cos(float(j)*2.4+h21(gl_FragCoord.xy)*6.28),sin(float(j)*2.4+h21(gl_FragCoord.xy)*6.28))*sqrt(float(j)/5.);c+=room(q,normalize(d+vec3(o,0)),R,.37,t2,true)*.2;t=t2;}
       // a small tree with lights
       vec3 tp=vec3(2.72,1.0,2.7)-q;float b=tp.z/d.z;vec2 y=(q+d*b).xy-vec2(2.72,.95);if(b<t){float cone=smoothstep(.0,.05+bw*.5,(.62-y.y*.52)*.72-abs(y.x)+.03*sin(y.y*26.))*step(-.75,y.y)*smoothstep(1.18,1.1,y.y);c=mix(c,vec3(.018,.045,.026)*(.6+vn2(y*18.)),cone*.95);
        for(int j=0;j<34;j++){float fj=float(j);float yy=-.7+1.75*h1(fj*3.1);float xx=(h1(fj*5.7)*2.-1.)*(.62-yy*.52)*.66;vec2 r=y-vec2(xx,yy);float rr=.016+bw*.42;float tw=.65+.35*sin(T*1.3+fj*2.);vec3 lc=j%4==0?vec3(1.,.22,.12):j%4==1?vec3(1.,.74,.30):j%4==2?vec3(.25,.75,.45):vec3(1.,.62,.22);c+=lc*tw*smoothstep(rr,rr*.72,length(r))*mix(2.4,.55,smoothstep(.0,.08,bw));}}
      }
      em=c*.80;al=vec3(0);z+=t/W*max(0.,-(V*(M*D)).z);}
   }}
  if(shop&&px<1.&&!front){float gg=smoothstep(.5,.4,abs(w.z-1.6)/2.6);em+=mix(vec3(1.,.55,.25),vec3(.5,.8,1.),step(.6,h1(h*31.)))*.25*gg*step(.45,h1(h*17.))*step(.3,fract(u.x/3.));}
  // light from the street climbs the walls
  em+=al*vec3(1.,.62,.30)*(.55*exp(-w.z/7.)+.10*exp(-w.z/40.));
 }
 gl_FragDepth=((z-.04)/z)*.5+.5;g0=vec4(al,1);g1=vec4(normalize(V*(M*N)),z);g2=vec4(em,1);}`};
S.ground={v:HEAD+`uniform mat3 M;uniform float gz;out vec2 p;out vec3 vp;void main(){p=(vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.)*min(45000.,W*6.+400.);vp=V*(M*vec3(p,gz)/W);gl_Position=proj(vp);}`,
f:HEAD+GOUT+`in vec2 p;in vec3 vp;uniform mat3 M;uniform sampler2D nyc;uniform vec2 su;
void main(){float z=1.-vp.z;if(z<.05)discard;vec3 e=M*vec3(p,0);vec2 t=vec2(e.x,-e.y)/80000.+.5;float land=smoothstep(.35,.65,texture(nyc,t).r);vec2 q=p-su;float px=z*W/res.x;
 vec2 b=vec2(q.x+40.,q.y+14.);float du=abs(fract(b.x/80.5+.5)-.5)*80.5,dv=abs(fract(b.y/232.+.5)-.5)*232.;bool pk=q.y<-26.&&q.y>-215.&&q.x>-130.&&q.x<190.;vec2 cp=q;bool cpk=cp.x>3400.&&cp.x<7420.&&cp.y>-1420.&&cp.y<-600.;
 float road=max(smoothstep(6.,5.,du),smoothstep(9.,8.,dv)*1.);float n=fbm2(p*.11),sn=.8+.3*fbm2(p*.9);vec3 al=vec3(.62,.69,.82)*sn*.8;vec3 em=vec3(0);
 float glow;vec2 c=q;if(pk){float pa=abs(length((q-vec2(30,-120))*vec2(.6,1.))-42.);float p2=min(abs(q.x-30.-.25*(q.y+120.)),abs(q.y+120.+.2*(q.x-30.)));float path=smoothstep(2.4,1.8,min(pa,p2));al=mix(vec3(.72,.80,.94)*(.8+.3*n),vec3(.30,.31,.34),path*.8);road=0.;}
 else{float tr=smoothstep(.35,.7,dv<9.?vn2(vec2(dv*1.6,q.x*.04)):vn2(vec2(du*1.6,q.y*.04)));al=mix(al,vec3(.085,.085,.095)*(1.+tr*1.8),road);}
 vec2 lp=vec2(fract(q.x/26.)-.5,0)*26.;float d1=length(vec2(lp.x,dv-10.)),d2=length(vec2((fract(q.y/29.)-.5)*29.,du-7.));float pool=1.6/(1.+d1*d1*.022)+1.6/(1.+d2*d2*.03);if(pk){vec2 g=(fract(q/38.)-.5)*38.;pool=.9/(1.+dot(g,g)*.02)+.8/(1.+d1*d1*.02);}
 pool=mix(pool,.62*(road*1.6+.25),smoothstep(1.5,8.,px));if(cpk){pool*=.10;al=vec3(.6,.68,.82)*.6*(.5+n);}
 al*=mix(1.,.13,smoothstep(2.7,3.9,s));em=al*vec3(1.,.58,.25)*pool*mix(.62,1.9,smoothstep(2.7,3.9,s));
 vec3 wat=vec3(.012,.018,.030)*(.7+.6*fbm2(p*.01));al=mix(vec3(.02,.03,.05),al,land);em=mix(wat,em,land);
 g0=vec4(al,1);g1=vec4(V*(M*vec3(0,0,1)),z);g2=vec4(em,1);}`};
S.retina={v:VQ,f:HEAD+FS+`out vec4 o;uniform float dim;
vec3 tap(vec2 p,float px){ // micrometres. The tapetum: tiles of reflecting cells
 vec2 g=p/38.;vec2 i=floor(g),f=fract(g);float d1=9.,d2=9.,id=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 c=vec2(x,y);vec2 r=vec2(h21(i+c),h21(i+c+57.))*.75+.12;float d=length(c+r-f);if(d<d1){d2=d1;d1=d;id=h21(i+c+9.);}else if(d<d2)d2=d;}
 float e=smoothstep(.0,.16,d2-d1);float fi=smoothstep(26.,4.,px*8.);float big=fbm2(p/1900.+3.),md=fbm2(p/420.);
 vec3 c=mix(vec3(.02,.36,.33),vec3(.42,.62,.10),smoothstep(.32,.62,big+.25*(md-.5)));c=mix(c,vec3(.92,.72,.18),smoothstep(.52,.80,big+.4*(md-.5))*.8);
 float st=vn2(vec2(p.x*.9+id*90.,p.y*.05+id*40.));c*=mix(1.,mix(.22,(.45+.75*id)*(.75+.5*st),e),fi*.85);c*=.40+.62*md;return c;}
void main(){vec2 q=(uv*2.-1.)*vec2(.5,.5/asp)*W*1e6;vec3 c=tap(q,W*1e6/res.x);vec2 d=q-vec2(-5200.,-3600.);float r=length(d*vec2(1.,.9))/620.;c=mix(c,vec3(.95,.72,.52)*(.8+.3*fbm2(q/90.)),smoothstep(1.05,.9,r));c+=vec3(.9,.6,.2)*.25*exp(-max(r-1.,0.)*3.);
 c*=smoothstep(14000.,6000.,length(q));float v=length((uv-.5)*vec2(1.,1./asp));c*=1.05-1.1*v*v*2.;o=vec4(c*dim,1);}`};
S.vessel={v:HEAD+`layout(location=0) in vec4 a;layout(location=1) in vec3 b;out vec2 q;flat out float k,w,L,r;void main(){float U=1e-6/W;float t=float(gl_VertexID>>1),e=float(gl_VertexID&1)*2.-1.;vec2 d=a.zw-a.xy;L=length(d);d/=L;r=mix(b.x,b.y,.5)*.5;float R=max(r*1.45,W*1e6*.0009);float x=mix(-R,L+R,t);vec2 P=a.xy+d*x+vec2(-d.y,d.x)*e*R;q=vec2(x,e*R);k=b.z;w=r*U;gl_Position=vec4(P*U*2.,0,1);gl_Position.y*=asp;}`,
f:HEAD+`in vec2 q;flat in float k,w,L,r;out vec4 o;uniform float dim,op;void main(){vec2 p=vec2(q.x-clamp(q.x,0.,L),q.y)/r;float d=length(p);float aa=clamp(1.2/(w*res.x),.02,1.);float A=smoothstep(1.+aa*.5,1.-aa*.5,d);float h=sqrt(max(0.,1.-min(p.y*p.y,1.)));bool in_=q.x>=0.&&q.x<=L;vec3 c=k<1.01?vec3(.50,.045,.03):k<1.5?vec3(.55,.035,.025):vec3(.27,.012,.022);
 c*=.30+.75*h;c+=vec3(1.,.5,.35)*.16*smoothstep(.22,.0,abs(p.y+.35))*A;float a=A*(k<1.?mix(.90,.0,k)*mix(.55,1.,h):.97);float vis=clamp(w*900.,0.,1.);a*=mix(.55,1.,vis)*(k<1.?smoothstep(.0011,.0030,w*2.):1.);float sh=in_?smoothstep(1.4,.9,d)*.30*(1.-A)*(k<1.?0.:1.):0.;o=vec4(c*a*dim,max(a,sh*vis))*op;}`};
S.pts={v:HEAD+`layout(location=0) in vec4 a;layout(location=1) in vec4 b;uniform int mode;uniform mat3 M;uniform vec3 off;uniform float U,gain,mlim,scl;uniform vec3 tile;out vec3 c;out float g;
vec3 bv(float t){t=clamp(t,-.3,1.9);return t<.4?mix(vec3(.55,.68,1.),vec3(.95,.96,1.),(t+.3)/.7):mix(vec3(1.,.94,.84),vec3(1.,.55,.25),(t-.4)/1.5);}
void main(){vec3 p=a.xyz;c=vec3(1);float sz=1.6;g=0.;float i=float(gl_VertexID);float K=res.x/1920.;
 if(mode==0){ // stars (pc)
  vec3 q=V*(p*U/W);float d=length(q-vec3(0,0,1))*W/U;float m=a.w+5.*log(d/10.)/2.302585;float f=pow(10.,-.4*(m-mlim));c=bv(b.x);float l=sqrt(f);sz=clamp(1.5+l*1.0,1.5,26.);f=min(f,90.);c*=f*4.2/(sz*sz)*gain;g=sz>4.?1.:0.;gl_Position=proj(q);if(f<.012||1.-q.z<=0.)gl_Position=vec4(2,2,2,1);gl_PointSize=sz*K;return;}
 if(mode==1){ // galaxy
  float k=a.w;c=k<.5?vec3(.55,.70,1.):k<1.5?mix(vec3(1.,.25,.38),vec3(.5,.75,1.),step(.35,h1(i*.37))):k<2.5?vec3(1.,.80,.60):vec3(1.,.72,.42);float r=h1(i*.731);c*=.25+2.2*r*r*r*r;sz=k==1.?2.2:1.5;p=M*p;}
 if(mode==2){ // cosmic web, box units
  p=fract(p+tile*0.+.5)-.5+tile;float dn=a.w;float r=length(p)*scl;c=mix(vec3(.16,.20,.75),vec3(.75,.35,.75),smoothstep(.5,3.4,dn));c=mix(c,vec3(1.,.80,.50),smoothstep(3.2,5.6,dn));c*=.25+.9*smoothstep(0.,5.,dn);c*=mix(vec3(1),vec3(1.1,.42,.20),clamp(r*1.5,0.,1.))*exp(-r*1.7);float nr=smoothstep(3.5,.0,i/1500000.*0.);sz=1.45;}
 if(mode==3){ // lamps, metres east/north
  p=vec3(a.xy,off.z);float h=a.w;c=h<.62?vec3(1.,.55,.22):h<.95?vec3(1.,.72,.42):vec3(.85,.88,1.);c*=a.z;sz=clamp(2.6/W*1920./K*K*.9,1.35,9.);g=1.;}
 if(mode==4){ // traffic
  vec2 u=a.xy;float sp=a.w;if(a.z<.5)u.x=mod(u.x+sp*T+6000.,15000.)-6000.;else u.y=mod(u.y+sp*T+2000.,3800.)-2000.;p=M*(vec3(u,off.z-5.)+vec3(off.xy,0));float to=dot(M*(a.z<.5?vec3(sign(sp),0,0):vec3(0,sign(sp),0)),vec3(0,0,1)*V);c=to>0.?vec3(1.,.93,.8):vec3(1.,.07,.03);sz=clamp(1.2/W*1920.,1.3,7.);g=1.;}
 if(mode==5){ // electron stipple
  float r=a.w;p*=1.+.05*sin(T*2.+i);float tw=h1(i+floor(T*7.+h1(i)*7.)*.37);c=mix(vec3(.45,.75,1.),vec3(.55,.35,1.),b.x)*step(.45,tw)*1.3;sz=1.5+1.2*h1(i*3.);}
 if(mode==6){ // snow in camera space octaves: a = random unit, W-relative box
  float o=b.x;}
 vec3 v=V*(p*U/W);float z=1.-v.z;c*=gain;if(mode==1||mode==5||mode==2)c*=clamp(.8/z,.3,1.6);gl_Position=proj(v);if(z<.05)gl_Position=vec4(2,2,2,1);gl_PointSize=max(sz*K,1.);}`,
f:HEAD+`in vec3 c;in float g;out vec4 o;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);float a=exp(-r*(g>.5?7.:2.6));if(g>.5)a+=.05*max(0.,1.-r)/(r*8.+.2);a*=smoothstep(1.,.7,r);o=vec4(c*a,0);}`};
S.snow={v:HEAD+`uniform mat3 M;uniform float box,alpha;out float al;void main(){vec3 r=h33(vec3(gl_VertexID,gl_VertexID/97,3));float L=box;vec3 vel=vec3(.25,.18,-1.0)*(.75+.5*r.x);vec3 cam=vec3(0,0,1)*V*W;vec3 p=r*L+vel*T*.9+vec3(.12*sin(T*1.1+r.y*40.),.12*cos(T*.9+r.z*30.),0)*min(L,3.)*.3;p=mod(p-cam,L)-L*.5;vec3 q=V*(p/W);float z=-q.z;gl_Position=vec4(q.x*2.,q.y*2.*asp,(z-.04),z);float sz=.0065*(.6+.9*r.y)/W/z*res.x;float s2=clamp(sz,1.6*res.x/1920.,46.);al=alpha*min(1.,sz*sz/(s2*s2)*1.+.22)*smoothstep(L*.5,L*.3,length(p))/(1.+max(0.,s2-7.)*.16);gl_PointSize=s2;if(z<.02)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+`in float al;out vec4 o;void main(){float r=length(gl_PointCoord*2.-1.);float a=smoothstep(1.,.35,r)*al;o=vec4(vec3(.72,.80,.95)*.62*a,a*.8);}`};
S.line={v:HEAD+`layout(location=0) in vec3 a;layout(location=1) in vec3 b;uniform float U,gain,px;uniform vec3 col;uniform int seg;out float e,t;void main(){vec3 A=V*(a*U/W),B=V*(b*U/W);float k=float(gl_VertexID>>1);e=float(gl_VertexID&1)*2.-1.;vec4 pa=proj(A),pb=proj(B);vec2 d=normalize((pb.xy/pb.w-pa.xy/pa.w)*vec2(1.,1./asp)+1e-9);vec4 p=k<.5?pa:pb;p.xy+=vec2(-d.y,d.x*asp)*e*px/res.x*2.*p.w;t=(float(gl_InstanceID)+k)/float(seg);gl_Position=p;if(pa.w<.03||pb.w<.03)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+`in float e,t;uniform vec3 col;uniform float gain;out vec4 o;void main(){o=vec4(col*gain*exp(-e*e*4.)*(.12+.88*pow(1.-t,2.2)),0);}`};
S.disc={v:HEAD+`layout(location=0) in vec4 a;layout(location=1) in vec4 b;uniform float U;uniform mat3 M;uniform int one;uniform vec3 c0,n0;uniform float r0,sd;out vec2 q;flat out float sdv,cosi,pxr,near;flat out vec3 tint;
void main(){vec3 c=one==1?c0:a.xyz;vec3 n=one==1?n0:normalize(b.xyz-.5);float r=one==1?r0:a.w;sdv=one==1?sd:b.w;vec3 x=one==1?M[0]:normalize(cross(n,abs(n.z)<.9?vec3(0,0,1):vec3(1,0,0))),y=cross(n,x);if(one==1)x=normalize(x-n*dot(x,n)),y=cross(n,x);vec3 v0=V*(c*U/W);float R=r*U/W;float mn=.0019*(1.-v0.z);R=max(R,mn);q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q*=1.25;vec3 v=v0+V*(x*q.x+y*q.y)*R;pxr=R/(1.-v0.z)*res.x;tint=one==1?vec3(1):mix(vec3(1.,.78,.6),vec3(.75,.85,1.),fract(sdv*7.));cosi=abs(dot(normalize(V*n),normalize(vec3(0,0,1)-v0)));gl_Position=proj(v);near=one==1?1.:smoothstep(.08,.55,1.-v0.z);if(1.-v0.z<.08)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+`in vec2 q;flat in float sdv,cosi,pxr,near;flat in vec3 tint;uniform float gain;uniform int one;out vec4 o;void main(){float r=length(q);if(r>1.25)discard;float el=one==0?step(.72,fract(sdv*3.7)):0.;float a=atan(q.y,q.x);float R=r*17.;
 float ph=2.*(a-log(max(R,.3)/3.)/tan(.2269)-.35);if(one==1&&sdv<.5)ph=2.*(a+PI-log(max(R,.3)/3.)/tan(.2269)-.35);if(one==0)ph=2.*(a+log(R+.3)*3.4*(fract(sdv*9.)>.5?1.:-1.)+sdv*40.);
 float dt=pxr>14.?1.:0.;float n=dt>0.?fbm2(q*7.+sdv*9.):.5,n2=dt>0.?fbm2(q*34.+n*2.):.5;float arm=pow(.5+.5*cos(ph+(n-.5)*2.2),2.);float dl=pow(.5+.5*cos(ph+.95+(n-.5)*2.6),5.)*smoothstep(.75,.35,r)*smoothstep(.08,.2,r);
 float disk=exp(-r*4.2)*smoothstep(1.15,.75,r);vec3 c=disk*(mix(vec3(1.,.74,.48),vec3(.45,.62,1.),smoothstep(.05,.45,r))*(.22+1.35*arm*(.5+n)));c+=vec3(1.,.25,.4)*disk*arm*smoothstep(.52,.85,n2)*.9*smoothstep(.1,.3,r);
 float bu=exp(-r*r*(one==1?170.:90.))+.45*exp(-r*13.);c+=vec3(1.,.78,.5)*bu*.8;c=mix(c,vec3(1.,.78,.52)*(exp(-r*7.)*.9),el);float ab=dl*(.35+.9*n2)*(1.-el)*.75;c*=1.-ab*.85;float inc=mix(1.6,1.,cosi);o=vec4(c*tint*gain*inc,ab*(one==1?min(gain*1.5,.8):.0));o*=near;}`};
S.glow={v:HEAD+`uniform vec3 p;uniform float U,size;out vec2 q;void main(){vec3 v=V*(p*U/W);vec4 c=proj(v);q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;c.xy+=q*size*vec2(1.,asp)*2.*c.w;gl_Position=c;if(c.w<.03)gl_Position=vec4(2,2,2,1);}`,
f:HEAD+`in vec2 q;uniform vec3 col;uniform float core,spike;out vec4 o;void main(){float r=length(q);float g=core*core/(r*r+core*core);g*=smoothstep(1.,.0,r);vec2 a=abs(q);float sp=spike*(exp(-a.y*180.)*exp(-a.x*7.)+.5*exp(-a.x*180.)*exp(-a.y*9.));o=vec4(col*(g+sp),0);}`};
S.ball={v:VQ,f:HEAD+FS+`uniform vec3 c0,sun;uniform float R;uniform int kind;out vec4 o;void main(){vec3 ro,rd;ray(ro,rd);vec3 m=ro-c0;float b=dot(m,rd),c=dot(m,m)-R*R,d=b*b-c;if(d<0.)discard;vec3 n=(m+rd*(-b-sqrt(d)))/R;float l=max(0.,dot(n,sun));float f=fbm(n*3.+2.),g=fbm(n*11.);vec3 k=vec3(.62,.60,.57)*(mix(.42,1.,smoothstep(.38,.58,f))*(.75+.5*g));float e=smoothstep(0.,.0025,d/(R*R)*.02);o=vec4(k*(l*1.25+.012)*e,e);}`};
S.earth={v:VQ,f:HEAD+FS+`uniform sampler2D em;uniform vec3 sun,moon;uniform float R,lit;out vec4 o;
void main(){vec3 ro,rd;ray(ro,rd);float r=R/W;vec3 up=vec3(0,0,1);float b=dot(ro,rd)+r*rd.z,c=dot(ro,ro)+2.*r*ro.z,D=b*b-c;vec3 col=vec3(0);float al=0.;
 float ip=sqrt(max(0.,dot(ro+up*r,ro+up*r)-b*b))/r;vec3 near=normalize(ro+up*r-rd*b);float hs=clamp(dot(near,sun)*1.6+.35,0.,1.);
 if(D>0.&&b<0.){float t=c/(-b+sqrt(D));vec3 p=ro+rd*t;vec3 n=normalize(p/r+up);vec3 m=p*W;float hr=length(m.xy);float a=atan(hr,R+m.z)*R;float th=atan(m.y,m.x)/6.2831853;vec2 tc=vec2(fract(th),log(max(a,3000.)/3000.)/8.7796);vec4 e=textureLod(em,tc,0.);
  float px=t*W/res.x;float L=exp(e.r*4.11087)-1.;L/=60.;vec3 lc=mix(vec3(1.,.50,.18),vec3(1.,.80,.52),clamp(L*5.,0.,1.));float sd=dot(n,sun),dayv=smoothstep(-.06,.16,sd);
  vec3 land=mix(vec3(.016,.019,.028),vec3(.034,.038,.052),fbm(n*40.));vec3 sea=vec3(.004,.008,.019);vec3 sf=mix(sea,land,e.g)*(.75+.5*max(0.,dot(n,moon)));float gl=pow(max(0.,dot(reflect(rd,n),moon)),60.);sf+=vec3(.10,.13,.18)*pow(gl,.4)*(1.-e.g)*.16;
  vec3 dc=mix(vec3(.02,.07,.18),mix(vec3(.12,.17,.06),vec3(.42,.33,.20),smoothstep(.25,.6,e.b)),e.g);dc=mix(dc,vec3(.85),smoothstep(.75,.95,e.b));sf=mix(sf,dc*max(sd,0.)*2.4,dayv);
  vec3 lt=lc*(L*5.+pow(L,.62)*1.9)*(1.-dayv)*lit*mix(.55,4.,smoothstep(2e5,4e6,W));
  // weather: broken cloud, and the storm that brought the snow, now offshore
  vec3 q=n*7.;vec3 sc=normalize(vec3(.115,.045,1.));vec3 dl=n-sc;float sr=length(dl);float sw=2.6*exp(-sr*11.);float cs=cos(sw),ss=sin(sw);vec3 k=vec3(sc.xy+mat2(cs,ss,-ss,cs)*dl.xy,n.z);float w=vn(k*9.+1.)*.6+vn(k*21.)*.25;float cl=fbm(k*vec3(11.,16.,13.)+w*1.7);float cov=smoothstep(.50,.78,cl+.35*exp(-sr*sr*170.)+.04-.22*exp(-dot(n.xy,n.xy)*900.));if(W<3e6){float c2=fbm(vec3(m.xy/21000.,1.)+w);cov*=.45+.9*c2;}
  cov*=smoothstep(8e4,6e5,W)*.92;vec3 cc=vec3(.075,.095,.135)*(.4+.75*max(0.,dot(n,moon)))*(.6+.8*cl)+lc*L*.9*(1.-dayv);cc=mix(cc,vec3(1.)*max(sd,0.)*2.1,dayv);cc+=vec3(1.,.35,.12)*exp(-sd*sd*160.)*.35;
  col=mix(sf+lt,cc,cov);float fz=1.-clamp(dot(n,-rd),0.,1.);col+=vec3(.12,.30,.75)*pow(fz,3.5)*(.05+1.6*hs*hs)*smoothstep(2e5,2e6,W);al=1.;}
 float h=(ip-1.)*r*W/R;if(ip>1.&&b<0.){float g=exp(-h*46.);col+=(vec3(.20,.48,1.)*hs*hs*1.7+vec3(1.,.42,.16)*.8*exp(-pow((dot(near,sun)+.08)*7.,2.))+vec3(.03,.07,.05))*g*smoothstep(1e6,6e6,W);al=max(al,g*.6);}
 o=vec4(col,al);}`};
S.cloud={v:VQ,f:HEAD+FS+`out vec4 o;uniform float a;void main(){vec2 q=(uv-.5)*vec2(1.,1./asp);float z=s*1.6;float n=0.,w=0.;for(int i=0;i<4;i++){float x=z+float(i)*.25,f=fract(x);float k=sin(f*PI);k*=k;vec2 p=q*exp2(4.6-f*4.)+floor(x)*7.3+float(i)*19.;vec2 wp=vec2(fbm2(p*.9+2.),fbm2(p*.9+31.));n+=k*fbm2(p*1.3+wp*2.6);w+=k;}n/=w;float d=smoothstep(.70-a*.72,.98-a*.60,n+.08)*.97;float l=smoothstep(.36,.66,n);vec3 c=mix(vec3(.030,.030,.046),vec3(.20,.135,.095),l);c=mix(c,vec3(.16,.17,.21),smoothstep(.62,.8,n));c*=.55+.9*l;o=vec4(c*d,d);}`};
S.resolve={v:VQ,f:HEAD+`in vec2 uv;out vec4 o;uniform sampler2D t0,t1,t2;uniform vec3 kd,kc,fd,fc,ac,fogc,bg0,bg1;uniform float fog,aoR,aoS,spec,fz0,bga;
void main(){vec4 a=texture(t0,uv),g=texture(t1,uv),e=texture(t2,uv);vec2 q=uv-.5;vec3 bg=mix(bg1,bg0,clamp(1.2-length(q*vec2(1.,1./asp))*2.2,0.,1.));if(g.w<=0.){o=vec4(bg*bga,bga);return;}
 vec3 n=normalize(g.xyz+1e-6);float z=g.w;vec2 sp=(uv*2.-1.)*vec2(.5,.5/asp);vec3 p=vec3(sp*z,-z);vec3 v=normalize(-p);float ao=0.;float rn=h21(gl_FragCoord.xy)*6.2832;
 if(aoS>0.){for(int i=0;i<14;i++){float f=(float(i)+.5)/14.;float t=rn+float(i)*2.39996;vec2 d=vec2(cos(t),sin(t))*sqrt(f)*aoR/z;vec2 u=uv+d*vec2(1.,1./asp);float z2=texture(t1,u).w;if(z2<=0.)continue;vec2 s2=(u*2.-1.)*vec2(.5,.5/asp);vec3 r=vec3(s2*z2,-z2)-p;float l=length(r)+1e-6;ao+=max(0.,dot(n,r)/l-.12)/(1.+l*l/(aoR*aoR)*1.2);}ao=clamp(1.-aoS*ao/14.*2.6,0.,1.);ao*=ao;}else ao=1.;
 float k=max(0.,dot(n,kd)),f=max(0.,dot(n,fd)*.6+.4);vec3 h=normalize(kd+v);vec3 c=a.rgb*(kc*k*mix(.35,1.,ao)+fc*f*ao+ac*ao)+spec*kc*pow(max(0.,dot(n,h)),48.)*k*ao+spec*fc*pow(1.-max(0.,dot(n,v)),4.)*ao;c+=e.rgb*mix(ao,1.,.55);
 float fo=1.-exp(-max(0.,z-fz0)*fog);c=mix(c,fogc,fo);float al=a.a;o=vec4(c*al,al);}`};
S.dof={v:VQ,f:HEAD+`in vec2 uv;out vec4 o;uniform sampler2D t0,t1;uniform float ap,fo;void main(){float z=texture(t1,uv).w;if(z<=0.)z=3.;float c0=clamp(abs(z-fo)/z*ap,0.,.02);vec4 a=texture(t0,uv);float w=1.;float rn=h21(gl_FragCoord.xy)*6.28;for(int i=0;i<20;i++){float r=sqrt((float(i)+.5)/20.);float t=float(i)*2.39996+rn;vec2 u=uv+vec2(cos(t),sin(t)*1./asp)*r*max(c0,.0)*1.;float z2=texture(t1,u).w;if(z2<=0.)z2=3.;float c2=clamp(abs(z2-fo)/z2*ap,0.,.02);float k=z2>z-.02?min(1.,c2/max(c0,1e-5)+.05):step(r*c0,c2);if(c0<.0006)k=0.;a+=texture(t0,u)*k;w+=k;}o=a/w;}`};
S.copy={v:VQ,f:HEAD+`in vec2 uv;out vec4 o;uniform sampler2D t0;uniform float k;void main(){o=texture(t0,uv)*k;}`};
S.down={v:VQ,f:HEAD+`in vec2 uv;out vec4 o;uniform sampler2D t0;uniform vec2 px;uniform float th;void main(){vec4 a=vec4(0);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)a+=texture(t0,uv+vec2(x,y)*px)*(x==0?2.:1.)*(y==0?2.:1.);a/=16.;a=min(a,vec4(30.));if(th>0.){float l=max(a.r,max(a.g,a.b));a*=smoothstep(th*.5,th*2.,l);}o=a;}`};
S.post={v:VQ,f:HEAD+`in vec2 uv;out vec4 o;uniform sampler2D t0,b0;uniform float bl,expo,fade;void main(){vec2 q=uv-.5;vec3 c;vec2 d=q*dot(q,q)*.0010;c.r=texture(t0,uv+d).r;c.g=texture(t0,uv).g;c.b=texture(t0,uv-d).b;c+=texture(b0,uv).rgb*bl;c*=expo;float v=1.-dot(q*vec2(1.,.8),q*vec2(1.,.8))*.75;c*=v;
 c=max(c,0.);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));c=mix(c,smoothstep(0.,1.,c),.18);c+=(h21(gl_FragCoord.xy+fract(T*7.13)*917.)-.5)*.022;o=vec4(c*fade,1);}`};
