// One continuous camera. s = log10(frame width in metres). Everything is drawn relative to the origin.
let gl,P={},B={},X={},RT={},sky,WW,HH;
const lerp=(a,b,t)=>a+(b-a)*t,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const win=(s,a,b,c,d)=>ss(a,b,s)*(1-ss(c,d,s));
const nrm=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const Uu=[Math.sin(29*Math.PI/180),Math.cos(29*Math.PI/180),0],Vv=[Uu[1],-Uu[0],0];
const Muv=[...Uu,...Vv,0,0,1],Mcat=[-Uu[0],-Uu[1],0, 0,0,1, -Vv[0],-Vv[1],0],ID=[1,0,0,0,1,0,0,0,1];
const GZ=-14;
function prog(n){const mk=(t,src)=>{const o=gl.createShader(t);gl.shaderSource(o,src);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(n+': '+gl.getShaderInfoLog(o));return o};const p=gl.createProgram();gl.attachShader(p,mk(gl.VERTEX_SHADER,S[n].v));gl.attachShader(p,mk(gl.FRAGMENT_SHADER,S[n].f));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(n+': '+gl.getProgramInfoLog(p));const u={};for(let i=0,k=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<k;i++){const a=gl.getActiveUniform(p,i);u[a.name]=[gl.getUniformLocation(p,a.name),a.type]}return{p,u}}
let cur,V,cs,cT,cW,cr;
function use(n,un={}){const q=P[n]||(P[n]=prog(n));cur=q;gl.useProgram(q.p);let tu=0;const all={V,s:cs,W:cW,T:cT,asp:WW/HH,res:cr,...un};for(const k in q.u){const [l,t]=q.u[k],v=all[k];if(v===undefined){if(t===gl.SAMPLER_2D)throw Error(n+' missing '+k);continue}
 if(t===gl.FLOAT)gl.uniform1f(l,v);else if(t===gl.INT)gl.uniform1i(l,v);else if(t===gl.FLOAT_VEC2)gl.uniform2fv(l,v);else if(t===gl.FLOAT_VEC3)gl.uniform3fv(l,v);else if(t===gl.FLOAT_MAT3)gl.uniformMatrix3fv(l,false,v);else if(t===gl.SAMPLER_2D){gl.activeTexture(gl.TEXTURE0+tu);gl.bindTexture(gl.TEXTURE_2D,v);gl.uniform1i(l,tu++)}}}
