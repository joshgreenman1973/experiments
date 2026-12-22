import os, numpy as np
S=os.environ.get('WS_WORK','/tmp/claude-0/s/087985801703/scratchpad'); DL=S+'/dl/'; OUT=S+'/data/'
LAT,LON=40.7262,-73.9790          # east side of Tompkins Square Park
def save(n,a):
    a=np.ascontiguousarray(a,dtype=np.float32); a.tofile(OUT+n+'.f32'); print(n,a.shape)
U=np.array([np.sin(np.radians(29)),np.cos(np.radians(29))])   # "uptown" in east/north
V=np.array([np.cos(np.radians(29)),-np.sin(np.radians(29))])  # "crosstown east"
def ll2en(lon,lat):  # azimuthal equidistant metres around the window
    R=6371000.; a,b=np.radians(LAT),np.radians(lat); d=np.radians(np.asarray(lon)-LON)
    c=np.arccos(np.clip(np.sin(a)*np.sin(b)+np.cos(a)*np.cos(b)*np.cos(d),-1,1)); k=np.where(c<1e-9,1,c/np.maximum(np.sin(c),1e-12))
    return R*k*np.cos(b)*np.sin(d), R*k*(np.cos(a)*np.sin(b)-np.sin(a)*np.cos(b)*np.cos(d))
# --- time: 9 pm EST, 21 Dec 2026
JD=2461396.5+2/24-0.0   # 2026-12-22 02:00 UT
def enu():   # matrix equatorial -> ENU
    g=np.radians((280.46061837+360.98564736629*(JD-2451545))%360)+np.radians(LON); p=np.radians(LAT)
    return np.array([[-np.sin(g),np.cos(g),0],[-np.sin(p)*np.cos(g),-np.sin(p)*np.sin(g),np.cos(p)],[np.cos(p)*np.cos(g),np.cos(p)*np.sin(g),np.sin(p)]])
eps=np.radians(23.4393); ECL=np.array([[1,0,0],[0,np.cos(eps),-np.sin(eps)],[0,np.sin(eps),np.cos(eps)]]) # ecl->eq
GAL=np.array([[-0.0548755604,-0.8734370902,-0.4838350155],[0.4941094279,-0.4448296300,0.7469822445],[-0.8676661490,-0.1980763734,0.4559837762]]) # eq->gal
