exec(open('est.py').read()); exec(open('panels.py').read())
import itertools
early_abortion=['Los Angeles','San Diego','San Francisco','San Jose','Oakland, Calif.','Long Beach, Calif.','Fresno, Calif.','Sacramento, Calif.','Seattle','Honolulu']
early_crack=['Atlanta','Boston','Detroit','Kansas City, Mo.','Miami','Newark, N.J.','San Francisco','Seattle','St. Louis, Mo.','Dallas','Denver','Minneapolis','Phoenix']
oldne=['Boston','Philadelphia','Baltimore','Washington, D.C.','Newark, N.J.','Pittsburgh','Buffalo, N.Y.','Cleveland','Detroit','Chicago','Milwaukee','St. Louis, Mo.','Cincinnati','Minneapolis']
PAN,p90=make_panels(end=2001); big=[c for c in p90.index if p90[c]>=700000]
pools={'all':None,'abortion':early_abortion,'crack':early_crack,'big':'big','nemw':oldne}
rows=[]
for k,(pn,pool),T0,ys,m in itertools.product(PAN,pools.items(),range(1990,1996),(1975,1980),('scm','dscm','sdid')):
    Ym=PAN[k].loc[:,PAN[k].columns>=ys]
    if pool=='big': Ym=Ym.loc[[c for c in Ym.index if c in big]]
    elif pool: Ym=Ym.loc[[NY]+[c for c in pool if c in Ym.index]]
    g=sdid(Ym,NY,T0)[0] if m=='sdid' else scm(Ym,NY,T0,demean=(m=='dscm'))[0]
    pre=g.index<T0
    rows.append(dict(o=k,p=pn,t=T0,s=ys,m=m,e=round(float(g[~pre].mean()),4),f=round(float(np.sqrt((g[pre]**2).mean())),4)))
pd.DataFrame(rows).to_json('spec.json',orient='records')