function vao(buf,stride,attrs,div){const v=gl.createVertexArray();gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,buf);attrs.forEach(([n,o],i)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,stride*4,o*4);gl.vertexAttribDivisor(i,div)});gl.bindVertexArray(null);return v}
function vb(a){const b=gl.createBuffer();gl.bindVertexArray(null);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);return b}
function geo(name,a,stride,attrs,div){B[name]={v:vao(vb(a),stride,attrs,div),n:a.length/stride}}
function tex(w,h,int,fmt,type,data,filt){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,int,w,h,0,fmt,type,data);for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,filt);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);return t}
function target(w,h,n,depth){const f=gl.createFramebuffer(),t=[];gl.bindFramebuffer(gl.FRAMEBUFFER,f);for(let i=0;i<n;i++){t.push(tex(w,h,gl.RGBA16F,gl.RGBA,gl.HALF_FLOAT,null,gl.LINEAR));gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,t[i],0)}gl.drawBuffers(t.map((_,i)=>gl.COLOR_ATTACHMENT0+i));let d=depth;if(depth===true){d=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h)}if(d)gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('fbo');return{f,t,w,h,d}}
function bind(r,clear=true){gl.bindFramebuffer(gl.FRAMEBUFFER,r.f);gl.viewport(0,0,r.w,r.h);cr=[r.w,r.h];if(clear){gl.depthMask(true);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|(r.d?gl.DEPTH_BUFFER_BIT:0))}}
const quad=()=>{gl.bindVertexArray(X.empty);gl.drawArrays(gl.TRIANGLES,0,3)};
const inst=(b,k,n,mode)=>{gl.bindVertexArray(b.v);gl.drawArraysInstanced(mode??gl.TRIANGLE_STRIP,0,k,n??b.n)};
const pts=(b,n)=>{gl.bindVertexArray(b.v);gl.drawArrays(gl.POINTS,0,n??b.n)};
function blend(m){if(!m){gl.disable(gl.BLEND);return}gl.enable(gl.BLEND);if(m==='add')gl.blendFunc(gl.ONE,gl.ONE);else gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA)}
const depth=on=>on?gl.enable(gl.DEPTH_TEST):gl.disable(gl.DEPTH_TEST);
async function init(canvas,base,w,h,sup=1.35){WW=w;HH=h;canvas.width=w;canvas.height=h;gl=canvas.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:true});gl.getExtension('EXT_color_buffer_float');gl.getExtension('EXT_float_blend');gl.getExtension('OES_texture_float_linear');X.empty=gl.createVertexArray();
 const F=async n=>new Float32Array(await(await fetch(base+n+'.f32')).arrayBuffer());
 const names=['hb','hembonds','hbca','stars','orbits','galaxy','web','boxes','lamps','cars','trees','vessels','nucleus','fur','catv'];const D={};await Promise.all(names.map(async n=>D[n]=await F(n)));sky=await(await fetch(base+'sky.json')).json();
 const R=(i=>()=>{i=i+0x6D2B79F5|0;let t=Math.imul(i^i>>>15,1|i);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296})(12345);
 geo('nucleus',D.nucleus,4,[[4,0]],1);geo('hb',D.hb,6,[[4,0],[2,4]],1);{const a=[];for(let i=0;i<D.hembonds.length;i+=6)a.push(...D.hembonds.slice(i,i+6),.22,.22);geo('bonds',new Float32Array(a),8,[[3,0],[3,3],[2,6]],1)}
 {const c=[0,0,0],n=D.hb.length/6;for(let i=0;i<n;i++)for(let k=0;k<3;k++)c[k]+=D.hb[i*6+k]/n;X.com=c;const a=D.hbca.slice();for(let i=0;i<a.length;i+=4)for(let k=0;k<3;k++)a[i+k]-=c[k];geo('ca',a,4,[[4,0]],1);const m=[];for(let i=0;i<574;i+=20)m.push(a[i*4],a[i*4+1],a[i*4+2],a[i*4+3]);geo('ca2',new Float32Array(m),4,[[4,0]],1);
  for(const n of['ca','ca2'])B[n].raw=n==='ca'?a:new Float32Array(m);
  const L=[],g=52;for(let x=-g;x<=g;x++)for(let y=-34;y<=34;y++)for(let z=-3;z<=2;z++){if((x+y+z)&1)continue;const q=[x,y,z].map(v=>v*47+(x||y||z?(R()-.5)*17:0));L.push(q)}L.sort((a,b)=>Math.hypot(...a)-Math.hypot(...b));X.nmol=L.length;const t=new Float32Array(256*128*4);L.slice(0,32768).forEach((q,i)=>t.set([...q,0],i*4));X.mol=tex(256,128,gl.RGBA32F,gl.RGBA,gl.FLOAT,t,gl.NEAREST)}
 // blob buffers for the crowd: non-instanced attribute per sphere is looked up by repeating the blob list
 X.blob=(name,nm)=>{const r=B[name].raw,k=r.length/4,a=new Float32Array(k*nm*4);for(let i=0;i<nm;i++)a.set(r,i*k*4);geo(name+'x',a,4,[[4,0]],1)};X.blob('ca',420);X.blob('ca2',3200);{const q=[[],[],[],[]],w=B.ca.raw;for(let i=0;i<w.length;i+=4)q[w[i+3]].push([w[i],w[i+1],w[i+2]]);const m=[];q.forEach((l,k)=>{for(let c=0;c<3;c++)m.push(l.reduce((t,p)=>t+p[c],0)/l.length);m.push(k)});B.four={raw:new Float32Array(m)};X.blob('four',X.nmol)}
 {const n=46,c=new Float32Array(n*8);for(let i=1;i<n;i++){const k=i<9?1:0;const sd=i%2?1:-1;let p,t;if(i<9){p=[sd*(6.3+Math.floor((i-1)/2)*6.4)+R()*.6,(R()-.5)*1.2,(R()-.5)*1.];t=[.3+R()*.9,1.0+R()*.7,0]}else{p=[(R()-.5)*90,(R()-.5)*50,-16-R()*30];t=[R()*6,R()*6,0]}c.set([...p,0],i*4);c.set([...t,R()*.8],(n+i)*4)}c.set([0,0,0,0],0);c.set([.62,.42,0,.3],n*4);X.cells=tex(n,2,gl.RGBA32F,gl.RGBA,gl.FLOAT,c,gl.NEAREST);X.ncell=9}
 // hydrogen-like shells for the electron cloud, metres*1e12
 {const n=70000,a=new Float32Array(n*8);for(let i=0;i<n;i++){const u=R();let r,k=0;const g=m=>-Math.log((R()+1e-9)*(R()+1e-9)*(R()+1e-9))*m;let d=nrm([R()-.5,R()-.5,R()-.5].map(()=>{let x=0;for(let j=0;j<6;j++)x+=R();return x-3}));if(u<.09)r=g(.75);else if(u<.34){r=g(4.2)}else if(u<.86){r=g(13);k=1;for(let t=0;t<30;t++){d=nrm([0,0,0].map(()=>{let x=0;for(let j=0;j<6;j++)x+=R();return x-3}));const w=i%3===0?(3*d[2]*d[2]-1)**2/4:i%3===1?4*(d[0]*d[1])**2:(d[0]*d[0]-d[1]*d[1])**2;if(R()<w)break}}else r=g(36);a.set([d[0]*r,d[1]*r,d[2]*r,0,k*R(),0,0,0],i*8)}geo('elec',a,8,[[4,0],[4,4]],0)}
 geo('stars',D.stars,5,[[4,0],[1,4]],0);geo('galaxy',D.galaxy,4,[[4,0]],0);geo('web',D.web,4,[[4,0]],0);geo('lamps',D.lamps,4,[[4,0]],0);geo('cars',D.cars.length%6?D.cars:(()=>{const n=D.cars.length/6,a=new Float32Array(n*4);for(let i=0;i<n;i++)a.set(D.cars.subarray(i*6,i*6+4),i*4);return a})(),4,[[4,0]],0);
 {// trees, plus the ladder of the fire escape
  const a=[];for(let i=0;i<D.trees.length;i+=8)a.push(...D.trees.subarray(i,i+8));geo('trees',new Float32Array(a),8,[[3,0],[3,3],[2,6]],1);const l=[];for(let f=-4;f<2;f++){const z0=-1.05+3.2*f,x0=1.7,x1=4.4;for(const v of[-.55,-.95])l.push(x0,v,z0,x1,v,z0+3.2,.03,.03);for(let k=1;k<12;k++){const t=k/12;l.push(lerp(x0,x1,t),-.55,z0+3.2*t,lerp(x0,x1,t),-.95,z0+3.2*t,.018,.018)}}geo('ladder',new Float32Array(l),8,[[3,0],[3,3],[2,6]],1)}
 geo('vessels',D.vessels,7,[[4,0],[3,4]],1);
 {let a=[];const b=D.boxes;for(let i=0;i<b.length;i+=8){if(b[i+1]>0&&b[i+1]<21&&Math.abs(b[i])<330)continue;const r=b.slice(i,i+8);r[7]=r[7]===2?2:0;a.push(...r)}
  for(let blk=-4;blk<=4;blk++){const c=blk*80.5+.25;let u=c-31.2;if(blk===0){a.push(0,10,0,12.4,20,20.6,.31,1);for(let u2=-31.2;u2<-6.5;u2+=8.3)a.push(u2+4.1,10,0,8.2,20,[16.6,19.8,17][Math.round((u2+31.2)/8.3)%3],R(),0);for(let u2=6.3;u2<30;u2+=8.3)a.push(u2+4.1,9,0,8.2,18,[17.2,20.5,16.6][Math.round((u2-6.3)/8.3)%3],R(),0)}else for(;u<c+30;){const w=7.3+R()*1.6;a.push(u+w/2,9+R(),0,w-.1,18+R()*3,14+Math.floor(R()*3)*3.1+R(),R(),0);u+=w}}
  const box=(u0,u1,v0,v1,z0,z1,k)=>a.push((u0+u1)/2,(v0+v1)/2,z0-GZ,u1-u0,v1-v0,z1-z0,.5,k);
  for(let f=-3;f<3;f++){const z=-1.05+3.2*f;box(1.2,5.9,-1.02,-.0,z-.05,z,3);for(const h of[.35,.7,1.05]){box(1.2,5.9,-1.02,-.99,z+h-.02,z+h+.02,3);for(const x of[1.2,5.87])box(x,x+.03,-1.02,0,z+h-.02,z+h+.02,3)}for(let x=1.2;x<5.9;x+=.36)box(x,x+.022,-1.02,-1.0,z,z+1.05,3)}
  box(-.68,.56,-.12,.0,-.27,-.205,4);
  // chimneys, water tanks near home
  for(let i=0;i<70;i++){const u=(R()-.5)*300,v=4+R()*90;if(Math.abs(u)<7&&v<22)continue}
  geo('boxes',new Float32Array(a),8,[[4,0],[4,4]],1)}
 geo('fur',D.fur,12,[[4,0],[4,4],[4,8]],1);{const a=[];for(const sd of[-1,1])for(let i=0;i<11;i++){const r=Math.floor(i/4),c=i%4,o=[sd*(.95+.22*c)-2.05,-1.25-.27*r-.55,4.75-.22*c-3.05];const d=nrm([sd*(1.0),.42-.36*r+R()*.12,.42-.16*c]);a.push(...o,4.6+R()*2.2,...d,.4+R()*.3,...nrm([sd*.4,.2,.9]),0)}for(const sd of[-1,1])for(let i=0;i<4;i++)a.push(sd*(2.05+.2*i)-2.05,2.15-.55,3.2-3.05,2.6+R(),...nrm([sd*(.35+.22*i),.9,.35]),.5,...nrm([0,.4,.9]),0);geo('whisk',new Float32Array(a),12,[[4,0],[4,4],[4,8]],1)}
 {const v=vao(vb(D.catv),6,[[3,0],[3,3]],0);gl.bindVertexArray(v);const ib=gl.createBuffer(),ix=new Uint32Array(await(await fetch(base+'cati.u32')).arrayBuffer());gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW);gl.bindVertexArray(null);B.cat={v,n:ix.length}}
 {const a=[];for(let o=0;o<8;o++)for(let i=0;i<720;i++){const p=D.orbits.subarray((o*721+i)*3,(o*721+i+2)*3);a.push(...p)}geo('orbits',new Float32Array(a),6,[[3,0],[3,3]],1);X.orb=[...Array(8)].map((_,o)=>{const b=vb(new Float32Array(a.slice(o*4320,(o+1)*4320)));return{v:vao(b,6,[[3,0],[3,3]],1),n:720}})}
 {// galaxies: the densest web points near us become little discs
  const w=D.web,c=[];for(let i=0;i<w.length;i+=4){const d=Math.hypot(w[i],w[i+1],w[i+2]);if(d<.11&&d>.0032&&w[i+3]>1.2)c.push([d,w[i],w[i+1],w[i+2]])}c.sort((a,b)=>a[0]-b[0]);const a=[];c.slice(0,9000).forEach(q=>a.push(q[1],q[2],q[3],(.6+R()*R()*2.2)*1.05e-4,R(),R(),R(),R()));geo('gals',new Float32Array(a),8,[[4,0],[4,4]],1)}
 const img=async(n,filt)=>{const b=await createImageBitmap(await(await fetch(base+n)).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'});const t=tex(1,1,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,null,gl.LINEAR);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,b);return t};X.earth=await img('earth.png');X.nyc=await img('mask.png');
 const gw=Math.round(w*sup),gh=Math.round(h*sup);RT.g=target(gw,gh,3,true);RT.l=target(gw,gh,1,RT.g.d);RT.l2=target(gw,gh,1);RT.half=target(w>>1,h>>1,1);RT.acc=target(w,h,1);RT.b=[];for(let i=0;i<6;i++)RT.b.push(target(Math.max(4,w>>i+1),Math.max(4,h>>i+1),1));
}
// ---- camera
const eq=v=>{const m=sky.enu2eq;return[0,1,2].map(i=>v[0]*m[0][i]+v[1]*m[1][i]+v[2]*m[2][i])},fromGal=v=>{const m=sky.enu2gal;return[0,1,2].map(i=>v[0]*m[0][i]+v[1]*m[1][i]+v[2]*m[2][i])};
const raDec=(r,d,l)=>{r*=Math.PI/180;d*=Math.PI/180;return eq([Math.cos(d)*Math.cos(r)*l,Math.cos(d)*Math.sin(r)*l,Math.sin(d)*l])};
let KEYS;function quat(c,up){const z=nrm(c),x=nrm(cross(up,z)),y=cross(z,x);const m=[x,y,z],t=m[0][0]+m[1][1]+m[2][2];let q;if(t>0){const r=Math.sqrt(1+t)*2;q=[r/4,(m[2][1]-m[1][2])/r,(m[0][2]-m[2][0])/r,(m[1][0]-m[0][1])/r]}else{const i=m[0][0]>m[1][1]&&m[0][0]>m[2][2]?0:m[1][1]>m[2][2]?1:2,j=(i+1)%3,k=(i+2)%3,r=Math.sqrt(1+m[i][i]-m[j][j]-m[k][k])*2;q=[0,0,0,0];q[0]=(m[k][j]-m[j][k])/r;q[1+i]=r/4;q[1+j]=(m[j][i]+m[i][j])/r;q[1+k]=(m[k][i]+m[i][k])/r}return q}
function camera(s){if(!KEYS){const u=[0,0,1],n=[0,1,0],ec=sky.ecl,sd=nrm(sky.sun),gp=fromGal([0,0,1]),gx=fromGal([1,0,0]),gy=fromGal([0,1,0]);const mix=(...a)=>nrm([0,1,2].map(i=>a.reduce((t,[v,k])=>t+v[i]*k,0)));const v=(a,b,c)=>[Uu[0]*a+Vv[0]*b,Uu[1]*a+Vv[1]*b,c];
  const sp=nrm(cross(ec,sd));
  KEYS=[[-.9,v(0,-1,.02),u],[.1,v(.05,-1,.03),u],[1.2,v(.30,-1,.10),u],[2.1,v(.42,-1,.50),u],[2.9,v(-.35,-1,.85),mix([u,1],[Vv,.2])],[3.6,v(-.75,-.45,1.05),mix([n,.8],[u,.6])],[4.5,[-.10,-.32,1],n],[5.6,[0,-.06,1],n],[6.7,[-.02,-.10,1],n],[7.5,mix([u,1],[sd,.42],[n,-.15]),n],[9,mix([u,.8],[ec,.7],[sd,.15]),mix([n,1],[ec,.2])],[11,mix([ec,.62],[sp,.75],[sd,-.35]),ec],[13.3,mix([ec,.80],[sp,.60],[sd,-.2]),ec],[17,mix([gp,.35],[gy,-.9],[gx,-.35]),gp],[19.4,mix([gp,.5],[gy,-.75],[gx,-.45]),gp],[21,mix([gp,.92],[gy,-.55],[gx,-.30]),mix([gp,.6],[gx,.6])],[23,mix([gp,.8],[gy,-.5],[gx,.5]),mix([gp,.4],[gx,.9])],[27,mix([gp,.5],[gy,-.2],[gx,.9]),mix([gp,1],[gx,.3])]].map(([a,c,p])=>[a,quat(c,p)]);
  for(let i=1;i<KEYS.length;i++){const a=KEYS[i-1][1],b=KEYS[i][1];if(a.reduce((t,x,j)=>t+x*b[j],0)<0)KEYS[i][1]=b.map(x=>-x)}}
 // Catmull-Rom on quaternions, then renormalise
 const k=KEYS;let i=0;while(i<k.length-2&&s>k[i+1][0])i++;const t=cl((s-k[i][0])/(k[i+1][0]-k[i][0])),h=k[i+1][0]-k[i][0];const tan=j=>j<=0||j>=k.length-1?[0,0,0,0]:k[j][1].map((_,c)=>(k[j+1][1][c]-k[j-1][1][c])/(k[j+1][0]-k[j-1][0]));const A=tan(i),C=tan(i+1);const h00=2*t**3-3*t*t+1,h10=t**3-2*t*t+t,h01=-2*t**3+3*t*t,h11=t**3-t*t;const q=nrm4(k[i][1].map((x,c)=>h00*x+h10*h*A[c]+h01*k[i+1][1][c]+h11*h*C[c]));
 const [w,x,y,z]=q;const m=[[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]];return[m[0][0],m[1][0],m[2][0],m[0][1],m[1][1],m[2][1],m[0][2],m[1][2],m[2][2]]}
const nrm4=q=>{const l=Math.hypot(...q);return q.map(x=>x/l)};
const rotm=(a,b)=>{const c=Math.cos(a),d=Math.sin(a),e=Math.cos(b),f=Math.sin(b);return[c,f*d,-e*d,0,e,f,d,-f*c,e*c]};  // Rx(b)*Ry(a), column-major
const viewOf=v=>[0,1,2].map(i=>V[i]*v[0]+V[3+i]*v[1]+V[6+i]*v[2]);
function over(t,k){bind(RT.acc,false);depth(false);blend('over');use('copy',{t0:t,k});quad()}
function resolve(o){bind(RT.l,false);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);depth(false);blend(null);use('resolve',{t0:RT.g.t[0],t1:RT.g.t[1],t2:RT.g.t[2],aoR:.05,aoS:1,spec:.3,fz0:1,fog:0,fogc:[0,0,0],bg0:[0,0,0],bg1:[0,0,0],bga:1,ac:[.1,.1,.1],...o});quad()}
function dof(ap,fo){bind(RT.l2);blend(null);depth(false);use('dof',{t0:RT.l.t[0],t1:RT.g.t[1],ap,fo});quad();return RT.l2.t[0]}
function gb(){bind(RT.g);gl.disable(gl.BLEND);depth(true);gl.depthFunc(gl.LEQUAL);gl.depthMask(true)}
const add=()=>{blend('add');gl.depthMask(false)};
function glow(p,U,col,size,core,spike=0){use('glow',{p,U,size,col,core,spike});inst({v:X.empty},4,1)}
function render(s,T,o={}){cs=s;cT=T;cW=10**s;const Vo=camera(s),damp=(1-ss(-5.2,-4.3,s))*(1-.8*ss(-7.5,-6.9,s)*(1-ss(-6.1,-5.4,s))),Vi=rotm((.35*Math.sin(T*.16)+.25)*damp,(-.22+.1*Math.sin(T*.11))*damp);bind(RT.acc);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);
 const cmb=o.cmb??ss(26.02,26.62,s)**1.6;
 if(s>4.35&&cmb<1)space(s,T,Vo);
 V=Vi;if(s>-5.75&&s<-1.2){bind(RT.acc,false);depth(false);blend(null);const dim=(1-ss(-2.45,-1.6,s))*(.9-.35*(1-ss(-5.,-4.,s)))*ss(-5.75,-5.25,s);use('retina',{dim});quad();if(s>-5.){blend('over');use('vessel',{dim,op:ss(-5.,-4.4,s)});inst(B.vessels,4)}}
 if(s>-2.45&&s<5.1){V=Vo;city(s,T,o)}
 V=Vi;
 let k;if((k=win(s,-6.15,-6.1,-4.25,-3.85))>0)rbc(s,T,k);
 if(s>-7.75&&s<-5.75)crowd(s,T);
 if(s>-6.95&&s<-5.75){bind(RT.half);blend(null);depth(false);use('murk');quad();over(RT.half.t[0],win(s,-6.9,-6.5,-6.1,-5.8))}
 if((k=1-ss(-7.55,-7.3,s))>0&&s>-10.15)molecule(s,T,k*ss(-10.15,-9.75,s));
 if((k=win(s,-13.1,-12.6,-9.75,-9.35))>0){bind(RT.acc,false);depth(false);add();use('pts',{mode:5,M:ID,off:[0,0,0],U:1e-12,gain:k*.34*(1+1.5*ss(-10.6,-12,s)),tile:[0,0,0],mlim:0,scl:0});pts(B.elec);glow([0,0,0],1,[.25,.35,1].map(x=>x*.16*k*win(s,-12.6,-11,-10.2,-9.5)),.30,.12)}
 if((k=win(s,-14.75,-14.4,-9.8,-9.3))>0&&s>-12.75){bind(RT.acc,false);depth(false);add();const b=ss(-12.75,-12.3,s)*(1-ss(-10.2,-9.7,s));glow([0,0,0],1,[1.6*b,.75*b,.32*b],.05,.0022+.006*(1-ss(-12.9,-12.2,s)),.10)}
 if((k=win(s,-15.,-14.55,-12.55,-12.2))>0)nucleus(s,T,k);
 if((k=o.fire??(1-ss(-14.75,-14.3,s)))>0){bind(RT.half);blend(null);depth(false);const R=.84e-15/cW;use('fire',{R,mode:0,gain:1.0+(o.flash??0)});quad();over(RT.half.t[0],k)}
 if(cmb>0){V=s<0?camera(26.66):Vo;bind(RT.half);blend(null);depth(false);use('fire',{R:1,mode:1,gain:.7+cmb*.5});quad();over(RT.half.t[0],cmb)}
 post(o)}
