# score for the second film: slow chords, one bell for each object as it appears, and a marble
from common import *; import json, soundfile as sf; from scipy.signal import fftconvolve,butter,sosfilt,resample_poly
SR=48000; END=160.; N=int(END*SR); t=np.arange(N)/SR; rng=np.random.default_rng(11)
CUE=[1.6,8.64,14.09,19.99,30.29,37.65,45.68,54.3,59.78,67.21,78.64,82.7,91.04,97.51,104.11,112.44,120.2,128.55,137.14,145.46,149.83]
vo=json.load(open(OUT+'vo2/vo.json')); L,R,wL,wR=(np.zeros(N) for _ in range(4)); hz=lambda m:440*2**((m-69)/12)
def put(x,t0,pan=0,g=1,wet=.5):
    i=int(t0*SR); x=x[:max(0,N-i)]*g; a,b=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
    L[i:i+len(x)]+=x*a*(1-wet);R[i:i+len(x)]+=x*b*(1-wet);wL[i:i+len(x)]+=x*a*wet;wR[i:i+len(x)]+=x*b*wet
def bell(m,d=5.,b=1.):
    q=np.arange(int(d*SR))/SR; f=hz(m); x=sum(a*np.sin(2*np.pi*f*k*q+p)*np.exp(-q*c) for k,a,c,p in((1,1,1.1,0),(2.001,.38*b,2.1,1),(3.01,.16*b,3.4,2),(4.17,.09*b,6,0),(6.8,.04*b,11,1))); return x*np.minimum(q/.006,1)*np.minimum((d-q)/.3,1)
CH=[(0,[41,48,57,60,64]),(8.6,[38,45,53,57,64]),(14,[34,46,53,60,65]),(20,[36,43,52,59,62]),(30.3,[33,45,52,57,64]),(37.6,[41,48,55,60,64]),(45.7,[38,45,50,57,65]),(54.3,[34,41,50,57,60]),(59.8,[36,43,55,59,64]),(67.2,[29,41,48,57,64]),(77.6,[41,48,57,60,64]),(91,[45,52,59,64]),(97.5,[38,45,53,57,60]),(104.1,[34,41,50,57,62]),(112.4,[36,43,52,60,64]),(120.2,[33,40,52,57,60]),(128.5,[26,38,45,53,56]),(137.1,[34,41,53,57,64]),(144.8,[41,48,57,60,64]),(152.2,[41,48,57,60,65]),(160,None)]
for (a,c),(b,_) in zip(CH[:-1],CH[1:]):
    d=b-a+3.2; q=np.arange(int(d*SR))/SR; env=np.minimum(q/2.4,1)*np.clip((d-q)/3.2,0,1)
    for j,m in enumerate(c):
        f=hz(m); x=0
        for det in(-.0022,.0019):
            ph=2*np.pi*f*(1+det)*q+rng.random()*6; x=x+np.sin(ph)+.33*np.sin(2*ph)*(.6+.4*np.sin(q*.5+j))+.12*np.sin(3*ph)
        put(x*env*(.8+.2*np.sin(q*.37+j*2)),a,(j/len(c)-.4)*1.3,.030,.55)
# far things ring high as they recede; in the second half each bell drops as the object grows
for a,m in((2.2,72),(9.2,76),(15.4,69),(31.0,67),(33.9,64),(39.2,74),(47.2,72),(56.4,77),(63.4,79),(71.,81)): put(bell(m),a,np.sin(a)*.6,.095,.62)
for a,m,g in((79,72,.09),(83.2,88,.05),(86,84,.07),(88.4,79,.08),(91.4,96,.035),(97.8,65,.10),(99.6,60,.11),(104.4,53,.13),(112.7,48,.14),(120.9,41,.17),(129.6,36,.17),(137.4,57,.11)): put(bell(m,7.),a,np.sin(a*2)*.5,g,.6)
def swell(a,d,m,g):  # low tone under the big arrivals
    q=np.arange(int(d*SR))/SR; e=np.minimum(q/1.6,1)*np.clip((d-q)/2.5,0,1); put((np.sin(2*np.pi*hz(m)*q)+.5*np.sin(2*np.pi*hz(m+.06)*q)+.25*np.sin(4*np.pi*hz(m)*q))*e,a,0,g,.3)
