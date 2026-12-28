"""Does slow warming push the forecasts down? Compare raw inputs with inputs measured against their own trailing trend.
Choice is made on 2000-2011; 2012-2024 is reported alongside."""
import sys,os; os.environ['VECLIB_MAXIMUM_THREADS']='1'
sys.path.insert(0,__file__.rsplit('/',1)[0]); import importlib,numpy as np,pandas as pd
import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
s=importlib.import_module('4b_select'); m=s.m
def detr(D):
    """each input minus a straight line fitted only to earlier years (at least 10) of the same country and crop"""
    D=D.copy()
    for _,ix in D.groupby(['crop','country']).groups.items():
        yr=D.loc[ix,'year'].values.astype(float)
        for v in s.V:
            x=D.loc[ix,v].values; o=np.full(len(x),np.nan)
            for i in range(len(x)):
                k=np.isfinite(x)&(yr<yr[i])
                if k.sum()>=10 and np.isfinite(x[i]): b=np.polyfit(yr[k]-yr[i],x[k],1); o[i]=x[i]-b[1]
            D.loc[ix,v]=o
    return D
def go(k):
    D=s.BD if k=='raw' else detr(s.BD); return k,s.run(D,'linear',150,40,range(2000,2025)),s.run(D,'linear',150,40,[2026])
if __name__=='__main__':
    with ProcessPoolExecutor(2,mp_context=mp.get_context('fork')) as ex: R=list(ex.map(go,['raw','detrended']))
    for k,o,n in R:
        o=o.dropna(subset=['an'])
        for lab,q in (('2000-11',o[o.year<2012]),('2012-24',o[o.year>=2012])):
            print(k,lab,{c:tuple(map(float,v)) for c,v in s.score(q).items()},'mean pred/actual',{c:(round(100*g.pred.mean(),1),round(100*g.an.mean(),1)) for c,g in q.groupby('crop')})
        print(k,'2026 mean call',{c:round(100*g.pred.mean(),1) for c,g in n.groupby('crop')})