function nucleus(s,T,k){gb();use('sph',{mode:0,U:1e-15,off:[0,0,0],grow:1});inst(B.nucleus,4);resolve({kd:nrm([-.5,.7,.6]),kc:[.62,.56,.50],fd:nrm([.8,-.4,.3]),fc:[.10,.15,.34],ac:[.03,.03,.055],aoR:.07,aoS:1.1,spec:.5,bga:0});bind(RT.l,false);over(RT.l.t[0],k);bind(RT.acc,false);add();depth(false);const w=.30*cl(8e-15/cW*1.2,.05,1);glow([-.3,0,-3.26],1e-15,[.30*k,.10*k,.045*k],w*1.6,.30)}
function molecule(s,T,k){gb();const grow=ss(-9.2,-8.2,s);use('sph',{mode:1,U:1e-10,off:[0,0,0],grow});inst(B.hb,4);if(grow<.95){use('tube',{U:1e-10,zoff:0,M:ID,col:[.42,.30,.26],snow:0,upv:[0,1,0]});inst(B.bonds,4)}
 resolve({kd:nrm([-.55,.75,.55]),kc:[1.0,.88,.76],fd:nrm([.8,-.3,.2]),fc:[.11,.14,.30],ac:[.07,.055,.065],aoR:.045+.03*(1-grow),aoS:1.25,spec:.35,bg0:[.045,.018,.035],bg1:[.008,.006,.016],bga:1,fog:.9*grow,fz0:1.05,fogc:[.05,.012,.016]});const t=dof(.030,1);over(t,k)}
