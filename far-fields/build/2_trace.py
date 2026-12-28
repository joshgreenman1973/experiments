"""Trace every food to where it GREW or was RAISED (Kastner et al. 2011), then trace the feed behind animal foods.
x = production + imports; A_ij = import_ij/x_j; R = (I-A)^-1 diag(production). Average of the years available in 2022-24."""
import pandas as pd, numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from foods import F,A,X
S=os.environ.get('FF_RAW',__file__.rsplit('/',2)[0]+'/raw/'); OUT=__file__.rsplit('/',2)[0]+'/data/'; Y=[2022,2023,2024]
T=['rc','rm','rn','pc','pm','pn','ic','cpc','item','ec','el','yc','year','unit','v','flag']
t=pd.read_csv(S+'tm2.csv',header=None,names=T,usecols=['rc','rm','rn','pc','pm','pn','ic','el','year','v'],encoding='utf-8',encoding_errors='replace')
# Some importers (chiefly the US) report juice concentrate as if already diluted. Where an importer's concentrate total is over twice
# what its suppliers say they shipped, drop its import reports so the exporters' figures fill in.
for ic in (492,519):
    z=t[(t.ic==ic)&(t.rc!=t.pc)]; I_=z[z.el=='Import quantity'].groupby(['rc','pc','year']).v.sum(); E_=z[z.el=='Export quantity'].groupby(['pc','rc','year']).v.sum(); E_.index.names=I_.index.names
    j=pd.concat([I_,E_],axis=1,keys=['i','e']).dropna().groupby('rc').sum(); w=j[(j.e>15000)&(j.i>2*j.e)]; print('concentrate',ic,'using exporter reports for',{int(k):round(v,1) for k,v in (w.i/w.e).items()})
    t=t[~((t.ic==ic)&(t.el=='Import quantity')&t.rc.isin(w.index))]
q=pd.read_csv(S+'qcl_all.csv',header=None,names=['ac','am','an','ic','cpc','item','ec','el','yc','year','unit','v','flag','note'],usecols=['ac','am','an','ic','el','year','unit','v'],encoding='utf-8',low_memory=False)
q=q[(q.el=='Production')&(q.unit=='t')&q.year.isin(Y)&(q.ac<5000)&(q.ac!=351)&q.v.notna()]
nm={}
for a,b,c in (('rc','rm','rn'),('pc','pm','pn')):
    for x in t[[a,b,c]].drop_duplicates().values: nm[int(x[0])]=(int(str(x[1]).strip("'")),x[2])
for x in q[['ac','am','an']].drop_duplicates().values: nm.setdefault(int(x[0]),(int(str(x[1]).strip("'")),x[2]))
# fish: FAO FishStat files, coded by UN number
fc=pd.read_csv(S+'fish/tp/CL_FI_COMMODITY_ISSCFC.csv',dtype={'Code':str})[['Code','ISSCAAP','Name_En']]
ft=pd.read_csv(S+'fish/tp/TRADE_PARTNERS_QUANTITY.csv',dtype={'COMMODITY.FAO_CODE':str}); ft.columns=['fl','rc','pc','code','meas','year','st','v']
ft=ft[ft.year.isin(Y)&ft.fl.isin(['I','E'])&~ft.code.str[:3].isin(['081','291','292','411'])].merge(fc,left_on='code',right_on='Code')
fp0=pd.read_csv(S+'fish/gp/Global_production_quantity.csv'); fp0.columns=['c','sp','area','src','meas','year','v','st']
fp0=fp0[fp0.year.isin(Y)&(fp0.meas=='Q_tlw')&~fp0.sp.isin(['VET','WHB'])].merge(pd.read_csv(S+'fish/gp/CL_FI_SPECIES_GROUPS.csv')[['3A_Code','ISSCAAP_Group_En','Yearbook_Group_En']],left_on='sp',right_on='3A_Code')
for d_,c_ in ((fp0,'c'),(ft,'rc'),(ft,'pc')): d_[c_]=d_[c_].replace({836:834,835:834})   # Zanzibar and mainland Tanzania reported apart
fcn=pd.read_csv(S+'fish/gp/CL_FI_COUNTRY_GROUPS.csv').set_index('UN_Code').Name_En
back={v[0]:k for k,v in nm.items() if k!=351}
for u in set(ft.rc)|set(ft.pc)|set(fp0.c):
    if u not in back: back[u]=100000+int(u); nm[back[u]]=(int(u),str(fcn.get(u,'Areas nes')))
