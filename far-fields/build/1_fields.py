"""Harvested area (CROPGRIDS v2) and livestock (FAO GLW4) -> 1 degree cells per country; keeps 0.5 degree cells for weather points."""
import numpy as np, pandas as pd, geopandas as gpd, zipfile, io, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from foods import F,A
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS=None; S=os.environ.get('FF_RAW',__file__.rsplit('/',2)[0]+'/raw/')
def one(k):
    if k in F:
        g=0
        for t in F[k]['tif']:
            a=np.array(Image.open(io.BytesIO(zipfile.ZipFile(S+'cg/ha.zip').read(f'CG-HA/2020_{t}.tif'))),dtype='f8')
            assert a.shape==(3600,7200),(k,a.shape); g=g+np.where(np.isfinite(a)&(a>0),a,0).reshape(360,10,720,10).sum((1,3))
    else:
        a=np.array(Image.open(S+f'glw/{A[k]["glw"]}.tif'),dtype='f8'); assert a.shape==(2160,4320),(k,a.shape)
        lat=np.cos(np.radians(90-(np.arange(2160)+.5)/12))[:,None]          # density per km2 -> heads
        g=(np.where(np.isfinite(a)&(a>0),a,0)*lat*85.9).reshape(360,6,720,6).sum((1,3))
    return k,g
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,list(F)+list(A)))
    lat=89.75-0.5*np.arange(360); lon=-179.75+0.5*np.arange(720); rows=[]
    for c,g in R:
        i,j=np.nonzero(g>0); rows.append(pd.DataFrame(dict(crop=c,lat=lat[i],lon=lon[j],area=g[i,j])))
        print(c,f'{g.sum():.4g}')
    d=pd.concat(rows); pts=d[['lat','lon']].drop_duplicates()
    w=gpd.read_file(S+'ne50.json')[['ADMIN','ISO_N3_EH','geometry']]
    p=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy(pts.lon,pts.lat),crs=4326)
    q=gpd.sjoin_nearest(p.to_crs(3857),w.to_crs(3857),max_distance=80000).drop_duplicates(['lat','lon'])
    d=d.merge(pd.DataFrame(q[['lat','lon','ADMIN','ISO_N3_EH']]),on=['lat','lon']); d.to_csv(S+'cells_all.csv',index=False)
    old=pd.read_csv(S+'cells.csv') if os.path.exists(S+'cells.csv') else None
    if old is not None: print('same as first build:',{c:bool(np.isclose(old[old.crop==c].area.sum(),d[d.crop==c].area.sum())) for c in old.crop.unique()})
