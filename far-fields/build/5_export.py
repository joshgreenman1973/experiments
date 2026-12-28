import sys,os,json; os.environ['VECLIB_MAXIMUM_THREADS']='1'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import importlib,numpy as np,pandas as pd
from foods import F,A,X
s4=importlib.import_module('4b_select'); detr=importlib.import_module('4c_bias').detr; m=s4.m; OUT=m.OUT; LAST=m.LAST
tr=pd.read_csv(OUT+'trace.csv'); gate=json.load(open(OUT+'gate.json'))
SHORT={'China, mainland':'China','Russian Federation':'Russia','United States of America':'United States','United Kingdom of Great Britain and Northern Ireland':'United Kingdom','Netherlands (Kingdom of the)':'Netherlands','Iran (Islamic Republic of)':'Iran','Viet Nam':'Vietnam','Türkiye':'Turkey','Syrian Arab Republic':'Syria','Bolivia (Plurinational State of)':'Bolivia','Venezuela (Bolivarian Republic of)':'Venezuela','Republic of Korea':'South Korea',"Democratic People's Republic of Korea":'North Korea',"Lao People's Democratic Republic":'Laos','Republic of Moldova':'Moldova','United Republic of Tanzania':'Tanzania','China, Taiwan Province of':'Taiwan','China, Hong Kong SAR':'Hong Kong','China, Macao SAR':'Macao','Brunei Darussalam':'Brunei','Micronesia (Federated States of)':'Micronesia',"Côte d'Ivoire":'Ivory Coast','Democratic Republic of the Congo':'DR Congo','Falkland Islands (Malvinas)':'Falkland Islands'}
nm={}
for w in('eater','grower'):
    for a,b in tr[[w+'_m49',w+'_name']].drop_duplicates().values: nm[int(a)]=SHORT.get(b.strip(),b.strip())
nm={k:v for k,v in nm.items() if 'nspecified' not in v and 'nes' not in v.split() and 'NEI' not in v}
ids=sorted(nm,key=lambda k:nm[k]); ix={k:i for i,k in enumerate(ids)}
flows={f:[z for a,b,t in g[['eater_m49','grower_m49','t']].values if a in ix and b in ix for z in (ix[a],ix[b],int(round(t)))] for f,g in tr.groupby('food')}
P=m.p.reset_index(drop=True); lm=LAST%12; pts=[]
for r in P.itertuples():
    a=m.W[(r.glat,r.glon)][:LAST+1]; s=a[lm::12][:,3]; pc=float((s[:-1]<s[-1]).mean()+.5*(s[:-1]==s[-1]).mean())
    if r.mm<0: on,mo=int(F[r.crop]['cal'] is None),0
    else: pl=(r.mm-r.L)%12; on=int(((lm-pl)%12)<=((r.mm-pl)%12)); mo=int(r.mm)+1
    pts.append([round(100*pc),on,mo])
print('annual-crop points with no usable calendar',int(((P.mm<0)&P.crop.map(lambda c:F[c]['cal'] is not None)).sum()))
d=pd.read_csv(m.S+'cells_all.csv'); d=d[(d.ISO_N3_EH!=-99)&d.ISO_N3_EH.isin(ix)]; d['la']=np.floor(d.lat)+.5; d['lo']=np.floor(d.lon)+.5
d['country']=d.ADMIN; g=d.groupby(['crop','ADMIN','ISO_N3_EH','la','lo']).area.sum().reset_index(); g['f']=g.area/g.groupby(['crop','ISO_N3_EH']).area.transform('sum')
cells={}
for c,gc in g.groupby('crop'):
    if c in('eggs','milk'): continue            # same herds as chicken and beef
    L=[]
    for a,x in gc.groupby('ADMIN'):
        q=P[(P.crop==c)&(P.country==a)]; x=x[x.f>=4e-4]
        for z in x.itertuples(): L+= [int(z.la-.5),int(z.lo-.5),max(1,round(z.f*1e4)),ix[int(z.ISO_N3_EH)],-1 if q.empty else int(q.index[((q.lat-z.la)**2+(q.lon-z.lo)**2).values.argmin()])]
    cells[c]=L
