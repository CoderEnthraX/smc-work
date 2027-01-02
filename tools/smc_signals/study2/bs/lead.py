"""the lead: early arrow + big trend + strong arrow candle; neighbours, years, sides, pairs, against the same risk of Best BO"""
from fin import *;from exam import PR
def tab(L,**k):
    r=[];
    for f,o in L:
        g=f.copy();g['st']=strong(f,o,**k);r.append(g[(g.k==1)&(g.big==1)])
    return pd.concat(r)
sh=lambda g:'%4d 1R %2.0f%% 2R %2.0f%% %+.2fR avg %+.3f'%(len(g),100*g.w2.mean(),100*g.w4.mean(),g.r3.mean(),g.a.mean())
S=(900,1800,3600);A={s:[load(s)] for s in S};B={s:[load('%dXK'%s)] for s in S};X={s:[load('%d%s'%(s,p)) for p in PR] for s in S}
for nm,Q in(('2011-18 + 2021-26',A),('2004-11 + 2018-20 (new)',B),('11 pairs',X)):
    for s in S:g=tab(Q[s]);print('%-24s%3dm strong'%(nm,s//60),sh(g[g.st]),'| not strong',sh(g[~g.st]))
J=lambda s:A[s]+B[s]
for s in S:
    g=tab(J(s));q=g[g.st];print(s//60,'buy',sh(q[q.d==1]),'| sell',sh(q[q.d==-1]));y=pd.to_datetime(q.t,unit='s').dt.year
    print('   years at 2R:',' '.join('%d %+.1f(%d)'%(a,b.r3.mean(),len(b)) for a,b in q.groupby(y)))
print('neighbours 15m + 30m + 1h, 2R strong / rest')
for m in(10,15,20,30,50):print('m%3d'%m,'  '.join('%.1f/%.1f %+.2f/%+.2f(%d)'%(l,v,g[g.st].r3.mean(),g[~g.st].r3.mean(),g.st.sum()) for l in(2.5,4,5,7) for v in(0,1,1.5) for g in[pd.concat([tab(J(s),m=m,l=l,v=v) for s in S])]))
