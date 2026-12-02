import pandas as pd, numpy as np, os, json
from scipy.optimize import minimize
C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','')
NY='New York City'
df=pd.read_csv(C+'ucr_crime_1975_2015.csv')
early_abortion=['Los Angeles','San Diego','San Francisco','San Jose','Oakland, Calif.','Long Beach, Calif.','Fresno, Calif.','Sacramento, Calif.','Seattle','Honolulu']
early_crack=['Atlanta','Boston','Detroit','Kansas City, Mo.','Miami','Newark, N.J.','San Francisco','Seattle','St. Louis, Mo.','Dallas','Denver','Minneapolis','Phoenix']
oldne=['Boston','Philadelphia','Baltimore','Washington, D.C.','Newark, N.J.','Pittsburgh','Buffalo, N.Y.','Cleveland','Detroit','Chicago','Milwaukee','St. Louis, Mo.','Cincinnati','Minneapolis']
d=df[(df.department_name!='National')&(df.department_name!='Louisville, Ky.')&(df.year<=2005)].copy()
counties=[n for n in d.department_name.unique() if 'County' in n or 'Mecklenburg' in n]
d=d[~d.department_name.isin(counties)]
def simplex_ls(A,b,ridge=0.0,intercept=False):
    n=A.shape[1]
    def f(w):
        r=A@w-b
        if intercept: r=r-r.mean()
        return r@r+ridge*w@w
    def g(w):
        r=A@w-b
        if intercept: r=r-r.mean()
        return 2*A.T@r+2*ridge*w
    res=minimize(f,np.ones(n)/n,jac=g,bounds=[(0,1)]*n,constraints=[{'type':'eq','fun':lambda w:w.sum()-1,'jac':lambda w:np.ones(n)}],method='SLSQP',options={'maxiter':1000,'ftol':1e-14})
    return res.x
def scm(Ymat,treated,T0,demean=False):
    yrs=Ymat.columns; pre=np.array(yrs<T0)
    y1=Ymat.loc[treated].values; Y0=Ymat.drop(treated).values
    w=simplex_ls(Y0[:,pre].T,y1[pre],intercept=demean)
    gap=y1-w@Y0
    if demean: gap=gap-gap[pre].mean()
    return pd.Series(gap,index=yrs), pd.Series(w,index=Ymat.drop(treated).index)
def sdid(Ymat,treated,T0):
    yrs=Ymat.columns; pre=np.array(yrs<T0); post=~pre
    y1=Ymat.loc[treated].values; Y0=Ymat.drop(treated).values
    N0,Tpre=Y0.shape[0],pre.sum(); Tpost=post.sum()
    sigma=np.std(np.diff(Y0[:,pre],axis=1))
    zeta=(1*Tpost)**0.25*sigma
    w=simplex_ls(Y0[:,pre].T,y1[pre],ridge=zeta**2*Tpre,intercept=True)
    lam=simplex_ls(Y0[:,pre],Y0[:,post].mean(1),ridge=1e-6*sigma**2*N0,intercept=True)
    gap=(y1-w@Y0)-(lam@y1[pre]-lam@(w@Y0[:,pre]))
    return pd.Series(gap,index=yrs),gap[post].mean(),pd.Series(w,index=Ymat.drop(treated).index),pd.Series(lam,index=yrs[pre])
