# separate rules of v1.3 (from fit/trade4.py), state after every candle
import math,numpy as np,pandas as pd,sys
sys.path.insert(0,'../fit')
from trade2 import nice,wstart
from day90 import w90
def states(r,k,TICK,A=120,N=360,V=0,log=None):
    n=len(r.c);out=[None]*n;d=0;e=0;done=False;p=t=last=None;R=lambda x:math.floor(x/TICK+.5)*TICK
    s10=np.convolve(r.tr,np.ones(10)/10)[:n]
    for i in range(A,n):
        a=max(0,i-N+1);u=r.h[i]>=r.h[a:i+1].max();w=r.l[i]<=r.l[a:i+1].min();nd=1 if u and not w else -1 if w and not u else d
        if nd!=d or (d==1 and r.h[i]>r.h[e]) or (d==-1 and r.l[i]<r.l[e]): 
                p=None;flip=nd!=d;d=nd;e=i;done=False
                if flip and t and t['d']==d and V==1:
                    t['st']=9;last=t;t=None;log is not None and log.append((i,'end'))
        q=t or p
        if q:
            g=q['d'];lo,hi=(r.l[i],r.h[i]) if g==1 else (-r.h[i],-r.l[i]);en,sl,tp=(g*q[z] for z in('en','sl','tp'));eps=1e-9
            if t or (lo<=en+eps and tp>en):
                if not t:q['t']=i;q['st']=1
                res=3 if lo<=sl+eps else 2 if hi>=tp-eps else 0;t=q;p=None
                if res:q['st']=res;last=q;t=None
            elif q['ck'] and hi>=tp-eps:p=None
        if k in('1D','1W','1M','3M'):hh,ll=w90(r.t[i],k)
        else:b=np.searchsorted(r.t,wstart(r.t[i],k),'left');hh=r.h[b:i+1].max();ll=r.l[b:i+1].min()
        T=lambda g:R(ll+.625*(hh-ll) if g==1 else hh-.625*(hh-ll))
        if p:p['tp']=T(p['d'])
        if d and not p and (not t or V in(2,3) and t['d']==d) and not done and i>e:
            g=-d;st=nice(2*s10[i]);x=r.c[i]/st;lv=(math.floor(x+1e-9) if g==1 else math.ceil(x-1e-9))*st;sw=r.h[e] if d==1 else r.l[e]
            if g*(lv-r.c[i-1])>1e-9 and g*(lv-sw)>1e-9:
                p=dict(d=g,en=lv,sl=R(sw-3*g*TICK),tp=T(g),st=0,t=i,ck=g*(T(g)-r.c[i])>0);done=True
                if t:
                    log is not None and log.append((i,'end'))
                    if V==2:
                        t['st']=9;last=t;t=None
        z=t or p;f=lambda z:z and (z['d'],z['en'],z['sl'],z['tp'],z['st'],int(r.t[z['t']].value//10**6))
        out[i]=(f(z),f(last),hh,ll,s10[i],d,e)
    return out
