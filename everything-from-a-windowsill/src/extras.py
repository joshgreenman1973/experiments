# retina vessel network, park trees, fire escape, traffic
from common import *; from scipy.spatial import Voronoi
rng=np.random.default_rng(21); seg=[]   # x0,y0,x1,y1,w0,w1,kind   (micrometres)
def curve(a,b,w0,w1,k,n=8,j=.13):
    a,b=np.array(a),np.array(b); d=b-a; L=np.linalg.norm(d); nrm=np.array([-d[1],d[0]]); s=np.linspace(0,1,n+1); c1,c2=rng.normal(0,j,2)
    off=(np.sin(s*np.pi)*c1+np.sin(2*s*np.pi)*c2*.6)[:,None]*nrm; p=a+d*s[:,None]+off; w=w0+(w1-w0)*s
    for i in range(n): seg.append([*p[i],*p[i+1],w[i],w[i+1],k])
def net(sp,R,w,k,center=False,hole=0):
    n=int((2*R/sp)**2); g=int(2*R/sp); x=(np.stack(np.meshgrid(np.arange(g),np.arange(g)),-1).reshape(-1,2)+.5+rng.uniform(-.38,.38,(g*g,2)))*sp-R; V_=Voronoi(x); v=V_.vertices.copy(); E=[r for r in V_.ridge_vertices if min(r)>=0]
    if center:
        m=[(np.linalg.norm((v[a]+v[b])/2),i) for i,(a,b) in enumerate(E) if np.linalg.norm(v[a]-v[b])>sp*.6]; i=min(m)[1]; a,b=v[E[i][0]],v[E[i][1]]; c=(a+b)/2; d=b-a; t=np.arctan2(d[1],d[0]); ro=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]); v=(v-c)@ro.T
    for i2,(a,b) in enumerate(E):
        if max(np.abs(v[a]).max(),np.abs(v[b]).max())<R*1.1 and np.linalg.norm((v[a]+v[b])/2)>=hole:
            ce=center and i2==i; f=np.clip(1.25-np.linalg.norm((v[a]+v[b])/2)/R,0,1); curve(v[a],v[b],w,w,k+1-f if k==0 else k,1 if ce else 10,0 if ce else .16)
net(95,1500,9.5,0,True)
disc=np.array([-5200.,-3600.])
def tree(p,a,w,L,dep):
    if w<11 or dep>9: return
    for i in range(3):
        q=p+L/3*np.array([np.cos(a),np.sin(a)]); 
        if np.linalg.norm(q)<170+w: a+=.7; q=p+L/3*np.array([np.cos(a),np.sin(a)])
        curve(p,q,w,w*.96,1 if ar else 2,6,.05); p=q; w*=.96; a+=rng.normal(0,.13)
        if rng.random()<.75: tree(p,a+rng.choice([-1,1])*rng.uniform(.6,1.1),w*rng.uniform(.35,.6),L*.62,dep+1)
    b=rng.uniform(.25,.5); tree(p,a+b,w*.78,L*.86,dep+1); tree(p,a-b*1.1,w*.7,L*.8,dep+1)
for i in range(11):
    ar=i%2; a=i/11*2*np.pi+rng.normal(0,.12); tree(disc+260*np.array([np.cos(a),np.sin(a)]),a,rng.uniform(95,150)*(1 if ar else 1.3),3000,0)
seg=np.array(seg); t=seg[:,6]>=1
for c in (0,2):   # big vessels bend around the capillary at the centre
    q=seg[t][:,c:c+2]; r_=np.linalg.norm(q,axis=1,keepdims=True); a_=np.where(t)[0]; seg[a_[:,None],[[c,c+1]]]=q/r_*np.sqrt(r_**2+330**2)
print(len(seg)); save('vessels',seg)
# trees, metres in (u,v,z) from ground
T=[]
def br(p,d,L,r,k):
    q=p+d*L; T.append([*p,*q,r,r*.68]); 
    if k==0: return
    for _ in range(3 if k>2 else 2+(rng.random()<.5)):
        e=d*.75+rng.normal(0,.5,3)+np.array([0,0,.16]); br(q,e/np.linalg.norm(e),L*rng.uniform(.62,.82),r*.62,k-1)
for i in range(120):
    if i<100: u,v=rng.uniform(-120,180),rng.uniform(-205,-36)
    else: u,v=(i-110)*14+5,-6.3
    if i>=100 and abs(u)<9: continue
    br(np.array([u,v,0.]),np.array([rng.normal(0,.05),rng.normal(0,.05),1.]),rng.uniform(2.6,4.2) if i<100 else 2.6,rng.uniform(.18,.34) if i<100 else .12,5 if i<100 else 4)
print('tree segs',len(T)); save('trees',T)
# traffic: u,v,dir(0 along u,1 along v),speed,phase,red
C=[]
for _ in range(5000):
    k=rng.random()<.62; n=rng.integers(-60,90); m=rng.integers(-9,8); d=rng.choice([-1,1])
    if k: u,v=rng.uniform(-6000,9000),m*232-14+d*3.5
    else: u,v=n*80.5-40+d*2,rng.uniform(-2000,1800)
    C.append([u,v,0 if k else 1,d*rng.uniform(5,11),0,0])
save('cars',C)
# nucleus: 56 nucleons relaxed into a ball, first one (a proton) at the origin
x=rng.normal(0,2,(56,3))
for _ in range(1500):
    d=x[:,None]-x[None]; r=np.linalg.norm(d,axis=-1)+np.eye(56); f=(np.maximum(1.75-r,0)*(1-np.eye(56)))[...,None]*d/r[...,None]; x+=.25*f.sum(1)-.012*x
i=np.argmin(np.abs(np.linalg.norm(x,axis=1)-3.2)+(x[:,2]<0)*9-x[:,2]*.4); x[[0,i]]=x[[i,0]]; o=x[0].copy(); k=np.zeros(56); k[rng.permutation(55)[:25]+1]=1; k[0]=1
save('nucleus',np.c_[x-o,k]); print('nuc offset',-o,'max r',np.linalg.norm(x,axis=1).max())
