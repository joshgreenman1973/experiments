"""Turns the scored list into the page's data. Run after score.py. See ../methodology.md."""
import csv,json,math,re,html,sys
import os; HERE=os.path.dirname(os.path.abspath(__file__))
S=sys.argv[1]  # folder with scored.json and data/
exec(open(S+'/pool.py').read().replace("D='data/'","D=S+'/data/'").split("pool=[]")[0])
sc=json.load(open(S+'/scored.json'))
hw={r['S_NAME'].lower():r for r in csv.DictReader(open(D+'hwc.csv',encoding='utf-8-sig'))}
CON={}
def link(h):
    if not h: return None
    u=re.search(r'href=([^ >]+)',h); t=html.unescape(re.sub('<[^>]+>','',h)).strip()
    return [t,html.unescape(u.group(1)) if u else ''] 
def color(T):  # blackbody to sRGB, Tanner Helland's fit
    t=T/100
    r=255 if t<=66 else 329.7*(t-60)**-.1332
    g=99.47*math.log(t)-161.12 if t<=66 else 288.12*(t-60)**-.0755
    b=255 if t>=66 else (0 if t<=19 else 138.52*math.log(t-10)-305.04)
    c=lambda v:int(max(0,min(255,v))); return '#%02x%02x%02x'%(c(r),c(g),c(b))
AU=149597870.7
P=[]
DISTFIX=()
for o in sc[:50]:
    n=o['n']; r=nea[n]; host=r['hostname']; b=bohl.get(n,{})
    a=f(r['pl_orbsmax']); ms=f(r['st_mass'])
    if a is None: a=(ms*(o['P']/365.25)**2)**(1/3)
    sib=[]
    for m,q in nea.items():
        if q['hostname']==host and m!=n and f(q['pl_rade']):
            qa=f(q['pl_orbsmax']) or (ms*((f(q['pl_orbper']) or 0)/365.25)**2)**(1/3)
            if not qa or abs(qa-a)<1e-6: continue
            ang=math.degrees(2*f(q['pl_rade'])*6371/(abs(qa-a)*AU))
            sib.append([m.replace(host,'').strip(),round(ang,3)])
    near=min(hw.values(),key=lambda h:(((f(h['S_RA'])or 999)-f(r['ra']))*math.cos(math.radians(f(r['dec']))))**2+((f(h['S_DEC'])or 99)-f(r['dec']))**2)
    age=f(b.get('st_age_revised',''))
    P.append(dict(n=n,id=re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-'),host=host,sc={k:round(v,3) for k,v in o['sc'].items()},dock=o['dock'],
     S=round(o['S'],3),T=round(o['T']),R=o['R'],Rm=bool(o['Rm']),Re=[f(r['pl_radeerr1']),f(r['pl_radeerr2'])] if o['Rm'] else None,
     M=o['M'],mk=('max' if r['pl_bmasselim']=='1' else 'mass' if r['pl_bmassprov'] in('Mass','Msin(i)/sin(i)') and r['pl_bmasselim']!='1' else 'min' if r['pl_bmassprov'].startswith('Msin') else None),
     Me=f(r['pl_bmasseerr1']),P=round(o['P'],2),a=round(a,4),d=round(o['d'],1),X=round(o['X'],2),sun=round(o['star'],2),col=color(o['T']),yr=int(o['yr']),
     tr=o['tr']=='1',ms=ms,lock=a<0.46*ms**(1/3),teq=round(278.6*(o['S']*.7)**.25),age=age,ageErr=f(b.get('st_ageerr1_revised','')),ageRef=[b.get('citation_for_age'),b.get('source_for_age')] if age else None,
     bohl=bool(b),b3=bool(b) and float(b['insolationFluxAvg'])<=float(b['3DinnerFluxLimit']) and float(b['insolationFluxAvg'])>=float(b['outerFluxLimit']),
     hwc=hwc.get(n,{}).get('P_HABITABLE',''),con=near['S_CONSTELLATION'],conOK=near['S_NAME'].lower()==host.lower(),sib=sorted(sib,key=lambda x:-x[1])[:7],
     disc=link(r['disc_refname']),refS=link(r['pl_insol_reflink']),refR=link(r['pl_rade_reflink']),refM=link(r['pl_bmasse_reflink']),nsib=int(r['sy_pnum']),met=r['discoverymethod'],spec=int(f(r['pl_ntranspec']) or 0)))
