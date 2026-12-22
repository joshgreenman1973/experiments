from common import *; import json,csv
M=enu(); T=(JD-2451545)/36525
el=dict(Mercury=(.38709927,.20563593,7.00497902,252.2503235,149472.67411175,77.45779628,48.33076593),Venus=(.72333566,.00677672,3.39467605,181.9790995,58517.81538729,131.60246718,76.67984255),Earth=(1.00000261,.01671123,0,100.46457166,35999.37244981,102.93768193,0),Mars=(1.52371034,.0933941,1.84969142,-4.55343205,19140.30268499,-23.94362959,49.55953891),Jupiter=(5.202887,.04838624,1.30439695,34.39644051,3034.74612775,14.72847983,100.47390909),Saturn=(9.53667594,.05386179,2.48599187,49.95424423,1222.49362201,92.59887831,113.66242448),Uranus=(19.18916464,.04725744,.77263783,313.23810451,428.48202785,170.9542763,74.01692503),Neptune=(30.06992276,.00859048,1.77004347,-55.12002969,218.45945325,44.96476227,131.78422574))
def pos(e,Ma):
    a,ec,I,L,Ld,w,O=e; E_=Ma+0
    for _ in range(30): E_=Ma+ec*np.sin(E_)
    x,y=a*(np.cos(E_)-ec),a*np.sqrt(1-ec*ec)*np.sin(E_); o=np.radians(w-O);O=np.radians(O);I=np.radians(I)
    X=x*np.cos(o)-y*np.sin(o);Y=x*np.sin(o)+y*np.cos(o); Z=Y*np.sin(I);Y=Y*np.cos(I)
    return np.stack([X*np.cos(O)-Y*np.sin(O),X*np.sin(O)+Y*np.cos(O),Z],-1)
now=lambda e:np.radians((e[3]+e[4]*T-e[5])%360)
earth=pos(el['Earth'],np.array(now(el['Earth']))); R=(M@ECL)
orb=[];pl={}
for n,e in el.items():
    m=now(e); pl[n]=(R@(pos(e,np.array(m))-earth)).tolist()
    ms=m-np.linspace(0,2*np.pi,721); p=(R@(pos(e,ms)-earth).T).T   # trail runs backwards from the planet
    orb.append(p)
save('orbits',np.array(orb))
# moon, main terms
r=np.radians; D=JD-2451545; L=218.316+13.176396*D; Mm=r(134.963+13.064993*D); F=r(93.272+13.22935*D); Dd=r(297.850+12.190749*D); Ms=r(357.529+.98560028*D)
lon=r(L+6.289*np.sin(Mm)+1.274*np.sin(2*Dd-Mm)+.658*np.sin(2*Dd)-.186*np.sin(Ms)); lat=r(5.128*np.sin(F)); dist=3.85e8-2.09e7*np.cos(Mm)
moon=R@np.array([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])*dist
ra,de=r(17.27*15),r(12.4); voy=M@np.array([np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)])*2.59e13
sun=R@(-earth)
G=GAL@M.T   # enu->gal
json.dump(dict(planets=pl,moon=moon.tolist(),voyager=voy.tolist(),sun=sun.tolist(),ecl=(R[:,2]).tolist(),eclx=R[:,0].tolist(),enu2gal=G.tolist(),enu2eq=M.T.tolist()),open(OUT+'sky.json','w'))
print('sun alt',np.degrees(np.arcsin(sun[2]/np.linalg.norm(sun))),'moon alt',np.degrees(np.arcsin(moon[2]/np.linalg.norm(moon))),'elong',np.degrees(np.arccos(sun@moon/np.linalg.norm(sun)/np.linalg.norm(moon))))
rows=[]
for d in csv.DictReader(open(DL+'hyg.csv.gz')):
    ds=float(d['dist'])
    if ds<=0 or ds>=99999: continue
    rows.append((float(d['x']),float(d['y']),float(d['z']),float(d['absmag']),float(d['ci'] or .6)))
a=np.array(rows); a[:,:3]=(M@a[:,:3].T).T; save('stars',a)
# Milky Way particles, galactic frame, kpc, sun at origin, centre at +x 8.2
rng=np.random.default_rng(4); N=520000
def disk(n,spread,h):
    r=rng.gamma(2,2.7,n); r=np.where(r<2.8,2.8+rng.random(n)*3,r); r=np.minimum(r,17+rng.normal(0,.8,n)); arm=rng.integers(0,4,n); pa=np.radians(13.)
    th=np.log(r/3.)/np.tan(pa)+arm*np.pi/2+rng.normal(0,spread,n)*(1+.8*(arm%2))+.35
    return np.stack([r*np.cos(th),r*np.sin(th),rng.laplace(0,h,n)],1)
A=disk(250000,.20,.10);B=disk(60000,.09,.04)
r=rng.exponential(3.4,110000); t=rng.random(110000)*6.2832; C=np.stack([r*np.cos(t),r*np.sin(t),rng.laplace(0,.28,110000)],1)
b=rng.normal(0,1,(100000,3))*rng.gamma(1.3,.55,(100000,1))*[1.5,.65,.55]; q=np.radians(28); b[:,:2]=b[:,:2]@np.array([[np.cos(q),np.sin(q)],[-np.sin(q),np.cos(q)]])
X=np.concatenate([A,B,C,b]); X[:,:2]*=-1; X[:,0]+=8.2
k=np.concatenate([np.full(len(A),0),np.full(len(B),1),np.full(len(C),2),np.full(len(b),3)])
save('galaxy',np.c_[X,k][rng.permutation(len(X))])
