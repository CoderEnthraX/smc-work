"""Study library: data (OLD 2011-05..2018-06 Dukascopy ticks -> M1, NEW 2021-01..2026-10 FxPro M1), timeframes, arrows, outcomes."""
import numpy as np, os, functools
from numba import njit
from zoneinfo import ZoneInfo
import datetime as dt
S=os.path.dirname(os.path.abspath(__file__))
NY=ZoneInfo('America/New_York')

def _old():
    D=np.dtype([('t','i8'),('o','f8'),('h','f8'),('l','f8'),('c','f8'),('ao','f8'),('ah','f8'),('al','f8'),('ac','f8'),('sp','f8'),('n','i4'),('pad','i4')])
    a=np.concatenate([np.fromfile(f'{S}/d{y}.bin',D) for y in range(2011,2019)])
    r={k:np.round((a[k]+a['a'+k])*50,3) for k in 'ohlc'}; r['t']=a['t']; r['v']=a['n'].astype(float); r['sp']=np.round(a['ao']*100-a['o']*100,3)
    r['sp']=np.where(r['sp']>0,r['sp'],a['sp']*100); return r
def _new():
    z=np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz'); r={k:z[k]/100. for k in 'ohlc'}; r['t']=z['t'].astype('int64'); r['v']=z['tv'].astype(float); r['sp']=z['sp']/100.
    for k in 'ohlc': r[k]=np.round(r[k]+r['sp']/2,3)     # mid price
    return r

# other markets (Dukascopy ticks, same source): name = 'XAG' or 'XAG:2011:2014' ; files mk/<name>_<year>.bin ; factor to the normal price, commission of a round trip in price units
MK={'XAG':(100.,.0014),'EUR':(1.,.00007),'GBP':(1.,.00007),'JPY':(1.,.007)}
def _mk(name):
    k,a,b=(name.split(':')+['2000','2100'])[:3] if ':' in name else (name,'2000','2100');f=MK[k][0]
    D=np.dtype([('t','i8'),('o','f8'),('h','f8'),('l','f8'),('c','f8'),('ao','f8'),('ah','f8'),('al','f8'),('ac','f8'),('sp','f8'),('n','i4'),('pad','i4')])
    a=np.concatenate([np.fromfile(f'{S}/mk/{k}_{y}.bin',D) for y in range(int(a),int(b)+1) if os.path.exists(f'{S}/mk/{k}_{y}.bin') and os.path.getsize(f'{S}/mk/{k}_{y}.bin')>10**6])
    r={q:(a[q]+a['a'+q])*.5*f for q in 'ohlc'};r['t']=a['t'];r['v']=a['n'].astype(float);r['sp']=(a['ao']-a['o'])*f;r['sp']=np.where(r['sp']>0,r['sp'],a['sp']*f)
    w=(r['t']+ny_off(r['t'])-61200)//86400;w=(w+3)%7;k=(w!=4)&(w!=5);return {q:v[k] for q,v in r.items()}    # no weekend quotes: trading days start Sun .. Thu 17:00 New York

# ejtraderLabs 15m candles (UTC+2, European summer time): 'EJ_<SYMBOL>:from:to'. The years 2015-2020 are hidden for every symbol unless EXAM=1 is set
EJS={'XAUUSD':(100.,.30,.07),'EURUSD':(1e5,.00010,.00007),'GBPUSD':(1e5,.00015,.00007),'USDJPY':(1e3,.012,.007),'AUDUSD':(1e5,.00013,.00007),'USDCAD':(1e5,.00016,.00007),'USDCHF':(1e5,.00016,.00007),'EURGBP':(1e5,.00013,.00007),'EURJPY':(1e3,.016,.007),'GBPJPY':(1e3,.024,.007),'AUDJPY':(1e3,.018,.007),'EURCHF':(1e5,.00018,.00007)}
def _ej(name):
    k,a,b=name[3:].split(':');z=np.load(f'{S}/ej/{k}.npz');f,sp,_=EJS[k];t=z['t']-7200;t=t-lon_off(t)                       # broker clock -> UTC
    y=t.astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970;q=(y>=int(a))&(y<=int(b))
    if os.environ.get('EXAM')!='1': assert not ((y>=2015)&(y<=2020)&q).any(),'hidden years'
    r={x:z[x][q]/f+sp/2 for x in 'ohlc'};r['t']=t[q];r['v']=z['v'][q];r['sp']=np.full(q.sum(),sp);return r
# the user's own OANDA 15m chart file (Feb - 22 Dec 2026): 'OANDA'
def _oanda():
    import csv
    r=[];
    for x in list(csv.reader(open('/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/11d7eed7-OANDA_XAUUSD__15_1.csv')))[1:]: r.append((dt.datetime.fromisoformat(x[0]).timestamp(),float(x[1]),float(x[2]),float(x[3]),float(x[4]),float(x[5] or 0)))
    a=np.array(r);return dict(t=a[:,0].astype('int64'),o=a[:,1],h=a[:,2],l=a[:,3],c=a[:,4],v=a[:,5],sp=np.full(len(a),.30))
