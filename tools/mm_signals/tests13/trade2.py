import pandas as pd,numpy as np,math
from fiteng import *
def nice(x):
    p=10.0**math.floor(math.log10(x)+1e-12);m=x/p
    return p*(1 if m<=1+1e-9 else 2 if m<=2+1e-9 else 5 if m<=5+1e-9 else 10)
def wstart(t,k):
    n=t.tz_convert('America/New_York')
    if k in('1m','3m','5m'):return t-pd.Timedelta(days=1)
    if k in('15m','30m'):return t-pd.Timedelta(days=7)
    if k=='1h':return n.normalize()-pd.DateOffset(days=14)
    if k in('4h','3h','2h'):return n.normalize()-pd.DateOffset(months=1)
    return t-pd.Timedelta(days={'1D':90,'1W':655,'1M':620}[k])
def sigs(r,N=360):
    # Major swings and signals with the time they are known / removed: event list per bar
    P,kill=zz(r,N);ev={}
    # signal events: from a causal run
    return P,kill
STATE=[];TICK=.001;BLOCK='none';TPOK=0;DAY=None
from day90 import w90
def run(r,k,N=360,K=2.0):
    STATE.clear();wst=lambda t:wstart(t,k)
    n=len(r.c);H=pd.Series(r.h).rolling(N,min_periods=1).max().values;L=pd.Series(r.l).rolling(N,min_periods=1).min().values
    s10=pd.Series(r.tr).rolling(10).mean().values
    d=0;e=0;ok=False;S=None;plan=None;tr=None;last=None;log=[];opp=False
    for i in range(120,n):
        u=r.h[i]>=H[i];w=r.l[i]<=L[i];nd=1 if u and not w else -1 if w and not u else d
        if nd!=d or (d==1 and r.h[i]>r.h[e]) or (d==-1 and r.l[i]<r.l[e]):
            if ok and nd==d: S=None;plan=None
            d=nd;e=i;ok=False
        new=False
        # open trade / waiting order (known before this candle)
        if tr:
            q=tr
            if (q['d']==1 and r.l[i]<=q['sl']) or (q['d']==-1 and r.h[i]>=q['sl']):q['end']=('SL',r.t[i]);tr=None
            elif (q['d']==1 and r.h[i]>=q['tp']) or (q['d']==-1 and r.l[i]<=q['tp']):q['end']=('TP',r.t[i]);tr=None
        elif plan and i>plan['i']:
            q=plan
            if (q['d']==1 and r.l[i]<=q['en'] and r.h[i]<q['tp']) or (q['d']==-1 and r.h[i]>=q['en'] and r.l[i]>q['tp']):
                q['fill']=r.t[i];tr=last=q;opp=False;plan=None;log.append(q)
                if (q['d']==1 and r.l[i]<=q['sl']) or (q['d']==-1 and r.h[i]>=q['sl']):q['end']=('SL',r.t[i]);tr=None
        if not ok and d and -d*r.s[i]>1e-7:
            B=r.h[e]-r.atr[e-1] if d==1 else r.l[e]+r.atr[e-1]
            if -d*(r.c[i]-B)>0: ok=True;new=True;opp=(last is not None and d==last['d']) or opp;S=dict(d=-d,c=r.c[i],e=e,sw=r.h[e] if d==1 else r.l[e],i=i);plan=None
        if k in('1D','1W','1M','3M'):hh,ll=w90(r.t[i],k)
        else:a=np.searchsorted(r.t,wstart(r.t[i],k),'left');hh=r.h[a:i+1].max();ll=r.l[a:i+1].min()
        pos=(r.c[i]-ll)/(hh-ll)
        if plan: plan['tp']=round(ll+.625*(hh-ll) if plan['d']==1 else hh-.625*(hh-ll),3)
        if S and not plan and not tr and not S.get('done'):
            g=S['d'];st=nice(K*s10[i])
            fl=lambda x:math.floor(x/st+1e-9)*st if g==1 else math.ceil(x/st-1e-9)*st
            if new and g*(fl(r.c[i])-(r.l[i] if g==1 else r.h[i]))>0: lv=fl(r.c[i]);go=True
            else:
                lv=fl(S['c'])+g*st;go=not new and g*(r.c[i]-lv)>0 and g*(r.c[i-1]-lv)<=0
            if go:
                sl=S['sw']-g*3*TICK;tp=ll+.625*(hh-ll) if g==1 else hh-.625*(hh-ll)
                S['done']=1
                if last and BLOCK=='level' and last['d']==g and abs(last['en']-lv)<1e-6:log.append(dict(d=g,en=lv,tp=round(tp,3),sig=r.t[S['i']],bo=r.t[i],same=1))
                elif last and BLOCK=='side' and last['d']==g and not opp:log.append(dict(d=g,en=lv,tp=round(tp,3),sig=r.t[S['i']],bo=r.t[i],same=1))
                elif TPOK or g*(tp-lv)>0: plan=dict(d=g,en=lv,sl=round(sl,3),tp=round(tp,3),sig=r.t[S['i']],bo=r.t[i],i=i,st=st)
                else: log.append(dict(d=g,en=lv,tp=round(tp,3),sig=r.t[S['i']],bo=r.t[i],bad=1))
        z=tr or plan;STATE.append((i,None if z is None else (z['d'],round(z['en'],3),z['sl'],z['tp'],1 if tr else 0,(z['fill'] if tr else z['bo']).value),None if S is None or S.get('done') else (S['d'],S['i']),ok and S and (S['d'],S['i'],S['e']),round(hh,3),round(ll,3)))
    return log,plan,tr,last,(pos,st,lv if S else None)
