# camera schedule: (seconds, log10 of frame width in metres), voice cues, frame list
from common import *; import json; from scipy.interpolate import PchipInterpolator as PI_
FPS=24; vo=json.load(open(OUT+'vo/vo.json'))
K=[(0,-16.25),(6,-15.15),(9.5,-14.72),(12.5,-14.2),(17.5,-13.55),(20.5,-12.3),(26.5,-10.2),(29,-9.3),(31.5,-8.95),(35.5,-8.0),(38,-7.45),(41,-7.05),(44,-5.15),(46.6,-4.35),(49.4,-2.6),(51.2,-1.72),(53,-1.25),(55.3,-.66),(58.8,-.12),(61.5,.75),(64.5,1.85),(67.5,2.65),(70,3.3),(73.5,4.45),(76,5.2),(81.5,7.05),(84.5,8.5),(87,10.0),(89,11.15),(91.5,12.55),(94.5,13.5),(97.3,14.0),(100,15.2),(105.5,17.2),(107.5,18.4),(110,19.8),(113.5,20.95),(116.3,21.35),(118.5,22.4),(121.5,23.4),(124.3,24.8),(127.5,25.6),(131,26.15),(134.5,26.5),(137,26.66)]
CUE=[1.0,6.4,12.0,20.2,28.6,37.6,43.8,51.4,55.4,61.2,69.4,76.0,83.4,91.0,98.8,106.4,117.0,125.4,135.2,144.2,153.4]
SW,RUSH0,RUSH1,END=139.0,146.6,152.4,163.0
def build():
    t=np.arange(int(END*FPS))/FPS; f=PI_(*zip(*K)); s=np.where(t<K[-1][0],f(np.minimum(t,K[-1][0])),26.66)
    g=PI_([SW,RUSH0,RUSH0+1.2,RUSH1-1.3,RUSH1,END],[-16.25,-16.05,-14.6,-1.6,-.52,-.30]); s=np.where(t>=SW,g(np.maximum(t,SW)),s)
    cmb=np.where(t<SW,-1,np.clip(1-(t-(SW+.8))/3.4,0,1)); cmb=np.where(t>=SW,cmb*cmb*(3-2*cmb),-1)
    bl=np.zeros_like(t)
    for c,w in((58.3,.16),(154.9,.62)): bl=np.maximum(bl,np.clip(1.25-np.abs(t-c)/w*1.25,0,1))
    fade=np.clip(t/1.6,0,1)*np.clip((END-.2-t)/2.0,0,1); title=np.clip((t-156.2)/1.4,0,1)
    return t,s,cmb,bl,fade,title
if __name__=='__main__':
    d=vo['dur']
    for i,(c,x) in enumerate(zip(CUE,d)): 
        n=CUE[i+1] if i+1<len(CUE) else END; print(i,c,round(c+x,2),'gap',round(n-c-x,2)); assert n-c-x>.5,i
    t,s,cmb,bl,fade,title=build(); json.dump(dict(fps=FPS,frames=[[round(float(v),5) for v in r] for r in zip(t,s,cmb,bl,fade,title)]),open(OUT+'frames.json','w')); print(len(t),'frames')
    ts=lambda x:f'{int(x//3600):02d}:{int(x//60)%60:02d}:{x%60:06.3f}'
    open(OUT+'captions.vtt','w').write('WEBVTT\n\n'+'\n'.join(f'{ts(c)} --> {ts(c+x+.3)}\n{l}\n' for c,x,l in zip(CUE,d,vo['text'])))