def ny_off(t):
    """New York UTC offset in seconds for every time (vectorised through DST change dates)"""
    ys=range(int(np.datetime64(int(t[0]),'s').astype('datetime64[Y]').astype(int))+1970,int(np.datetime64(int(t[-1]),'s').astype('datetime64[Y]').astype(int))+1971)
    off=np.full(len(t),-18000,'int64')
    for y in ys:
        a=dt.datetime(y,3,8,7,tzinfo=dt.timezone.utc); a+=dt.timedelta(days=(6-a.weekday())%7)
        b=dt.datetime(y,11,1,6,tzinfo=dt.timezone.utc); b+=dt.timedelta(days=(6-b.weekday())%7)
        if y<2007:           # old US rule: first Sunday of April .. last Sunday of October (repaired after the second exam)
            a=dt.datetime(y,4,1,7,tzinfo=dt.timezone.utc); a+=dt.timedelta(days=(6-a.weekday())%7)
            b=dt.datetime(y,10,25,6,tzinfo=dt.timezone.utc); b+=dt.timedelta(days=(6-b.weekday())%7)
        off[(t>=a.timestamp())&(t<b.timestamp())]=-14400
    return off
def lon_off(t):
    ys=range(int(np.datetime64(int(t[0]),'s').astype('datetime64[Y]').astype(int))+1970,int(np.datetime64(int(t[-1]),'s').astype('datetime64[Y]').astype(int))+1971)
    off=np.zeros(len(t),'int64')
    for y in ys:
        a=dt.datetime(y,3,25,1,tzinfo=dt.timezone.utc); a+=dt.timedelta(days=(6-a.weekday())%7)
        b=dt.datetime(y,10,25,1,tzinfo=dt.timezone.utc); b+=dt.timedelta(days=(6-b.weekday())%7)
        off[(t>=a.timestamp())&(t<b.timestamp())]=3600
    return off

# 15m candles 2004-06 .. 2025-09 (BaseMax/XAUUSD-LSTM on GitHub): 'XK:from:to' (months 'YYYY-MM' or years). clock before May 2011 = UTC+1 with European summer time, later UTC+2 with it (weeks checked in xkclock2.py). cost = 0.012% of the price
# everything before May 2011 = second hidden exam: closed unless EXAM2=1
def _xk(name):
    _,a,b=name.split(':');z=np.load(f'{S}/ej/XK.npz');u=z['t'];m=u.astype('datetime64[s]').astype('datetime64[M]');cut=np.datetime64('2011-05')
    f=lambda x:np.datetime64(x if '-' in x else x+'-01');e=np.datetime64(b) if '-' in b else np.datetime64(b+'-12')
    q=(m>=f(a))&(m<=e);t=u-np.where(m<cut,3600,7200);t=t-lon_off(t)
    if os.environ.get('EXAM2')!='1': assert not ((m<cut)&q).any(),'second exam years'
    r={x:z[x][q] for x in 'ohlc'};r['t']=t[q];r['v']=z['v'][q];r['sp']=r['o']*.00012-.07;return r
@functools.lru_cache(None)
def data(name):
    r=_xk(name) if name[:3]=='XK:' else _old() if name=='OLD' else _new() if name=='NEW' else _oanda() if name=='OANDA' else _ej(name) if name[:3]=='EJ_' else _mk(name)
    r['ny']=r['t']+ny_off(r['t']); r['ld']=r['t']+lon_off(r['t'])
    r['day']=(r['ny']-61200)//86400      # trading day: starts 17:00 New York
    return r

@functools.lru_cache(None)
def tf(name,sec):
    """bars of a timeframe: t open time, o h l c v sp, i0 first minute, i1 one past the last minute"""
    d=data(name)
    if sec<=3600: k=d['t']//sec
    else: k=(d['ny']-61200)//sec          # 4h / 1D from 17:00 New York
    s=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]); e=np.r_[s[1:],len(k)]
    return dict(t=d['t'][s],o=d['o'][s],h=np.maximum.reduceat(d['h'],s),l=np.minimum.reduceat(d['l'],s),c=d['c'][e-1],v=np.add.reduceat(d['v'],s),sp=np.add.reduceat(d['sp'],s)/(e-s),i0=s,i1=e,ny=d['ny'][s],day=d['day'][s],sec=sec,name=name)

def wma(x,n):
    w=np.arange(1,n+1.);w/=w.sum();r=np.full(len(x),np.nan);r[n-1:]=np.convolve(x,w[::-1],'valid');return r
def sma(x,n):
    r=np.full(len(x),np.nan);c=np.cumsum(np.r_[0.,x]);r[n-1:]=(c[n:]-c[:-n])/n;return r
@njit(cache=True)
def ema(x,n):
    a=2./(n+1);r=np.empty(len(x));e=x[0]
    for i in range(len(x)): e=e+a*(x[i]-e);r[i]=e
    return r
@njit(cache=True)
def rma(x,n):
    r=np.full(len(x),np.nan);s=0.
    for i in range(len(x)):
        if i<n: s+=x[i]; 
        if i==n-1: r[i]=s/n
        elif i>=n: r[i]=(r[i-1]*(n-1)+x[i])/n
    return r
