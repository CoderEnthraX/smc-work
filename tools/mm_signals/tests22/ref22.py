# separate rules of v1.12, written from the rule text (not from the Pine file): arrows with their BO price, range, armed setup, waiting order, main trade, CONT trade - state after every closed candle
import math,numpy as np,pandas as pd,sys
from ref17 import ranges,start,nice,MIN
import ref17
ref17.D30=1
def nyminute(r,k):                       # New York minute of the day when each candle closes (= when the next one opens)
    c=(r.t+pd.Timedelta(minutes=MIN[k])).tz_convert('America/New_York');return np.asarray(c.hour*60+c.minute)
def inside(m,w):
    a,b=w
    if a==b:return True
    return a<=m<b if a<b else not b<=m<a
class Zig:                               # swing high = highest of the last N candles, swing low = lowest; goes on while price makes new extremes
    def __init__(z,N,first):z.N=N;z.first=first;z.d=0;z.e=0;z.arrow=False;z.bo=float('nan')
    def step(z,r,i,wt):
        if i<z.first:return 0
        a=max(0,i-z.N+1);up=r.h[i]>=r.h[a:i+1].max();dn=r.l[i]<=r.l[a:i+1].min();old=z.d;nd=old
        if up and not dn:nd=1
        if dn and not up:nd=-1
        if nd==old and not(old==1 and r.h[i]>r.h[z.e]) and not(old==-1 and r.l[i]<r.l[z.e]):return 0
        z.d=nd;z.e=i;z.arrow=False;x=(r.h[i]-wt(i-1)) if nd==1 else (r.l[i]+wt(i-1))
        if nd!=old or z.bo!=z.bo:z.bo=x          # a new swing: its own BO price
        elif nd==1:z.bo=x if x>z.bo else z.bo    # the same high goes further up: the BO price never goes down
        else:z.bo=x if x<z.bo else z.bo
        return 2 if nd!=old else 1
