exec(open('est.py').read())
yrs=list(range(1975,2006)); cities=sorted(d.department_name.unique(), key=lambda c:(c!=NY,c))
out=[]
for c in cities:
    sub=d[d.department_name==c].set_index('year').reindex(yrs)
    bad=[int(y) for y in yrs if (sub.loc[y,'months_reported']<12) or pd.isna(sub.loc[y,'homs_sum'])]
    f=lambda col:[None if pd.isna(x) else int(x) for x in sub[col]]
    out.append(dict(n=c,pop=[int(x) for x in sub.total_pop],hom=f('homs_sum'),rob=f('rob_sum'),vio=f('violent_crime'),bad=bad,
                    ab=c in early_abortion, cr=c in early_crack, ne=c in oldne))
json.dump(dict(years=yrs,cities=out),open('crime_data.json','w'),separators=(',',':'))
