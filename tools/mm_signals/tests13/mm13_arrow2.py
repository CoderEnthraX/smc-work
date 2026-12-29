import sys;sys.path.insert(0,'.')
import pandas as pd,numpy as np,trade2 as T2
RR={k:type('R',(),v[0])() for k,v in pd.read_pickle('rr2.pkl').items()}
def agg(src,rule):
    d=pd.DataFrame(dict(o=src.o,h=src.h,l=src.l,c=src.c),index=pd.DatetimeIndex(src.t))
    return d
def cand(k):
    if k in RR:r=RR[k];return pd.DataFrame(dict(o=r.o,h=r.h,l=r.l,c=r.c),index=pd.DatetimeIndex(r.t))
    s=cand('15m' if k=='30m' else '1h');i=s.index.tz_convert('America/New_York').tz_localize(None)
    if k=='30m':key=i.floor('30min')
    else:
        n=int(k[0]);d=(i-pd.Timedelta(hours=17));key=d.floor('D')+pd.to_timedelta((d.hour//n)*n,unit='h')
    g=s.groupby(key).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'));return g
# tf, dir, tip y, two (price,y) refs, swing price
Q=[('30m',1,713,(3667.158,367),(3600,596),3567.93),('30m',-1,377,(3667.158,367),(3600,596),3662.565),
('4h',1,713,(3877.996,398),(3600,587.5),3426.805),('1M',-1,269,(5602.228,212.5),(4000,362.5),5602.22)]
Q+=[('3h',1,713,None,None,3426.805),('1W',1,713,None,None,None)]
def wma(x,n=14):
    w=np.arange(1,n+1);return np.r_[np.full(n-1,np.nan),np.convolve(x,w[::-1],'valid')/w.sum()]
for k,d,y,a,b,sw in Q:
    if a is None: continue
    C=cand(k);h,l,c=C.h.values,C.l.values,C.c.values;p=np.r_[c[0],c[:-1]];tr=np.maximum(h,p)-np.minimum(l,p);at=wma(tr);s=np.r_[np.nan,np.diff(wma(c))]
    e=np.where(abs((h if d==-1 else l)-sw)<.3)[0][-1] if k!='1M' else int(np.argmax(h))
    bo=sw+d*at[e-1];i=e
    while not(d*s[i]>0 and d*(c[i]-bo)>0):i+=1
    f=(a[1]-b[1])/(a[0]-b[0]);tip=a[0]+(y-a[1])/f
    x=l if d==1 else h
    print(k,d,'swing',i-e,'before signal; ATR %.2f'%at[i],'tip %.1f'%tip,'px/$ %.3f'%f,'gap in ATR / px from candles -3..+2:',[(j,round(d*(x[i+j]-tip)/at[i],2),round(d*(x[i+j]-tip)*abs(f),1)) for j in(-3,-2,-1,0,1,2) if i+j<len(x)])
