# original score, synthesised: one bell per power of ten, an endless-falling drone tied to camera speed, and a purr
from timeline import *; import soundfile as sf; from scipy.signal import fftconvolve,butter,sosfilt,resample_poly
SR=48000; N=int(END*SR); t=np.arange(N)/SR; rng=np.random.default_rng(5)
ft,s,cmb,bl,fade,title=build(); S_=np.interp(t,ft,s)
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)); win=lambda a,b,c,d:sm(a,b,S_)*(1-sm(c,d,S_))
L=np.zeros(N);R=np.zeros(N); wetL=np.zeros(N); wetR=np.zeros(N)
hz=lambda m:440*2**((m-69)/12)
def put(x,t0,pan=0,g=1,wet=.5):
    i=int(t0*SR); x=x[:max(0,N-i)]*g; a,b=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)
    L[i:i+len(x)]+=x*a*(1-wet);R[i:i+len(x)]+=x*b*(1-wet);wetL[i:i+len(x)]+=x*a*wet;wetR[i:i+len(x)]+=x*b*wet
def bell(m,d=4.5,b=1.):
    q=np.arange(int(d*SR))/SR; f=hz(m); x=sum(a*np.sin(2*np.pi*f*k*q+p)*np.exp(-q*c) for k,a,c,p in((1,1,1.1,0),(2.001,.38*b,2.1,1),(3.01,.16*b,3.4,2),(4.17,.09*b,6,0),(6.8,.04*b,11,1))); return x*np.minimum(q/.006,1)*np.minimum((d-q)/.3,1)
# pads: slow chords per section
CH=[(0,[38,45,52,57,64]),(12,[41,48,55,60,64]),(20,[36,43,50,59]),(28.6,[38,45,53,57,60]),(43.8,[34,41,50,57,60]),(51,[41,48,57,60,67]),(61.2,[36,43,52,59,62]),(76,[33,45,52,59,64]),(83.4,[38,45,52,57,64]),(98.8,[34,46,53,60]),(106.4,[36,43,55,59,64]),(117,[33,45,52,60,67]),(125.4,[34,41,53,57,64]),(135.2,[38,45,50,57,62]),(146.6,[43,50,55,60]),(152.4,[41,48,57,60,64,67]),(163,None)]
for (a,c),(b,_) in zip(CH[:-1],CH[1:]):
    d=b-a+3.5; q=np.arange(int(d*SR))/SR; env=np.minimum(q/2.8,1)*np.clip((d-q)/3.5,0,1)
    for j,m in enumerate(c):
        f=hz(m); x=0
        for det in(-.0022,.0019): 
            ph=2*np.pi*f*(1+det)*q+rng.random()*6; x=x+np.sin(ph)+.33*np.sin(2*ph)*(.6+.4*np.sin(q*.5+j))+.12*np.sin(3*ph)
        put(x*env*(.8+.2*np.sin(q*.37+j*2)),a,(j/len(c)-.4)*1.3,.030,.55)
# endless descending tone: falls as the frame widens
ph=S_*.55
for k in range(9):
    o=(k-ph)%9; f=27.5*2**o; a=np.exp(-((o-3.6)/1.7)**2); x=np.sin(2*np.pi*np.cumsum(f)/SR)*a; sp=np.clip(np.gradient(S_,1/SR),0,3.2)/1.2; g=.040*np.minimum(sp,2.0); L+=x*g*.6;R+=x*g*.6;wetL+=x*g*.3;wetR-=x*g*.3
# a bell at every power of ten
MEL=[62,69,65,72,64,69,67,74,65,72,69,76,67,74,64,71]
tt=np.arange(0,SW,1/200.); fs=np.interp(tt,ft,s); c=0
for n in range(-16,27):
    i=np.argmax(fs>=n)
    if fs[i]>=n: put(bell(MEL[c%16]+(0 if c%3 else -12),5),tt[i],np.sin(c*1.9)*.6,.085,.62); c+=1
