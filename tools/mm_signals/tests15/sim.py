import math,numpy as np,pandas as pd,sys
def load(k):
    if k in('15m','1h'):a=np.load(k+'.npy')
    if k=='30m' or k.endswith('h') and k!='1h' or k=='1D':
        s={'30m':1800,'2h':7200,'3h':10800,'4h':14400,'1D':86400}[k];a=np.load('15m.npy' if k=='30m' else '1h.npy')
        g=(a[:,0]//s*s);i=np.r_[0,np.flatnonzero(np.diff(g))+1];j=np.r_[i[1:],len(a)]
        a=np.array([(g[p],a[p,1],a[p:q,2].max(),a[p:q,3].min(),a[q-1,4]) for p,q in zip(i,j)])
    return a
def nice(x):
    p=10**math.floor(math.log10(x)+1e-9);m=x/p
    return p*(1 if m<=1+1e-9 else 2 if m<=2+1e-9 else 5 if m<=5+1e-9 else 10)
def ws(t,k):
    T=pd.Timestamp(t,unit='s')
    if k in('1m','3m','5m'):return t-86400
    if k in('15m','30m'):return t-7*86400
    if k=='1h':return (T.normalize()-pd.Timedelta(days=14)).value//10**9
    return (T.normalize()-pd.DateOffset(months=1)).value//10**9
I=lambda t:str(pd.Timestamp(t,unit='s')+pd.Timedelta(hours=5.5))[5:16]