swell(120.4,8,33,.06);swell(129,8.5,26,.11)
def noise(lo,hi):
    w=rng.normal(size=(2,N)); return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),w)
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)); W=lambda a,b,c,d:sm(a,b,t)*(1-sm(c,d,t))
win=np.maximum.reduce([W(0,1,14.5,17),W(77.5,79,91,93)*.8,W(97,99,113,116),W(144.4,145.6,158,160)]); w=noise(300,1100); L+=w[0]*win*.022;R+=w[1]*win*.022
cty=np.maximum(W(15,18,33,37),W(112,115,126,131)); w=noise(60,190); L+=w[0]*cty*.06;R+=w[1]*cty*.06
sun=W(21,23,28.6,30.6)+W(104.6,106,111,113); w=noise(70,340); L+=w[0]*sun*.07;R+=w[1]*sun*.07
# purr, then the marble: a tap, a roll along stone, a drop, and four small bounces a long way down
P=W(145,146.4,151.6,152.3)+W(154.6,156,158,159.8); br=np.sin(2*np.pi*t/2.6); rate=25+2.2*np.sign(br)*np.abs(br)**.4; pu=np.maximum(0,np.sin(2*np.pi*np.cumsum(rate)/SR))**5; w=noise(70,520); pr=w[0]*pu*(.35+.65*np.abs(br))*P*.38; L+=pr;R+=pr
def click(f,d=.12): q=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*q)*np.exp(-q*c) for k,a,c in((1,1,60),(2.71,.6,90),(5.1,.35,140)))*np.minimum(q/.0004,1)
put(click(2300),152.55,-.1,.10,.3); roll=W(152.56,152.62,153.12,153.18); w=noise(900,3800); rr=(w[0]*.6+w[0]*np.maximum(0,np.sin(2*np.pi*np.cumsum(20+50*sm(152.5,153.2,t))/SR)))*roll*.045; L+=rr;R+=rr
g0=153.17+1.67 # five floors: 14 m of falling takes 1.7 seconds
for k,(dt,g) in enumerate(((0,.13),(.42,.075),(.70,.045),(.88,.028),(.99,.018))): put(click(2900+k*60),g0+dt,-.15-.05*k,g,.75)
q=np.arange(int(3.6*SR))/SR; ir=[rng.normal(size=len(q))*np.exp(-q*1.75)*np.minimum(q/.02,1) for _ in range(2)]; lp=butter(1,3800,fs=SR,output='sos'); ir=[sosfilt(lp,i) for i in ir]; ir=[i/np.sqrt((i**2).sum()) for i in ir]
L+=fftconvolve(wL,ir[0])[:N];R+=fftconvolve(wR,ir[1])[:N]
v=np.zeros(N)
for i,c0 in enumerate(CUE):
    x,sr=sf.read(OUT+f'vo2/{i:02d}.wav'); x=resample_poly(x,SR//sr,1); x=sosfilt(butter(2,75,'high',fs=SR,output='sos'),x); k=int(c0*SR); v[k:k+len(x)]+=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.125
e=np.sqrt(np.maximum(sosfilt(butter(1,2.2,fs=SR,output='sos'),v**2),0)); duck=1-.52*np.clip(e/.05,0,1); wv=fftconvolve(v,ir[0])[:N]*.035
f=np.clip(t/1.5,0,1)*np.clip((END-t)/2.,0,1); M=np.stack([(L*duck*.95+v+wv)*f,(R*duck*.95+v+wv)*f],1); print('peak',np.abs(M).max()); M=np.tanh(M*1.15)/1.15; sf.write(OUT+'mix2.wav',M*min(1,.89/np.abs(M).max()),SR)
d=vo['dur']
for i,(c,x) in enumerate(zip(CUE,d)): assert (CUE[i+1] if i+1<len(CUE) else END)-c-x>.5,i
ts=lambda x:f'{int(x//3600):02d}:{int(x//60)%60:02d}:{x%60:06.3f}'
open(OUT+'captions2.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{ts(c)} --> {ts(c+x+.3)}\n{l}\n' for c,x,l in zip(CUE,d,vo['text'])))