function crowd(s,T){const kk={kd:nrm([-.5,.75,.6]),kc:[1.05,.86,.74],fd:nrm([.8,-.3,.2]),fc:[.13,.10,.20],ac:[.08,.05,.05],aoR:.05,aoS:1.2,spec:.22,bg0:[.05,.008,.01],bg1:[.03,.004,.006]};
 const go=(b,nb,n,br,w,fog)=>{if(w<=0)return;gb();if(s<-6.42||nb!==4)use('crowd',{mol:X.mol,nb,U:1e-10,com:X.com,br});if(s<-6.42)inst(B[b],4,nb*n);const r=ss(-6.95,-6.4,s);resolve({...kk,aoS:1.2*(1-r*.7),fog,fz0:lerp(.98,.7,r),fogc:[.085,.010,.010].map((x,i)=>lerp(x,[.20,.012,.010][i],r)),bg0:lerp3([.03,.004,.005],[.20,.012,.010],r),bg1:lerp3([.02,.003,.004],[.13,.008,.008],r)});over(dof(.03,1.05),w)};
 const out=1-ss(-6.12,-5.8,s);const a=1-ss(-7.32,-7.15,s),b=1-ss(-7.08,-6.9,s);if(b<1)go('fourx',4,X.nmol,20.5,out,1.6+90*ss(-6.9,-6.45,s)**2);if(a<1&&b>0)go('ca2x',29,3200,12.5,b*out,1.6);if(a>0)go('cax',574,420,4.4,a,1.7)}
