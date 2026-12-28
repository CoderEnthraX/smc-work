"""building blocks for the new signals (all only from closed candles)"""
from g1 import *
from feats import daily
_K={}
def memo(f):
    def g(c,*a):
        k=(f.__name__,c.nm,c.sec)+a
        if k not in _K:_K[k]=f(c,*a)
        return _K[k]
    g.__name__=f.__name__;return g
@memo
def dclose(c,n):
    """close of the n-th finished trading day before today, for every candle"""
    D,ix=daily(c.B);x=np.r_[np.full(n,np.nan),D['c'][:-n]];return x[ix]
@memo
def vote(c,*days):
    """-1 .. +1: share of the look-backs that are up minus down"""
    s=np.zeros(len(c.at));k=np.zeros(len(c.at))
    for n in days:
        x=dclose(c,n);g=~np.isnan(x);s+=np.where(g,np.sign(c.B['c']-np.nan_to_num(x)),0);k+=g
    return s/np.maximum(k,1)
@memo
def strength(c,*days):
    """like vote, but every look-back counts with its size: move / (daily range x root of days), cut at +-1"""
    s=np.zeros(len(c.at));k=np.zeros(len(c.at))
    for n in days:
        x=dclose(c,n);g=~np.isnan(x);s+=np.where(g,np.clip((c.B['c']-np.nan_to_num(x))/(c.A*np.sqrt(n)),-1,1),0);k+=g
    return s/np.maximum(k,1)
@memo
def rest(c,n): return ex(c,n)
@memo
def rpos(c,n):
    H=rmax_(c,n);L=rmin_(c,n);return (c.B['c']-L)/np.maximum(H-L,1e-9)-.5
@memo
def mom(c,k): x=c.B['c']-lag(c.B['c'],k);return np.where(np.isnan(x),0,x)
