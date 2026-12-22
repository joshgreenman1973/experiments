from common import *; import json; from PIL import Image,ImageDraw; from scipy.ndimage import map_coordinates,gaussian_filter
rng=np.random.default_rng(7)
def rings(g):
    for f in g['features']:
        c=f['geometry']['coordinates']; name=f['properties'].get('BoroName') or f['properties'].get('boro_name') or f['properties'].get('BoroCode')
        for poly in (c if f['geometry']['type']=='MultiPolygon' else [c]): yield name,poly
boro=[(n,[np.array(r) for r in p]) for n,p in rings(json.load(open(DL+'boro.geojson')))]; print(set(n for n,_ in boro), len(boro))
land=[p for _,p in rings(json.load(open(DL+'ne_land.geojson')))]
H=40000; N=4000                                   # NYC mask, 20 m px
def raster(polys,half,n,val=1,img=None):
    img=img or Image.new('L',(n,n)); d=ImageDraw.Draw(img)
    for p in polys:
        for i,r in enumerate(p):
            r=np.array(r); e,no=ll2en(r[:,0],r[:,1]); 
            if len(e)>2 and np.hypot(e,no).min()<half*3: d.polygon(list(zip((e/half+1)*n/2,(1-no/half)*n/2)),fill=0 if i else val)
    return img
ids={n:i+1 for i,n in enumerate(sorted(set(n for n,_ in boro)))}; print(ids)
im=Image.new('L',(N,N))
for n,p in boro: raster([p],H,N,ids[n],im)
nyc=np.array(im)
nel=np.array(raster(land,H,N))
# Natural Earth is coarse near New York: trust the borough file inside the city, NE elsewhere
b=nyc>0; near=gaussian_filter(b.astype(float),30)>.02
ee,nn=np.meshgrid((np.arange(N)+.5)/N*2*H-H,H-(np.arange(N)+.5)/N*2*H)
def at(m,e,n): 
    i=((H-n)/(2*H)*N).astype(int); j=((e+H)/(2*H)*N).astype(int); ok=(i>=0)&(i<N)&(j>=0)&(j<N); r=np.zeros(np.shape(e),m.dtype); r[ok]=m[i[ok],j[ok]]; return r
# New Jersey's Hudson shore, sketched
nj=[(-74.26,40.50),(-74.20,40.63),(-74.14,40.645),(-74.075,40.655),(-74.06,40.69),(-74.034,40.705),(-74.028,40.735),(-74.022,40.76),(-73.975,40.825),(-73.93,40.89),(-73.90,40.99),(-74.6,41.1),(-74.6,40.4)]
im2=Image.new('L',(N,N)); raster([[nj]],H,N,1,im2); njm=np.array(im2)>0
e0,n0=ll2en(-73.95,40.9)
other=(nel>0)&~b&(~near|(nn>14500)&(ee>3000)|(ee>21500))
landm=(b|njm&~b|other); lab=np.where(b,nyc,np.where(landm,9,0)).astype(np.uint8)
Image.fromarray((landm*120+b*100).astype(np.uint8)).resize((1000,1000)).save(OUT+'nyc.png')
mh=[k for n,k in ids.items() if str(n).startswith('Man') or n==1][0]
Image.fromarray((landm*255).astype(np.uint8)).save(OUT+'mask.png')
def ll(lat,lon): a,b_=ll2en(lon,lat); return np.array([float(a),float(b_)])
CP=[ll(40.7681,-73.9819),ll(40.7644,-73.9730),ll(40.7969,-73.9493),ll(40.8006,-73.9582)]
def inpoly(e,n,P):
    r=np.zeros(np.shape(e),bool); 
    for i in range(len(P)):
        a,c=P[i],P[i-1]; r^=((a[1]>n)!=(c[1]>n))&(e<(c[0]-a[0])*(n-a[1])/(c[1]-a[1]+1e-9)+a[0])
    return r
