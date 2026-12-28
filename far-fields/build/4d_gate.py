"""Which crops earn a forecast? Same locked formula for all. Rule fixed before scoring:
 (1) beats 'trend only' in 2000-11 and in 2012-24, area-weighted; (2) at least 10 warnings in 2012-24;
 (3) those warnings come true at least twice as often as the crop's ordinary failure rate."""
import sys,os,json; os.environ['VECLIB_MAXIMUM_THREADS']='1'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import importlib,numpy as np,pandas as pd,multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
s=importlib.import_module('4b_select'); m=s.m; detr=importlib.import_module('4c_bias').detr
def go(c): return s.run(detr(s.BD[s.BD.crop==c]),'linear',150,40,range(2000,2025))
if __name__=='__main__':
    C=list(s.BD.crop.unique())
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex: o=pd.concat(ex.map(go,C))
    o.round(4).to_csv(m.OUT+'backtest.csv',index=False); ok={}
    for c in C:
        x=o[(o.crop==c)].dropna(subset=['an']); a,h=x[x.year<2012],x[x.year>=2012]; sa,sh=s.score(a)[c][0],s.score(h)[c][0]
        bad=h.an<-.1; fl=h.pred<-.05; hit=int((bad&fl).sum()); base=bad.mean(); pr=hit/max(1,fl.sum())
        ok[c]=dict(n=len(h),fails=int(bad.sum()),alarms=int(fl.sum()),hit=hit,ok=bool(sa>0 and sh>0 and fl.sum()>=10 and pr>=2*base))
        print(f"{c:10s} skill 2000-11 {sa:+.2f}  2012-24 {sh:+.2f}  n {len(h)}  fail rate {base:.0%}  warnings {int(fl.sum())} right {pr:.0%}  -> {'PASS' if ok[c]['ok'] else 'no forecast'}")
    json.dump(ok,open(m.OUT+'gate.json','w'))