CONT=dict(gap=6,part=100.,target=50,near=2.5,most=25)
def states(r,k,tick=.001,pip=1,A=120,N=360,tz='America/New_York',M=62.5,stop=3,cancel=1,expiry=50,RG=None,step=0,cont=None,J0=None,keep=1,zone=1):
    n=len(r.c);H,L=RG if RG is not None else ranges(r,k,tz);rnd=lambda x:math.floor(x/tick+.5)*tick
    w=np.arange(1,15)/105.;wt=lambda j:(r.tr[j-13:j+1]*w).sum() if j>=13 else float('nan')
    small=Zig(A,A-1);big=Zig(N,N-1 if J0 is None else J0);out=[];own=[];last=None
    setup=None        # the setup that was armed last: d, num, bar (armed), star, sp (star price), used
    inside_zone=True  # the newest star lies in the outer eighth of the range (range of its own candle)
    armed=False       # the newest Major swing was armed
    slot=None         # the only order / trade: kind W waits / R main trade runs / C CONT runs
    nxt=None          # CONT for the next open: (side, stop)
    freed=-10**9      # first candle that may trigger the next CONT
    for i in range(n):
        before=(big.d,big.e,big.arrow);small.step(r,i,wt);new=big.step(r,i,wt);c=r.c[i];hi,lo=r.h[i],r.l[i];ar=aj=0
        if new==1 and before[2] and own and own[-1][1]==before[1]:own=own[:-1]
        for z in(small,big):
            if z.d and not z.arrow and i>=15:
                s=-z.d;run=lambda j:s*(r.c[j]-r.c[j-14:j].mean())*14/105>tick*1e-4      # the average runs the way of the arrow on candle j
                if s*(c-z.bo)>0 and run(i) and not run(i-1):
                    z.arrow=True
                    if z is small:ar=s
                    else:aj=s
        if aj and not(ar and small.e==big.e):own=(own+[(i,big.e,aj)])[-10:]
        side=-big.d;plan=lambda s:rnd(L[i]+(H[i]-L[i])*M/100 if s==1 else H[i]-(H[i]-L[i])*M/100)
        if nxt and cont['most'] and round(abs(r.o[i]-nxt[1])/(pip*tick),6)>cont['most'] and nxt[0]*(r.o[i]-nxt[1])>0:nxt=None      # real stop, from the open, too big: no trade
        if nxt:slot=dict(kind='C',d=nxt[0],en=r.o[i],sl=nxt[1],tp=rnd(r.o[i]+nxt[0]*cont['target']*pip*tick),t=i);nxt=None
        if new:
            armed=False;height=H[i]-L[i];depth=(r.h[i]-L[i])/height if big.d==1 and height else (H[i]-r.l[i])/height if height else 1
            inside_zone=not zone or depth>=.875-tick*.001/max(height,tick)
        # armed: first close beyond the whole star candle
        now=False
        if side and inside_zone and not armed and i>big.e and side*(c-(r.h if side==1 else r.l)[big.e])>0:
            star=(r.l if side==1 else r.h)[big.e];st=step or nice(2*r.tr[i-9:i+1].mean());q=round(star/st,9)
            setup=dict(d=side,num=(math.floor(q)+1 if side==1 else math.ceil(q)-1)*st,bar=i,star=big.e,sp=star,used=bool(cont and slot and slot['kind'] in 'RC'));armed=now=True     # with CONT: a setup armed while a trade runs is used up
        # the order / trade on this candle
        if slot and slot['kind']=='W' and expiry and i-slot['star']>expiry:slot=None      # too old, before anything else
        if slot:
            x=slot;d=x['d'];worst,best=(lo,hi) if d==1 else(hi,lo);stopped=d*(worst-x['sl'])<=1e-9;won=d*(best-x['tp'])>=-1e-9
            if x['kind']=='W' and d*(worst-x['en'])<=1e-9 and d*(x['tp']-x['en'])>0:x.update(kind='R',t=i)
            if x['kind'] in 'RC':
                if stopped or won:
                    last=dict(x,res=3 if stopped else 2);slot=None
                    if cont:freed=i+cont['gap']-1
                elif not keep and x['kind']=='R' and now and side==d and d*(big_price(r,big)-x['sp'])<0:slot=None      # a new setup of the same side with a star further out
            elif cancel and x['easy'] and won or now:slot=None
            else:x['tp']=plan(d)
        # a new order
        if slot is None and setup and not setup['used'] and setup['d']*(c-setup['num'])>=-1e-9 and not(expiry and i-setup['star']>expiry):
            s=setup['d'];setup['used']=True;slot=dict(kind='W',d=s,en=setup['num'],sl=rnd(setup['sp']-s*stop*pip*tick),tp=plan(s),t=i,star=setup['star'],sp=setup['sp'],easy=s*(plan(s)-c)>0)
        # CONT
        alive=setup is not None and not setup['used'] and not(expiry and i+1-setup['star']>expiry)
        if cont and slot is None and not alive and side and i>=freed:
            # retest of a round number: grid lines of the step; the last one the close is not past
            gap_=step or nice(2*r.tr[i-9:i+1].mean());wick=lo if side==1 else hi;m=round(c/gap_);grid=[(m+j)*gap_ for j in range(-2,3)]
            num=max(x for x in grid if x<=c+gap_*1e-6) if side==1 else min(x for x in grid if x>=c-gap_*1e-6);u=pip*tick
            tested=wick<=num+cont['near']*u+tick*.001 if side==1 else wick>=num-cont['near']*u-tick*.001
            held=r.c[i-1]>num+tick*.001 if side==1 else r.c[i-1]<num-tick*.001
            deep=(c-L[i]) if side==1 else (H[i]-c)
            if tested and held and deep<=(H[i]-L[i])*cont['part']/100+tick*.001:nxt=(side,rnd((lo if side==1 else hi)-side*stop*pip*tick))
        f=lambda x,s:(x['d'],x['en'],x['sl'],x['tp'],s,x['t'],x['kind']=='C')
        out.append(dict(z=f(slot,0 if slot['kind']=='W' else 1) if slot else None,last=f(last,last['res']) if last else None,easy=slot.get('easy') if slot else None,star=slot.get('star') if slot else None,
            arm=(setup['d'],setup['num'],setup['bar'],setup['star'],setup['sp']) if alive and slot is None else None,setup=(setup['d'],setup['num'],setup['bar'],setup['star'],setup['sp'],setup['used']) if setup else None,armed=armed,
            hh=H[i],ll=L[i],maj=(big.d,big.e,big.arrow,big.bo),mi=(small.d,small.e,small.arrow,small.bo),ar=ar,aj=aj,xr=own,todo=nxt))
    return out
def tradeday(r):                          # the New York trading day of every candle (a new one starts at 17:00)
    x=r.t.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7);return np.asarray(x.normalize())
def big_price(r,z):return (r.h if z.d==1 else r.l)[z.e]
