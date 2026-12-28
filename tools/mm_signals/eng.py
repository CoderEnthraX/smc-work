import numpy as np, pandas as pd
def wma(x,n):
    w=np.arange(1,n+1.);w/=w.sum(); r=np.full(len(x),np.nan); r[n-1:]=np.convolve(x,w[::-1],'valid'); return r
def run(h,l,c,n,wn=14):
    H=pd.Series(h).rolling(n).max().values;L=pd.Series(l).rolling(n).min().values
    m=wma(c,wn); st=np.where(np.diff(m,prepend=m[0])>0,1,-1); fl=np.r_[False,st[1:]!=st[:-1]]
    dr=0;e=0;P=[];sig=None;A=[]   # A: [dir, bar, ext bar, removed at bar or -1]
    for i in range(n,len(c)):
        u=h[i]==H[i];w=l[i]==L[i];nd=1 if u and not w else -1 if w and not u else dr
        new=False
        if nd!=dr:
            if dr:P.append((-dr,e,sig))
            dr=nd;e=i;sig=None
        elif dr==1 and h[i]>h[e] or dr==-1 and l[i]<l[e]:
            if sig is not None:A[-1][3]=i
            e=i;sig=None
        elif dr and sig is None and fl[i] and st[i]==-dr: sig=i;A.append([-dr,i,e,-1])
    return P,(dr,e,sig),A