# the ten that missed the cut
N=[dict(n=o['n'],sc={k:round(v,3) for k,v in o['sc'].items()},dock=o['dock'],col=color(o['T']),X=round(o['X'],2)) for o in sc[50:]]
# profiles
def md(t): return re.sub(r'\[([^\]]+)\]\((\S+?)\)',lambda m:'<a href="%s">%s</a>'%(m[2] if m[2].startswith('http') else 'https://arxiv.org/abs/'+m[2],m[1]),t)
txt=re.split(r'\n@',open(HERE+'/profiles.txt',encoding='utf-8').read())[1:]
T={x.split('\n')[0]:x.strip().split('\n')[1:] for x in txt}
for p in P: p['tag'],p['why'],p['doubt']=T[p['id']][0],md(T[p['id']][1]),md(T[p['id']][2])
# scatter: every planet with a known size and light, packed as 12-bit x, 12-bit y, grouped by class
top={o['n']:i for i,o in enumerate(sc)}
G={0:[],1:[],2:[],3:[]};small=nosize=noflux=0
for n,r in nea.items():
    Te=f(r['st_teff']); s,c=flux(r) if Te else (f(r['pl_insol']),None); Sx=s or c; R=f(r['pl_rade'])
    meas=r['tran_flag']=='1' and 'CALCULATED' not in (r['pl_rade_reflink'] or '').upper()
    M=f(r['pl_bmasse']); sm=(R is not None and R<=2) if meas and R else (M is not None and M<=5)
    small+=sm
    if not R: nosize+=1; continue
    if not Sx: noflux+=1; continue
    k=3 if n in top and top[n]<50 else 2 if n in top else 1 if sm else 0
    G[k].append((math.log10(Sx),math.log10(R),top.get(n,0)))
G[3].sort(key=lambda d:d[2]); G[2].sort(key=lambda d:d[2])
X0,X1,Y0,Y1=-5,5.2,-.8,1.6
q=lambda v,a,b:max(0,min(4095,round((v-a)/(b-a)*4095)))
raw=bytearray()
for k in (0,1,2,3):
    for x,y,_ in G[k]:
        a,b=q(x,X0,X1),q(y,Y0,Y1); raw+=bytes((a>>4,(a&15)<<4|b>>8,b&255))
import base64
dots=dict(n=[len(G[k]) for k in range(4)],box=[X0,X1,Y0,Y1],b=base64.b64encode(bytes(raw)).decode())
def ref(m):
    r=nea[m]; L=10**f(r['st_lum']) if f(r['st_lum']) is not None else f(r['st_rad'])**2*(f(r['st_teff'])/5772)**4
    s,c=flux(r); return round((s or c)*L**-.6/((f(r['pl_bmasse'])/f(r['pl_rade']))**2),1)
X={'Earth':1,'Venus':round(1.911/(.815/.9499)**2,1),'Mars':round(.431/(.1074/.5320)**2,1)}
X.update({m:ref(m) for m in('TRAPPIST-1 b','TRAPPIST-1 c','LTT 1445 A b','GJ 3929 b')})
meta=dict(total=len(nea),small=small,smallPlotted=len(G[1])+len(G[2])+len(G[3]),pool=len(sc),plotted=sum(len(g) for g in G.values()),nosize=nosize,noflux=noflux,X=X)
for p in P:
    if p['n']=='K2-3 d': p['mt']='about 2.1 times Earth’s, give or take 1.3'
fd=[[o['n'],round(o['sp'],2),round(o['sc_'],2)] for o in sc[:50] if o['sp'] and o['sc_'] and max(o['sp'],o['sc_'])/min(o['sp'],o['sc_'])>1.25 and o['n'] not in DISTFIX]
json.dump(dict(planets=P,next=N,dots=dots,meta=meta,fluxdiff=fd),open(S+'/page_data.json','w'),separators=(',',':'),ensure_ascii=False)
print(meta,dots['n'])
print('red dwarfs',sum(p['T']<3900 for p in P),'transit',sum(p['tr'] for p in P),'both measured',sum(p['sc']['sure']==1 for p in P),'in Cornell',sum(p['bohl'] for p in P),'in Arecibo',sum(p['hwc']in('1','2') for p in P),'neither',[p['n'] for p in P if not p['bohl'] and p['hwc'] not in('1','2')])
print('X below Mars',sum(p['X']<X['Mars'] for p in P),'below Earth',sum(p['X']<1 for p in P),'above T1c',[p['n'] for p in P if p['X']>140],'locked',sum(p['lock'] for p in P),'hosts',len({p['host'] for p in P}),'within 50 ly',sum(p['d']<50 for p in P),'in strict HZ',sum(p['sc']['temp']==1 for p in P))
# full ranking as a spreadsheet
W=dict(temp=25,rock=25,air=20,sure=15,reach=15)
with open(HERE+'/../ranking.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['rank','planet','score','starlight_of_25','rock_of_25','air_of_20','measurement_of_15','reach_of_15','doubt_multiplier','light_vs_earth','radius_earths','mass_earths','distance_ly','star_temp_k','air_stripping_dose_vs_earth'])
    for i,o in enumerate(sc,1): w.writerow([i,o['n'],round(o['tot'],1)]+[round(W[k]*o['sc'][k],1) for k in W]+[o['dock'],round(o['S'],3),o['R'],o['M'],round(o['d'],1),round(o['T']),round(o['X'],2)])
