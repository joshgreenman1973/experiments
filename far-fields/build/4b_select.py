"""Pick the formula on 2000-2011 only, then score the winner on 2012-2024."""
import sys,os; os.environ['VECLIB_MAXIMUM_THREADS']='1'
sys.path.insert(0,__file__.rsplit('/',1)[0]); import importlib,numpy as np,pandas as pd,itertools
from concurrent.futures import ProcessPoolExecutor
m=importlib.import_module('4_model')
V=['p','t','tx','sm']
FORMS={'quad':lambda z:np.c_[z,z[:,0]**2,z[:,0]*z[:,2]],'linear':lambda z:z,
 'stress':lambda z:np.c_[z,np.minimum(z[:,3],0),np.minimum(z[:,0],0),np.maximum(z[:,2],0)],
 'dryheat':lambda z:np.c_[z[:,3],z[:,2],np.minimum(z[:,3],0),np.maximum(z[:,2],0)]}
def run(D,form,l0,l1,yrs):
    f=FORMS[form]; o=[]
    for c,G in D.groupby('crop'):
        gs={a:g.set_index('year') for a,g in G.groupby('country')}
        for h in yrs:
            tr={};te={}
            for a,g in gs.items():
                q=g.loc[:h-1]; ok=q[V].notna().all(axis=1)
                if ok.sum()<10: continue
                mu,sd=q[ok][V].mean(),q[ok][V].std().replace(0,1); Z=lambda d:f(((d[V]-mu)/sd).clip(-3,3).values)
                pt=q[ok&q.an.notna()]
                if len(pt)<8 or not g.loc[[h],V].notna().all(axis=None): continue
                y=pt.an.clip(-.5,.5).values; s=max(y.std(),.02); tr[a]=(Z(pt),y/s,s); te[a]=(Z(g.loc[[h]]),g.loc[h])
            if not tr: continue
            A=np.vstack([x[0] for x in tr.values()]); b=np.concatenate([x[1] for x in tr.values()]); I=np.eye(A.shape[1])
            B0=np.linalg.solve(A.T@A+l0*I,A.T@b)
            for a,(X,y,s) in tr.items():
                B=B0+np.linalg.solve(X.T@X+l1*I,X.T@(y-X@B0)); r=te[a][1]
                o.append((c,a,h,(te[a][0]@B).item()*s,r.an,r.trend,r.act,s))
    return pd.DataFrame(o,columns=['crop','country','year','pred','an','trend','act','sd'])
wt=m.p.groupby(['crop','country']).w.sum().rename('w')
def score(o):
    g=o.dropna(subset=['an']).join(wt,on=['crop','country']); r={}
    for c,x in g.groupby('crop'): r[c]=(round(1-(x.w*(x.an-x.pred)**2).sum()/(x.w*x.an**2).sum(),3),round(1-((x.an-x.pred)**2).sum()/(x.an**2).sum(),3))
    return r
def job(a):
    return a,score(run(BD,*a,range(2000,2012)))
BD=m.build(0)
if __name__=='__main__':
    grid=list(itertools.product(FORMS,[30,150],[40,200]))
    import multiprocessing as mp
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex: R=list(ex.map(job,grid))
    R.sort(key=lambda r:-np.mean([v[0]+v[1] for v in r[1].values()]))
    for r in R: print(r[0],r[1])
    best=R[0][0]; print('\nCHOSEN on 2000-2011:',best)
    for cut in (0,1,2):
        D=BD if cut==0 else m.build(cut); o=run(D,*best,range(2000,2025)); pass
        h=o[o.year>=2012]; print('hidden',cut,'HELD-OUT 2012-2024',score(h))
        for c,g in h.dropna(subset=['an']).groupby('crop'):
            bad=g.an<-.10; fl=g.pred<-.05
            print('  ',c,'n',len(g),'r',round(np.corrcoef(g.pred,g.an)[0,1],2),'fails',int(bad.sum()),'base',round(bad.mean(),2),'alarms',int(fl.sum()),'right',round((bad&fl).sum()/max(1,fl.sum()),2),'caught',round((bad&fl).sum()/bad.sum(),2))
        if cut==0: 
            for c,a,y in [('maize','United States of America',2012),('wheat','Russia',2010),('wheat','Australia',2019),('soybean','Argentina',2023),('maize','South Africa',2016),('maize','Zambia',2024)]:
                print('   ',c,a,y,o[(o.crop==c)&(o.country==a)&(o.year==y)][['pred','an']].round(2).values.tolist())
