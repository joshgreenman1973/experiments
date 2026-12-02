from lab import *
PAN,p90=make_panels(end=2001)
print('cities',PAN['hom'].shape)
for T0 in (1991,1994):
    for k in ('hom','rob','vio'):
        Y=PAN[k]
        g,_=scm(Y,NY,T0); s=sdid(Y,NY,T0)
        post=g.index>=T0
        # ranks via placebos
        def rank(method):
            effs={}
            for c in Y.index:
                Yc=Y if c==NY else Y.drop(NY)
                e=sdid(Yc,c,T0)[1] if method=='sdid' else scm(Yc,c,T0)[0][lambda x:x.index>=T0].mean()
                effs[c]=e
            s_=pd.Series(effs); return int((s_<=s_[NY]).sum()), s_
        rs,_=rank('scm'); rd,pl=rank('sdid')
        print(T0,k,'SCM %.0f%%'%(100*(np.exp(g[post].mean())-1)),'SDID %.0f%%'%(100*(np.exp(s[1])-1)),'rank',rs,rd,'SDID SE %.3f'%pl.drop(NY).std())
