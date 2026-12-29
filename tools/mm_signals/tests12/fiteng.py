from data import *
def frames():
    f,m15,m5,m1,old=(BASE[k] for k in('f','m15','m5','m1','old'))
    F={}
    c0=m15.index[0]
    full=pd.concat([f[f.index<c0],m15])
    o2=old.copy(); o2=o2[o2.index<pd.Timestamp('2021-01-03')]; o2.index=(o2.index-pd.Timedelta(hours=7)).tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT').tz_convert('UTC'); o2=o2[o2.index.notna()]
    full2=pd.concat([o2,full])
    F['1h']=agg(full,'1h');F['4h']=agg(full,'4h')
    for x in('1D','1W','1M'):F[x]=agg(full2,x)
    F['15m']=m15.assign(u=m15.index)
    f5=agg(f[(f.index>='2026-06-01')&(f.index<m5.index[0])],'5min'); F['5m']=pd.concat([f5,m5.assign(u=m5.index)])
    F['1m']=m1.assign(u=m1.index)
    return F
def wma(x,n):
    w=np.arange(1,n+1);r=np.full(len(x),np.nan);r[n-1:]=np.convolve(x,w[::-1],'valid')/w.sum();return r
class R:pass
def prep(g):
    r=R();r.o,r.h,r.l,r.c=(g[k].values.astype(float) for k in'ohlc');r.t=pd.DatetimeIndex(g.u)
    pc=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,pc)-np.minimum(r.l,pc);r.atr=wma(r.tr,14);r.av=wma(r.c,14);r.s=np.r_[np.nan,np.diff(r.av)];return r
def zz(r,N,same=True,mk=1.0,slope=True):
    H=pd.Series(r.h).rolling(N,min_periods=N).max().values;L=pd.Series(r.l).rolling(N,min_periods=N).min().values
    d=0;e=0;sig=None;P=[];kill=[];P0=0
    for i in range(N,len(r.c)):
        u=r.h[i]>=H[i];w=r.l[i]<=L[i];nd=1 if u and not w else -1 if w and not u else d;ev=0
        if nd!=d:
            if d:P.append((-d,e,sig))
            d=nd;e=i;sig=None;ev=1
        elif d==1 and r.h[i]>r.h[e] or d==-1 and r.l[i]<r.l[e]:
            if sig is not None:kill.append((-d,sig,i))
            e=i;sig=None;ev=2
        if d and sig is None and (same or not ev):
            a=r.atr[e-1];B=r.h[e]-mk*a if d==1 else r.l[e]+mk*a
            if (not slope or -d*r.s[i]>1e-7) and -d*(r.c[i]-B)>0:sig=i
    P.append((-d,e,sig));return P,kill