t2=np.arange(SW,END,1/400.); f2=np.interp(t2,ft,s)
for n in np.arange(-16,-.4,.5):
    i=np.argmax(f2>=n); put(bell(50+[0,3,5,7,10][int((n+16)*2)%5]+12*(int((n+16)*2)//5)*.5//1,1.6,.7),t2[i],np.sin(n*3)*.7,.05+.03*(n+16)/16,.5)
for j,m in enumerate([53,60,65,69,72,76]): put(bell(m,8),153.0-.6+j*.11,j*.2-.5,.10,.6)
def noise(lo,hi):
    w=rng.normal(size=(2,N)); return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),w)
F=np.maximum(np.where(t<SW,1-sm(-15.3,-14.3,S_),(1-sm(-15.2,-14.,S_))),np.where(t<SW,sm(26.,26.6,S_),0)); w=noise(35,260); L+=w[0]*F*.20;R+=w[1]*F*.20
W=win(-.5,.3,3.3,4.2)*(.6+.4*np.sin(t*.7)*np.sin(t*.23)); w=noise(300,1100); L+=w[0]*W*.028;R+=w[1]*W*.028; w=noise(60,190); H=win(.9,2.2,4.2,5.2); L+=w[0]*H*.07;R+=w[1]*H*.07
# heartbeat, a cat's: about 150 a minute
B=win(-7.9,-7.2,-3.2,-1.9)*(t<SW)
for k in np.arange(30,55,.40):
    g=np.interp(k,t[::480],B[::480])
    if g>.02:
        q=np.arange(int(.22*SR))/SR; x=np.sin(2*np.pi*(52*q+2.2*(1-np.exp(-q*40))))*np.exp(-q*24); put(x,k,0,.30*g,.15); put(x*.6,k+.13,0,.30*g,.15)
# purr: rough pulses near 25 Hz, breathing in and out
P=np.where(t<SW,win(-1.9,-1.1,.1,.8),sm(-1.0,-.52,S_)*np.clip((END-t)/2.5,0,1)); br=np.sin(2*np.pi*t/2.6); rate=25+2.2*np.sign(br)*np.abs(br)**.4; pu=np.maximum(0,np.sin(2*np.pi*np.cumsum(rate)/SR))**5; w=noise(70,520); pr=w[0]*pu*(.35+.65*np.abs(br)); L+=pr*P*.42;R+=pr*P*.42
# room
q=np.arange(int(3.6*SR))/SR; ir=[rng.normal(size=len(q))*np.exp(-q*1.75)*np.minimum(q/.02,1) for _ in range(2)]; lp=butter(1,3800,fs=SR,output='sos'); ir=[sosfilt(lp,i) for i in ir]; ir=[i/np.sqrt((i**2).sum()) for i in ir]
L+=fftconvolve(wetL,ir[0])[:N]*1.0;R+=fftconvolve(wetR,ir[1])[:N]*1.0
v=np.zeros(N)
for i,c0 in enumerate(CUE):
    x,sr=sf.read(OUT+f'vo/{i:02d}.wav'); x=resample_poly(x,SR//sr,1); x=sosfilt(butter(2,75,'high',fs=SR,output='sos'),x); k=int(c0*SR); v[k:k+len(x)]+=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.125
e=np.sqrt(np.maximum(sosfilt(butter(1,2.2,fs=SR,output='sos'),v**2),0)); duck=1-.52*np.clip(e/.05,0,1)
wv=fftconvolve(v,ir[0])[:N]*.035
f=np.clip(t/1.5,0,1)*np.clip((END-t)/2.2,0,1); M=np.stack([(L*duck*.95+v+wv)*f,(R*duck*.95+v+wv)*f],1); print('peak',np.abs(M).max(),'music rms',np.sqrt((L**2).mean())); M=np.tanh(M*1.15)/1.15; sf.write(OUT+'mix.wav',M*min(1,.89/np.abs(M).max()),SR)
