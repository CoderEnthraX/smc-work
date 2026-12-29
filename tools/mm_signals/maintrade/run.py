import sys,os,time
os.chdir('/tmp/claude-0/s/626716654269/scratchpad/fit');sys.path.insert(0,'.')
import numpy as np,pandas as pd
from data import BASE,agg
k=sys.argv[1];t0=time.time();MIN={'1m':1,'5m':5,'15m':15,'30m':30,'1h':60,'2h':120,'3h':180,'4h':240}[k]
f=BASE['f'];q=np.load('/home/user/smc-work/tools/data/gold_m1_utc.npz');sp=pd.Series(q['sp']/100.,f.index)
m5=BASE['m5'];m15=BASE['m15'];m5=m5[m5.index>=f.index[-1].ceil('15min')];m15=m15[m15.index>m5.index[-1]]
f1=f.copy();f1['m']=1;m5=m5.assign(m=5);m15=m15.assign(m=15)
B=pd.concat([f1,m5,m15]) if k!='1m' else f1
if k!='1m':B=B[~B.index.duplicated()]
if k=='5m':B=B[B.m<=5]
if k=='1m':b=f.assign(u=f.index)
else:b=agg(B[list('ohlc')],{'5m':'5min','15m':'15min','30m':'30min','1h':'60min','2h':'120min','3h':'180min','4h':'240min'}[k])
src=open('../mm15/ref15.py').read()
def sub(a,c):
    global src;assert src.count(a)==1,a;src=src.replace(a,c)
sub("trade=z;order=None;z['t']=i;started=True","trade=z;order=None;z['t']=i;started=True;REC.append(z)")
i=src.index("        ready=arm is not None");j=src.index("    return out",i);src=src[:i]+src[j:]
REC=[];G=dict(REC=REC);exec(src,G)
r=type('R',(),{})();r.o,r.h,r.l,r.c=(b[x].values.astype(float) for x in 'ohlc');r.t=pd.DatetimeIndex(b.u).as_unit('ns')
p=np.r_[r.c[0],r.c[:-1]];r.tr=np.maximum(r.h,p)-np.minimum(r.l,p);T=r.t.asi8
if MIN<=30:
    s=np.searchsorted(T,T+(MIN*60-(86400 if MIN<=5 else 7*86400))*10**9,'left');n=len(T)
    RG=(np.array([r.h[s[i]:i+1].max() for i in range(n)]),np.array([r.l[s[i]:i+1].min() for i in range(n)]))
else:RG=G['ranges'](r,k,'America/New_York')
G['states'](r,k,RG=RG)
bt=B.index.as_unit('ns').asi8;H,L,O=B.h.values,B.l.values,B.o.values;SP=sp.reindex(B.index).fillna(.2).values
NY=pd.DatetimeIndex(B.index).tz_convert('America/New_York').tz_localize(None)+pd.Timedelta(hours=7);day=(NY.normalize().asi8//(NY.normalize()+pd.Timedelta(days=1)-NY.normalize())[0].value) if NY.unit=='ns' else NY.normalize().as_unit('ns').asi8//86400000000000
rows=[]
def first(m,a):
    x=a
    while x<len(m[0]):
        y=min(x+20000,len(m[0]));w=m[1](x,y)
        if w.any():return x+int(w.argmax())
        x=y
    return -1
for z in REC:
    d,en,sl,tp=z['d'],z['en'],z['sl'],z['tp'];a=np.searchsorted(bt,T[z['t']]);R=d*(en-sl)
    e=first((bt,(lambda x,y:L[x:y]<=en+1e-9) if d==1 else(lambda x,y:H[x:y]>=en-1e-9)),a)
    S=first((bt,(lambda x,y:L[x:y]<=sl+1e-9) if d==1 else(lambda x,y:H[x:y]>=sl-1e-9)),e)
    row=dict(tf=k,t=B.index[e],d=d,en=en,sl=sl,tp=tp,risk=R,rr=d*(tp-en)/R,c=(SP[e]+.07)/R,ref=z['st'],bar=z['t'],setup=r.t[z['o']])
    def swap(x):return max(0,day[x]-day[e])*en*(.04 if d==1 else .01)/365/R
    for nm,lv in [(f'r{j}',en+d*j*R) for j in range(1,6)]+[('own',tp)]:
        w=first((bt,(lambda x,y:H[x:y]>=lv-1e-9) if d==1 else(lambda x,y:L[x:y]<=lv+1e-9)),e+1)
        ok=w>=0 and (S<0 or w<S)
        row[nm]=1 if ok else -1 if S>=0 else 0
        x=w if ok else S if S>=0 else len(bt)-1
        pay=d*(lv-en)/R if ok else -1. if S>=0 else 0.
        row[nm+'g']=pay;row[nm+'n']=pay-row['c']-swap(x) if row[nm] else 0.;row[nm+'x']=B.index[x]
    rows.append(row)
D=pd.DataFrame(rows);D.to_pickle(f'../mt/{k}.pkl')
print(k,'candles',len(T),r.t[0],r.t[-1],'trades',len(D),'secs %.0f'%(time.time()-t0),'median risk %.2f rr %.2f'%(D.risk.median(),D.rr.median()),'ref-vs-path TP/SL differ',int(((D.own==1)!=(D.ref==2)).sum()))
print('  win%',[round(100*(D[f'r{j}']==1).sum()/(D[f'r{j}']!=0).sum(),1) for j in range(1,6)],'net R',[round(D[f'r{j}n'].mean(),3) for j in range(1,6)],'own win %.1f net %.3f'%(100*(D.own==1).mean(),D.ownn.mean()))
