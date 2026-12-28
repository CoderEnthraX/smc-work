import pandas as pd, numpy as np
d=pd.read_csv('m15.csv'); d['t']=d.time.str[:16]
o,h,l,c,v=[d[k].values for k in ('open','high','low','close','Volume')]
ix={t:i for i,t in enumerate(d.t)}
S=[(1,'11-16T14:00'),(-1,'11-17T23:00'),(1,'11-21T01:00'),(-1,'11-23T22:45'),(1,'11-25T22:15'),(-1,'11-30T07:15'),(1,'12-01T08:00'),(-1,'12-01T18:45'),(1,'12-02T09:15'),(-1,'12-03T19:30'),(1,'12-04T14:00'),(-1,'12-07T06:15'),(1,'12-09T08:30'),(-1,'12-09T21:45'),(1,'12-10T01:15'),(-1,'12-10T05:45')]
S=[(a,ix['2026-'+b]) for a,b in S]
pc=np.r_[c[0],c[:-1]]; tr=np.maximum(h,pc)-np.minimum(l,pc)
def rma(x,n):
    r=np.empty(len(x)); r[:n]=np.nan; r[n-1]=x[:n].mean()
    for i in range(n,len(x)): r[i]=r[i-1]+(x[i]-r[i-1])/n
    return r
def ema(x,n): return pd.Series(x).ewm(span=n,adjust=False).mean().values
atr=rma(tr,14)
S2=[(1,'12-11T10:15'),(-1,'12-14T06:30'),(1,'12-15T05:15'),(-1,'12-16T01:45'),(1,'12-17T00:00'),(-1,'12-18T02:15'),(1,'12-22T19:15')]
S23=S+[(a,ix['2026-'+b]) for a,b in S2]
ts=pd.to_datetime(d.time).dt.tz_convert('UTC').astype('int64').values//(10**9 if str(pd.to_datetime(d.time).dt.tz_convert('UTC').dtype).startswith('datetime64[ns') else 1)