for c in {**F,**A}:
    k={'eggs':'chicken','milk':'beef'}.get(c,c); f=flows[c]; have=set(cells[k][3::5]); T={}
    for i in range(0,len(f),3): T[f[i+1]]=T.get(f[i+1],0)+f[i+2]
    print(f'{c:10s} tonnage from countries with no mapped cells {sum(v for g_,v in T.items() if g_ not in have)/sum(T.values()):.2%}')
# outlook, passing crops only
B={k:detr(m.build(k)) for k in(0,1,2)}; fc=[]; m49={(r.crop,r.country):int(r.m49) for r in P.itertuples()}; ok=[c for c in gate if gate[c]['ok']]
for h in(2027,2026):
    for cut in(0,1,2):
        for r in s4.run(B[cut][B[cut].crop.isin(ok)],'linear',150,40,[h]).itertuples():
            k=ix.get(m49[(r.crop,r.country)])
            if k is not None and not any(f[0]==r.crop and f[1]==k for f in fc): fc.append([r.crop,k,h,cut,round(100*r.pred,1)])
o=pd.read_csv(OUT+'backtest.csv').dropna(subset=['an']); h=o[(o.year>=2012)&o.crop.isin(ok)]
sc=[[r.crop,ix[m49[(r.crop,r.country)]],int(r.year),round(100*r.pred,1),round(100*r.an,1)] for r in h.itertuples() if m49[(r.crop,r.country)] in ix]
worst={}
for (c,a),x in o.groupby(['crop','country']):
    k=ix.get(m49[(c,a)]); y=x.loc[x.an.idxmin()]
    if k is not None: worst[f'{c}|{k}']=[int(y.year),round(100*y.an)]
foods={k:dict(l=v['label'],g=v['grp'],k=v.get('kcal',0),p=v.get('prot',0),**({'f':1} if k in X else {}),**({'n':1} if v.get('cal')=='no' else {})) for k,v in {**F,**A,**X}.items()}
fish={k:{str(ix[int(c)]):z for c,z in d.items() if int(c) in ix} for k,d in json.load(open(OUT+'fish.json')).items()}
import geopandas as gpd; w_=gpd.read_file(m.S+'ne50.json')[['ISO_N3_EH','geometry']]; at={}
for c_,ge in w_.values:
    k_=ix.get(int(c_)) if str(c_).lstrip('-').isdigit() else None
    if k_ is not None:
        q_=max(getattr(ge,'geoms',[ge]),key=lambda p:p.area); z_=q_.centroid if q_.contains(q_.centroid) else q_.representative_point()
        if k_ not in at or q_.area>at[k_][2]: at[k_]=[round(z_.y,1),round(z_.x,1),q_.area]