const lerp3=(a,b,t)=>a.map((x,i)=>lerp(x,b[i],t));
function rbc(s,T,k){gb();use('rbc',{U:1e-6,cells:X.cells});inst({v:X.empty},72*28*6,X.ncell,gl.TRIANGLES);resolve({kd:nrm([-.5,.7,.65]),kc:[1.15,.98,.84],fd:nrm([.7,-.5,.3]),fc:[.14,.30,.20],ac:[.08,.08,.06],aoR:.09,aoS:.9,spec:.55,bga:0});
 // plasma-filled glass of the capillary behind and in front
 bind(RT.acc,false);depth(false);const b=ss(-5.9,-5.2,s);if(s<-4.7){blend('over');use('vessel',{dim:.55*b});gl.uniform1f(cur.u.dim[0],.5*b);inst(B.vessels,4,3000)}over(dof(.028,1.),k)}
function city(s,T,o){const W=cW;gb();const vis=1-ss(4.55,5.05,s);const fo=Math.min(.16,.6*W),off=[0,-fo,GZ];
 const see=1-ss(-2.2,-1.75,s)*.93,dil=.72+.06*Math.sin(T*.7);const cat=s<2.2;
 if(cat){if(s>-1.9){use('mesh',{M:Mcat,U:.01});gl.bindVertexArray(B.cat.v);gl.drawElements(gl.TRIANGLES,B.cat.n,gl.UNSIGNED_INT,0)}
  if(s<1.6){const eyes=[[[0,0,0],1],[[-4.1,0,0],-1]];for(const [ec,side] of eyes){use('eye',{M:Mcat,U:.01,ec,side,blink:o.blink??0,see:side>0?see:0,dil});inst({v:X.empty},4,1)}
   const n=s>.9?60000:s>.35?160000:B.fur.n;const Lk=nrm([-.45,.65,.65]),Lr=nrm([-.75,.35,-.55]);use('fur',{M:Mcat,U:.01,wd:s>.9?.05:s>.35?.034:.021,Lk,Lr,whisk:0});inst(B.fur,10,n);if(s<.8){use('fur',{M:Mcat,U:.01,wd:.016,Lk,Lr,whisk:1});inst(B.whisk,10)}}}
 if(s>-1.75){use('box',{M:Muv,off,gz:GZ});gl.disable(gl.CULL_FACE);gl.bindVertexArray(B.boxes.v);gl.drawArraysInstanced(gl.TRIANGLES,0,30,B.boxes.n);
  if(s>.3){use('ground',{M:Muv,gz:GZ,nyc:X.nyc,su:[0,-fo]});inst({v:X.empty},4,1)}
  if(s>.0&&s<3.6){const up=viewOf([0,0,1]);use('tube',{U:1,zoff:GZ,M:Muv,col:[.055,.042,.036],snow:.9,upv:up});inst(B.trees,4);if(s<2.4){use('tube',{U:1,zoff:0,M:Muv,col:[.02,.02,.022],snow:.9,upv:up});inst(B.ladder,4)}}}
 const hz=ss(2.0,3.4,s),fogk=s<.3?0:W<2000?lerp(.20,.10,hz)*ss(.3,1.2,s):.06;
 resolve({kd:nrm(viewOf(nrm([-.35,-.45,.8]))),kc:[.10,.135,.225],fd:nrm(viewOf([0,0,1])),fc:[.030,.042,.080],ac:[.020,.023,.036],aoR:.035,aoS:s<-.6?.5:.95,spec:.12,bg0:[.045,.040,.050],bg1:[.026,.028,.044],fog:fogk,fz0:s<1.5?1.1:.8,fogc:[.052,.043,.050],bga:1});
 bind(RT.l,false);depth(true);add();
 if(s>1.2){use('pts',{mode:3,M:ID,off:[0,0,GZ+5.5],U:1,gain:lerp(.85,1.7,ss(2.6,3.7,s))*lerp(1,.55,ss(4.2,4.8,s)),tile:[0,0,0],mlim:0,scl:0});pts(B.lamps);if(s<4.3){use('pts',{mode:4,M:Muv,off:[0,0,GZ+5.8],U:1,gain:.9*(1-ss(3.5,4.3,s)),tile:[0,0,0],mlim:0,scl:0});pts(B.cars)}}
 if(s>-.75&&s<3.4){blend('over');for(const e of[0,1,2]){const L0=Math.pow(3,Math.floor(Math.log(W*1.2)/Math.log(3))+e),f=1;const ph=Math.log(W*1.2)/Math.log(3);const fr=ph-Math.floor(ph);const al=(e===0?1-fr:e===2?fr:1);use('snow',{M:ID,box:L0*1.5,alpha:.85*al*ss(-.75,-.1,s)*(1-ss(2.7,3.4,s))});gl.bindVertexArray(X.empty);gl.drawArrays(gl.POINTS,0,Math.max(0,Math.round((e+1-fr)*5000-2400)))}}
 gl.depthMask(true);const t=s<.6||s>1.2&&s<2.9?dof(s<.6?.012:.010,s<.6?1.02:1.):RT.l.t[0];over(t,vis);
 const c=win(s,3.45,3.9,3.98,4.55);if(c>0){bind(RT.half);blend(null);depth(false);use('cloud',{a:c});quad();over(RT.half.t[0],c)}}
