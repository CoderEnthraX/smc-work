"""the same idea on daily candles only (so it can be tested on much older gold history). OHLC version and close-only version.
signal at a day's close: place in the ranges (last day, 2 days, week = 5 days, 10, 20, 50, 100, 200 days incl. today); calm = 14-day / 250-day average of the daily range (or of |daily move|)
result: entry at that close; stop / targets in units of the 14-day average range k; path from daily high / low (stop first when a day touches both)"""
import os
os.environ.setdefault('EXAM','1')
from lib import *
from feats import daily,lag
def D1(nm):
    B=tf(nm,900);D,ix=daily(B);wd=(D['day']+4)%7;g=(D['e']-D['s'])>=20;return dict(o=D['o'][g],h=D['h'][g],l=D['l'][g],c=D['c'][g],t=(D['day'][g]+1)*86400)
def place(D,ns,close_only=False):
    h=D['c'] if close_only else D['h'];l=D['c'] if close_only else D['l'];P=[]
    for n in ns:
        H=rmax(h,n);L=rmin(l,n);P.append(np.clip(np.where(H>L,(D['c']-L)/np.where(H>L,H-L,1),.5)-.5,-.5,.5))
    f=np.mean(P,0);f[:max(ns)]=np.nan;return f
def calmD(D,n=14,m=250,close_only=False):
    r=np.abs(np.diff(np.log(D['c']),prepend=np.log(D['c'][0]))) if close_only else trange(D['h'],D['l'],D['c'])/D['c'];return sma(r,n)/sma(r,m),r
@njit(cache=True)
def res(h,l,c,i,d,stp,tg,mx,co):
    """close-only: the stop / target is checked on closes"""
    r=np.full((len(i),len(tg)),np.nan);H=np.full((len(i),len(tg)),np.nan)
    for a in range(len(i)):
        x=c[i[a]]
        for q in range(len(tg)):
            for k in range(i[a]+1,min(len(c),i[a]+1+mx)):
                hi=c[k] if co else h[k];lo=c[k] if co else l[k]
                bad=(lo<=x-stp[a]) if d[a]==1 else (hi>=x+stp[a]);good=(hi>=x+tg[q]*stp[a]) if d[a]==1 else (lo<=x-tg[q]*stp[a])
                if bad: r[a,q]=-1. if not co else (c[k]-x)*d[a]/stp[a];H[a,q]=k-i[a];break
                if good: r[a,q]=tg[q] if not co else (c[k]-x)*d[a]/stp[a];H[a,q]=k-i[a];break
    return r,H
def rep(lb,D,on,d,k=1.,co=False,cost=.00012,m=None,one=False):
    cl,rr=calmD(D,close_only=co);a=sma(rr,14)*D['c']*(1. if not co else 1.6);i=np.flatnonzero(on&~np.isnan(a)&(np.arange(len(d))<len(d)-1));r,H=res(D['h'],D['l'],D['c'],i,d[i].astype(np.int64),k*a[i],np.array([1.,2.,3.]),60,co);cs=cost*D['c'][i]/(k*a[i]);s='%-44s n%4d'%(lb,len(i))
    for q in range(3):
        g=~np.isnan(r[:,q])
        if one:
            fr=-1;z=np.zeros(len(i),bool)
            for j in range(len(i)):
                if g[j] and i[j]>=fr: z[j]=True;fr=i[j]+int(H[j,q])
            g=z
        x=(r[:,q]-cs)[g];w=D['t'][i[g]]//(86400*14);b=np.add.reduceat(x,np.flatnonzero(np.r_[True,w[1:]!=w[:-1]])) if len(x) else np.array([0.]);s+=' | %3d %4.1f%% %+.2f (%+.1f)'%(g.sum(),100*(r[g,q]>0).mean() if g.any() else np.nan,x.mean() if len(x) else np.nan,b.sum()/max(np.sqrt((b**2).sum()),1e-9))
    print(s,flush=True);return i,r,cs
if __name__=='__main__':
    NS=(1,2,5,10,20,50,100,200);NC=(5,10,20,50,100,200)
    for nm in('OLD','EJ_XAUUSD:2018:2020','NEW'):
        D=D1(nm);print(nm,len(D['c']),'days')
        for co in(False,True):
            f=place(D,NC if co else NS,co);c,_=calmD(D,close_only=co)
            for th in(.36,.42):
                for lb,g in(('calm',c<1),('not calm',c>=1)):
                    rep(f'  {"close only" if co else "ohlc"} place>={th} {lb}',D,(abs(f)>=th)&g,np.sign(np.nan_to_num(f)).astype(int),1.,co)