at={str(k):v[:2] for k,v in at.items()}; print('fishing countries with no map point',sorted({nm[ids[int(c)]] for d_ in fish.values() for c in d_ if c not in at}))
json.dump(dict(at=at,fish=fish,names=[nm[i] for i in ids],iso=[str(i) for i in ids],foods=foods,flows=flows,cells=cells,pts=pts,fc=fc,gate=gate,score=sc,worst=worst),open(OUT+'site.json','w'),separators=(',',':'),ensure_ascii=False)
import gzip; b=open(OUT+'site.json','rb').read(); print('site.json KB',len(b)//1024,'gzipped',len(gzip.compress(b))//1024,'| outlook',len(fc),{str(k):int(v) for k,v in pd.Series([(f[2],f[3]) for f in fc]).value_counts().items()})
# numbers used in the copy
c=tr[tr.food.isin(F)].copy(); c['k']=c.t*c.food.map(lambda f:F[f]['kcal']); T=c.groupby('eater_name').k.sum(); own=c[c.eater_m49==c.grower_m49].groupby('eater_name').k.sum().reindex(T.index).fillna(0); big=T[T>1e9].index   # tonnes x kcal per kg = thousand kcal, so this is 1 trillion kcal a year, about a million people's food
print('ALL CROPS countries',len(big),'over half abroad',int((own[big]/T[big]<.5).sum()),'world share crossing a border',round(1-own.sum()/T.sum(),3))
x=c[(c.eater_m49!=c.grower_m49)&c.eater_name.isin(big)]; y=x.groupby(['eater_name','grower_name']).k.sum().reset_index(); y['s']=y.k/y.eater_name.map(T); print('  top outside grower for how many countries',y.loc[y.groupby('eater_name').k.idxmax()].grower_name.value_counts().head(5).to_dict())
f=tr[tr.food.str.startswith('feed_')]; ft=f.groupby('eater_name').t.sum(); fo=f[f.eater_m49==f.grower_m49].groupby('eater_name').t.sum()
for n in ['Japan','China, mainland','Egypt','Saudi Arabia','United Kingdom of Great Britain and Northern Ireland','Spain']: print('  feed grown abroad',n,round(1-fo.get(n,0)/ft[n],2))
# outside check: our domestic use against FAO food balances
b=pd.read_csv(m.S+'fbs_f.csv',header=None,encoding='utf-8',usecols=[0,1,2,5,7,9,11],names=range(14)); b.columns=['ac','m49','area','item','el','year','v']; b=b[(b.el=='Domestic supply quantity')&~((b['item']=='Eggs')&b.duplicated(['ac','item','el','year']))&(b.ac<5000)&(b.ac!=351)]; b['m49']=b.m49.str.strip("'").astype(int)
for k,i in {'wheat':'Wheat and products','maize':'Maize and products','barley':'Barley and products','sunflower':'Sunflower seed','potato':'Potatoes and products','banana':'Bananas','coffee':'Coffee and products','cocoa':'Cocoa Beans and products','tea':'Tea (including mate)','palm':'Palm Oil','sugar':'Sugar (Raw Equivalent)','pork':'Pigmeat','chicken':'Poultry Meat','beef':'Bovine Meat','eggs':'Eggs','tomato':'Tomatoes and products','onion':'Onions','apple':'Apples and products','orange':'Oranges, Mandarines','lemon':'Lemons, Limes and products','pineapple':'Pineapples and products','squid':'Cephalopods'}.items():
    a=tr[tr.food==k].groupby('eater_m49').t.sum(); z=b[b.item==i].groupby('m49').v.sum()/3*1000; j=pd.concat([a,z],axis=1).dropna(); j=j[(j>1000).all(axis=1)]
    if len(j): r=(j.iloc[:,0]/j.iloc[:,1]); print(f'  vs FAO balance {k:9s} n {len(j)} log-corr {np.corrcoef(np.log(j.T.values))[0,1]:.3f} median ratio {r.median():.2f} world {j.iloc[:,0].sum()/j.iloc[:,1].sum():.2f}')
    else: print('  no FAO balance item',i)

for ks,it in ((['shrimp','crab'],['Crustaceans']),(['squid','shellfish'],['Cephalopods','Molluscs, Other']),(list(X),['Aquatic Animals'])):
    a=tr[tr.food.isin(ks)].groupby('eater_m49').t.sum(); z=b[b.item.isin(it)].groupby('m49').v.sum()/3*1000; j=pd.concat([a,z],axis=1).dropna(); j=j[(j>1000).all(axis=1)]; q_=j.iloc[:,0]/j.iloc[:,1]
    print('  vs FAO balance',it,len(j),f'log-corr {np.corrcoef(np.log(j.T.values))[0,1]:.3f} median ratio {q_.median():.2f} world {j.iloc[:,0].sum()/j.iloc[:,1].sum():.2f}')
for nme,ks in (('PRODUCE',[k for k in F if F[k]['grp'] in('Fruit','Vegetables')]),('FISH',list(X))):
    c=tr[tr.food.isin(ks)]; T=c.groupby('eater_name').t.sum(); o_=c[c.eater_m49==c.grower_m49].groupby('eater_name').t.sum().reindex(T.index).fillna(0); G_=T[T>T.sum()/8000].index
    print(nme,'share crossing a border',round(1-o_.sum()/T.sum(),3),'countries',len(G_),'over half abroad',int((o_[G_]/T[G_]<.5).sum()))
