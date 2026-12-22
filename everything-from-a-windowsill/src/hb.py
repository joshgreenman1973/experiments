from common import *; import gzip
A=[]
for l in gzip.open(DL+'a1.gz','rt'):
    if l.startswith(('ATOM','HETATM')):
        f=l.split()
        A.append((f[2],f[3].strip('"'),f[5],f[18] if len(f)>18 else f[6],float(f[10]),float(f[11]),float(f[12]),f[6]))
print(A[0],A[-1],len(A)); A=[a for a in A if a[2]!='HOH' and a[2]!='PO4']
P=np.array([a[4:7] for a in A]); hem=np.array([a[2]=='HEM' for a in A]); nm=np.array([a[1] for a in A]); el=[a[0].upper() for a in A]
fe=[i for i in range(len(A)) if el[i]=='FE']; i0=fe[0]; O=P[i0]
d=np.linalg.norm(P-O,axis=1); mine=hem&(d<11)
N=[P[i] for i in range(len(A)) if mine[i] and nm[i] in('NA','NB','NC','ND')]; print(len(N),'N')
c=np.mean(N,0); _,_,vt=np.linalg.svd(np.array(N)-c); z=vt[2]
com=P.mean(0); z=z if z@(com-O)<0 else -z      # look at the heme from outside the molecule
x=N[0]-O; x-=z*(x@z); x/=np.linalg.norm(x); y=np.cross(z,x); Q=(np.stack([x,y,z])@(P-O).T).T
T={'C':0,'N':1,'O':2,'S':3,'FE':4}; t=np.array([T.get(e,0) for e in el])
ch=np.array([a[7] for a in A]); ca=np.array([i for i in range(len(A)) if nm[i]=='CA' and ch[i] in 'ABCD'])
# chain of each atom (hemes included) = chain of nearest alpha carbon
cid=np.array(['ABCD'.index(ch[ca[np.argmin(((Q[ca]-q)**2).sum(1))]]) for q in Q]); print(np.bincount(cid))
save('hb',np.c_[Q,t,cid,hem*1.+mine*1.])
m=np.where(mine)[0]; B=[]
for a in range(len(m)):
    for b in range(a):
        r=np.linalg.norm(Q[m[a]]-Q[m[b]])
        if r<(2.35 if 4 in(t[m[a]],t[m[b]]) else 1.75): B.append(np.r_[Q[m[a]],Q[m[b]]])
save('hembonds',B); print('com',Q.mean(0),'rad',np.linalg.norm(Q-Q.mean(0),axis=1).max())
ca=np.array([i for i in range(len(A)) if nm[i]=='CA']); save('hbca',np.c_[Q[ca],cid[ca]])
