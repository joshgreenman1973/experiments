"""Weighted k-means over harvested cells -> weather points; NASA POWER monthly 1981-2026 at each."""
import os; import pandas as pd, numpy as np, json, h5py, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
import os; S=os.environ.get('FF_RAW',__file__.rsplit('/',2)[0]+'/raw/')
OUT=__file__.rsplit('/',2)[0]+'/data/'
d=pd.read_csv(S+'cells_all.csv'); d['m49']=d.ISO_N3_EH
tot=d.groupby(['crop','ADMIN']).area.sum()
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from foods import F
rng=np.random.default_rng(0); pts=[]
for crop in ['maize','rice','soybean','wheat']+[k for k in F if k not in('maize','rice','soybean','wheat') and F[k]['cal']!='no']:   # first four first, so their points never move
    t=tot[crop].sort_values(ascending=False); keep=t[t.cumsum().shift(fill_value=0)<0.95*t.sum()].index[:28]
    for a in keep:
        g=d[(d.crop==crop)&(d.ADMIN==a)]; X=g[['lat','lon']].values; w=g.area.values
        k=int(np.clip(round((t[a]/t.sum())**.5*16),1,7)); k=min(k,len(X))
        C=X[rng.choice(len(X),k,replace=False,p=w/w.sum())].astype(float)
        for _ in range(40):
            l=((X[:,None]-C[None])**2).sum(2).argmin(1)
            for j in range(k):
                if (l==j).any(): C[j]=np.average(X[l==j],axis=0,weights=w[l==j])
        for j in range(k):
            m=l==j
            if m.any():
                near=((X[m]-C[j])**2).sum(1)-0.0*w[m]; c=X[m][near.argmin()]
                pts.append((crop,a,g.m49.iloc[0],c[0],c[1],w[m].sum()))
p=pd.DataFrame(pts,columns=['crop','country','m49','lat','lon','w']); 
# snap to MERRA-2 native grid so neighbours share one request
p['glat']=(p.lat/0.5).round()*0.5; p['glon']=(p.lon/0.625).round()*0.625
cal={c:h5py.File(S+f'cal/{c}_rf.nc4') for c in('wwh','swh','mai','soy','ri1','bar','sor','sun','rap','nut','bea','pot','cas')}
clat=cal['mai']['lat'][:]; clon=cal['mai']['lon'][:]
def at(c,r):
    i=abs(clat-r.lat).argmin(); j=abs(clon-r.lon).argmin()
    return float(cal[c]['planting_day'][i,j]),float(cal[c]['maturity_day'][i,j])
for nm,wh in (('main','wwh'),('alt','swh')):
    p[[nm+'_plant',nm+'_mature']]=p.apply(lambda r:pd.Series(at(wh if r.crop=='wheat' else F[r.crop]['cal'],r) if F[r.crop]['cal'] else (0.,0.)),axis=1)
p['plant']=p.main_plant   # wheat type (winter/spring) is settled in 4_model.py from each point's own winter temperature
old=pd.read_csv(OUT+'points.csv') if os.path.exists(OUT+'points.csv') else None
if old is not None:
    a,b=[x.sort_values(['crop','lat','lon']).reset_index(drop=True) for x in (p[p.crop.isin(old.crop.unique())],old)]; print('earlier points unchanged:',len(a)==len(b) and bool(np.allclose(a[['lat','lon','w']],b[['lat','lon','w']])))
p.to_csv(OUT+'points.csv',index=False)
u=p[['glat','glon']].drop_duplicates().values; print(len(p),'points',len(u),'unique requests; bad calendars',((p.plant<1)|(p.plant>366)|p.plant.isna()).sum())
os.makedirs(S+'wx',exist_ok=True)
def get(x):
    fn=S+f'wx/{x[0]}_{x[1]}.json'
    if os.path.exists(fn): return 0
    url=f'https://power.larc.nasa.gov/api/temporal/monthly/point?parameters=PRECTOTCORR,T2M,T2M_MAX,GWETROOT&community=AG&longitude={x[1]}&latitude={x[0]}&start=1981&end=2026&format=JSON'
    for a in range(4):
        try:
            b=urllib.request.urlopen(url,timeout=25).read(); json.loads(b)['properties']; open(fn,'wb').write(b); return 0
        except Exception as e: err=e; time.sleep(1+2*a)
    return str(err)
t0=time.time()
with ThreadPoolExecutor(5) as ex: r=[x for x in ex.map(get,u) if x]
print('failed',len(r),r[:3],'secs',round(time.time()-t0))
