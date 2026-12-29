# separate rules of v1.3 (from fit/trade4.py), state after every candle
import math,numpy as np,pandas as pd,sys
sys.path.insert(0,'../fit')
from trade2 import nice,wstart
from day90 import w90
CSM={'1m':1,'3m':3,'5m':5,'15m':15,'30m':30,'1h':60,'2h':120,'3h':180,'4h':240}
def wroll(t,k,tz='America/New_York'):  # 2h - 4h: one month before the CLOSE of the candle, down to the chart timeframe's grid from midnight (exchange time)
    if k not in('2h','3h','4h'):return wstart(t,k)
    c=(t+pd.Timedelta(minutes=CSM[k])).tz_convert(tz).tz_localize(None)-pd.DateOffset(months=1);m=c.normalize()
    return (m+(c-m)//pd.Timedelta(minutes=CSM[k])*pd.Timedelta(minutes=CSM[k])).tz_localize(tz,ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
def states(r,k,TICK,A=120,N=360,V=0,log=None,S=0,ev=None,X=0,EXP=0,WC=0,tz='America/New_York'):
    n=len(r.c);out=[None]*n;d=0;e=0;done=False;bo=None;D=0;E=0;sg=False;w14=np.full(n,np.nan);wc=w14.copy();W=np.arange(1,15)/105.
    for j in range(13,n):w14[j]=(r.tr[j-13:j+1]*W).sum();wc[j]=(r.c[j-13:j+1]*W).sum()
    p=t=last=None;R=lambda x:math.floor(x/TICK+.5)*TICK
    s10=np.convolve(r.tr,np.ones(10)/10)[:n]
    for i in range(A,n):
        a=max(0,i-N+1);u=r.h[i]>=r.h[a:i+1].max();w=r.l[i]<=r.l[a:i+1].min();nd=1 if u and not w else -1 if w and not u else d
        if nd!=d or (d==1 and r.h[i]>r.h[e]) or (d==-1 and r.l[i]<r.l[e]): 
                p=None;flip=nd!=d;d=nd;e=i;done=False
                if flip and t and t['d']==d and V==1:
                    t['st']=4;last=t;t=None;log is not None and log.append((i,'end'))
        # minor / any arrow: zigzag 120
        a=max(0,i-A+1);u=r.h[i]>=r.h[a:i+1].max();w=r.l[i]<=r.l[a:i+1].min();nd=1 if u and not w else -1 if w and not u else D
        if nd!=D or (D==1 and r.h[i]>r.h[E]) or (D==-1 and r.l[i]<r.l[E]):D=nd;E=i;sg=False
        arrow=0
        if D and not sg and E>0:
            g=-D;x=(r.h[E] if D==1 else r.l[E])+g*w14[E-1]
            if g*(r.c[i]-x)>0 and g*(wc[i]-wc[i-1])>0:sg=True;arrow=g
        if i==e:bo=None
        elif d and bo is None:
            g=-d;x=(r.h[e] if d==1 else r.l[e])+g*w14[e-1]
            if g*(r.c[i]-x)>0:bo=i
        q=t or p
        if q:
            g=q['d'];lo,hi=(r.l[i],r.h[i]) if g==1 else (-r.h[i],-r.l[i]);en,sl,tp=(g*q[z] for z in('en','sl','tp'));eps=1e-9
            if t or (lo<=en+eps and tp>en):
                if not t:q['t']=i;q['st']=1
                res=3 if lo<=sl+eps else 2 if hi>=tp-eps else 0;t=q;p=None
                if res:q['st']=res;last=q;t=None
            elif q['ck'] and hi>=tp-eps:p=None
        if k in('1D','1W','1M','3M'):hh,ll=w90(r.t[i],k)
        else:b=np.searchsorted(r.t,wstart(r.t[i],k) if not WC else wroll(r.t[i],k,tz),'left');hh=r.h[b:i+1].max();ll=r.l[b:i+1].min()
        T=lambda g:R(ll+.625*(hh-ll) if g==1 else hh-.625*(hh-ll))
        if p and (X and arrow==-p['d'] or EXP and i-p['o']>=EXP):p=None
        if p:p['tp']=T(p['d'])
        if d and not p and (not t or V in(2,3) and t['d']==d) and not done and i>e and (S!=4 or bo is not None):
            g=-d;st=nice(2*s10[i if S==0 else e if S==1 else (bo or i) if S==4 else e-1 if S==2 else i-1]);x=r.c[i]/st;lv=(math.floor(x+1e-9) if g==1 else math.ceil(x-1e-9))*st;sw=r.h[e] if d==1 else r.l[e]
            if g*(lv-r.c[i-1])>1e-9 and g*(lv-sw)>1e-9:
                p=dict(d=g,en=lv,sl=R(sw-3*g*TICK),tp=T(g),st=0,t=i,o=i,ck=g*(T(g)-r.c[i])>0);done=True
                if t:
                    log is not None and log.append((i,'end'))
                    if V==2:
                        t['st']=4;last=t;t=None
        ev is not None and t and t['t']==i and ev.append((i,t['o'],t['d'],t['en']));z=t or p;f=lambda z:z and (z['d'],z['en'],z['sl'],z['tp'],z['st'],int(r.t[z['t']].value//10**6))
        out[i]=(f(z),f(last),hh,ll,s10[i],d,e)
    return out
