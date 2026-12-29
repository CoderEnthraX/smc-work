# separate rules of v1.7 (switches D30 / AGE / RX2 / OPP / FO = older rules, defaults = v1.7) (written from the rule text, not from the Pine file): arrows, range, armed setup, waiting order, trade - state after every closed candle
import math,numpy as np,pandas as pd,sys
sys.path.insert(0,'../fit')
from day90 import w90
MIN={'1m':1,'3m':3,'5m':5,'15m':15,'30m':30,'1h':60,'2h':120,'3h':180,'4h':240}
D30=1;AGE='swing';RX2=2;OPP=1;FO=1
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
        w=n-(pd.Timedelta(days=30) if D30 else pd.DateOffset(months=1));m=w.normalize();g=pd.Timedelta(minutes=MIN[k]);w=m+((w-m)//g)*g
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
def states(r,k,tick=.001,pip=1,A=120,N=360,tz='America/New_York',M=62.5,stop=3,cancel=1,expiry=50,RG=None,step=0,cont=None,J0=None):
    """cont = None or (age, distance in ATR, target pips)"""
    n=len(r.c);H,L=RG if RG is not None else ranges(r,k,tz);rnd=lambda x:math.floor(x/tick+.5)*tick
    w=np.arange(1,15)/105.;wt=lambda j:(r.tr[j-13:j+1]*w).sum() if j>=13 else float('nan')
    mi=Zig(A,A-1);ma=Zig(N,N-1 if J0 is None else J0);out=[];xr=[];last=None
    setup=None              # of the newest Major swing: dict(num, bar, dead, used)
    slot=None               # the only trade: dict(kind W waiting / R running / C cont running, d, en, sl, tp, t, born, easy)
    todo=None               # CONT for the next open
    for i in range(n):
        was=(ma.d,ma.e,ma.arrow);mi.step(r,i);new=ma.step(r,i);c=r.c[i];ar=0;aj=0;hi,lo=r.h[i],r.l[i]
        if new and was[2] and ma.d==was[0] and xr and xr[-1][1]==was[1]:xr=xr[:-1]
        for z in(mi,ma):
            if z.d and not z.arrow and i>=14 and z.e>13:
                s=-z.d;bo=(r.h if z.d==1 else r.l)[z.e]+s*wt(z.e-1);sl=c-r.c[i-14:i].mean()
                if s*(c-bo)>0 and s*sl*14/105>tick*1e-4:
                    z.arrow=True
                    if z is mi:ar=s
                    else:aj=s
        if aj and not(ar and mi.e==ma.e):xr=(xr+[(i,ma.e,aj)])[-10:]
        side=-ma.d;plan=lambda s:rnd(L[i]+(H[i]-L[i])*M/100 if s==1 else H[i]-(H[i]-L[i])*M/100)
        if todo:slot=dict(kind='C',d=todo[0],en=r.o[i],sl=todo[1],tp=rnd(r.o[i]+todo[0]*cont[2]*pip*tick),t=i,born=i);todo=None
        if new or setup is None:setup=dict(num=None,bar=None,dead=False,used=False)
        swing=(r.l if side==1 else r.h)[ma.e] if side else None
        fresh=False
        if side and setup['num'] is None and i>ma.e and side*(c-(r.h if side==1 else r.l)[ma.e])>0:
            st=step or nice(2*r.tr[i-9:i+1].mean());q=round(swing/st,9);setup.update(num=(math.floor(q)+1 if side==1 else math.ceil(q)-1)*st,bar=i);fresh=True
        if OPP and setup['num'] is not None and ar==-side and ar:setup['dead']=True
        if OPP and slot and slot['kind']=='W' and ar==-slot['d']:slot=None
        if not FO and new and slot and slot['kind']=='W':slot=None
        idle=slot is None
        if slot:
            x=slot;d=x['d'];bad_,good=(lo,hi) if d==1 else(hi,lo)
            stopped=d*(bad_-x['sl'])<=1e-9;won=d*(good-x['tp'])>=-1e-9
            if x['kind']=='W':
                if d*(bad_-x['en'])<=1e-9 and d*(x['tp']-x['en'])>0:x['kind']='R';x['t']=i
                elif cancel and x['easy'] and won:slot=None
            if slot and x['kind']!='W':
                if stopped or won:last=dict(x,res=3 if stopped else 2);slot=None
                elif RX2 and x['kind']=='R' and fresh and d==side and (RX2==1 or side*(swing-x['sp'])<0):slot=None
            elif slot and (new or expiry and i-(x['born'] if AGE=='born' else x['sw'])>=expiry):slot=None
            elif slot:x['tp']=plan(d)
        if slot is None and side and setup['num'] is not None and not setup['dead'] and not setup['used'] and side*(c-setup['num'])>=-1e-9 and (AGE=='born' or not expiry or i-(ma.e if AGE=='swing' else setup['bar'])<expiry):
            setup['used']=True;slot=dict(kind='W',d=side,en=setup['num'],sl=rnd(swing-side*stop*pip*tick),tp=plan(side),t=i,born=i,sp=swing,sw=ma.e if AGE=='swing' else setup['bar'],easy=side*(plan(side)-c)>0)
        if cont and idle and slot is None and side and i-ma.e>=cont[0]:
            x=lo if side==1 else hi
            if side*(x-swing)<=cont[1]*wt(i)+tick*.001:todo=(side,rnd(x-side*stop*pip*tick))
        f=lambda x,s:(x['d'],x['en'],x['sl'],x['tp'],s,x['t'],x['kind']=='C')
        ready=setup['num'] is not None and not setup['dead']
        out.append(dict(z=f(slot,0 if slot['kind']=='W' else 1) if slot else None,last=f(last,last['res']) if last else None,arm=(side,setup['num'],setup['bar']) if ready and not setup['used'] and not slot and (AGE=='born' or not expiry or i+1-ma.e<expiry) else None,
            watch=side if ready else 0,hh=H[i],ll=L[i],maj=(ma.d,ma.e,ma.arrow),mi=(mi.d,mi.e,mi.arrow),ar=ar,aj=aj,xr=xr,todo=todo))
    return out
