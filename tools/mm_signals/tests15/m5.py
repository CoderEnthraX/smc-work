# main trade engine of the original, all candidate rules as options; state after every candle + list of trades
import math,numpy as np,pandas as pd,sys
sys.path.insert(0,'../fit')
from trade2 import nice,wstart
from day90 import w90
from refv import wroll
def prep(r,k,tz='America/New_York',A=120,N=360):
    n=len(r.c);W=np.arange(1,15)/105.;w14=np.full(n,np.nan);avg=np.full(n,np.nan)
    for j in range(13,n):w14[j]=(r.tr[j-13:j+1]*W).sum()
    for j in range(14,n):avg[j]=r.c[j-14:j].mean()
    s10=np.convolve(r.tr,np.ones(10)/10)[:n];H=np.zeros(n);L=np.zeros(n)
    for i in range(n):
        if k in('1D','1W','1M','3M'):H[i],L[i]=w90(r.t[i],k)
        else:
            b=np.searchsorted(r.t,wroll(r.t[i],k,tz),'left');H[i]=r.h[b:i+1].max();L[i]=r.l[b:i+1].min()
    # zigzags
    def zz(N):
        d=0;e=0;D=np.zeros(n,int);E=np.zeros(n,int);X=np.zeros(n,bool)
        for i in range(n):
            if i>=min(A,n//5):
                a=max(0,i-N+1);u=r.h[i]>=r.h[a:i+1].max();w=r.l[i]<=r.l[a:i+1].min();nd=1 if u and not w else -1 if w and not u else d
                if nd!=d or (d==1 and r.h[i]>r.h[e]) or (d==-1 and r.l[i]<r.l[e]):d=nd;e=i;X[i]=True
            D[i]=d;E[i]=e
        return D,E,X
    def arr(D,E,X):
        z=np.zeros(n,int);sg=False
        for i in range(max(16,min(A,n//5)),n):
            if X[i]:sg=False
            e=E[i];d=D[i]
            if d and not sg and e>14:
                g=-d;x=(r.h[e] if d==1 else r.l[e])+g*w14[e-1]
                if g*(r.c[i]-x)>0 and g*(r.c[i]-avg[i])>0:sg=True;z[i]=g
        return z
    MA=zz(N);MI=zz(A);return dict(w14=w14,avg=avg,s10=s10,H=H,L=L,MA=MA,MI=MI,aJ=arr(*MA),aN=arr(*MI))
def run(r,k,q,TICK=.001,T='T3',ST='trig',LV='swing',WS='state',B=1,TF=0,EXP=0,ARMB=0,PIP=1,F=2.,BLK=1,LAST=0,A=120,VT=1,BC=0,DD=0,AO=0):
    """T trigger T1 / T1i (swing candle too) / T2 arrow / T3 far end of the swing candle / T0 none;  ST step candle trig / swing / prev / cross
    LV level: swing = first number beyond the swing, cross = number crossed close to close;  WS wait: state = close beyond the number, cross = previous close not beyond
    B opposite arrow drops a waiting order (ARMB: an armed one too), TF target first drops (2 = also when it was beyond at the start), EXP time limit, BLK a running trade blocks the next order"""
    n=len(r.c);R=lambda x:math.floor(x/TICK+.5)*TICK;s10=q['s10'];D,E,X=q['MA'];p=t=last=None;out=[None]*n;tr=[];trig=None;lev=None;done=False
    for i in range(max(16,min(A,n//5)),n):
        d=D[i];e=E[i]
        if X[i]:p=None;trig=None;lev=None;done=False
        if e<15:d=0
        g=-d;ar=q['aN'][i] or q['aJ'][i]
        if d and trig is None:
            far=r.l[e] if d==1 else r.h[e];sw=r.h[e] if d==1 else r.l[e];bo=sw+g*q['w14'][e-1]
            ok=dict(T0=i>e,T1=i>e and g*(r.c[i]-bo)>0,T1i=g*(r.c[i]-bo)>0,T2=g*(r.c[i]-bo)>0 and g*(r.c[i]-q['avg'][i])>0,T3=i>e and g*(r.c[i]-far)>0,T6=i>e and g*(r.c[i]-(r.l[i-1] if d==1 else r.h[i-1]))>0,T7=i>e and g*(r.c[i]-bo)>0 and g*(r.c[i]-r.o[i])>0,T8=i>e and g*(r.c[i]-bo)>0 and g*(r.c[i]-r.c[i-1])>0,T3b=i>e and g*(r.c[i]-far)>0 and g*(r.c[i]-bo)>0)[T]
            if ok:
                trig=i;st=nice(F*s10[{'trig':i,'swing':e,'prev':e-1,'cross':i}[ST]])
                if LV=='swing':x=sw/st;lev=(math.floor(x+1e-9)+1 if g==1 else math.ceil(x-1e-9)-1)*st
        if AO and p and B and ar==-p['d']:p=None
        z=t or p
        if z:
            zg=z['d'];lo,hi=(r.l[i],r.h[i]) if zg==1 else (-r.h[i],-r.l[i]);en,sl,tp=(zg*z[a] for a in('en','sl','tp'));eps=1e-9
            if t or (lo<=en+eps and (tp>en or not VT)):
                if not t:z['t']=i;z['st']=1
                res=3 if lo<=sl+eps else 2 if hi>=tp-eps else 0;t=z;p=None
                if res:z['st']=res;z['x']=i;last=z;tr.append(z);t=None
            elif TF and (z['ck'] or TF==2) and hi>=tp-eps:p=None
        hh,ll=q['H'][i],q['L'][i];TPf=lambda g:R(ll+.625*(hh-ll) if g==1 else hh-.625*(hh-ll))
        if p and (B and ar==-p['d'] or EXP and i-p['o']>=EXP):p=None
        if ARMB and trig is not None and not done and ar==-g:done=True
        if BC and trig is not None and i>trig and not t and g*(r.c[i]-bo)<0:
            p=None;trig=None
            if BC==1:done=True;trig=i
        if p:p['tp']=TPf(p['d'])
        if trig is not None and not done and not p and not (t and BLK):
            pc=r.c[i-1];L=lev
            if LV=='cross':
                st=nice(F*s10[i]) if ST=='cross' else st;x=r.c[i]/st;L=(math.floor(x+1e-9) if g==1 else math.ceil(x-1e-9))*st
                hit=g*(L-pc)>1e-9 and g*(L-sw)>1e-9
            else:hit=g*(r.c[i]-L)>=-1e-9 and (WS=='state' or g*(pc-L)<-1e-9)
            if hit and DD and last and last['d']==g and abs(last['en']-L)<1e-9:done=True;hit=False
            if hit:p=dict(d=g,en=L,sl=R(sw-3*g*TICK*PIP),tp=TPf(g),st=0,t=i,o=i,ck=g*(TPf(g)-r.c[i])>0,e=e);done=True
        f=lambda z:z and dict(z)
        out[i]=dict(w=f(p),t=f(t),last=f(last),arm=None if (done or trig is None or p or lev is None) else (g,lev,trig))
    return out,tr