@njit(cache=True)
def rmax(x,n):
    m=len(x);r=np.empty(m);q=np.empty(m,np.int64);a=0;b=0
    for i in range(m):
        while b>a and x[q[b-1]]<=x[i]: b-=1
        q[b]=i;b+=1
        if q[a]<=i-n: a+=1
        r[i]=x[q[a]]
    return r
def rmin(x,n): return -rmax(-x,n)
def trange(h,l,c):
    p=np.r_[np.nan,c[:-1]];r=np.maximum(h,np.nan_to_num(p,nan=-1e18))-np.minimum(l,np.nan_to_num(p,nan=1e18));r[0]=h[0]-l[0];return r

@njit(cache=True)
def zig(h,l,c,hiN,loN,av,at,bo,start,tol):
    """the indicator's rule. returns events: dir, signal bar, swing bar, swing price, BO price, bar where it was deleted (-1 = stays), number of deleted arrows of this leg before it, previous swing bar, previous swing price"""
    n=len(c);out=np.empty((n,9));k=0;d=0;e=-1;p=0.;b=np.nan;ok=False;cnt=0;pb=-1;pp=np.nan
    for i in range(start,n):
        hi=h[i]>=hiN[i];lo=l[i]<=loN[i]
        nd=1 if hi and not lo else (-1 if lo and not hi else d)
        ev=0
        if nd!=d:
            ev=1;pb=e;pp=p if e>=0 else np.nan;cnt=0
        elif (d==1 and h[i]>p) or (d==-1 and l[i]<p):
            ev=3 if ok else 2
        if ev==3: out[k-1,5]=i;cnt+=1
        if ev>0:
            d=nd;e=i;p=h[i] if nd==1 else l[i];b=p-nd*bo*(at[i-1] if i>0 else np.nan);ok=False
        elif d!=0 and not ok and i>0:
            s=av[i]-av[i-1]
            if (d==-1 and s>tol and c[i]>b) or (d==1 and s<-tol and c[i]<b):
                ok=True;out[k,0]=-d;out[k,1]=i;out[k,2]=e;out[k,3]=p;out[k,4]=b;out[k,5]=-1;out[k,6]=cnt;out[k,7]=pb;out[k,8]=pp;k+=1
    return out[:k]

def arrows(B,N=100,bo=1.0,na=14,nt=14):
    at=wma(trange(B['h'],B['l'],B['c']),nt);av=wma(B['c'],na)
    return zig(B['h'],B['l'],B['c'],rmax(B['h'],N),rmin(B['l'],N),av,at,bo,N-1,1e-7)

@njit(cache=True)
def walk(H,L,O,C,k0,d,stop,maxR,maxbars,lv):
    """minute path of every trade: entry at the open of minute k0; returns minute index of the stop and of every target level lv (in R), -1 = not reached, plus the best R before the stop"""
    n=len(k0);m=len(H);r=np.full((n,2+len(lv)),-1.)
    for j in range(n):
        k=k0[j]
        if k>=m or k<0: r[j,1]=np.nan;continue
        x=O[k];rk=(x-stop[j])*d[j]
        if not rk>0: r[j,1]=np.nan;continue
        best=0.;q=0;s=d[j];e=min(m,k+maxbars)
        for i in range(k,e):
            if (L[i]<=stop[j]) if s==1 else (H[i]>=stop[j]): r[j,0]=i;break
            g=(H[i]-x) if s==1 else (x-L[i])
            if g>best:
                best=g
                while q<len(lv) and best>=lv[q]*rk: r[j,2+q]=i;q+=1
                if q==len(lv): break
        r[j,1]=best/rk
    return r
LV=np.array([0.25,0.5,0.75,1.,1.25,1.5,2.,2.5,3.,4.,5.,6.,8.,10.])

def trades(name,B,A,buf=0.0,lv=LV,maxbars=1440*60,stop=None):
    """outcome of every arrow: entry next minute's open, stop = swing -/+ buf"""
    M=data(name);d=A[:,0].astype(np.int64);k0=B['i1'][A[:,1].astype(int)]
    st=A[:,3]-d*buf if stop is None else stop
    ok=k0<len(M['t']);kk=np.where(ok,k0,0)
    R=walk(M['h'],M['l'],M['o'],M['c'],np.where(ok,k0,-1),d,st,0.,maxbars,lv)
    x=M['o'][kk];risk=(x-st)*d;cost=(M['sp'][kk]+0.07)/np.where(risk>0,risk,np.nan)
    return dict(k0=k0,x=x,risk=risk,cost=cost,stopi=R[:,0],mfe=R[:,1],hit=R[:,2:],d=d,t=M['t'][kk],valid=ok&(risk>0))
def rr(T,target,net=True):
    """R of every trade with a fixed target (in R); nan = not finished"""
    q=int(np.flatnonzero(np.isclose(LV,target))[0]);w=T['hit'][:,q]>=0;s=T['stopi']>=0
    r=np.where(w,target,np.where(s,-1.,np.nan));r=np.where(T['valid'],r,np.nan)
    return r-(T['cost'] if net else 0)
