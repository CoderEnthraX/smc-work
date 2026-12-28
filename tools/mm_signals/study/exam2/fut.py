"""daily futures closes (public pysystemtrade files): one close per day (the 23:00 row, else the last row). adj = back-adjusted price, raw = price of the traded contract.
returns = change of adj / raw price of the day before -> index without contract jumps (= what a trade earns after financing).
everything before May 2011 is part of the second hidden exam: locked unless EXAM2=1"""
import csv,os,numpy as np,functools
S=os.path.dirname(os.path.abspath(__file__));CUT=np.datetime64('2011-05-01')
def _read(f,k):
    d={}
    with open(f) as h:
        for x in csv.DictReader(h):
            v=x[k]
            if v in('','nan'): continue
            day=x['DATETIME'][:10];c=x['DATETIME'][11:16]
            if day not in d or c=='23:00' or (d[day][0]!='23:00' and c>=d[day][0]): d[day]=(c,float(v))
    return d
@functools.lru_cache(None)
def fut(name,a='1900-01-01',b='2100-01-01'):
    A=_read(f'{S}/fut/{name}_adj.csv','price');R=_read(f'{S}/fut/{name}_mult.csv','PRICE');D=sorted(set(A)&set(R));t=np.array(D,'datetime64[D]');q=(t>=np.datetime64(a))&(t<np.datetime64(b))
    if os.environ.get('EXAM2')!='1': q&=t>=CUT
    t=t[q];adj=np.array([A[x][1] for x in D])[q];raw=np.array([R[x][1] for x in D])[q];r=np.r_[0.,np.diff(adj)/raw[:-1]]
    return t,r,raw
def rmx(x,n):
    from numpy.lib.stride_tricks import sliding_window_view as w
    y=np.full(len(x),np.nan);y[n-1:]=w(x,n).max(1);return y
def rmean(x,n):
    c=np.cumsum(np.r_[0.,x]);y=np.full(len(x),np.nan);y[n-1:]=(c[n:]-c[:-n])/n;return y
NC=(5,10,20,50,100,200)
def facts(r,ns=NC,n=14,m=250):
    """place in the ranges of the closes (-0.5 .. 0.5) and calm ratio, known at the close of the day"""
    p=np.cumsum(np.log1p(r));P=[]
    for k in ns: H=rmx(p,k);L=-rmx(-p,k);P.append(np.where(H>L,(p-L)/np.where(H>L,H-L,1.)-.5,0.))
    f=np.mean(P,0);a=np.abs(r);a[0]=np.nan if False else 0.;v=rmean(a,n);return f,v/rmean(a,m),v*1.2533,p     # v*1.2533 = one normal day's standard deviation
def bt(x,t,L=14):
    """mean, t-value by blocks of L days"""
    if len(x)<8: return np.nan,np.nan
    w=t.astype(int)//L;b=np.add.reduceat(x,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]]));return x.mean(),b.sum()/max(np.sqrt((b**2).sum()),1e-12)
def fwd(p,sd,h):
    """move of the next h days in units of sd*sqrt(h)"""
    y=np.full(len(p),np.nan);y[:-h]=(p[h:]-p[:-h])/(sd[:-h]*np.sqrt(h));return y
def table(lb,t,d,on,p,sd,hs=(1,2,3,5,10,20),L=(7,7,7,14,28,56)):
    s='%-34s n%5d'%(lb,on.sum())
    for h,l in zip(hs,L):
        y=fwd(p,sd,h)*d;k=on&~np.isnan(y);m,q=bt(y[k],t[k],l);s+=' | %2dd %4.1f%% %+.3f (%+.1f)'%(h,100*(y[k]>0).mean() if k.any() else np.nan,m,q)
    print(s,flush=True)
if __name__=='__main__':
    t,r,raw=fut('GOLD');f,c,sd,p=facts(r);print('days',len(t),t[0],t[-1],'biggest daily moves %',np.round(100*np.sort(r)[[0,1,-2,-1]],1))
    d=np.sign(np.nan_to_num(f));k=~np.isnan(f)&~np.isnan(c)
    print('columns: share of days that ended in the direction, mean move in units of normal noise, (t)')
    table('all days, direction of place',t,d,k,p,sd)
    for th in(.30,.36,.40,.44): 
        table(f'place>={th} calm',t,d,k&(abs(f)>=th)&(c<1),p,sd);table(f'place>={th} not calm',t,d,k&(abs(f)>=th)&(c>=1),p,sd)
    table('  buys .36 calm',t,d,k&(f>=.36)&(c<1),p,sd);table('  sells .36 calm',t,d,k&(f<=-.36)&(c<1),p,sd);table('all days as buys',t,np.ones(len(t)),k,p,sd)
