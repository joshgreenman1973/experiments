def make_panels(minpop=250000, interp=True, end=2005):
    d3=d.copy(); d3.loc[(d3.months_reported<12),['homs_sum','rob_sum','violent_crime']]=np.nan
    p90=d3[d3.year==1990].set_index('department_name').total_pop
    d3=d3[d3.department_name.isin(p90[p90>=minpop].index)]
    pp=d3.pivot(index='department_name',columns='year',values='total_pop').copy()
    if interp:
        for y in range(1991,2000): pp[y]=pp[1990]+(pp[2000]-pp[1990])*(y-1990)/10
    out={}
    for v,k in [('homs_sum','hom'),('rob_sum','rob'),('violent_crime','vio')]:
        P=np.log(d3.pivot(index='department_name',columns='year',values=v)/pp*1e5).T.interpolate(limit_direction='both').T
        out[k]=P.loc[:,P.columns<=end]
    return out, p90
