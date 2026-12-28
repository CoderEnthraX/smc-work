"""alignment score by year, by side, against 'any candle, same side, same year'"""
from eq17 import *
def yrline(nm,f,Q,q,st='c100',cool=16):
    i,s,r,c=trades(f,Q,q,st,cool);R,C=out(st);a='%-26s %s %s n%4d'%(nm,('50','20','10','5','2')[q]+'%',st,len(i))
    for g in(0,1,2): k=~np.isnan(r[:,g]);x=(r[:,g]-c)[k];a+=' %2.0f%%%+.2f(%+.1f)'%(100*(r[k,g]>0).mean(),x.mean(),wt_(x,T_[i][k]))
    for sd in(0,1):
        a+=' | %s'%('buys' if sd==0 else 'sells')
        for g in(0,1):
            k=(s==sd)&~np.isnan(r[:,g]);x=(r[:,g]-c)[k];b=anyc(st,sd,g)[per[i[k]]].mean() if k.any() else np.nan;a+=' %d: %2.0f%%%+.2f (any candle %+.2f)'%(k.sum(),100*(r[k,g]>0).mean(),x.mean(),b)
    print(a)
    for g in(0,1): print('      %dR by year: '%(g+1)+' '.join('%s:%d %+.2f'%(E[p],(per[i]==p).sum(),np.nanmean((r[:,g]-c)[per[i]==p]) if (per[i]==p).any() else np.nan) for p in range(17)),flush=True)
_any={}
def anyc(st,sd,g):
    """mean net R of every candle per period"""
    R,C=out(st);k=(st,sd,g)
    if k not in _any: _any[k]=np.array([np.nanmean((R[per==p][:,sd,g]-C[per==p][:,sd])) for p in range(17)])
    return _any[k]
if __name__=='__main__':
    for n in ('day..200d','day..50d+asia+month','day+20d+50d','all32'):
        f=score(SETS[n]);Q=thr(f)
        for q in(2,3,4): yrline(n,f,Q,q)
