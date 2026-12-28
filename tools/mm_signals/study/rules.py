"""trade test of simple rules. buy / sell = boolean arrays per candle; a signal = the first candle of a run (or after a pause), entry next minute's open"""
from ic import *
from lib import *
import functools
@functools.lru_cache(None)
def ctx(nm,sec):
    N,X,at,A=feats(nm,sec);B=tf(nm,sec);return dict(N={n:j for j,n in enumerate(N)},X=X,at=at,A=A,B=B,y=yr(B['t']),M=data(nm),nm=nm,sec=sec)
class C:
    """easy access: c('rng50') = column"""
    def __init__(s,nm,sec): s.__dict__.update(ctx(nm,sec))
    def __call__(s,n): return s.X[:,s.N[n]]
@njit(cache=True)
def edges(buy,sell,cool):
    """first candle of a run of the same side; after a signal the same side needs 'cool' candles"""
    n=len(buy);r=np.zeros(n,np.int8);lb=-10**9;ls=-10**9
    for i in range(1,n):
        if buy[i] and not buy[i-1] and i-lb>=cool: r[i]=1;lb=i
        elif sell[i] and not sell[i-1] and i-ls>=cool: r[i]=-1;ls=i
    return r
def stops(c,i,d,x,kind):
    """stop price; kind: ('atr',k) | ('low',n,buf) = lowest low of the last n candles - buf x ATR"""
    if kind[0]=='atr': return x-d*kind[1]*c.at[i]
    n,b=kind[1],kind[2];H=rmax_(c,n);L=rmin_(c,n);return np.where(d>0,L[i]-b*c.at[i],H[i]+b*c.at[i])
_R={}
def rmax_(c,n):
    k=(c.nm,c.sec,n,1)
    if k not in _R:_R[k]=rmax(c.B['h'],n)
    return _R[k]
def rmin_(c,n):
    k=(c.nm,c.sec,n,0)
    if k not in _R:_R[k]=rmin(c.B['l'],n)
    return _R[k]
def run(sec,fn,stop=('atr',4.),cool=16,eras=ER,maxbars=1440*40,raw=False):
    """fn(c) -> buy, sell ; returns {period: trades}"""
    out={};ev={}
    for e,(nm,a,b) in eras.items():
        if nm not in ev:
            c=C(nm,sec);bu,se=fn(c)
            ev[nm]=(c,np.where(bu,1,np.where(se,-1,0)).astype(np.int8) if raw else edges(np.asarray(bu,bool),np.asarray(se,bool),cool))
        c,s=ev[nm];i=np.flatnonzero((s!=0)&(c.y>=a)&(c.y<=b));k0=c.B['i1'][i];ok=k0<len(c.M['t']);i=i[ok];k0=k0[ok];d=s[i].astype(np.int64);x=c.M['o'][k0];st=stops(c,i,d,x,stop)
        W=walk(c.M['h'],c.M['l'],c.M['o'],c.M['c'],k0,d,st,0.,maxbars,LV);risk=(x-st)*d
        out[e]=dict(i=i,d=d,k0=k0,t=c.M['t'][k0],risk=risk,cost=(c.M['sp'][k0]+.07)/np.where(risk>0,risk,np.nan),stopi=W[:,0],mfe=W[:,1],hit=W[:,2:],valid=np.isfinite(W[:,1])&(risk>0),x=x,at=c.at[i])
    return out
def stat(O,tg,side=0):
    """per period n, win %, net R ; total net R and t (independent trades)"""
    z=[];s=[]
    for e,T in O.items():
        r=rr(T,tg,False);k=~np.isnan(r)
        if side: k&=T['d']==side
        n=int(k.sum());s.append((n,100*(r[k]>0).mean() if n else np.nan,(r-T['cost'])[k].mean() if n else np.nan));z.append((r-T['cost'])[k])
    z=np.concatenate(z);return s,len(z),(z.mean() if len(z) else np.nan),(z.mean()/z.std()*np.sqrt(len(z)) if len(z)>5 else np.nan)
def show(nm,O,tgs=(1.,2.,3.),sides=False):
    n='/'.join(str(int(T['valid'].sum())) for T in O.values());print('%-58s n %-24s'%(nm,n)+''.join(' | %gR'%t+''.join(' %2.0f(%+.2f)'%(a[1],a[2]) for a in stat(O,t)[0])+' = %+.3f t%+.1f'%stat(O,t)[2:] for t in tgs),flush=True)
    if sides:
        for sd,q in((1,'buys'),(-1,'sells')): print('%-58s n %-24s'%('    '+q,'/'.join(str(a[0]) for a in stat(O,1.,sd)[0]))+''.join(' | %gR'%t+''.join(' %2.0f(%+.2f)'%(a[1],a[2]) for a in stat(O,t,sd)[0])+' = %+.3f t%+.1f'%stat(O,t,sd)[2:] for t in tgs),flush=True)