PP=[ll(40.6726,-73.9700),ll(40.6613,-73.9797),ll(40.6510,-73.9720),ll(40.6555,-73.9620),ll(40.6635,-73.9630)]
def park(e,n): 
    u=e*U[0]+n*U[1]; v=e*V[0]+n*V[1]
    return inpoly(e,n,CP)|inpoly(e,n,PP)|((v<-26)&(v>-215)&(u>-130)&(u<190))
mid,mid2,dtn,lic,bkd,jc=ll(40.7565,-73.9790),ll(40.7495,-73.9900),ll(40.7085,-74.0110),ll(40.7475,-73.9430),ll(40.6930,-73.9860),ll(40.7190,-74.0350)
gs=lambda e,n,c,s:np.exp(-((e-c[0])**2+(n-c[1])**2)/2/s**2)
def tall(e,n): return 1.*gs(e,n,mid,800)+.6*gs(e,n,mid2,600)+1.05*gs(e,n,dtn,480)+.6*gs(e,n,lic,350)+.6*gs(e,n,bkd,420)+.65*gs(e,n,jc,420)
B=[]   # u,v,z0, du,dv,dz, seed, kind
def add(u,v,z,du,dv,dz,k=0): B.append((u,v,z,du,dv,dz,rng.random(),k))
SU,SV=80.5,232.
for i in range(-130,200):
    for j in range(-24,26):
        u0,v0=i*SU-40,j*SV
        ec,nc=np.array([u0+SU/2,v0+SV/2])@np.array([U,V])
        l=at(lab,np.array([ec]),np.array([nc]))[0]
        if l==0 and at(lab,np.array([ec+60,ec-60]),np.array([nc,nc])).max()==0: continue
        R=np.hypot(ec,nc)
        if l not in(0,mh) and R>5200: continue
        if l==0: l=mh
        T=tall(ec,nc); fine=R<900
        for side in(0,1):
            v=v0+(0 if j!=0 else 0); vend=v0+SV-28
            while v<vend-5:
                w=rng.uniform(7,9) if fine else (rng.uniform(16,34) if T<.25 else rng.uniform(28,60))
                w=min(w,vend-v); d=rng.uniform(22,28)
                uu=u0+9+(d/2 if side==0 else SU-18-d/2); e,n=np.array([uu,v+w/2])@np.array([U,V])
                lb=at(lab,np.array([e]),np.array([n]))[0]
                if lb and not park(e,n):
                    t=tall(e,n); h=rng.choice([13,16.5,16.5,19.5,19.5,22.5]) if l==mh else rng.choice([8,10,10,13,16])
                    if l==mh and t<.2 and rng.random()<(.03 if R<700 else .1): h=rng.uniform(30,65)
                    if t>.08: h=max(h,rng.gamma(2.6,1)*t*56*(1.5 if rng.random()<.12 else 1)+10); h=min(h,290)
                    if v0==0 and abs(u0+40)<130 and v<20: h=19.5
                    if v0<0 and v0>-700 and abs(uu)<420: h=min(h,20)
                    add(uu,v+w/2,0,d,w-.15,h)
                    if h>70: add(uu,v+w/2,h,d*.62,w*.62,h*.28); 
                    if h>150: add(uu,v+w/2,h*1.28,d*.3,w*.3,h*.16)
                v+=w
def tower(lat,lon,tiers):
    e,n=ll(lat,lon); u,v=e*U[0]+n*U[1],e*V[0]+n*V[1]
    B[:]=[x for x in B if abs(x[0]-u)>45 or abs(x[1]-v)>50]
    for z0,z1,a,c in tiers: add(u,v,z0,a,c,z1-z0,2)
