# small particle-mesh gravity simulation -> cosmic web
from common import *; import scipy.fft as F
n=144; rng=np.random.default_rng(11); w=dict(workers=2)
k=np.fft.fftfreq(n)*n; kx,ky,kz=np.meshgrid(k,k,k[:n//2+1],indexing='ij'); k2=kx**2+ky**2+kz**2; k2[0,0,0]=1; kk=np.sqrt(k2)
q=kk*2*np.pi/400/.7/.2; Tk=np.log(1+2.34*q)/(2.34*q)*(1+3.89*q+(16.1*q)**2+(5.46*q)**3+(6.71*q)**4)**-.25
d=F.rfftn(rng.normal(size=(n,)*3).astype(np.float32),**w)*np.sqrt(kk)*Tk*np.exp(-k2/(n*.33)**2); d[0,0,0]=0
tp=2*np.pi/n; psi=np.stack([F.irfftn(1j*K*d/k2/tp,s=(n,)*3,**w) for K in(kx,ky,kz)]); psi/=psi.std()
g=np.stack(np.meshgrid(*[np.arange(n)]*3,indexing='ij')).astype(np.float32); a0=.35; x=(g+a0*psi).reshape(3,-1); v=(psi*a0).reshape(3,-1)
def cic(x):
    i=np.floor(x).astype(int); f=x-i; return i,f
steps=26; a=a0; da=np.log(3.9/a0)/steps
for s in range(steps):   # d/dln D, EdS-like
    i,f=cic(x); rho=np.zeros(n**3)
    W=[]
    for c in range(8):
        o=[(c>>j)&1 for j in range(3)]; w8=np.prod([f[j] if o[j] else 1-f[j] for j in range(3)],0); id=((i[0]+o[0])%n)*n*n+((i[1]+o[1])%n)*n+(i[2]+o[2])%n; W.append((id,w8)); rho+=np.bincount(id,w8,n**3)
    r=F.rfftn((rho.reshape((n,)*3)-1).astype(np.float32),**w); acc=np.stack([F.irfftn(1j*K*r/k2/tp,s=(n,)*3,**w).ravel() for K in(kx,ky,kz)])
    ac=sum(acc[:,id]*w8 for id,w8 in W); v+=da*(1.5*ac-.5*v); x+=da*v
i,f=cic(x); id=(i[0]%n)*n*n+(i[1]%n)*n+i[2]%n; den=np.bincount(id,minlength=n**3)[id]
c=np.where((den>18)&(den<30))[0][5]; X=((x-x[:,[c]])/n+.5)%1-.5
pm=rng.permutation(n**3)[:1500000]; save('web',np.c_[X.T,np.log(den)][pm]); print('dens pct',np.percentile(den,[10,50,90,99]))
