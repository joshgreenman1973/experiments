"""Does growing-season weather predict yield, out of sample? And what does it say about crops in the ground now?
Everything is fitted only on years BEFORE the year being predicted."""
import pandas as pd, numpy as np, json, sys
import os; S=os.environ.get('FF_RAW',__file__.rsplit('/',2)[0]+'/raw/')
OUT=__file__.rsplit('/',2)[0]+'/data/'
ALIAS={'Netherlands':'Netherlands (Kingdom of the)','Republic of the Congo':'Congo','Syria':'Syrian Arab Republic','Russia':'Russian Federation','China':'China, mainland','Vietnam':'Viet Nam','Iran':'Iran (Islamic Republic of)','Bolivia':'Bolivia (Plurinational State of)','Turkey':'Türkiye','United Republic of Tanzania':'United Republic of Tanzania','Ivory Coast':"Côte d'Ivoire",'Laos':"Lao People's Democratic Republic",'North Korea':"Democratic People's Republic of Korea",'South Korea':'Republic of Korea','United Kingdom':'United Kingdom of Great Britain and Northern Ireland'}
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from foods import F
p=pd.read_csv(OUT+'points.csv')
W={}
for x in p[['glat','glon']].drop_duplicates().values:
    d=json.load(open(S+f'wx/{x[0]}_{x[1]}.json'))['properties']['parameter']
    a=np.full((46,12,4),np.nan)
    for k,n in enumerate(['PRECTOTCORR','T2M','T2M_MAX','GWETROOT']):
        for ym,v in d[n].items():
            y,m=int(ym[:4]),int(ym[4:])
            if m<=12 and v>-900: a[y-1981,m-1,k]=v
    W[tuple(x)]=a.reshape(-1,4)            # months since Jan 1981
LAST=max(int(np.nonzero(~np.isnan(a[:,0]))[0].max()) for a in W.values()); print('last weather month',1981+LAST//12,LAST%12+1)
def sched(r):
    if F[r.crop]['cal'] is None or not 1<=r.main_mature<=366: return pd.Series(dict(spring=False,mm=-1,L=0,ho=0))   # grows all year, or no calendar
    a=W[(r.glat,r.glon)]; cold=np.nanmin(np.nanmean(a[:540,1].reshape(45,12),0))
    spring=r.crop=='wheat' and (cold<-10 or r.country=='Australia')
    pl,ma=(r.alt_plant,r.alt_mature) if spring else (r.main_plant,r.main_mature)
    mm=min(int(ma/30.45),11); pm=min(int(pl/30.45),11)
    L=(mm-pm)%12 or 5
    ho=-1 if (r.crop=='wheat' and mm==0) else 0  # January-ripening wheat is booked to the year before
    return pd.Series(dict(spring=spring,mm=mm,L=max(3,min(L,10)),ho=ho))
p[['spring','mm','L','ho']]=p.apply(sched,axis=1)
def feats(r,cut):
    """season features per harvest year 1982..2027; months in the last `cut` before ripening are hidden"""
    a=W[(r.glat,r.glon)]; out=np.full((46,4),np.nan)
    for i,y in enumerate(range(1982,2028)):
        end=(y-r.ho-1981)*12+r.mm; idx=np.arange(end-min(r.L,5),end+1-cut)
        if len(idx)==0 or idx[0]<0 or idx[-1]>LAST: continue
        b=a[idx]; out[i]=[b[:,0].mean(),b[:,1].mean(),b[-3:,2].max(),b[-3:,3].mean()]
    return out
q=pd.read_csv(S+'qcl_all.csv',header=None,usecols=[2,3,7,9,11],names=range(14),encoding='utf-8',low_memory=False); q.columns=['area','ic','el','year','v']
q=q[q.el=='Yield']; q['crop']=q.ic.map({i:k for k,d in F.items() if d['cal'] for i in d['prod']}); q=q[q.crop.notna()]; q['area']=q.area.str.strip()
Y={k:g.set_index('year').v for k,g in q.groupby(['crop','area'])}
def trend(y,yr,at):   # 12-year linear trend from earlier years only
    m=(yr<at)&(yr>=at-12)&np.isfinite(y)
    if m.sum()<8: return np.nan
    b=np.polyfit(yr[m]-at,y[m],1); return b[1]
def build(cut):
    rec=[]
    for (c,a),g in p[p.mm>=0].groupby(['crop','country']):
        key=(c,ALIAS.get(a,a))
        if key not in Y: rec.append(None); print('no yield',key) if cut==0 else 0; continue
        yy=Y[key]; yr=np.arange(1970,2028); y=yy.reindex(yr).values.astype(float)
        F=np.nansum([feats(r,cut)*r.w for r in g.itertuples()],0)/g.w.sum()
        bad=np.any([np.isnan(feats(r,cut)).any(1) for r in g.itertuples()],0); F[bad]=np.nan
        for i,h in enumerate(range(1982,2028)):
            t=trend(y,yr,h); act=y[yr==h][0]
            rec.append((c,a,h,*F[i],t,act,(act/t-1) if t else np.nan))
    return pd.DataFrame([r for r in rec if r],columns=['crop','country','year','p','t','tx','sm','trend','act','an'])
