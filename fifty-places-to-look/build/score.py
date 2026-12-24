import csv,math,json
exec(open('pool.py').read().split("pool=[]")[0])
def Phi(z): return .5*(1+math.erf(z/math.sqrt(2)))
W=dict(temp=25,rock=25,air=20,sure=15,reach=15)
DISPUTED={'GJ 682 b','Kepler-452 b','Kepler-186 f','GJ 667 C e','GJ 667 C f','tau Cet f'}
CAND={'GJ 251 c'}
DIST={'Gl 725 B c':3.5231,'GJ 273 b':3.80,'Kepler-1512 b':315.28}
out=[]
def shore(S,L,M,R): return S*L**-.6/((M/R)**2)
XC=shore(2.214,10**-3.25727,1.308,1.097)
for n,r in nea.items():
    T=f(r['st_teff'])
    if not T: continue
    s,c=flux(r); S=s or c
    if not S: continue
    e=f(r['pl_orbeccen']) or 0
    R=f(r['pl_rade']); M=f(r['pl_bmasse']); prov=r['pl_bmassprov']
    refR=r['pl_rade_reflink'] or ''
    Rmeas = R if r['tran_flag']=='1' and 'CALCULATED' not in refR.upper() else None
    Mmeas = M if prov in('Mass','Msin(i)/sin(i)') and r['pl_bmasselim']!='1' else None
    Msini = M if prov.startswith('Msin') else None
    if Rmeas:
        if Rmeas>2.0: continue
    elif not M or M>5: continue
    rv,ra,mg,em=[lim(k,T) for k in('recentVenus','runaway','maxGH','earlyMars')]
    if not (em/1.15<=S<=rv*1.15): continue
    if mg<=S<=ra: t=1
    elif S>ra: t= .4+.6*(rv-S)/(rv-ra) if S<=rv else .4*max(0,(rv*1.15-S)/(rv*.15))
    else: t=.4+.6*(S-em)/(mg-em) if S>=em else .4*max(0,(S-em/1.15)/(em-em/1.15))
    if Rmeas and Mmeas:
        ex=Rmeas/(M**(1/3.7))-1; k=1-min(1,max(0,(ex-.05)/.15)); how='density'
        sg=max(abs(f(r['pl_radeerr1']) or 0),.05*R)
    elif Rmeas:
        sg=max(((abs(f(r['pl_radeerr1']) or 0)+abs(f(r['pl_radeerr2']) or 0))/2),.05*R); k=Phi((1.6-R)/sg); how='radius'
    elif Msini: k=math.sqrt(max(0,1-(M/5)**2)); how='msini'
    else:
        sg=max(abs(f(r['pl_bmasseerr1']) or 0),.1*M); k=Phi((5-M)/sg); how='mass'
    L=10**f(r['st_lum']) if f(r['st_lum']) is not None else f(r['st_rad'])**2*(T/5772)**4
    Rr=R or M**(1/3.7); Mm=M if (Mmeas or Msini) else Rr**3.7*.993
    X=S*L**-.6/((Mm/Rr)**2)
    air=min(1,max(0,1-math.log10(X)/math.log10(XC)))
    sure=1 if Rmeas and Mmeas else .6; dock=.75 if n in DISPUTED else (.9 if n in CAND else 1)
    d=(DIST.get(n) or f(r['sy_dist']))*3.26156
    reach=min(1,max(0,1-math.log10(d/4.24)/math.log10(1000/4.24)))
    sc=dict(temp=t,rock=k,air=air,sure=sure,reach=reach)
    tot=sum(W[a]*sc[a] for a in W)*dock
    out.append(dict(n=n,tot=tot,sc=sc,S=S,sp=s,sc_=c,T=T,R=R,M=M,Rm=Rmeas,how=how,dock=dock,X=X,d=d,L=L,P=f(r['pl_orbper']),yr=r['disc_year'],contr=r['pl_controv_flag'],tr=r['tran_flag'],bohl=n in bohl,hwc=hwc.get(n,{}).get('P_HABITABLE',''),star=math.sqrt(S)*(5772/T)**2,prov=prov))
out.sort(key=lambda x:-x['tot'])
json.dump(out,open('scored.json','w'))
if __name__=='__main__':
    print(len(out))
    for i,o in enumerate(out,1):
        s=o['sc']; print(f"{i:2} {o['n']:20} {o['tot']:5.1f} | t{s['temp']:.2f} r{s['rock']:.2f} a{s['air']:.2f} s{s['sure']:.2f} d{s['reach']:.2f} | S{o['S']:.2f}/{(o['sc_'] or 0):.2f} T{o['T']:.0f} R{o['R']} M{o['M']} {o['how']:7} X{o['X']:.0f} {o['d']:.0f}ly sun×{o['star']:.1f} {o['yr']} {'B' if o['bohl'] else '-'}{o['hwc'] or '-'}{'!' if o['contr']=='1' else ''} {o['prov']}")

    print('XC',XC, 'limits 3024K',[round(lim(k,3024),2) for k in C])
    def rank(W2):
        q=sorted(out,key=lambda o:-sum(W2[a]*o['sc'][a] for a in W2)*o['dock']); return [o['n'] for o in q[:8]]
    for lab,W2 in {'no air':dict(W,air=0),'no reach':dict(W,reach=0),'air x2':dict(W,air=40),'equal':dict.fromkeys(W,20),'only phys':dict(temp=1,rock=1,air=1,sure=0,reach=0)}.items(): print(lab,rank(W2))
    print('red dwarfs in top50',sum(o['T']<3900 for o in out[:50]),'transit',sum(o['tr']=='1' for o in out[:50]))