ids=sorted(set(nm)-{351}); ix={c:i for i,c in enumerate(ids)}; n=len(ids)
def solve(k,d):
    if k in X: return solve_fish(k,d)
    f=t[t.ic.isin(d['trade'])&(t.rc!=351)&(t.pc!=351)&(t.rc!=t.pc)]; imp=f[f.el=='Import quantity']; exp=f[f.el=='Export quantity']
    rep=set(zip(imp.ic,imp.year,imp.rc)); m=[(a,b,c) not in rep for a,b,c in zip(exp.ic,exp.year,exp.pc)]
    e=exp[m]; Z=np.zeros((n,n)); fi,fe=(imp.v*imp.ic.map(d['trade'])).fillna(0),(e.v*e.ic.map(d['trade'])).fillna(0)
    np.add.at(Z,(imp.rc.map(ix).values,imp.pc.map(ix).values),fi.values/3); np.add.at(Z,(e.pc.map(ix).values,e.rc.map(ix).values),fe.values/3)
    p=np.zeros(n); yrs=set()
    for ic,m in d['prod'].items():
        g=q[q.ic==ic]; yrs|=set(g.year); a=g.groupby('ac').v.sum()/g.year.nunique()
        for c,v in a.items(): p[ix[c]]+=v*m
    return core(k,Z,p,fe.sum(),fi.sum(),yrs)
def core(k,Z,p,fe,fi,yrs):
    x=p+Z.sum(1)
    for _ in range(60):
        ex=Z.sum(0); s=np.where(ex>.98*x,.98*x/np.maximum(ex,1e-9),1); Z=Z*s; x=p+Z.sum(1)
        if s.min()>.999: break
    R=np.linalg.solve(np.eye(n)-Z/np.maximum(x,1e-9)[None,:],np.diag(p)); c=np.maximum(x-Z.sum(0),0)
    E=np.maximum(R*(c/np.maximum(x,1e-9))[:,None],0); err=E.sum()/p.sum()-1; assert abs(err)<.02,(k,err)
    print(f"{k:10s} world {p.sum()/1e6:7.1f} Mt  balance error {err:+.4f}  from exporter reports {fe/(fe+fi):.0%}  crossed a border {1-np.trace(E)/E.sum():.0%}  production years {min(yrs)}-{max(yrs)}")
    return E,p
def solve_fish(k,d):
    f=ft[ft.ISSCAAP.isin(d['isscaap'])&(ft.rc!=ft.pc)&~ft.Name_En.str.contains('whiting',case=False)]; nme=f.Name_En.str.lower(); pre=f.code.str[:5]
    m=np.where(pre.isin(['037.1','037.2'])|nme.str.contains('prep'),d['pre'],np.where(nme.str.contains('fillet|minced|loin|shucked|peeled')&~nme.str.contains('peeled or not|or not, live')|nme.str.contains(' meat'),d['fil'],np.where(pre.eq('035.0')|nme.str.contains('dried|smoked|salted')&~nme.str.contains('even smoked'),2.0,1.0 if k in('shrimp','crab','shellfish') else 1.1)))
    if k=='shrimp': m=np.where(nme.str.contains('frozen')&~pre.eq('037.2'),1.3,m)   # frozen shrimp is a mix of shell-on and peeled
    f=f.assign(w=f.v*m); imp,exp=f[f.fl=='I'],f[f.fl=='E']; rep=set(zip(imp.year,imp.rc)); e=exp[[(a,b) not in rep for a,b in zip(exp.year,exp.pc)]]
    I=lambda s:s.map(back).map(ix).values; Z=np.zeros((n,n)); np.add.at(Z,(I(imp.rc),I(imp.pc)),imp.w.values/3); np.add.at(Z,(I(e.pc),I(e.rc)),e.w.values/3)
    g=fp0[fp0.ISSCAAP_Group_En.isin(d['grpn'])]; p=np.zeros(n); a=g.groupby('c').v.sum()/3; p[I(a.index.to_series())]=a.values
    raw=Z.sum(0); over=np.maximum(raw-(p+Z.sum(1)),0).sum()/max(raw.sum(),1)
    H={}
    for (c,ar,sr),v in g.groupby(['c','area','src']).v.sum().items():
        z=H.setdefault(int(c),{}); key='farm' if sr!='CAPTURE' else 'inland' if ar<10 else str(int(ar)); z[key]=z.get(key,0)+v/3
    FISH[k]={c:{q_:round(v/sum(z.values()),4) for q_,v in z.items() if v/sum(z.values())>=.002} for c,z in H.items() if sum(z.values())>0}
    print(f'   {k}: exports beyond what a country caught, farmed or bought: {over:.1%}'); return core(k,Z,p,e.w.sum(),imp.w.sum(),set(g.year))