tower(40.7484,-73.9857,[(0,25,58,125),(25,95,48,90),(95,260,38,62),(260,320,32,42),(320,381,15,15),(381,443,3,3)])
tower(40.7127,-74.0134,[(0,60,62,62),(60,220,58,58),(220,417,48,48),(417,541,3,3)])
tower(40.7516,-73.9755,[(0,70,58,58),(70,200,34,34),(200,255,22,22),(255,319,6,6)])
tower(40.7615,-73.9718,[(0,426,28,28)]); tower(40.7661,-73.9810,[(0,472,22,30)]); tower(40.7530,-73.9787,[(0,180,55,60),(180,330,42,42),(330,427,16,16)])
tower(40.7648,-73.9776,[(0,435,18,24)]); tower(40.7540,-74.0010,[(0,220,50,50),(220,387,36,36)])
B=np.array(B); print('boxes',len(B)); save('boxes',B)
# --- street lamps + lit windows seen from above: one grid per neighbourhood
pts=[]
def grid(e,n,l):
    cell=np.floor(np.c_[e,n]/2600+.35*np.sin(np.c_[n,e]/1700)); h=np.abs(np.sin(cell[:,0]*12.9898+cell[:,1]*78.233)*43758.5453)%1
    a=np.where(l==mh,np.radians(29),np.radians(np.where(h<.35,29,np.where(h<.6,-12,h*90))))
    a=np.where((l==mh)|(np.hypot(e,n)<2200),np.radians(29),a)
    s,c=np.sin(a),np.cos(a); u=e*s+n*c; v=e*c-n*s; pu,pv=80.5,np.where(l==mh,232,180.); k=rng.random(len(e))<.5
    ou=np.where(l==mh,-40,0)
    av=rng.random(len(e))<.06
    u2=np.where(k,np.round((u-ou)/pu)*pu+ou+rng.normal(0,3,len(e)),u); v2=np.where(k,v,np.round((v+14)/pv)*pv-14+rng.normal(0,5,len(e)))
    return u2*s+v2*c,u2*c-v2*s,k
M=3600000; r=H*np.sqrt(rng.random(M))*rng.random(M)**.35; t=rng.random(M)*6.2832; e,n=r*np.cos(t),r*np.sin(t); l=at(lab,e,n); w=(np.maximum(r,3000)/H)**.55
dens=np.where(l==mh,1.,np.where(l==9,.42*np.exp(-r/26000)+.05,.72)); keep=(l>0)&(rng.random(M)<dens)
e,n,l,r=e[keep],n[keep],l[keep],r[keep]; e,n,k=grid(e,n,l); ok=(at(lab,e,n)>0)&(~park(e,n)|(rng.random(len(e))<.05)); e,n,k,r,l=e[ok],n[ok],k[ok],r[ok],l[ok]
br=rng.gamma(1.5,.6,len(e))*(1+3*tall(e,n))*np.where(k,.75,1.5)
print('lamps',len(e)); pm=rng.permutation(len(e))[:900000]; 
# bridges
BR=[((40.7114,-73.9775),(40.7130,-73.9630)),((40.7055,-73.9960+.001),(40.7000,-73.9875)),((40.7130,-73.9950),(40.7000,-73.9860)),((40.7610,-73.9640),(40.7505,-73.9440)),((40.8500,-73.9440),(40.8535,-73.9630)),((40.6035,-74.0560),(40.6090,-74.0350)),((40.7960,-73.9290),(40.7790,-73.9190))]
q=[]
for a,c in BR:
    a,c=ll(*a),ll(*c); s=np.linspace(0,1,260)[:,None]; x=a+(c-a)*s; q.append(np.c_[x,np.full(260,2.2),np.full(260,.2)])
L=np.concatenate([np.c_[e,n,br,rng.random(len(e))][pm]]+q); save('lamps',L)
# --- log-polar Earth map, 3 km..20000 km: R lights, G land, B day albedo
cit=np.loadtxt(OUT+'cities.csv',delimiter=','); NA,NR=6144,4096; R0,R1=3e3,1.95e7
acc=np.zeros(NA*NR); lr=np.log(R1/R0)
def dep(e,n,w,sp):
    r=np.hypot(e,n); r=np.maximum(r,1); ok=(r>R0)&(r<R1); i=np.floor((np.arctan2(n,e)/(2*np.pi)%1)*NA).astype(int)%NA; j=(np.log(np.maximum(r,R0)/R0)/lr*NR).astype(int)
    np.add.at(acc,(j*NA+i)[ok],w[ok]) if False else None
    acc[:]+=np.bincount((j*NA+i)[ok&(j<NR)],w[ok&(j<NR)],NA*NR)
