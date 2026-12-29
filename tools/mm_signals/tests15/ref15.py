# separate rules of v1.5 (written from the rule text, not from the Pine file): arrows, range, armed setup, waiting order, trade - state after every closed candle
import math,numpy as np,pandas as pd,sys
sys.path.insert(0,'../fit')
from day90 import w90
MIN={'1m':1,'3m':3,'5m':5,'15m':15,'30m':30,'1h':60,'2h':120,'3h':180,'4h':240}
def nice(x):
    for e in range(-9,12):
        for m in(1,2,5):
            v=m*10.0**e
            if x<=v*(1+1e-9):return v
def start(t,k,tz):                      # where the range starts, seen from the close of the candle
    c=t+pd.Timedelta(minutes=MIN[k])
    if MIN[k]<=5:return c-pd.Timedelta(hours=24)
    if MIN[k]<=30:return c-pd.Timedelta(hours=168)
    n=c.tz_convert(tz).tz_localize(None)
    if k=='1h':w=n.normalize()-pd.Timedelta(days=14)
    else:
        w=n-pd.DateOffset(months=1);m=w.normalize();g=pd.Timedelta(minutes=MIN[k]);w=m+((w-m)//g)*g
    return w.tz_localize(tz,ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
def ranges(r,k,tz):
    n=len(r.c);H=np.zeros(n);L=np.zeros(n)
    if k in('1D','1W','1M','3M'):
        for i in range(n):H[i],L[i]=w90(r.t[i],k)
        return H,L
    T=r.t.as_unit('ns').asi8;b=np.searchsorted(T,np.maximum.accumulate(np.array([start(t,k,tz).value for t in r.t])),'left')   # the start never goes back (29th - 31st of a month after a shorter one)
    for i in range(n):H[i]=r.h[b[i]:i+1].max();L[i]=r.l[b[i]:i+1].min()
    return H,L
class Zig:                              # swing high = highest of the last N candles, swing low = lowest; goes on while price makes new extremes
    def __init__(z,N,first):z.N=N;z.first=first;z.d=0;z.e=0;z.arrow=False
    def step(z,r,i):
        if i<z.first:return False
        a=max(0,i-z.N+1);up=r.h[i]>=r.h[a:i+1].max();dn=r.l[i]<=r.l[a:i+1].min();nd=z.d
        if up and not dn:nd=1
        if dn and not up:nd=-1
        if nd==z.d and not(z.d==1 and r.h[i]>r.h[z.e]) and not(z.d==-1 and r.l[i]<r.l[z.e]):return False
        z.d=nd;z.e=i;z.arrow=False;return True
def states(r,k,tick=.001,pip=1,A=120,N=360,tz='America/New_York',M=62.5,stop=3,cancel=0,RG=None,step=0):
    n=len(r.c);H,L=RG if RG is not None else ranges(r,k,tz);rnd=lambda x:math.floor(x/tick+.5)*tick
    w=np.arange(1,15)/105.;wt=lambda j:(r.tr[j-13:j+1]*w).sum() if j>=13 else float('nan')
    mi=Zig(A,A-1);ma=Zig(N,A);out=[];arm=None;ended=used=False;order=trade=last=None;xr=[]
    for i in range(n):
        was=(ma.d,ma.e,ma.arrow);mi.step(r,i);new=ma.step(r,i);c=r.c[i];ar=0;aj=0
        if new and was[2] and ma.d==was[0] and xr and xr[-1][1]==was[1]:xr=xr[:-1]      # the Major swing moved on: its own arrow goes
        for z in(mi,ma):
            if z.d and not z.arrow and i>=14 and z.e>13:
                s=-z.d;bo=(r.h if z.d==1 else r.l)[z.e]+s*wt(z.e-1);sl=c-r.c[i-14:i].mean()
                if s*(c-bo)>0 and s*sl*14/105>tick*1e-4:
                    z.arrow=True
                    if z is mi:ar=s
                    else:aj=s
        if aj and not(ar and mi.e==ma.e):xr=(xr+[(i,ma.e,aj)])[-10:]                     # Major signal without a Minor arrow of the same swing
        s=-ma.d;hh,ll=H[i],L[i];tp=lambda s:rnd(ll+(hh-ll)*M/100 if s==1 else hh-(hh-ll)*M/100)
        if new:arm=None;ended=used=False;order=None
        if s and arm is None and i>ma.e and s*(c-(r.h if s==1 else r.l)[ma.e])>0:   # beyond the whole swing candle
            st=step or nice(2*r.tr[i-9:i+1].mean());p=(r.l if s==1 else r.h)[ma.e];q=round(p/st,9)
            arm=((math.floor(q)+1 if s==1 else math.ceil(q)-1)*st,i)
        if arm and ar==-s:ended=True;order=None
        z=trade or order
        if z:
            g=z['d'];worst,best=(r.l[i],r.h[i]) if g==1 else(r.h[i],r.l[i]);started=trade is not None
            if not started and g*(worst-z['en'])<=1e-9 and g*(z['tp']-z['en'])>0:trade=z;order=None;z['t']=i;started=True
            if started:
                if g*(worst-z['sl'])<=1e-9:z['st']=3
                elif g*(best-z['tp'])>=-1e-9:z['st']=2
                else:z['st']=1
                if z['st']>1:last=z;trade=None
            elif cancel and z['ck'] and g*(best-z['tp'])>=-1e-9:order=None
        if order:order['tp']=tp(order['d'])
        if arm and not ended and not used and not trade and s*(c-arm[0])>=-1e-9:
            used=True;p=(r.l if s==1 else r.h)[ma.e];order=dict(d=s,en=arm[0],sl=rnd(p-s*stop*pip*tick),tp=tp(s),st=0,t=i,o=i,ck=s*(tp(s)-c)>0)
        ready=arm is not None and not ended
        z=trade or order;f=lambda z:z and (z['d'],z['en'],z['sl'],z['tp'],z['st'],z['t'])
        out.append(dict(z=f(z),last=f(last),arm=(s,arm[0],arm[1]) if ready and not used and not z else None,watch=s if ready else 0,hh=hh,ll=ll,maj=(ma.d,ma.e,ma.arrow),mi=(mi.d,mi.e,mi.arrow),ar=ar,aj=aj,xr=xr))
    return out
