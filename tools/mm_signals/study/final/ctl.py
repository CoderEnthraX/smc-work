"""is it only gold's rise? every signal minus the average of any candle (every 4th) of the same side in the same month / same year; and random days inside the same direction. usage ctl.py PERIOD"""
import sys
sys.argv=[sys.argv[0],sys.argv[1],'ctl']
from acm import *
from fut import bt
from fin import *
d_,dot,star,t_=rule();T=tr_(d_,dot,t_);s=star[T['i']];n=len(d_);k4=np.zeros(n,bool);k4[::4]=True
yy=lambda t:t.astype('datetime64[s]').astype('datetime64[Y]').astype(int);mm=lambda t:t.astype('datetime64[s]').astype('datetime64[M]').astype(int)
BASE={}
for sd in(1,-1):
    U=walk_(nm,np.where(ok&k4,sd,0).astype(np.int8));BASE[sd]=(U['t'],U['r']-U['c'][:,None],(U['r']>0).astype(float),np.isnan(U['r']))
def ref(kf,q,win):
    o=np.full(len(T['t']),np.nan);kt=kf(T['t'])
    for sd in(1,-1):
        t,r,w,bad=BASE[sd];v=(w if win else r)[:,q];g=~bad[:,q];K=kf(t)[g];v=v[g];u_,inv=np.unique(K,return_inverse=True);m=np.bincount(inv,v)/np.bincount(inv);mp=dict(zip(u_,m))
        j=T['d']==sd;o[j]=[mp.get(x,np.nan) for x in kt[j]]
    return o
for lab,kf in(('same side, same month',mm),('same side, same year',yy)):
    for tag,g in(('STAR',s),('DOT',~s)):
        o='%-12s %-5s minus any candle, %-22s'%(lb,tag,lab)
        for q in(0,1,2):
            x=T['r'][:,q]-T['c'];b=ref(kf,q,False);bw=ref(kf,q,True);k=g&~np.isnan(x)&~np.isnan(b);m,t=bt((x-b)[k],T['t'][k].astype('datetime64[s]'),7);o+=' | %dR win %4.1f%% vs %4.1f%%, %+.2fR vs %+.2fR = %+.2fR (t %+.1f)'%(q+1,100*(T['r'][k,q]>0).mean(),100*bw[k].mean(),x[k].mean(),b[k].mean(),m,t)
        print(o,flush=True)