ce,cn=ll2en(cit[:,0],cit[:,1]); pop=np.maximum(cit[:,2],300); rr=np.hypot(ce,cn); 
sel=rr>np.where(pop>2e5,34000,27000); ce,cn,pop,rr=ce[sel],cn[sel],pop[sel],rr[sel]; mm=rr<6e6
k=np.minimum(np.ceil(pop/900*np.where(rr<2e5,14,np.where(mm,1.5,.12))),12000).astype(int); ix=np.repeat(np.arange(len(k)),k); print('city lights',len(ix))
sg=(180*pop**.27)[ix]*rng.gamma(1.6,.75,len(ix)); th=rng.random(len(ix))*6.2832; dep(ce[ix]+sg*np.cos(th),cn[ix]+sg*np.sin(th),(pop**.86/k)[ix],0)
nb=np.sin(e/1900+2*np.sin(n/2300))*np.sin(n/1500+1.7*np.sin(e/2700)); wt=np.exp(.55*nb)*np.where(l==mh,2.6,np.where(l==9,.9,.62))*(1+2.5*tall(e,n))
dep(e,n,6.6*8.5e6**.86/len(e)*wt,0)
rad=R0*np.exp((np.arange(NR)+.5)/NR*lr); area=(2*np.pi*rad/NA)*(rad*lr/NR); A=acc.reshape(NR,NA)/area[:,None]*1e6
A=.6*A+.4*np.stack([gaussian_filter(A,3)])[0]
print('light pct',np.percentile(A,[50,90,99,99.9])); 
ang=(np.arange(NA)+.5)/NA*2*np.pi
def pol(img,half,r): 
    n=img.shape[0]; x=r[:,None]*np.cos(ang); y=r[:,None]*np.sin(ang); return map_coordinates(img,[(1-y/half)*n/2-.5,(x/half+1)*n/2-.5],order=1,mode='nearest')
Lm=np.zeros((NR,NA),np.float32); half=40000.
Lm[rad<38000]=pol(gaussian_filter(landm.astype(np.float32),.7),H,rad[rad<38000]); lo=38000.
while lo<1.2e7:
    half=lo*3.4; g=np.array(raster(land,min(half,1.6e7),4096)).astype(np.float32); s=(rad>=lo)&(rad<min(lo*3.2,1.6e7)); Lm[s]=pol(g,min(half,1.6e7),rad[s]); lo*=3.2
# far side etc from equirectangular NASA images
d=rad/6371000; la=np.radians(LAT); sl=np.sin(la)*np.cos(d)[:,None]+np.cos(la)*np.sin(d)[:,None]*np.sin(ang); lat=np.arcsin(np.clip(sl,-1,1)); lon=np.radians(LON)+np.arctan2(np.cos(ang)*np.sin(d)[:,None]*np.cos(la),np.cos(d)[:,None]-np.sin(la)*sl)
I=DL+'x_three-globe-2.45.7/package/example/img/'
def eq(f,blur=0): im=np.array(Image.open(I+f).convert('L')).astype(np.float32); h,w=im.shape; return map_coordinates(im,[(.5-lat/np.pi)*h-.5,((lon/2/np.pi+.5)%1)*w-.5],order=1,mode='grid-wrap')
nt=np.clip(eq('earth-night.jpg')-70,0,255)/185; day=eq('earth-blue-marble.jpg')/255; Lf=1-np.clip(eq('earth-water.png')/255*1.2,0,1)
f=np.clip((np.log(rad)-np.log(9e6))/.3,0,1)[:,None]; Lm=Lm*(1-f)+Lf*f
A8=np.clip(np.log1p(np.minimum(A,1.2e5)*.0005)/np.log(61)*255,0,255)
g=np.clip((np.log(rad)-np.log(1.2e6))/1.0,0,1)[:,None]; A8=A8*(1-g*.55)+np.sqrt(nt)*235*g*.75
Image.fromarray(np.stack([A8,Lm*255,np.clip(day*255,0,255)],-1).astype(np.uint8)).save(OUT+'earth.png',compress_level=1)