FISH={}
R={k:solve(k,d) for k,d in {**F,**A,**X}.items()}
import json; json.dump(FISH,open(OUT+'fish.json','w'),separators=(',',':'))
rows=[]
def emit(k,E,floor=.0005):
    for i in range(n):
        for j in np.nonzero(E[i]>max(20,floor*E[i].sum()))[0]: rows.append((k,ids[i],ids[j],E[i,j]))
for k,(E,p) in R.items(): emit(k,E)
# feed: FAO food balances say how much grain each country feeds; soybeans use the 77% share that goes to feed worldwide
b=pd.read_csv(S+'fbs_f.csv',header=None,encoding='utf-8',usecols=[0,5,7,9,11],names=range(14)); b.columns=['ac','item','el','year','v']
fd=b[(b.el=='Feed')&(b.ac<5000)&(b.ac!=351)]; IT={'maize':'Maize and products','wheat':'Wheat and products','barley':'Barley and products','sorghum':'Sorghum and products'}
W={a:R[a][1]*A[a]['feed'] for a in A}; tot=sum(W.values()); fp={}
for c in ['maize','soybean','wheat','barley','sorghum']:
    E,_=R[c]; use=E.sum(1)
    if c=='soybean': f=use*.77
    else:
        f=np.zeros(n)
        for a,v in (fd[fd.item==IT[c]].groupby('ac').v.sum()/3).items():
            if a in ix: f[ix[a]]=v*1000
        f=np.minimum(f,use)
    org=E/np.maximum(use,1e-9)[:,None]; G=np.zeros((n,n))            # G[eater, field country]
    for a in A:
        Ea,pa=R[a]; share=Ea/np.maximum(pa,1e-9)[None,:]              # share of raiser g's output eaten in e
        G+=share@((f*np.where(tot>0,W[a]/np.maximum(tot,1e-9),0))[:,None]*org)
    fp[c]=G; emit('feed_'+c,G); print('feed',c,round(f.sum()/1e6,1),'Mt fed; traced to eaters',round(G.sum()/1e6,1))
o=pd.DataFrame(rows,columns=['food','eater','grower','t']); 
for w in('eater','grower'): o[w+'_m49']=o[w].map(lambda c:nm[c][0]); o[w+'_name']=o[w].map(lambda c:nm[c][1])
o.drop(columns=['eater','grower']).round(1).to_csv(OUT+'trace.csv',index=False); print(len(o),'flows')
old=pd.read_csv(OUT+'trace_v1.csv') if os.path.exists(OUT+'trace_v1.csv') else None
if old is not None:
    for c in ['wheat','maize','rice','soybean']:
        a=o[o.food==c].set_index(['eater_m49','grower_m49']).t; z=old[old.crop==c].set_index(['eater_m49','grower_m49']).t; j=pd.concat([a,z],axis=1).fillna(0); print('vs first build',c,'moved share',round(float((j.iloc[:,0]-j.iloc[:,1]).abs().sum()/2/z.sum()),4))
def show(e,k,m=4):
    d=o[(o.eater_name==e)&(o.food==k)]; print(e,k,round(d.t.sum()/1e6,2),(d.set_index('grower_name').t/d.t.sum()).nlargest(m).round(2).to_dict())
for e,k in [('United States of America','coffee'),('United States of America','banana'),('Germany','coffee'),('Belgium','cocoa'),('India','palm'),('China, mainland','pork'),('Japan','beef'),('United Kingdom of Great Britain and Northern Ireland','tea'),('China, mainland','feed_soybean'),('Japan','feed_maize'),('Denmark','pork'),('Saudi Arabia','chicken'),('Nigeria','cassava'),('United States of America','avocado'),('United States of America','tomato'),('Germany','tomato'),('United Kingdom of Great Britain and Northern Ireland','grape'),('United States of America','shrimp'),('United States of America','salmon'),('France','salmon'),('Japan','tuna'),('United Kingdom of Great Britain and Northern Ireland','whitefish'),('Germany','whitefish'),('Spain','squid'),('Italy','olive')]: show(e,k)
