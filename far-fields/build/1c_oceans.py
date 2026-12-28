"""FAO major fishing areas -> light outlines for the map (degrees, one decimal)."""
import geopandas as gpd,json,os
S=os.environ.get('FF_RAW',__file__.rsplit('/',2)[0]+'/raw/'); OUT=__file__.rsplit('/',2)[0]+'/data/'
g=gpd.read_file(S+'fish/areas.json')[['F_CODE','geometry']]; g['geometry']=g.geometry.make_valid().simplify(.35); r=[]
for c,m in g.values:
    P=[p for p in (m.geoms if hasattr(m,'geoms') else [m]) if p.geom_type=='Polygon' and p.area>3]
    r.append([c,[[[round(x,1),round(y,1)] for x,y in q.coords] for p in P for q in [p.exterior]+[h for h in p.interiors if h.length>8]]])
json.dump(r,open(OUT+'oceans.json','w'),separators=(',',':')); print(len(r),'areas',os.path.getsize(OUT+'oceans.json')//1024,'KB')
