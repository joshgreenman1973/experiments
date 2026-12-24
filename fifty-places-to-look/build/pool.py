import csv,math,re,json
D='data/'
def f(x):
    try: return float(x)
    except: return None
nea={r['pl_name']:r for r in csv.DictReader(open(D+'pscomppars.csv'))}
rows=list(csv.reader(open(D+'Table1_rocky_HZ_Gaia_NEA.csv',encoding='utf-8-sig')))
h=rows[47]; bohl={r[1]:dict(zip(h,r)) for r in rows[48:] if len(r)>5}
hwc={r['P_NAME']:r for r in csv.DictReader(open(D+'hwc.csv',encoding='utf-8-sig')) if r['P_HABITABLE'] in('1','2')}
print(len(nea),len(bohl),len(hwc))
# Kopparapu 2013/14 HZ (4 limits)
C={'recentVenus':(1.776,2.136e-4,2.533e-8,-1.332e-11,-3.097e-15),'runaway':(1.107,1.332e-4,1.580e-8,-8.308e-12,-1.931e-15),
'maxGH':(0.356,6.171e-5,1.698e-9,-3.198e-12,-5.575e-16),'earlyMars':(0.320,5.547e-5,1.526e-9,-2.874e-12,-5.011e-16)}
def lim(k,T):
    t=max(2600,min(7200,T))-5780; a=C[k]; return a[0]+a[1]*t+a[2]*t**2+a[3]*t**3+a[4]*t**4
def flux(r):
    L=f(r['st_lum']); R=f(r['st_rad']); T=f(r['st_teff']); a=f(r['pl_orbsmax']); s=f(r['pl_insol'])
    P=f(r['pl_orbper']); M=f(r['st_mass'])
    if a is None and P and M: a=(M*(P/365.25)**2)**(1/3)
    calc=None
    lum = 10**L if L is not None else (R**2*(T/5772)**4 if R and T else None)
    if lum and a: calc=lum/a**2
    return s,calc
pool=[]
for n,r in nea.items():
    T=f(r['st_teff'])
    if not T: continue
    s,c=flux(r); S=s if s else c
    if not S: continue
    R=f(r['pl_rade']); M=f(r['pl_bmasse'])
    small=(R and R<=2.0) or (R is None and M and M<=10) 
    if small and lim('earlyMars',T)*0.8<=S<=lim('recentVenus',T)*1.15:
        pool.append((n,R,M,s,c,T,r['pl_bmassprov'],f(r['sy_dist']),r['disc_year'],r['pl_controv_flag'],n in bohl,hwc.get(n,{}).get('P_HABITABLE','')))
print(len(pool))
pool.sort(key=lambda x:x[0])
for p in pool: print(' | '.join(str(round(x,3)) if isinstance(x,float) else str(x) for x in p))
names={p[0] for p in pool}
print('BOHL not in pool:',[b for b in bohl if b not in names])
print('HWC not in pool:',[(b,hwc[b]['P_HABITABLE'],b in nea) for b in hwc if b not in names])
