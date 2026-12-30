import sys;sys.path.insert(0,'/tmp/claude-0/s/626716654269/scratchpad/mm19')
import math,numpy as np,pandas as pd
from ref19 import Zig,MIN,nice
import importlib.util as U
F='/root/.claude/uploads/eb6486b2-7cf2-5248-a237-c428eec1f5b4/eb162bad-HeatCharting_CF_EURUSD_1m.csv'
def m1(add=.3,seed=None):
    a=pd.read_csv(F);a.index=pd.to_datetime(a.time,utc=True).dt.tz_convert('Asia/Kolkata');a=a[['open','high','low','close']]+add*1e-4/1
    s=U.spec_from_file_location('d','/home/user/smc-work/tools/mm_signals/cont18/data.py');M=U.module_from_spec(s);s.loader.exec_module(M)
    b=M.M1;b=b[b.index<a.index[0]];x=pd.concat([b,a])
    if seed is not None:
        g=np.random.default_rng(seed);x=x+g.normal(0,.8e-5,x.shape);x['high']=x.max(axis=1);x['low']=x.min(axis=1)
    return x.round(5)
def agg(x,n):
    kw=dict(origin=pd.Timestamp('2026-10-01 03:30',tz='Asia/Kolkata')) if n>=60 else {}
    return x if n==1 else x.resample(f'{n}min',**kw).agg(dict(open='first',high='max',low='min',close='last')).dropna()
class R:pass
def rng(y,n):          # range highs / lows (closed candles)
    s=pd.Series(1,index=y.index);D={1:1,3:1,5:1,15:7,30:7,60:14}.get(n,30);t=y.index;H=np.empty(len(y));L=np.empty(len(y));e=t+pd.Timedelta(minutes=n);st=e-pd.Timedelta(days=D)
    if n==60:st=(e-pd.Timedelta(days=D)).normalize()
    j=np.searchsorted(t.as_unit('s').asi8,st.as_unit('s').asi8,'left');h,l=y.high.values,y.low.values
    for i in range(len(y)):H[i]=h[j[i]:i+1].max();L[i]=l[j[i]:i+1].min()
    return H,L
def prep(y,n):
    r=R();r.t=y.index;r.n=n;r.o,r.h,r.l,r.c=[(y[q].values*1e5).round() for q in('open','high','low','close')];r.H,r.L=rng(y,n);r.H*=1e5;r.L*=1e5
    pc=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,pc)-np.minimum(r.l,pc)
    N=len(r.c);r.ev=[];w=np.arange(1,15)/105.;wt=lambda j:(r.tr[j-13:j+1]*w).sum() if j>=13 else float('nan')
    z=Zig(360,min(359,N//2) if n<240 else 119);r.sd=np.zeros(N,int);r.se=np.zeros(N,int);r.nw=np.zeros(N,int);sm=Zig(120,119);r.md=np.zeros(N,int);r.me=np.zeros(N,int)
    for i in range(N):r.nw[i]=z.step(r,i,wt);r.sd[i]=-z.d;r.se[i]=z.e;sm.step(r,i,wt);r.md[i]=-sm.d;r.me[i]=sm.e
    r.T10=pd.Series(r.tr).rolling(10).mean().values;return r
def run(r,replace=0,AB=1,gap=7,part=50.,age=0,cont=True,after_main=1,trig=None,star3=True):
    """never replaced by default; returns trades list and state per candle"""
    N=len(r.c);setup=None;armed=False;zone=True;slot=None;nxt=None;free=-10**9;T=[];S=[None]*N;why=['']*N
    for i in range(400,N):
        side=r.sd[i];hi,lo,c,H,L=r.h[i],r.l[i],r.c[i],r.H[i],r.L[i];plan=lambda s:L+(H-L)*.625 if s==1 else H-(H-L)*.625
        if nxt:slot=dict(k='C',d=nxt[0],en=r.o[i],sl=nxt[1],tp=r.o[i]+nxt[0]*500,t=i);T.append(slot);nxt=None
        if r.nw[i]:
            armed=False;dep=((hi-L) if side==-1 else (H-lo))/max(H-L,1);zone=dep>=.875
        now=False;e=r.se[i]
        if zone and not armed and i>e and side*(c-(r.h if side==1 else r.l)[e])>0:
            star=(r.l if side==1 else r.h)[e];st=nice(2*r.T10[i]*1e-5)*1e5;q=round(star/st,6);setup=dict(d=side,num=(math.floor(q)+1 if side==1 else math.ceil(q)-1)*st,star=e,sp=star,used=False);armed=now=True
        if slot:
            x=slot;d=x['d'];w,b=(lo,hi) if d==1 else(hi,lo);sl=d*(w-x['sl'])<=0;tp=d*(b-x['tp'])>=0
            if x['k']=='W' and d*(w-x['en'])<=0 and d*(x['tp']-x['en'])>0:x.update(k='R',t=i);T.append(x)
            if x['k'] in 'RC':
                if sl or tp:
                    x['x']=i;x['r']='SL' if sl else 'TP';slot=None
                    if x['k']=='C' or after_main:free=i+gap
                elif x['k']=='R' and replace and now and side==d and d*(setup['sp']-x['sp'])<0:x['x']=i;x['r']='rep';slot=None
            elif x['easy'] and tp or now or i-x['star']>=50:slot=None
            else:x['tp']=plan(d)
        if slot is None and setup and not setup['used'] and setup['d']*(c-setup['num'])>=0 and i-setup['star']<50:
            s=setup['d'];setup['used']=True;slot=dict(k='W',d=s,en=setup['num'],sl=setup['sp']-s*30,tp=plan(s),t=i,star=setup['star'],sp=setup['sp'],easy=s*(plan(s)-c)>0)
        al=setup is not None and not setup['used'] and i+1-setup['star']<50
        if cont:
            y=''
            if slot:y=slot['k']
            elif AB and al:y='a'
            elif i<free:y='g'
            elif i-e<age:y='s'
            elif ((c-L) if side==1 else (H-c))>(H-L)*part/100:y='p'
            elif trig is not None and not trig(r,i,side):y='t'
            else:nxt=(side,(lo if side==1 else hi)-side*30);y='X'
            why[i]=y
        S[i]=(slot['k'],slot['d'],slot['en'],slot['sl']) if slot else ('A',setup['d'],setup['num'],setup['sp']-setup['d']*30) if al else None
    r.T=T;r.S=S;r.why=why;return r
f=lambda r,i:r.t[i].strftime('%d %H:%M')
def show(r,frm):
    for x in r.T:
        if r.t[x['t']]>=pd.Timestamp(frm,tz='Asia/Kolkata'):print('  ',x['k'],'%+d'%x['d'],f(r,x['t']),'en %d sl %d tp %d'%(x['en']-106000,x['sl']-106000,x['tp']-106000),'->',f(r,x['x'])+' '+x['r'] if 'x' in x else 'open')
