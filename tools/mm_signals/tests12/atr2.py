import pandas as pd,numpy as np
from fiteng import *
RR=pd.read_pickle('rr.pkl');T={}
for k in('1D','1W','1M'):
    r=RR[k];h,l,c=r.h.copy(),r.l.copy(),r.c.copy()
    if k=='1D': h[-1],l[-1],c[-1]=3643.405,3581.675,3594.2;h,l,c=np.r_[h,3620.17],np.r_[l,3590.],np.r_[c,3616.5]
    elif k=='1W': h[-1],l[-1],c[-1]=3643.405,3581.675,3617.06
    else: c[-1]=3618.4
    p=np.r_[c[0],c[:-1]];T[k]=(np.maximum(h,p)-np.minimum(l,p),h-l,c)
W={'1D':1.83,'1W':6.08,'1M':14.93}
def f(x,n,ty):
    s=pd.Series(x)
    if ty=='sma':return s.rolling(n).mean().values
    if ty=='wma':return wma(x,n)
    if ty=='ema':return s.ewm(span=n,adjust=False).mean().values
    if ty=='rma':
        return s.ewm(alpha=1/n,adjust=False).mean().values
    if ty=='med':return s.rolling(n).median().values
    if ty=='hma':return wma(np.nan_to_num(2*wma(x,n//2)-wma(x,n)),max(2,int(n**.5)))
    if ty=='wmawma':return wma(np.nan_to_num(wma(x,n)),n)
    if ty=='smawma':return pd.Series(wma(x,n)).rolling(n).mean().values
out=[]
for ty in('sma','wma','ema','rma','med','hma','wmawma','smawma'):
  for n in range(3,61):
    for q in(0,1):
      for a in(1,2):
        for b in {1,a}:
          v={k:f(T[k][q],n,ty)[-a]/T[k][2][-b]*100 for k in W}; out.append((max(abs(v[k]/W[k]-1) for k in W),ty,n,'tr' if q==0 else 'hl','live' if a==1 else 'closed','/c'+str(b),{k:round(float(v[k]),2) for k in v}))
out.sort(key=lambda x:x[0]);print(*out[:12],sep='\n')
print([x for x in out if x[1:6] in(('wma',14,'tr','live','/c1'),('rma',14,'tr','closed','/c1'))])
