import math,numpy as np,pandas as pd
from trade2 import nice,wstart
from day90 import w90
def run(r,k,N=360,BO=0,ONE=1,CAN=1,SWC=0,K=2.0,TICK=.001,start=60):
    n=len(r.c);H=pd.Series(r.h).rolling(N,min_periods=1).max().values;L=pd.Series(r.l).rolling(N,min_periods=1).min().values
    s10=pd.Series(r.tr).rolling(10).mean().values;d=0;e=0;done=False;plan=tr=last=None;log=[]
    for i in range(1,n):
        u=r.h[i]>=H[i];w=r.l[i]<=L[i];nd=1 if u and not w else -1 if w and not u else d
        if nd!=d or (d==1 and r.h[i]>r.h[e]) or (d==-1 and r.l[i]<r.l[e]):
            if plan: log.append(dict(plan,gone=r.t[i]))
            plan=None;d=nd;e=i;done=False
        if i<start: continue
        if tr:
            q=tr;g=q['d']
            if g*(q['sl']-(r.l[i] if g==1 else r.h[i]))>=0:q['end']=('SL',r.t[i]);tr=None
            elif g*((r.h[i] if g==1 else r.l[i])-q['tp'])>=0:q['end']=('TP',r.t[i]);tr=None
        elif plan:
            q=plan;g=q['d'];f=g*(q['tp']-(r.h[i] if g==1 else r.l[i]))<=0
            if g*(q['en']-(r.l[i] if g==1 else r.h[i]))>=0 and g*(q['tp']-q['en'])>0:
                q['fill']=r.t[i];tr=last=q;plan=None;log.append(q)
                if g*(q['sl']-(r.l[i] if g==1 else r.h[i]))>=0:q['end']=('SL',r.t[i]);tr=None
                elif f:q['end']=('TP?',r.t[i]);tr=None
            elif CAN and q['chk'] and f:log.append(dict(q,cancel=r.t[i]));plan=None
        g=-d
        if k in('1D','1W','1M','3M'):hh,ll=w90(r.t[i],k)
        else:a=np.searchsorted(r.t,wstart(r.t[i],k),'left');hh=r.h[a:i+1].max();ll=r.l[a:i+1].min()
        tp=lambda g:round(ll+.625*(hh-ll) if g==1 else hh-.625*(hh-ll),3)
        if plan:
            plan['tp']=tp(plan['d'])
        if d and not plan and not tr and not(ONE and done) and (i>e or SWC) and not np.isnan(s10[i]):
            sw=r.h[e] if d==1 else r.l[e];B=sw+g*r.atr[e-1]
            st=nice(K*s10[i]);lv=math.floor(r.c[i]/st+1e-9)*st if g==1 else math.ceil(r.c[i]/st-1e-9)*st
            if g*(lv-r.c[i-1])>0 and g*(lv-sw)>0 and (not BO or g*(r.c[i]-B)>0):
                T=tp(g);plan=dict(d=g,en=lv,sl=round(sw-g*3*TICK,3),tp=T,swing=r.t[e],bo=r.t[i],st=st,chk=g*(T-r.c[i])>0);done=True
    return log,plan,tr,last