const AU=1.496e11,PC=3.0857e16;
function space(s,T,Vo){V=Vo;const W=cW;bind(RT.acc,false);depth(false);add();
 if(s>6.3){const m=6.3+ss(17.5,18.4,s)*0+Math.max(0,s-17.3)*3.2;use('pts',{mode:0,M:ID,off:[0,0,0],U:PC,gain:1.25*ss(6.3,7.2,s)*(1-ss(18.9,19.6,s))*lerp(1,.35,ss(17.6,18.6,s)),mlim:m,tile:[0,0,0],scl:0});if(s<19.6)pts(B.stars);
  const g=sky.enu2gal,M=[g[0][0],g[0][1],g[0][2],g[1][0],g[1][1],g[1][2],g[2][0],g[2][1],g[2][2]];const GI=[g[0][0],g[0][1],g[0][2],g[1][0],g[1][1],g[1][2],g[2][0],g[2][1],g[2][2]];
  if(s<22){const gg=Math.exp(lerp(lerp(-2.5,3.0,ss(17.9,19.6,s)),-1.85,ss(19.8,21.2,s)));use('pts',{mode:1,M:GI,off:[0,0,0],U:PC*1e3,gain:gg*ss(6.5,7.4,s)*(1-ss(21.3,22.0,s)),mlim:0,tile:[0,0,0],scl:0});pts(B.galaxy)}
  if(s>19.5&&s<25){blend('over');const k=ss(19.5,20.6,s)*(1-ss(24.2,24.9,s));const D=(c,n,r,sd,q=1)=>{use('disc',{U:1,M:GI,one:1,c0:c,n0:n,r0:r,sd,gain:(s>21.7?.95:.62)*k*q});inst({v:X.empty},4,1)};
   const kp=PC*1e3;D(fromGal([8.2*kp,0,0]),fromGal([0,0,1]),17*kp,.1,1.1);D(raDec(10.68,41.27,2.42e22),nrm(raDec(10.68+62,41.27-40,1)),21*kp*1.15,.7,1.1);D(raDec(23.46,30.66,2.65e22),nrm(raDec(60,60,1)),9*kp,.8,.8);D(raDec(80.9,-69.8,1.54e21),nrm(raDec(40,-20,1)),4.6*kp,.3,.45);D(raDec(13.2,-72.8,1.9e21),nrm(raDec(100,10,1)),2.8*kp,.4,.4)}
  if(s>21.6&&s<25.6){add();const box=1.23e25;use('disc',{U:box,M:ID,one:0,gain:2.6*ss(21.6,22.6,s)*(1-ss(23.9,24.7,s))});inst(B.gals,4)}
  if(s>23.2){add();const go=(box,k,scl)=>{if(k<=0)return;const dens=cl((cW/box)**.5,.6,1.)*Math.min(1,1.25*box/cW);for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){const c=!x&&!y&&!z;const n=c?1500000:200000;if(!c){const v=viewOf([x,y,z].map(q=>q*box/cW)),rr=box/cW*.9,zz=1-v[2];if(zz<-rr||Math.abs(v[0])>.5*zz+rr*1.2||Math.abs(v[1])>.29*zz+rr*1.2)continue}use('pts',{mode:2,M:ID,off:[0,0,0],U:box,gain:.17*k*dens*(c?1:7.5)*(box>5e25?1.7:1),tile:[x,y,z],mlim:0,scl});pts(B.web,n)}};
   go(1.23e25,ss(23.2,24.0,s)*(1-ss(25.55,25.95,s)),.16);go(1.15e26,ss(25.45,25.9,s)*(1-ss(26.35,26.62,s)),.75)}
 }
 // solar system
 if(s>8.4&&s<16.2){add();const names=['Mercury','Venus','Earth','Mars','Jupiter','Saturn','Uranus','Neptune'],col=[[.75,.62,.52],[1.,.82,.52],[.35,.62,1.],[1.,.38,.18],[1.,.72,.48],[.98,.84,.55],[.48,.90,.92],[.32,.48,1.]];const k=ss(9.6,10.7,s)*(1-ss(13.6,14.6,s));if(k>0)X.orb.forEach((b,i)=>{use('line',{U:AU,gain:.85*k*(i<4?1-.75*ss(12.2,13,s):1),px:1.7*WW/1920,col:col[i],seg:720});inst(b,4)});
  const f=1-ss(14.2,16,s);const d=Math.hypot(...sky.sun.map(x=>x*AU/W-0));glow(sky.sun,AU,[1.5*f,1.12*f,.72*f],.55*lerp(1,.35,ss(11,14,s)),lerp(.018,.006,ss(10.6,13.5,s)),.55);
  if(s>9.3)names.forEach((n,i)=>{const p=n==='Earth'?[0,0,0]:sky.planets[n];const q=k*(n==='Earth'?1.1:1);if(q>0)glow(p,AU,col[i].map(x=>x*q),.018*(i>3?1.5:1),.05)});
  const v=win(s,12.7,13.1,14.2,14.7);if(v>0)glow(sky.voyager,1,[1*v,.9*v,.7*v],.02,.06,.5)}
 if(s<10){const R=6.371e6,k=ss(4.35,4.6,s)*(1-ss(9.2,9.8,s));bind(RT.acc,false);depth(false);blend('over');
  if(s>7.6){use('ball',{c0:sky.moon.map(x=>x/W),R:1.7374e6*Math.max(1,1)/W,sun:nrm(sky.sun),kind:0});quad()}
  use('earth',{em:X.earth,sun:nrm(sky.sun),moon:nrm(sky.moon),R,lit:1.0});if(k>0){bind(RT.acc,false);blend('over');quad()}
  if(s>8.3){add();glow([0,0,-R],1,[.25*k,.45*k,.9*k],.02,.05)}
  if(s>8.2){add();const q=ss(8.2,8.8,s)*(1-ss(9.5,10,s));glow(sky.moon,1,[.55*q,.54*q,.5*q],.014,.09)}}
 if(s>25.2){add();const k=ss(25.2,26.5,s);glow([0,0,0],1,[0,0,0],.1,.1)}
}
function post(o){let src=RT.acc.t[0],sw=WW,sh=HH;depth(false);blend(null);RT.b.forEach((b,i)=>{bind(b,false);use('down',{t0:src,px:[1/sw,1/sh],th:i?0:.75});quad();src=b.t[0];sw=b.w;sh=b.h});blend('add');for(let i=RT.b.length-1;i>0;i--){bind(RT.b[i-1],false);use('copy',{t0:RT.b[i].t[0],k:.85});quad()}blend(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,WW,HH);cr=[WW,HH];use('post',{t0:RT.acc.t[0],b0:RT.b[0].t[0],bl:.16,expo:(o.expo??1)*1.12,fade:o.fade??1});quad()}
