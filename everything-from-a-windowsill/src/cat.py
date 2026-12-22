from common import *; from skimage.measure import marching_cubes
rng=np.random.default_rng(3)
# head centred coordinates, cm. X right on screen, Y up, Z to camera
E0=np.array([2.05,.55,3.05]); ER=1.22
def ell(p,c,r): q=(p-c)/r; k=np.linalg.norm(q,axis=-1); g=np.linalg.norm(q/r,axis=-1); return k*(k-1)/np.maximum(g,1e-6)
def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def cap(p,a,b,r0,r1): a,b=np.array(a,float),np.array(b,float); ba=b-a; h=np.clip(((p-a)@ba)/(ba@ba),0,1); return np.linalg.norm(p-a-h[...,None]*ba,axis=-1)-(r0+(r1-r0)*h)
def opening(q):   # almond, eye-local 2D; <0 inside
    x,y=q[...,0],q[...,1]; y=y-.22*x; w=1.12; up=.86*np.clip(1-np.abs(x/w)**2.2,0,1)**.8; dn=.72*np.clip(1-np.abs(x/w)**2.,0,1)**.8
    return np.where(y>0,y-up,-y-dn)+np.where(np.abs(x)>w,np.abs(x)-w,0)
def sdf(p):
    P=p.copy(); P[...,0]=np.abs(P[...,0]); x,y,z=P[...,0],P[...,1],P[...,2]
    d=ell(P,[0,.75,-.2],[4.55,3.95,4.5]); d=sm(d,ell(P,[2.7,-.9,1.3],[2.1,1.95,2.2]),1.2)
    d=sm(d,ell(P,[0,-.1,3.5],[.85,1.7,1.45]),1.0); d=sm(d,ell(P,[.78,-1.45,4.0],[1.12,.86,1.1]),.45); d=sm(d,ell(P,[0,-2.3,3.4],[.95,.65,.95]),.5)
    # brow and orbit
    q=P-E0; d=np.maximum(d,-(np.linalg.norm(q-np.array([0,0,.55]),axis=-1)-1.06)*1.) if False else d
    o=opening(q[...,:2]); d=np.maximum(d,-np.maximum(o,-(z-2.2)))
    # ears
    c=np.array([2.95,3.1,-.3]); t=np.array([4.15,7.7,-.5]); ax=(t-c)/np.linalg.norm(t-c); h=(P-c)@ax/np.linalg.norm(t-c); s=P-c-np.outer(((P-c)@ax).ravel(),ax).reshape(P.shape)
    wd=1.95*np.clip(1-h,0,1)**.8; e=np.maximum(np.maximum(np.hypot(s[...,0],s[...,2]*1.6+.25)-wd,-h-.3),h-1)*.8
    ci=np.hypot(s[...,0]-.0,(s[...,2]-.75)*1.35)-wd*.82; e=np.maximum(e,-np.maximum(ci,-(h-.08))); d=sm(d,e,.35)
    # body, sitting
    d=sm(d,cap(p,[0,-2.2,-2.2],[0,-7.5,-3.4],3.3,4.3),1.8); b=ell(p,[0,-10,-4.2],[5.0,6.2,5.0]); b=sm(b,ell(p,[0,-15.5,-8],[7.2,6.,7.5]),3.)
    d=sm(d,b,2.2)
    for s_ in(-1,1): l=sm(cap(p,[s_*2.5,-10,-1.6],[s_*1.75,-18,.4],1.75,1.05),ell(p,[s_*1.75,-18.6,1.2],[1.35,.95,1.8]),.6); d=sm(d,l,.8)
    ts=np.array([[6.6,-17.8,-7],[7.2,-18.4,-2.5],[5.2,-18.6,1.8],[1.8,-18.6,3.3],[-1.6,-18.7,3.6]])
    for a,b_ in zip(ts[:-1],ts[1:]): d=np.minimum(d,cap(p,a,b_,.95,.92))
    return d
def grad(p,h=.03): 
    g=np.stack([sdf(p+np.eye(3)[i]*h)-sdf(p-np.eye(3)[i]*h) for i in range(3)],-1); return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9)
lo,hi=np.array([-9.5,-20.,-16.]),np.array([9.5,8.4,6.4]); st=.16
ax=[np.arange(lo[i],hi[i],st) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=np.stack([sdf(G[i]) for i in range(G.shape[0])])
v,f,_,_=marching_cubes(D.astype(np.float32),0,spacing=(st,)*3); v=v+lo; n=grad(v); print('mesh',len(v),len(f))
tri=v[f]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1); cen=tri.mean(1)
head=np.clip((cen[:,1]+4)/3,0,1); front=np.clip((cen[:,2]+6)/6,0.05,1)
deye=np.minimum(np.linalg.norm(cen-E0,axis=1),np.linalg.norm(cen-E0*[-1,1,1],axis=1)); w=ar*(1+5*head+7*np.clip(1-(deye-1)/2.2,0,1))*front
NS=330000; k=rng.choice(len(f),NS,p=w/w.sum()); a=rng.random((NS,2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a); p=tri[k,0]+a[:,:1]*(tri[k,1]-tri[k,0])+a[:,1:]*(tri[k,2]-tri[k,0]); nn=grad(p)
P=p*[1,1,1]; sx=np.sign(p[:,0]); X=np.abs(p[:,0]); y,z=p[:,1],p[:,2]
hd=np.clip((y+4.2)/2.2,0,1)[:,None]
nose=np.array([0,-.75,5.3]); away=p-nose; away/=np.linalg.norm(away,axis=1,keepdims=True); away[:,2]-=.55
body=np.stack([sx*.25*np.clip(X/3,0,1),-np.ones(NS),.12*np.ones(NS)],1)
ear=(np.clip((y-3.9)/1.2,0,1)*(X>1.6))[:,None]; up=np.stack([sx*.35,np.ones(NS),-.1*np.ones(NS)],1)
c=away*hd+body*(1-hd); c=c*(1-ear)+up*ear; c+=rng.normal(0,.13,(NS,3)); c-=nn*(c*nn).sum(1,keepdims=True); c/=np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-6)
de=np.minimum(np.linalg.norm(p-E0,axis=1),np.linalg.norm(p-E0*[-1,1,1],axis=1)); dn=np.linalg.norm(p-nose,axis=1)
L=.30+.75*np.clip((dn-2)/5,0,1)*hd[:,0]+(1-hd[:,0])*1.25; L*=np.clip((de-.9)/1.6,.22,1); L=np.where(ear[:,0]>.5,.42,L); L*=rng.uniform(.6,1.25,NS)
# drop fur growing inside the eye opening or on nose leather
q=np.stack([X,y],1)-E0[:2]; inside=(opening(q)<.05)&(z>1.5); leather=(X<.50*np.sqrt(np.clip((y+1.07)/.52,0,1)))&(y<-.52)&(z>4.6); ok=~inside&~leather
lift=.30+.25*rng.random(NS); dr=c*np.cos(lift)[:,None]+nn*np.sin(lift)[:,None]
save('fur',np.c_[p,L,dr,rng.random(NS),nn,np.where(leather,1,0)][ok]-np.r_[E0,np.zeros(9)])
save('catv',np.c_[v-E0,n]); f.astype(np.uint32).tofile(OUT+'cati.u32')
