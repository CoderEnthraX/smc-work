"""exits for star / dot signals: fixed targets against a trailing stop (lowest low of the last N candles, only moved up), and a time exit. usage trail.py PERIOD"""
import sys
sys.argv=[sys.argv[0],sys.argv[1],'trail']
from acm import *
from fin import *
from numba import njit
@njit(cache=True)
def tr1(o,h,l,c,i,d,stop,Lo,Hi,x,maxb,tp):
    """on 15m candles from i+1. exit price; the trailing level of candle j-1 is active in candle j. tp in R (0 = none). gap through the stop = the open"""
    n=len(c);s=stop;risk=(x-stop)*d;t=x+d*risk*tp if tp>0 else np.nan
    for j in range(i+1,min(n,i+1+maxb)):
        if d>0:
            if l[j]<=s: return (min(s,o[j])-x)/risk,j
            if tp>0 and h[j]>=t: return tp,j
            if Lo[j]>s: s=Lo[j]
        else:
            if h[j]>=s: return (x-max(s,o[j]))/risk,j
            if tp>0 and l[j]<=t: return tp,j
            if Hi[j]<s: s=Hi[j]
    j=min(n-1,i+maxb);return (c[j]-x)*d/risk,j
d_,dot,star,t_=rule();T=tr_(d_,dot,t_);s=star[T['i']];n=len(d_)
def ex(Lk,maxb,tp):
    Lo=rmin_(c,Lk) if Lk else np.full(n,-1e18);Hi=rmax_(c,Lk) if Lk else np.full(n,1e18);r=np.zeros(len(s));e=np.zeros(len(s),np.int64)
    for k in range(len(s)):
        i=T['i'][k];r[k],e[k]=tr1(B['o'],B['h'],B['l'],B['c'],i,T['d'][k],T['x'][k]-T['d'][k]*T['risk'][k],Lo,Hi,T['x'][k],maxb,tp)
    return r-T['c'],e
print(lb)
for tag,(Lk,mb,tp) in {'target 1R':(0,3840,1.),'target 2R':(0,3840,2.),'target 3R':(0,3840,3.),'target 5R':(0,7680,5.),'trail low of 50 candles':(50,9999,0.),'trail low of 100 candles':(100,9999,0.),'trail low of 200 candles':(200,99999,0.),'trail low of 400 candles':(400,99999,0.),'trail low of 1000 candles':(1000,99999,0.),'trail 200 + target 3R':(200,99999,3.),'close after 5 days (460 candles)':(0,460,0.),'close after 10 days':(0,920,0.)}.items():
    r,e=ex(Lk,mb,tp);o='%-34s'%tag
    for nn,g in(('STAR',s),('DOT',~s)):
        fr=-1;k1=[]
        for k in np.flatnonzero(g):
            if T['i'][k]>=fr: k1.append(k);fr=e[k]
        k1=np.array(k1);yrs__=(T['t'][-1]-T['t'][0])/31557600
        o+=' | %s all n%5d win %4.1f%% %+.2fR (t %+.1f)  one at a time %3.0f/y win %4.1f%% %+.2fR (t %+.1f) held %4.1f days, sum/y %+5.1fR'%(nn,g.sum(),100*(r[g]>0).mean(),r[g].mean(),wt(r[g],T['t'][g]),len(k1)/yrs__,100*(r[k1]>0).mean(),r[k1].mean(),wt(r[k1],T['t'][k1]),(e[k1]-T['i'][k1]).mean()/92,r[k1].sum()/yrs__)
    print(o,flush=True)
